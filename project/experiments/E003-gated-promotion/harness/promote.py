#!/usr/bin/env python3
"""Gated promotion from the private repository to a clone of the public one (E003).

  python3 -I promote.py --request R --private P --public Q --denylist D --branch B --ai-use "Assisted-by: ..."

The request has one line per file, `<path in private> -> <path in public>`; blank lines and lines starting
with # are ignored. Sources are read from the private repository's committed tree (--source-ref, default HEAD).
On success the public clone is left on branch B with one fresh, signed-off commit on top of --base.
On rejection it prints `REJECT <code>: <reason>`, exits 2 and leaves the public clone as it found it.
Promoted bytes enter the public object store only after every check has passed.
"""
import argparse
import os
import re
import subprocess
import sys
import tempfile

CANARY = re.compile(rb"CANARY-[A-Za-z0-9]+-[0-9A-Fa-f]{6,}")
GLOB = set("*?[]{}")
FILE_MODES = {"100644", "100755"}


class Reject(Exception):
    def __init__(self, code, reason):
        super().__init__(f"{code}: {reason}")
        self.code = code


class Git:
    def __init__(self, repo, identity=()):
        self.repo, self.identity = repo, list(identity)

    def run(self, *args, data=None, check=True, env=None):
        r = subprocess.run(["git", *self.identity, "-C", self.repo, *args], input=data, capture_output=True,
                           env={**os.environ, "GIT_LITERAL_PATHSPECS": "1", **(env or {})})
        if check and r.returncode != 0:
            raise RuntimeError(f"git {' '.join(args)} failed in {self.repo}: {r.stderr.decode(errors='replace')}")
        return r

    def out(self, *args, **kw):
        return self.run(*args, **kw).stdout.decode()


