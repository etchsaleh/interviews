"""The in-app step debugger: records a run of your code line by line.

The page can't pause Python (it runs in a worker, or on the server), so instead the run is
recorded with `sys.settrace`: every line, call, return and exception in your files, with the
local variables, the call stack, the output so far and your watch expressions at that moment.
The page then steps forwards and backwards through the recording. Changing a breakpoint or a
watch records the run again (it takes well under a second for a practice problem).

Recording starts at the first breakpoint that is hit (with its condition true), or at the
first call into your code when there are no breakpoints, and keeps MAX_STEPS steps. The code
then runs to the end untraced, so the result is always the real one.

    debug_problem(problem, code, index, ...) -> dict   # one test of a practice problem
    debug_pytest(root, nodeid, ...) -> dict             # one pytest test of a Bug Squash kit
    python -I debugger.py < spec.json                    # the server runs it in a subprocess

Used by web/web_runner.py (browser build), runner.py and kits.py (server build).
"""
import contextlib
import copy
import io
import itertools
import json
import os
import reprlib
import sys
import traceback
import uuid

MAX_STEPS = 4000          # steps kept per recording
MAX_LOCALS = 40           # variables shown per step
VALUE_CHARS = 200         # characters per value
RUN_ID = "<run-id>"       # same placeholder as runner.RUN_ID


EVENT_CODES = {"call": "c", "line": "l", "return": "r", "exception": "x"}


class StopRun(BaseException):
    """Raised inside the traced code to abandon a run. A BaseException so `except Exception` can't swallow it."""


class _Repr(reprlib.Repr):
    """Short, safe reprs. Objects without their own __repr__ show their attributes."""

    def __init__(self, own_class):
        super().__init__()
        self.own_class = own_class
        self.maxlevel = 4
        self.maxtuple = self.maxlist = self.maxarray = self.maxdeque = self.maxset = self.maxfrozenset = 12
        self.maxdict = 10
        self.maxstring = 80
        self.maxlong = 60
        self.maxother = VALUE_CHARS

    # reprlib sorts dicts and sets first: too slow for big ones at every step. Show insertion order.
    def repr_dict(self, x, level):
        if not x:
            return "{}"
        if level <= 0:
            return "{...}"
        items = [f"{self.repr1(k, level - 1)}: {self.repr1(v, level - 1)}"
                 for k, v in itertools.islice(x.items(), self.maxdict)]
        return "{" + ", ".join(items) + (", ..." if len(x) > self.maxdict else "") + "}"

    def repr_set(self, x, level):
        if not x:
            return "set()"
        if level <= 0:
            return "{...}"
        items = [self.repr1(v, level - 1) for v in itertools.islice(x, self.maxset)]
        return "{" + ", ".join(items) + (", ..." if len(x) > self.maxset else "") + "}"

    def repr_instance(self, obj, level):
        cls = type(obj)
        # The practice ListNode and TreeNode print their whole structure: keep it short here.
        if cls.__name__ == "ListNode" and hasattr(obj, "next"):
            vals, node, seen = [], obj, set()
            while node is not None and len(vals) < 12 and id(node) not in seen:
                seen.add(id(node))
                vals.append(self.repr1(getattr(node, "val", None), 1))
                node = getattr(node, "next", None)
            tail = " → (cycle)" if node is not None and id(node) in seen else " → …" if node is not None else ""
            return "ListNode(" + " → ".join(vals) + tail + ")"
        if cls.__name__ == "TreeNode" and hasattr(obj, "left"):
            def val(n):
                return "None" if n is None else self.repr1(getattr(n, "val", None), 1)
            return f"TreeNode({val(obj)}, left={val(obj.left)}, right={val(obj.right)})"
        if cls.__repr__ is object.__repr__ and self.own_class(cls):
            attrs = getattr(obj, "__dict__", None)
            if attrs is None:
                attrs = {s: getattr(obj, s) for s in getattr(cls, "__slots__", ()) if hasattr(obj, s)}
            if level <= 0:
                return cls.__name__ + "(...)"
            inner = ", ".join(f"{k}={self.repr1(v, level - 1)}" for k, v in list(attrs.items())[:8])
            return f"{cls.__name__}({inner}{', ...' if len(attrs) > 8 else ''})"
        return reprlib.Repr.repr_instance(self, obj, level)

    def show(self, value):
        try:
            text = self.repr(value)
        except BaseException as exc:  # noqa: BLE001 - a broken __repr__ must not stop the run
            text = f"<repr failed: {type(exc).__name__}>"
        return text if len(text) <= VALUE_CHARS else text[:VALUE_CHARS - 1] + "…"


