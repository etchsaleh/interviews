"""Google L4 style rounds, set B: graphs and trees (multi-part, script tests).

Each round is one medium-to-hard problem in 45 minutes, followed by the follow-ups a Google
interviewer adds: return the actual answer instead of a count, scale it, handle updates.
Tests are snippets (mode "script") that store their answer in `result`.
"""
from problems.multipart import T


# ================================================================ word ladder
LADDER_SOLUTION = '''from collections import defaultdict, deque


def min_steps(start: str, target: str, codes: list[str]) -> int:
    nodes = _graph_nodes(start, target, codes)
    if nodes is None:
        return -1
    return _distances(start, nodes).get(target, -1)


def shortest_path(start: str, target: str, codes: list[str]) -> list[str]:
    nodes = _graph_nodes(start, target, codes)
    if nodes is None:
        return []
    to_target = _distances(target, nodes)
    if start not in to_target:
        return []
    buckets = _buckets(nodes)
    path = [start]
    while path[-1] != target:
        word = path[-1]
        closer = to_target[word] - 1
        path.append(min(nxt for p in _patterns(word) for nxt in buckets[p]
                        if to_target.get(nxt) == closer))
    return path


def count_shortest_paths(start: str, target: str, codes: list[str]) -> int:
    nodes = _graph_nodes(start, target, codes)
    if nodes is None:
        return 0
    dist = _distances(start, nodes)
    if target not in dist:
        return 0
    layers = defaultdict(list)
    for word, d in dist.items():
        layers[d].append(word)
    ways = {start: 1}
    for d in range(dist[target]):
        pattern_ways = defaultdict(int)       # two codes one change apart share exactly one pattern
        for word in layers[d]:
            for p in _patterns(word):
                pattern_ways[p] += ways[word]
        for word in layers[d + 1]:
            ways[word] = sum(pattern_ways[p] for p in _patterns(word) if p in pattern_ways)
    return ways[target]


def _graph_nodes(start: str, target: str, codes: list[str]) -> set[str] | None:
    """The codes a ladder may use (plus the start), or None when no ladder can exist."""
    if len(start) != len(target):
        return None
    nodes = {code for code in codes if len(code) == len(start)}
    if start != target and target not in nodes:
        return None
    return nodes | {start}


def _patterns(word: str) -> list[str]:
    return [f"{word[:i]}*{word[i + 1:]}" for i in range(len(word))]


def _buckets(nodes: set[str]) -> dict[str, list[str]]:
    buckets = defaultdict(list)
    for word in nodes:
        for p in _patterns(word):
            buckets[p].append(word)
    return buckets


def _distances(source: str, nodes: set[str]) -> dict[str, int]:
    """BFS over wildcard buckets; each bucket is expanded once, then dropped."""
    buckets = _buckets(nodes)
    dist = {source: 0}
    queue = deque([source])
    while queue:
        word = queue.popleft()
        for p in _patterns(word):
            for nxt in buckets.pop(p, ()):
                if nxt not in dist:
                    dist[nxt] = dist[word] + 1
                    queue.append(nxt)
    return dist
'''

LADDER_CODES = '["BAT", "BOT", "COT", "COG", "BOG"]'

