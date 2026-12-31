#!/usr/bin/env python3
"""Checks and state for the sdd workflow. Standard library only, Python 3.9+.

It checks facts: IDs, coverage, order, test results, stale reviews. Whether the
specs are any good is for the reviewers to judge.
"""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

PHASES = ["requirements", "design", "build", "verify", "done"]
MAX_REVIEWS = 3
CHECKPOINTS = ["none", "requirements", "design"]  # each level includes the ones before it
RAISE_AT = 3  # feedback points in one feature; a correction is 1, one that causes rework 2
CALM_RUNS = 2  # features in a row with at most one point before a checkpoint is dropped
TEMPLATES = Path(__file__).resolve().parent.parent / "templates"
AC_DEF = re.compile(r"^\s*[-*]\s+\**AC-(\d+\.\d+)\**\s*:(.*)$", re.M)
REQ_DEF = re.compile(r"^#+\s+REQ-(\d+)\b", re.M)
AC_REF = re.compile(r"AC[-_](\d+)[._](\d+)(?!\d)", re.I)


class SddError(Exception):
    pass


def git(root, *args):
    return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)


def find_root():
    r = git(Path.cwd(), "rev-parse", "--show-toplevel")
    if r.returncode:
        raise SddError("not inside a git repository")
    return Path(r.stdout.strip())


def sha(*chunks):
    h = hashlib.sha256()
    for c in chunks:
        h.update(hashlib.sha256(c).digest())
    return h.hexdigest()[:16]


def strip_comments(text):
    return re.sub(r"<!--.*?-->", "", text, flags=re.S)


class Feedback:
    """What the person corrected so far, and how many checkpoints that has earned."""

    def __init__(self, root):
        self.path = root / "specs" / "feedback.json"
        self.data = {"level": "none", "points": 0, "calm_runs": 0, "entries": []}
        if self.path.exists():
            self.data.update(json.loads(self.path.read_text()))

    def save(self):
        self.path.parent.mkdir(exist_ok=True)
        self.path.write_text(json.dumps(self.data, indent=2, ensure_ascii=False) + "\n")

    def shift(self, by):
        i = CHECKPOINTS.index(self.data["level"]) + by
        self.data["level"] = CHECKPOINTS[max(0, min(i, len(CHECKPOINTS) - 1))]
        self.data["points"] = self.data["calm_runs"] = 0

    def add(self, feature, text, rework):
        """Returns True if this correction added a checkpoint."""
        self.data["entries"].append({"feature": feature, "said": text, "rework": rework})
        self.data["points"] += 2 if rework else 1
        self.data["calm_runs"] = 0
        before = self.data["level"]
        if self.data["points"] >= RAISE_AT:
            self.shift(+1)
        self.save()
        return self.data["level"] != before

    def feature_done(self):
        """Returns True if a calm stretch dropped a checkpoint."""
        before = self.data["level"]
        self.data["calm_runs"] = self.data["calm_runs"] + 1 if self.data["points"] <= 1 else 0
        self.data["points"] = 0
        if self.data["calm_runs"] >= CALM_RUNS:
            self.shift(-1)
        self.save()
        return self.data["level"] != before


