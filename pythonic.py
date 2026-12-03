"""Pythonic review: spots Java habits in a solution and suggests the idiomatic rewrite.

Pure static analysis (the code is parsed, never run). Every rule is a small AST check with
a short message and a one-line suggestion. Hints are advice, not test failures.

    review(code, starter="") -> [{"line": 3, "rule": "range-len", "message": ..., "suggestion": ...}]

Names that appear in `starter` (e.g. a camelCase method the problem requires) are never
flagged.
"""
import ast
import io
import re
import tokenize

MUTABLE_CALLS = {"list", "dict", "set", "defaultdict", "deque", "Counter", "OrderedDict"}
CAMEL = re.compile(r"^[a-z]+[A-Z]\w*$")


def _hint(node, rule, message, suggestion):
    return {"line": getattr(node, "lineno", 0), "rule": rule, "message": message, "suggestion": suggestion}


def _is_call(node, name):
    return isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == name


def _is_len_call(node):
    return _is_call(node, "len") and len(node.args) == 1


def _same(a, b):
    return ast.dump(a) == ast.dump(b)


def _const(node, *values):
    return isinstance(node, ast.Constant) and any(node.value is v for v in values)


class _Reviewer(ast.NodeVisitor):
    def __init__(self, allowed_names):
        self.hints = []
        self.allowed = allowed_names
        self.loop_depth = 0
        self.str_vars = [set()]  # per function scope: names last assigned a string literal

    def add(self, *args):
        self.hints.append(_hint(*args))

    # ----------------------------------------------------------------- loops
    def visit_For(self, node):
        it = node.iter
        counting = isinstance(node.target, ast.Name) and node.target.id == "_"  # "repeat len(q) times" (BFS levels)
        if _is_call(it, "range") and len(it.args) == 1 and _is_len_call(it.args[0]) and not counting:
            self.add(node, "range-len", "`for i in range(len(xs))` is a Java-style index loop.",
                     "Iterate directly (`for x in xs`), or use `for i, x in enumerate(xs)` if you need the index.")
        if (isinstance(it, ast.Call) and isinstance(it.func, ast.Attribute) and it.func.attr == "keys"
                and not it.args):
            self.add(node, "dict-keys", "Iterating over `d.keys()` is redundant.",
                     "Use `for k in d:` (or `for k, v in d.items():` when you need values too).")
        self._check_append_loop(node)
        self.loop_depth += 1
        self.generic_visit(node)
        self.loop_depth -= 1

    def visit_While(self, node):
        t = node.test
        if (isinstance(t, ast.Compare) and len(t.ops) == 1 and isinstance(t.ops[0], ast.Lt)
                and isinstance(t.left, ast.Name) and _is_len_call(t.comparators[0])
                and self._steps_by_one(node.body, t.left.id)):
            self.add(node, "while-index", f"`while {t.left.id} < len(...)` walks a sequence by index.",
                     "Use `for x in xs` / `enumerate`, unless you really move the index by varying steps.")
        self.loop_depth += 1
        self.generic_visit(node)
        self.loop_depth -= 1

    @staticmethod
    def _steps_by_one(body, name):
        """The loop's own statements include `name += 1` (an index walking one item at a time)."""
        return any(isinstance(st, ast.AugAssign) and isinstance(st.op, ast.Add) and isinstance(st.target, ast.Name)
                   and st.target.id == name and isinstance(st.value, ast.Constant) and st.value.value == 1
                   for st in body)

    def _check_append_loop(self, node):
        """`out = []` then `for x in xs: out.append(f(x))` (optionally under one `if`)."""
        body = node.body
        if node.orelse or len(body) != 1:
            return
        stmt = body[0]
        if isinstance(stmt, ast.If) and not stmt.orelse and len(stmt.body) == 1:
            stmt = stmt.body[0]
        if (isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Call)
                and isinstance(stmt.value.func, ast.Attribute) and stmt.value.func.attr == "append"
                and isinstance(stmt.value.func.value, ast.Name) and len(stmt.value.args) == 1
                and stmt.value.func.value.id in self._empty_lists):
            name = stmt.value.func.value.id
            self.add(node, "append-loop", f"Building `{name}` with a loop of `.append` calls.",
                     f"A comprehension says it in one line: `{name} = [f(x) for x in xs if cond]`.")

    # ------------------------------------------------------------ functions
    def visit_FunctionDef(self, node):
        defaults = node.args.defaults + [d for d in node.args.kw_defaults if d is not None]
        for d in defaults:
            if isinstance(d, (ast.List, ast.Dict, ast.Set)) or (
                    isinstance(d, ast.Call) and isinstance(d.func, ast.Name) and d.func.id in MUTABLE_CALLS):
                self.add(d, "mutable-default", "A mutable default argument is shared between calls.",
                         "Default to `None` and create it inside: `if items is None: items = []`.")
        if CAMEL.match(node.name) and node.name not in self.allowed:
            self.add(node, "camel-case", f"`{node.name}` is camelCase.",
                     "Python uses snake_case for functions, methods and variables (PEP 8).")
        self._check_return_bool(node.body)
        self._check_getter_setter(node)
        saved = self._empty_lists
        self._empty_lists = self._collect_empty_lists(node.body)
        self.str_vars.append(set())
        self.generic_visit(node)
        self.str_vars.pop()
        self._empty_lists = saved

    visit_AsyncFunctionDef = visit_FunctionDef

    _empty_lists = set()

    @staticmethod
    def _collect_empty_lists(body):
        names = set()
        for stmt in body:
            if (isinstance(stmt, ast.Assign) and len(stmt.targets) == 1 and isinstance(stmt.targets[0], ast.Name)
                    and isinstance(stmt.value, ast.List) and not stmt.value.elts):
                names.add(stmt.targets[0].id)
        return names

    def _check_getter_setter(self, node):
        name, body = node.name, node.body
        if len(body) != 1 or not (name.startswith("get_") or name.startswith("set_")
                                  or re.match(r"^(get|set)[A-Z]", name)):
            return
        stmt = body[0]
        trivial_get = (isinstance(stmt, ast.Return) and isinstance(stmt.value, ast.Attribute)
                       and isinstance(stmt.value.value, ast.Name) and stmt.value.value.id == "self"
                       and len(node.args.args) == 1)
        trivial_set = (isinstance(stmt, ast.Assign) and len(stmt.targets) == 1
                       and isinstance(stmt.targets[0], ast.Attribute)
                       and isinstance(stmt.targets[0].value, ast.Name) and stmt.targets[0].value.id == "self"
                       and isinstance(stmt.value, ast.Name) and len(node.args.args) == 2)
        if (trivial_get or trivial_set) and name not in self.allowed:
            self.add(node, "getter-setter", f"`{name}` is a trivial getter/setter.",
                     "Use a plain attribute (`obj.x`); switch to `@property` later only if you need logic.")

    def _check_return_bool(self, body):
        for stmt in body:
            if (isinstance(stmt, ast.If) and len(stmt.body) == 1 and len(stmt.orelse) == 1
                    and isinstance(stmt.body[0], ast.Return) and isinstance(stmt.orelse[0], ast.Return)
                    and _const(stmt.body[0].value, True, False) and _const(stmt.orelse[0].value, True, False)
                    and stmt.body[0].value.value is not stmt.orelse[0].value.value):
                self.add(stmt, "return-bool", "`if cond: return True else: return False`.",
                         "Return the condition itself: `return cond` (or `return not cond`).")

    # ---------------------------------------------------------- statements
    def visit_If(self, node):
        self._check_counting(node)
        self._check_len_test(node.test, node)
        self.generic_visit(node)

    def _check_counting(self, node):
        """`if k in d: d[k] += x  else: d[k] = x` (or the `not in` version)."""
        t = node.test
        if not (isinstance(t, ast.Compare) and len(t.ops) == 1 and isinstance(t.ops[0], (ast.In, ast.NotIn))
                and node.orelse and len(node.body) == 1 and len(node.orelse) == 1):
            return
        branches = [node.body[0], node.orelse[0]]
        targets = []
        for b in branches:
            if isinstance(b, (ast.Assign, ast.AugAssign)):
                tgt = b.targets[0] if isinstance(b, ast.Assign) else b.target
                if isinstance(tgt, ast.Subscript):
                    targets.append(tgt)
        if (len(targets) == 2 and _same(targets[0].value, t.comparators[0]) and _same(targets[1].value, t.comparators[0])
                and any(isinstance(b, ast.AugAssign) for b in branches)):
            self.add(node, "manual-count", "Counting with `if key in d: ... else: d[key] = ...`.",
                     "Use `d[key] = d.get(key, 0) + n`, a `defaultdict(int)`, or `Counter`.")

    def visit_IfExp(self, node):
        if _const(node.body, True) and _const(node.orelse, False):
            self.add(node, "bool-ternary", "`True if cond else False`.", "The condition is already a bool: use `cond` (or `bool(cond)`).")
        self.generic_visit(node)

    def _check_len_test(self, test, node):
        if (isinstance(test, ast.Compare) and len(test.ops) == 1 and _is_len_call(test.left)
                and isinstance(test.comparators[0], ast.Constant) and test.comparators[0].value == 0
                and isinstance(test.ops[0], (ast.Eq, ast.NotEq, ast.Gt))):
            self.add(node, "len-test", "`len(x) == 0` / `len(x) > 0` as a condition.",
                     "Empty containers are falsy: `if not x:` / `if x:`.")

    def visit_Compare(self, node):
        for op, right in zip(node.ops, node.comparators):
            if isinstance(op, (ast.Eq, ast.NotEq)) and (_const(right, None) or _const(node.left, None)):
                self.add(node, "none-compare", "Comparing to `None` with `==` / `!=`.",
                         "Use `is None` / `is not None` (identity, and immune to custom `__eq__`).")
            elif isinstance(op, (ast.Eq, ast.NotEq)) and (_const(right, True, False)):
                self.add(node, "bool-compare", "Comparing to `True` / `False` with `==`.",
                         "Use the value directly: `if flag:` / `if not flag:`.")
            elif (isinstance(op, (ast.Eq, ast.NotEq)) and _is_call(node.left, "type")
                  and len(node.left.args) == 1):
                self.add(node, "type-compare", "`type(x) == T` ignores subclasses.",
                         "Use `isinstance(x, T)`.")
            if (isinstance(op, (ast.In, ast.NotIn)) and isinstance(right, ast.Call)
                    and isinstance(right.func, ast.Attribute) and right.func.attr == "keys" and not right.args):
                self.add(node, "dict-keys", "`k in d.keys()` is redundant.", "Use `k in d`.")
        self.generic_visit(node)

    def visit_UnaryOp(self, node):
        if (isinstance(node.op, ast.Not) and isinstance(node.operand, ast.Compare)
                and len(node.operand.ops) == 1 and isinstance(node.operand.ops[0], (ast.In, ast.Is))):
            op = "not in" if isinstance(node.operand.ops[0], ast.In) else "is not"
            self.add(node, "not-in", f"`not x {op.split()[-1]} y` reads backwards.", f"Write `x {op} y`.")
        self.generic_visit(node)

    def visit_Assign(self, node):
        if (len(node.targets) == 1 and isinstance(node.targets[0], ast.Attribute)
                and _is_call(node.value, "open")):
            node.value._in_with = True  # a long-lived handle owned by an object (closed in its own method)
        if len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            name = node.targets[0].id
            if isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
                self.str_vars[-1].add(name)
            else:
                self.str_vars[-1].discard(name)
            if CAMEL.match(name) and name not in self.allowed:
                self.add(node, "camel-case", f"`{name}` is camelCase.", "Use snake_case for variables (PEP 8).")
        self.generic_visit(node)

    def visit_AugAssign(self, node):
        if (self.loop_depth and isinstance(node.op, ast.Add) and isinstance(node.target, ast.Name)
                and node.target.id in self.str_vars[-1]):
            self.add(node, "str-concat-loop", f"Building the string `{node.target.id}` with `+=` in a loop.",
                     "Collect the pieces in a list (or a generator) and `\"\".join(...)` them once.")
        self.generic_visit(node)

    def visit_BinOp(self, node):
        if isinstance(node.op, ast.Add) and (_is_call(node.right, "str") or _is_call(node.left, "str")):
            self.add(node, "str-plus", "Building a string with `+ str(x) +`.",
                     "Use an f-string: `f\"total: {x}\"`.")
            return  # one hint per chain
        self.generic_visit(node)

    def visit_Call(self, node):
        if _is_call(node, "open") and not getattr(node, "_in_with", False):
            self.add(node, "open-without-with", "`open(...)` outside a `with` block.",
                     "Use `with open(path) as f:` so the file is closed even if an error is raised.")
        self.generic_visit(node)

    def visit_With(self, node):
        for item in node.items:
            if _is_call(item.context_expr, "open"):
                item.context_expr._in_with = True
        self.generic_visit(node)

    def visit_Subscript(self, node):
        v = node.value
        if (_is_call(v, "sorted") and isinstance(node.slice, ast.Constant)
                and node.slice.value in (0, -1)):
            fn = "min" if node.slice.value == 0 else "max"
            self.add(node, "sorted-index", f"`sorted(...)[{node.slice.value}]` sorts everything to get one item.",
                     f"Use `{fn}(...)` (O(n)), with the same `key=` if you had one.")
        self.generic_visit(node)

    def visit_ExceptHandler(self, node):
        if node.type is None:
            self.add(node, "bare-except", "A bare `except:` also catches KeyboardInterrupt and SystemExit.",
                     "Catch what you expect: `except ValueError:` (or at most `except Exception:`).")
        elif len(node.body) == 1 and isinstance(node.body[0], ast.Pass):
            self.add(node, "silent-except", "An exception is caught and silently ignored.",
                     "Handle it, log it, or let it propagate; use `contextlib.suppress(...)` if ignoring is intended.")
        self.generic_visit(node)