LADDER = {
    "id": "g-word-ladder",
    "title": "Relabelling Product Codes",
    "difficulty": "Hard",
    "category": "Google L4",
    "tags": ["graphs", "BFS", "shortest paths", "strings", "counting"],
    "entry": "min_steps",
    "mode": "script",
    "target_minutes": 45,
    "timeout": 25,
    "description": """
A warehouse is migrating its shelf labels from old product codes to new ones. The label
printer can only change **one character** of a label per pass, and after every pass the label
must read as a code that exists in the catalogue (otherwise scanners reject the shelf). Given
the current code, the wanted code and the catalogue, plan the passes.

- All codes are strings of uppercase letters and digits. Two codes are **one pass apart** when
  they have the same length and differ in exactly one position.
- `start` does not have to be in the catalogue; `target` does (unless `start == target`).
  Catalogue codes of a different length can never be used; duplicates are allowed.
- Sizes: up to 50,000 codes of length up to 10.

```python
def min_steps(start: str, target: str, codes: list[str]) -> int: ...

min_steps("BAT", "COG", ["BAT", "BOT", "COT", "COG", "BOG"])   # 3: BAT -> BOT -> COT -> COG
min_steps("BAT", "CAT", ["BOT", "COT"])                        # -1: CAT is not in the catalogue
```
""",
    "parts": [
        {
            "title": "Fewest passes",
            "description": """
```python
def min_steps(start: str, target: str, codes: list[str]) -> int: ...
```

- Return the minimum number of passes to turn `start` into `target`.
- Return `0` when `start == target`, and `-1` when it can't be done (including when `target`
  is not in the catalogue or the lengths differ).
- The catalogue can hold 50,000 codes. Comparing every pair of codes is too slow.
""",
        },
        {
            "title": "Print the plan",
            "description": """
```python
def shortest_path(start: str, target: str, codes: list[str]) -> list[str]: ...

shortest_path("BAT", "COG", ["BAT", "BOT", "COT", "COG", "BOG"])
# ["BAT", "BOT", "BOG", "COG"]
```

- Return the codes on one shortest plan, from `start` to `target` inclusive.
- When several plans are shortest, return the **lexicographically smallest list** (compare
  the lists the way Python compares lists of strings: the first position where they differ
  decides). Above, `BAT BOT BOG COG` beats `BAT BOT COT COG` because `"BOG" < "COT"`.
- Return `[start]` when `start == target` and `[]` when there is no plan.
""",
        },
        {
            "title": "How many plans?",
            "description": """
```python
def count_shortest_paths(start: str, target: str, codes: list[str]) -> int: ...

count_shortest_paths("BAT", "COG", ["BAT", "BOT", "COT", "COG", "BOG"])   # 2
```

- Return the number of **distinct shortest plans** (sequences of codes). Duplicate codes in
  the catalogue do not create extra plans.
- Return `1` when `start == target` and `0` when there is no plan.
- The count can be astronomically large (Python ints are fine): listing the plans one by one
  will not finish.
""",
        },
    ],
    "discussion": [
        "Your BFS builds the wildcard buckets on every call. The catalogue changes once a day but queries arrive all day: what would you precompute, and how would you update it when a code is added or retired?",
        "When would a bidirectional BFS help here, and what is the stopping rule that keeps the answer exact?",
        "If the catalogue had 50 million codes, how would you shard the buckets across machines, and what would one BFS layer cost in network round trips?",
        "How would you test the count in part 3 without trusting your own implementation? Which tiny catalogues have counts you can derive by hand?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `collections.deque` gives O(1) `popleft()` for a BFS queue; `list.pop(0)` is O(n).
- `defaultdict(list)` groups codes by a key such as `word[:i] + "*" + word[i + 1:]`.
- `dict.pop(key, ())` removes and returns a bucket, so it is expanded only once.
- `min(...)` over a generator picks the smallest string; lists of strings compare element by element.
- Python ints never overflow, so a path count can grow as large as it needs to.
""",
    "starter": '''def min_steps(start: str, target: str, codes: list[str]) -> int:
    pass
''',
    "solution": LADDER_SOLUTION,
    "editorial": [
        """
**Idea:** codes are nodes and one pass is an edge, so the fewest passes is a BFS. Find
neighbours through wildcard buckets: `B*T` holds every code matching that pattern.

**Steps:** keep codes of the right length plus `start`; reject early when `target` is
missing or lengths differ. Map each of a code's L patterns to the codes that match it. BFS
from `start` with a `deque`; when expanding a code, visit every code in each of its buckets
and then drop the bucket, since all its members are now reached.

**Complexity:** O(n·L²) time and space (n codes, L patterns of length L each).

**Pitfalls:** comparing every pair of codes (O(n²·L), times out at 20,000 codes); forgetting
that `start` may be missing from the catalogue; returning -1 instead of 0 when `start == target`.
""",
        """
**Idea:** a BFS from the **target** gives every code its distance to the target. From
`start`, a step stays on a shortest plan exactly when it lowers that distance by one, so
greedily take the smallest such neighbour.

**Steps:** run the part 1 BFS from `target`. If `start` is unreached, return `[]`. Otherwise
walk from `start`: among the neighbours (via the buckets, kept intact this time) with
distance one less, append the `min`. Stop at `target`.

**Complexity:** O(n·L²) time and space.

**Pitfalls:** greedy from a BFS rooted at `start` (the smallest next code may lead nowhere
near the target); storing a parent per code during BFS, which returns *a* shortest plan but
not the smallest one.
""",
        """
**Idea:** count paths layer by layer. The number of shortest plans to a code is the sum over
its neighbours one layer closer to `start`.

**Steps:** BFS distances from `start`, then group codes into layers. `ways[start] = 1`. For
each layer d, add `ways[code]` into a per-pattern total for each pattern of each code. A code
in layer d+1 gets the sum of the totals of its own patterns: two codes one pass apart share
exactly one pattern, so no edge is counted twice.

**Complexity:** O(n·L²) time and space.

**Pitfalls:** enumerating plans with DFS (exponential: 14-character binary codes already have
14! plans); counting through duplicates in the catalogue; adding contributions from the same
layer.
""",
    ],
    "tests": [
        # ---------------------------------------------------------------- part 1
        T(1, f'result = min_steps("BAT", "COG", {LADDER_CODES})', 3, label="example"),
        T(1, """
            result = [min_steps("BAT", "CAT", ["BOT", "COT"]),
                      min_steps("BAT", "BAT", []),
                      min_steps("BAT", "XYZ", ["XYZ"])]
        """, [-1, 0, -1], label="target missing, start equals target, unreachable"),
        T(1, 'result = min_steps("CAT", "BAG", ["BAT", "BAG"])', 2, label="start not in the catalogue"),
        T(1, """
            result = [min_steps("AB", "ABC", ["ABC"]),
                      min_steps("AB", "CD", ["ABX", "CB", "C", "CD", "CD", "CB"])]
        """, [-1, 2], label="length mismatch; other lengths and duplicates are ignored"),
        T(1, """
            codes = ["A1", "A2", "B2", "B3", "C3"]
            result = [min_steps("A1", "C3", codes), min_steps("C3", "A1", codes)]
        """, [4, 4], label="digits count as characters; passes work both ways"),
        T(1, """
            result = min_steps("A", "Z", ["B", "C", "Z"])
        """, 1, label="single-character codes: every code is one pass from every other"),
        T(1, """
            import random
            rng = random.Random(7)
            letters = "ABCDEFGHIJ"
            codes = sorted({"".join(rng.choice(letters) for _ in range(5)) for _ in range(22_000)})
            result = [len(codes), min_steps(codes[0], codes[-1], codes), min_steps(codes[1], codes[-2], codes)]
        """, [19757, 6, 5], label="20,000 codes: buckets, not a pairwise scan", time_limit_ms=2000),
        # ---------------------------------------------------------------- part 2
        T(2, f'result = shortest_path("BAT", "COG", {LADDER_CODES})', ["BAT", "BOT", "BOG", "COG"],
          label="example: the smaller of two shortest plans"),
        T(2, """
            result = [shortest_path("BAT", "BAT", []), shortest_path("BAT", "XYZ", ["XYZ"]),
                      shortest_path("AB", "ABC", ["ABC"])]
        """, [["BAT"], [], []], label="start equals target; no plan; length mismatch"),
        T(2, """
            result = shortest_path("AA", "BB", ["AB", "BA", "BB"])
        """, ["AA", "AB", "BB"], label="tie decided at the second code"),
        T(2, """
            result = shortest_path("CAT", "DOG", ["COT", "DOT", "DOG", "CAG", "COG", "BAT", "CAT"])
        """, ["CAT", "CAG", "COG", "DOG"], label="smallest first step that still reaches the target"),
        T(2, """
            result = shortest_path("ZZ", "AA", ["ZA", "AZ", "AA", "YZ", "YA"])
        """, ["ZZ", "AZ", "AA"], label="a smaller first step that is not on a shortest plan is skipped"),
        T(2, """
            from itertools import product
            codes = ["".join(p) for p in product("AB", repeat=12)]
            path = shortest_path("A" * 12, "B" * 12, codes)
            result = [len(path), path[1], path[2], path[-2]]
        """, [13, "AAAAAAAAAAAB", "AAAAAAAAAABB", "ABBBBBBBBBBB"], label="4,096 binary codes"),
        # ---------------------------------------------------------------- part 3
        T(3, f'result = count_shortest_paths("BAT", "COG", {LADDER_CODES})', 2, label="example"),
        T(3, """
            result = [count_shortest_paths("BAT", "BAT", []), count_shortest_paths("BAT", "XYZ", ["XYZ"]),
                      count_shortest_paths("AB", "ABC", ["ABC"])]
        """, [1, 0, 0], label="start equals target; no plan; length mismatch"),
        T(3, """
            result = count_shortest_paths("AA", "BB", ["AB", "BA", "BB", "AB", "BB"])
        """, 2, label="duplicate codes do not double the count"),
        T(3, """
            result = count_shortest_paths("A", "Z", ["B", "C", "Z"])
        """, 1, label="a direct pass beats every detour"),
        T(3, """
            result = count_shortest_paths("CAT", "DOG", ["COT", "DOT", "DOG", "CAG", "COG", "BAT", "CAT"])
        """, 3, label="start not in the catalogue path through several layers"),
        T(3, """
            from itertools import product
            codes = ["".join(p) for p in product("AB", repeat=14)]
            result = count_shortest_paths("A" * 14, "B" * 14, codes)
        """, 87178291200, label="16,384 binary codes: 14! plans, count by layers", time_limit_ms=2000),
    ],
}


# ================================================================ org chart
ORG_SOLUTION = '''from collections import defaultdict, deque


def lowest_common_manager(pairs: list[tuple[str, str | None]], a: str, b: str) -> str | None:
    parent, depth = _tree(pairs)
    if a not in depth or b not in depth:
        return None
    while depth[a] > depth[b]:
        a = parent[a]
    while depth[b] > depth[a]:
        b = parent[b]
    while a != b:
        a, b = parent[a], parent[b]
    return a


def reporting_distance(pairs: list[tuple[str, str | None]], a: str, b: str) -> int:
    common = lowest_common_manager(pairs, a, b)
    if common is None:
        return -1
    _, depth = _tree(pairs)
    return depth[a] + depth[b] - 2 * depth[common]


class OrgChart:
    """Binary lifting: up[k][v] is the 2**k-th manager above v (the root is its own manager)."""

    def __init__(self, pairs: list[tuple[str, str | None]]) -> None:
        parent, depth = _tree(pairs)
        self._names = list(depth)                       # BFS order: managers before reports
        self._index = {name: i for i, name in enumerate(self._names)}
        self._depth = [depth[name] for name in self._names]
        first = [self._index[parent[name]] if parent[name] is not None else i
                 for i, name in enumerate(self._names)]
        self._up = [first]
        for _ in range(max(self._depth, default=0).bit_length() - 1):
            prev = self._up[-1]
            self._up.append([prev[j] for j in prev])

    def common_manager(self, a: str, b: str) -> str | None:
        if a not in self._index or b not in self._index:
            return None
        return self._names[self._lca(self._index[a], self._index[b])]

    def distance(self, a: str, b: str) -> int:
        if a not in self._index or b not in self._index:
            return -1
        u, v = self._index[a], self._index[b]
        return self._depth[u] + self._depth[v] - 2 * self._depth[self._lca(u, v)]

    def _lca(self, u: int, v: int) -> int:
        if self._depth[u] < self._depth[v]:
            u, v = v, u
        diff = self._depth[u] - self._depth[v]
        for k, row in enumerate(self._up):
            if diff >> k & 1:
                u = row[u]
        if u == v:
            return u
        for row in reversed(self._up):
            if row[u] != row[v]:
                u, v = row[u], row[v]
        return self._up[0][u]


def _tree(pairs: list[tuple[str, str | None]]) -> tuple[dict, dict]:
    """parent and depth of every employee, found with an iterative BFS from the root."""
    parent = dict(pairs)
    reports = defaultdict(list)
    for employee, manager in pairs:
        reports[manager].append(employee)
    depth = {}
    queue = deque((root, 0) for root in reports[None])
    while queue:
        name, d = queue.popleft()
        depth[name] = d
        queue.extend((child, d + 1) for child in reports[name])
    return parent, depth
'''

ORG_PAIRS = ('[("ceo", None), ("cto", "ceo"), ("cfo", "ceo"), ("eng1", "cto"), ("eng2", "cto"), '
             '("intern", "eng1"), ("acct", "cfo")]')

ORG_Y_TREE = """
            import random
            n = 30_000
            pairs = [("root", None)]
            for side in "LR":
                pairs += [(f"{side}1", "root")] + [(f"{side}{i}", f"{side}{i - 1}") for i in range(2, n + 1)]
            rng = random.Random(3)
            queries = [(f"L{rng.randint(n - 500, n)}", f"R{rng.randint(n - 500, n)}") for _ in range(20_000)]
            queries += [(f"L{rng.randint(1, n)}", f"L{rng.randint(1, n)}") for _ in range(2_000)]
"""

ORG = {
    "id": "g-org-chart",
    "title": "Who Do We Both Report To?",
    "difficulty": "Hard",
    "category": "Google L4",
    "tags": ["trees", "lowest common ancestor", "binary lifting", "BFS"],
    "entry": "lowest_common_manager",
    "mode": "script",
    "target_minutes": 45,
    "timeout": 25,
    "description": """
An HR tool needs to route approval requests. When two employees disagree, the request goes to
the most junior person who manages both of them. The org chart is a list of
`(employee, manager)` pairs.

- Every employee appears exactly once as the first element. Exactly one employee (the CEO)
  has manager `None`; every other manager is also an employee. The pairs form a tree and can
  come in any order.
- "Manages" includes yourself: an employee counts as their own manager here, so if `a`
  manages `b` (directly or indirectly) the answer for `(a, b)` is `a`.
- Sizes: up to 100,000 employees; a chart can be a single chain 100,000 levels deep, so don't
  rely on recursion.

```python
pairs = [("ceo", None), ("cto", "ceo"), ("cfo", "ceo"), ("eng1", "cto"),
         ("eng2", "cto"), ("intern", "eng1"), ("acct", "cfo")]
lowest_common_manager(pairs, "intern", "eng2")   # "cto"
lowest_common_manager(pairs, "intern", "acct")   # "ceo"
```
""",
    "parts": [
        {
            "title": "Lowest common manager",
            "description": """
```python
def lowest_common_manager(pairs: list[tuple[str, str | None]], a: str, b: str) -> str | None: ...
```

- Return the deepest employee that manages both `a` and `b` (each employee manages
  themselves).
- `lowest_common_manager(pairs, "eng1", "intern")` is `"eng1"`; for `a == b` the answer is `a`.
- Return `None` if `a` or `b` is not in the chart.
""",
        },
        {
            "title": "Reporting distance",
            "description": """
```python
def reporting_distance(pairs: list[tuple[str, str | None]], a: str, b: str) -> int: ...

reporting_distance(pairs, "intern", "eng2")   # 3: intern -> eng1 -> cto -> eng2
reporting_distance(pairs, "intern", "acct")   # 5
```

- Return the number of manager links on the path between `a` and `b` in the chart (each
  link joins an employee and their direct manager).
- `0` when `a == b`; `-1` if either is not in the chart.
""",
        },
        {
            "title": "Many queries",
            "description": """
```python
class OrgChart:
    def __init__(self, pairs: list[tuple[str, str | None]]) -> None: ...
    def common_manager(self, a: str, b: str) -> str | None: ...
    def distance(self, a: str, b: str) -> int: ...
```

- Same rules as parts 1 and 2, but the chart is loaded once and then answers many queries.
- The tests load a chart of 60,000 employees shaped like a `Y` (two chains of 30,000 under the
  CEO) and ask 22,000 queries, most between the bottoms of the two chains. Walking up the
  chain for each query is too slow: aim for O(n log n) setup and O(log n) per query.
""",
        },
    ],
    "discussion": [
        "Binary lifting costs O(n log n) memory. When would you pick an Euler tour with a sparse table (O(1) per query) or Tarjan's offline algorithm instead?",
        "People change teams every day. How would you keep the structure fresh without rebuilding it for every move, and what would you accept as stale?",
        "The real org chart sometimes has bad data: a cycle, two CEOs, a manager missing from the list. Where would you validate, and what would you return?",
        "How would you test the many-queries version against the simple one, cheaply and reproducibly?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- Python's default recursion limit is about 1,000 frames; a 100,000-deep chain needs an
  iterative BFS/DFS (or `sys.setrecursionlimit` plus a bigger thread stack, which is fragile).
- `collections.deque` for the BFS queue; `defaultdict(list)` for each manager's reports.
- `dict(pairs)` turns `(employee, manager)` pairs straight into a parent map.
- `int.bit_length()` gives the number of lifting levels; `diff >> k & 1` tests bit k.
- Store parents as lists of ints (indexes) rather than dicts of names for faster lifting.
""",
    "starter": '''def lowest_common_manager(pairs: list[tuple[str, str | None]], a: str, b: str) -> str | None:
    pass
''',
    "solution": ORG_SOLUTION,
    "editorial": [
        """
**Idea:** compute every employee's depth, then lift the deeper of the two until both are at
the same depth, and lift both together until they meet.

**Steps:** `parent = dict(pairs)`. Build each manager's list of reports and BFS from the
root with a `deque` to get depths (iteratively, so a 100,000-deep chain is fine). If either
name is unknown, return `None`. Equalise depths by walking up the deeper one, then step both
up until they are the same person.

**Complexity:** O(n) time and space per call.

**Pitfalls:** recursive DFS (`RecursionError` on a deep chain); collecting the ancestors of
`a` in a list and testing `in` for every ancestor of `b`, which is O(n²); forgetting that a
manager of the other employee is the answer itself.
""",
        """
**Idea:** the path between two employees goes up to their lowest common manager and down
again, so its length comes from depths alone.

**Steps:** find the common manager `m` as in part 1. Return `depth[a] + depth[b] - 2 *
depth[m]`, or `-1` when either name is unknown.

**Complexity:** O(n) time and space per call.

**Pitfalls:** counting people instead of links (off by one); returning the depth difference,
which is only right when one manages the other; a BFS over an undirected copy of the chart
for every query, which works but rebuilds a graph each time.
""",
        """
**Idea:** binary lifting. Precompute `up[k][v]`, the manager 2^k levels above `v`; then any
climb of `d` levels takes one jump per set bit of `d`.

**Steps:** number employees in BFS order. `up[0]` is the direct manager (the root points at
itself); `up[k][v] = up[k-1][up[k-1][v]]`. To query, lift the deeper node by the depth
difference bit by bit; if they meet, done. Otherwise, from the highest level down, jump both
whenever their ancestors differ; the answer is then the parent.

**Complexity:** O(n log n) setup time and space, O(log n) per query.

**Pitfalls:** too few levels (use the max depth's `bit_length`); jumping when ancestors are
equal (you overshoot the answer); per-query walking up a 30,000-deep chain, which times out.
""",
    ],
    "tests": [
        # ---------------------------------------------------------------- part 1
        T(1, f"""
            pairs = {ORG_PAIRS}
            result = [lowest_common_manager(pairs, "intern", "eng2"), lowest_common_manager(pairs, "intern", "acct"),
                      lowest_common_manager(pairs, "acct", "cfo")]
        """, ["cto", "ceo", "cfo"], label="example"),
        T(1, f"""
            pairs = {ORG_PAIRS}
            result = [lowest_common_manager(pairs, "eng1", "intern"), lowest_common_manager(pairs, "intern", "eng1"),
                      lowest_common_manager(pairs, "eng2", "eng2"), lowest_common_manager(pairs, "ceo", "acct")]
        """, ["eng1", "eng1", "eng2", "ceo"], label="one manages the other; same person; the CEO"),
        T(1, f"""
            pairs = {ORG_PAIRS}
            result = [lowest_common_manager(pairs, "intern", "ghost"), lowest_common_manager(pairs, "ghost", "ghost"),
                      lowest_common_manager(pairs, "acct", "acct")]
        """, [None, None, "acct"], label="unknown employee"),
        T(1, """
            result = lowest_common_manager([("solo", None)], "solo", "solo")
        """, "solo", label="a one-person company"),
        T(1, """
            pairs = [("d", "b"), ("e", "b"), ("b", "a"), ("c", "a"), ("a", None), ("f", "c")]
            result = [lowest_common_manager(pairs, "d", "e"), lowest_common_manager(pairs, "e", "f")]
        """, ["b", "a"], label="pairs in any order"),
        T(1, """
            n = 100_000
            pairs = [("e0", None)] + [(f"e{i}", f"e{i - 1}") for i in range(1, n)]
            result = [lowest_common_manager(pairs, "e99999", "e50000"), lowest_common_manager(pairs, "e99999", "e99998")]
        """, ["e50000", "e99998"], label="a 100,000-level chain: no recursion"),
        # ---------------------------------------------------------------- part 2
        T(2, f"""
            pairs = {ORG_PAIRS}
            result = [reporting_distance(pairs, "intern", "eng2"), reporting_distance(pairs, "intern", "acct"),
                      reporting_distance(pairs, "eng2", "intern")]
        """, [3, 5, 3], label="example, both directions"),
        T(2, f"""
            pairs = {ORG_PAIRS}
            result = [reporting_distance(pairs, "eng1", "intern"), reporting_distance(pairs, "ceo", "intern"),
                      reporting_distance(pairs, "acct", "acct")]
        """, [1, 3, 0], label="direct report; CEO to the bottom; same person"),
        T(2, f"""
            pairs = {ORG_PAIRS}
            result = [reporting_distance(pairs, "ghost", "ceo"), reporting_distance(pairs, "ceo", "ghost")]
        """, [-1, -1], label="unknown employee"),
        T(2, """
            result = reporting_distance([("solo", None)], "solo", "solo")
        """, 0, label="a one-person company"),
        T(2, """
            n = 100_000
            pairs = [("e0", None)] + [(f"e{i}", f"e{i - 1}") for i in range(1, n)]
            result = reporting_distance(pairs, "e3", "e99999")
        """, 99996, label="a 100,000-level chain"),
        # ---------------------------------------------------------------- part 3
        T(3, f"""
            chart = OrgChart({ORG_PAIRS})
            result = [chart.common_manager("intern", "eng2"), chart.common_manager("intern", "acct"),
                      chart.common_manager("eng1", "intern"), chart.common_manager("cfo", "cfo"),
                      chart.common_manager("ghost", "ceo")]
        """, ["cto", "ceo", "eng1", "cfo", None], label="common_manager matches part 1"),
        T(3, f"""
            chart = OrgChart({ORG_PAIRS})
            result = [chart.distance("intern", "eng2"), chart.distance("intern", "acct"),
                      chart.distance("ceo", "intern"), chart.distance("acct", "acct"), chart.distance("x", "acct")]
        """, [3, 5, 3, 0, -1], label="distance matches part 2"),
        T(3, """
            chart = OrgChart([("solo", None)])
            result = [chart.common_manager("solo", "solo"), chart.distance("solo", "solo")]
        """, ["solo", 0], label="a one-person company"),
        T(3, """
            import random
            from itertools import product
            rng = random.Random(11)
            names = [f"p{i}" for i in range(300)]
            pairs = [(names[0], None)] + [(names[i], names[rng.randrange(i)]) for i in range(1, 300)]
            rng.shuffle(pairs)
            chart = OrgChart(pairs)
            sample = rng.sample(names, 25)
            result = all(chart.common_manager(a, b) == lowest_common_manager(pairs, a, b)
                         and chart.distance(a, b) == reporting_distance(pairs, a, b)
                         for a, b in product(sample, repeat=2))
        """, True, label="random 300-person chart agrees with the simple version"),
        T(3, """
            n = 1 << 12
            pairs = [("e0", None)] + [(f"e{i}", f"e{i - 1}") for i in range(1, n)]
            chart = OrgChart(pairs)
            result = [chart.common_manager(f"e{n - 1}", "e1"), chart.distance(f"e{n - 1}", "e0"),
                      chart.common_manager("e2048", "e2047")]
        """, ["e1", 4095, "e2047"], label="chain whose depth is exactly a power of two minus one"),
        T(3, ORG_Y_TREE + """
            chart = OrgChart(pairs)
            managers = [chart.common_manager(a, b) for a, b in queries]
            result = [managers[:20_000].count("root"), sum(chart.distance(a, b) for a, b in queries[:20_000]),
                      sum(chart.distance(a, b) for a, b in queries[20_000:])]
        """, [20000, 1189993734, 20018718], label="60,000 employees, 22,000 queries: O(log n) each", time_limit_ms=2000),
    ],
}


# ================================================================ alien order
ALIEN_SOLUTION = '''import heapq


def letter_order(words: list[str]) -> str:
    order, _ = _topological_order(words)
    return "".join(order)


def is_unique_order(words: list[str]) -> bool:
    return _topological_order(words)[1]


def possible_first_letters(words: list[str]) -> list[str]:
    order, _ = _topological_order(words)
    if not order:                                 # invalid, or no letters at all
        return []
    graph = _constraints(words)
    has_earlier = {letter for after in graph.values() for letter in after}
    return sorted(graph.keys() - has_earlier)


def _constraints(words: list[str]) -> dict[str, set[str]] | None:
    """letter -> letters that must come after it, or None if the catalogue is not sorted."""
    graph = {letter: set() for word in words for letter in word}
    for first, second in zip(words, words[1:]):
        for x, y in zip(first, second):
            if x != y:
                graph[x].add(y)
                break
        else:
            if len(first) > len(second):          # a word before its own prefix
                return None
    return graph


def _topological_order(words: list[str]) -> tuple[list[str], bool]:
    """Kahn's algorithm, smallest free letter first. ([], False) when no order exists."""
    graph = _constraints(words)
    if graph is None:
        return [], False
    indegree = dict.fromkeys(graph, 0)
    for after in graph.values():
        for letter in after:
            indegree[letter] += 1
    ready = [letter for letter, d in indegree.items() if d == 0]
    heapq.heapify(ready)
    order, unique = [], True
    while ready:
        unique = unique and len(ready) == 1
        letter = heapq.heappop(ready)
        order.append(letter)
        for nxt in graph[letter]:
            indegree[nxt] -= 1
            if indegree[nxt] == 0:
                heapq.heappush(ready, nxt)
    if len(order) < len(graph):                   # a cycle
        return [], False
    return order, unique
'''

ALIEN_SCALE = """
            import random
            rng = random.Random(5)
            alphabet = list("abcdefghijklmnopqrstuvwxyz")
            rng.shuffle(alphabet)
            rank = {c: i for i, c in enumerate(alphabet)}
            words = ["".join(rng.choice(alphabet) for _ in range(rng.randint(1, 8))) for _ in range(60_000)]
            words.sort(key=lambda w: [rank[c] for c in w])
"""

ALIEN_EXAMPLE = '["wrt", "wrf", "er", "ett", "rftt"]'

ALIEN = {
    "id": "g-alien-order",
    "title": "The Catalogue's Secret Alphabet",
    "difficulty": "Hard",
    "category": "Google L4",
    "tags": ["graphs", "topological sort", "heaps", "strings"],
    "entry": "letter_order",
    "mode": "script",
    "target_minutes": 45,
    "timeout": 25,
    "description": """
A partner sends you their product catalogue: a list of product names, already sorted by
their system. Their system sorts with its **own alphabet**: the same lowercase letters, in an
order nobody documented. You need that order to merge their catalogue with yours.

- Names are sorted lexicographically under the unknown alphabet: compare at the first position
  where two names differ; if one name is a prefix of the other, the shorter comes first.
- Only the letters that appear in some name matter. Equal names may appear next to each other.
- Sizes: up to 60,000 names of up to 10 letters.

```python
letter_order(["wrt", "wrf", "er", "ett", "rftt"])   # "wertf"
letter_order(["z", "x", "z"])                       # "": z before x before z is impossible
```
""",
    "parts": [
        {
            "title": "Recover an alphabet",
            "description": """
```python
def letter_order(words: list[str]) -> str: ...
```

- Return a string with every letter that appears in `words` exactly once, in an order
  consistent with the catalogue.
- When several letters could come next, take the **smallest in normal a-z order**, so the
  answer is unique: `letter_order(["ab", "abc"])` is `"abc"`.
- Return `""` when no alphabet fits: a cycle, or a name listed before its own prefix
  (`["abc", "ab"]`). An empty catalogue gives `""`.
""",
        },
        {
            "title": "Is it the only one?",
            "description": """
```python
def is_unique_order(words: list[str]) -> bool: ...

is_unique_order(["wrt", "wrf", "er", "ett", "rftt"])   # True
is_unique_order(["ca", "cb", "ba"])                    # False: "a" and "c" could go either way
```

- Return `True` when exactly one ordering of the letters that appear is consistent with the
  catalogue.
- A catalogue with no letters (`[]` or only empty names) has exactly one ordering, the empty
  one: `True`. An invalid catalogue has none: `False`.
""",
        },
        {
            "title": "Who could be first?",
            "description": """
```python
def possible_first_letters(words: list[str]) -> list[str]: ...

possible_first_letters(["ca", "cb", "ba"])   # ["a", "c"]
```

- Return, sorted a-z, every letter that comes first in **at least one** consistent ordering.
- Return `[]` for an invalid catalogue or one with no letters.
""",
        },
    ],
    "discussion": [
        "Why is it enough to compare neighbouring names only, and not every pair? What would comparing every pair cost at 60,000 names?",
        "Your output is one valid alphabet. How would you report the uncertainty to the merge job, for example which pairs of letters are still undetermined?",
        "The partner's catalogue arrives in daily chunks, each sorted. How would you add constraints incrementally and detect a contradiction as soon as it appears?",
        "Which hand-made catalogues would you test first, and how would you generate random valid ones to cross-check against?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `zip(words, words[1:])` walks neighbouring pairs; `zip(a, b)` stops at the shorter string.
- A `for ... else` runs the `else` only when the loop did not `break`: handy for "no difference found".
- `heapq` is a min-heap only, which is exactly "smallest free letter next"; `heapify` a list first.
- `dict.fromkeys(letters, 0)` starts every in-degree at zero; set differences (`a - b`) find letters with no predecessor.
""",
    "starter": '''def letter_order(words: list[str]) -> str:
    pass
''',
    "solution": ALIEN_SOLUTION,
    "editorial": [
        """
**Idea:** each pair of neighbouring names gives at most one fact: at their first differing
position, the upper letter comes before the lower one. Collect the facts as edges and
topologically sort them.

**Steps:** make a node for every letter. For each neighbouring pair, find the first
differing position and add an edge; if there is none and the first name is longer, return
`""`. Run Kahn's algorithm with a min-heap of letters whose in-degree is 0. If fewer letters
come out than went in, there is a cycle: return `""`.

**Complexity:** O(C + U log U) time for C total characters and U distinct letters; O(C)
space.

**Pitfalls:** comparing every pair of names (O(n²·L)); adding edges from later positions
after the first difference; missing letters that have no edges.
""",
        """
**Idea:** a topological order is unique exactly when, at every step of Kahn's algorithm,
only one letter is free.

**Steps:** reuse the part 1 sort and record whether the heap ever held two or more letters
when you popped. Invalid input (prefix violation or cycle) is `False`; no letters at all is
`True`.

**Complexity:** O(C + U log U) time, O(C) space.

**Pitfalls:** checking only the first step; treating an empty catalogue as invalid;
testing "every adjacent pair of the answer has an edge" without the cycle check first.
""",
        """
**Idea:** in an acyclic set of constraints, a letter can come first exactly when nothing has
to come before it, that is when its in-degree is 0.

**Steps:** build the constraints as in part 1. If the catalogue is invalid (prefix violation
or a cycle), return `[]`. Otherwise collect every letter that never appears as the target of
an edge and return them sorted.

**Complexity:** O(C + U log U) time, O(C) space.

**Pitfalls:** forgetting the cycle check (letters outside a cycle can have in-degree 0 even
though no order exists); returning only the heap's first pick.
""",
    ],
    "tests": [
        # ---------------------------------------------------------------- part 1
        T(1, f"result = letter_order({ALIEN_EXAMPLE})", "wertf", label="example"),
        T(1, """
            result = [letter_order(["z", "x"]), letter_order(["z", "x", "z"]), letter_order(["abc", "ab"])]
        """, ["zx", "", ""], label="two letters; a cycle; a name before its own prefix"),
        T(1, """
            result = [letter_order([]), letter_order(["a", "a"]), letter_order([""]), letter_order(["ab", "abc"])]
        """, ["", "a", "", "abc"], label="empty catalogue, duplicates, empty name, no constraints"),
        T(1, """
            result = letter_order(["ba", "bc", "ac", "cab"])
        """, "bac", label="constraints from several pairs"),
        T(1, """
            result = [letter_order(["ab", "ad", "cb"]), letter_order(["xa", "xa", "xb", "y"])]
        """, ["abcd", "abxy"], label="ties broken a-z"),
        T(1, """
            result = letter_order(["ab", "ba", "ab"])
        """, "", label="a cycle hidden behind a repeat"),
        T(1, ALIEN_SCALE + """
            result = [letter_order(words) == "".join(alphabet), len(words)]
        """, [True, 60_000], label="60,000 names: neighbouring pairs only", time_limit_ms=2000),
        # ---------------------------------------------------------------- part 2
        T(2, f"""
            result = [is_unique_order({ALIEN_EXAMPLE}), is_unique_order(["ca", "cb", "ba"])]
        """, [True, False], label="example"),
        T(2, """
            result = [is_unique_order([]), is_unique_order([""]), is_unique_order(["a"]), is_unique_order(["aaa", "aa"])]
        """, [True, True, True, False], label="no letters; one letter; invalid prefix"),
        T(2, """
            result = [is_unique_order(["z", "x", "z"]), is_unique_order(["ab", "abc"])]
        """, [False, False], label="a cycle; letters with no constraints"),
        T(2, """
            result = [is_unique_order(["a", "b", "c"]), is_unique_order(["a", "c", "cb"])]
        """, [True, False], label="a chain; a letter left undetermined"),
        T(2, """
            result = is_unique_order(["b", "a", "ad", "c"])
        """, False, label="free at a later step, not the first"),
        T(2, ALIEN_SCALE + """
            result = is_unique_order(words)
        """, True, label="60,000 names", time_limit_ms=2000),
        # ---------------------------------------------------------------- part 3
        T(3, f"""
            result = [possible_first_letters(["ca", "cb", "ba"]), possible_first_letters({ALIEN_EXAMPLE})]
        """, [["a", "c"], ["w"]], label="example"),
        T(3, """
            result = [possible_first_letters([]), possible_first_letters(["abc", "ab"]),
                      possible_first_letters(["z", "x", "z"])]
        """, [[], [], []], label="no letters; prefix violation; cycle"),
        T(3, """
            result = possible_first_letters(["ab", "abc"])
        """, ["a", "b", "c"], label="no constraints: anything can be first"),
        T(3, """
            result = possible_first_letters(["q", "xa", "xb", "xa"])
        """, [], label="a cycle elsewhere still means no valid order"),
        T(3, """
            result = possible_first_letters(["d", "e", "ba", "bc"])
        """, ["a", "d"], label="sorted a-z; a letter with a predecessor is excluded"),
        T(3, ALIEN_SCALE + """
            result = possible_first_letters(words) == [alphabet[0]]
        """, True, label="60,000 names", time_limit_ms=2000),
    ],
}


# ================================================================ islands online
ISLANDS_SOLUTION = '''from collections import deque

Cell = tuple[int, int]


class _DisjointSets:
    """Union-find over cells with path halving and union by size."""

    def __init__(self) -> None:
        self.parent: dict[Cell, Cell] = {}
        self.size: dict[Cell, int] = {}

    def add(self, cell: Cell) -> None:
        self.parent[cell] = cell
        self.size[cell] = 1

    def find(self, cell: Cell) -> Cell:
        parent = self.parent
        while parent[cell] != cell:
            parent[cell] = parent[parent[cell]]
            cell = parent[cell]
        return cell

    def union(self, a: Cell, b: Cell) -> Cell | None:
        """Merge the sets of a and b; return the new root, or None if they were already joined."""
        a, b = self.find(a), self.find(b)
        if a == b:
            return None
        if self.size[a] < self.size[b]:
            a, b = b, a
        self.parent[b] = a
        self.size[a] += self.size.pop(b)
        return a


def islands_after_each(rows: int, cols: int, positions: list[Cell]) -> list[int]:
    return [count for count, _ in _grow(rows, cols, positions)]


def islands_and_largest(rows: int, cols: int, positions: list[Cell]) -> list[tuple[int, int]]:
    return list(_grow(rows, cols, positions))


def process_events(rows: int, cols: int, events: list[tuple[str, int, int]]) -> list[int]:
    land = _DisjointSets()
    count, out = 0, []
    for op, r, c in events:
        if op not in ("add", "sink"):
            raise ValueError(f"unknown event {op!r}")
        cell = (r, c)
        inside = 0 <= r < rows and 0 <= c < cols
        if inside and op == "add" and cell not in land.parent:
            count += _add_land(land, cell)
        elif op == "sink" and cell in land.parent:
            count += _sink(land, cell)
        out.append(count)
    return out


def _neighbours(cell: Cell) -> list[Cell]:
    r, c = cell
    return [(r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)]


def _add_land(land: _DisjointSets, cell: Cell) -> int:
    """Add one land cell; return the change in the number of islands."""
    land.add(cell)
    merges = sum(1 for nb in _neighbours(cell) if nb in land.parent and land.union(cell, nb))
    return 1 - merges


def _grow(rows: int, cols: int, positions: list[Cell]):
    land = _DisjointSets()
    count = largest = 0
    for r, c in positions:
        cell = (r, c)
        if 0 <= r < rows and 0 <= c < cols and cell not in land.parent:
            count += _add_land(land, cell)
            largest = max(largest, land.size[land.find(cell)])
        yield count, largest


def _sink(land: _DisjointSets, cell: Cell) -> int:
    """Remove one land cell and rebuild only its island: O(size of that island)."""
    del land.size[land.find(cell)]
    island = _flood(land.parent, cell)
    for member in island:
        del land.parent[member]
    island.discard(cell)
    pieces = 0
    while island:
        root = island.pop()
        piece = _flood(island, root)
        island -= piece
        for member in piece:
            land.parent[member] = root
        land.size[root] = len(piece)
        pieces += 1
    return pieces - 1


def _flood(cells, start: Cell) -> set[Cell]:
    """Every cell of `cells` 4-connected to `start` (start included)."""
    seen = {start}
    queue = deque([start])
    while queue:
        for nb in _neighbours(queue.popleft()):
            if nb in cells and nb not in seen:
                seen.add(nb)
                queue.append(nb)
    return seen
'''

ISLANDS_SCALE = """
            import random
            rng = random.Random(9)
            n = 300
            cells = [(r, c) for r in range(n) for c in range(n)]
            rng.shuffle(cells)
"""

EVENTS_SCALE = """
            import random
            rng = random.Random(21)
            n = 250
            events = [("add" if rng.random() < 0.45 else "sink", rng.randrange(n), rng.randrange(n)) for _ in range(60_000)]
"""

ISLANDS_EXAMPLE = "[(0, 0), (0, 1), (1, 2), (2, 1), (1, 1)]"

ISLANDS = {
    "id": "g-islands-online",
    "title": "Islands on a Live Map",
    "difficulty": "Hard",
    "category": "Google L4",
    "tags": ["union-find", "grids", "graphs", "online algorithms"],
    "entry": "islands_after_each",
    "mode": "script",
    "target_minutes": 45,
    "timeout": 25,
    "description": """
A mapping team rebuilds a coastline from survey flights. The map is a `rows x cols` grid that
starts as all water; each survey report turns one cell into land. After every report the
dashboard shows how many separate islands the map has.

- Cells are `(row, col)`. Land cells that share an edge (up, down, left, right; not
  diagonals) belong to the same island.
- A report for a cell that is already land changes nothing. A report outside the grid is
  ignored. Either way, the dashboard still shows a value for that report.
- Sizes: grids up to 300 x 300 (90,000 cells) and up to 90,000 reports. Recounting the islands
  after every report is too slow.

```python
islands_after_each(3, 3, [(0, 0), (0, 1), (1, 2), (2, 1), (1, 1)])   # [1, 1, 2, 3, 1]
```

The last report joins the three islands through the centre.
""",
    "parts": [
        {
            "title": "Island count after each report",
            "description": """
```python
def islands_after_each(rows: int, cols: int, positions: list[tuple[int, int]]) -> list[int]: ...
```

- Return a list with one entry per report: the number of islands after it.
- An empty list of reports gives `[]`.
""",
        },
        {
            "title": "Largest island too",
            "description": """
```python
def islands_and_largest(rows: int, cols: int, positions: list[tuple[int, int]]) -> list[tuple[int, int]]: ...

islands_and_largest(3, 3, [(0, 0), (0, 1), (1, 2), (2, 1), (1, 1)])
# [(1, 1), (1, 2), (2, 2), (3, 2), (1, 5)]
```

- After each report, return `(number of islands, size of the largest island in cells)`.
- The size is `0` while the map has no land (only possible after ignored reports).
""",
        },
        {
            "title": "Land can sink",
            "description": """
```python
def process_events(rows: int, cols: int, events: list[tuple[str, int, int]]) -> list[int]: ...

process_events(3, 3, [("add", 0, 1), ("add", 1, 0), ("add", 1, 1), ("add", 1, 2),
                      ("add", 2, 1), ("sink", 1, 1), ("add", 1, 1)])
# [1, 2, 1, 1, 1, 4, 1]
```

- Events are `("add", row, col)` or `("sink", row, col)`. Sinking turns a land cell back into
  water (which can split an island into up to four); a sunk cell can be added again later.
- Sinking water, adding land, or anything outside the grid changes nothing. Any other
  event type raises `ValueError`.
- Return the number of islands after each event.
- Union-find cannot split a set. It is acceptable to rebuild just the affected island on a
  sink, provided adds stay near O(1): state the bound you get. The tests use 60,000 events on
  a 250 x 250 map that is roughly 45% land, so islands stay small but recounting the whole
  map per event is too slow.
""",
        },
    ],
    "discussion": [
        "Rebuilding the island on every sink costs the island's size. What input makes that quadratic, and what would you do if the interviewer said all events are known in advance (process them in reverse, or offline dynamic connectivity)?",
        "The map is the whole planet at 10 m resolution and does not fit on one machine. How would you split it into tiles and still count islands that cross tile borders?",
        "Why do you need both path compression and union by size for near-constant time? What goes wrong with only one?",
        "How would you test the streaming version against a simple recount, and which small grids catch the splitting bugs?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- A dict keyed by `(row, col)` tuples is a sparse union-find: no index arithmetic and no
  pre-sized arrays. `cell in parent` doubles as "is this land?".
- Write `find` as a loop with path halving (`parent[x] = parent[parent[x]]`); recursion can
  hit the ~1,000-frame limit on long chains.
- A generator (`yield count, largest`) lets two parts share one loop.
- `collections.deque` for flood fills; sets support `-=` to remove a whole piece at once.
""",
    "starter": '''def islands_after_each(rows: int, cols: int, positions: list[tuple[int, int]]) -> list[int]:
    pass
''',
    "solution": ISLANDS_SOLUTION,
    "editorial": [
        """
**Idea:** each report adds one land cell and can only merge islands, so keep the islands in
a union-find and update the count as you go.

**Steps:** skip cells outside the grid or already land. Otherwise make the cell its own set
and add 1 to the count. For each of its four neighbours that is land, `union` the two sets;
every union that actually merges two different sets subtracts 1. Append the count after every
report.

**Complexity:** O(k·α(k)) time for k reports (near O(1) each) with path compression and
union by size, O(k) space.

**Pitfalls:** recounting with a flood fill after every report (O(k·R·C), times out on
300 x 300); counting a duplicate report as a new island; subtracting for two neighbours that
were already in the same island.
""",
        """
**Idea:** with union by size, the root of every set already knows its island's size, and
sizes only grow, so the largest island is a running maximum.

**Steps:** after adding a cell and doing its unions, read `size[find(cell)]` and update
`largest = max(largest, ...)`. Report `(count, largest)` for every report, including ignored
ones (where both values stay the same).

**Complexity:** O(k·α(k)) time, O(k) space.

**Pitfalls:** scanning all roots for the maximum after each report (O(k) each); reading the
size from the cell instead of its root; starting `largest` at 1 instead of 0.
""",
        """
**Idea:** union-find cannot split, so handle a sink by rebuilding only the island that lost
the cell. Adds stay on the fast path.

**Steps:** on `sink` of a land cell, drop its root's size, flood-fill its island from the
cell and remove those cells from the union-find. Then flood-fill the remaining cells of that
island into pieces; each piece gets a fresh root and size. The count changes by
`pieces - 1` (an isolated cell gives -1).

**Complexity:** adds O(α(k)); a sink O(S) for an island of S cells, so O(k·S) worst case.

**Pitfalls:** deleting only the cell while others still point at it as parent; forgetting
re-adds after a sink; recounting the whole map per event (O(k·R·C)).
""",
    ],
    "tests": [
        # ---------------------------------------------------------------- part 1
        T(1, f"result = islands_after_each(3, 3, {ISLANDS_EXAMPLE})", [1, 1, 2, 3, 1], label="example"),
        T(1, "result = islands_after_each(3, 3, [])", [], label="no reports"),
        T(1, """
            result = islands_after_each(2, 2, [(0, 0), (0, 0), (1, 1), (1, 1)])
        """, [1, 1, 2, 2], label="duplicate reports; diagonals do not connect"),
        T(1, """
            result = islands_after_each(2, 3, [(0, 0), (-1, 0), (0, 3), (2, 0), (1, 2), (0, 2)])
        """, [1, 1, 1, 1, 2, 2], label="reports outside the grid are ignored"),
        T(1, """
            result = islands_after_each(1, 1, [(0, 0), (0, 0)])
        """, [1, 1], label="a 1 x 1 map"),
        T(1, """
            result = islands_after_each(1, 7, [(0, 0), (0, 2), (0, 4), (0, 6), (0, 1), (0, 5), (0, 3)])
        """, [1, 2, 3, 4, 3, 2, 1], label="one row, joined bit by bit"),
        T(1, ISLANDS_SCALE + """
            out = islands_after_each(n, n, cells)
            result = [len(out), max(out), out[-1], sum(out)]
        """, [90000, 11689, 1, 440095239], label="90,000 reports: union-find, not a recount", time_limit_ms=2000),
        # ---------------------------------------------------------------- part 2
        T(2, f"result = islands_and_largest(3, 3, {ISLANDS_EXAMPLE})",
          [[1, 1], [1, 2], [2, 2], [3, 2], [1, 5]], label="example"),
        T(2, """
            result = [islands_and_largest(2, 2, []), islands_and_largest(2, 2, [(5, 5), (0, 0), (0, 0)])]
        """, [[], [[0, 0], [1, 1], [1, 1]]], label="no reports; no land yet; a duplicate"),
        T(2, """
            result = islands_and_largest(3, 4, [(0, 0), (0, 1), (2, 3), (2, 2), (2, 1), (1, 1)])
        """, [[1, 1], [1, 2], [2, 2], [2, 2], [2, 3], [1, 6]], label="tie on the largest size, then a merge"),
        T(2, """
            result = islands_and_largest(3, 3, [(0, 0), (2, 2), (0, 2), (2, 0), (1, 1)])
        """, [[1, 1], [2, 1], [3, 1], [4, 1], [5, 1]], label="corners and centre never touch"),
        T(2, ISLANDS_SCALE + """
            out = islands_and_largest(n, n, cells)
            result = [max(c for c, _ in out), out[-1], sum(s for _, s in out)]
        """, [11689, [1, 90000], 2591802707], label="90,000 reports with sizes", time_limit_ms=2000),
        # ---------------------------------------------------------------- part 3
        T(3, """
            result = process_events(3, 3, [("add", 0, 1), ("add", 1, 0), ("add", 1, 1), ("add", 1, 2),
                                           ("add", 2, 1), ("sink", 1, 1), ("add", 1, 1)])
        """, [1, 2, 1, 1, 1, 4, 1], label="example: sinking the centre splits a plus into four"),
        T(3, """
            row = [("add", 0, c) for c in range(5)]
            result = process_events(1, 5, row + [("sink", 0, 2), ("sink", 0, 2), ("add", 0, 2), ("sink", 0, 0),
                                                 ("sink", 0, 4), ("sink", 0, 3), ("sink", 0, 1), ("sink", 0, 2)])
        """, [1, 1, 1, 1, 1, 2, 2, 1, 1, 1, 1, 1, 0], label="split, sink water, re-add, shrink to nothing"),
        T(3, """
            result = process_events(2, 2, [("sink", 0, 0), ("add", 9, 9), ("sink", 9, 9), ("add", 0, 0),
                                           ("add", 1, 1), ("sink", 1, 1), ("add", 1, 1)])
        """, [0, 0, 0, 1, 2, 1, 2], label="sinking water and cells outside the grid; a lone cell sinks"),
        T(3, """
            try:
                process_events(2, 2, [("add", 0, 0), ("flood", 0, 0)])
                result = "no error"
            except ValueError:
                result = "ValueError"
        """, "ValueError", label="unknown event type"),
        T(3, """
            import random
            from collections import deque

            def recount(land):
                seen, islands = set(), 0
                for cell in land:
                    if cell in seen:
                        continue
                    islands += 1
                    seen.add(cell)
                    queue = deque([cell])
                    while queue:
                        r, c = queue.popleft()
                        for nb in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
                            if nb in land and nb not in seen:
                                seen.add(nb)
                                queue.append(nb)
                return islands

            rng = random.Random(4)
            events = [("add" if rng.random() < 0.6 else "sink", rng.randrange(6), rng.randrange(6)) for _ in range(400)]
            land, expected = set(), []
            for op, r, c in events:
                (land.add if op == "add" else land.discard)((r, c))
                expected.append(recount(land))
            result = process_events(6, 6, events) == expected
        """, True, label="400 random events on a 6 x 6 map match a full recount"),
        T(3, EVENTS_SCALE + """
            out = process_events(n, n, events)
            result = [max(out), out[-1], sum(out)]
        """, [8288, 8267, 371154560], label="60,000 events: rebuild one island, not the map", time_limit_ms=2000),
    ],
}

PROBLEMS = [LADDER, ORG, ALIEN, ISLANDS]