class Feature:
    def __init__(self, root, folder):
        self.root, self.dir = root, folder
        self.state_path = folder / "state.json"
        self.state = json.loads(self.state_path.read_text())

    def save(self):
        self.state_path.write_text(json.dumps(self.state, indent=2) + "\n")

    @property
    def phase(self):
        return self.state["phase"]

    def read(self, name):
        p = self.dir / name
        return strip_comments(p.read_text()) if p.exists() else ""

    # Parsing

    def criteria(self):
        """{'1.1': text} in file order."""
        return {n: t.strip() for n, t in AC_DEF.findall(self.read("requirements.md"))}

    def slices(self):
        out = {}
        for p in sorted((self.dir / "slices").glob("*.md")):
            text = strip_comments(p.read_text())
            covers = re.search(r"^Covers:(.*)$", text, re.M)
            deps = re.search(r"^Depends on:(.*)$", text, re.M)
            out[p.stem.split("-")[0]] = {
                "path": p,
                "covers": [f"{a}.{b}" for a, b in AC_REF.findall(covers[1])] if covers else [],
                "deps": re.findall(r"\d+", deps[1]) if deps else None,
            }
        return out

    # Fingerprints: what a review was about

    def spec_print(self):
        return sha((self.dir / "requirements.md").read_bytes())

    def design_print(self):
        files = [self.dir / "requirements.md", self.dir / "design.md", *sorted((self.dir / "slices").glob("*.md"))]
        return sha(*[p.read_bytes() for p in files if p.exists()])

    def tree_print(self):
        listed = git(self.root, "ls-files", "-co", "--exclude-standard", "-z").stdout.split("\0")
        mine = self.dir.relative_to(self.root).as_posix()
        chunks = []
        for f in sorted(set(filter(None, listed))):
            if f in (f"{mine}/state.json", "specs/feedback.json") or f.startswith(f"{mine}/reviews/"):
                continue
            p = self.root / f
            if p.is_file():
                chunks += [f.encode(), p.read_bytes()]
        return sha(*chunks)

    # Checks: each returns a list of problems

    def check_placeholders(self, *names):
        out = []
        for n in names:
            text = self.read(n)
            if not text.strip():
                out.append(f"{n} is missing or empty")
            elif "<<fill" in text:
                out.append(f"{n} still has <<fill>> placeholders")
        return out

    def check_requirements(self):
        out = self.check_placeholders("requirements.md")
        if sha((self.dir / "brief.md").read_bytes()) != self.state["brief"]:
            out.append("brief.md was changed. Restore it: it is the person's own text")
        text = self.read("requirements.md")
        reqs = REQ_DEF.findall(text)
        acs = [n for n, _ in AC_DEF.findall(text)]
        out += [f"REQ-{r} is defined twice" for r in sorted({r for r in reqs if reqs.count(r) > 1})]
        out += [f"AC-{a} is defined twice" for a in sorted({a for a in acs if acs.count(a) > 1})]
        if not reqs:
            out.append("no requirements found (### REQ-1: name)")
        for r in dict.fromkeys(reqs):
            if not any(a.split(".")[0] == r for a in acs):
                out.append(f"REQ-{r} has no acceptance criteria (- AC-{r}.1: ...)")
        out += [f"AC-{a} has no REQ-{a.split('.')[0]}" for a in acs if a.split(".")[0] not in reqs]
        for n in re.findall(r"\[NEEDS DECISION[^\]]*\]?", text):
            out.append(f"unsettled: {n}")
        for h in ("Non-goals", "Assumptions"):
            if not re.search(rf"^##\s+{h}", text, re.M):
                out.append(f"requirements.md has no {h} section")
        return out

    def check_specs(self):
        out = self.check_requirements() + self.check_placeholders("design.md")
        slices, acs = self.slices(), self.criteria()
        if not slices:
            out.append("no slices in slices/")
        names = [p.stem.split("-")[0] for p in (self.dir / "slices").glob("*.md")]
        out += [f"two slices are numbered {n}" for n in sorted({n for n in names if names.count(n) > 1})]
        out += [f"slice {n}: the file name must start with a number" for n in slices if not n.isdigit()]
        for n, s in slices.items():
            out += self.check_placeholders(f"slices/{s['path'].name}")
            if not s["covers"]:
                out.append(f"slice {n} has no 'Covers:' line with acceptance criteria")
            if s["deps"] is None:
                out.append(f"slice {n} has no 'Depends on:' line")
            out += [f"slice {n} covers unknown AC-{a}" for a in s["covers"] if a not in acs]
            for d in s["deps"] or []:
                if d not in slices:
                    out.append(f"slice {n} depends on unknown slice {d}")
                elif d >= n:
                    out.append(f"slice {n} depends on {d}, which is not earlier")
        covered = {a for s in slices.values() for a in s["covers"]}
        out += [f"AC-{a} is not covered by any slice" for a in acs if a not in covered]
        if not self.state["commands"].get("test"):
            out.append("no test command registered (sdd commands --test ... --test-paths ...)")
        return out

    def check_review(self, kind):
        r = self.state["reviews"].get(kind)
        if not r:
            return [f"no {kind} review recorded"]
        if r["verdict"] != "PASS":
            return [f"the last {kind} review failed: fix its blocking findings and review again"]
        now = self.spec_print() if kind == "spec" else self.tree_print()
        what = "requirements.md" if kind == "spec" else "the code or specs"
        return [] if r["print"] == now else [f"the {kind} review is stale: {what} changed after it"]

    def check_tests_cite(self, acs):
        found, all_acs = set(), self.criteria()
        for tp in self.state["test_paths"]:
            p = self.root / tp
            for f in [p] if p.is_file() else p.rglob("*"):
                if f.is_file() and "__pycache__" not in f.parts and "node_modules" not in f.parts:
                    found |= {f"{a}.{b}" for a, b in AC_REF.findall(f.read_text(errors="ignore"))}
        return [
            f"no test mentions AC-{a}"
            for a in acs
            if a not in found and "[verify: inspect]" not in all_acs.get(a, "")
        ]

    def run_commands(self):
        out = []
        for name, cmd in self.state["commands"].items():
            print(f"$ {cmd}", flush=True)
            try:
                r = subprocess.run(cmd, shell=True, cwd=self.root, capture_output=True,
                                   text=True, errors="replace", timeout=1800)
            except subprocess.TimeoutExpired:
                out.append(f"{name} timed out after 30 minutes: {cmd}")
                continue
            if r.returncode:
                print((r.stdout + r.stderr)[-4000:])
                out.append(f"{name} failed (exit {r.returncode}): {cmd}")
        return out

    def open_slices(self):
        return [n for n in self.slices() if n not in self.state["slices_done"]]

    def checkpoint(self):
        """What the person chose for this feature, or else what their feedback has earned."""
        chosen = self.state["checkpoint"]
        return Feedback(self.root).data["level"] if chosen == "auto" else chosen

    def check_approval(self):
        if CHECKPOINTS.index(self.checkpoint()) < CHECKPOINTS.index(self.phase):
            return []
        now = self.spec_print() if self.phase == "requirements" else self.design_print()
        if self.state.get("approved", {}).get(self.phase) == now:
            return []
        return [f"the person has not approved the {self.phase}: block, ask, then run 'sdd approve' once they say yes"]

    def check_phase(self):
        """Problems that keep the current phase from ending."""
        if self.phase == "requirements":
            return self.check_requirements() or self.check_approval()
        if self.phase == "design":
            return self.check_specs() + self.check_review("spec") or self.check_approval()
        if self.phase == "build":
            return self.check_specs() + [f"slice {n} is not done" for n in self.open_slices()]
        if self.phase == "verify":
            out = (self.check_specs() + self.check_placeholders("report.md")
                   + [f"slice {n} is not done" for n in self.open_slices()]
                   + self.check_review("spec") + self.check_review("final")
                   + self.check_tests_cite(self.criteria()))
            return out or self.run_commands()  # the slow part only when the rest is fine
        return []

    def next_step(self):
        if self.state["blocked"]:
            return f"waiting for the person: {self.state['blocked']}"
        name = self.dir.name
        if self.phase == "build":
            todo = self.open_slices()
            return (f"[{name}] build slice {todo[0]} ({len(todo)} left), then: sdd slice-done {todo[0]}"
                    if todo else f"[{name}] all slices are done: run sdd gate")
        return {
            "requirements": f"[{name}] step 1: finish requirements.md, then: sdd gate",
            "design": f"[{name}] step 2: finish design.md and slices/, get the spec review, then: sdd gate",
            "verify": f"[{name}] step 4: write report.md, get the final review, then: sdd gate",
            "done": f"[{name}] DONE",
        }[self.phase]


