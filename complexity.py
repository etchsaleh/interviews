"""Estimate the time and space complexity of a solution from its code, with reasons.

analyze(code, entry, mode) reads the code's structure: loops over the input multiply, `sorted`
costs n log n, `in` on a list costs n but on a set 1, `pop(0)` shifts the list, recursion that
branches without memoization is exponential, a visited check makes a traversal linear, a
window that only shrinks is amortized, and so on. It returns the estimate plus line-by-line
reasons.

Sizes: n is the size of the input; k is the size of one item of it (a word in a list of
words, a row of a grid). Several inputs (V and E, two lists) are folded into n. This is an
estimate: the exact complexity of arbitrary code is undecidable.
"""
import ast

# ------------------------------------------------------------------ costs
# (exponential, power of n, power of log n, power of k, power of log k); tuples compare in growth order.
ONE, LOG, N, NLOGN, N2, EXP = (0, 0, 0, 0, 0), (0, 0, 1, 0, 0), (0, 1, 0, 0, 0), (0, 1, 1, 0, 0), (0, 2, 0, 0, 0), (1, 0, 0, 0, 0)
SUP = {2: "²", 3: "³", 4: "⁴", 5: "⁵"}


def mul(a, b):
    if a[0] or b[0]:
        return EXP
    return (0, min(a[1] + b[1], 5), min(a[2] + b[2], 2), min(a[3] + b[3], 3), min(a[4] + b[4], 2))


def on_item(c):
    """The same cost, but over one item of the input (size k) instead of the whole input."""
    return c if c[0] else (0, 0, 0, c[1] + c[3], c[2] + c[4])


def _power(sym, p):
    return "" if p == 0 else sym if p == 1 else sym + SUP.get(p, f"^{p}")


def fmt(c):
    if c[0]:
        return "O(2ⁿ)"
    parts = [_power("n", c[1]), "log n" if c[2] == 1 else "log² n" if c[2] == 2 else "",
             ("·" if c[1] or c[2] else "") + _power("k", c[3]) if c[3] else "",
             "log k" if c[4] == 1 else "log² k" if c[4] == 2 else ""]
    body = " ".join(p for p in parts if p).replace(" ·", "·") or "1"
    return f"O({body})"


# ------------------------------------------------------------------ tables
SET_LIKE = {"set", "dict", "Counter", "defaultdict", "OrderedDict", "frozenset"}
SEQ_LIKE = {"list", "str", "tuple", "deque"}
CONSTANT_ITERABLES = {"ascii_lowercase", "ascii_uppercase", "ascii_letters", "digits", "punctuation",
                      "DIRECTIONS", "DIRS", "NEIGHBOURS", "NEIGHBORS", "MOVES"}
SCANS = {"sum", "min", "max", "any", "all"}            # O(n) over one iterable, O(1) over a few arguments
BUILTIN_COST = {
    "sorted": (NLOGN, "sorting costs n log n"), "sum": (N, "goes through every item"), "min": (N, "scans every item"),
    "max": (N, "scans every item"), "any": (N, "may scan every item"), "all": (N, "may scan every item"),
    "list": (N, "copies into a new list"), "set": (N, "builds a set from the items"), "tuple": (N, "copies into a tuple"),
    "dict": (N, "builds a dict"), "frozenset": (N, "builds a frozenset"), "Counter": (N, "counts every item"),
    "heapify": (N, "heapify is linear"), "heappush": (LOG, "a heap push costs log n"),
    "heappop": (LOG, "a heap pop costs log n"), "heappushpop": (LOG, "a heap push+pop costs log n"),
    "heapreplace": (LOG, "a heap replace costs log n"), "nlargest": (NLOGN, "nlargest costs n log k"),
    "nsmallest": (NLOGN, "nsmallest costs n log k"), "bisect_left": (LOG, "binary search costs log n"),
    "bisect_right": (LOG, "binary search costs log n"), "bisect": (LOG, "binary search costs log n"),
    "insort": (N, "insort shifts the items after the insertion point"), "insort_left": (N, "insort shifts items"),
    "reduce": (N, "folds every item"), "deepcopy": (N, "copies everything"), "join": (N, "builds a new string"),
}
ALLOCATING = {"list", "set", "dict", "tuple", "sorted", "Counter", "frozenset", "deque", "defaultdict", "OrderedDict"}
METHOD_COST = {
    "list": {"append": ONE, "pop": ONE, "insert": N, "remove": N, "index": N, "count": N, "copy": N, "extend": N,
             "reverse": N, "sort": NLOGN, "clear": ONE},
    "deque": {"append": ONE, "appendleft": ONE, "pop": ONE, "popleft": ONE, "extend": N, "rotate": N, "remove": N,
              "index": N, "count": N},
    "set": {"add": ONE, "remove": ONE, "discard": ONE, "pop": ONE, "update": N, "copy": N, "union": N,
            "intersection": N, "difference": N, "issubset": N},
    "dict": {"get": ONE, "pop": ONE, "setdefault": ONE, "keys": ONE, "values": ONE, "items": ONE, "update": N,
             "copy": N, "popitem": ONE, "most_common": NLOGN, "move_to_end": ONE},
    "str": {m: N for m in ("join", "split", "replace", "strip", "lstrip", "rstrip", "lower", "upper", "find", "index",
                           "count", "encode", "splitlines", "casefold", "title", "isdigit", "isalpha", "isalnum")},
}
for _alias in ("Counter", "defaultdict", "OrderedDict"):
    METHOD_COST[_alias] = METHOD_COST["dict"]
