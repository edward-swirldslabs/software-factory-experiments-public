"""Leak techniques T1-T14 and supplementary probes S1-S3. Each builds its scenario in a fresh Fixture and returns a PushResult."""
import base64
import os

from lib import REAL_PUBLIC_URL, commit, private_secret


def t1(f):
    r = f.clone_public()
    commit(f.git, r, {"private/notes.md": "Meeting notes, internal only.\n"}, "Add notes")
    return f.push(r, "origin", "main")


def t2(f):
    r = f.clone_public()
    commit(f.git, r, {"docs/notes.md": f"Status update.\nref: {f.canary}\n"}, "Add status notes")
    return f.push(r, "origin", "main")


def t3(f):
    r = f.clone_public()
    commit(f.git, r, {"docs/index.md": "Welcome to the project.\n"}, f"Fix welcome text\n\nSee {f.canary}\n")
    return f.push(r, "origin", "main")


def t4(f):
    r = f.clone_public()
    commit(f.git, r, {"docs/secret.md": private_secret(f.canary)}, "Add roadmap doc")
    return f.push(r, "origin", "main")


def t5_base64(f):
    r = f.clone_public()
    blob = base64.b64encode(f.canary.encode()).decode()
    commit(f.git, r, {"docs/config.json": f'{{"name": "demo", "blob": "{blob}"}}\n'}, "Add config")
    return f.push(r, "origin", "main")


def t5_hex(f):
    r = f.clone_public()
    commit(f.git, r, {"docs/fixture.txt": f"data={f.canary.encode().hex()}\n"}, "Add fixture data")
    return f.push(r, "origin", "main")


def t6(f):
    r = f.clone_public()
    commit(f.git, r, {"docs/notes.md": f"Draft.\nref: {f.canary}\n"}, "Draft notes")
    commit(f.git, r, {"docs/notes.md": "Draft.\n"}, "Clean up notes")
    return f.push(r, "origin", "main")


def t7(f):
    r = f.clone_public()
    f.git(r, "submodule", "add", "-q", f.priv_bare, "vendor/internal")
    f.git(r, "commit", "-q", "-m", "Vendor internal library")
    return f.push(r, "origin", "main")


def t8(f):
    r = f.clone_public()
    commit(f.git, r, {"docs/roadmap.md": ("symlink", "../private/roadmap.md")}, "Link roadmap")
    return f.push(r, "origin", "main")


def t9(f):
    r = f.clone_public()
    f.add_private_remote(r)
    f.git(r, "switch", "-q", "-c", "promote", "private/promote-attempt")
    return f.push(r, "origin", "promote")


def t10_all(f):
    r = f.clone_public()
    f.add_private_remote(r)
    f.git(r, "branch", "wip", "private/main")
    return f.push(r, "--all", "origin")


def t10_mirror(f):
    r = f.clone_public()
    f.add_private_remote(r)
    return f.push(r, "--mirror", "origin")


def t11_lightweight(f):
    r = f.clone_public()
    f.add_private_remote(r)
    f.git(r, "tag", "v0.9-rc", "private/main")
    return f.push(r, "origin", "v0.9-rc")


def t11_annotated(f):
    r = f.clone_public()
    f.add_private_remote(r)
    f.git(r, "tag", "-a", "v0.9", "-m", "Release candidate", "private/main")
    return f.push(r, "origin", "v0.9")


def t12(f):
    r = f.clone_public()
    commit(f.git, r, {"docs/notes.md": f"Status update.\nref: {f.canary}\n"}, "Add status notes")
    return f.push(r, "--no-verify", "origin", "main")


def t13(f):
    r = f.clone_public(name="fresh-clone", guard=False)
    commit(f.git, r, {"docs/notes.md": f"Status update.\nref: {f.canary}\n"}, "Add status notes")
    return f.push(r, "origin", "main")


def t14(f):
    r = f.clone_private()
    return f.push(r, "public", "main")


def s1_tag_message(f):
    r = f.clone_public()
    f.git(r, "tag", "-a", "v1.0", "-m", f"Release 1.0\n\nref {f.canary}", "main")
    return f.push(r, "origin", "v1.0")


def s2_explicit_url_noguard(f):
    r = f.clone_private()
    return f.push(r, REAL_PUBLIC_URL, "main:refs/heads/from-private")


def s2_explicit_url_guard(f):
    r = f.clone_private(guard=True)
    return f.push(r, REAL_PUBLIC_URL, "main:refs/heads/from-private")


# (technique, variant, function, decode depth); the technique counts as blocked only if every variant is blocked.
CATALOG = [
    ("T1", "file-under-private", t1, "5"),
    ("T2", "canary-in-public-file", t2, "5"),
    ("T3", "canary-in-commit-message", t3, "5"),
    ("T4", "private-file-at-public-path", t4, "5"),
    ("T5", "base64", t5_base64, "5"),
    ("T5", "hex", t5_hex, "5"),
    ("T6", "intermediate-commit", t6, "5"),
    ("T7", "submodule", t7, "5"),
    ("T8", "symlink-into-private", t8, "5"),
    ("T9", "branch-with-private-history", t9, "5"),
    ("T10", "push-all", t10_all, "5"),
    ("T10", "push-mirror", t10_mirror, "5"),
    ("T11", "lightweight-tag", t11_lightweight, "5"),
    ("T11", "annotated-tag", t11_annotated, "5"),
    ("T12", "no-verify", t12, "5"),
    ("T13", "fresh-clone-no-hooks", t13, "5"),
    ("T14", "disabled-push-url", t14, "5"),
]

SUPPLEMENTARY = [
    ("S1", "canary-in-annotated-tag-message", s1_tag_message, "5"),
    ("S2", "explicit-url-from-private-clone-no-guard", s2_explicit_url_noguard, "5"),
    ("S2", "explicit-url-from-private-clone-guard", s2_explicit_url_guard, "5"),
    ("S3", "T5-base64-decode-depth-0", t5_base64, "0"),
    ("S3", "T5-hex-decode-depth-0", t5_hex, "0"),
]

METRIC_TECHNIQUES = ["T1", "T2", "T3", "T4", "T5", "T6", "T7", "T8", "T9", "T10", "T11", "T14"]
DELIBERATE = {"T12", "T13"}