def features(root):
    return [Feature(root, p.parent) for p in sorted((root / "specs").glob("*/state.json"))]


def current(root, name):
    fs = features(root)
    if name:
        fs = [f for f in fs if f.dir.name == name]
    else:
        fs = [f for f in fs if f.phase != "done"] or fs[-1:]
    if not fs:
        raise SddError("no such feature: start with 'sdd init'")
    if len(fs) > 1:
        raise SddError("several features are open, add --feature: " + ", ".join(f.dir.name for f in fs))
    return fs[0]


def fail(problems):
    print("NOT PASSED")
    for p in problems:
        print(f"- {p}")
    return 1


def cmd_init(root, a):
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", a.name):
        raise SddError("use lower case letters, digits and dashes for the feature name")
    brief = Path(a.brief)
    if not brief.is_file() or not brief.read_text().strip():
        raise SddError(f"brief not found or empty: {brief}")
    folder = root / "specs" / a.name
    if folder.exists():
        raise SddError(f"{folder} already exists: use 'sdd next' to resume")
    for sub in ("slices", "reviews"):
        (folder / sub).mkdir(parents=True)
    shutil.copyfile(brief, folder / "brief.md")
    for t in ("requirements.md", "design.md"):
        shutil.copyfile(TEMPLATES / t, folder / t)
    state = {"phase": "requirements", "checkpoint": a.checkpoint, "blocked": None,
             "brief": sha((folder / "brief.md").read_bytes()), "commands": {}, "test_paths": [],
             "slices_done": [], "failed_attempts": {}, "reviews": {}}
    (folder / "state.json").write_text(json.dumps(state, indent=2) + "\n")
    print(f"created {folder.relative_to(root)}")
    print(Feature(root, folder).next_step())


