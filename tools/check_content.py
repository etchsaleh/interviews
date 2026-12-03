"""Check drills and quiz items: run each reference, each starter and each quiz snippet.

    python tools/check_content.py                 # everything
    python tools/check_content.py drills.strings  # one module

Exit code 1 if anything is wrong. Used by the test suite too.
"""
import importlib
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from drills import SECTIONS, TARGETS  # noqa: E402
from pythonic import review  # noqa: E402
from runner import run_solution  # noqa: E402

DRILL_KEYS = {"id", "section", "ref", "title", "prompt", "entry", "starter", "solution", "tests", "target_s", "kind"}
QUIZ_KEYS = {"id", "topic", "code", "output", "distractors", "explain"}


def check_drill(d):
    problems = []
    missing = DRILL_KEYS - set(d)
    if missing:
        return [f"missing keys {sorted(missing)}"]
    if d["section"] not in SECTIONS:
        problems.append(f"unknown section {d['section']!r}")
    if d.get("effort_s", d["target_s"]) not in TARGETS:
        problems.append(f"target_s must be one of {TARGETS}")
    if d["kind"] not in ("write", "fix"):
        problems.append("kind must be 'write' or 'fix'")
    if not 3 <= len(d["tests"]) <= 8:
        problems.append("needs 3–8 tests")
    ref = run_solution(d, d["solution"])
    if not ref["ok"] or ref["passed"] != ref["total"]:
        bad = [c for c in ref.get("cases", []) if not c["passed"]]
        problems.append(f"reference fails: {ref.get('error') or bad[:2]}")
    start = run_solution(d, d["starter"])
    if start.get("ok") and start["passed"] == start["total"]:
        problems.append("starter passes every test")
    if d["kind"] == "fix" and not start.get("ok"):
        problems.append(f"buggy starter must run (it should give wrong answers): {start.get('error')}")
    hints = review(d["solution"], d["starter"] if d["kind"] == "write" else "")
    if hints:
        problems.append(f"reference is not Pythonic: {[(h['rule'], h['line']) for h in hints]}")
    return problems


def check_quiz(q):
    problems = []
    missing = QUIZ_KEYS - set(q)
    if missing:
        return [f"missing keys {sorted(missing)}"]
    proc = subprocess.run([sys.executable, "-I", "-c", q["code"]], capture_output=True, text=True, timeout=10)
    actual = proc.stdout.rstrip("\n")
    if proc.returncode != 0 and "Traceback" not in q["output"]:
        problems.append(f"code fails: {proc.stderr.strip().splitlines()[-1:]}")
    if actual != q["output"]:
        problems.append(f"output mismatch: expected {q['output']!r}, got {actual!r}")
    if len(q["distractors"]) != 3 or len(set(q["distractors"]) | {q["output"]}) != 4:
        problems.append("need 3 distractors, all different from each other and from the output")
    return problems


def main(names):
    modules = [importlib.import_module(n) for n in names] or [importlib.import_module("drills")]
    failures = 0
    for module in modules:
        for d in getattr(module, "DRILLS", []):
            for p in check_drill(d):
                failures += 1
                print(f"DRILL {d.get('id')}: {p}")
        for q in getattr(module, "QUIZ", []):
            for p in check_quiz(q):
                failures += 1
                print(f"QUIZ {q.get('id')}: {p}")
        print(f"{module.__name__}: {len(getattr(module, 'DRILLS', []))} drills, "
              f"{len(getattr(module, 'QUIZ', []))} quiz items checked")
    print("OK" if not failures else f"{failures} problem(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
