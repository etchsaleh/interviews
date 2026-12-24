"""The step debugger, "Download for your IDE" (export.py) and the onsite kits (kits.py)."""
import base64
import io
import json
import subprocess
import sys
import zipfile
from pathlib import Path

import pytest

import export
import kits
from problems import ALL_PROBLEMS, BY_ID
from runner import debug_solution

ROOT = Path(__file__).resolve().parent.parent
TWO_SUM = BY_ID["two-sum"]


# --------------------------------------------------------------------------- debugger
def lines_of(recording):
    return [(s["e"], s["line"]) for s in recording["steps"]]


def test_debugger_records_reference_solution_from_the_start():
    r = debug_solution(TWO_SUM, TWO_SUM["solution"], 0, {}, [])
    assert r["ok"] and r["passed"] is True
    rec = r["recording"]
    assert rec["started"] and not rec["truncated"]
    events = {s["e"] for s in rec["steps"]}
    assert {"c", "l", "r"} <= events
    assert all(s["file"] == "solution.py" for s in rec["steps"])


def test_debugger_starts_at_a_breakpoint_and_evaluates_watches():
    code = "def two_sum(nums, target):\n    seen = {}\n    for i, x in enumerate(nums):\n" \
           "        if target - x in seen:\n            return [seen[target - x], i]\n        seen[x] = i\n"
    r = debug_solution(TWO_SUM, code, 0, {"4": "i == 1"}, ["len(seen)", "1/0"])
    steps = r["recording"]["steps"]
    assert steps[0]["line"] == 4 and steps[0]["b"]
    assert steps[0]["w"][0] == "1"
    assert "ZeroDivisionError" in steps[0]["w"][1]


def test_debugger_never_hit_breakpoint_records_nothing():
    r = debug_solution(TWO_SUM, TWO_SUM["solution"], 0, {"1": "False"}, [])
    assert r["ok"] and r["recording"]["steps"] == [] and not r["recording"]["started"]


def test_debugger_records_the_exception():
    code = "def two_sum(nums, target):\n    return nums[99]\n"
    r = debug_solution(TWO_SUM, code, 0, {}, [])
    assert r["passed"] is False and "IndexError" in r["error"]
    assert any(s["e"] == "x" and "IndexError" in s["x"] for s in r["recording"]["steps"])


def test_debugger_caps_long_runs():
    code = "def two_sum(nums, target):\n    total = 0\n    for k in range(100000):\n        total += k\n" \
           "    return [0, 1]\n"
    r = debug_solution(TWO_SUM, code, 0, {}, [])
    rec = r["recording"]
    assert rec["truncated"] and len(rec["steps"]) == rec["max_steps"]
    assert r["actual"] == [0, 1]  # the run still finishes after recording stops


def test_debugger_custom_case():
    for expected, passed in (("[1, 2]", True), ("[0, 1]", False), ("", None)):
        r = debug_solution(TWO_SUM, TWO_SUM["solution"], 0, {}, [], None,
                           {"call": "two_sum([3, 2, 4], 6)", "expected": expected})
        assert r["ok"] and r["actual"] == [1, 2] and r["passed"] is passed


def test_debug_api(client):
    r = client.post("/api/debug", json={"id": "two-sum", "code": TWO_SUM["solution"], "index": 1}).get_json()
    assert r["ok"] and r["passed"] is True and r["recording"]["steps"]


# --------------------------------------------------------------------------- export
def unzip(data):
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        return {name: z.read(name).decode() for name in z.namelist()}


def test_export_one_problem_folder_runs_under_pytest(tmp_path):
    files = unzip(export.one_zip(TWO_SUM, None, (ROOT / "harness.py").read_text(),
                                 (ROOT / "practice_helpers.py").read_text()))
    assert {f"two-sum/{n}" for n in ("solution.py", "test_solution.py", "problem.md", "README.md", "problem.json",
                                     "harness.py", "practice_helpers.py", "spoilers/reference_solution.py",
                                     "spoilers/editorial.md")} <= set(files)
    for name, text in files.items():
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_text(text)
    folder = tmp_path / "two-sum"
    run = lambda: subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"], cwd=folder,
                                 capture_output=True, text=True, timeout=120)
    starter = run()
    assert starter.returncode == 1 and "failed" in starter.stdout  # the starter doesn't pass
    (folder / "solution.py").write_text(TWO_SUM["solution"])
    solved = run()
    assert solved.returncode == 0, solved.stdout[-2000:]
    assert f"{len(TWO_SUM['tests'])} passed" in solved.stdout