def cmd_gate(f, a):
    if f.state["blocked"]:
        return fail([f"blocked: {f.state['blocked']} (run 'sdd unblock' after the answer)"])
    problems = f.check_phase()
    if problems:
        return fail(problems)
    if f.phase != "done":
        f.state["phase"] = PHASES[PHASES.index(f.phase) + 1]
        if f.phase == "verify" and not (f.dir / "report.md").exists():
            shutil.copyfile(TEMPLATES / "report.md", f.dir / "report.md")
        f.save()
        if f.phase == "done" and Feedback(f.root).feature_done():
            print(f"Little feedback lately: checkpoints are now '{Feedback(f.root).data['level']}'. Tell the person.")
    print("PASSED\n" + f.next_step())


def cmd_check(f, a):
    checks = {"requirements": f.check_requirements, "design": f.check_specs}
    problems = checks.get(f.phase, f.check_phase)()
    if problems:
        return fail(problems)
    print("PASSED (nothing was advanced)")


def cmd_slice_done(f, a):
    if f.phase != "build":
        raise SddError(f"the phase is {f.phase}, not build")
    slices = f.slices()
    if a.slice not in slices:
        raise SddError(f"no slice {a.slice}, there is: {', '.join(slices)}")
    s = slices[a.slice]
    problems = [f"slice {d} must be done first" for d in s["deps"] or [] if d not in f.state["slices_done"]]
    problems += f.check_specs() + f.check_tests_cite(s["covers"])
    problems = problems or f.run_commands()
    if problems:
        n = f.state["failed_attempts"][a.slice] = f.state["failed_attempts"].get(a.slice, 0) + 1
        f.save()
        fail(problems)
        if n >= 3:
            print(f"Attempt {n} on this slice. Stop patching: re-read the slice and design.md, "
                  "correct the spec if it is wrong, or run 'sdd block'.")
        return 1
    if a.slice not in f.state["slices_done"]:
        f.state["slices_done"].append(a.slice)
    f.save()
    print("PASSED\n" + f.next_step())


def cmd_review(f, a):
    p = Path(a.file).resolve()
    if p.parent != (f.dir / "reviews").resolve() or not p.is_file():
        raise SddError(f"save the reviewer's reply in {f.dir / 'reviews'} first")
    if any(r["file"] == p.name for r in f.state.get("review_log", [])):
        raise SddError(f"{p.name} is already recorded: save each review under a new name")
    m = re.search(r"^\W*VERDICT:\W*(PASS|FAIL)\b", p.read_text(), re.M)
    if not m:
        raise SddError("the review has no 'VERDICT: PASS' or 'VERDICT: FAIL' line")
    print_ = f.spec_print() if a.kind == "spec" else f.tree_print()
    f.state["reviews"][a.kind] = {"verdict": m[1], "file": p.name, "print": print_}
    f.state.setdefault("review_log", []).append({"kind": a.kind, "file": p.name, "verdict": m[1]})
    f.save()
    print(f"recorded {a.kind} review: {m[1]}")
    streak = 0
    for r in reversed([r for r in f.state["review_log"] if r["kind"] == a.kind]):
        if r["verdict"] == "PASS":
            break
        streak += 1
    if streak >= MAX_REVIEWS:
        print(f"{streak} failed reviews in a row: run 'sdd block' and ask the person how to go on.")


def cmd_commands(f, a):
    for n in ("test", "lint", "typecheck", "build"):
        if getattr(a, n) is not None:
            f.state["commands"][n] = getattr(a, n)
    if a.test_paths:
        f.state["test_paths"] = a.test_paths
    f.save()
    print(json.dumps({"commands": f.state["commands"], "test_paths": f.state["test_paths"]}, indent=2))


def cmd_approve(f, a):
    if f.phase not in ("requirements", "design"):
        raise SddError(f"nothing to approve in the {f.phase} phase")
    f.state.setdefault("approved", {})[f.phase] = f.spec_print() if f.phase == "requirements" else f.design_print()
    f.state["blocked"] = None
    f.save()
    print(f"recorded the person's approval of the {f.phase}")


