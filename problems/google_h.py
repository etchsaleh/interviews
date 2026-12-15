"""Google L4 style rounds (set H): questions from recent Google reports, cross-referenced with
LeetCode where one matches (named in each statement).

Boolean expression trees with single-leaf flips, the most active users in a message stream,
folder sizes with hard links, bottleneck paths on a grid (LeetCode 778, 1102, 2812), winning
mahjong hands, and merging ordered lists (LeetCode 444).
Tests are snippets (mode "script") that store their answer in `result`.
"""
import textwrap

from problems.multipart import T


def TB(part, helpers, code, expected, **extra):
    """A test whose snippet starts with shared helper code (a brute force) at column 0."""
    return T(part, helpers + textwrap.dedent(code), expected, **extra)


# ============================================================ expression tree flips
EXPR_SOLUTION = '''BINARY = {"AND": lambda a, b: a and b, "OR": lambda a, b: a or b, "XOR": lambda a, b: a != b}


def _children(node):
    if isinstance(node, bool):
        return ()
    op = node[0]
    if op == "NOT" and len(node) == 2:
        return (node[1],)
    if op in BINARY and len(node) == 3:
        return node[1], node[2]
    raise ValueError(f"bad node {node!r}")


def _postorder(tree):
    """Every node, children before parents, without recursion (trees can be very deep)."""
    order, stack = [], [tree]
    while stack:
        node = stack.pop()
        order.append(node)
        stack.extend(_children(node))
    return order[::-1]


def _values(tree):
    value = {}                                  # id(node) -> bool
    for node in _postorder(tree):
        if isinstance(node, bool):
            value[id(node)] = node
        elif node[0] == "NOT":
            value[id(node)] = not value[id(node[1])]
        else:
            value[id(node)] = BINARY[node[0]](value[id(node[1])], value[id(node[2])])
    return value


def evaluate(tree) -> bool:
    return _values(tree)[id(tree)]


def flip_results(tree) -> list[bool]:
    """For each leaf, left to right: the tree's value if only that leaf is flipped."""
    value = _values(tree)
    root = value[id(tree)]
    out = []
    stack = [(tree, True)]                      # (node, does a change here reach the root?)
    while stack:
        node, passes = stack.pop()
        if isinstance(node, bool):
            out.append(root != passes)          # flipped root if the change gets through
            continue
        op = node[0]
        if op == "NOT":
            stack.append((node[1], passes))
            continue
        left, right = node[1], node[2]
        if op == "AND":                         # a change passes if the other side is True
            through_left, through_right = value[id(right)], value[id(left)]
        elif op == "OR":                        # ... or False for OR
            through_left, through_right = not value[id(right)], not value[id(left)]
        else:
            through_left = through_right = True
        stack.append((right, passes and through_right))
        stack.append((left, passes and through_left))
    return out


def min_flips(tree, target: bool) -> int:
    """Fewest leaf flips that make the tree evaluate to target."""
    cost = {}                                   # id(node) -> (flips to get False, flips to get True)
    for node in _postorder(tree):
        if isinstance(node, bool):
            cost[id(node)] = (1, 0) if node else (0, 1)
            continue
        if node[0] == "NOT":
            f, t = cost[id(node[1])]
            cost[id(node)] = (t, f)
            continue
        lf, lt = cost[id(node[1])]
        rf, rt = cost[id(node[2])]
        if node[0] == "AND":
            cost[id(node)] = (min(lf, rf), lt + rt)
        elif node[0] == "OR":
            cost[id(node)] = (lf + rf, min(lt, rt))
        else:
            cost[id(node)] = (min(lf + rf, lt + rt), min(lf + rt, lt + rf))
    return cost[id(tree)][target]
'''

EXPR_BRUTE = '''
import itertools as _it

def _leaves(t):
    return [t] if isinstance(t, bool) else [x for c in t[1:] for x in _leaves(c)]

def _rebuild(t, vals):
    if isinstance(t, bool):
        return vals.pop(0)
    return (t[0],) + tuple(_rebuild(c, vals) for c in t[1:])

def _eval(t):
    if isinstance(t, bool):
        return t
    a = [_eval(c) for c in t[1:]]
    return {"NOT": lambda: not a[0], "AND": lambda: a[0] and a[1], "OR": lambda: a[0] or a[1],
            "XOR": lambda: a[0] != a[1]}[t[0]]()

def _flips_brute(t):
    base = _leaves(t)
    return [_eval(_rebuild(t, base[:i] + [not base[i]] + base[i + 1:])) for i in range(len(base))]

def _min_brute(t, target):
    base = _leaves(t)
    best = None
    for mask in _it.product([False, True], repeat=len(base)):
        if _eval(_rebuild(t, [b != m for b, m in zip(base, mask)])) == target:
            flips = sum(mask)
            best = flips if best is None else min(best, flips)
    return best

def _random_tree(rng, depth):
    if depth == 0 or rng.random() < 0.3:
        return rng.random() < 0.5
    op = rng.choice(["AND", "OR", "XOR", "NOT"])
    if op == "NOT":
        return ("NOT", _random_tree(rng, depth - 1))
    return (op, _random_tree(rng, depth - 1), _random_tree(rng, depth - 1))
'''

