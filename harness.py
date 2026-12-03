"""Runs inside a child process: loads the user's solution and executes test cases.

Reads a JSON spec on stdin and prints a single JSON line with the results.
Kept dependency-free on purpose so it runs with `python -I`.
"""
import contextlib
import copy
import io
import json
import os
import signal
import sys
import tempfile
import time
import traceback

MARKER = "__PRACTICE_RESULTS__"
DEFAULT_TEST_LIMIT_MS = 2000   # per test, unless the test sets its own limit
AFTER_TIMEOUT_LIMIT_MS = 500   # once something timed out, don't wait long on every remaining test


class TestTimeout(BaseException):
    """Raised by the per-test alarm. A BaseException, so `except Exception` in solutions can't swallow it."""


def _on_alarm(_signum, _frame):
    raise TestTimeout()


def generate(code):
    """Run a test's input generator (a snippet that sets `args`, and optionally `expected`)."""
    scope = {"__name__": "generator"}
    exec(compile(code, "<generator>", "exec"), scope)
    return scope["args"], scope.get("expected", _MISSING)


_MISSING = object()


def to_jsonable(value):
    """Convert common Python values (tuples, sets, objects) into JSON-friendly ones."""
    if isinstance(value, (str, int, float, bool)) or value is None:
        return value
    if isinstance(value, dict):
        return {str(k): to_jsonable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [to_jsonable(v) for v in value]
    if isinstance(value, (set, frozenset)):
        items = [to_jsonable(v) for v in value]
        try:
            return sorted(items)
        except TypeError:
            return items
    return repr(value)


def short_traceback(exc):
    """Hide harness frames so the user only sees lines from their own code."""
    frames = [f for f in traceback.extract_tb(exc.__traceback__)
              if f.filename in ("solution.py", "<test>", "<your tests>")]
    lines = ["Traceback (most recent call last):\n"]
    lines += traceback.format_list(frames)
    lines += traceback.format_exception_only(type(exc), exc)
    return "".join(lines)


# --------------------------------------------------------------------- linked lists and trees
# LeetCode's node classes, predefined for the user's code like on LeetCode. Tests store lists
# and level-order arrays; `structures` in the problem says which arguments to convert.
class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next

    def __repr__(self):
        return f"ListNode({to_list(self, limit=20)})"


class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right

    def __repr__(self):
        return f"TreeNode({to_tree(self)})"


def build_list(values, pos=-1):
    """[1, 2, 3] -> 1 -> 2 -> 3. With pos >= 0 the tail links back to node `pos` (a cycle)."""
    nodes = [ListNode(v) for v in values]
    for a, b in zip(nodes, nodes[1:]):
        a.next = b
    if nodes and pos >= 0:
        nodes[-1].next = nodes[pos]
    return nodes[0] if nodes else None


def to_list(head, limit=100_000):
    out = []
    while head is not None:
        if len(out) >= limit:
            if limit < 100_000:
                return out + ["..."]
            raise ValueError("The list has a cycle (or is far too long).")
        out.append(head.val)
        head = head.next
    return out


def build_tree(values):
    """Level order with None for gaps, like LeetCode: [3, 9, 20, None, None, 15, 7]."""
    if not values or values[0] is None:
        return None
    root = TreeNode(values[0])
    queue, i = [root], 1
    for node in queue:
        if i >= len(values):
            break
        for side in ("left", "right"):
            if i < len(values) and values[i] is not None:
                child = TreeNode(values[i])
                setattr(node, side, child)
                queue.append(child)
            i += 1
    return root


def to_tree(root):
    out, queue = [], [root]
    for node in queue:
        out.append(None if node is None else node.val)
        if node is not None:
            queue += [node.left, node.right]
    while out and out[-1] is None:
        out.pop()
    return out


def find_node(root, val):
    stack = [root]
    while stack:
        node = stack.pop()
        if node is None:
            continue
        if node.val == val:
            return node
        stack += [node.left, node.right]
    raise ValueError(f"No node with value {val!r} in the tree.")


STRUCTURE_HELPERS = {"ListNode": ListNode, "TreeNode": TreeNode, "build_list": build_list, "to_list": to_list,
                     "build_tree": build_tree, "to_tree": to_tree, "find_node": find_node}


def adapt_args(args, kinds):
    """Convert stored arguments: "list" ([1, 2] -> ListNode), "cycle" ([values, pos]),
    "tree" (level order -> TreeNode), "node" (a value -> that node of the first tree argument)."""
    out = list(args)
    for i, kind in enumerate(kinds or []):
        if kind == "list":
            out[i] = build_list(out[i])
        elif kind == "cycle":
            out[i] = build_list(*out[i])
        elif kind == "tree":
            out[i] = build_tree(out[i])
    for i, kind in enumerate(kinds or []):
        if kind == "node":
            out[i] = find_node(out[kinds.index("tree")], out[i])
    return out


def adapt_result(value, kind):
    if kind == "list":
        return to_list(value)
    if kind == "tree":
        return to_tree(value)
    if kind == "node":
        return None if value is None else value.val
    return value


def run_function(namespace, entry, args):
    fn = namespace.get(entry)
    if not callable(fn):
        raise NameError(f"Could not find a function named '{entry}' in your code.")
    return fn(*args)


def run_class(namespace, entry, args):
    """LeetCode-style design problems: args = [operations, arguments]."""
    cls = namespace.get(entry)
    if not isinstance(cls, type):
        raise NameError(f"Could not find a class named '{entry}' in your code.")
    operations, arguments = args
    obj = cls(*arguments[0])
    outputs = [None]
    for op, op_args in zip(operations[1:], arguments[1:]):
        outputs.append(getattr(obj, op)(*op_args))
    return outputs


def run_script(namespace, entry, args):
    """Multi-part problems: args = [python_snippet] (or [base_url, snippet]). The snippet sees
    the user's code plus a fresh `tmpdir` (and `base_url`), and stores its answer in `result`."""
    scope = dict(namespace)
    scope["tmpdir"] = tempfile.mkdtemp(prefix="t", dir=os.getcwd())
    if len(args) > 1:  # problems that talk to the mock server get its URL first
        scope["base_url"] = args[0]
    exec(compile(args[-1], "<test>", "exec"), scope)
    return scope.get("result")


def main():
    sys.path.insert(0, os.getcwd())  # lets tests import practice_helpers (we run with -I)
    spec = json.loads(sys.stdin.read())
    with open("solution.py", encoding="utf-8") as f:
        source = f.read()

    results = []
    namespace = {"__name__": "solution", **STRUCTURE_HELPERS}
    structures = spec.get("structures") or {}
    load_out = io.StringIO()
    try:
        code = compile(source, "solution.py", "exec")
        with contextlib.redirect_stdout(load_out):
            exec(code, namespace)
    except BaseException as exc:  # noqa: BLE001 - report anything, including SyntaxError
        detail = short_traceback(exc) if not isinstance(exc, SyntaxError) else "".join(
            traceback.format_exception_only(type(exc), exc)
        )
        print(MARKER + json.dumps({"load_error": detail, "stdout": load_out.getvalue()}))
        return

    runner = {"class": run_class, "script": run_script}.get(spec["mode"], run_function)
    can_alarm = hasattr(signal, "setitimer")
    if can_alarm:
        signal.signal(signal.SIGALRM, _on_alarm)
    limits = spec.get("limits") or [None] * len(spec["tests"])
    budget = spec.get("budget_s", 60)
    run_started = time.perf_counter()
    timed_out = False
    for args, limit_ms in zip(spec["tests"], limits):
        if time.perf_counter() - run_started > budget:
            results.append({"actual": None, "stdout": "", "ms": 0,
                            "error": "Not run: the run's time budget was used up by earlier slow tests."})
            continue
        out = io.StringIO()
        expected = _MISSING
        try:
            if isinstance(args, dict) and "__gen__" in args:
                args, expected = generate(args["__gen__"])
            else:
                args = copy.deepcopy(args)
        except BaseException as exc:  # noqa: BLE001 - a broken generator is the app's bug, but report it
            results.append({"actual": None, "stdout": "", "ms": 0, "error": "Test generator failed: " + repr(exc)})
            continue
        limit_ms = limit_ms or (AFTER_TIMEOUT_LIMIT_MS if timed_out else DEFAULT_TEST_LIMIT_MS)
        start = time.perf_counter()
        try:
            if can_alarm:
                signal.setitimer(signal.ITIMER_REAL, limit_ms / 1000)
            with contextlib.redirect_stdout(out):
                if structures:
                    args = adapt_args(args, structures.get("args"))
                actual = runner(namespace, spec["entry"], args)
                if structures:
                    actual = adapt_result(actual, structures.get("result"))
            if can_alarm:
                signal.setitimer(signal.ITIMER_REAL, 0)
            results.append({"actual": to_jsonable(actual), "error": None})
        except TestTimeout:
            timed_out = True
            results.append({"actual": None, "error": (
                f"Time limit exceeded: stopped after {limit_ms} ms. "
                "Look for an infinite loop, or an algorithm that's too slow for this input size (e.g. O(n²) where O(n) is needed).")})
        except BaseException as exc:  # noqa: BLE001
            if can_alarm:
                signal.setitimer(signal.ITIMER_REAL, 0)
            results.append({"actual": None, "error": short_traceback(exc)})
        results[-1]["stdout"] = out.getvalue()
        results[-1]["ms"] = round((time.perf_counter() - start) * 1000, 2)
        if expected is not _MISSING:
            results[-1]["expected"] = to_jsonable(expected)

    report = {"results": results, "stdout": load_out.getvalue()}
    if spec.get("user_tests"):
        report["user_tests"] = run_user_tests(namespace, spec["user_tests"], spec.get("base_url"), can_alarm)
    print(MARKER + json.dumps(report))


def _short(value, limit=300):
    text = repr(value)
    return text if len(text) <= limit else text[:limit] + "…"


def run_user_tests(namespace, code, base_url, can_alarm):
    """The candidate's own tests, run against their solution, one statement at a time.

    Each `assert` is checked on its own, so one failure doesn't hide the rest; for
    `assert a == b` the report shows both sides. A bare expression (`two_sum([3, 3], 6)`)
    reports its value, like LeetCode's custom input. Other statements (imports, setup,
    loops) just run.
    """
    import ast

    scope = dict(namespace)
    scope["tmpdir"] = tempfile.mkdtemp(prefix="u", dir=os.getcwd())
    if base_url:
        scope["base_url"] = base_url
    try:
        tree = ast.parse(code, "<your tests>")
    except SyntaxError as exc:
        return {"error": "".join(traceback.format_exception_only(type(exc), exc)), "stdout": "", "cases": []}

    def evaluate(node):
        expr = ast.fix_missing_locations(ast.Expression(body=node))
        return eval(compile(expr, "<your tests>", "eval"), scope)

    def source(node):
        return (ast.get_source_segment(code, node) or "").strip()

    out, cases, error = io.StringIO(), [], None
    try:
        if can_alarm:
            signal.setitimer(signal.ITIMER_REAL, DEFAULT_TEST_LIMIT_MS * 2.5 / 1000)
        with contextlib.redirect_stdout(out):
            for node in tree.body:
                case = {"line": node.lineno, "source": source(node)}
                try:
                    if isinstance(node, ast.Assert):
                        case["kind"] = "assert"
                        test = node.test
                        if isinstance(test, ast.Compare) and len(test.ops) == 1 and isinstance(test.ops[0], ast.Eq):
                            got, want = evaluate(test.left), evaluate(test.comparators[0])
                            case.update(passed=bool(got == want), got=_short(got), expected=_short(want))
                        else:
                            case["passed"] = bool(evaluate(test))
                            if not case["passed"] and node.msg is not None:
                                case["message"] = str(evaluate(node.msg))
                    elif isinstance(node, ast.Expr) and not (
                            isinstance(node.value, ast.Constant) or
                            (isinstance(node.value, ast.Call) and getattr(node.value.func, "id", "") == "print")):
                        case.update(kind="expr", passed=True, got=_short(evaluate(node.value)))
                    else:
                        exec(compile(ast.Module(body=[node], type_ignores=[]), "<your tests>", "exec"), scope)
                        continue
                except TestTimeout:
                    raise
                except BaseException as exc:  # noqa: BLE001 - report it against this statement
                    case.update(kind=case.get("kind", "stmt"), passed=False, error=short_traceback(exc))
                cases.append(case)
    except TestTimeout:
        error = f"Your tests took longer than {DEFAULT_TEST_LIMIT_MS * 2.5 / 1000:g} s."
    finally:
        if can_alarm:
            signal.setitimer(signal.ITIMER_REAL, 0)
    failed = [c for c in cases if not c["passed"]]
    if failed and not error:
        first = failed[0]
        error = f"line {first['line']}: " + (first.get("error") or f"{first['source']} failed").strip().splitlines()[-1]
    return {"error": error, "stdout": out.getvalue(), "cases": cases}


if __name__ == "__main__":
    main()