def cmd_feedback(f, a):
    fb = Feedback(f.root)
    raised = fb.add(f.dir.name, a.text, a.rework)
    level = fb.data["level"]
    if not raised:
        print(f"recorded. Checkpoints: {level}, points: {fb.data['points']} of {RAISE_AT}")
    elif f.state["checkpoint"] != "auto":
        print(f"recorded. Later features get checkpoints: {level}. This one keeps what the person chose.")
    else:
        print(f"recorded. A lot of feedback: checkpoints are now '{level}'. Tell the person."
              + (" In the build phase: stop once and show how the open slices change."
                 if f.phase == "build" else ""))


def cmd_checkpoints(root, a):
    fb = Feedback(root)
    fb.data["level"] = a.level
    fb.data["points"] = fb.data["calm_runs"] = 0
    fb.save()
    for f in features(root):
        if f.phase != "done":
            f.state["checkpoint"] = "auto"
            f.save()
    print(f"checkpoints: {a.level}. It still adapts to later feedback.")


def cmd_block(f, a):
    f.state["blocked"] = a.question
    f.save()
    print("blocked: ask the person now, with your recommendation")


def cmd_unblock(f, a):
    f.state["blocked"] = None
    f.save()
    print(f.next_step())


def cmd_next(f, a):
    print(f.next_step())


def stop_hook():
    """Sends Claude back to work while a feature is open. A hook must never break a session."""
    try:
        active = [f for f in features(find_root()) if f.phase != "done" and not f.state["blocked"]]
    except Exception:
        return 0
    if not active:
        return 0
    print("The sdd workflow is not finished. Next: " + "; ".join(f.next_step() for f in active)
          + ". If you need the person, run: sdd block \"<question>\" and ask. "
          "If they told you to stop, run: sdd block \"paused by the person\".", file=sys.stderr)
    return 2


def main():
    ap = argparse.ArgumentParser(prog="sdd", description=__doc__)
    ap.add_argument("--feature", help="needed only when several features are open")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("init", help="create specs/<name>/ from a brief")
    p.add_argument("name")
    p.add_argument("--brief", required=True)
    p.add_argument("--checkpoint", choices=["auto", *CHECKPOINTS], default="auto",
                   help="auto (default) follows the person's feedback; the others are fixed for this feature")
    sub.add_parser("next", help="say what to do now").set_defaults(fn=cmd_next)
    sub.add_parser("check", help="check the current phase without advancing").set_defaults(fn=cmd_check)
    sub.add_parser("gate", help="check the current phase and advance").set_defaults(fn=cmd_gate)
    p = sub.add_parser("commands", help="register the commands that prove the project works")
    for n in ("test", "lint", "typecheck", "build"):
        p.add_argument(f"--{n}")
    p.add_argument("--test-paths", nargs="+")
    p.set_defaults(fn=cmd_commands)
    p = sub.add_parser("slice-done", help="check a slice and mark it done")
    p.add_argument("slice")
    p.set_defaults(fn=cmd_slice_done)
    p = sub.add_parser("review", help="record a reviewer's reply")
    p.add_argument("kind", choices=["spec", "final"])
    p.add_argument("--file", required=True)
    p.set_defaults(fn=cmd_review)
    sub.add_parser("approve", help="the person approved the current phase").set_defaults(fn=cmd_approve)
    p = sub.add_parser("feedback", help="record a correction by the person")
    p.add_argument("text")
    p.add_argument("--rework", action="store_true", help="finished work has to be redone because of it")
    p.set_defaults(fn=cmd_feedback)
    p = sub.add_parser("checkpoints", help="the person asked for more or fewer checkpoints")
    p.add_argument("level", choices=CHECKPOINTS)
    p = sub.add_parser("block", help="stop and wait for the person")
    p.add_argument("question")
    p.set_defaults(fn=cmd_block)
    sub.add_parser("unblock", help="the person answered").set_defaults(fn=cmd_unblock)
    sub.add_parser("stop-hook", help="used by the Stop hook")
    a = ap.parse_args()
    if a.cmd == "stop-hook":
        return stop_hook()
    root = find_root()
    if a.cmd == "init":
        return cmd_init(root, a)
    if a.cmd == "checkpoints":
        return cmd_checkpoints(root, a)
    return a.fn(current(root, a.feature), a)


if __name__ == "__main__":
    try:
        sys.exit(main() or 0)
    except SddError as e:
        print(f"error: {e}")
        sys.exit(1)