EXPR = {
    "id": "g-expr-flips",
    "title": "Flipping One Input of a Circuit",
    "difficulty": "Medium",
    "category": "Google L4",
    "tags": ["trees", "DFS", "dynamic programming", "boolean logic"],
    "entry": "evaluate",
    "mode": "script",
    "target_minutes": 45,
    "timeout": 30,
    "description": """
*Reported in Google rounds: evaluate a boolean expression tree, then find the result of
flipping each leaf, faster than re-evaluating. The last part is close to LeetCode 1896 ("Minimum
Cost to Change the Final Value of Expression").*

A circuit is a tree. A leaf is `True` or `False`; an inner node is `("NOT", child)` or
`(op, left, right)` with `op` one of `"AND"`, `"OR"`, `"XOR"`.

```python
def evaluate(tree) -> bool: ...

tree = ("OR", ("AND", True, False), ("NOT", False))
evaluate(tree)   # True
```

Any other node raises `ValueError`. Trees can be 100,000 levels deep and have 200,000 leaves.
""",
    "parts": [
        {
            "title": "Evaluate",
            "description": """
```python
def evaluate(tree) -> bool: ...
```

A tree 100,000 levels deep is deeper than Python's recursion limit.
""",
        },
        {
            "title": "Flip each leaf",
            "description": """
```python
def flip_results(tree) -> list[bool]: ...

flip_results(("OR", ("AND", True, False), ("NOT", False)))   # [True, True, False]
flip_results(("AND", True, True))                            # [False, False]
```

For each leaf, left to right, return the tree's value when **only that leaf** is flipped.
Re-evaluating the tree per leaf is O(n²): do it in O(n).
""",
        },
        {
            "title": "Fewest flips",
            "description": """
```python
def min_flips(tree, target: bool) -> int: ...

min_flips(("AND", False, False), True)                      # 2
min_flips(("OR", ("AND", True, False), ("NOT", False)), False)   # 1: flip the last leaf
```

Return the fewest leaves to flip (each at most once) so the tree evaluates to `target`;
`0` if it already does.
""",
        },
    ],
    "discussion": [
        "In part 2, why can't a single flip change a node's value through both children at once?",
        "Leaves can now be shared (the tree becomes a DAG of gates). What breaks in part 2?",
        "The circuit is re-evaluated after every input change, millions of times. What would you keep between changes?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `isinstance(node, bool)` tells a leaf from a tuple node.
- A stack of nodes plus `order[::-1]` gives children before parents without recursion.
- `id(node)` is a usable dict key for nodes when equal subtrees appear twice (tuples compare by
  value, so `{node: ...}` would merge them).
- `a != b` is XOR for booleans.
""",
    "starter": '''def evaluate(tree) -> bool:
    pass
''',
    "solution": EXPR_SOLUTION,
    "editorial": [
        """
**Idea:** post-order evaluation: children first, then the node's operator. With 100,000
levels, recursion fails, so build the post-order with an explicit stack: pop a node, record it,
push its children; the reversed record lists children before parents.

**Steps:** `_postorder(tree)`; walk it, storing each node's value keyed by `id(node)`; return the
root's value. Validate node shapes while collecting children.

**Complexity:** O(n) time and space.

**Pitfalls:** recursion depth; a dict keyed by the tuple itself (two equal subtrees are
different nodes, but their values are equal too, so it happens to work; it costs hashing the
whole subtree every time, which is O(n) per lookup); `and`/`or` on non-booleans.
""",
        """
**Idea:** flipping a leaf flips the root exactly when the change **passes through** every node
on the way up. A change in one child of `AND` passes when the other child is `True` (otherwise
the AND is stuck at `False`); for `OR` when the other is `False`; `XOR` and `NOT` always pass.
So compute all values once, then go top-down carrying "does a change here reach the root?".
The answer for a leaf is `root` flipped if it passes, else `root`.

**Steps:** values from part 1. Stack of `(node, passes)` from `(root, True)`; for a binary node
push `(right, passes and through_right)` then `(left, ...)` so leaves come out left to right.

**Complexity:** O(n).

**Pitfalls:** re-evaluating per leaf (O(n²)); pushing the left child first (leaves come out
right to left); for `AND`, checking the flipped child's own value instead of the other child's.
""",
        """
**Idea:** dynamic programming on the tree: for each node, `(cost to make it False, cost to make
it True)`. A leaf costs 0 to keep and 1 to flip. `NOT` swaps the pair. `AND` is True only if
both are True (`lt + rt`) and False if either is (`min(lf, rf)`); `OR` mirrors that; `XOR` is
True with one side True and the other False (`min(lf + rt, lt + rf)`).

**Steps:** post-order as in part 1; combine pairs; answer `cost[root][target]`.

**Complexity:** O(n).

**Pitfalls:** greedy flipping from the top (changing a node's value may need several leaves);
forgetting that leaves are independent here (each is used once in a tree); `XOR` combinations
mixed up.
""",
    ],
    "tests": [
        T(1, """
            tree = ("OR", ("AND", True, False), ("NOT", False))
            out = [evaluate(tree), evaluate(False), evaluate(("XOR", True, True)), evaluate(("NOT", ("NOT", True)))]
            for bad in (("NAND", True, False), ("NOT", True, False), ("AND", True), "x"):
                try:
                    evaluate(bad); out.append("no error")
                except ValueError:
                    out.append("ValueError")
            result = out
        """, [True, False, False, True] + ["ValueError"] * 4, label="example; invalid nodes"),
        TB(1, EXPR_BRUTE, """
            import random
            rng = random.Random(111)
            result = all(evaluate(t) == _eval(t) for t in (_random_tree(rng, 6) for _ in range(500)))
        """, True, label="randomized trees against recursive evaluation"),
        T(1, """
            tree = True
            for i in range(100_000):
                tree = ("NOT", tree) if i % 3 else ("AND", tree, True)
            result = evaluate(tree)
        """, True, label="100,000 levels deep", time_limit_ms=3000),
        T(2, """
            result = [flip_results(("OR", ("AND", True, False), ("NOT", False))), flip_results(("AND", True, True)),
                      flip_results(True), flip_results(("AND", False, False)), flip_results(("XOR", True, ("NOT", True)))]
        """, [[True, True, False], [False, False], [False], [False, False], [False, False]], label="examples"),
        TB(2, EXPR_BRUTE, """
            import random
            rng = random.Random(112)
            result = all(flip_results(t) == _flips_brute(t) for t in (_random_tree(rng, 6) for _ in range(500)))
        """, True, label="randomized against flipping and re-evaluating"),
        T(2, """
            import random
            rng = random.Random(5)
            level, depth = [rng.random() < 0.5 for _ in range(200_000)], 0
            while len(level) > 1:
                op = "XOR" if depth % 3 else ("AND" if depth % 2 else "OR")
                level = [(op, level[i], level[i + 1]) if i + 1 < len(level) else level[i]
                         for i in range(0, len(level), 2)]
                depth += 1
            chain = True
            for i in range(100_000):
                chain = ("XOR", chain, i % 2 == 0)
            out = flip_results(level[0])
            deep = flip_results(chain)
            result = [len(out), sum(out), len(deep), sum(deep)]
        """, [200000, 3724, 100001, 0], label="200,000 leaves; 100,000 levels", time_limit_ms=6000),
        T(3, """
            result = [min_flips(("AND", False, False), True), min_flips(("OR", ("AND", True, False), ("NOT", False)), False),
                      min_flips(True, True), min_flips(("XOR", True, True), True), min_flips(("NOT", ("OR", True, True)), True)]
        """, [2, 1, 0, 1, 2], label="examples"),
        TB(3, EXPR_BRUTE, """
            import random
            rng = random.Random(113)
            ok = True
            for _ in range(300):
                t = _random_tree(rng, 4)
                if len(_leaves(t)) > 12:
                    continue
                ok = ok and all(min_flips(t, g) == _min_brute(t, g) for g in (False, True))
            result = ok
        """, True, label="randomized against trying every set of flips"),
        T(3, """
            chain = False
            for i in range(100_000):
                chain = ("AND", chain, False) if i % 2 else ("OR", chain, True)
            result = [min_flips(chain, True), min_flips(chain, False)]
        """, [1, 0], label="100,000 levels deep", time_limit_ms=4000),
    ],
}


# ============================================================ most active users
ACTIVE_SOLUTION = '''import heapq
from collections import defaultdict


def top_users(pairs: list[tuple[str, str]], k: int) -> list[str]:
    """The k users with the most distinct partners (ties: name, A to Z)."""
    if k < 0:
        raise ValueError("k must be non-negative")
    partners = defaultdict(set)
    for a, b in pairs:
        if a != b:                              # talking to yourself doesn't count
            partners[a].add(b)
            partners[b].add(a)
    return heapq.nsmallest(k, partners, key=lambda user: (-len(partners[user]), user))


class ActivityTracker:
    def __init__(self):
        self.partners = defaultdict(set)
        self.best = None                        # first user to reach the highest count
        self.best_count = 0

    def register(self, a: str, b: str) -> None:
        if a == b or b in self.partners[a]:
            return                              # self-pair or a repeat: nothing changes
        self.partners[a].add(b)
        self.partners[b].add(a)
        for user in (a, b):
            if len(self.partners[user]) > self.best_count:
                self.best, self.best_count = user, len(self.partners[user])

    def most_active(self) -> str | None:
        return self.best

    def top(self, k: int) -> list[str]:
        if k < 0:
            raise ValueError("k must be non-negative")
        return heapq.nsmallest(k, self.partners, key=lambda user: (-len(self.partners[user]), user))
'''

ACTIVE_BRUTE = '''
def _top_brute(pairs, k):
    seen = {frozenset(p) for p in pairs if p[0] != p[1]}
    count = {}
    for pair in seen:
        for user in pair:
            count[user] = count.get(user, 0) + 1
    return sorted(count, key=lambda u: (-count[u], u))[:k]

def _random_pairs(rng, n):
    return [(rng.choice("abcdef"), rng.choice("abcdef")) for _ in range(n)]
'''

ACTIVE = {
    "id": "g-active-users",
    "title": "Most Active Users in a Chat Log",
    "difficulty": "Medium",
    "category": "Google L4",
    "tags": ["hash map", "sets", "heap", "design"],
    "entry": "top_users",
    "mode": "script",
    "target_minutes": 45,
    "timeout": 30,
    "description": """
*Reported in Google rounds: from a stream of "A talked to B" pairs, find the most active users,
then keep the answer current as pairs arrive. Related to LeetCode 347 ("Top K Frequent
Elements").*

A user's **activity** is the number of **different** people they've talked to. A pair
`(a, b)` means `a` and `b` talked; `(b, a)` is the same conversation, repeats change nothing,
and `(a, a)` is ignored.

```python
def top_users(pairs: list[tuple[str, str]], k: int) -> list[str]: ...

pairs = [("ann", "bob"), ("bob", "cat"), ("cat", "ann"), ("ann", "bob"),
         ("bob", "ann"), ("dan", "ann"), ("eve", "eve")]
top_users(pairs, 2)   # ["ann", "bob"]: ann has 3 partners, bob and cat 2 each
```

Return the `k` most active users, most active first; ties go to the name that sorts first.
Users with no partners (only self-pairs) are left out. Fewer users than `k`: return them all.
`k < 0` raises `ValueError`. Up to 200,000 pairs.
""",
    "parts": [
        {
            "title": "Top k from a log",
            "description": """
```python
def top_users(pairs: list[tuple[str, str]], k: int) -> list[str]: ...
```
""",
        },
        {
            "title": "Live: the most active user",
            "description": """
```python
class ActivityTracker:
    def register(self, a: str, b: str) -> None: ...
    def most_active(self) -> str | None: ...

t = ActivityTracker()
t.register("ann", "bob")
t.most_active()   # "ann": ann and bob both have 1; ann got there first
t.register("bob", "cat")
t.most_active()   # "bob"
t.register("cat", "ann")
t.most_active()   # "bob": everyone has 2, and bob reached 2 first
```

Pairs arrive one at a time. Both methods must be O(1). `most_active` returns the user with the
highest activity; among ties, the one who **reached** that count first (within one `register`,
`a` counts before `b`). `None` before anyone has a partner.
""",
        },
        {
            "title": "Live: top k for any k",
            "description": """
```python
    def top(self, k: int) -> list[str]: ...

t.top(2)   # ["ann", "bob"]: everyone has 2, so by name
```

Return the current top `k` with part 1's ordering (activity, then name). `k` changes from call
to call. Aim for O(n log k) per call for n users.
""",
        },
    ],
    "discussion": [
        "In part 2 counts only go up. What changes if users can also unfriend, so counts go down?",
        "`top(k)` is called 1,000 times a second with k ≤ 10. What would you maintain instead of scanning every user?",
        "The log has 10^10 pairs across many machines. How would you compute the top 100?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `defaultdict(set)`: `partners[a].add(b)` builds each user's set of partners; repeats are
  absorbed by the set.
- `heapq.nsmallest(k, items, key=...)` is O(n log k); use the key `(-count, name)` to get the
  largest counts first and names A to Z on ties.
- `frozenset((a, b))` is an order-free key for a pair.
""",
    "starter": '''def top_users(pairs: list[tuple[str, str]], k: int) -> list[str]:
    pass
''',
    "solution": ACTIVE_SOLUTION,
    "editorial": [
        """
**Idea:** activity is the size of each user's set of partners. Sets absorb repeats and treat
`(a, b)` and `(b, a)` alike when you add each to the other's set. Then take the top `k` by
`(-count, name)`.

**Steps:** skip `a == b`; `partners[a].add(b)` and `partners[b].add(a)`. Return
`heapq.nsmallest(k, partners, key=lambda u: (-len(partners[u]), u))`.

**Complexity:** O(p + n log k) for p pairs and n users.

**Pitfalls:** counting messages instead of partners (repeats inflate counts); adding a
self-pair's user with 0 partners to the answer; sorting by count descending and **name
descending** with `reverse=True` (the tie order flips too).
""",
        """
**Idea:** counts only ever go up by one. So the leader changes only when someone's count
passes the current best: keep `best` and `best_count`, and after each new partnership check the
two users. A user who ties the best doesn't replace the leader, which is exactly the "reached
it first" rule.

**Steps:** `register`: ignore self-pairs and repeats (check the partner set first); add both
ways; for `a` then `b`, if the new count is `> best_count`, they become the leader.
`most_active` returns `best`.

**Complexity:** O(1) per call (average, for the set operations).

**Pitfalls:** `>=` (a later user who ties takes over); updating counts for a repeat pair;
checking `b` before `a`.
""",
        """
**Idea:** for an arbitrary `k`, a bounded heap over all users is the simplest correct answer:
`nsmallest(k, users, key=(-count, name))` keeps a heap of size `k`. When the same small `k` is
asked often, maintaining an ordered structure pays off (see the discussion).

**Steps:** run `nsmallest` over the users in `partners` (self-pairs never add anyone, so every
user there has a partner).

**Complexity:** O(n log k) per call.

**Pitfalls:** sorting all users per call (O(n log n)); caching the last answer without
invalidating it on `register`.
""",
    ],
    "tests": [
        T(1, """
            pairs = [("ann", "bob"), ("bob", "cat"), ("cat", "ann"), ("ann", "bob"),
                     ("bob", "ann"), ("dan", "ann"), ("eve", "eve")]
            out = [top_users(pairs, 2), top_users(pairs, 10), top_users(pairs, 0), top_users([], 3),
                   top_users([("x", "x")], 1)]
            try:
                top_users(pairs, -1); out.append("no error")
            except ValueError:
                out.append("ValueError")
            result = out
        """, [["ann", "bob"], ["ann", "bob", "cat", "dan"], [], [], [], "ValueError"],
           label="example; self-pairs and repeats ignored; k larger than the number of users"),
        TB(1, ACTIVE_BRUTE, """
            import random
            rng = random.Random(121)
            ok = True
            for _ in range(400):
                pairs = _random_pairs(rng, rng.randint(0, 15))
                k = rng.randint(0, 7)
                ok = ok and top_users(pairs, k) == _top_brute(pairs, k)
            result = ok
        """, True, label="randomized against sorting every user"),
        T(1, """
            pairs = [(f"u{i % 5000}", f"u{(i * 7) % 5003}") for i in range(200_000)]
            result = top_users(pairs, 3)
        """, ["u1", "u10", "u100"], label="200,000 pairs", time_limit_ms=3000),
        T(2, """
            t = ActivityTracker()
            out = [t.most_active()]
            t.register("ann", "bob"); out.append(t.most_active())
            t.register("bob", "cat"); out.append(t.most_active())
            t.register("cat", "ann"); out.append(t.most_active())
            t.register("dan", "dan"); t.register("cat", "bob"); out.append(t.most_active())
            t.register("cat", "dan"); out.append(t.most_active())
            result = out
        """, [None, "ann", "bob", "bob", "bob", "cat"], label="example; a tie keeps the leader; repeats and self-pairs"),
        TB(2, ACTIVE_BRUTE, """
            import random
            rng = random.Random(122)
            ok = True
            for _ in range(300):
                t, reached, seen = ActivityTracker(), {}, set()
                count, step = {}, 0
                for a, b in _random_pairs(rng, rng.randint(0, 15)):
                    if a != b and frozenset((a, b)) not in seen:
                        seen.add(frozenset((a, b)))
                        for u in (a, b):
                            count[u] = count.get(u, 0) + 1
                            step += 1
                            reached[(u, count[u])] = step
                    t.register(a, b)
                    if count:
                        top = max(count.values())
                        want = min((u for u in count if count[u] == top), key=lambda u: reached[(u, top)])
                    else:
                        want = None
                    ok = ok and t.most_active() == want
            result = ok
        """, True, label="randomized: the leader is whoever reached the top count first"),
        T(2, """
            t = ActivityTracker()
            for i in range(200_000):
                t.register(f"u{i % 5000}", f"u{(i * 7) % 5003}")
                t.most_active()
            result = [t.most_active(), len(t.partners[t.most_active()])]
        """, ["u140", 80], label="200,000 registers and queries", time_limit_ms=3000),
        T(3, """
            t = ActivityTracker()
            for a, b in [("ann", "bob"), ("bob", "cat"), ("cat", "ann"), ("eve", "eve")]:
                t.register(a, b)
            out = [t.top(2), t.top(5), t.top(0)]
            try:
                t.top(-1); out.append("no error")
            except ValueError:
                out.append("ValueError")
            result = out
        """, [["ann", "bob"], ["ann", "bob", "cat"], [], "ValueError"], label="example; self-pair users left out"),
        TB(3, ACTIVE_BRUTE, """
            import random
            rng = random.Random(123)
            ok = True
            for _ in range(200):
                t, pairs = ActivityTracker(), []
                for p in _random_pairs(rng, rng.randint(0, 15)):
                    t.register(*p); pairs.append(p)
                    k = rng.randint(0, 7)
                    ok = ok and t.top(k) == _top_brute(pairs, k)
            result = ok
        """, True, label="randomized against sorting every user after each pair"),
    ],
}


# ============================================================ folder sizes
FOLDERS_SOLUTION = '''def _entry(fs, name):
    if name not in fs:
        raise KeyError(name)
    entry = fs[name]
    if isinstance(entry, int) and entry < 0:
        raise ValueError(f"negative size for {name}")
    return entry


def total_size(fs: dict[str, int | list[str]], root: str) -> int:
    """Size of root: a file's own size, or everything inside a folder (a tree)."""
    total, stack = 0, [root]
    while stack:
        entry = _entry(fs, stack.pop())
        if isinstance(entry, int):
            total += entry
        else:
            stack.extend(entry)
    return total


def linked_size(fs: dict[str, int | list[str]], root: str) -> int:
    """Like total_size, but entries may appear in several folders (hard links), even in
    cycles: count every reachable file once."""
    total, seen, stack = 0, {root}, [root]
    while stack:
        entry = _entry(fs, stack.pop())
        if isinstance(entry, int):
            total += entry
            continue
        for child in entry:
            if child not in seen:
                seen.add(child)
                stack.append(child)
    return total


class SizeIndex:
    """Sizes of every entry of a tree, kept current as files change."""

    def __init__(self, fs: dict[str, int | list[str]], root: str):
        self.parent = {root: None}
        self.size = {}
        order, stack = [], [root]
        while stack:
            name = stack.pop()
            order.append(name)
            entry = _entry(fs, name)
            if isinstance(entry, list):
                for child in entry:
                    self.parent[child] = name
                    stack.append(child)
        self.is_file = {name: isinstance(fs[name], int) for name in order}
        for name in reversed(order):            # children before parents
            if self.is_file[name]:
                self.size[name] = fs[name]
            self.size.setdefault(name, 0)
            if self.parent[name] is not None:
                self.size[self.parent[name]] = self.size.get(self.parent[name], 0) + self.size[name]

    def query(self, name: str) -> int:
        if name not in self.size:
            raise KeyError(name)
        return self.size[name]

    def _add_up(self, name, delta):
        while name is not None:
            self.size[name] += delta
            name = self.parent[name]

    def set_file_size(self, name: str, size: int) -> None:
        if name not in self.size:
            raise KeyError(name)
        if not self.is_file[name] or size < 0:
            raise ValueError(f"{name} is not a file, or the size is negative")
        self._add_up(name, size - self.size[name])

    def add_file(self, folder: str, name: str, size: int) -> None:
        if folder not in self.size:
            raise KeyError(folder)
        if self.is_file[folder] or name in self.size or size < 0:
            raise ValueError("bad folder, existing name, or negative size")
        self.parent[name], self.is_file[name], self.size[name] = folder, True, 0
        self._add_up(name, size)
'''

FOLDERS_BRUTE = '''
def _size_rec(fs, name):
    e = fs[name]
    return e if isinstance(e, int) else sum(_size_rec(fs, c) for c in e)

def _reach(fs, root):
    seen, todo = set(), [root]
    while todo:
        n = todo.pop()
        if n in seen:
            continue
        seen.add(n)
        if isinstance(fs[n], list):
            todo.extend(fs[n])
    return sum(fs[n] for n in seen if isinstance(fs[n], int))

def _random_tree(rng, n):
    fs, folders = {"root": []}, ["root"]
    for i in range(n):
        parent = rng.choice(folders)
        name = f"e{i}"
        if rng.random() < 0.4:
            fs[name] = []
            folders.append(name)
        else:
            fs[name] = rng.randint(0, 50)
        fs[parent].append(name)
    return fs
'''

FOLDERS = {
    "id": "g-folder-sizes",
    "title": "Disk Usage of a Folder",
    "difficulty": "Medium",
    "category": "Google L4",
    "tags": ["trees", "DFS", "graphs", "caching", "design"],
    "entry": "total_size",
    "mode": "script",
    "target_minutes": 45,
    "timeout": 30,
    "description": """
*Reported in Google rounds: compute a folder's total size, then handle hard links (and the
cycles they can create), then answer size queries for any entry while files change.*

A file system maps each entry name to either a file size (an `int`) or a folder's list of
child names.

```python
def total_size(fs: dict[str, int | list[str]], root: str) -> int: ...

fs = {"/": ["docs", "pics", "a.txt"], "docs": ["cv.pdf", "notes"], "notes": ["n1.md"],
      "pics": [], "a.txt": 5, "cv.pdf": 40, "n1.md": 20}
total_size(fs, "/")      # 65
total_size(fs, "docs")   # 60
total_size(fs, "a.txt")  # 5
```

Return the size of `root`: a file's own size, or the total of all files under a folder. In
this part the folders form a **tree** (every entry has one parent). A name not in `fs` raises
`KeyError`; a negative size raises `ValueError`. Up to 200,000 entries, nested up to 100,000
deep.
""",
    "parts": [
        {
            "title": "Total size",
            "description": """
```python
def total_size(fs: dict[str, int | list[str]], root: str) -> int: ...
```

100,000 levels of nesting is deeper than Python's recursion limit.
""",
        },
        {
            "title": "Hard links",
            "description": """
```python
def linked_size(fs: dict[str, int | list[str]], root: str) -> int: ...

fs = {"/": ["a", "b"], "a": ["f", "b"], "b": ["f", "a"], "f": 10}
linked_size(fs, "/")   # 10: f is in both folders, and a and b contain each other
```

An entry may now appear in several folders (a hard link), and links can form cycles. Count
every file reachable from `root` **once**, and don't loop forever.
""",
        },
        {
            "title": "Sizes on demand",
            "description": """
```python
class SizeIndex:
    def __init__(self, fs: dict[str, int | list[str]], root: str): ...
    def query(self, name: str) -> int: ...
    def set_file_size(self, name: str, size: int) -> None: ...
    def add_file(self, folder: str, name: str, size: int) -> None: ...

index = SizeIndex(fs, "/")   # fs from the statement
index.query("docs")          # 60
index.set_file_size("n1.md", 25)
index.query("docs")          # 65
index.add_file("pics", "cat.jpg", 7)
index.query("/")             # 77
```

Back to a tree. Answer `query` for any entry under `root` in O(1). `set_file_size` changes a
file; `add_file` adds a new file to a folder. Both cost O(depth). An unknown name raises
`KeyError`; setting a folder's size, adding to a file, reusing a name, or a negative size
raises `ValueError`.
""",
        },
    ],
    "discussion": [
        "In part 2, what does `du` on Linux do with hard links, and why can't directories be hard-linked there?",
        "In part 3, the tree is a million levels deep and sizes change constantly. What's the cost of an update, and how would you reduce it?",
        "How would you add `move(entry, new_folder)` to part 3?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `isinstance(entry, int)` tells a file from a folder (a `list`).
- A list as a stack (`append` / `pop`) walks a deep tree without recursion.
- A `seen` set stops the walk from visiting an entry twice: it handles shared entries and
  cycles at once.
- `parent[child] = folder` makes walking up to the root a simple loop.
""",
    "starter": '''def total_size(fs: dict[str, int | list[str]], root: str) -> int:
    pass
''',
    "solution": FOLDERS_SOLUTION,
    "editorial": [
        """
**Idea:** a depth-first walk from `root`, adding file sizes. Use an explicit stack, because
the nesting is deeper than Python's recursion limit. In a tree each entry is reached once.

**Steps:** stack `[root]`; pop a name; missing → `KeyError`; a file adds its size; a folder
pushes its children.

**Complexity:** O(n) for the entries under `root`.

**Pitfalls:** recursion (`RecursionError` at depth ~1,000); counting folders as size 0 entries
and forgetting their children; `fs.get(name, 0)` (hides a missing entry).

""",
        """
**Idea:** with hard links the folders form a graph, not a tree, so mark entries as **seen**
when they're first pushed. A shared file is counted once, and a cycle stops because its entries
are already seen.

**Steps:** `seen = {root}`; push only unseen children, marking them as you push.

**Complexity:** O(V + E) for the entries and links reachable from `root`.

**Pitfalls:** marking folders only (a file linked twice is counted twice); marking at pop time
but pushing duplicates (correct with a check on pop, but the stack can grow with repeats); no
`seen` set at all (infinite loop on a cycle).
""",
        """
**Idea:** compute every entry's size once, bottom-up, and keep a `parent` map. A query is a dict
lookup. A file whose size changes by `delta` changes every ancestor by `delta`: walk up the
parents. Adding a file is the same walk with `delta = size`.

**Steps:** build: iterative DFS records the order and parents; process the order in reverse so
children come before parents, adding each size into its parent. Updates: `_add_up(name, delta)`
until the root.

**Complexity:** O(n) to build; O(1) per query; O(depth) per update.

**Pitfalls:** recomputing the subtree on every query; updating only the file and its direct
folder; not validating that `add_file` targets a folder.
""",
    ],
    "tests": [
        T(1, """
            fs = {"/": ["docs", "pics", "a.txt"], "docs": ["cv.pdf", "notes"], "notes": ["n1.md"],
                  "pics": [], "a.txt": 5, "cv.pdf": 40, "n1.md": 20}
            out = [total_size(fs, "/"), total_size(fs, "docs"), total_size(fs, "a.txt"), total_size(fs, "pics")]
            for bad_fs, bad_root in ((fs, "nope"), ({"/": ["x"]}, "/")):
                try:
                    total_size(bad_fs, bad_root); out.append("no error")
                except KeyError:
                    out.append("KeyError")
            try:
                total_size({"/": ["x"], "x": -1}, "/"); out.append("no error")
            except ValueError:
                out.append("ValueError")
            result = out
        """, [65, 60, 5, 0, "KeyError", "KeyError", "ValueError"], label="example; missing entries; negative size"),
        TB(1, FOLDERS_BRUTE, """
            import random
            rng = random.Random(131)
            ok = True
            for _ in range(300):
                fs = _random_tree(rng, rng.randint(0, 15))
                ok = ok and all(total_size(fs, name) == _size_rec(fs, name) for name in fs)
            result = ok
        """, True, label="randomized trees against a recursive sum"),
        T(1, """
            fs = {}
            for i in range(100_000):
                fs[f"d{i}"] = [f"d{i + 1}", f"f{i}"]
                fs[f"f{i}"] = i % 10
            fs["d100000"] = []
            result = total_size(fs, "d0")
        """, 450000, label="100,000 levels deep", time_limit_ms=3000),
        T(2, """
            fs = {"/": ["a", "b"], "a": ["f", "b"], "b": ["f", "a"], "f": 10}
            out = [linked_size(fs, "/"), linked_size({"/": ["/"]}, "/"), linked_size({"x": 3}, "x"),
                   linked_size({"/": ["f", "f", "g"], "f": 1, "g": 2}, "/")]
            try:
                linked_size({"/": ["a"], "a": ["/", "z"]}, "/"); out.append("no error")
            except KeyError:
                out.append("KeyError")
            result = out
        """, [10, 0, 3, 3, "KeyError"], label="example; a folder in itself; a file listed twice"),
        TB(2, FOLDERS_BRUTE, """
            import random
            rng = random.Random(132)
            ok = True
            for _ in range(300):
                fs = _random_tree(rng, rng.randint(0, 12))
                folders = [n for n in fs if isinstance(fs[n], list)]
                for _ in range(rng.randint(0, 5)):
                    fs[rng.choice(folders)].append(rng.choice(list(fs)))
                ok = ok and all(linked_size(fs, name) == _reach(fs, name) for name in fs)
            result = ok
        """, True, label="randomized links and cycles against collecting the reachable files"),
        T(2, """
            fs = {f"d{i}": [f"d{(i + 1) % 100_000}", f"d{(i * 7) % 100_000}", "shared"] for i in range(100_000)}
            fs["shared"] = 9
            result = linked_size(fs, "d0")
        """, 9, label="100,000 folders in cycles", time_limit_ms=3000),
        T(3, """
            fs = {"/": ["docs", "pics", "a.txt"], "docs": ["cv.pdf", "notes"], "notes": ["n1.md"],
                  "pics": [], "a.txt": 5, "cv.pdf": 40, "n1.md": 20}
            index = SizeIndex(fs, "/")
            out = [index.query("docs")]
            index.set_file_size("n1.md", 25)
            out.append(index.query("docs"))
            index.add_file("pics", "cat.jpg", 7)
            out += [index.query("/"), index.query("pics"), index.query("cat.jpg")]
            bad_calls = [lambda: index.set_file_size("docs", 3), lambda: index.add_file("a.txt", "z", 1),
                         lambda: index.add_file("pics", "cat.jpg", 1), lambda: index.set_file_size("a.txt", -1)]
            for bad in bad_calls:
                try:
                    bad(); out.append("no error")
                except ValueError:
                    out.append("ValueError")
            for bad in (lambda: index.query("nope"), lambda: index.add_file("nope", "z", 1)):
                try:
                    bad(); out.append("no error")
                except KeyError:
                    out.append("KeyError")
            out.append(index.query("/"))
            result = out
        """, [60, 65, 77, 7, 7] + ["ValueError"] * 4 + ["KeyError"] * 2 + [77],
           label="example; invalid updates change nothing"),
        TB(3, FOLDERS_BRUTE, """
            import random
            rng = random.Random(133)
            ok = True
            for _ in range(200):
                fs = _random_tree(rng, rng.randint(0, 12))
                index = SizeIndex(fs, "root")
                for step in range(10):
                    files = [n for n in fs if isinstance(fs[n], int)]
                    folders = [n for n in fs if isinstance(fs[n], list)]
                    if files and rng.random() < 0.5:
                        f = rng.choice(files); fs[f] = rng.randint(0, 50); index.set_file_size(f, fs[f])
                    else:
                        d = rng.choice(folders); name = f"new{step}"
                        fs[name] = rng.randint(0, 50); fs[d].append(name); index.add_file(d, name, fs[name])
                    ok = ok and all(index.query(n) == _size_rec(fs, n) for n in fs)
            result = ok
        """, True, label="randomized updates against recomputing every size"),
        T(3, """
            fs = {}
            for i in range(2000):
                fs[f"d{i}"] = [f"d{i + 1}", f"f{i}"]
                fs[f"f{i}"] = 1
            fs["d2000"] = []
            index = SizeIndex(fs, "d0")
            total = 0
            for i in range(200_000):
                total += index.query(f"d{i % 2000}")
            for i in range(1000):
                index.set_file_size(f"f{i}", 2)
            result = [total, index.query("d0"), index.query("d1000")]
        """, [200_100_000, 3000, 1000], label="200,000 queries; 1,000 updates 2,000 levels deep", time_limit_ms=4000),
    ],
}


# ============================================================ bottleneck paths on a grid
BOTTLE_SOLUTION = '''import heapq
from collections import deque

STEPS = ((1, 0), (-1, 0), (0, 1), (0, -1))


def _check(grid, *cells):
    for r, c in cells:
        if not (0 <= r < len(grid) and 0 <= c < len(grid[0])):
            raise IndexError(f"cell {(r, c)} is outside the grid")


def min_max_path(grid: list[list[int]], start: tuple[int, int], end: tuple[int, int]) -> int:
    """Smallest possible highest cell on a path from start to end (4 directions)."""
    _check(grid, start, end)
    rows, cols = len(grid), len(grid[0])
    best = {start: grid[start[0]][start[1]]}
    heap = [(best[start], start)]
    while heap:
        high, (r, c) = heapq.heappop(heap)
        if (r, c) == end:
            return high
        if high > best[(r, c)]:
            continue                            # a stale entry
        for dr, dc in STEPS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols:
                step = max(high, grid[nr][nc])
                if step < best.get((nr, nc), float("inf")):
                    best[(nr, nc)] = step
                    heapq.heappush(heap, (step, (nr, nc)))
    raise AssertionError("unreachable: every cell is open")


def max_min_path(grid: list[list[int]], start: tuple[int, int], end: tuple[int, int]) -> int:
    """Largest possible lowest cell on a path; negative cells are walls; -1 if no path."""
    _check(grid, start, end)
    rows, cols = len(grid), len(grid[0])
    if grid[start[0]][start[1]] < 0 or grid[end[0]][end[1]] < 0:
        return -1
    best = {start: grid[start[0]][start[1]]}
    heap = [(-best[start], start)]
    while heap:
        negative_low, (r, c) = heapq.heappop(heap)
        low = -negative_low
        if (r, c) == end:
            return low
        if low < best[(r, c)]:
            continue
        for dr, dc in STEPS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] >= 0:
                step = min(low, grid[nr][nc])
                if step > best.get((nr, nc), -1):
                    best[(nr, nc)] = step
                    heapq.heappush(heap, (-step, (nr, nc)))
    return -1


def safest_path(rows: list[str], start: tuple[int, int], end: tuple[int, int]) -> int:
    """Largest possible smallest Manhattan distance to a cat along a path; -1 if no path."""
    grid = [list(row) for row in rows]
    _check(grid, start, end)
    height, width = len(grid), len(grid[0])
    cats = [(r, c) for r in range(height) for c in range(width) if grid[r][c] == "C"]
    if not cats:
        raise ValueError("no cats")
    distance = [[-1] * width for _ in range(height)]
    queue = deque(cats)
    for r, c in cats:
        distance[r][c] = 0
    while queue:                                # BFS ignoring walls = Manhattan distance
        r, c = queue.popleft()
        for dr, dc in STEPS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < height and 0 <= nc < width and distance[nr][nc] < 0:
                distance[nr][nc] = distance[r][c] + 1
                queue.append((nr, nc))
    for r in range(height):
        for c in range(width):
            if grid[r][c] == "#":
                distance[r][c] = -1             # a wall
    return max_min_path(distance, start, end)
'''

BOTTLE_BRUTE = '''
from collections import deque as _dq

def _connected(ok, start, end):
    """Is there a path from start to end using only cells where ok(r, c)?"""
    if not (ok(*start) and ok(*end)):
        return False
    seen, todo = {start}, _dq([start])
    while todo:
        r, c = todo.popleft()
        if (r, c) == end:
            return True
        for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if (nr, nc) not in seen and ok(nr, nc):
                seen.add((nr, nc)); todo.append((nr, nc))
    return False

def _minmax_brute(g, s, e):
    h, w = len(g), len(g[0])
    inside = lambda r, c: 0 <= r < h and 0 <= c < w
    return min(t for t in sorted({v for row in g for v in row})
               if _connected(lambda r, c: inside(r, c) and g[r][c] <= t, s, e))

def _maxmin_brute(g, s, e):
    h, w = len(g), len(g[0])
    inside = lambda r, c: 0 <= r < h and 0 <= c < w
    good = [t for t in sorted({v for row in g for v in row if v >= 0})
            if _connected(lambda r, c: inside(r, c) and g[r][c] >= t, s, e)]
    return max(good, default=-1)

def _safe_brute(rows, s, e):
    cats = [(r, c) for r, row in enumerate(rows) for c, ch in enumerate(row) if ch == "C"]
    d = [[-1 if ch == "#" else min(abs(r - a) + abs(c - b) for a, b in cats) for c, ch in enumerate(row)]
         for r, row in enumerate(rows)]
    return _maxmin_brute(d, s, e)
'''

BOTTLE = {
    "id": "g-bottleneck-path",
    "title": "Hiking Across Rising Water",
    "difficulty": "Medium",
    "category": "Google L4",
    "tags": ["graphs", "Dijkstra", "heap", "BFS", "grids"],
    "entry": "min_max_path",
    "mode": "script",
    "target_minutes": 45,
    "timeout": 30,
    "description": """
*Reported in Google rounds as LeetCode 778 ("Swim in Rising Water") with a chosen start and end,
then LeetCode 1102 ("Path With Maximum Minimum Value") with walls, then LeetCode 2812 ("Find the
Safest Path in a Grid").*

A hiker crosses a grid of cell heights, moving up, down, left or right. The **cost** of a path
is its highest cell (start and end included). Find the cheapest path.

```python
def min_max_path(grid: list[list[int]], start: tuple[int, int], end: tuple[int, int]) -> int: ...

grid = [[0, 1, 2, 3, 4],
        [24, 23, 22, 21, 5],
        [12, 13, 14, 15, 16],
        [11, 17, 18, 19, 20],
        [10, 9, 8, 7, 6]]
min_max_path(grid, (0, 0), (4, 0))   # 16: along the top, down through 5 and 16, then left and down
min_max_path(grid, (0, 0), (0, 4))   # 4
```

Cells are `(row, col)`; a cell outside the grid raises `IndexError`. Heights are non-negative.
Grids are up to 400 × 400.
""",
    "parts": [
        {
            "title": "Lowest highest point",
            "description": """
```python
def min_max_path(grid: list[list[int]], start: tuple[int, int], end: tuple[int, int]) -> int: ...
```
""",
        },
        {
            "title": "Highest lowest point, with walls",
            "description": """
```python
def max_min_path(grid: list[list[int]], start: tuple[int, int], end: tuple[int, int]) -> int: ...

max_min_path([[5, 4, 5],
              [1, 2, 6],
              [7, 4, 6]], (0, 0), (2, 2))    # 4: 5 → 4 → 5 → 6 → 6
max_min_path([[3, -1], [-1, 3]], (0, 0), (1, 1))   # -1: walls block every path
```

Now each cell is a **safety** score and a path is as safe as its **least** safe cell: return
the largest possible minimum. Negative cells are walls. Return `-1` if there's no path
(including when the start or end is a wall).
""",
        },
        {
            "title": "Staying away from cats",
            "description": """
```python
def safest_path(rows: list[str], start: tuple[int, int], end: tuple[int, int]) -> int: ...

safest_path(["....C",
             ".#...",
             "....."], (0, 0), (2, 4))   # 2: the end is 2 from the cat; the bottom row keeps 2
```

A mouse crosses a grid of `.` (open), `#` (wall) and `C` (a cat; the mouse may step there). A
cell's safety is its **Manhattan distance** (`|dr| + |dc|`, walls don't matter) to the nearest
cat. Return the largest possible minimum safety along a path from `start` to `end`, or `-1` if
none exists. No cats raises `ValueError`.
""",
        },
    ],
    "discussion": [
        "Binary search on the answer plus BFS also solves part 1. Compare it with the heap approach.",
        "In part 1, how would you return the path itself, not only its cost?",
        "The grid is a 10^5 × 10^5 elevation map stored in tiles on disk. What changes?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `heapq` with `(cost, cell)` tuples pops the cheapest cell; push `-value` to pop the largest.
- Skip a popped entry that's worse than the best already recorded for its cell (a stale entry).
- `collections.deque` with several starting cells is a multi-source BFS.
- `STEPS = ((1, 0), (-1, 0), (0, 1), (0, -1))` keeps neighbour code short.
""",
    "starter": '''def min_max_path(grid: list[list[int]], start: tuple[int, int], end: tuple[int, int]) -> int:
    pass
''',
    "solution": BOTTLE_SOLUTION,
    "editorial": [
        """
**Idea:** Dijkstra with a different path cost: instead of adding, a path's cost is the max of
its cells. Extending a path never lowers that max, which is what Dijkstra needs: the first time
the end is popped from the heap, its cost is optimal.

**Steps:** `best[start] = grid[start]`; heap of `(cost, cell)`. Pop; if it's the end, return the
cost; skip stale entries; for each neighbour, `step = max(cost, height)`; if it improves
`best`, record and push.

**Complexity:** O(R · C · log(R · C)).

**Pitfalls:** a plain BFS (fewest steps isn't cheapest); forgetting the start cell's own height;
returning when an entry is pushed instead of popped.

""",
        """
**Idea:** the mirror image: maximize the minimum. Use a max-heap (push negated values), where a
path's value is the min of its cells. Walls are never pushed.

**Steps:** check the start and end aren't walls; heap of `(-value, cell)`; `step = min(value,
cell)`; push if it beats `best`. Return the value when the end is popped, or `-1` if the heap
empties.

**Complexity:** O(R · C · log(R · C)).

**Pitfalls:** a min-heap (pops the worst path first, so the first arrival isn't optimal);
treating a wall as safety 0 rather than blocked; not checking the start and end themselves.
""",
        """
**Idea:** two steps. First, every cell's distance to the nearest cat: a **multi-source BFS**
from all cats at once. On a grid where every cell can be entered, BFS distance equals Manhattan
distance, so ignore walls during this BFS. Then mark walls and run part 2 on the distance grid.

**Steps:** collect cats (none → `ValueError`); BFS from all of them over the whole grid; set
walls to `-1`; `max_min_path(distance, start, end)`.

**Complexity:** O(R · C · log(R · C)).

**Pitfalls:** one BFS per cat (O(cats · R · C)); letting walls block the distance BFS (that
measures walking distance, not Manhattan distance); `min` over every cat per cell (also too
slow).
""",
    ],
    "tests": [
        T(1, """
            grid = [[0, 1, 2, 3, 4], [24, 23, 22, 21, 5], [12, 13, 14, 15, 16], [11, 17, 18, 19, 20], [10, 9, 8, 7, 6]]
            out = [min_max_path(grid, (0, 0), (4, 0)), min_max_path(grid, (0, 0), (0, 4)),
                   min_max_path(grid, (0, 0), (4, 4)), min_max_path(grid, (1, 0), (1, 0)), min_max_path([[7]], (0, 0), (0, 0))]
            for bad in (((0, 0), (5, 0)), ((-1, 0), (0, 0))):
                try:
                    min_max_path(grid, *bad); out.append("no error")
                except IndexError:
                    out.append("IndexError")
            result = out
        """, [16, 4, 16, 24, 7, "IndexError", "IndexError"], label="examples; start equals end; outside the grid"),
        TB(1, BOTTLE_BRUTE, """
            import random
            rng = random.Random(141)
            ok = True
            for _ in range(300):
                h, w = rng.randint(1, 5), rng.randint(1, 5)
                g = [[rng.randint(0, 20) for _ in range(w)] for _ in range(h)]
                s = (rng.randrange(h), rng.randrange(w)); e = (rng.randrange(h), rng.randrange(w))
                ok = ok and min_max_path(g, s, e) == _minmax_brute(g, s, e)
            result = ok
        """, True, label="randomized against trying every threshold with a BFS"),
        T(1, """
            n = 400
            grid = [[(r * 7919 + c * 104729) % 100_000 for c in range(n)] for r in range(n)]
            result = min_max_path(grid, (0, 0), (n - 1, n - 1))
        """, 93041, label="400 × 400 grid", time_limit_ms=6000),
        T(2, """
            result = [max_min_path([[5, 4, 5], [1, 2, 6], [7, 4, 6]], (0, 0), (2, 2)),
                      max_min_path([[3, -1], [-1, 3]], (0, 0), (1, 1)), max_min_path([[-1, 3]], (0, 0), (0, 1)),
                      max_min_path([[0, 0]], (0, 0), (0, 1)), max_min_path([[9]], (0, 0), (0, 0))]
        """, [4, -1, -1, 0, 9], label="examples; a wall at the start; safety 0 is a valid path"),
        TB(2, BOTTLE_BRUTE, """
            import random
            rng = random.Random(142)
            ok = True
            for _ in range(300):
                h, w = rng.randint(1, 5), rng.randint(1, 5)
                g = [[rng.choice([-1, rng.randint(0, 20)]) for _ in range(w)] for _ in range(h)]
                s = (rng.randrange(h), rng.randrange(w)); e = (rng.randrange(h), rng.randrange(w))
                ok = ok and max_min_path(g, s, e) == _maxmin_brute(g, s, e)
            result = ok
        """, True, label="randomized with walls against trying every threshold"),
        T(3, """
            out = [safest_path(["....C", ".#...", "....."], (0, 0), (2, 4)), safest_path(["C..", "...", "..."], (0, 0), (2, 2)),
                   safest_path([".#.", "##C", "..."], (0, 0), (2, 0)), safest_path(["C#.", "#..", "..."], (2, 2), (0, 2))]
            try:
                safest_path(["..", ".."], (0, 0), (1, 1)); out.append("no error")
            except ValueError:
                out.append("ValueError")
            result = out
        """, [2, 0, -1, 2, "ValueError"], label="examples; starting on a cat; walled in; no cats"),
        TB(3, BOTTLE_BRUTE, """
            import random
            rng = random.Random(143)
            ok = True
            for _ in range(300):
                h, w = rng.randint(1, 5), rng.randint(1, 5)
                rows = ["".join(rng.choice("..#C") for _ in range(w)) for _ in range(h)]
                if "C" not in "".join(rows):
                    continue
                s = (rng.randrange(h), rng.randrange(w)); e = (rng.randrange(h), rng.randrange(w))
                ok = ok and safest_path(rows, s, e) == _safe_brute(rows, s, e)
            result = ok
        """, True, label="randomized against Manhattan distances to every cat"),
        T(3, """
            n = 400
            rows = ["".join("C" if (r * 31 + c * 17) % 997 == 0 else "#" if (r * c) % 11 == 5 else "." for c in range(n))
                    for r in range(n)]
            result = safest_path(rows, (100, 300), (350, 50))
        """, 16, label="400 × 400 grid", time_limit_ms=6000),
    ],
}


# ============================================================ mahjong hands
MAHJONG_SOLUTION = '''from collections import Counter

SUITS = "mps"
HONORS = [f"{n}z" for n in range(1, 8)]


def _melds_only(counts: list[int]) -> bool:
    """Can counts[1..9] (one suit) be split into triplets and runs of three?"""
    counts = counts[:]
    for value in range(1, 10):
        runs = counts[value] % 3                # 3 equal runs = 3 triplets, so use runs only for the rest
        if runs:
            if value > 7 or counts[value + 1] < runs or counts[value + 2] < runs:
                return False
            counts[value + 1] -= runs
            counts[value + 2] -= runs
    return True


def _suit_counts(tiles):
    counts = [0] * 10
    for tile in tiles:
        counts[tile] += 1
    return counts


def _validate_numbers(tiles, size):
    if len(tiles) != size or any(not isinstance(t, int) or not 1 <= t <= 9 for t in tiles):
        raise ValueError(f"need {size} tiles from 1 to 9")
    if max(Counter(tiles).values(), default=0) > 4:
        raise ValueError("at most 4 copies of a tile")


def is_winning(tiles: list[int]) -> bool:
    """14 tiles = 4 melds (three equal, or three in a row) + 1 pair."""
    _validate_numbers(tiles, 14)
    counts = _suit_counts(tiles)
    for pair in range(1, 10):
        if counts[pair] >= 2:
            counts[pair] -= 2
            if _melds_only(counts):
                return True
            counts[pair] += 2
    return False


def winning_tiles(hand: list[int]) -> list[int]:
    """Tiles that would complete a 13-tile hand (without a fifth copy)."""
    _validate_numbers(hand, 13)
    return [tile for tile in range(1, 10) if hand.count(tile) < 4 and is_winning(hand + [tile])]


def is_winning_hand(tiles: list[str]) -> bool:
    """Suited tiles 1m-9m, 1p-9p, 1s-9s and honors 1z-7z; or seven different pairs."""
    valid = {f"{n}{s}" for s in SUITS for n in range(1, 10)} | set(HONORS)
    if len(tiles) != 14 or any(t not in valid for t in tiles):
        raise ValueError("need 14 valid tiles")
    count = Counter(tiles)
    if max(count.values()) > 4:
        raise ValueError("at most 4 copies of a tile")
    if len(count) == 7 and all(c == 2 for c in count.values()):
        return True
    for pair in [t for t, c in count.items() if c >= 2]:
        count[pair] -= 2
        honors_ok = all(count[h] % 3 == 0 for h in HONORS)   # honors only make triplets
        if honors_ok and all(_melds_only([0] + [count[f"{n}{s}"] for n in range(1, 10)]) for s in SUITS):
            return True
        count[pair] += 2
    return False
'''

MAHJONG_BRUTE = '''
from collections import Counter as _C

def _split(counts, need_pair, groups):
    """Backtracking over every way to take a group from the smallest remaining tile."""
    keys = sorted(k for k, v in counts.items() if v)
    if not keys:
        return not need_pair
    k = keys[0]
    options = []
    if need_pair and counts[k] >= 2:
        options.append(([k, k], False))
    if counts[k] >= 3:
        options.append(([k, k, k], need_pair))
    if not k.endswith("z"):
        n, s = int(k[0]), k[1]
        if n <= 7:
            options.append(([k, f"{n + 1}{s}", f"{n + 2}{s}"], need_pair))
    for group, still_need in options:
        take = _C(group)
        if all(counts[t] >= c for t, c in take.items()):
            counts.subtract(take)
            done = _split(counts, still_need, groups)
            counts.update(take)
            if done:
                return True
    return False

def _brute_str(tiles):
    c = _C(tiles)
    if len(c) == 7 and all(v == 2 for v in c.values()):
        return True
    return _split(c, True, [])

def _brute_int(tiles):
    return _split(_C(f"{t}m" for t in tiles), True, [])

def _random_hand(rng, n, kinds):
    hand = []
    while len(hand) < n:
        t = rng.choice(kinds)
        if hand.count(t) < 4:
            hand.append(t)
    return hand
'''

MAHJONG = {
    "id": "g-mahjong",
    "title": "Is This a Winning Mahjong Hand?",
    "difficulty": "Medium",
    "category": "Google L4",
    "tags": ["backtracking", "greedy", "counting", "hash map"],
    "entry": "is_winning",
    "mode": "script",
    "target_minutes": 45,
    "timeout": 30,
    "description": """
*Reported in Google rounds: decide whether 14 tiles form a winning hand, then find the tiles a
13-tile hand is waiting for, then add suits and honors.*

Tiles are numbers 1 to 9 (one suit), at most 4 copies of each. A hand of 14 tiles **wins** if
it splits into **4 melds and 1 pair**. A meld is three equal tiles (`5, 5, 5`) or three in a row
(`3, 4, 5`); a pair is two equal tiles.

```python
def is_winning(tiles: list[int]) -> bool: ...

is_winning([1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 5, 9, 9, 9])   # True: 123 123 555 999 + pair 44
is_winning([1, 1, 1, 2, 2, 2, 3, 3, 3, 4, 4, 4, 5, 5])   # True: 111 222 333 444 + pair 55
is_winning([1, 1, 1, 2, 2, 2, 3, 3, 3, 4, 4, 4, 5, 8])   # False
```
""",
    "parts": [
        {
            "title": "Winning hand?",
            "description": """
```python
def is_winning(tiles: list[int]) -> bool: ...
```

Anything other than 14 tiles from 1 to 9, or a fifth copy of a tile, raises `ValueError`.
""",
        },
        {
            "title": "Which tiles win?",
            "description": """
```python
def winning_tiles(hand: list[int]) -> list[int]: ...

winning_tiles([1, 1, 1, 2, 3, 4, 5, 6, 7, 8, 9, 9, 9])   # [1, 2, 3, 4, 5, 6, 7, 8, 9]
winning_tiles([1, 2, 3, 3, 3, 3, 4, 5, 7, 8, 9, 9, 9])   # [6, 9]
```

Given 13 tiles, return the sorted tiles that would make it a winning 14 (a tile you already
hold 4 of can't be drawn). Same validation, with 13 tiles.
""",
        },
        {
            "title": "Suits, honors and seven pairs",
            "description": """
```python
def is_winning_hand(tiles: list[str]) -> bool: ...

is_winning_hand(["1m", "2m", "3m", "4p", "5p", "6p", "7s", "8s", "9s", "1z", "1z", "1z", "5m", "5m"])  # True
is_winning_hand(["1z", "2z", "3z", "1z", "2z", "3z", "1z", "2z", "3z", "4m", "4m", "4m", "9s", "9s"])  # True
is_winning_hand(["1m", "1m", "2m", "2m", "3p", "3p", "4p", "4p", "5s", "5s", "6s", "6s", "7z", "7z"])  # True: seven pairs
```

Tiles are now strings: `1m`–`9m`, `1p`–`9p`, `1s`–`9s` (three suits) and `1z`–`7z` (honors).
Runs stay inside one suit; honors only form triplets and pairs. **Seven different pairs** also
win. 14 valid tiles with at most 4 copies each, or `ValueError`.
""",
        },
    ],
    "discussion": [
        "Why is it safe, at the smallest remaining tile with count c, to start exactly c mod 3 runs there?",
        "How would part 2 change if the hand could be any length 3k + 1?",
        "Players want to know their best discard: which of 14 tiles to throw away to wait on the most tiles. How would you compute it?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- A count list `counts = [0] * 10` indexed by tile value is easier to scan than the hand.
- `Counter(tiles)` counts string tiles; `count.subtract(...)` / `count.update(...)` undo cleanly
  when backtracking.
- `counts[:]` copies a list before you change it.
- `max(Counter(t).values(), default=0)` finds the most copies of any tile.
""",
    "starter": '''def is_winning(tiles: list[int]) -> bool:
    pass
''',
    "solution": MAHJONG_SOLUTION,
    "editorial": [
        """
**Idea:** try each possible pair (at most 9 choices), then check the remaining 12 tiles split
into melds. That check is greedy: look at the smallest value with tiles left, count `c`. Those
tiles must be in triplets of that value or in runs **starting** there (nothing smaller is left).
Three identical runs could be swapped for three triplets, so start exactly `c % 3` runs there
and treat the rest as triplets. If the next two values can't supply the runs, it fails.

**Steps:** counts by value; for each value with 2+ copies, remove the pair, run the greedy
check, put the pair back.

**Complexity:** O(9 · 9): constant for a 14-tile hand.

**Pitfalls:** taking the first pair you find instead of trying each (`2 2 2 4 4 4 5 6 7 7 8 8 9 9`
wins only with the pair `4 4`: `222 456 789 789`); forgetting to put the pair back before
trying the next; letting a run start above 7.

""",
        """
**Idea:** there are only 9 tiles you could draw. Try each one (skipping those you hold 4 of)
and ask part 1.

**Steps:** `[t for t in 1..9 if hand.count(t) < 4 and is_winning(hand + [t])]`.

**Complexity:** O(9) calls to part 1: constant.

**Pitfalls:** allowing a fifth copy; returning duplicates or an unsorted list; checking only
tiles already in the hand (a run can wait on a new value, e.g. `3` for `1 2`).
""",
        """
**Idea:** suits are independent: a run never crosses suits, so after choosing the pair, each
suit must split into melds on its own (part 1's greedy per suit) and every honor count must be
a multiple of 3. Seven pairs is a separate check: exactly seven different tiles, two of each.

**Steps:** validate; seven pairs → `True`. For each tile with 2+ copies as the pair: honors
`% 3 == 0` and each suit's counts pass the greedy check.

**Complexity:** constant for 14 tiles.

**Pitfalls:** runs across suits (`8m 9m 1p`); runs of honors; counting four of a kind as two
pairs in "seven pairs" (they must be different).
""",
    ],
    "tests": [
        T(1, """
            result = [is_winning([1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 5, 9, 9, 9]), is_winning([1, 1, 1, 2, 2, 2, 3, 3, 3, 4, 4, 4, 5, 5]),
                      is_winning([1, 1, 1, 2, 2, 2, 3, 3, 3, 4, 4, 4, 5, 8]), is_winning([1, 1, 1, 1, 2, 3, 4, 5, 6, 7, 8, 9, 9, 9]),
                      is_winning([2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7, 8, 8])]
        """, [True, True, False, True, True], label="examples from the report; a run uses the fourth copy"),
        T(1, """
            out = []
            for bad in ([1] * 13, [1, 1, 1, 1, 1, 2, 3, 4, 5, 6, 7, 8, 9, 9], [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 9, 9, 9, 1]):
                try:
                    is_winning(bad); out.append("no error")
                except ValueError:
                    out.append("ValueError")
            result = out
        """, ["ValueError"] * 3, label="wrong length; a fifth copy; a tile outside 1-9"),
        TB(1, MAHJONG_BRUTE, """
            import random
            rng = random.Random(151)
            ok = True
            for _ in range(3000):
                hand = _random_hand(rng, 14, [1, 2, 3, 4, 5, 6, 7, 8, 9])
                ok = ok and is_winning(hand) == _brute_int(hand)
            for _ in range(500):
                melds = [rng.choice([[v] * 3, [v, v + 1, v + 2] if v <= 7 else [v] * 3]) for v in rng.choices(range(1, 10), k=4)]
                hand = [t for m in melds for t in m] + [rng.randint(1, 9)] * 2
                if max(hand.count(t) for t in hand) <= 4:
                    ok = ok and is_winning(hand)
            result = ok
        """, True, label="random hands against backtracking; built winning hands"),
        T(2, """
            result = [winning_tiles([1, 1, 1, 2, 3, 4, 5, 6, 7, 8, 9, 9, 9]), winning_tiles([1, 2, 4, 5, 7, 8, 9, 9, 9, 3, 3, 3, 3]),
                      winning_tiles([1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3, 4]), winning_tiles([5, 5, 5, 6, 6, 6, 7, 7, 7, 8, 8, 8, 9])]
        """, [[1, 2, 3, 4, 5, 6, 7, 8, 9], [6, 9], [4, 5], [4, 6, 7, 8, 9]],
           label="nine-way wait; a fifth copy can't be drawn"),
        TB(2, MAHJONG_BRUTE, """
            import random
            rng = random.Random(152)
            ok = True
            for _ in range(800):
                hand = _random_hand(rng, 13, [1, 2, 3, 4, 5, 6, 7, 8, 9])
                want = [t for t in range(1, 10) if hand.count(t) < 4 and _brute_int(hand + [t])]
                ok = ok and winning_tiles(hand) == want
            try:
                winning_tiles([1] * 3 + [2] * 11); ok = False
            except ValueError:
                pass
            result = ok
        """, True, label="random hands against backtracking"),
        T(3, """
            result = [is_winning_hand(["1m", "2m", "3m", "4p", "5p", "6p", "7s", "8s", "9s", "1z", "1z", "1z", "5m", "5m"]),
                      is_winning_hand(["1z", "2z", "3z", "1z", "2z", "3z", "1z", "2z", "3z", "4m", "4m", "4m", "9s", "9s"]),
                      is_winning_hand(["1m", "1m", "2m", "2m", "3p", "3p", "4p", "4p", "5s", "5s", "6s", "6s", "7z", "7z"]),
                      is_winning_hand(["8m", "9m", "1p", "2p", "3p", "4p", "5s", "6s", "7s", "1z", "1z", "1z", "2z", "2z"]),
                      is_winning_hand(["1z", "2z", "3z", "4p", "5p", "6p", "7s", "8s", "9s", "5z", "5z", "5z", "6z", "6z"]),
                      is_winning_hand(["1m", "1m", "1m", "1m", "2p", "2p", "3p", "3p", "4s", "4s", "5s", "5s", "6z", "6z"])]
        """, [True, True, True, False, False, False],
           label="examples; no runs across suits or of honors; four of a kind isn't two of seven pairs"),
        TB(3, MAHJONG_BRUTE, """
            import random
            rng = random.Random(153)
            kinds = [f"{n}{s}" for s in "mps" for n in range(1, 10)] + [f"{n}z" for n in range(1, 8)]
            ok = True
            for _ in range(2000):
                few = rng.sample(kinds, rng.randint(4, 9))
                hand = _random_hand(rng, 14, few)
                ok = ok and is_winning_hand(hand) == _brute_str(hand)
            for bad in (["1m"] * 14, ["0m"] + ["1m"] * 13, ["1m"] * 13):
                try:
                    is_winning_hand(bad); ok = False
                except ValueError:
                    pass
            result = ok
        """, True, label="random hands with suits and honors against backtracking; invalid hands"),
    ],
}


# ============================================================ merging ordered lists
MERGE_SOLUTION = '''import heapq
from collections import defaultdict


def _graph(sequences):
    """Edges between neighbours in each sequence, and how many edges point at each item."""
    after = defaultdict(set)
    incoming = {}
    for seq in sequences:
        if len(set(seq)) != len(seq):
            raise ValueError("an item repeats inside one sequence")
        for item in seq:
            incoming.setdefault(item, 0)
        for a, b in zip(seq, seq[1:]):
            if b not in after[a]:
                after[a].add(b)
                incoming[b] += 1
    return after, incoming


def merge_all(sequences: list[list[int]]) -> list[int] | None:
    """The smallest-first order of every item that keeps each sequence's order, or None."""
    after, incoming = _graph(sequences)
    ready = [item for item, count in incoming.items() if count == 0]
    heapq.heapify(ready)
    order = []
    while ready:
        item = heapq.heappop(ready)
        order.append(item)
        for nxt in after[item]:
            incoming[nxt] -= 1
            if incoming[nxt] == 0:
                heapq.heappush(ready, nxt)
    return order if len(order) == len(incoming) else None   # leftovers: a cycle


def can_merge(a: list[int], b: list[int]) -> bool:
    """Is there one order of all items that keeps both lists' orders?"""
    return merge_all([a, b]) is not None


def unique_order(sequences: list[list[int]]) -> list[int] | None:
    """The order, if exactly one order of all items keeps every sequence's order; else None."""
    after, incoming = _graph(sequences)
    ready = [item for item, count in incoming.items() if count == 0]
    order = []
    while len(ready) == 1:                  # two ready items could go either way
        item = ready.pop()
        order.append(item)
        for nxt in after[item]:
            incoming[nxt] -= 1
            if incoming[nxt] == 0:
                ready.append(nxt)
    return order if len(order) == len(incoming) else None
'''

MERGE_BRUTE = '''
import itertools as _it

def _orders(seqs):
    items = sorted({x for s in seqs for x in s})
    pos_ok = lambda perm: all(perm.index(a) < perm.index(b) for s in seqs for a, b in zip(s, s[1:]))
    return [list(p) for p in _it.permutations(items) if pos_ok(p)]

def _random_seqs(rng):
    out = []
    for _ in range(rng.randint(1, 4)):
        out.append(rng.sample(range(1, 7), rng.randint(0, 4)))
    return out
'''

MERGE = {
    "id": "g-merge-orders",
    "title": "Merging Ordered Playlists",
    "difficulty": "Medium",
    "category": "Google L4",
    "tags": ["graphs", "topological sort", "heap", "cycle detection"],
    "entry": "can_merge",
    "mode": "script",
    "target_minutes": 45,
    "timeout": 30,
    "description": """
*Reported in Google rounds as a course-scheduling variant: can two ordered lists be merged?
Then merge many, then check the merge is unique (LeetCode 444, "Sequence Reconstruction"). For
course ordering with prerequisites see "Course Plan".*

Two people each ranked some songs in order. Is there **one** playlist of all their songs that
keeps both rankings' order (songs shared by both lists appear once)?

```python
def can_merge(a: list[int], b: list[int]) -> bool: ...

can_merge([1, 2, 3], [2, 4, 5])   # True:  1 2 3 4 5 (or 1 2 4 3 5, ...)
can_merge([1, 6, 4], [4, 1])      # False: 1 before 4, and 4 before 1
```

An item repeated inside one list raises `ValueError`. Up to 100,000 items in total.
""",
    "parts": [
        {
            "title": "Two lists",
            "description": """
```python
def can_merge(a: list[int], b: list[int]) -> bool: ...
```
""",
        },
        {
            "title": "Many lists, one merge",
            "description": """
```python
def merge_all(sequences: list[list[int]]) -> list[int] | None: ...

merge_all([[1, 2, 3], [2, 4, 5]])            # [1, 2, 3, 4, 5]
merge_all([[5, 1], [4, 1], [3]])             # [3, 4, 5, 1]
merge_all([[1, 6, 4], [4, 1]])               # None
```

Return a merged order of every item that keeps each list's order. When several exist, return
the one that is smallest item by item (at each step, place the smallest item that may come
next). `None` if no order exists.
""",
        },
        {
            "title": "Is the merge unique?",
            "description": """
```python
def unique_order(sequences: list[list[int]]) -> list[int] | None: ...

unique_order([[1, 2], [2, 3]])        # [1, 2, 3]: the only order
unique_order([[1, 2], [1, 3]])        # None: 1 2 3 and 1 3 2 both work
unique_order([[1, 2], [2, 1]])        # None: no order at all
```

Return the merged order if **exactly one** order keeps every list's order; otherwise `None`.
""",
        },
    ],
    "discussion": [
        "Why is it enough to add edges only between neighbours in each list, not every pair?",
        "In part 3, why does \"two items ready at once\" prove there are at least two orders?",
        "Lists arrive one at a time and after each you must say whether a merge still exists. How would you avoid starting over?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `zip(seq, seq[1:])` gives each pair of neighbours in a list.
- `defaultdict(set)` for edges absorbs the same edge seen in two lists (count it once).
- `heapq` as the "ready" queue of Kahn's algorithm yields the smallest-first order.
- `len(set(seq)) != len(seq)` detects a repeated item.
""",
    "starter": '''def can_merge(a: list[int], b: list[int]) -> bool:
    pass
''',
    "solution": MERGE_SOLUTION,
    "editorial": [
        """
**Idea:** each list says "this item comes before the next one". Those are edges of a directed
graph, and a merged order is a topological order of it. One exists exactly when the graph has
no cycle: Kahn's algorithm places every item, or gets stuck on a cycle.

**Steps:** build edges between neighbours (deduplicated) and in-degrees; repeatedly place an
item with in-degree 0 and lower its successors' counts; success if every item is placed.

**Complexity:** O(total length).

**Pitfalls:** only comparing the shared items' relative order across the two lists (correct for
two lists, but it doesn't extend to part 2); counting a duplicate edge twice in the in-degree
(the item never reaches 0); forgetting items that appear in only one list.

""",
        """
**Idea:** Kahn's algorithm with a **min-heap** as the set of ready items: always placing the
smallest ready item gives the order that is smallest item by item (an exchange argument: any
smaller choice at that step would not be ready).

**Steps:** heap of items with in-degree 0; pop, append, decrement successors, push those that
reach 0. If fewer items were placed than exist, return `None`.

**Complexity:** O(total length · log items).

**Pitfalls:** a FIFO queue (a valid order, but not the smallest); sorting the final order
(breaks the lists' order); returning a partial order on a cycle.
""",
        """
**Idea:** the order is unique exactly when, at every step of Kahn's algorithm, **one** item is
ready. If two are ready at once, neither must come before the other, so both orders of them
extend to full orders. That also implies each consecutive pair in the answer is joined by an
edge.

**Steps:** Kahn's algorithm, but stop as soon as the ready set doesn't have exactly one item.
Unique only if every item was placed.

**Complexity:** O(total length).

**Pitfalls:** reporting a cycle as unique (the ready set empties early: check that all items were
placed); checking only the first step.
""",
    ],
    "tests": [
        T(1, """
            out = [can_merge([1, 2, 3], [2, 4, 5]), can_merge([1, 6, 4], [4, 1]), can_merge([], []),
                   can_merge([1, 2], [3, 4]), can_merge([1, 2, 3], [3, 2]), can_merge([1, 2, 3], [1, 2, 3])]
            try:
                can_merge([1, 2, 1], [3]); out.append("no error")
            except ValueError:
                out.append("ValueError")
            result = out
        """, [True, False, True, True, False, True, "ValueError"], label="examples; disjoint lists; identical lists; a repeat"),
        TB(1, MERGE_BRUTE, """
            import random
            rng = random.Random(161)
            ok = True
            for _ in range(500):
                a = rng.sample(range(1, 8), rng.randint(0, 5)); b = rng.sample(range(1, 8), rng.randint(0, 5))
                ok = ok and can_merge(a, b) == bool(_orders([a, b]))
            result = ok
        """, True, label="randomized against trying every order"),
        T(1, """
            n = 50_000
            a = list(range(n))
            b = list(range(0, 2 * n, 2))
            c = [n - 1, 0]
            result = [can_merge(a, b), can_merge(a, c)]
        """, [True, False], label="100,000 items", time_limit_ms=3000),
        T(2, """
            result = [merge_all([[1, 2, 3], [2, 4, 5]]), merge_all([[5, 1], [4, 1], [3]]), merge_all([[1, 6, 4], [4, 1]]),
                      merge_all([]), merge_all([[2, 1], [2, 1], [1, 3]])]
        """, [[1, 2, 3, 4, 5], [3, 4, 5, 1], None, [], [2, 1, 3]], label="examples; the same edge in two lists"),
        TB(2, MERGE_BRUTE, """
            import random
            rng = random.Random(162)
            ok = True
            for _ in range(400):
                seqs = _random_seqs(rng)
                orders = _orders(seqs)
                ok = ok and merge_all(seqs) == (min(orders) if orders else None)
            result = ok
        """, True, label="randomized against the smallest of every valid order"),
        T(2, """
            seqs = [[i, i + 1] for i in range(0, 100_000, 2)] + [[i + 1, i + 2] for i in range(0, 99_998, 2)]
            out = merge_all(seqs)
            result = [len(out), out[:3], out[-1], merge_all(seqs + [[99_999, 0]])]
        """, [100000, [0, 1, 2], 99999, None], label="100,000 items in a chain", time_limit_ms=3000),
        T(3, """
            result = [unique_order([[1, 2], [2, 3]]), unique_order([[1, 2], [1, 3]]), unique_order([[1, 2], [2, 1]]),
                      unique_order([[7]]), unique_order([[1, 2, 3], [1, 3]]), unique_order([[1], [2]])]
        """, [[1, 2, 3], None, None, [7], [1, 2, 3], None], label="examples; redundant edges; unrelated items"),
        TB(3, MERGE_BRUTE, """
            import random
            rng = random.Random(163)
            ok = True
            for _ in range(500):
                seqs = _random_seqs(rng)
                if rng.random() < 0.4:
                    perm = rng.sample(range(1, 6), 5)
                    seqs = [perm[i:i + 2] for i in range(4)] + seqs[:1]
                orders = _orders(seqs)
                ok = ok and unique_order(seqs) == (orders[0] if len(orders) == 1 else None)
            result = ok
        """, True, label="randomized against counting every valid order"),
        T(3, """
            seqs = [[i, i + 1] for i in range(99_999)]
            result = [len(unique_order(seqs)), unique_order(seqs + [[0, 50_000]])[-1], unique_order(seqs[1:] + [[5, 0]])]
        """, [100000, 99999, None], label="100,000 items", time_limit_ms=3000),
    ],
}
PROBLEMS = [EXPR, ACTIVE, FOLDERS, BOTTLE, MAHJONG, MERGE]