def test_export_keeps_your_code_and_big_integers():
    p = BY_ID["climbing-stairs"]
    files = export.problem_files(p, "# mine\n")
    assert files["solution.py"] == "# mine\n"
    tests = json.loads(files["problem.json"])["tests"]
    assert any(isinstance(t.get("expected"), int) and t["expected"] > 2 ** 53 for t in tests)


def test_export_everything():
    files = export.all_files(ALL_PROBLEMS, {"two-sum": "# mine\n"})
    solutions = [n for n in files if n.endswith("/solution.py")]
    assert len(solutions) == sum(1 for p in ALL_PROBLEMS if export.exportable(p))
    assert files[[n for n in solutions if "/two-sum/" in n][0]] == "# mine\n"
    assert "pypractice-problems/README.md" in files


def test_export_api(client):
    r = client.post("/api/export", json={"id": "two-sum", "code": "# mine\n"}).get_json()
    assert r["ok"] and r["name"] == "two-sum.zip"
    assert unzip(base64.b64decode(r["zip"]))["two-sum/solution.py"] == "# mine\n"
    assert client.post("/api/export", json={"id": "no-such-problem"}).status_code == 404


def test_static_build_flags_big_integers():
    sys.path.insert(0, str(ROOT / "tools"))
    from build_static import has_big_int
    assert has_big_int([{"expected": 2 ** 60}]) and not has_big_int([{"expected": 2 ** 52, "ok": True}])


# --------------------------------------------------------------------------- kits
def test_every_kit_folder_exists_with_its_first_files():
    for kit in kits.KITS:
        for name in kit["open_first"]:
            assert (kits.kit_dir(kit) / name).is_file(), (kit["id"], name)


def test_kit_zip_and_browser_files():
    kit = kits.BY_ID["paykit"]
    with zipfile.ZipFile(io.BytesIO(kits.kit_zip(kit))) as z:
        names = z.namelist()
    assert all(n.startswith(kit["dir"] + "/") for n in names) and f"{kit['dir']}/ISSUE.md" in names
    assert not any("__pycache__" in n for n in names)
    files = kits.browser_files(kit)
    assert "ISSUE.md" in files["text"] and "paykit/money.py" in files["text"]


def test_colander_kit_starting_state_and_debugger():
    kit = kits.BY_ID["colander"]
    r = kits.run(kit, {}, {"kind": "pytest", "args": ["-q", *kit["tests"]]})
    outcomes = [t["outcome"] for t in r["tests"]]
    assert (outcomes.count("failed"), outcomes.count("passed")) == (19, 500)  # kit["start"]
    node = "tests/test_colander.py::TestInvalid::test___str__"
    r = kits.run(kit, {}, {"kind": "pytest_debug", "nodeid": node, "breakpoints": {}, "watches": []})
    files = {s["file"] for s in r["recording"]["steps"]}
    assert {"src/colander/__init__.py", "tests/test_colander.py"} <= files
    assert r["tests"][0]["outcome"] == "failed"


def test_streamjson_kit_starting_state_and_debugger():
    kit = kits.BY_ID["streamjson"]
    r = kits.run(kit, {}, {"kind": "pytest", "args": ["-q", *kit["tests"]]})
    outcomes = [t["outcome"] for t in r["tests"]]
    assert (outcomes.count("failed"), outcomes.count("passed")) == (33, 272)  # kit["start"]
    node = "tests/test_reader_path.py::test_array_of_objects[string]"
    r = kits.run(kit, {}, {"kind": "pytest_debug", "nodeid": node, "breakpoints": {}, "watches": []})
    files = {s["file"] for s in r["recording"]["steps"]}
    assert {"streamjson/string_reader.py", "tests/test_reader_path.py"} <= files
    assert r["tests"][0]["outcome"] == "failed"


