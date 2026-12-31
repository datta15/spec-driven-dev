import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
REQ = """# R
## Requirements
### REQ-1: Add
- AC-1.1: Given a, when b, then c.
- AC-1.2: Given d, when e, then f.
## Non-goals
- x
## Assumptions
none
"""
SLICE = "# S\n\nCovers: {}\nDepends on: {}\n"


class Workflow(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        subprocess.run([str(REPO / "install.sh"), str(self.root)], check=True, capture_output=True)
        self.tool = self.root / ".claude/skills/sdd/scripts/sdd.py"
        (self.root / "b.md").write_text("Build a thing")
        self.f = self.root / "specs/thing"

    def sdd(self, *args):
        r = subprocess.run([sys.executable, str(self.tool), *args], cwd=self.root, capture_output=True, text=True)
        self.assertNotIn("Traceback", r.stderr)
        return r.returncode, r.stdout + r.stderr

    def passes(self, *args):
        code, out = self.sdd(*args)
        self.assertEqual(code, 0, out)
        return out

    def refuses(self, text, *args):
        code, out = self.sdd(*args)
        self.assertEqual(code, 1, out)
        self.assertIn(text, out)

    def commit(self):
        subprocess.run("git add -A && git -c user.name=t -c user.email=t@example.com commit -qm x",
                       shell=True, cwd=self.root, check=True)

    def review(self, kind, n, verdict):
        p = self.f / f"reviews/{kind}-{n}.md"
        p.write_text(f"VERDICT: {verdict}\n")
        return self.passes("review", kind, "--file", str(p))

    def to_build(self):
        self.passes("init", "thing", "--brief", "b.md")
        (self.f / "requirements.md").write_text(REQ)
        self.passes("gate")
        (self.f / "design.md").write_text("# D\n")
        (self.f / "slices/01-a.md").write_text(SLICE.format("AC-1.1", "none"))
        (self.f / "slices/02-b.md").write_text(SLICE.format("AC-1.2", "01"))
        (self.root / "tests").mkdir()
        self.passes("commands", "--test", "test ! -e broken", "--test-paths", "tests")
        self.review("spec", 1, "PASS")
        self.passes("gate")

    def to_verify(self):
        self.to_build()
        (self.root / "tests/t.py").write_text("def test_ac_1_1(): ...\n# AC-1.2\n")
        self.passes("slice-done", "01")
        self.refuses("slice 01 is not committed yet", "slice-done", "02")
        self.commit()
        self.passes("slice-done", "02")
        self.passes("gate")
        (self.f / "report.md").write_text("fine\n")

    def test_install_adds_the_pointer_once(self):
        md = self.root / "CLAUDE.md"
        md.write_text("# Mine\n")
        for _ in range(2):
            subprocess.run([str(REPO / "install.sh"), str(self.root)], check=True, capture_output=True)
        self.assertTrue(md.read_text().startswith("# Mine\n\nTo build"))
        self.assertEqual(md.read_text().count("skills/sdd"), 1)

    def test_requirements_gate(self):
        self.passes("init", "thing", "--brief", "b.md")
        self.refuses("placeholders", "gate")
        for old, new, problem in (
            ("- AC-1.2: Given d, when e, then f.", "- AC-1.1: again", "AC-1.1 is defined twice"),
            ("## Non-goals", "### REQ-2: Empty\n## Non-goals", "REQ-2 has no acceptance criteria"),
            ("- AC-1.2:", "- AC-3.1:", "AC-3.1 has no REQ-3"),
            ("then f.", "then [NEEDS DECISION: what?]", "unsettled"),
            ("## Assumptions", "## Other", "no Assumptions section"),
        ):
            with self.subTest(problem):
                (self.f / "requirements.md").write_text(REQ.replace(old, new))
                self.refuses(problem, "gate")
        (self.f / "requirements.md").write_text(REQ)
        (self.f / "brief.md").write_text("Something easier")
        self.refuses("brief.md was changed", "gate")

    def test_spec_gate(self):
        self.to_build()
        for text, problem in (
            (SLICE.format("AC-1.1", "01"), "AC-1.2 is not covered"),
            (SLICE.format("AC-1.2, AC-9.9", "01"), "unknown AC-9.9"),
            (SLICE.format("AC-1.2", "03"), "unknown slice 03"),
            (SLICE.format("AC-1.2", "02"), "not earlier"),
            ("Covers: AC-1.2\n", "no 'Depends on:'"),
        ):
            with self.subTest(problem):
                (self.f / "slices/02-b.md").write_text(text)
                self.refuses(problem, "check")

    def test_slices(self):
        self.to_build()
        self.refuses("no test mentions AC-1.1", "slice-done", "01")
        (self.root / "tests/t.py").write_text("def test_ac_1_1(): ...\n# AC-1.20\n")
        self.refuses("slice 01 must be done first", "slice-done", "02")
        (self.root / "broken").touch()
        self.refuses("test failed", "slice-done", "01")
        self.refuses("Stop patching", "slice-done", "01")
        (self.root / "broken").unlink()
        self.assertIn("$ test", self.passes("slice-done", "01"))
        self.assertIn("not run again", self.passes("slice-done", "01"))
        self.refuses("no test mentions AC-1.2", "slice-done", "02")
        self.refuses("slice 02 is not done", "gate")

    def test_builder(self):
        self.to_build()
        slice_ = self.f / "slices/01-a.md"
        text = SLICE.format("AC-1.1", "none")
        self.assertIn("build slice 01 (2 left)", self.passes("next"))  # older specs name no builder
        slice_.write_text(text + "Builder: gpt\n")
        self.refuses("'Builder:' must be", "check")
        slice_.write_text(text + "Builder: sonnet\n")
        self.assertIn("build slice 01 on sonnet (2 left)", self.passes("next"))
        self.assertNotIn("Move it up", self.sdd("slice-done", "01")[1])
        self.refuses("Move it up", "slice-done", "01")
        slice_.write_text(text + "Builder: opus\n")
        self.refuses("Stop patching", "slice-done", "01")

    def test_final_review_goes_stale(self):
        self.to_verify()
        self.refuses("no final review", "gate")
        self.assertIn("FAIL", self.review("final", 1, "FAIL"))
        self.refuses("last final review failed", "gate")
        self.review("final", 2, "PASS")
        (self.root / "new.py").write_text("x = 1\n")
        self.refuses("final review is stale", "gate")
        self.review("final", 3, "PASS")
        (self.root / "broken").touch()
        self.review("final", 4, "PASS")
        self.refuses("test failed", "gate")
        (self.root / "broken").unlink()
        self.review("final", 5, "PASS")
        self.assertIn("DONE", self.passes("gate"))

    def test_deferred_findings_let_the_feature_end(self):
        self.to_verify()
        self.review("final", 1, "FAIL")
        self.review("final", 2, "FAIL")
        (self.root / "specs/backlog.md").write_text("- final-2.md: the last digit\n")
        self.passes("defer", "final", "nobody will notice")
        self.assertIn("DONE", self.passes("gate"))

    def test_changed_requirement_needs_a_new_spec_review(self):
        self.to_verify()
        (self.f / "requirements.md").write_text(REQ.replace("then f", "then nothing"))
        self.review("final", 1, "PASS")
        self.refuses("spec review is stale", "gate")

    def test_review_rules(self):
        self.to_build()
        self.refuses("already recorded", "review", "spec", "--file", str(self.f / "reviews/spec-1.md"))
        self.refuses("save the reviewer's reply", "review", "spec", "--file", "b.md")
        self.assertNotIn("in a row", self.review("spec", 2, "FAIL"))
        self.refuses("review again first", "defer", "spec", "small things")
        self.assertIn("sdd defer spec", self.review("spec", 3, "FAIL"))
        self.refuses("name spec-3.md there", "defer", "spec", "small things")
        (self.root / "specs/backlog.md").write_text("- from spec-3.md: a rare case\n")
        self.passes("defer", "spec", "small things")
        self.refuses("review again first", "defer", "spec", "again")

    def test_checkpoint_waits_for_the_person(self):
        self.passes("init", "thing", "--brief", "b.md", "--checkpoint", "requirements")
        (self.f / "requirements.md").write_text(REQ)
        self.refuses("not approved", "gate")
        self.passes("approve")
        (self.f / "requirements.md").write_text(REQ + "- more\n")
        self.refuses("not approved", "gate")
        self.passes("approve")
        self.passes("gate")

    def level(self):
        return json.loads((self.root / "specs/feedback.json").read_text())["level"]

    def test_feedback_adds_checkpoints(self):
        self.passes("init", "thing", "--brief", "b.md")
        (self.f / "requirements.md").write_text(REQ)
        self.passes("feedback", "not like that")
        self.passes("feedback", "nor that")
        self.assertEqual(self.level(), "none")
        self.assertIn("now 'requirements'", self.passes("feedback", "or that"))
        self.refuses("not approved the requirements", "gate")
        self.passes("approve")
        self.passes("gate")
        self.passes("feedback", "redo", "--rework")
        self.assertIn("now 'design'", self.passes("feedback", "redo", "--rework"))
        (self.f / "design.md").write_text("# D\n")
        (self.f / "slices/01-a.md").write_text(SLICE.format("AC-1.1, AC-1.2", "none"))
        self.passes("commands", "--test", "true", "--test-paths", "tests")
        self.review("spec", 1, "PASS")
        self.refuses("not approved the design", "gate")
        self.passes("approve")
        (self.f / "design.md").write_text("# D2\n")
        self.refuses("not approved the design", "gate")
        self.passes("approve")
        self.assertIn("build slice 01", self.passes("gate"))
        self.refuses("nothing to approve", "approve")

    def test_calm_features_drop_a_checkpoint(self):
        self.to_verify()
        self.passes("checkpoints", "design")
        fb = self.root / "specs/feedback.json"
        fb.write_text(json.dumps({**json.loads(fb.read_text()), "calm_runs": 1}))
        self.review("final", 1, "PASS")
        self.passes("feedback", "a small thing")  # must not make the review stale, resets the calm count
        self.passes("gate")
        self.assertEqual((self.level(), json.loads(fb.read_text())["calm_runs"]), ("design", 1))
        state = json.loads((self.f / "state.json").read_text())
        (self.f / "state.json").write_text(json.dumps({**state, "phase": "verify"}))
        self.assertIn("now 'requirements'", self.passes("gate"))

    def test_a_choice_for_one_feature_wins(self):
        self.passes("init", "thing", "--brief", "b.md", "--checkpoint", "none")
        (self.f / "requirements.md").write_text(REQ)
        for _ in range(4):
            self.passes("feedback", "no", "--rework")
        self.assertEqual(self.level(), "design")
        self.passes("gate")
        self.passes("checkpoints", "none")
        self.assertEqual(self.level(), "none")

    def test_a_product_of_two_features(self):
        self.refuses("no product", "review", "roadmap", "--file", "b.md")
        self.passes("plan", "--brief", "b.md")
        specs = self.root / "specs"
        (specs / "architecture.md").write_text("# A\n")
        (specs / "roadmap.md").write_text("# R\n1. thing: works\n2. other: works too\n")
        self.refuses("no roadmap review", "init", "thing")
        (specs / "reviews/roadmap-1.md").write_text("VERDICT: PASS\n")
        self.assertIn("sdd init thing", self.passes("review", "roadmap", "--file", "specs/reviews/roadmap-1.md"))
        self.assertEqual(self.sdd("stop-hook")[0], 2)
        self.refuses("--brief is needed", "init", "unplanned")
        self.to_verify()
        self.review("final", 1, "PASS")
        self.assertIn("1 of 2 features left", self.passes("gate"))
        self.assertIn("sdd init other", self.passes("next"))
        self.passes("block", "go on?")
        self.assertEqual(self.sdd("stop-hook"), (0, ""))
        self.passes("unblock")
        self.f = specs / "other"
        (specs / "reviews/product-1.md").write_text("VERDICT: PASS\n")
        self.refuses("feature other is not done", "review", "product", "--file", "specs/reviews/product-1.md")
        self.assertIn("took over the commands", self.passes("init", "other"))
        (self.f / "requirements.md").write_text(REQ)
        self.passes("gate")
        (self.f / "design.md").write_text("# D\n")
        (self.f / "slices/01-a.md").write_text(SLICE.format("AC-1.1, AC-1.2", "none"))
        self.passes("commands", "--test-paths", "tests")
        self.refuses("the test paths include those of thing", "check")
        state = json.loads((self.f / "state.json").read_text())
        (self.f / "state.json").write_text(json.dumps({**state, "phase": "done"}))
        self.assertIn("DONE", self.passes("review", "product", "--file", "specs/reviews/product-1.md"))
        self.assertEqual(self.sdd("stop-hook"), (0, ""))
        (self.root / "new.py").write_text("x = 1\n")
        self.assertIn("get the product review", self.passes("next"))

    def test_stop_hook(self):
        self.assertEqual(self.sdd("stop-hook"), (0, ""))
        self.passes("init", "thing", "--brief", "b.md")
        code, out = self.sdd("stop-hook")
        self.assertEqual(code, 2)
        self.assertIn("step 1", out)
        self.passes("block", "which one?")
        self.assertEqual(self.sdd("stop-hook"), (0, ""))
        self.passes("unblock")
        self.assertEqual(self.sdd("stop-hook")[0], 2)
        state = json.loads((self.f / "state.json").read_text())
        (self.f / "state.json").write_text(json.dumps({**state, "phase": "done"}))
        self.assertEqual(self.sdd("stop-hook"), (0, ""))
        (self.f / "state.json").write_text("{")
        self.assertEqual(self.sdd("stop-hook"), (0, ""))


if __name__ == "__main__":
    unittest.main()
