"""Grading inside the browser (Pyodide), for the static build of the app.

The server version runs each submission in a subprocess (runner.py → harness.py). In the
browser there are no subprocesses or signals, so the page's worker drives this module one
test at a time and enforces time limits from outside: it terminates the worker if a test
runs too long, starts a fresh one, and resumes at the next test. Grading reuses the server
code (harness.py, runner.py, pythonic.py) so both builds agree.

    prepare(problem_json, code, options_json) -> json   # load the code, choose the tests
    run_test(i) -> json                                   # one test's raw result
    run_user_tests() -> json                              # interview mode: the candidate's asserts
    finish(results_json) -> json                          # the same report runner.run_solution returns
    run_playground(code) -> json
    debug(problem_json, code, index, options_json) -> json  # the step debugger (debugger.py)
    kit_*(...)                                            # Bug Squash kits (pytest in the browser)
"""
import contextlib
import copy
import io
import json
import time
import traceback
import uuid

import complexity
import debugger
import harness
import runner
from pythonic import review

# Pyodide runs CPython compiled to WebAssembly, a few times slower than native: time limits
# written for a laptop are scaled by this factor.
TIME_FACTOR = 2.5

_state = {}


def _load(code):
    namespace = {"__name__": "solution", **harness.STRUCTURE_HELPERS}
    out = io.StringIO()
    try:
        compiled = compile(code, "solution.py", "exec")
        with contextlib.redirect_stdout(out):
            exec(compiled, namespace)
    except BaseException as exc:  # noqa: BLE001 - report anything, including SyntaxError
        detail = harness.short_traceback(exc) if not isinstance(exc, SyntaxError) else "".join(
            traceback.format_exception_only(type(exc), exc))
        return None, {"load_error": detail, "stdout": out.getvalue()}
    return namespace, {"stdout": out.getvalue()}


def prepare(problem_json, code, options_json):
    """Load `code` and pick the tests to run. Returns {"tests": n, "limits": [...]} or a load error."""
    problem = json.loads(problem_json)
    options = json.loads(options_json)
    upto = options.get("upto") if problem.get("parts") else None
    examples = runner.example_indices(problem) if options.get("examples_only") else None
    tests = [t for i, t in enumerate(problem["tests"])
             if (upto is None or t.get("part", 1) <= upto) and (examples is None or i in examples)]
    for t in tests:
        if t.get("time_limit_ms"):
            t["time_limit_ms_scaled"] = round(t["time_limit_ms"] * TIME_FACTOR)
    namespace, loaded = _load(code)
    _state.update(problem=problem, code=code, tests=tests, namespace=namespace,
                  user_tests=options.get("user_tests") or None, load=loaded)
    if namespace is None:
        return json.dumps(loaded)
    limits = [t.get("time_limit_ms_scaled") or round(harness.DEFAULT_TEST_LIMIT_MS * TIME_FACTOR) for t in tests]
    return json.dumps({"tests": len(tests), "limits": limits, "stdout": loaded["stdout"]})


def _call_args(test):
    if "gen" in test:
        return {"__gen__": test["gen"]}
    return [str(uuid.uuid4()) if a == runner.RUN_ID else a for a in test["args"]]


def run_test(i):
    """Run test `i` of the prepared set (no time limit here: the page's watchdog enforces it)."""
    problem, test = _state["problem"], _state["tests"][i]
    run = {"class": harness.run_class, "script": harness.run_script}.get(problem.get("mode", "function"),
                                                                        harness.run_function)
    args = _call_args(test)
    out = io.StringIO()
    result = {"error": None, "actual": None}
    try:
        if isinstance(args, dict):
            args, expected = harness.generate(args["__gen__"])
            if expected is not harness._MISSING:
                result["expected"] = harness.to_jsonable(expected)
        else:
            args = copy.deepcopy(args)
    except BaseException as exc:  # noqa: BLE001
        result["error"] = "Test generator failed: " + repr(exc)
        result.update(stdout="", ms=0)
        return json.dumps(result)
    start = time.perf_counter()
    try:
        structures = problem.get("structures") or {}
        with contextlib.redirect_stdout(out):
            if structures:
                args = harness.adapt_args(args, structures.get("args"))
            actual = run(_state["namespace"], problem["entry"], args)
            if structures:
                actual = harness.adapt_result(actual, structures.get("result"))
        result["actual"] = harness.to_jsonable(actual)
    except BaseException as exc:  # noqa: BLE001
        result["error"] = harness.short_traceback(exc)
    result["ms"] = round((time.perf_counter() - start) * 1000, 2)
    result["stdout"] = out.getvalue()
    return json.dumps(result)


def run_user_tests():
    ut = harness.run_user_tests(_state["namespace"], _state["user_tests"], None, can_alarm=False)
    return json.dumps(ut)