def test_kit_edits_apply_to_a_copy_only():
    kit = kits.BY_ID["paykit"]
    original = (kits.kit_dir(kit) / "paykit" / "money.py").read_text()
    r = kits.run(kit, {"paykit/money.py": "raise ImportError('edited')\n", "../escape.py": "x"},
                 {"kind": "pytest", "args": ["-q", "tests/test_money.py"]})
    assert "edited" in json.dumps(r)
    assert (kits.kit_dir(kit) / "paykit" / "money.py").read_text() == original
    assert not (kits.ROOT / "escape.py").exists()


def test_kit_pages(client):
    page = client.get("/kits").get_data(as_text=True)
    for kit in kits.KITS:
        assert kit["title"] in page
    assert client.get("/kit/colander").status_code == 200
    assert client.get("/kit/bikemap").status_code == 404  # download only
    assert client.get("/kit/nope").status_code == 404
    bundle = client.get("/api/kit/paykit/bundle").get_json()
    assert "ISSUE.md" in bundle["text"] and base64.b64decode(bundle["zip"])[:2] == b"PK"


# --------------------------------------------------------------------------- debugger tutorial
TUTORIAL = BY_ID["debugger-tutorial"]


def _tutorial_fixes():
    s = TUTORIAL["starter"]
    f1 = s.replace("+ amount", "+ int(amount)")
    f2 = f1.replace("totals={}):", "totals=None):").replace(
        "    for line in lines:", "    if totals is None:\n        totals = {}\n    for line in lines:")
    f3 = f2.replace("if cur == currency:", "if cur.lower() == currency.lower():")
    return [s, f1, f2, f3]


def test_tutorial_each_fix_passes_exactly_its_part():
    from runner import run_solution
    expected = [[False] * 5, [True, False, False, False, False], [True, True, True, False, False], [True] * 5]
    for code, want in zip(_tutorial_fixes(), expected):
        assert [c["passed"] for c in run_solution(TUTORIAL, code)["cases"]] == want


def test_tutorial_walkthroughs_match_the_debugger():
    starter, f1, f2, _ = _tutorial_fixes()
    # Bug 1: the exception is raised on the + line, with amount still a str.
    steps = debug_solution(TUTORIAL, starter, 0)["recording"]["steps"]
    raised = [s for s in steps if s["e"] == "x"]
    assert raised[0]["line"] == starter.splitlines().index(
        "            totals[merchant] = totals.get(merchant, 0) + amount") + 1
    # Bug 2: a breakpoint on "for line in lines:" pauses 3 times before the second call's body;
    # at the third pause, totals is already filled and id(totals) is unchanged.
    for_line = f1.splitlines().index("    for line in lines:") + 1
    steps = debug_solution(TUTORIAL, f1, 1, {for_line: ""}, ["id(totals)"])["recording"]["steps"]
    pauses = [s for s in steps if s.get("b")]
    calls = [s for s in steps if s["e"] == "c" and s["func"] == "summarize"]
    # The recording starts at the first pause, inside call 1, so only call 2's call event is in it.
    assert len(pauses) >= 3 and pauses[2]["fid"] == calls[-1]["fid"]
    assert calls[-1]["v"]["totals"] == "{'acct_1': 100}"
    assert len({tuple(p["w"]) for p in pauses}) == 1
    # Bug 3: the conditional breakpoint pauses first on acct_2's line, where cur == currency is False.
    if_line = f2.splitlines().index("        if cur == currency:") + 1
    steps = debug_solution(TUTORIAL, f2, 3, {if_line: 'merchant == "acct_2"'}, ["cur == currency"])["recording"]["steps"]
    assert steps[0]["b"] and steps[0]["v"]["merchant"] == "'acct_2'" and steps[0]["w"] == ["False"]


def test_debugging_guide_and_stripe_stages(client):
    assert "Reading a traceback" in client.get("/debugging").get_data(as_text=True)
    page = client.get("/stripe").get_data(as_text=True)
    for stage in ("oa", "phone", "onsite"):
        assert f'id="stage-{stage}"' in page
    nav = page[page.index('<nav id="site-nav"'):page.index("</nav>")]
    assert '<span class="nav-item-title">Stripe</span>' in nav and "Stripe OA" not in nav
    for pid in ("stripe-chat-billing", "stripe-capital", "stripe-money-transfer"):
        assert f"/problem/{pid}" in page