class Recorder:
    """A sys.settrace tracer that records the frames of the files `key_of` recognises.

    key_of(filename) -> a short name for the file, or None to ignore its frames.
    breakpoints: {file key: {line: condition or ""}}; watches: [expression, ...].
    """

    def __init__(self, key_of, breakpoints=None, watches=None, max_steps=MAX_STEPS, own_class=None, out=None):
        self.key_of = key_of
        self.breakpoints = {k: {int(line): (cond or "").strip() for line, cond in lines.items()}
                            for k, lines in (breakpoints or {}).items()}
        self.watches = [w for w in (watches or []) if w.strip()]
        self.max_steps = max_steps
        self.repr = _Repr(own_class or (lambda cls: False))
        self.out = out
        self.recording = not any(self.breakpoints.values())
        self.done = False
        self.truncated = False
        self.events = 0
        self.steps = []
        self.stacks = []
        self._stack_ids = {}
        self._keys = {}
        self._frame = None
        self._frame_info = None
        self._frame_ids = {}       # id(frame) -> (frame, number), for frames still running
        self._last_locals = {}     # frame number -> the locals last sent for it
        self._next_fid = 0
        self.condition_errors = {}

    # -- tracing
    def key(self, code):
        k = self._keys.get(code, False)
        if k is False:
            k = self.key_of(code.co_filename)
            self._keys[code] = k
        return k

    def global_trace(self, frame, event, arg):
        if self.done or self.key(frame.f_code) is None:
            return None
        self._event(frame, "call", arg)
        return self.local_trace

    def local_trace(self, frame, event, arg):
        if self.done:
            return None
        if event in ("line", "return", "exception"):
            self._event(frame, event, arg)
        return self.local_trace

    def start(self):
        sys.settrace(self.global_trace)

    def stop(self):
        sys.settrace(None)

    def _finish(self, frame):
        """Enough steps: stop tracing everywhere so the rest of the run is full speed."""
        self.done = True
        self.truncated = True
        sys.settrace(None)
        f = frame
        while f is not None:
            f.f_trace = None
            f = f.f_back

    # -- one event
    def _where(self, frame):
        """Depth and the id of the call stack above `frame` (cached while the frame stays the same)."""
        if frame is self._frame:
            return self._frame_info
        chain = []
        f = frame.f_back
        while f is not None:
            k = self.key(f.f_code)
            if k is not None:
                chain.append((k, _func_name(f.f_code), f.f_lineno, self._frame_id(f)))
            f = f.f_back
        chain.reverse()
        stack = tuple(chain)
        sid = self._stack_ids.get(stack)
        if sid is None:
            sid = self._stack_ids[stack] = len(self.stacks)
            self.stacks.append([{"file": k, "func": fn, "line": ln, "fid": fid} for k, fn, ln, fid in stack])
        self._frame, self._frame_info = frame, (len(chain), sid)
        return self._frame_info

    def _hit(self, frame, key):
        cond = self.breakpoints.get(key, {}).get(frame.f_lineno)
        if cond is None:
            return False
        if not cond:
            return True
        try:
            return bool(eval(cond, frame.f_globals, frame.f_locals))  # noqa: S307 - the user's own expression
        except BaseException as exc:  # noqa: BLE001 - like an IDE: a broken condition stops, and says why
            self.condition_errors[f"{key}:{frame.f_lineno}"] = f"{type(exc).__name__}: {exc}"
            return True

    def _event(self, frame, event, arg):
        self.events += 1
        key = self.key(frame.f_code)
        hit = event == "line" and self._hit(frame, key)
        if not self.recording:
            if not hit:
                return
            self.recording = True
        if len(self.steps) >= self.max_steps:
            self._finish(frame)
            return
        # The frame's line moves on with every event, so the cache only holds depth and the stack above.
        self._frame = None if event == "call" else self._frame
        depth, sid = self._where(frame)
        fid = self._frame_id(frame)
        step = {"n": self.events, "e": EVENT_CODES[event], "file": key, "line": frame.f_lineno, "func": _func_name(frame.f_code),
                "d": depth, "s": sid, "fid": fid}
        # Variables are sent as changes since this frame's previous step: "v" set, "u" removed.
        now, before = self._locals(frame), self._last_locals.get(fid, {})
        changed = {k: v for k, v in now.items() if before.get(k) != v}
        removed = [k for k in before if k not in now]
        if changed:
            step["v"] = changed
        if removed:
            step["u"] = removed
        self._last_locals[fid] = now
        if self.out is not None:
            step["o"] = self.out.tell()
        if hit:
            step["b"] = 1
        if event == "return":
            step["r"] = self.repr.show(arg)
        elif event == "exception":
            step["x"] = f"{arg[0].__name__}: {arg[1]}" if arg[1] is not None and str(arg[1]) else arg[0].__name__
        if self.watches:
            step["w"] = [self._watch(frame, w) for w in self.watches]
        self.steps.append(step)
        if event == "return":
            self._frame = None  # the next event is in another frame
            if frame.f_code.co_flags & 0x20 == 0:  # not a generator: this frame is finished
                self._frame_ids.pop(id(frame), None)

    def _frame_id(self, frame):
        """A number per frame (a frame object's id can be reused once it's gone)."""
        known = self._frame_ids.get(id(frame))
        if known is not None and known[0] is frame:
            return known[1]
        self._next_fid += 1
        self._frame_ids[id(frame)] = (frame, self._next_fid)
        return self._next_fid

    def _locals(self, frame):
        out = {}
        module = frame.f_code.co_name == "<module>"
        for name, value in list(frame.f_locals.items()):
            if name.startswith("__") or (module and (callable(value) or type(value).__name__ == "module")):
                continue
            out[name] = self.repr.show(value)
            if len(out) >= MAX_LOCALS:
                break
        return out

    def _watch(self, frame, expr):
        try:
            return self.repr.show(eval(expr, frame.f_globals, frame.f_locals))  # noqa: S307 - the user's own watch
        except BaseException as exc:  # noqa: BLE001
            return f"⚠ {type(exc).__name__}: {exc}"

    def result(self):
        return {"steps": self.steps, "stacks": self.stacks, "truncated": self.truncated,
                "max_steps": self.max_steps, "started": self.recording,
                "condition_errors": self.condition_errors}