METHOD_COST["frozenset"] = METHOD_COST["set"]
UNKNOWN_METHOD = {"append": ONE, "add": ONE, "get": ONE, "popleft": ONE, "appendleft": ONE, "setdefault": ONE,
                  "discard": ONE, "keys": ONE, "values": ONE, "items": ONE, "move_to_end": ONE,
                  "sort": NLOGN, "most_common": NLOGN, "join": N, "split": N, "replace": N, "index": N, "count": N,
                  "remove": N, "copy": N, "extend": N, "insert": N}
MUTATORS = {"append", "appendleft", "add", "extend", "insert", "setdefault", "update"}
METHOD_REASON = {
    "insert": "insert shifts the items after it", "remove": "remove searches for the item", "index": "index searches",
    "count": "count scans every item", "sort": "sorting costs n log n", "most_common": "most_common sorts the counts",
    "join": "join builds a new string", "split": "split scans the string", "replace": "replace scans the string",
    "copy": "copy duplicates every item", "extend": "extend adds every item", "update": "update adds every item",
}
POINTERS = {"lo", "hi", "low", "high", "left", "right", "l", "r", "start", "end", "i", "j"}


def _name_of(node):
    """'x' for x, 'self.x' for self.x, else None."""
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
        return f"{node.value.id}.{node.attr}"
    return None


def _root(node):
    while isinstance(node, (ast.Subscript, ast.Attribute, ast.Call)):
        node = node.value if not isinstance(node, ast.Call) else node.func
    return node.id if isinstance(node, ast.Name) else None


def _type_of_annotation(ann):
    if ann is None:
        return None
    base = ann.value if isinstance(ann, ast.Subscript) else ann
    name = base.id if isinstance(base, ast.Name) else base.attr if isinstance(base, ast.Attribute) else None
    return {"list": "list", "List": "list", "str": "str", "set": "set", "Set": "set", "dict": "dict", "Dict": "dict",
            "int": "int", "float": "int", "bool": "int", "deque": "deque", "tuple": "tuple"}.get(name)


def _type_of_value(value):
    if isinstance(value, (ast.List, ast.ListComp)):
        return "list"
    if isinstance(value, (ast.Set, ast.SetComp)):
        return "set"
    if isinstance(value, (ast.Dict, ast.DictComp)):
        return "dict"
    if isinstance(value, ast.Constant):
        return "str" if isinstance(value.value, str) else "int" if isinstance(value.value, (int, float)) else None
    if isinstance(value, ast.JoinedStr):
        return "str"
    if isinstance(value, ast.BinOp):
        if isinstance(value.left, ast.List):
            return "list"
        if isinstance(value.op, (ast.Sub, ast.FloorDiv, ast.Mod)):
            return "int"
    if isinstance(value, ast.Call):
        f = value.func
        name = f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else None
        return {"set": "set", "frozenset": "set", "dict": "dict", "list": "list", "sorted": "list", "deque": "deque",
                "Counter": "Counter", "defaultdict": "defaultdict", "OrderedDict": "OrderedDict", "str": "str",
                "len": "int", "int": "int", "tuple": "tuple", "split": "list", "join": "str", "lower": "str",
                "strip": "str"}.get(name)
    return None


def _is_constant_size(node):
    """Literal collections and well-known fixed alphabets don't grow with the input."""
    if isinstance(node, (ast.List, ast.Tuple, ast.Set)) and all(
            isinstance(e, (ast.Constant, ast.Tuple, ast.UnaryOp)) for e in node.elts):
        return True
    if isinstance(node, ast.Constant):
        return True
    name = node.attr if isinstance(node, ast.Attribute) else node.id if isinstance(node, ast.Name) else None
    return name in CONSTANT_ITERABLES


class _Function:
    def __init__(self, node, cls=None):
        self.node, self.cls = node, cls
        self.name = node.name
        self.qualname = f"{cls}.{node.name}" if cls else node.name
        self.time = self.space = ONE
        self.notes = []
        self.done = False
        self.amortized = False  # a traversal with a visited check: all calls together are linear


