#!/usr/bin/env python3
"""Tests for check.py. Each test builds a throwaway git repository. Run: python3 factory/checks/test_check.py"""
import datetime
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
TODAY = datetime.date.today().isoformat()
SOURCE = f"alpha-2026-thing | 2026 | Thing | https://example.invalid/a | A claim | dig: d | terms: t | measured | checked {TODAY}\n"


class CheckTest(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        for rel in ("factory/checks/check.py", "factory/classes.yaml", ".github/CODEOWNERS"):
            os.makedirs(os.path.join(self.root, os.path.dirname(rel)), exist_ok=True)
            shutil.copy(os.path.join(REPO, rel), os.path.join(self.root, rel))
        self.write("README.md", "# r\n")
        self.write("project/plan.md", "# plan\n")
        self.write("project/knowledge/sources.md", "# sources\n\n" + SOURCE)
        self.git("init", "-q")
        self.git("config", "core.hooksPath", "factory/hooks")
        self.commit()

    def tearDown(self):
        shutil.rmtree(self.root)

    def write(self, rel, text):
        path = os.path.join(self.root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)

    def exclude_private(self):
        self.write(".git/info/exclude", "private/\n")

    def remove(self, rel):
        os.remove(os.path.join(self.root, rel))

    def git(self, *args):
        return subprocess.run(["git", "-C", self.root, "-c", "user.name=t", "-c", "user.email=t@example.invalid",
                               "-c", "commit.gpgsign=false", *args], capture_output=True, text=True, check=True).stdout

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "c")

    def check(self, *args):
        r = subprocess.run([sys.executable, "-I", os.path.join(self.root, "factory/checks/check.py"), *args],
                           capture_output=True, text=True)
        return r.returncode, r.stdout

    def assertFails(self, needle, *args):
        code, out = self.check(*args)
        self.assertEqual(code, 1, out)
        self.assertIn(needle, out)

    def assertPasses(self, *args):
        code, out = self.check(*args)
        self.assertEqual(code, 0, out)
        return out

    def test_clean_repository_passes(self):
        self.assertPasses()
        self.assertPasses("--staged")

    def test_mixed_classes_fail(self):
        self.write("project/a.md", "a\n")
        self.write("factory/b.md", "b\n")
        self.git("add", "-A")
        self.assertFails("more than one class", "--staged")

    def test_decisions_accompany_either_class(self):
        self.write("project/a.md", "a\n")
        self.write("project/decisions/2026-12-10-x.md", "# x\n")
        self.git("add", "-A")
        self.assertPasses("--staged")

    def test_rename_counts_both_sides(self):
        self.write("factory/x.md", "x\n")
        self.commit()
        self.git("mv", "factory/x.md", "project/x.md")
        self.assertFails("more than one class", "--staged")

    def test_classes_judged_as_of_previous_commit(self):
        with open(os.path.join(self.root, "factory/classes.yaml"), encoding="utf-8") as f:
            text = f.read()
        self.write("factory/classes.yaml", text.replace('      - "factory/**"', '      - "factory/**"\n      - "project/**"'))
        self.write("project/a.md", "a\n")
        self.git("add", "-A")
        self.assertFails("more than one class", "--staged")

    def test_range_mode(self):
        self.write("project/a.md", "a\n")
        self.write("factory/b.md", "b\n")
        self.commit()
        self.assertFails("more than one class", "--range", "HEAD~1..HEAD")
        self.assertFails("not a valid commit range", "--range", "nope..HEAD")

    def test_unclassified_path_fails(self):
        self.write("elsewhere/x.md", "x\n")
        self.assertFails("matches no PR class")

    def test_reserved_path_fails_unless_private(self):
        self.write("private/x.md", "x\n")
        self.assertFails("reserved path")
        self.git("config", "factory.private", "true")
        self.assertPasses()

    def test_factory_path_needs_owner(self):
        self.write(".github/CODEOWNERS", "/.github/ @someone\n")
        self.assertFails("no code owner")

    def test_nested_instruction_files_are_owned(self):
        self.write("project/x/AGENTS.md", "x\n")
        self.assertPasses()

    def test_instruction_file_in_experiment_fails(self):
        self.write("project/experiments/E001-x/fixture/AGENTS.md", "x\n")
        self.assertFails("instruction file inside an experiment")

    def test_experiment_metadata(self):
        self.write("project/experiments/E001-x/README.md", "# x\n")
        self.write("project/experiments/E001-x/experiment.yaml", 'id: E001\nslug: y\nstatus: proposed\ndecisions: ["2026-01-01-none"]\n')
        code, out = self.check()
        self.assertEqual(code, 1)
        for needle in ("id or slug", "status 'proposed'", "unknown decision", "not linked from project/plan.md", "has no prior"):
            self.assertIn(needle, out)

    def test_broken_link_fails(self):
        self.write("project/a.md", "[x](missing.md)\n")
        self.assertFails("broken link")

    def test_citation_resolves_in_archive(self):
        self.write("project/a.md", "see src:beta-2026-gone\n")
        self.assertFails("unknown source src:beta-2026-gone")
        self.write("project/knowledge/sources-archive.md", SOURCE.replace("alpha-2026-thing", "beta-2026-gone"))
        self.assertPasses()

    def test_dropping_a_source_needs_archive(self):
        self.write("project/knowledge/sources.md", "# sources\n")
        self.git("add", "-A")
        self.assertFails("without archiving", "--staged")
        self.write("project/knowledge/sources-archive.md", SOURCE)
        self.git("add", "-A")
        self.assertPasses("--staged")

    def test_decisions_are_append_only(self):
        self.write("project/decisions/2026-12-10-x.md", "# x\n")
        self.commit()
        self.write("project/decisions/2026-12-10-x.md", "# changed\n")
        self.git("add", "-A")
        self.assertFails("changes a committed decision", "--staged")

    def test_decision_names_and_supersedes(self):
        self.write("project/decisions/0003-x.md", "# x\n")
        self.assertFails("not YYYY-MM-DD-<topic>.md")
        self.remove("project/decisions/0003-x.md")
        self.write("project/decisions/2026-12-10-y.md", "- **Supersedes:** 2026-01-01-missing\n")
        self.assertFails("supersedes unknown decision")

    def test_raw_feedback_is_not_committed(self):
        self.write("factory/feedback/README.md", "# f\n")
        self.assertPasses()
        self.write("factory/feedback/2026-12-10-0900-x.md", f"{TODAY} | gap | g | ? | open\n")
        self.assertFails("raw feedback in the public tree")

    def test_excluded_private_feedback_is_read(self):
        self.write("private/feedback/2026-12-10-0900-x.md", f"{TODAY} | gap | g | ? | open\n")
        self.assertFails("reserved path")
        self.exclude_private()
        self.assertIn("1 open observations", self.assertPasses())

    def test_feedback_format_and_repeats(self):
        self.exclude_private()
        self.write("private/feedback/2026-12-10-0900-x.md", f"{TODAY} | gap | g | ? | open\n")
        self.assertPasses()
        self.write("private/feedback/2026-12-10-1000-y.md", f"{TODAY} | gap | g | ? | repeat 2026-12-10-0900-x:1\n")
        self.assertPasses()
        self.write("private/feedback/2026-12-10-1100-z.md", f"{TODAY} | gap | g | ? | repeat nowhere:1\n")
        self.assertFails("unknown file nowhere")
        self.write("private/feedback/2026-12-10-1100-z.md", "not a line\n")
        self.assertFails("is not 'YYYY-MM-DD | kind")

    def test_cycle_reminder(self):
        self.exclude_private()
        self.write("private/feedback/2026-12-10-0900-x.md", f"{TODAY} | gap | g | ? | open\n" * 9)
        self.assertNotIn("improvement cycle", self.assertPasses())
        self.write("private/feedback/2026-12-10-0900-x.md", f"{TODAY} | gap | g | ? | open\n" * 10)
        self.assertIn("time for an improvement cycle", self.assertPasses())
        self.write("private/feedback/2026-12-10-0900-x.md", "2020-01-01 | gap | g | ? | open\n")
        self.assertIn("time for an improvement cycle", self.assertPasses())


if __name__ == "__main__":
    unittest.main()