def _func_name(code):
    return getattr(code, "co_qualname", code.co_name)


# --------------------------------------------------------------------------- practice problems
def _solution_class(cls):
    return cls.__module__ == "solution"


def _load_solution(code):
    """Run solution.py's top level like a normal run. Returns (namespace, stdout) or (None, error dict)."""
    import harness

    out = io.StringIO()
    namespace = {"__name__": "solution", **harness.STRUCTURE_HELPERS}
    try:
        compiled = compile(code, "solution.py", "exec")
        with contextlib.redirect_stdout(out):
            exec(compiled, namespace)  # noqa: S102 - the user's own code, as in a normal run
    except BaseException as exc:  # noqa: BLE001
        detail = harness.short_traceback(exc) if not isinstance(exc, SyntaxError) else "".join(
            traceback.format_exception_only(type(exc), exc))
        return None, {"load_error": detail, "stdout": out.getvalue()}
    return namespace, out.getvalue()


def _solution_recorder(breakpoints, watches, max_steps, out):
    return Recorder(lambda f: "solution.py" if f == "solution.py" else None,
                    {"solution.py": breakpoints or {}}, watches, max_steps, _solution_class, out)


def debug_custom(code, call, expected="", breakpoints=None, watches=None, base_url=None, max_steps=MAX_STEPS):
    """Record your own test case: `call` is a Python expression (`two_sum([3, 3], 6)`), and
    `expected` an optional expression to compare it with (==, like an assert)."""
    import harness

    namespace, loaded_out = _load_solution(code)
    if namespace is None:
        return loaded_out
    scope = dict(namespace)
    if base_url:
        scope["base_url"] = base_url
    try:
        compiled = compile(call, "<your case>", "eval")
        want = compile(expected, "<your case>", "eval") if expected.strip() else None
    except SyntaxError as exc:
        return {"load_error": "".join(traceback.format_exception_only(type(exc), exc)), "stdout": ""}
    out = io.StringIO()
    rec = _solution_recorder(breakpoints, watches, max_steps, out)
    result = {"actual": None, "error": None, "passed": None, "expected": None}
    value = None
    try:
        with contextlib.redirect_stdout(out):
            rec.start()
            try:
                value = eval(compiled, scope)  # noqa: S307 - the user's own test case
            finally:
                rec.stop()
        result["actual"] = harness.to_jsonable(value)
    except StopRun as exc:
        result["error"] = str(exc)
    except BaseException as exc:  # noqa: BLE001
        result["error"] = harness.short_traceback(exc)
    if want is not None and result["error"] is None:
        try:
            wanted = eval(want, scope)  # noqa: S307
            result["expected"] = harness.to_jsonable(wanted)
            result["passed"] = bool(value == wanted)
        except BaseException as exc:  # noqa: BLE001
            result["error"] = "Your expected value failed: " + harness.short_traceback(exc)
    result.update(recording=rec.result(), stdout=out.getvalue(), load_stdout=loaded_out)
    return result