def _swap_hints(tree):
    """`tmp = a; a = b; b = tmp` -> `a, b = b, a`."""
    hints = []
    for node in ast.walk(tree):
        body = getattr(node, "body", None)
        if not isinstance(body, list):
            continue
        for s1, s2, s3 in zip(body, body[1:], body[2:]):
            if all(isinstance(s, ast.Assign) and len(s.targets) == 1 for s in (s1, s2, s3)):
                t1, v1 = s1.targets[0], s1.value
                t2, v2 = s2.targets[0], s2.value
                t3, v3 = s3.targets[0], s3.value
                names = [getattr(n, "id", None) for n in (t1, v1, t2, v2, t3, v3)]
                if None not in names and names[1] == names[2] and names[3] == names[4] and names[5] == names[0]:
                    hints.append(_hint(s1, "temp-swap", "Swapping through a temporary variable.",
                                       "Python swaps in one line: `a, b = b, a`."))
    return hints


def _token_hints(code):
    hints = []
    try:
        tokens = list(tokenize.generate_tokens(io.StringIO(code).readline))
    except (tokenize.TokenError, IndentationError, SyntaxError):
        return hints
    for i, tok in enumerate(tokens):
        if tok.type == tokenize.OP and tok.string == ";":
            nxt = tokens[i + 1] if i + 1 < len(tokens) else None
            if nxt is None or nxt.type in (tokenize.NEWLINE, tokenize.NL, tokenize.COMMENT, tokenize.ENDMARKER):
                hints.append({"line": tok.start[0], "rule": "semicolon", "message": "A trailing `;`.",
                              "suggestion": "Python statements end at the newline; drop the semicolon."})
        if tok.type == tokenize.NAME and tok.string in ("if", "while", "elif") and i + 1 < len(tokens):
            nxt = tokens[i + 1]
            if nxt.string == "(":
                depth, j = 0, i + 1
                while j < len(tokens):
                    if tokens[j].string == "(":
                        depth += 1
                    elif tokens[j].string == ")":
                        depth -= 1
                        if depth == 0:
                            break
                    j += 1
                one_line = j < len(tokens) and tokens[j].start[0] == nxt.start[0]  # multi-line parens are idiomatic
                if one_line and j + 1 < len(tokens) and tokens[j + 1].string == ":":
                    hints.append({"line": tok.start[0], "rule": "paren-condition",
                                  "message": f"Parentheses around the `{tok.string}` condition.",
                                  "suggestion": f"Write `{tok.string} x > 0:`; the parentheses are Java syntax."})
    return hints


def _names(code):
    try:
        return {n.id for n in ast.walk(ast.parse(code)) if isinstance(n, ast.Name)} | {
            n.name for n in ast.walk(ast.parse(code)) if isinstance(n, (ast.FunctionDef, ast.ClassDef))} | {
            n.attr for n in ast.walk(ast.parse(code)) if isinstance(n, ast.Attribute)}
    except SyntaxError:
        return set(re.findall(r"\w+", code))


def review(code, starter=""):
    """Return Pythonic-style hints for `code`, sorted by line. Unparseable code gets none."""
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return []
    reviewer = _Reviewer(_names(starter) if starter else set())
    reviewer.visit(tree)
    hints = reviewer.hints + _swap_hints(tree) + _token_hints(code)
    seen, unique = set(), []
    for h in sorted(hints, key=lambda h: (h["line"], h["rule"])):
        if (h["line"], h["rule"]) not in seen:
            seen.add((h["line"], h["rule"]))
            unique.append(h)
    return unique