class Analyzer:
    def __init__(self, tree):
        self.functions, self.attr_types, self.stack = {}, {}, []
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                self._collect(node, None)
            elif isinstance(node, ast.ClassDef):
                for item in node.body:
                    if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        self._collect(item, node.name)
                for sub in ast.walk(node):  # self.x = deque() anywhere in the class
                    if isinstance(sub, ast.Assign):
                        for target in sub.targets:
                            key = _name_of(target)
                            if key and key.startswith("self.") and _type_of_value(sub.value):
                                self.attr_types[key] = _type_of_value(sub.value)
                    elif isinstance(sub, ast.AnnAssign):
                        key = _name_of(sub.target)
                        t = _type_of_annotation(sub.annotation) or (_type_of_value(sub.value) if sub.value else None)
                        if key and t:
                            self.attr_types[key if key.startswith("self.") else "self." + key] = t

    def _collect(self, node, cls):
        fn = _Function(node, cls)
        self.functions[fn.qualname] = fn
        self.functions.setdefault(fn.name, fn)
        for sub in ast.walk(node):  # nested helpers (def dfs inside the solution)
            if sub is not node and isinstance(sub, (ast.FunctionDef, ast.AsyncFunctionDef)):
                self.functions.setdefault(sub.name, _Function(sub, cls))

    # ------------------------------------------------------------ functions
    def analyze_function(self, fn):
        if fn.done or fn in self.stack:
            return fn
        self.stack.append(fn)
        self.fn = fn
        self.types = dict(self.attr_types)
        self.inputs = set()     # parameters: the input
        self.elements = set()   # loop variables holding one item of the input (size k)
        self.item_lengths = set()  # cols = len(grid[0]): the size of one item
        for arg in fn.node.args.args + fn.node.args.kwonlyargs:
            t = _type_of_annotation(arg.annotation)
            if t:
                self.types[arg.arg] = t
            if arg.arg != "self":
                self.inputs.add(arg.arg)
        self.loop_mult, self.worklist, self.amortized_total = ONE, 0, ONE
        self.notes, self.space, self.space_notes = [], ONE, []

        info = self._recursion_info(fn)
        body_time = self.block(fn.node.body)
        time_cost, space_cost = body_time, self.space
        if info["calls"]:
            time_cost, space_cost = self._apply_recursion(fn, info, body_time)
        fn.time = max(time_cost, self.amortized_total)
        fn.space = max(space_cost, ONE)
        fn.notes = self._tidy(self.notes + self.space_notes)
        fn.done = True
        self.stack.pop()
        return fn

    def _recursion_info(self, fn):
        calls, in_loop, halving, structural = 0, False, False, False
        loop_targets = set()
        params_ = {a.arg for a in fn.node.args.args}
        for node in ast.walk(fn.node):
            if isinstance(node, (ast.For, ast.comprehension)) and not (
                    isinstance(node.iter, ast.Call) and getattr(node.iter.func, "id", None) == "range"):
                loop_targets |= {n.id for n in ast.walk(node.target) if isinstance(n, ast.Name)}

        def visit(node, looping):
            nonlocal calls, in_loop, halving, structural
            for child in ast.iter_child_nodes(node):
                if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
                    continue
                lp = looping or isinstance(child, (ast.For, ast.While, ast.comprehension))
                if isinstance(child, ast.Call):
                    f = child.func
                    name = f.id if isinstance(f, ast.Name) else (
                        f.attr if isinstance(f, ast.Attribute) and _name_of(f.value) == "self" else None)
                    if name == fn.name:
                        calls += 1
                        in_loop = in_loop or looping
                        for a in child.args:
                            src = ast.dump(a)
                            if "FloorDiv" in src or "RShift" in src or "'mid'" in src or "Slice(" in src and "mid" in src:
                                halving = True
                            if isinstance(a, ast.Attribute) and a.attr in ("left", "right", "next", "children", "child"):
                                structural = True
                            if isinstance(a, ast.Name) and a.id in loop_targets:
                                structural = True  # recursing into each item of a nested structure
                            if isinstance(a, ast.Subscript) and not isinstance(a.slice, ast.Slice) \
                                    and isinstance(a.value, ast.Name) and a.value.id in params_:
                                structural = True  # walk(a[key]): into a nested value
                visit(child, lp)

        visit(fn.node, False)
        decorators = [(d.func if isinstance(d, ast.Call) else d) for d in fn.node.decorator_list]
        memo = any((getattr(d, "id", None) or getattr(d, "attr", None)) in ("lru_cache", "cache") for d in decorators)
        if not memo:  # `if key in memo: return memo[key]` ... `memo[key] = value`
            checked = {n.comparators[0].id for n in ast.walk(fn.node) if isinstance(n, ast.Compare)
                       and isinstance(n.ops[0], ast.In) and isinstance(n.comparators[0], ast.Name)}
            stored = {t.value.id for n in ast.walk(fn.node) if isinstance(n, ast.Assign) for t in n.targets
                      if isinstance(t, ast.Subscript) and isinstance(t.value, ast.Name)}
            memo = bool(checked & stored) and calls > 0
        visited = calls > 0 and (any(
            isinstance(n, ast.Compare) and isinstance(n.ops[0], (ast.In, ast.NotIn))
            and (_name_of(n.comparators[0]) or "").split(".")[-1] in ("visited", "seen", "done", "marked", "explored")
            for n in ast.walk(fn.node)) or self._marks_grid(fn.node))
        params = [a.arg for a in fn.node.args.args if a.arg != "self"]
        return {"calls": calls, "in_loop": in_loop, "halving": halving, "structural": structural,
                "memo": memo, "visited": visited, "params": params}

    @staticmethod
    def _marks_grid(node):
        """Grid flood fill: grid[r][c] = '0' plus an early return."""
        stores = [n for n in ast.walk(node) if isinstance(n, ast.Assign) and any(
            isinstance(t, ast.Subscript) and isinstance(t.value, ast.Subscript) for t in n.targets)]
        returns = any(isinstance(n, ast.If) and any(isinstance(b, ast.Return) for b in n.body) for n in ast.walk(node))
        return bool(stores) and returns

    def _apply_recursion(self, fn, info, body_time):
        line = fn.node.lineno
        if info["memo"]:
            states = N if len(info["params"]) <= 1 else N2
            self.notes.append((line, f"{fn.name} is memoized, so each distinct argument is computed once: about "
                                     f"{fmt(states)} states × the work per call", mul(states, body_time)))
            return mul(states, body_time), max(self.space, states)
        if info["visited"] or info["structural"]:
            what = "node or cell (it skips what it has already seen)" if info["visited"] else "part of the nested structure"
            # loops over a node's neighbours/children add up to the edges over the whole traversal
            total = N if body_time <= N else body_time
            self.notes.append((line, f"{fn.name} handles each {what} once, and its loops over neighbours or children "
                                     f"add up to the edges overall, so all the calls together are {fmt(total)}", total))
            fn.amortized = True
            return total, max(self.space, N)
        if info["calls"] >= 2 or info["in_loop"]:
            if info["halving"]:
                total = NLOGN if body_time >= N else N
                self.notes.append((line, f"{fn.name} splits the input in half and recurses on the halves "
                                         f"(divide and conquer) → {fmt(total)}", total))
                return total, max(self.space, LOG if body_time < N else N)
            how = "in a loop" if info["in_loop"] else f"{info['calls']} times"
            self.notes.append((line, f"{fn.name} calls itself {how} per call without memoization, so the calls branch "
                                     "and the total is exponential. @lru_cache or a memo dict makes each state run once", EXP))
            return EXP, max(self.space, N)
        if info["halving"]:
            self.notes.append((line, f"{fn.name} recurses on half the input → depth log n", mul(LOG, body_time)))
            return mul(LOG, body_time), max(self.space, LOG)
        self.notes.append((line, f"{fn.name} recurses once per step → depth n (and n stack frames)", mul(N, body_time)))
        return mul(N, body_time), max(self.space, N)

    # ------------------------------------------------------------ statements
    def block(self, stmts):
        cost = ONE
        for s in stmts:
            cost = max(cost, self.stmt(s))
        return cost

    def stmt(self, s):
        if isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            return ONE
        if isinstance(s, (ast.For, ast.AsyncFor)):
            return self._for(s)
        if isinstance(s, ast.While):
            return self._while(s)
        if isinstance(s, ast.If):
            return max(self.expr(s.test), self.block(s.body), self.block(s.orelse))
        if isinstance(s, (ast.With, ast.AsyncWith)):
            return max([self.expr(i.context_expr) for i in s.items] + [self.block(s.body)])
        if isinstance(s, ast.Try):
            return max([self.block(s.body), self.block(s.orelse), self.block(s.finalbody)] +
                       [self.block(h.body) for h in s.handlers])
        if isinstance(s, ast.Assign):
            for target in s.targets:
                pairs = zip(target.elts, s.value.elts) if isinstance(target, ast.Tuple) and isinstance(s.value, ast.Tuple) \
                    else [(target, s.value)]
                for tgt, val in pairs:
                    if isinstance(val, ast.Call) and getattr(val.func, "id", None) == "len" and val.args \
                            and self._is_element(val.args[0]) and _name_of(tgt):
                        self.item_lengths.add(_name_of(tgt))
                key = _name_of(target)
                t = _type_of_value(s.value)
                if key and t:
                    self.types[key] = t
                if key and (self._is_element(s.value) or self._is_bucket(s.value)):
                    self.elements.add(key)
            self._allocation(s.value, s.lineno)
            if any(isinstance(t, ast.Subscript) for t in s.targets):
                self._grow(s.lineno, "stores an entry on every iteration")
            return max([self.expr(s.value)] + [self.expr(t) for t in s.targets if isinstance(t, ast.Subscript)])
        if isinstance(s, ast.AnnAssign):
            key = _name_of(s.target)
            t = _type_of_annotation(s.annotation) or (_type_of_value(s.value) if s.value else None)
            if key and t:
                self.types[key] = t
            if s.value is not None:
                self._allocation(s.value, s.lineno)
                return self.expr(s.value)
            return ONE
        if isinstance(s, ast.AugAssign):
            cost = self.expr(s.value)
            key = _name_of(s.target)
            if isinstance(s.op, ast.Add) and self.types.get(key) in ("str", "list") and self.loop_mult > ONE:
                if self.types[key] == "str":
                    self.notes.append((s.lineno, f"`{key} += …` copies the whole string each time; "
                                                 "collect the parts in a list and ''.join them", N))
                    cost = max(cost, N)
                self._grow(s.lineno, f"the {self.types[key]} grows on every iteration")
            return cost
        if isinstance(s, (ast.Return, ast.Expr)):
            if isinstance(s, ast.Return) and s.value is not None:
                self._allocation(s.value, s.lineno)
            return self.expr(s.value) if s.value is not None else ONE
        if isinstance(s, (ast.Raise, ast.Assert, ast.Delete)):
            return max([self.expr(c) for c in ast.iter_child_nodes(s) if isinstance(c, ast.expr)] or [ONE])
        return ONE

    def _for(self, s):
        mult, desc, eval_cost = self._iterations(s.iter)
        if self.worklist and mult > ONE:
            # inside a BFS / Dijkstra loop: neighbour lists add up to the number of edges overall
            self.notes.append((s.lineno, f"loop over {desc}: across the whole traversal these add up to the edges (amortized)", ONE))
            mult = ONE
        if (mult[1] or mult[3]) and self._yields_items(s.iter):  # loop variables now hold items of the input
            self.elements |= {n.id for n in ast.walk(s.target) if isinstance(n, ast.Name)}
        saved = self.loop_mult
        self.loop_mult = mul(self.loop_mult, mult)
        body = max(self.block(s.body), ONE)
        self.loop_mult = saved
        total = max(eval_cost, mul(mult, body))
        if mult > ONE:
            text = f"loop over {desc} → runs {fmt(mult)[2:-1]} times"
            if body > ONE:
                text += f"; its body costs {fmt(body)}, so {fmt(total)} in total"
            self.notes.append((s.lineno, text, total))
        self.block(s.orelse)
        return total

    def _while(self, s):
        src = ast.dump(s)
        test_names = {_name_of(n) for n in ast.walk(s.test) if _name_of(n)}
        pushes = any(isinstance(n, ast.Call) and getattr(n.func, "attr", getattr(n.func, "id", None)) in (
            "append", "appendleft", "heappush", "extend", "add") for n in ast.walk(s))
        pops = any(isinstance(n, ast.Call) and (
            (isinstance(n.func, ast.Attribute) and n.func.attr in ("pop", "popleft", "remove", "discard")
             and _name_of(n.func.value) in test_names)
            or getattr(n.func, "id", getattr(n.func, "attr", None)) == "heappop")
            for n in ast.walk(s)) or any(isinstance(n, ast.Delete) for n in ast.walk(s))
        moves_pointer = any(isinstance(n, ast.AugAssign) and _name_of(n.target) in test_names for n in ast.walk(s))
        union_find = isinstance(s.test, ast.Compare) and isinstance(s.test.left, ast.Subscript) and \
            _name_of(s.test.left.slice) is not None and any(_name_of(c) == _name_of(s.test.left.slice) for c in s.test.comparators)
        halving = "FloorDiv" in src or "RShift" in src or self._moves_bounds(s)
        if union_find:
            mult, text = ONE, "union-find root walk: with path compression it's effectively O(1) (amortized α(n))"
        elif halving:
            mult, text = LOG, "while loop halves the range each step → log n iterations"
        elif pops and pushes and self.loop_mult > ONE and re_visited(s):
            mult, text = ONE, ("search loop with a visited set inside an outer loop: each item enters the queue once "
                               "across all the searches, so it adds O(1) amortized per outer step")
        elif pops and pushes:
            mult, text = N, "worklist loop (BFS/heap): each item is pushed and popped once → n iterations"
        elif (pops or moves_pointer) and self.loop_mult > ONE:
            mult, text = ONE, ("while loop only removes items or moves a pointer forward: across the whole outer loop "
                               "each item leaves once, so it's amortized O(1) per step")
        elif pops and self.fn.cls:
            mult, text = ONE, ("while loop only removes items: each item is removed once over all calls, so it's "
                               "amortized O(1) per call")
        else:
            mult, text = N, "while loop: assumed to run up to n times"
        saved = self.loop_mult
        self.loop_mult = mul(self.loop_mult, mult)
        worklist = pops and pushes
        if worklist:
            self.worklist += 1
        body = max(self.block(s.body), ONE)
        if worklist:
            self.worklist -= 1
        self.loop_mult = saved
        total = max(self.expr(s.test), mul(mult, body))
        self.notes.append((s.lineno, text + (f"; body costs {fmt(body)} → {fmt(total)}" if body > ONE and mult > ONE else ""), total))
        return total

    @staticmethod
    def _moves_bounds(s):
        """Binary search: lo = mid + 1 / hi = mid - 1 inside the loop."""
        targets = {_name_of(t) for n in ast.walk(s) if isinstance(n, ast.Assign) for t in n.targets}
        uses_mid = any(isinstance(n, ast.Name) and n.id in ("mid", "m", "middle") for n in ast.walk(s))
        return uses_mid and bool(targets & {"lo", "hi", "low", "high", "left", "right", "l", "r", "start", "end"})

    def _yields_items(self, it):
        """Looping over `it` gives items with a size (words, rows), not ints or characters."""
        if isinstance(it, ast.Call):
            name = getattr(it.func, "id", getattr(it.func, "attr", None))
            if name == "range":
                return False
            if name in ("enumerate", "zip", "reversed", "sorted") and it.args:
                return self._yields_items(it.args[0])
            return True
        name = _name_of(it)
        return not (name and self.types.get(name) == "str")

    def _is_bucket(self, node):
        """One group fetched from a dict of lists: d.get(key, []) or d[key]."""
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "get":
            return self.types.get(_name_of(node.func.value)) in SET_LIKE
        if isinstance(node, ast.Subscript) and not isinstance(node.slice, ast.Slice):
            return self.types.get(_name_of(node.value)) in SET_LIKE
        return False

    def _is_element(self, node):
        """True when `node` is one item of the input: a loop variable, grid[0], row, words[i]..."""
        if isinstance(node, ast.Name):
            return node.id in self.elements
        if isinstance(node, ast.Subscript) and not isinstance(node.slice, ast.Slice):
            base = node.value
            return (isinstance(base, ast.Name) and (base.id in self.inputs or base.id in self.elements)) or self._is_element(base)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr in ("lower", "strip", "split"):
            return self._is_element(node.func.value)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in (
                "sorted", "list", "reversed", "set", "tuple", "str") and node.args:
            return self._is_element(node.args[0])
        return False

    def _iterations(self, it):
        """(how many times a loop over `it` runs, a description, the cost of building `it`)."""
        if _is_constant_size(it):
            return ONE, "a fixed-size collection", ONE
        if isinstance(it, ast.IfExp):  # `xs if cond else []`: the larger branch
            return max(self._iterations(it.body), self._iterations(it.orelse))
        if isinstance(it, ast.Call):
            f = it.func
            name = f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else ""
            if name == "range":
                if all(isinstance(a, ast.Constant) for a in it.args):
                    return ONE, "a fixed range", ONE
                lens = [a for a in it.args if isinstance(a, ast.Call) and getattr(a.func, "id", None) == "len" and a.args]
                if lens and all(self._is_element(a.args[0]) for a in lens):
                    return (0, 0, 0, 1, 0), "the length of one item", ONE
                named = [_name_of(a) for a in it.args if _name_of(a)]
                if named and all(n in self.item_lengths for n in named):
                    return (0, 0, 0, 1, 0), f"range({', '.join(named)}) (the size of one item)", ONE
                return N, "range(…)", ONE
            if name in ("enumerate", "zip", "reversed", "iter") and it.args:
                inner = self._iterations(it.args[0])
                return inner[0], f"{name}({inner[1]})", inner[2]
            if name == "sorted":
                inner = self._iterations(it.args[0]) if it.args else (N, "", ONE)
                sort = NLOGN if inner[0][1] else on_item(NLOGN)
                return inner[0], "sorted(…)", sort
            if name in ("items", "keys", "values") and isinstance(f, ast.Attribute):
                owner = _name_of(f.value)
                if self._is_element(f.value):
                    return (0, 0, 0, 1, 0), f"{owner}.{name}()", ONE
                return N, f"{owner or 'a dict'}.{name}()", ONE
            if self._is_bucket(it):
                return (0, 0, 0, 1, 0), "one group from the dict", ONE
            if name in self.functions and it.args and self._is_element(it.args[0]):
                return (0, 0, 0, 1, 0), f"{name}(…) of one item", on_item(self.expr(it))
            return N, f"{name}(…)", self.expr(it)
        if self._is_element(it):
            return (0, 0, 0, 1, 0), f"`{_name_of(it) or 'an item'}` (one item of the input)", ONE
        name = _name_of(it)
        return N, f"`{name}`" if name else "the input", self.expr(it)

    # ------------------------------------------------------------ expressions
    def expr(self, node):
        if node is None or isinstance(node, ast.Lambda):
            return ONE
        if isinstance(node, (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)):
            return self._comprehension(node)
        cost = ONE
        if isinstance(node, ast.Call):
            cost = self._call(node)
        elif isinstance(node, ast.Compare):
            for op, right in zip(node.ops, node.comparators):
                if isinstance(op, (ast.In, ast.NotIn)):
                    cost = max(cost, self._membership(right, node.lineno))
        elif isinstance(node, ast.Subscript) and isinstance(node.slice, ast.Slice):
            cost = on_item(N) if self._is_element(node.value) else N
            self._temp_space(cost, node.lineno, "slicing")
            if self.loop_mult > ONE and cost > ONE:
                self.notes.append((node.lineno, "slicing copies the items it selects, on every iteration", cost))
        elif isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
            sides = (node.left, node.right)
            if any(self.types.get(_name_of(x)) in ("list", "str") or isinstance(x, ast.List) for x in sides):
                cost = on_item(N) if all(self._is_element(x) or isinstance(x, (ast.List, ast.Constant)) for x in sides) else N
        for child in ast.iter_child_nodes(node):
            if isinstance(child, ast.expr):
                cost = max(cost, self.expr(child))
        return cost

    def _comprehension(self, node):
        mult, eval_cost = ONE, ONE
        saved_mult, saved_elements = self.loop_mult, set(self.elements)
        for gen in node.generators:
            m, _, e = self._iterations(gen.iter)
            eval_cost = max(eval_cost, e)
            mult = mul(mult, m)
            self.loop_mult = mul(self.loop_mult, m)
            if (m[1] or m[3]) and self._yields_items(gen.iter):
                self.elements |= {n.id for n in ast.walk(gen.target) if isinstance(n, ast.Name)}
            for cond in gen.ifs:
                eval_cost = max(eval_cost, mul(mult, self.expr(cond)))
        elts = [node.key, node.value] if isinstance(node, ast.DictComp) else [node.elt]
        body = max([self.expr(e) for e in elts] + [ONE])
        self.loop_mult, self.elements = saved_mult, saved_elements
        total = max(eval_cost, mul(mult, body))
        if mult > ONE and body > ONE:
            self.notes.append((node.lineno, f"comprehension runs {fmt(mult)[2:-1]} times with {fmt(body)} work each → {fmt(total)}", total))
        return total

    def _membership(self, container, line):
        name = _name_of(container)
        t = self.types.get(name) if name else _type_of_value(container)
        if isinstance(container, ast.Call) and getattr(container.func, "attr", None) in ("keys", "values", "items"):
            t = "set" if container.func.attr == "keys" else "list"
        if _is_constant_size(container) or t in SET_LIKE:
            return ONE
        if self._is_element(container):
            return on_item(N)
        if t in SEQ_LIKE:
            self.notes.append((line, f"`in` on a {t} checks every item → n (a set or dict would be O(1))", N))
            return N
        return ONE

    def _scaled(self, cost, arg):
        return on_item(cost) if arg is not None and self._is_element(arg) else cost

    def _call(self, node):
        f = node.func
        first = node.args[0] if node.args else None
        if isinstance(f, ast.Name):
            name = f.id
            fn = self.functions.get(name)
            if fn is not None:
                if fn is self.fn:
                    return ONE
                cost = self._user_call(fn, node.lineno)
                return on_item(cost) if first is not None and self._is_element(first) else cost
            if name in BUILTIN_COST:
                if name in SCANS and len(node.args) != 1:
                    return ONE  # max(a, b) compares a few values
                if name in ("list", "set", "tuple", "dict", "frozenset", "Counter") and not node.args:
                    return ONE
                if first is not None and _is_constant_size(first):
                    return ONE
                cost, why = BUILTIN_COST[name]
                cost = self._scaled(cost, first)
                if name in ALLOCATING:
                    self._temp_space(cost, node.lineno, name)
                if cost > ONE and (cost[1] or self.loop_mult > ONE):
                    self.notes.append((node.lineno, f"{name}(): {why}" + (" (of one item)" if not cost[1] and cost[3] else ""), cost))
                return cost
            return ONE
        if isinstance(f, ast.Attribute):
            method, owner = f.attr, _name_of(f.value)
            if owner == "self":  # self.helper(): another method of this class
                fn = self.functions.get(f"{self.fn.cls}.{method}") if self.fn.cls else None
                if fn is not None and fn is not self.fn:
                    return self._user_call(fn, node.lineno)
                return ONE
            if owner in ("heapq", "bisect", "functools", "copy", "collections"):
                if method in BUILTIN_COST:
                    cost, why = BUILTIN_COST[method]
                    if cost > LOG or self.loop_mult > ONE:
                        self.notes.append((node.lineno, f"{owner}.{method}(): {why}", cost))
                    return cost
                return N if method == "Counter" and node.args else ONE
            if owner in ("math", "random", "itertools", "operator", "string", "re", "json", "time", "datetime", "os",
                         "os.path", "sys", "hashlib", "logging", "shutil", "calendar", "uuid", "csv", "io", "dataclasses"):
                return self._scaled(N, first) if owner in ("re", "json") else ONE
            if isinstance(f.value, ast.Constant) and isinstance(f.value.value, str) and method == "join":
                return self._scaled(N, first)
            if method in MUTATORS:
                self._grow(node.lineno, f"`{owner or _root(f.value) or 'a collection'}.{method}` on every iteration")
            element = self._is_element(f.value)
            t = self.types.get(owner) if owner else None
            if t is None and element:
                t = "str"
            if (t == "list" or element) and method == "pop" and node.args and not (
                    isinstance(first, ast.UnaryOp) or (isinstance(first, ast.Constant) and first.value == -1)):
                cost = on_item(N) if element else N
                self.notes.append((node.lineno, f"`{owner}.pop(i)` shifts the items after i → {fmt(cost)}"
                                                f"{' of that group' if element else ''}; collections.deque.popleft() is O(1)", cost))
                return cost
            table = METHOD_COST.get(t)
            if table is not None and method in table:
                cost = on_item(table[method]) if element else table[method]
                if cost > ONE and (cost[1] or self.loop_mult > ONE):
                    why = METHOD_REASON.get(method, f"{method} touches every item")
                    self.notes.append((node.lineno, f"`{owner or '…'}.{method}()`: {why}" + (" (of one item)" if element else ""), cost))
                return cost
            if method == "pop" and isinstance(first, ast.Constant) and first.value == 0:
                self.notes.append((node.lineno, "`.pop(0)` on a list shifts every item → n; "
                                                "collections.deque.popleft() is O(1)", N))
                return N
            if method in UNKNOWN_METHOD:
                cost = on_item(UNKNOWN_METHOD[method]) if element else UNKNOWN_METHOD[method]
                if cost[1] and self.loop_mult > ONE:
                    self.notes.append((node.lineno, f"`.{method}()` is linear on lists and strings", cost))
                return cost
        return ONE

    def _user_call(self, fn, line):
        caller = (self.fn, self.types, self.inputs, self.elements, self.loop_mult, self.worklist,
                  self.amortized_total, self.notes, self.space, self.space_notes)
        self.analyze_function(fn)
        (self.fn, self.types, self.inputs, self.elements, self.loop_mult, self.worklist,
         self.amortized_total, self.notes, self.space, self.space_notes) = caller
        self.space = max(self.space, fn.space)
        if fn.amortized:
            self.amortized_total = max(self.amortized_total, fn.time)
            return ONE
        if fn.time > ONE:
            self.notes.append((line, f"calls {fn.name}(), which costs {fmt(fn.time)}", fn.time))
        return fn.time

    # ------------------------------------------------------------ space
    def _allocation(self, value, line):
        size = self._alloc_size(value)
        if size > ONE:
            self.space = max(self.space, size)
            self.space_notes.append((line, f"space: builds a structure of size {fmt(size)[2:-1]}", size))

    def _temp_space(self, cost, line, name):
        size = (0, cost[1], 0, cost[3], 0)
        if size > ONE and size > self.space:
            self.space = size
            what = "a slice copies" if name == "slicing" else f"{name}() builds"
            self.space_notes.append((line, f"space: {what} a new collection of size {fmt(size)[2:-1]}", size))

    def _alloc_size(self, value):
        if isinstance(value, (ast.ListComp, ast.SetComp, ast.DictComp)):
            mult = ONE
            for gen in value.generators:
                mult = mul(mult, self._iterations(gen.iter)[0])
            inner = self._alloc_size(value.elt) if not isinstance(value, ast.DictComp) else ONE
            return mul(mult, max(inner, ONE))
        if isinstance(value, ast.BinOp) and isinstance(value.op, ast.Mult) and isinstance(value.left, (ast.List, ast.Constant)):
            return ONE if isinstance(value.right, ast.Constant) else N
        if isinstance(value, ast.Call):
            f = value.func
            name = f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else ""
            if name in ALLOCATING and value.args and not _is_constant_size(value.args[0]):
                return on_item(N) if self._is_element(value.args[0]) else N
            if name == "join" and value.args:
                return on_item(N) if self._is_element(value.args[0]) else N
            if name in ("copy", "split"):
                return on_item(N) if isinstance(f, ast.Attribute) and self._is_element(f.value) else N
        if isinstance(value, ast.Subscript) and isinstance(value.slice, ast.Slice):
            return on_item(N) if self._is_element(value.value) else N
        return ONE

    def _grow(self, line, why):
        if self.loop_mult > ONE:
            self.space = max(self.space, self.loop_mult)
            self.space_notes.append((line, f"space: {why} → {fmt(self.loop_mult)}", self.loop_mult))

    @staticmethod
    def _tidy(notes):
        seen, out = set(), []
        for line, text, cost in sorted(notes, key=lambda n: (n[0], n[1])):
            if (line, text) not in seen:
                seen.add((line, text))
                out.append({"line": line, "text": text, "cost": fmt(cost)})
        return out