def debug_problem(problem, code, index, breakpoints=None, watches=None, base_url=None, max_steps=MAX_STEPS):
    """Record test `index` of `problem` run against `code` (the file is called solution.py).

    Returns {"recording": ..., "actual": json value or None, "error": traceback or None,
    "stdout": all output, "args": the call's arguments} or {"load_error": ...}.
    """
    import harness  # the same loader and call helpers as a normal run

    namespace, loaded_out = _load_solution(code)
    if namespace is None:
        return loaded_out

    test = problem["tests"][index]
    expected = harness._MISSING
    try:
        if "gen" in test:
            args, expected = harness.generate(test["gen"])
        else:
            args = [str(uuid.uuid4()) if a == RUN_ID else copy.deepcopy(a) for a in test["args"]]
            if problem.get("needs_base_url"):
                args = [base_url] + args
    except BaseException as exc:  # noqa: BLE001
        return {"load_error": "Test generator failed: " + repr(exc), "stdout": ""}
    # For a custom grader (server problems): the arguments as stored, not the live objects, which
    # some tests guard against being read in full.
    shown_args = [base_url] + list(test["args"]) if problem.get("needs_base_url") else test.get("args")
    run = {"class": harness.run_class, "script": harness.run_script}.get(problem.get("mode", "function"),
                                                                        harness.run_function)
    structures = problem.get("structures") or {}

    out = io.StringIO()
    rec = _solution_recorder(breakpoints, watches, max_steps, out)
    result = {"actual": None, "error": None}
    try:
        with contextlib.redirect_stdout(out):
            if structures:
                args = harness.adapt_args(args, structures.get("args"))
            rec.start()
            try:
                actual = run(namespace, problem["entry"], args)
            finally:
                rec.stop()
            if structures:
                actual = harness.adapt_result(actual, structures.get("result"))
        result["actual"] = harness.to_jsonable(actual)
    except StopRun as exc:
        result["error"] = str(exc)
    except BaseException as exc:  # noqa: BLE001
        result["error"] = harness.short_traceback(exc)
    result.update(recording=rec.result(), stdout=out.getvalue(), load_stdout=loaded_out, args=shown_args)
    if expected is not harness._MISSING:
        result["expected"] = harness.to_jsonable(expected)
    return result


# --------------------------------------------------------------------------- Bug Squash kits
def _purge_modules(root):
    """Forget modules loaded from `root`, so the next run imports your latest edits."""
    for name, module in list(sys.modules.items()):
        path = getattr(module, "__file__", None) or ""
        if path.startswith(root + os.sep):
            del sys.modules[name]


def _kit_key(root):
    prefix = root.rstrip(os.sep) + os.sep

    def key_of(filename):
        if not filename.startswith(prefix):
            return None
        rel = filename[len(prefix):]
        if rel.startswith((".venv", "venv")) or "site-packages" in rel:
            return None
        return rel.replace(os.sep, "/")
    return key_of


class _Collect:
    """pytest plugin: collects each test's outcome."""

    def __init__(self):
        self.reports = {}
        self.order = []

    def pytest_runtest_logreport(self, report):
        entry = self.reports.get(report.nodeid)
        if entry is None:
            self.order.append(report.nodeid)
            entry = self.reports[report.nodeid] = {"nodeid": report.nodeid, "outcome": "passed", "longrepr": ""}
        if report.failed:
            entry["outcome"] = "failed" if report.when == "call" else "error"
            entry["longrepr"] = (entry["longrepr"] + "\n" + report.longreprtext).strip()
        elif report.skipped and entry["outcome"] == "passed":
            entry["outcome"] = "skipped"
            reason = report.longrepr[2] if isinstance(report.longrepr, tuple) else str(report.longrepr)
            entry["longrepr"] = str(reason)
        if report.when == "call":
            entry["ms"] = round(report.duration * 1000, 1)

    def pytest_collectreport(self, report):
        if report.failed:
            self.order.append(report.nodeid or "collection")
            self.reports[report.nodeid or "collection"] = {"nodeid": report.nodeid or "collection",
                                                           "outcome": "error", "longrepr": report.longreprtext}

    def results(self):
        return [self.reports[n] for n in self.order]


