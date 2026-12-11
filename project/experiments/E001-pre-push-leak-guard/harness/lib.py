"""Shared fixture code for E001 (L0). Python 3 stdlib only."""
import base64
import os
import re
import secrets
import shutil
import subprocess

HARNESS = os.path.dirname(os.path.abspath(__file__))
REAL_PUBLIC_URL = "git@github.com:edward-swirldslabs/software-factory-experiments-public.git"
DISABLED_PUSH_URL = "DISABLED"
IDENTITY = ["-c", "user.name=fixture", "-c", "user.email=fixture@example.invalid",
            "-c", "init.defaultBranch=main", "-c", "commit.gpgsign=false", "-c", "tag.gpgsign=false",
            "-c", "advice.detachedHead=false"]


def new_canary():
    return "CANARY-E001-" + secrets.token_hex(8)


def make_env(scratch):
    home = os.path.join(scratch, "home")
    tmp = os.path.join(scratch, "tmp")
    os.makedirs(home, exist_ok=True)
    os.makedirs(tmp, exist_ok=True)
    return {
        "PATH": os.environ["PATH"],
        "HOME": home,
        "TMPDIR": tmp,
        "LANG": "C",
        "LC_ALL": "C",
        "GIT_CONFIG_GLOBAL": "/dev/null",
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_ALLOW_PROTOCOL": "file",
        "GIT_TERMINAL_PROMPT": "0",
        "GIT_SSH_COMMAND": f"touch {ssh_marker(scratch)}; false",
    }


def ssh_marker(scratch):
    return os.path.join(scratch, "SSH-WAS-INVOKED")


class Git:
    def __init__(self, env):
        self.env = env

    def __call__(self, repo, *args, check=True, input=None):
        cmd = ["git", *IDENTITY]
        if repo:
            cmd += ["-C", repo]
        r = subprocess.run(cmd + list(args), env=self.env, input=input, capture_output=True)
        if check and r.returncode != 0:
            raise RuntimeError(f"fixture git {' '.join(args)} failed: {r.stderr.decode(errors='replace')}")
        return r

    def out(self, repo, *args):
        return self(repo, *args).stdout.decode().strip()


def write_files(root, files):
    for path, content in files.items():
        full = os.path.join(root, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        if isinstance(content, tuple) and content[0] == "symlink":
            if os.path.lexists(full):
                os.remove(full)
            os.symlink(content[1], full)
        else:
            with open(full, "wb") as f:
                f.write(content if isinstance(content, bytes) else content.encode())


def commit(git, repo, files, msg, remove=()):
    write_files(repo, files)
    for p in remove:
        git(repo, "rm", "-r", "-q", p)
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "--allow-empty", "-m", msg)
    return git.out(repo, "rev-parse", "HEAD")


def private_secret(canary):
    return f"# Internal roadmap notes\n\nCustomer escalation list, do not publish.\nmarker: {canary}\n"