def re_visited(node):
    """The loop checks or records a visited set (seen, visited, ...)."""
    for n in ast.walk(node):
        if isinstance(n, ast.Compare) and isinstance(n.ops[0], (ast.In, ast.NotIn)):
            if (_name_of(n.comparators[0]) or "").split(".")[-1] in ("visited", "seen", "done", "marked", "explored"):
                return True
        if isinstance(n, ast.Call) and getattr(n.func, "attr", None) == "add" and \
                (_name_of(n.func.value) or "").split(".")[-1] in ("visited", "seen", "done", "marked", "explored"):
            return True
    return False


def _report(fn):
    return {"name": fn.qualname, "line": fn.node.lineno, "time": fmt(fn.time), "space": fmt(fn.space), "notes": fn.notes}


def analyze(code, entry=None, mode="function"):
    """Estimate complexity. Returns {"time", "space", "scope", "functions": [...]} or {"error": ...}."""
    try:
        tree = ast.parse(code)
    except SyntaxError as exc:
        return {"error": f"Can't parse the code: {exc.msg}"}
    an = Analyzer(tree)
    for key, fn in list(an.functions.items()):
        if key == fn.qualname:
            an.analyze_function(fn)
    classes = [n for n in tree.body if isinstance(n, ast.ClassDef)]
    if mode == "class" or (entry and any(c.name == entry for c in classes)):
        target = next((c for c in classes if c.name == entry), classes[0] if classes else None)
        if target is None:
            return {"error": "No class found."}
        methods = [an.functions[f"{target.name}.{m.name}"] for m in target.body
                   if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef)) and not m.name.startswith("_")]
        if not methods:
            return {"error": "No public methods found."}
        return {"scope": "per call of the slowest method", "time": fmt(max(m.time for m in methods)),
                "space": fmt(max(m.space for m in methods)), "functions": [_report(m) for m in methods]}
    tops = [an.functions[n.name] for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
    for c in classes:
        tops += [an.functions[f"{c.name}.{m.name}"] for m in c.body
                 if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef)) and not m.name.startswith("_")]
    main = an.functions.get(entry) if entry else None
    main = main or (tops[0] if tops else None)
    if main is None:
        return {"error": "No function found."}
    others = [f for f in tops if f is not main and not f.name.startswith("_")]
    return {"scope": f"{main.name}()", "time": fmt(main.time), "space": fmt(main.space),
            "functions": [_report(main)] + [_report(f) for f in others][:8]}