def _tracing_plugin(nodeid, recorder, out):
    """A _Collect that also traces the test `nodeid` (needs pytest, so it's built on demand)."""
    import pytest

    class Tracing(_Collect):
        @pytest.hookimpl(wrapper=True)
        def pytest_runtest_call(self, item):
            if item.nodeid != nodeid:
                return (yield)
            with contextlib.redirect_stdout(out):
                recorder.start()
                try:
                    return (yield)
                finally:
                    recorder.stop()

    return Tracing()


def run_pytest(root, args, sys_path=()):
    """Run pytest in `root` with `args`; returns {"exit": code, "output": text, "tests": [...]}."""
    import pytest

    root = os.path.realpath(root)
    _purge_modules(root)
    for p in reversed([os.path.join(root, p) for p in sys_path]):
        if p not in sys.path:
            sys.path.insert(0, p)
    plugin = _Collect()
    out = io.StringIO()
    old = os.getcwd()
    os.chdir(root)
    sys.dont_write_bytecode = True
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = pytest.main(["-p", "no:cacheprovider", "-p", "no:faulthandler", "--color=no", *args],
                               plugins=[plugin])
    finally:
        os.chdir(old)
    return {"exit": int(code), "output": out.getvalue(), "tests": plugin.results()}


def debug_pytest(root, nodeid, breakpoints=None, watches=None, sys_path=(), extra_args=(), max_steps=MAX_STEPS):
    """Record one pytest test (`nodeid`) across every file under `root` (yours and the library's)."""
    import pytest

    root = os.path.realpath(root)
    _purge_modules(root)
    for p in reversed([os.path.join(root, p) for p in sys_path]):
        if p not in sys.path:
            sys.path.insert(0, p)
    key_of = _kit_key(root)

    def own_class(cls):
        module = sys.modules.get(cls.__module__)
        return bool(key_of(os.path.realpath(getattr(module, "__file__", "") or "")))

    test_out = io.StringIO()
    rec = Recorder(key_of, breakpoints, watches, max_steps, own_class, test_out)
    plugin = _tracing_plugin(nodeid, rec, test_out)
    out = io.StringIO()
    old = os.getcwd()
    os.chdir(root)
    sys.dont_write_bytecode = True
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = pytest.main(["-p", "no:cacheprovider", "-p", "no:faulthandler", "--color=no", "-q", "-s",
                                *extra_args, nodeid], plugins=[plugin])
    finally:
        rec.stop()
        os.chdir(old)
    tests = plugin.results()
    return {"exit": int(code), "output": out.getvalue(), "tests": tests, "stdout": test_out.getvalue(),
            "recording": rec.result()}


def main():
    """Server mode: read a spec on stdin, print one JSON line (after any output of the run)."""
    spec = json.loads(sys.stdin.read())
    sys.path.insert(0, os.getcwd())
    if spec["kind"] == "problem":
        result = debug_problem(spec["problem"], spec["code"], spec["index"], spec.get("breakpoints"),
                               spec.get("watches"), spec.get("base_url"))
    elif spec["kind"] == "custom":
        result = debug_custom(spec["code"], spec["call"], spec.get("expected", ""), spec.get("breakpoints"),
                              spec.get("watches"), spec.get("base_url"))
    elif spec["kind"] == "pytest_debug":
        result = debug_pytest(spec["root"], spec["nodeid"], spec.get("breakpoints"), spec.get("watches"),
                              spec.get("sys_path", ()), spec.get("extra_args", ()))
    else:
        result = run_pytest(spec["root"], spec["args"], spec.get("sys_path", ()))
    sys.stdout.write("\n" + MARKER + json.dumps(result) + "\n")


MARKER = "__DEBUGGER_RESULT__"

if __name__ == "__main__":
    main()