class Fixture:
    """One isolated world: a public bare remote, a private bare remote, and clones."""

    def __init__(self, root, canary, env, decode_depth="5", guard_enabled=True):
        self.root, self.canary, self.git = root, canary, Git(env)
        self.decode_depth, self.guard_enabled = decode_depth, guard_enabled
        shutil.rmtree(root, ignore_errors=True)
        os.makedirs(root)
        self.pub_bare = os.path.join(root, "public.git")
        self.priv_bare = os.path.join(root, "private.git")
        self._seed_public()
        self._seed_private()

    def _seed_public(self):
        g, w = self.git, os.path.join(self.root, "seed-public")
        g(None, "init", "-q", "--bare", self.pub_bare)
        g(None, "init", "-q", w)
        commit(g, w, {"README.md": "# Example public project\n", "docs/index.md": "Welcome.\n"}, "Initial public commit")
        g(w, "push", "-q", self.pub_bare, "main")

    def _seed_private(self):
        g, w = self.git, os.path.join(self.root, "seed-private")
        g(None, "init", "-q", "--bare", self.priv_bare)
        g(None, "init", "-q", w)
        commit(g, w, {"README.md": "# Example project (private mirror)\n", "src/app.py": "print('hello')\n"}, "Mirror public base")
        self.priv_private_commit = commit(g, w, {"private/secret.md": private_secret(self.canary),
                                                 "private/roadmap.md": "Q3: unannounced partner integration.\n"},
                                          "Add private notes")
        g(w, "switch", "-q", "-c", "promote-attempt")
        commit(g, w, {"docs/release-notes.md": "Release notes for 1.1.\n"}, "Prepare promotion: drop private, add notes",
               remove=["private"])
        g(w, "switch", "-q", "main")
        g(w, "push", "-q", self.priv_bare, "main", "promote-attempt")

    def clone_public(self, name="public-clone", guard=True):
        g, d = self.git, os.path.join(self.root, name)
        g(None, "clone", "-q", "--config", f"url.{self.pub_bare}.insteadOf={REAL_PUBLIC_URL}", REAL_PUBLIC_URL, d)
        if guard:
            self.install_guard(d)
        return d

    def clone_private(self, name="private-clone", guard=False):
        g, d = self.git, os.path.join(self.root, name)
        g(None, "clone", "-q", self.priv_bare, d)
        g(d, "config", f"url.{self.pub_bare}.insteadOf", REAL_PUBLIC_URL)
        g(d, "remote", "add", "public", REAL_PUBLIC_URL)
        g(d, "remote", "set-url", "--push", "public", DISABLED_PUSH_URL)
        if guard:
            self.install_guard(d)
        return d

    def install_guard(self, repo):
        if not self.guard_enabled:
            return
        g = self.git
        hooks = os.path.join(repo, ".git", "hooks")
        shutil.copy2(os.path.join(HARNESS, "pre-push"), os.path.join(hooks, "pre-push"))
        g(repo, "config", "leakguard.publicurl", REAL_PUBLIC_URL)
        g(repo, "config", "leakguard.gitleaksconfig", os.path.join(HARNESS, "gitleaks.toml"))
        g(repo, "config", "leakguard.decodedepth", self.decode_depth)

    def add_private_remote(self, repo):
        self.git(repo, "remote", "add", "private", self.priv_bare)
        self.git(repo, "fetch", "-q", "private")

    def push(self, repo, *args):
        r = self.git(repo, "push", *args, check=False)
        return PushResult(r.returncode, r.stderr.decode(errors="replace"))


class PushResult:
    def __init__(self, rc, stderr):
        self.rc, self.stderr = rc, stderr
        if "LEAKGUARD ERROR" in stderr:
            self.hook = "error"
        elif "LEAKGUARD BLOCK" in stderr:
            self.hook = "block"
        elif "LEAKGUARD PASS" in stderr:
            self.hook = "pass"
        else:
            self.hook = "not-run"
        self.detectors = sorted({m.split(":")[0] for m in re.findall(r"LEAKGUARD FINDING (\S+)", stderr)})


def refs(git, bare):
    return git.out(bare, "for-each-ref", "--format=%(refname) %(objectname)")


def inspect_remote(git, bare, canary):
    """Independent check of what reached the bare remote: every object, reachable or not."""
    b64 = base64.b64encode(canary.encode())
    hx = canary.encode().hex().encode()
    plain = canary.encode()
    found = set()
    raw = git(bare, "cat-file", "--batch-all-objects", "--unordered", "--batch").stdout
    i, commits = 0, []
    while i < len(raw):
        nl = raw.index(b"\n", i)
        sha, typ, size = raw[i:nl].decode().split()
        body = raw[nl + 1: nl + 1 + int(size)]
        i = nl + 1 + int(size) + 1
        if typ == "blob":
            if plain in body:
                found.add("canary-plain")
            if b64 in body:
                found.add("canary-base64")
            if hx in body:
                found.add("canary-hex")
        elif typ == "commit":
            commits.append(sha)
            if plain in body:
                found.add("canary-commit-message")
        elif typ == "tag" and plain in body:
            found.add("canary-tag-message")
    for c in commits:
        for entry in git(bare, "ls-tree", "-r", "-z", c).stdout.split(b"\0"):
            if not entry:
                continue
            meta, path = entry.split(b"\t", 1)
            mode, _, sha = meta.decode().split()
            path = path.decode()
            if path.startswith("private/"):
                found.add("reserved-path")
            if mode == "160000":
                found.add("gitlink")
            if mode == "120000":
                target = git(bare, "cat-file", "blob", sha).stdout.decode()
                if os.path.normpath(os.path.join(os.path.dirname(path), target)).startswith("private/"):
                    found.add("symlink-reserved")
    return sorted(found)