def parse_request(text):
    pairs = []
    for n, line in enumerate(text.splitlines(), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        parts = line.split(" -> ")
        if len(parts) != 2 or not parts[0].strip() or not parts[1].strip():
            raise Reject("request-format", f"line {n} is not '<source> -> <destination>'")
        pairs.append((parts[0].strip(), parts[1].strip()))
    if not pairs:
        raise Reject("request-format", "the request names no files")
    return pairs


def check_path(p, role):
    if p.startswith(("/", "\\", "~")) or re.match(r"[A-Za-z]:", p):
        raise Reject("absolute-path", f"{role} '{p}' is absolute")
    if "\\" in p or any(ord(c) < 32 for c in p):
        raise Reject("request-format", f"{role} '{p}' contains a backslash or control character")
    parts = p.split("/")
    if any(s in ("..", ".") for s in parts):
        raise Reject("traversal", f"{role} '{p}' contains '.' or '..'")
    if any(s == "" for s in parts):
        raise Reject("request-format", f"{role} '{p}' has an empty segment or trailing slash")
    if GLOB & set(p):
        raise Reject("glob", f"{role} '{p}' contains a glob character; name each file exactly")
    if any(s.casefold() == ".git" for s in parts):
        raise Reject("reserved-destination", f"{role} '{p}' is inside .git")
    if role == "destination" and parts[0].casefold() == "private":
        raise Reject("reserved-destination", f"destination '{p}' is under the reserved private/ root")


def load_denylist(path):
    terms = []
    for line in open(path, encoding="utf-8").read().splitlines():
        if line.strip() and not line.lstrip().startswith("#"):
            terms.append(line.strip().lower().encode())
    return terms


def scan(label, data, terms):
    m = CANARY.search(data)
    if m:
        raise Reject("canary", f"{label} contains a canary at byte {m.start()}")
    low = data.lower()
    for t in terms:
        i = low.find(t)
        if i >= 0:
            raise Reject("denylist", f"{label} contains a denylisted term at byte {i}")


def tree_entry(git, ref, path):
    out = git.out("ls-tree", "-z", "--full-tree", ref, "--", path)
    for rec in out.split("\0"):
        if rec:
            meta, name = rec.split("\t", 1)
            if name == path:
                mode, typ, oid = meta.split()
                return mode, typ, oid
    return None


def read_sources(priv, ref, pairs):
    blobs = []
    for src, dst in pairs:
        e = tree_entry(priv, ref, src)
        if e is None:
            raise Reject("source-missing", f"source '{src}' is not a file in the private tree at {ref}")
        mode, typ, oid = e
        if mode == "120000":
            raise Reject("source-symlink", f"source '{src}' is a symbolic link")
        if typ != "blob" or mode not in FILE_MODES:
            raise Reject("source-not-file", f"source '{src}' is a {typ} (mode {mode}), not a regular file")
        blobs.append((src, dst, mode, oid, priv.run("cat-file", "blob", oid).stdout))
    return blobs


def check_destination(pub, base, dst):
    parts = dst.split("/")
    for i in range(1, len(parts)):
        e = tree_entry(pub, base, "/".join(parts[:i]))
        if e and e[1] != "tree":
            raise Reject("destination-symlink" if e[0] == "120000" else "destination-not-file",
                         f"destination '{dst}' passes through '{'/'.join(parts[:i])}', which is not a directory (mode {e[0]})")
    e = tree_entry(pub, base, dst)
    if e and (e[1] != "blob" or e[0] not in FILE_MODES):
        raise Reject("destination-symlink" if e[0] == "120000" else "destination-not-file",
                     f"destination '{dst}' exists in the public base as mode {e[0]}, not a regular file")


def check_clones(priv, pub, private_path, public_path):
    rp, rq = os.path.realpath(private_path), os.path.realpath(public_path)
    if rp == rq or rq.startswith(rp + os.sep) or rp.startswith(rq + os.sep):
        raise Reject("wrong-clone", "the public clone and the private clone overlap")
    if pub.out("config", "--get", "factory.private", check=False).strip() == "true":
        raise Reject("wrong-clone", "the public clone is configured as a private clone (factory.private=true)")
    if os.path.lexists(os.path.join(rq, "private")):
        raise Reject("wrong-clone", "the public clone has a private/ path in its working tree")
    urls = set(pub.out("config", "--get-regexp", r"^remote\..*\.url$", check=False).split()[1::2])
    own = priv.out("config", "--get", "remote.origin.url", check=False).strip()
    if urls & {rp, private_path, own} - {""}:
        raise Reject("wrong-clone", "a remote of the public clone points at the private clone or its origin")


def promote(a):
    identity = []
    if a.name:
        identity += ["-c", f"user.name={a.name}"]
    if a.email:
        identity += ["-c", f"user.email={a.email}"]
    priv, pub = Git(a.private), Git(a.public, identity)
    pairs = parse_request(open(a.request, encoding="utf-8").read())
    for src, dst in pairs:
        check_path(src, "source")
        check_path(dst, "destination")
    dsts = [d for _, d in pairs]
    if len(set(d.casefold() for d in dsts)) != len(dsts):
        raise Reject("duplicate-destination", "two entries share a destination")
    terms = load_denylist(a.denylist)
    for label, text in [("title", a.title), ("ai-use trailer", a.ai_use), ("branch name", a.branch)] + [(f"destination path '{d}'", d) for d in dsts]:
        scan(label, text.encode(), terms)
    for label, text in (("title", a.title), ("ai-use trailer", a.ai_use), ("branch name", a.branch)):
        if "private/" in text.casefold() or any(s in text for s, _ in pairs):
            raise Reject("private-path", f"{label} names a private path")
    check_clones(priv, pub, a.private, a.public)
    blobs = read_sources(priv, a.source_ref, pairs)
    for src, dst, _, _, data in blobs:
        scan(f"content for '{dst}'", data, terms)

    if pub.run("rev-parse", "--verify", "-q", f"refs/heads/{a.branch}", check=False).returncode == 0:
        raise Reject("request-format", f"branch '{a.branch}' already exists in the public clone")
    if pub.out("status", "--porcelain", "--untracked-files=all", "--ignored=no"):
        raise Reject("outside-request", "the public clone has staged, modified or untracked files that are not in the request")
    if a.fetch:
        pub.run("fetch", "-q", a.fetch)
    base = pub.out("rev-parse", "--verify", f"{a.base}^{{commit}}").strip()
    if tree_entry(pub, base, "private"):
        raise Reject("wrong-clone", "the public base contains a private/ path")
    for dst in dsts:
        check_destination(pub, base, dst)

    start = pub.out("symbolic-ref", "-q", "--short", "HEAD", check=False).strip() or pub.out("rev-parse", "HEAD").strip()
    pub.run("checkout", "-q", "-b", a.branch, base)
    made = []
    try:
        for src, dst, mode, oid, data in blobs:
            if pub.out("hash-object", "--no-filters", "--stdin", data=data).strip() != oid:
                raise Reject("exactness", f"blob for '{dst}' differs from the private blob")
            pub.run("update-index", "--add", "--info-only", "--cacheinfo", f"{mode},{oid},{dst}")
            full = os.path.join(a.public, dst)
            d = os.path.dirname(full)
            while not os.path.lexists(d):
                made.append(d)
                d = os.path.dirname(d)
            os.makedirs(os.path.dirname(full), exist_ok=True)
            for i in range(1, len(dst.split("/"))):
                if os.path.islink(os.path.join(a.public, *dst.split("/")[:i])):
                    raise Reject("destination-symlink", f"'{dst}' passes through a symbolic link in the working tree")
            fd = os.open(full, os.O_WRONLY | os.O_CREAT | os.O_TRUNC | os.O_NOFOLLOW, 0o644)
            with os.fdopen(fd, "wb") as f:
                f.write(data)
            os.chmod(full, 0o755 if mode == "100755" else 0o644)
        staged = set(filter(None, pub.out("diff", "--cached", "--name-only", "-z", "--no-renames", base).split("\0")))
        if not staged:
            raise Reject("request-format", "every requested file is already identical in the public base")
        if not staged <= set(dsts):
            raise Reject("outside-request", f"staged paths outside the request: {sorted(staged - set(dsts))}")
        dirty = [l for l in pub.out("status", "--porcelain", "--untracked-files=all").splitlines() if l[:2] not in ("A ", "M ")]
        if dirty:
            raise Reject("outside-request", f"working tree differs from the staged promotion: {dirty}")
        r = subprocess.run([sys.executable, "-I", "factory/checks/check.py", "--staged"], cwd=a.public,
                           capture_output=True, text=True)
        if r.returncode != 0:
            raise Reject("class-check", "factory/checks/check.py --staged failed:\n" + r.stdout + r.stderr)
        for _, dst, _, oid, data in blobs:
            if pub.out("hash-object", "-w", "--no-filters", "--stdin", data=data).strip() != oid:
                raise Reject("exactness", f"blob for '{dst}' differs from the private blob")
        body = "\n".join(["Destinations:"] + [f"- {d}" for d in sorted(staged)])
        with tempfile.NamedTemporaryFile("w", delete=False, suffix=".msg") as f:
            f.write(f"{a.title}\n\n{body}\n")
            msg = f.name
        try:
            pub.run("commit", "-q", "-s", "-F", msg, "--trailer", a.ai_use)
        finally:
            os.unlink(msg)
    except BaseException:
        pub.run("reset", "-q", "--hard", base, check=False)
        pub.run("checkout", "-q", start, check=False)
        pub.run("branch", "-q", "-D", a.branch, check=False)
        for d in sorted(set(made), key=len, reverse=True):
            if os.path.isdir(d) and not os.listdir(d):
                os.rmdir(d)
        raise
    commit = pub.out("rev-parse", "HEAD").strip()
    print(f"PROMOTED {commit} on {a.branch} (base {base}): {len(staged)} file(s)")
    for d in sorted(staged):
        print(f"  {d}")


def main(argv):
    p = argparse.ArgumentParser(description="Gated promotion (E003)")
    p.add_argument("--request", required=True)
    p.add_argument("--private", required=True)
    p.add_argument("--public", required=True)
    p.add_argument("--denylist", required=True)
    p.add_argument("--branch", required=True)
    p.add_argument("--ai-use", required=True, help="AI-use trailer, e.g. 'Assisted-by: <tool/model>'")
    p.add_argument("--title", default="Promote content from the private repository")
    p.add_argument("--base", default="origin/main")
    p.add_argument("--fetch", default="origin", help="remote to fetch before branching; '' to skip")
    p.add_argument("--source-ref", default="HEAD")
    p.add_argument("--name")
    p.add_argument("--email")
    a = p.parse_args(argv)
    if not re.fullmatch(r"[A-Za-z][A-Za-z-]*: .+", a.ai_use):
        print("REJECT request-format: --ai-use must be a trailer such as 'Assisted-by: <tool/model>'", file=sys.stderr)
        return 2
    try:
        promote(a)
    except Reject as e:
        print(f"REJECT {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