def finish(results_json, user_tests_json="null"):
    """Turn raw per-test results into the report runner.run_solution produces."""
    problem, tests = _state["problem"], _state["tests"]
    raw = json.loads(results_json)
    cases = []
    for test, res in zip(tests, raw):
        if "expected" in res:
            test = {**test, "expected": res["expected"]}
        passed = res.get("error") is None and runner.is_correct(problem, test, res.get("actual"))
        limit = test.get("time_limit_ms")
        scaled = test.get("time_limit_ms_scaled")
        if passed and scaled and res["ms"] > scaled:
            passed = False
            res["error"] = (f"Too slow: took {res['ms']:.0f} ms; the limit for this test is {limit} ms "
                            f"({scaled} ms in the browser).")
        cases.append({
            "part": test.get("part", 1), "time_limit_ms": limit,
            "input": {"generated": test["gen"]} if "gen" in test else test["args"],
            "expected": test.get("expected"), "expected_label": test.get("expected_label"),
            "label": test.get("label"), "actual": res.get("actual"), "error": res.get("error"),
            "stdout": res.get("stdout", ""), "ms": res.get("ms", 0), "passed": passed,
        })
    report = {
        "ok": True, "passed": sum(c["passed"] for c in cases), "total": len(cases), "cases": cases,
        "stdout": _state["load"]["stdout"], "stderr": "",
        "hints": review(_state["code"], problem.get("starter", "")),
        "complexity": complexity.analyze(_state["code"], problem["entry"], problem.get("mode", "function")),
    }
    user_tests = json.loads(user_tests_json)
    if _state["user_tests"]:
        user_tests = user_tests or {"error": "Your tests did not run.", "stdout": ""}
        report["user_tests"] = {**user_tests, "asserts": runner.count_asserts(_state["user_tests"])}
    return json.dumps(report)


def run_playground(code):
    _namespace, loaded = _load(code)
    if "load_error" in loaded:
        return json.dumps({"ok": False, "error": loaded["load_error"], "stdout": loaded["stdout"]})
    return json.dumps({"ok": True, "stdout": loaded["stdout"], "stderr": "", "cases": [], "passed": 0, "total": 0})


def debug(problem_json, code, index, options_json):
    """Record one test (index into the problem's full test list) for the step debugger."""
    problem, options = json.loads(problem_json), json.loads(options_json)
    custom = options.get("custom")
    if custom:
        out = debugger.debug_custom(code, custom.get("call", ""), custom.get("expected", ""),
                                    options.get("breakpoints"), options.get("watches"))
        return json.dumps(runner.custom_report(out))
    out = debugger.debug_problem(problem, code, index, options.get("breakpoints"), options.get("watches"))
    return json.dumps(runner.debug_report(problem, index, out))


# --------------------------------------------------------------------------- Bug Squash kits
_kits = {}


def kit_load(kit_json, bundle_json):
    """Write a kit's files under /kits/<id> (once). The page sends edits with every run."""
    import base64
    import os

    kit, bundle = json.loads(kit_json), json.loads(bundle_json)
    root = "/kits/" + kit["id"]
    for rel, text in bundle["text"].items():
        os.makedirs(os.path.dirname(os.path.join(root, rel)), exist_ok=True)
        with open(os.path.join(root, rel), "w", encoding="utf-8") as f:
            f.write(text)
    for rel, data in bundle["binary"].items():
        os.makedirs(os.path.dirname(os.path.join(root, rel)), exist_ok=True)
        with open(os.path.join(root, rel), "wb") as f:
            f.write(base64.b64decode(data))
    _kits[kit["id"]] = {"kit": kit, "root": root, "original": bundle["text"], "edited": set()}
    return json.dumps({"ok": True})


def _kit_sync(kit_id, edits):
    import os

    state = _kits[kit_id]
    for rel in state["edited"] - set(edits):  # put back files whose edits were reset
        with open(os.path.join(state["root"], rel), "w", encoding="utf-8") as f:
            f.write(state["original"][rel])
    for rel, text in edits.items():
        path = os.path.normpath(os.path.join(state["root"], rel))
        if not path.startswith(state["root"] + "/"):
            continue
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
    state["edited"] = set(edits)
    return state


def kit_run(kit_id, edits_json, args_json):
    """pytest with `args` (test ids, or none for every test) on the kit with your edits."""
    state = _kit_sync(kit_id, json.loads(edits_json))
    kit = state["kit"]
    args = json.loads(args_json) or list(kit["tests"])
    ignore = ["--ignore=" + p for p in kit.get("browser_ignore") or []]
    ignore += ["--deselect=" + p for p in kit.get("browser_deselect") or []]
    out = debugger.run_pytest(state["root"], ["-q", "-rN", *ignore, *args], kit["sys_path"])
    return json.dumps({"ok": True, **out})


def kit_debug(kit_id, edits_json, nodeid, options_json):
    """Record one test with the step debugger, across the kit's files."""
    state = _kit_sync(kit_id, json.loads(edits_json))
    kit, options = state["kit"], json.loads(options_json)
    out = debugger.debug_pytest(state["root"], nodeid, options.get("breakpoints"), options.get("watches"),
                                kit["sys_path"])
    return json.dumps({"ok": True, **out})


# --------------------------------------------------------------------------- IDE export
def export_zip(items_json, codes_json, everything):
    """A .zip for your IDE (see export.py): one problem, or every problem when `everything`."""
    import base64

    import export

    items, codes = json.loads(items_json), json.loads(codes_json)
    for item in items:  # exact tests for problems with integers JavaScript can't hold (see build_static)
        if "tests_json" in item:
            item["tests"] = json.loads(item.pop("tests_json"))
    with open("harness.py", encoding="utf-8") as f:
        harness_src = f.read()
    with open("practice_helpers.py", encoding="utf-8") as f:
        helpers_src = f.read()
    if everything:
        data = export.zip_bytes(export.all_files(items, codes, harness_src, helpers_src))
        name = "pypractice-problems.zip"
    else:
        problem = items[0]
        data = export.one_zip(problem, codes.get(problem["id"]), harness_src, helpers_src)
        name = export.folder_name(problem) + ".zip"
    return json.dumps({"ok": True, "name": name, "zip": base64.b64encode(data).decode()})
