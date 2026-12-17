"""Bloomberg questions from the 2026 reports: graphs, caches, greedy and linked structures.

As in the other Bloomberg files, a rule a report leaves open is fixed in the statement, and the
statement says so; where a report's own notes are loose, the editorial gives the correct
version. The reported LRU Cache, Lottery System (Insert Delete GetRandom), Trapping Rain Water,
Decode String and Word Search are the app's existing problems; the Bloomberg page links them.
"""
import textwrap

from problems.multipart import T

CATEGORY = "Bloomberg"
EDITORIALS = {}
DISCUSSION_ANSWERS = {}


def _with(prefix, code):
    return textwrap.dedent(prefix).strip() + "\n\n\n" + textwrap.dedent(code).strip()


# ============================================================ grid with wall breaks
WALLS_SOLUTION = '''from collections import deque


def shortest_path(grid: list, k: int) -> int:
    m, n = len(grid), len(grid[0])
    if k >= m + n - 3:                      # enough breaks for a straight staircase path
        return m + n - 2
    best = [[-1] * n for _ in range(m)]     # most breaks left on arrival at each cell so far
    best[0][0] = k
    queue = deque([(0, 0, k)])
    steps = 0
    while queue:
        for _ in range(len(queue)):          # one BFS level = one more step
            r, c, left = queue.popleft()
            if r == m - 1 and c == n - 1:
                return steps
            for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= nr < m and 0 <= nc < n:
                    remaining = left - grid[nr][nc]
                    if remaining > best[nr][nc]:     # strictly more breaks than any earlier arrival
                        best[nr][nc] = remaining
                        queue.append((nr, nc, remaining))
        steps += 1
    return -1
'''

WALLS_HELPERS = '''
from collections import deque as _dq
import random as _random


def ref(grid, k):
    """Plain BFS over (row, col, breaks left) states."""
    m, n = len(grid), len(grid[0])
    seen, queue = {(0, 0, k)}, _dq([(0, 0, k, 0)])
    while queue:
        r, c, left, d = queue.popleft()
        if (r, c) == (m - 1, n - 1):
            return d
        for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if 0 <= nr < m and 0 <= nc < n and left - grid[nr][nc] >= 0 and (nr, nc, left - grid[nr][nc]) not in seen:
                seen.add((nr, nc, left - grid[nr][nc]))
                queue.append((nr, nc, left - grid[nr][nc], d + 1))
    return -1


def make_grid(seed, m, n, density):
    rng = _random.Random(seed)
    grid = [[1 if rng.random() < density else 0 for _ in range(n)] for _ in range(m)]
    grid[0][0] = grid[m - 1][n - 1] = 0
    return grid
'''

WALLS = {
    "id": "bb-grid-wall-breaks",
    "title": "Shortest Path in a Grid with K Wall Breaks",
    "difficulty": "Hard",
    "category": CATEGORY,
    "stage": "Phone screen / onsite",
    "tags": ["bfs", "grid", "shortest path"],
    "entry": "shortest_path",
    "mode": "script",
    "target_minutes": 35,
    "timeout": 40,
    "description": """
*Reported from Bloomberg phone screens and onsite coding, last in August 2026. This is
LeetCode 1293. Part 2 is the report's own follow-ups: the early exit and the memory question,
made concrete with larger grids.*

`grid` is `m x n`, with `0` for an open cell and `1` for a wall. Start at the top-left cell and
reach the bottom-right one, moving up, down, left or right one cell per step. You may **break
at most `k` walls** along the way: stepping into a wall cell uses one break, and the step
still counts as one step. Return the fewest steps, or `-1` if no path exists.

The start and end cells are always `0`. `m, n >= 1`; a 1 x 1 grid needs 0 steps.

```python
grid = [[0, 0, 0],
        [1, 1, 0],
        [0, 0, 0],
        [0, 1, 1],
        [0, 0, 0]]
shortest_path(grid, 1)   # 6: down the left side, breaking the wall at (1, 0)
shortest_path(grid, 0)   # 10: no breaks, the winding route

shortest_path([[0, 1, 1], [1, 1, 1], [1, 0, 0]], 1)   # -1: every route needs 2 breaks
```
""",
    "parts": [
        {
            "title": "Fewest steps",
            "description": """
```python
def shortest_path(grid: list[list[int]], k: int) -> int: ...
```

Grids up to 20 x 20; `0 <= k <= m * n`.
""",
        },
        {
            "title": "Large grids",
            "description": """
Now grids go up to **100 x 100** and `k` up to **10,000**.

Two things decide whether this fits in time:

- When `k` is large enough that any shortest route could break through everything in its way,
  the answer is known without searching.
- Otherwise, a state that reaches a cell later than another state **and** with no more breaks
  left can never do better, so it need not be explored.
""",
        },
    ],
    "discussion": [
        "Why isn't a plain BFS that visits each cell once enough here? Give a grid where it returns the wrong answer.",
        "Prove the early exit: why is k >= m + n - 3 enough, and why is the answer then exactly m + n - 2?",
        "The report says BFS suffices and Dijkstra is overkill. When would you need Dijkstra, and what about 0-1 BFS?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `collections.deque` is the BFS queue: `append` and `popleft` are O(1) (`ArrayDeque`).
- `for _ in range(len(queue))` processes exactly one level, so a step counter needs no
  per-state distance.
- `[[-1] * n for _ in range(m)]` builds independent rows; `[[-1] * n] * m` repeats one row m
  times, and writing to one writes to all.
- Tuples `(r, c, left)` hash, so a 3-D visited set is just `set()` of them.
""",
    "starter": '''def shortest_path(grid: list, k: int) -> int:
    pass
''',
    "solution": WALLS_SOLUTION,
    "tests": [
        T(1, '''
            grid = [[0, 0, 0], [1, 1, 0], [0, 0, 0], [0, 1, 1], [0, 0, 0]]
            result = [shortest_path(grid, 1), shortest_path(grid, 0), shortest_path([[0, 1, 1], [1, 1, 1], [1, 0, 0]], 1)]
        ''', [6, 10, -1], label="examples"),
        T(1, '''
            result = [shortest_path([[0]], 0), shortest_path([[0, 0]], 0), shortest_path([[0, 1, 0]], 0), shortest_path([[0, 1, 0]], 1),
                      shortest_path([[0, 1, 1, 0]], 1), shortest_path([[0, 1, 1, 0]], 2)]
        ''', [0, 1, -1, 2, -1, 3], label="one cell; a row; one wall; two walls in a row"),
        T(1, '''
            grid = [[0, 1, 0, 0, 0],
                    [0, 1, 0, 1, 0],
                    [0, 1, 0, 1, 0],
                    [0, 0, 0, 1, 0],
                    [1, 1, 1, 1, 0]]
            result = [shortest_path(grid, 0), shortest_path(grid, 1)]
        ''', [14, 8], label="a long detour unless one wall is broken"),
        T(1, '''
            grid = [[0, 0, 0, 0, 0],
                    [1, 1, 1, 1, 0],
                    [0, 0, 0, 0, 0],
                    [0, 1, 1, 1, 1],
                    [0, 1, 1, 1, 0]]
            result = shortest_path(grid, 1)
        ''', 8, label="visiting each cell once is wrong: the first arrival has spent its break"),
        T(1, _with(WALLS_HELPERS, """
            rng = _random.Random(15)
            wrong = []
            for trial in range(400):
                m, n = rng.randint(1, 7), rng.randint(1, 7)
                grid = make_grid(trial, m, n, rng.choice([0.2, 0.4, 0.6]))
                k = rng.randint(0, 6)
                if shortest_path(grid, k) != ref(grid, k):
                    wrong.append((grid, k))
            result = wrong[:2]
        """), [], label="400 random grids against a full state search"),
        T(1, _with(WALLS_HELPERS, """
            grid = make_grid(1, 20, 20, 0.45)
            result = [shortest_path(grid, k) for k in (0, 3, 10, 36, 400)]
        """), [-1, -1, 38, 38, 38], label="20 x 20", time_limit_ms=2000),
        T(2, _with(WALLS_HELPERS, """
            grid = make_grid(2, 100, 100, 0.45)
            result = [shortest_path(grid, 190), shortest_path(grid, 10_000), shortest_path(grid, 196), shortest_path(grid, 197)]
        """), [198, 198, 198, 198], label="100 x 100, k just below and above the early exit", time_limit_ms=2500),
        T(2, _with(WALLS_HELPERS, """
            grid = make_grid(3, 100, 100, 0.3)
            result = [shortest_path(grid, 0), shortest_path(grid, 2), shortest_path(grid, 60)]
        """), [-1, 198, 198], label="100 x 100, few breaks", time_limit_ms=2500),
    ],
}

EDITORIALS["bb-grid-wall-breaks"] = [
    """
**What this part adds:** BFS where the state is more than the cell.

**How to spot it:** "fewest steps" with every step costing 1 is BFS. A **resource** that
changes along the way (breaks left, keys held, fuel) belongs **in the state**: the same cell
reached with different breaks left is a different situation, so it's a different node.

**Brute force:** a DFS trying every path and keeping the shortest: exponential.

**Idea:** BFS over `(row, col, breaks_left)`. Moving into a wall costs a break; a move that
would need a break you don't have is not allowed. Levels of the BFS are step counts, so the
first time the target is dequeued, its level is the answer.

**Walkthrough** (the example, `k = 1`):

```text
step 0  (0,0) k1
step 1  (1,0) wall -> k0      (0,1) k1
step 2  (2,0) k0              (0,2) k1      (1,1) wall -> k0
step 3  (3,0) k0  (2,1) k0    (1,2) k1
step 4  (4,0) k0  (2,2) k0 ...
step 5  (4,1) k0 ...
step 6  (4,2): target -> 6
```

**Steps:**

1. Queue `(0, 0, k)`; a visited set of states.
2. Process a level at a time; return the level when the target is dequeued.
3. For each neighbour, `left = breaks - grid[nr][nc]`; skip it if negative or seen.
4. Return -1 when the queue empties.

**Complexity:** O(m * n * k) states, each with 4 moves; O(m * n * k) space.

**Pitfalls:**

- One visited flag per **cell**: the first arrival at a cell may have used its breaks, and a
  later arrival with breaks left would have been the useful one (the fourth test).
- Counting a break as an extra step: entering a wall cell is one step like any other.
- Checking for the target only when enqueuing a neighbour: a 1 x 1 grid (answer 0) is never
  detected. Checking on dequeue handles it.
""",
    """
**What this part adds:** the two optimisations the report asks about.

**Early exit.** Any monotone path (only down and right) has `m + n - 2` steps and passes
through `m + n - 1` cells. The start and end are open, so at most `m + n - 3` of them are walls.
With `k >= m + n - 3` any such path is affordable, and no path can be shorter than the
Manhattan distance, so the answer is `m + n - 2` without searching.

**Best breaks per cell.** Replace the 3-D visited set with `best[r][c]`, the most breaks left
of any state that has reached that cell. BFS dequeues states in order of steps, so a new state
arrives no earlier than every recorded one; if it also has no more breaks left, an earlier
state dominates it and it can be dropped. Only enqueue when `left > best[r][c]`.

**Walkthrough** (why it's safe): state A reached `(r, c)` at step 5 with 2 breaks left; state B
arrives at step 7 with 1. Anything B can do from here, A can do too, two steps earlier and with
a spare break. B adds nothing.

**Complexity:** the table is O(m * n). A cell can still be enqueued once per improvement, up
to `k + 1` times, so the worst case stays O(m * n * k), but in practice it's a small multiple of
`m * n`: on the 100 x 100 tests it's about 10x faster than the 3-D set.

**Pitfalls:**

- `>=` instead of `>` in the check: re-enqueues equal states, so the pruning does nothing.
- The early exit with the wrong bound (`k >= m + n - 2`): still correct, just exits less often.
  With `m + n - 1` it would be wrong only if start or end could be walls.

**Follow-ups:**

- Returning the path: store a parent per state (the 3-D version) and walk back.
- Breaks that cost different amounts, or cells with costs: Dijkstra (discussion).
- The smallest `k` that makes the end reachable at all: 0-1 BFS where walls cost 1 and open
  cells 0 (LeetCode 2290).
""",
]

DISCUSSION_ANSWERS["bb-grid-wall-breaks"] = [
    """Because the cost of reaching a cell has two parts, steps and breaks used, and they trade
off. A BFS marking cells visited keeps only the first arrival, which is the fewest steps but
maybe the most breaks spent.

```text
0 0 0 0 0
1 1 1 1 0
0 0 0 0 0
0 1 1 1 1
0 1 1 1 0
```

With `k = 1` the answer is 8: along the top row, down the right side, and break (3, 4) at
the end. A second route breaks (1, 0) straight away and walks along row 2. Both reach (2, 4)
at step 6, but that one has no break left. A BFS that explores downward moves first queues
it first, marks (2, 4) visited, and then can never enter the wall at (3, 4): it returns -1.
The route with its break intact was the useful one, and a per-cell visited flag threw it
away. Keeping breaks left in the state (or the most breaks seen per cell) fixes it.""",
    """A monotone path (only right and down) from `(0, 0)` to `(m-1, n-1)` takes `m - 1` downs and
`n - 1` rights, so `m + n - 2` steps through `m + n - 1` cells. The start and end cells are 0,
so at most `m + n - 3` cells on that path are walls. If `k >= m + n - 3`, you can break every
wall on any monotone path, so a path of length `m + n - 2` exists.

No path can be shorter, because each step changes the row or the column by 1 and you must
cover `m - 1` rows and `n - 1` columns. So the answer is exactly `m + n - 2`. The report's
condition depends on the corners being open; if they could be walls, the bound becomes
`m + n - 1`, with the start's own wall needing a rule of its own.""",
    """BFS is right because every move costs the same (1 step), so the order of discovery is the
order of distance. Dijkstra is needed when moves cost different amounts: cells with travel
times, breaking a wall taking longer than walking, or minimising a weighted mix of steps and
breaks. It costs O(E log V) with a heap instead of O(E).

**0-1 BFS** fits when costs are only 0 or 1: a deque, pushing 0-cost moves to the front and
1-cost moves to the back. It answers a different question cheaply: "what is the fewest walls I
must break to get through at all?" (open cells cost 0, walls cost 1). That's LeetCode 2290,
and a natural follow-up: binary search on `k` isn't needed, because 0-1 BFS gives the minimum
directly.""",
]
WALLS["editorial"] = EDITORIALS["bb-grid-wall-breaks"]
WALLS["discussion_answers"] = DISCUSSION_ANSWERS["bb-grid-wall-breaks"]


# ============================================================ cache eviction policies
CACHE_SOLUTION = '''from collections import OrderedDict, defaultdict


class LRUCache:
    def __init__(self, capacity: int):
        self.capacity = capacity
        self.data = OrderedDict()             # least recently used first

    def get(self, key: int) -> int:
        if key not in self.data:
            return -1
        self.data.move_to_end(key)
        return self.data[key]

    def put(self, key: int, value: int) -> None:
        if key in self.data:
            self.data.move_to_end(key)
        elif len(self.data) == self.capacity:
            self.data.popitem(last=False)
        self.data[key] = value


class LFUCache:
    def __init__(self, capacity: int):
        self.capacity = capacity
        self.values, self.freq = {}, {}
        self.buckets = defaultdict(OrderedDict)   # use count -> keys, least recently used first
        self.min_freq = 0

    def _touch(self, key):
        f = self.freq[key]
        del self.buckets[f][key]
        if not self.buckets[f]:
            del self.buckets[f]
            if self.min_freq == f:
                self.min_freq = f + 1
        self.freq[key] = f + 1
        self.buckets[f + 1][key] = None

    def get(self, key: int) -> int:
        if key not in self.values:
            return -1
        self._touch(key)
        return self.values[key]

    def put(self, key: int, value: int) -> None:
        if key in self.values:
            self.values[key] = value
            self._touch(key)
            return
        if len(self.values) == self.capacity:
            old, _ = self.buckets[self.min_freq].popitem(last=False)
            if not self.buckets[self.min_freq]:
                del self.buckets[self.min_freq]
            del self.values[old], self.freq[old]
        self.values[key], self.freq[key] = value, 1
        self.buckets[1][key] = None
        self.min_freq = 1


class EvictionPolicy:
    """Tracks keys and picks a victim. Knows nothing about values."""
    def on_insert(self, key): raise NotImplementedError
    def on_access(self, key): raise NotImplementedError
    def on_remove(self, key): raise NotImplementedError
    def victim(self): raise NotImplementedError


class LRUPolicy(EvictionPolicy):
    def __init__(self):
        self.order = OrderedDict()

    def on_insert(self, key):
        self.order[key] = None

    def on_access(self, key):
        self.order.move_to_end(key)

    def on_remove(self, key):
        del self.order[key]

    def victim(self):
        return next(iter(self.order))


class LFUPolicy(EvictionPolicy):
    def __init__(self):
        self.freq = {}
        self.buckets = defaultdict(OrderedDict)
        self.min_freq = 0

    def _drop(self, key):
        f = self.freq.pop(key)
        del self.buckets[f][key]
        if not self.buckets[f]:
            del self.buckets[f]
        return f

    def on_insert(self, key):
        self.freq[key] = 1
        self.buckets[1][key] = None
        self.min_freq = 1

    def on_access(self, key):
        f = self._drop(key)
        if self.min_freq == f and f not in self.buckets:
            self.min_freq = f + 1
        self.freq[key] = f + 1
        self.buckets[f + 1][key] = None

    def on_remove(self, key):
        f = self._drop(key)
        if self.min_freq == f and f not in self.buckets:
            self.min_freq = min(self.buckets, default=0)   # a delete can empty the lowest bucket

    def victim(self):
        return next(iter(self.buckets[self.min_freq]))


class Cache:
    def __init__(self, capacity: int, policy: EvictionPolicy, on_evict=None):
        self.capacity, self.policy, self.on_evict = capacity, policy, on_evict
        self.data = {}

    def get(self, key):
        if key not in self.data:
            return -1
        self.policy.on_access(key)
        return self.data[key]

    def put(self, key, value) -> None:
        if key in self.data:
            self.data[key] = value
            self.policy.on_access(key)
            return
        if len(self.data) == self.capacity:
            old = self.policy.victim()
            self.policy.on_remove(old)
            old_value = self.data.pop(old)
            if self.on_evict:
                self.on_evict(old, old_value)
        self.data[key] = value
        self.policy.on_insert(key)

    def delete(self, key) -> bool:
        if key not in self.data:
            return False
        del self.data[key]
        self.policy.on_remove(key)
        return True
'''

CACHE_HELPERS = '''
import random as _random


def play(cache, ops):
    """ops: ("put", k, v), ("get", k) or ("delete", k). Returns get/delete results, None for put."""
    out = []
    for op in ops:
        if op[0] == "put":
            out.append(cache.put(op[1], op[2]))
        elif op[0] == "get":
            out.append(cache.get(op[1]))
        else:
            out.append(cache.delete(op[1]))
    return out


def ref(capacity, ops, policy):
    """Plain reference: scan for the victim. policy is "lru" or "lfu"."""
    vals, uses, last, out, clock = {}, {}, {}, [], 0
    for op in ops:
        clock += 1
        key = op[1]
        if op[0] == "get":
            if key in vals:
                uses[key] += 1
                last[key] = clock
                out.append(vals[key])
            else:
                out.append(-1)
        elif op[0] == "delete":
            out.append(key in vals)
            if key in vals:
                del vals[key], uses[key], last[key]
        else:
            if key in vals:
                uses[key] += 1
            else:
                if len(vals) == capacity:
                    rank = (lambda x: last[x]) if policy == "lru" else (lambda x: (uses[x], last[x]))
                    victim = min(vals, key=rank)
                    del vals[victim], uses[victim], last[victim]
                uses[key] = 1
            vals[key], last[key] = op[2], clock
            out.append(None)
    return out


def random_ops(rng, n, keys, deletes=False):
    ops = []
    for _ in range(n):
        x = rng.random()
        if x < 0.45:
            ops.append(("get", rng.randrange(keys)))
        elif deletes and x < 0.55:
            ops.append(("delete", rng.randrange(keys)))
        else:
            ops.append(("put", rng.randrange(keys), rng.randrange(1000)))
    return ops
'''

CACHE = {
    "id": "bb-cache-eviction",
    "title": "LRU, LFU and a Pluggable Eviction Policy",
    "difficulty": "Hard",
    "category": CATEGORY,
    "stage": "Phone screen / onsite",
    "tags": ["design", "lru", "linked list", "hash map"],
    "entry": "LRUCache",
    "mode": "script",
    "target_minutes": 45,
    "timeout": 40,
    "description": """
*Reported from Bloomberg phone screens and onsite coding, last in July 2026. The report's core
is LRU Cache (also the app's [LRU Cache](/problem/lru-cache)); the follow-ups it names are LFU
and, in one loop, refactoring the eviction behind a policy interface that supports both. Part 3
fixes that interface so the tests can plug in a policy of their own; the report leaves its
shape to you.*

All operations must be O(1) on average (part 3's `delete` under LFU excepted, see the
editorial). Capacities are at least 1; up to 200,000 operations.
""",
    "parts": [
        {
            "title": "LRU cache",
            "description": """
```python
class LRUCache:
    def __init__(self, capacity: int): ...
    def get(self, key: int) -> int: ...        # the value, or -1; counts as a use
    def put(self, key: int, value: int) -> None: ...
```

`put` inserts or updates (an update counts as a use). Inserting a new key into a full cache
first evicts the **least recently used** key.

```python
cache = LRUCache(2)
cache.put(1, 1); cache.put(2, 2)
cache.get(1)       # 1
cache.put(3, 3)    # evicts 2
cache.get(2)       # -1
cache.put(4, 4)    # evicts 1
cache.get(1)       # -1
cache.get(3)       # 3
cache.get(4)       # 4
```
""",
        },
        {
            "title": "LFU cache",
            "description": """
```python
class LFUCache:     # same methods as LRUCache
```

Every key has a **use count**: 1 when inserted, plus 1 for each `get` hit and each `put`
update. A full cache evicts the key with the **lowest use count**; among those, the **least
recently used** one. (This is LeetCode 460.)

```python
cache = LFUCache(2)
cache.put(1, 1); cache.put(2, 2)
cache.get(1)       # 1      counts: 1 -> 2, 2 -> 1
cache.put(3, 3)    # evicts 2 (count 1)
cache.get(2)       # -1
cache.get(3)       # 3      counts: 1 -> 2, 3 -> 2
cache.put(4, 4)    # tie at count 2: evicts 1, used longer ago than 3
cache.get(1)       # -1
cache.get(3)       # 3
cache.get(4)       # 4
```
""",
        },
        {
            "title": "Pluggable policy",
            "description": """
Refactor so one cache works with any eviction policy, and the policy never sees values:

```python
class EvictionPolicy:
    def on_insert(self, key): ...   # a new key entered the cache
    def on_access(self, key): ...   # a get hit, or a put that updated an existing key
    def on_remove(self, key): ...   # the key left the cache (evicted or deleted)
    def victim(self): ...           # which key to evict next; must not change anything

class LRUPolicy(EvictionPolicy): ...
class LFUPolicy(EvictionPolicy): ...

class Cache:
    def __init__(self, capacity: int, policy: EvictionPolicy, on_evict=None): ...
    def get(self, key): ...            # value or -1
    def put(self, key, value) -> None: ...
    def delete(self, key) -> bool: ...  # False if absent
```

`Cache` calls exactly those four methods. On eviction it asks `victim()`, then calls
`on_remove(victim)`, then `on_evict(key, value)` if a callback was given. A callback is called
**only** for capacity evictions, not for `delete` or updates. The tests also plug in a policy
of their own (first in, first out), so stick to that interface.

```python
evicted = []
cache = Cache(2, LRUPolicy(), on_evict=lambda k, v: evicted.append((k, v)))
cache.put("a", 1); cache.put("b", 2); cache.get("a"); cache.put("c", 3)
evicted            # [("b", 2)]
cache.delete("a")  # True: no callback
```
""",
        },
    ],
    "discussion": [
        "Make the cache thread-safe. What's the simplest correct answer, and why don't read-write locks help as much as they seem to for get?",
        "Add a TTL per entry. How does expiry interact with LRU order: lazy expiry, a sweep, or both?",
        "Which state belongs to the cache and which to the policy in part 3? Why must the policy never see values?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `OrderedDict` is Java's access-order `LinkedHashMap`: `move_to_end(k)` marks a use and
  `popitem(last=False)` removes the oldest. Both O(1).
- `next(iter(d))` reads the first key without removing it.
- `defaultdict(OrderedDict)` gives each use count its own ordered bucket on first touch.
- A base class with `raise NotImplementedError` is the interface; `abc.ABC` with
  `@abstractmethod` is the stricter form. Python matches by method name, so any object with
  the four methods works (duck typing).
""",
    "starter": '''class LRUCache:
    def __init__(self, capacity: int):
        pass

    def get(self, key: int) -> int:
        pass

    def put(self, key: int, value: int) -> None:
        pass


class LFUCache:
    def __init__(self, capacity: int):
        pass

    def get(self, key: int) -> int:
        pass

    def put(self, key: int, value: int) -> None:
        pass


class EvictionPolicy:
    def on_insert(self, key): raise NotImplementedError
    def on_access(self, key): raise NotImplementedError
    def on_remove(self, key): raise NotImplementedError
    def victim(self): raise NotImplementedError


class LRUPolicy(EvictionPolicy):
    pass


class LFUPolicy(EvictionPolicy):
    pass


class Cache:
    def __init__(self, capacity: int, policy: EvictionPolicy, on_evict=None):
        pass

    def get(self, key):
        pass

    def put(self, key, value) -> None:
        pass

    def delete(self, key) -> bool:
        pass
''',
    "solution": CACHE_SOLUTION,
    "tests": [
        T(1, _with(CACHE_HELPERS, '''
            ops = [("put", 1, 1), ("put", 2, 2), ("get", 1), ("put", 3, 3), ("get", 2), ("put", 4, 4), ("get", 1), ("get", 3), ("get", 4)]
            result = play(LRUCache(2), ops)
        '''), [None, None, 1, None, -1, None, -1, 3, 4], label="example"),
        T(1, _with(CACHE_HELPERS, '''
            ops = [("put", 1, 1), ("put", 1, 5), ("get", 1), ("put", 2, 2), ("get", 1), ("get", 2), ("put", 2, 7), ("put", 3, 3), ("get", 1), ("get", 2)]
            result = play(LRUCache(1), ops[:3]) + play(LRUCache(2), ops)
        '''), [None, None, 5, None, None, 5, None, 5, 2, None, None, -1, 7],
          label="capacity 1; an update moves the key to most recent"),
        T(1, _with(CACHE_HELPERS, """
            rng = _random.Random(1)
            wrong = 0
            for _ in range(300):
                cap = rng.randint(1, 4)
                ops = random_ops(rng, 40, 7)
                wrong += play(LRUCache(cap), ops) != ref(cap, ops, "lru")
            result = wrong
        """), 0, label="300 random sequences against a scanning reference"),
        T(1, _with(CACHE_HELPERS, """
            ops = random_ops(_random.Random(2), 200_000, 100_000)
            out = play(LRUCache(50_000), ops)
            result = [sum(v != -1 for v in out if v is not None), out[-5:]]
        """), [32200, [None, None, None, None, -1]], label="200,000 operations, capacity 50,000", time_limit_ms=2500),
        T(2, _with(CACHE_HELPERS, '''
            ops = [("put", 1, 1), ("put", 2, 2), ("get", 1), ("put", 3, 3), ("get", 2), ("get", 3), ("put", 4, 4), ("get", 1), ("get", 3), ("get", 4)]
            result = play(LFUCache(2), ops)
        '''), [None, None, 1, None, -1, 3, None, -1, 3, 4], label="example"),
        T(2, _with(CACHE_HELPERS, '''
            ops = [("put", 1, 1), ("put", 2, 2), ("put", 1, 10), ("put", 3, 3), ("get", 2), ("get", 1), ("put", 4, 4), ("get", 3), ("get", 4)]
            result = play(LFUCache(2), ops) + play(LFUCache(1), [("put", 1, 1), ("get", 1), ("put", 2, 2), ("get", 1), ("get", 2)])
        '''), [None, None, None, None, -1, 10, None, -1, 4, None, 1, None, -1, 2],
          label="a put update counts as a use; capacity 1 evicts however often a key was used"),
        T(2, _with(CACHE_HELPERS, """
            rng = _random.Random(3)
            wrong = 0
            for _ in range(300):
                cap = rng.randint(1, 4)
                ops = random_ops(rng, 40, 7)
                wrong += play(LFUCache(cap), ops) != ref(cap, ops, "lfu")
            result = wrong
        """), 0, label="300 random sequences against a scanning reference"),
        T(2, _with(CACHE_HELPERS, """
            ops = random_ops(_random.Random(4), 200_000, 100_000)
            out = play(LFUCache(50_000), ops)
            result = [sum(v != -1 for v in out if v is not None), out[-5:]]
        """), [32616, [-1, None, None, None, -1]], label="200,000 operations, capacity 50,000", time_limit_ms=3000),
        T(3, '''
            evicted = []
            cache = Cache(2, LRUPolicy(), on_evict=lambda k, v: evicted.append((k, v)))
            cache.put("a", 1); cache.put("b", 2); cache.get("a"); cache.put("c", 3)
            result = [list(evicted), cache.delete("a"), cache.delete("a"), list(evicted), cache.get("b"), cache.get("c")]
        ''', [[["b", 2]], True, False, [["b", 2]], -1, 3], label="example"),
        T(3, _with(CACHE_HELPERS, """
            rng = _random.Random(5)
            wrong = 0
            for _ in range(300):
                cap = rng.randint(1, 4)
                ops = random_ops(rng, 40, 7, deletes=True)
                wrong += play(Cache(cap, LRUPolicy()), ops) != ref(cap, ops, "lru")
                wrong += play(Cache(cap, LFUPolicy()), ops) != ref(cap, ops, "lfu")
            result = wrong
        """), 0, label="LRU and LFU policies, with deletes, against the reference"),
        T(3, '''
            from collections import OrderedDict

            class FIFOPolicy(EvictionPolicy):
                def __init__(self):
                    self.order = OrderedDict()
                def on_insert(self, key):
                    self.order[key] = None
                def on_access(self, key):
                    pass
                def on_remove(self, key):
                    del self.order[key]
                def victim(self):
                    return next(iter(self.order))

            evicted = []
            cache = Cache(2, FIFOPolicy(), on_evict=lambda k, v: evicted.append(k))
            cache.put(1, "x"); cache.put(2, "y"); cache.get(1); cache.put(1, "z"); cache.put(3, "w")
            cache.delete(2); cache.put(4, "v"); cache.put(5, "u")
            result = [evicted, cache.get(1), cache.get(3), cache.get(4), cache.get(5)]
        ''', [[1, 3], -1, -1, "v", "u"], label="a policy written by the tests: first in, first out"),
        T(3, '''
            calls = []

            class Spy(EvictionPolicy):
                def __init__(self):
                    self.keys = []
                def on_insert(self, key):
                    calls.append(("insert", key)); self.keys.append(key)
                def on_access(self, key):
                    calls.append(("access", key))
                def on_remove(self, key):
                    calls.append(("remove", key)); self.keys.remove(key)
                def victim(self):
                    calls.append(("victim",)); return self.keys[0]

            cache = Cache(1, Spy(), on_evict=lambda k, v: calls.append(("evict", k, v)))
            cache.put("a", 1); cache.get("a"); cache.get("zz"); cache.put("a", 2); cache.put("b", 3); cache.delete("b"); cache.delete("b")
            result = calls
        ''', [["insert", "a"], ["access", "a"], ["access", "a"], ["victim"], ["remove", "a"], ["evict", "a", 2],
              ["insert", "b"], ["remove", "b"]], label="exactly which policy calls happen, in order"),
        T(3, _with(CACHE_HELPERS, """
            ops = random_ops(_random.Random(6), 200_000, 100_000, deletes=True)
            a = play(Cache(50_000, LRUPolicy()), ops)
            b = play(Cache(50_000, LFUPolicy()), ops)
            hits = lambda out: sum(op[0] == "get" and v != -1 for op, v in zip(ops, out))
            result = [hits(a), hits(b), sum(v is True for v in a), sum(v is True for v in b)]
        """), [28717, 28710, 6373, 6376], label="200,000 operations on each policy", time_limit_ms=5000),
    ],
}

EDITORIALS["bb-cache-eviction"] = [
    """
**What this part adds:** the LRU mechanics: a hash map for lookup plus an order for recency.

**How to spot it:** O(1) lookup **and** O(1) "least recently used" needs two structures
working together: a hash map from key to entry, and a doubly linked list ordered by recency
(so a node can be unlinked in O(1) from anywhere). Python's `OrderedDict` is exactly that pair.

**Brute force:** a dict plus a list of keys in recency order. Every use does `list.remove(key)`:
O(capacity) per operation, which times out at capacity 50,000.

**Idea:** `OrderedDict` with the least recent key first. `get` moves the key to the end; `put`
of a new key into a full cache pops the first key.

**Walkthrough** (the example):

```text
put 1, put 2      order [1, 2]
get 1 -> 1        order [2, 1]
put 3             full: evict 2   order [1, 3]
get 2 -> -1
put 4             full: evict 1   order [3, 4]
get 1 -> -1, get 3 -> 3, get 4 -> 4
```

**Steps:**

1. `get`: missing -> -1; else `move_to_end` and return.
2. `put`: existing -> `move_to_end`; new and full -> `popitem(last=False)`; then assign.

**Complexity:** O(1) per operation, O(capacity) space.

**Pitfalls:**

- Evicting before checking whether the key already exists: an update in a full cache would
  wrongly evict another key.
- Forgetting that an update is a use.
- In an interview without `OrderedDict`: a doubly linked list with sentinel head and tail, and
  private `_remove(node)` / `_add_to_end(node)` helpers; the report singles out sentinels and
  private helpers as what the OOP version grades.
""",
    """
**What this part adds:** frequency first, recency to break ties.

**Idea:** group keys into **buckets by use count**, each bucket an `OrderedDict` in recency
order, and remember `min_freq`, the lowest non-empty count. A use moves a key from bucket `f`
to `f + 1` (to its recent end); if bucket `f` empties and was the minimum, the minimum becomes
`f + 1`. A new key always has count 1, so after an insert `min_freq = 1`. The victim is the
oldest key in bucket `min_freq`.

**Walkthrough** (the example):

```text
put 1, put 2      buckets {1: [1, 2]}            min 1
get 1             buckets {1: [2], 2: [1]}       min 1
put 3             evict oldest of bucket 1: 2;  {1: [3], 2: [1]}
get 3             {2: [1, 3]}                    min 2
put 4             evict oldest of bucket 2: 1;  {1: [4], 2: [3]}   min 1
```

**Complexity:** O(1) per operation.

**Pitfalls:**

- Scanning for the minimum count: O(n) per eviction.
- Recomputing `min_freq` with `min(buckets)` on every use: correct, but not O(1). Only two
  things change the minimum: a use that empties the minimum bucket (it becomes `f + 1`) and an
  insert (it becomes 1).
- Not counting a `put` update as a use (the second test checks this).
""",
    """
**What this part adds:** the same two caches as one cache plus a policy.

**Idea:** split the state. The **cache** owns the values, the capacity and the callback. The
**policy** owns whatever ordering it needs (recency, counts) and answers one question: which key
goes next. The cache calls `on_insert`, `on_access` and `on_remove` at the moments they happen,
and on a full insert: `victim()`, then `on_remove(victim)`, then the callback.

**Walkthrough** (the FIFO test): with first-in-first-out, `get(1)` and the update `put(1, "z")`
don't change the order, so inserting 3 into a full cache evicts 1, not 2. Deleting 2 frees a
slot (no callback); 4 fits; 5 evicts 3.

**Complexity:** O(1) per operation for LRU. For LFU, `delete` of the last key at the minimum
count needs the next non-empty bucket; `min(self.buckets)` scans the distinct counts, so that
one case is O(distinct counts), not O(1). Eviction never hits it: an insert follows at once and
sets the minimum to 1.

**Pitfalls:**

- Letting the policy evict or hold values: the policy can then disagree with the cache about
  what's stored.
- Calling `on_access` on a miss, or calling the callback on `delete` (the spy test checks the
  exact sequence of calls).
- `victim()` that removes the key: then `on_remove` is called on a key the policy no longer has.

**Follow-ups:**

- Thread safety, TTL: discussion.
- Persisting to disk: write values plus the policy's order (or counts) so a restart restores
  the same eviction order; an append-only log of operations replayed on start is the simplest.
- Cost-aware policies (evict by size or recompute cost): the same interface, with a heap in
  the policy.
""",
]

DISCUSSION_ANSWERS["bb-cache-eviction"] = [
    """Simplest correct answer: **one lock around every public method**.

```python
import threading

class ThreadSafeCache:
    def __init__(self, inner):
        self.inner, self.lock = inner, threading.Lock()
    def get(self, key):
        with self.lock:
            return self.inner.get(key)
    def put(self, key, value):
        with self.lock:
            self.inner.put(key, value)
```

A read-write lock seems attractive because `get` "only reads", but in LRU and LFU a `get`
**writes**: it moves the key to the recent end or bumps its count. So every `get` needs the
write lock, and the read-write lock behaves like a plain mutex with more overhead.

Better options when contention matters: **sharding** (N independent caches by key hash, each
with its own lock: N times less contention, approximate global LRU), or **deferred updates**
(record accesses in a lock-free buffer and apply them to the order in batches, as Caffeine
does in Java). In CPython the GIL makes individual operations atomic but not a sequence like
"check, then evict, then insert", so the lock is still needed.""",
    """Store an expiry time with each value. Two ways to remove expired entries:

- **Lazy:** on `get`, if the entry has expired, remove it and return -1. Cheap and simple, but
  expired entries that are never read stay in memory and take capacity.
- **Sweep:** a background task (or every N operations) removes expired entries. If all
  entries share one TTL, expiry order equals insertion order, so the sweep pops from the front
  of an insertion-ordered list. With per-entry TTLs, a min-heap of `(expiry, key)` gives the
  next one to expire.

Most real caches do both: lazy checks for correctness on reads, plus a sweep to bound memory.
Interaction with LRU: on a full insert, evict expired entries first (they're free to drop),
then fall back to the LRU victim. A `get` that finds an expired entry must not count as a use;
it's a miss.""",
    """The **cache** owns: the key-to-value map, the capacity, the eviction callback, and the
sequence of events (when something is inserted, used, removed). The **policy** owns only what
it needs to rank keys: recency order for LRU, counts and buckets for LFU, insertion order for
FIFO.

The policy never sees values because:

- **One source of truth.** If the policy stored values, the two copies could disagree (an
  update applied to one and not the other).
- **Swappable policies.** A policy that only sees keys can be reused with any value type and
  any storage (memory, disk).
- **Testable alone.** You can test a policy by feeding it key events and asking for victims,
  with no cache at all.

The interface stays small (four events) so that adding a policy (FIFO, random, size-aware)
never touches the cache.""",
]
CACHE["editorial"] = EDITORIALS["bb-cache-eviction"]
CACHE["discussion_answers"] = DISCUSSION_ANSWERS["bb-cache-eviction"]


# ============================================================ two-city flights
FLIGHTS_SOLUTION = '''def two_city_cost(costs: list) -> int:
    return k_city_cost(costs, len(costs) // 2)


def k_city_cost(costs: list, k: int) -> int:
    # Most negative sf - ny first: the people for whom San Francisco saves the most.
    order = sorted(costs, key=lambda c: c[0] - c[1])
    return sum(sf for sf, _ in order[:k]) + sum(ny for _, ny in order[k:])
'''

FLIGHTS_BRUTE = '''
from itertools import combinations


def brute(costs, k):
    n, best = len(costs), None
    for chosen in combinations(range(n), k):
        picked = set(chosen)
        total = sum(costs[i][0] if i in picked else costs[i][1] for i in range(n))
        best = total if best is None else min(best, total)
    return best
'''

FLIGHTS = {
    "id": "bb-flight-split",
    "title": "Minimum Cost Flight Split",
    "difficulty": "Medium",
    "category": CATEGORY,
    "stage": "Onsite",
    "tags": ["greedy", "sorting"],
    "entry": "two_city_cost",
    "mode": "script",
    "target_minutes": 25,
    "timeout": 30,
    "description": """
*Reported once from Bloomberg onsite coding, last in June 2026. Part 1 is LeetCode 1029;
part 2 is the report's follow-up, exactly `k` people to one city. The report also mentions a
DP the interviewer may ask for; the editorial gives it, since its answer matches the greedy's
and can't be tested apart.*

`costs[i] = [sf, ny]`: what it costs to fly person `i` to San Francisco or to New York. Every
person flies to exactly one city. Costs are integers from 1 to 1,000; up to 200,000 people.
""",
    "parts": [
        {
            "title": "Half and half",
            "description": """
```python
def two_city_cost(costs: list[list[int]]) -> int: ...
```

The number of people is even. Send exactly half to San Francisco and half to New York, at the
lowest total cost.

```python
two_city_cost([[10, 20], [30, 200], [400, 50], [30, 20]])   # 110
```

Persons 0 and 1 go to San Francisco (10 + 30), persons 2 and 3 to New York (50 + 20).
""",
        },
        {
            "title": "Exactly k to San Francisco",
            "description": """
```python
def k_city_cost(costs: list[list[int]], k: int) -> int: ...
```

Any number of people, and exactly `k` of them (`0 <= k <= n`) go to San Francisco.

```python
costs = [[10, 20], [30, 200], [400, 50], [30, 20]]
k_city_cost(costs, 1)   # 120: person 1 to SF (30); 20 + 50 + 20 to NY
k_city_cost(costs, 3)   # 120: persons 1, 0, 3 to SF (30 + 10 + 30); person 2 to NY (50)
k_city_cost(costs, 0)   # 290: everyone to NY
```
""",
        },
    ],
    "discussion": [
        "Prove the greedy: why does sorting by sf - ny and sending the first k to San Francisco give the minimum?",
        "Write the DP the report mentions. What does it cost, and when would you still reach for it?",
        "What if each person can go to three or more cities, each with a quota?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `sorted(costs, key=lambda c: c[0] - c[1])` sorts by the difference; no `Comparator` class.
- `for sf, ny in order[:k]` unpacks each pair; slices split the sorted list into the two groups.
- `sum(...)` over a generator is the whole loop. Python ints don't overflow, but in Java,
  200,000 * 1,000 still fits in an `int`.
""",
    "starter": '''def two_city_cost(costs: list) -> int:
    pass


def k_city_cost(costs: list, k: int) -> int:
    pass
''',
    "solution": FLIGHTS_SOLUTION,
    "tests": [
        T(1, 'result = two_city_cost([[10, 20], [30, 200], [400, 50], [30, 20]])', 110, label="example"),
        T(1, 'result = [two_city_cost([]), two_city_cost([[5, 9], [7, 3]]), two_city_cost([[259, 770], [448, 54], [926, 667], [184, 139], [840, 118], [577, 469]]), two_city_cost([[1, 1]] * 6)]',
          [0, 8, 1859, 6], label="nobody; two people; six people; all equal"),
        T(1, _with(FLIGHTS_BRUTE, """
            import random
            rng = random.Random(1)
            wrong = []
            for _ in range(300):
                n = rng.choice([0, 2, 4, 6, 8, 10])
                costs = [[rng.randint(1, 50), rng.randint(1, 50)] for _ in range(n)]
                if two_city_cost(costs) != brute(costs, n // 2):
                    wrong.append(costs)
            result = wrong[:2]
        """), [], label="300 random groups against trying every split"),
        T(1, '''
            import random
            rng = random.Random(2)
            result = two_city_cost([[rng.randint(1, 1000), rng.randint(1, 1000)] for _ in range(200_000)])
        ''', 66820365, label="200,000 people", time_limit_ms=2000),
        T(2, '''
            costs = [[10, 20], [30, 200], [400, 50], [30, 20]]
            result = [k_city_cost(costs, k) for k in range(5)]
        ''', [290, 120, 110, 120, 470], label="examples, every k"),
        T(2, 'result = [k_city_cost([], 0), k_city_cost([[3, 4]], 1), k_city_cost([[3, 4]], 0), k_city_cost([[5, 1], [6, 1], [7, 1]], 2)]',
          [0, 3, 4, 12], label="nobody; one person each way; forced into the expensive city"),
        T(2, _with(FLIGHTS_BRUTE, """
            import random
            rng = random.Random(3)
            wrong = []
            for _ in range(300):
                n = rng.randint(0, 9)
                costs = [[rng.randint(1, 50), rng.randint(1, 50)] for _ in range(n)]
                k = rng.randint(0, n)
                if k_city_cost(costs, k) != brute(costs, k):
                    wrong.append((costs, k))
            result = wrong[:2]
        """), [], label="300 random groups and k against trying every split"),
        T(2, '''
            import random
            rng = random.Random(4)
            costs = [[rng.randint(1, 1000), rng.randint(1, 1000)] for _ in range(200_000)]
            result = [k_city_cost(costs, 30_000), k_city_cost(costs, 170_000)]
        ''', [81015935, 80997014], label="200,000 people", time_limit_ms=2000),
    ],
}

EDITORIALS["bb-flight-split"] = [
    """
**What this part adds:** the greedy and why it works.

**How to spot it:** each person makes a binary choice, and only **how many** go each way is
constrained. Start from a baseline (everyone to New York), and each switch to San Francisco
changes the total by `sf - ny`. Choosing which people to switch is then "pick the `n / 2`
smallest values", a sort.

**Brute force:** try every set of `n / 2` people for San Francisco: C(n, n/2) sets, hopeless
past 30 people (the tests use it on tiny groups).

**Idea:** total = `sum(ny) + sum(sf - ny over the people sent to SF)`. The first part is fixed,
so minimise the second: sort by `sf - ny` and send the first half to San Francisco.

**Walkthrough** `[[10, 20], [30, 200], [400, 50], [30, 20]]`:

```text
sf - ny:  person 0 -10, person 1 -170, person 2 350, person 3 10
sorted:   1 (-170), 0 (-10), 3 (10), 2 (350)
SF: 1, 0  -> 30 + 10 = 40
NY: 3, 2  -> 20 + 50 = 70
total 110
```

**Steps:**

1. Sort by `sf - ny`.
2. Sum `sf` over the first half and `ny` over the rest.

**Complexity:** O(n log n) time, O(n) for the sorted copy.

**Pitfalls:**

- Sorting by `sf` alone, or sending each person to their cheaper city and then "fixing" the
  counts: neither accounts for how much a switch costs.
- Sorting by `ny - sf` and then taking the first half for San Francisco: the order is
  reversed.
""",
    """
**What this part adds:** a quota other than half.

**Idea:** the same identity: total = `sum(ny) + sum(sf - ny over the k people in SF)`, so
take the `k` smallest differences. The sort doesn't care what `k` is. In fact part 1 is
`k_city_cost(costs, n // 2)`.

**Walkthrough** (the example, `k = 3`): sorted order 1, 0, 3, 2. SF gets 1, 0, 3
(30 + 10 + 30 = 70); NY gets 2 (50). Total 120. Note person 3 goes to San Francisco although
New York is cheaper for them: the quota forces three people there, and 3 is the one for whom
that costs least extra (10).

**Complexity:** O(n log n). With `heapq.nsmallest(k, ...)` it's O(n log k), useful when `k`
is small.

**Pitfalls:**

- `k = 0` or `k = n`: empty slices are fine in Python, but an off-by-one in a manual loop isn't.

**Follow-ups:**

- The DP (discussion): O(n * k), which is O(n^2) at `k = n / 2`, so too slow at 200,000 people,
  but it generalises to constraints the greedy can't handle.
- More than two cities: an assignment problem (discussion).
""",
]

DISCUSSION_ANSWERS["bb-flight-split"] = [
    """Write the total as `sum(ny_i for everyone) + sum(sf_i - ny_i for i in SF)`. The first sum
doesn't depend on the choice, so the problem is exactly: choose `k` people to minimise the sum
of their `d_i = sf_i - ny_i`. The `k` smallest values minimise any sum of `k` values.

As an exchange argument: suppose an optimal assignment sends `a` to San Francisco and `b` to
New York with `d_a > d_b`. Swapping them changes the total by `d_b - d_a < 0`, a strict
improvement, which is a contradiction. So in some optimal assignment, everyone in San
Francisco has a difference no larger than everyone in New York: the sorted split. That's the
argument the report says interviewers want beyond "it worked on the examples".""",
    """`dp[i][j]` = minimum cost for the first `i` people with `j` of them in San Francisco.

```python
def k_city_dp(costs, k):
    INF = float("inf")
    n = len(costs)
    dp = [0] + [INF] * k                 # dp[j] for the people seen so far
    for sf, ny in costs:
        for j in range(k, -1, -1):        # right to left: dp[j - 1] is still the old row
            dp[j] = min(dp[j] + ny, dp[j - 1] + sf if j else INF)
    return dp[k]
```

That's O(n * k) time and O(k) space with the rolling row: at 200,000 people and `k = n / 2`,
2 * 10^10 steps, far too slow. You'd reach for it when the structure the greedy relies on
breaks: per-person restrictions ("person 5 can't fly to SF"), quotas on subgroups, or a cost
that isn't additive. The DP handles those by changing the transition. It's also how to check
the greedy on small inputs.""",
    """With several cities and a quota per city, it's no longer "pick the k smallest of one
number". It's the **assignment problem**: people on one side, city seats on the other (city
`c` contributes `quota_c` seats), edge costs `cost[person][city]`, find a minimum-cost
perfect matching.

Two standard tools:

- **Hungarian algorithm:** O(n^3) for an n x n cost matrix (expand each city into its seats).
- **Min-cost max-flow:** source -> each person (capacity 1), person -> city (cost), city ->
  sink (capacity = quota). It scales better when there are few cities, because the cities
  stay single nodes.

In an interview, naming the reduction and why the two-city greedy doesn't extend (one
difference per person no longer describes the choice) is the expected answer.""",
]
FLIGHTS["editorial"] = EDITORIALS["bb-flight-split"]
FLIGHTS["discussion_answers"] = DISCUSSION_ANSWERS["bb-flight-split"]


# ============================================================ subway connectivity
SUBWAY_SOLUTION = '''from collections import deque


class SubwayMap:
    def __init__(self, stations: list, links: list):
        self.parent = {s: s for s in stations}       # union-find over stations
        self.size = {s: 1 for s in stations}
        self.adj = {s: [] for s in stations}         # kept for routes (part 3)
        for a, b in links:
            self.add_link(a, b)

    def _find(self, s):
        root = s
        while self.parent[root] != root:
            root = self.parent[root]
        while self.parent[s] != root:                # path compression
            self.parent[s], s = root, self.parent[s]
        return root

    def add_link(self, a, b) -> None:
        self.adj[a].append(b)
        self.adj[b].append(a)
        ra, rb = self._find(a), self._find(b)
        if ra != rb:
            if self.size[ra] < self.size[rb]:        # union by size
                ra, rb = rb, ra
            self.parent[rb] = ra
            self.size[ra] += self.size[rb]

    def are_connected(self, a, b) -> bool:
        return self._find(a) == self._find(b)

    def route(self, a, b) -> list:
        if not self.are_connected(a, b):
            return []
        prev = {a: None}
        queue = deque([a])
        while queue:
            s = queue.popleft()
            if s == b:
                break
            for t in self.adj[s]:
                if t not in prev:
                    prev[t] = s
                    queue.append(t)
        path = []
        while b is not None:
            path.append(b)
            b = prev[b]
        return path[::-1]
'''

SUBWAY_HELPERS = '''
import random as _random
from collections import deque as _dq


def network(seed, n, m):
    rng = _random.Random(seed)
    stations = [f"S{i}" for i in range(n)]
    links = [(stations[rng.randrange(n)], stations[rng.randrange(n)]) for _ in range(m)]
    return rng, stations, links


def hops(links, a, b):
    """Fewest links from a to b by plain BFS, or None."""
    adj = {}
    for x, y in links:
        adj.setdefault(x, []).append(y)
        adj.setdefault(y, []).append(x)
    dist, queue = {a: 0}, _dq([a])
    while queue:
        s = queue.popleft()
        for t in adj.get(s, []):
            if t not in dist:
                dist[t] = dist[s] + 1
                queue.append(t)
    return dist.get(b)


def valid_route(links, path, a, b):
    linked = {frozenset(l) for l in links} | {frozenset([x]) for x, y in links if x == y}
    return (path[:1] == [a] and path[-1:] == [b]
            and all(frozenset([x, y]) in linked for x, y in zip(path, path[1:])))
'''

SUBWAY = {
    "id": "bb-subway",
    "title": "Subway Network Connectivity",
    "difficulty": "Medium",
    "category": CATEGORY,
    "stage": "Onsite",
    "tags": ["graph", "union-find", "bfs"],
    "entry": "SubwayMap",
    "mode": "script",
    "target_minutes": 35,
    "timeout": 40,
    "description": """
*Reported once from Bloomberg onsite coding, last in February 2026. The report lists the
clarifying questions; the statement takes its stated defaults (links are two-way, many
queries) and turns its follow-ups into parts: links added at runtime, then the route itself.
Its weighted-shortest-path follow-up (Dijkstra) is discussed, not coded.*

Stations are strings. A link joins two stations and works both ways; the same link can be
listed more than once, and a link from a station to itself changes nothing. Every station named in a link or a query is one of the stations given
to the constructor. Two stations are **connected** when a chain of links leads from one to the
other. A station is connected to itself.

```python
subway = SubwayMap(["A", "B", "C", "D", "E"], [("A", "B"), ("B", "C"), ("D", "E")])
subway.are_connected("A", "C")   # True: A - B - C
subway.are_connected("A", "D")   # False
subway.are_connected("D", "E")   # True
```

Up to 100,000 stations, 100,000 links and 200,000 queries.
""",
    "parts": [
        {
            "title": "Many queries on a fixed network",
            "description": """
```python
class SubwayMap:
    def __init__(self, stations: list[str], links: list[tuple[str, str]]): ...
    def are_connected(self, a: str, b: str) -> bool: ...
```

`are_connected` is called many times: searching the graph on every call is too slow.
""",
        },
        {
            "title": "Links added at runtime",
            "description": """
```python
def add_link(self, a: str, b: str) -> None: ...
```

Links can now arrive between queries, and each query must see every link added before it.

```python
subway.add_link("C", "D")
subway.are_connected("A", "E")   # True now
```

Links and queries now interleave: 100,000 `add_link` calls mixed with 100,000 queries.
Rebuilding the components (or searching the graph) on each call is too slow; both calls must
be close to O(1) amortised.
""",
        },
        {
            "title": "The route",
            "description": """
```python
def route(self, a: str, b: str) -> list[str]: ...
```

Return a route from `a` to `b` with the **fewest links**, as the list of stations from `a` to
`b` inclusive; `[]` if they aren't connected, `[a]` if `a == b`. Any route of minimum length is
accepted. Use every link added so far.

```python
subway.route("A", "E")   # ["A", "B", "C", "D", "E"]
subway.route("A", "A")   # ["A"]
```

Routes are asked for a few times per network, so one search per call is fine.
""",
        },
    ],
    "discussion": [
        "When is a BFS per query the right answer, and when union-find? What changes if the network has 10 million stations and is rebuilt every hour?",
        "Links can also be removed (a line closes). What does that do to union-find, and what would you do instead?",
        "Links now have travel times, and you want the fastest route. What changes in part 3?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `{s: s for s in stations}` builds the union-find parent map keyed by station name;
  no index mapping needed.
- `self.parent[s], s = root, self.parent[s]` evaluates the right side first, then assigns
  left to right: it redirects `s` and steps to its old parent in one line.
- `prev = {a: None}` doubles as the BFS visited set and the parent pointers for rebuilding the
  path; `path[::-1]` reverses it.
- Write it iteratively: a recursive `find` can hit Python's recursion limit (1,000) on a long
  chain before compression.
""",
    "starter": '''class SubwayMap:
    def __init__(self, stations: list, links: list):
        pass

    def are_connected(self, a: str, b: str) -> bool:
        pass

    def add_link(self, a: str, b: str) -> None:
        pass

    def route(self, a: str, b: str) -> list:
        pass
''',
    "solution": SUBWAY_SOLUTION,
    "tests": [
        T(1, '''
            subway = SubwayMap(["A", "B", "C", "D", "E"], [("A", "B"), ("B", "C"), ("D", "E")])
            result = [subway.are_connected("A", "C"), subway.are_connected("A", "D"), subway.are_connected("D", "E")]
        ''', [True, False, True], label="example"),
        T(1, '''
            subway = SubwayMap(["A", "B", "C", "X"], [("A", "B"), ("B", "A"), ("C", "C")])
            result = [subway.are_connected("X", "X"), subway.are_connected("C", "C"), subway.are_connected("B", "A"),
                      subway.are_connected("A", "C"), subway.are_connected("X", "A")]
        ''', [True, True, True, False, False], label="a station with no links; a self-link; duplicate links; both directions"),
        T(1, '''
            n = 50_000
            stations = [f"S{i}" for i in range(n)]
            subway = SubwayMap(stations, [(stations[i], stations[i + 1]) for i in range(n - 1)])
            result = [subway.are_connected("S0", f"S{n - 1}"), subway.are_connected(f"S{n - 1}", "S0")]
        ''', [True, True], label="one line of 50,000 stations", time_limit_ms=2000),
        T(1, _with(SUBWAY_HELPERS, """
            rng, stations, links = network(1, 100_000, 60_000)
            subway = SubwayMap(stations, links)
            n = len(stations)
            result = sum(subway.are_connected(stations[rng.randrange(n)], stations[rng.randrange(n)]) for _ in range(200_000))
        """), 18480, label="100,000 stations, 200,000 queries", time_limit_ms=3000),
        T(2, '''
            subway = SubwayMap(["A", "B", "C", "D", "E"], [("A", "B"), ("B", "C"), ("D", "E")])
            before = subway.are_connected("A", "E")
            subway.add_link("C", "D")
            result = [before, subway.are_connected("A", "E"), subway.are_connected("E", "B")]
        ''', [False, True, True], label="example"),
        T(2, '''
            subway = SubwayMap(["P", "Q", "R", "S"], [])
            out = [subway.are_connected("P", "S")]
            subway.add_link("P", "Q"); subway.add_link("R", "S"); out.append(subway.are_connected("P", "S"))
            subway.add_link("Q", "P"); out.append(subway.are_connected("Q", "R"))
            subway.add_link("S", "Q"); out.append(subway.are_connected("P", "R"))
            result = out
        ''', [False, False, False, True], label="built up from no links"),
        T(2, _with(SUBWAY_HELPERS, """
            rng, stations, _ = network(2, 100_000, 0)
            subway = SubwayMap(stations, [])
            n, yes = len(stations), 0
            for _ in range(100_000):
                subway.add_link(stations[rng.randrange(n)], stations[rng.randrange(n)])
                yes += subway.are_connected(stations[rng.randrange(n)], stations[rng.randrange(n)])
            result = yes
        """), 16239, label="100,000 links interleaved with 100,000 queries", time_limit_ms=3000),
        T(3, '''
            subway = SubwayMap(["A", "B", "C", "D", "E"], [("A", "B"), ("B", "C"), ("D", "E")])
            first = subway.route("A", "E")
            subway.add_link("C", "D")
            result = [first, subway.route("A", "E"), subway.route("A", "A"), subway.route("E", "C")]
        ''', [[], ["A", "B", "C", "D", "E"], ["A"], ["E", "D", "C"]], label="example"),
        T(3, '''
            subway = SubwayMap(list("ABCDEFG"), [("A", "B"), ("B", "C"), ("C", "D"), ("D", "E"), ("A", "F"), ("F", "E"), ("E", "G")])
            result = [subway.route("A", "E"), subway.route("A", "G")]
        ''', [["A", "F", "E"], ["A", "F", "E", "G"]], label="the shortcut beats the long way round"),
        T(3, _with(SUBWAY_HELPERS, """
            rng, stations, links = network(3, 40_000, 60_000)
            subway = SubwayMap(stations, links[:30_000])
            for a, b in links[30_000:]:
                subway.add_link(a, b)
            bad = []
            for _ in range(6):
                a, b = stations[rng.randrange(len(stations))], stations[rng.randrange(len(stations))]
                path, want = subway.route(a, b), hops(links, a, b)
                if want is None:
                    ok = path == []
                else:
                    ok = len(path) == want + 1 and valid_route(links, path, a, b)
                if not ok:
                    bad.append((a, b))
            result = bad
        """), [], label="40,000 stations: routes are real and as short as possible", time_limit_ms=5000),
    ],
}

EDITORIALS["bb-subway"] = [
    """
**What this part adds:** the data-structure choice for many queries.

**How to spot it:** "are these two connected?", asked many times, with only the answer yes or
no, is **connected components**. Precompute which component each station is in, and a query is
a comparison. Union-find does the precomputation incrementally, which part 2 needs.

**Brute force:** BFS from `a` until you find `b` or run out: O(V + E) per query. Fine for one
query, which is what the report says to start with; 200,000 of them on 100,000 stations is far
too slow.

**Idea:** union-find. Each station points to a parent; following parents reaches the
component's root. A link merges two components by pointing one root at the other. Two stations
are connected exactly when they have the same root. Union by size keeps the trees shallow;
path compression flattens them as you search.

**Walkthrough** (the example):

```text
start      A B C D E each their own root
link A-B   root(B) := A        {A, B}
link B-C   root(C) := A        {A, B, C}
link D-E   root(E) := D        {D, E}
A, C: roots A, A -> True
A, D: roots A, D -> False
```

**Steps:**

1. `parent[s] = s`, `size[s] = 1` for every station.
2. For each link, find both roots; if different, attach the smaller tree under the larger.
3. `are_connected(a, b)`: `find(a) == find(b)`.

**Complexity:** O(alpha(n)) amortised per operation, effectively constant; O(n) space.

**Pitfalls:**

- A recursive `find`: before compression a chain can be long, and Python's recursion limit is
  1,000 (the 50,000-station line).
- Forgetting that a station with no links is still connected to itself.
- Labelling components with one DFS at construction: correct for part 1, but part 2's added
  links would force a relabel each time.
""",
    """
**What this part adds:** links between queries.

**Idea:** union-find already handles it: `add_link` is the same union the constructor does.
That's the reason to prefer it over precomputed component labels, which would need a relabel
(O(n)) per added link.

**Walkthrough:** after the example, `add_link("C", "D")` finds roots A (size 3) and D (size
2) and attaches D under A. Now E's chain is E -> D -> A, so `are_connected("A", "E")` is
True.

**Complexity:** O(alpha(n)) per link and per query.

**Pitfalls:**

- Rebuilding the components (or running a BFS) on each `add_link`: O(n) each, 10^10 in the
  interleaved test.
""",
    """
**What this part adds:** the actual route, which union-find can't give.

**Idea:** union-find only knows *whether* stations are connected, not *how*. Keep an
adjacency list alongside it (every link, in both directions) and, for a route, run a BFS from
`a` recording each station's predecessor; walk back from `b` and reverse. Check
`are_connected` first, so a hopeless search is O(alpha(n)) instead of exploring a whole
component.

**Walkthrough** (the shortcut test): from A, BFS reaches B and F at distance 1; C and E at
distance 2 (E through F). Walking back from E: E -> F -> A, reversed `["A", "F", "E"]`.

**Complexity:** O(V + E) per route, O(V + E) space for the adjacency list.

**Pitfalls:**

- DFS for the route: it finds *a* route, not the shortest.
- Marking stations visited when they're dequeued instead of when they're enqueued: still
  correct, but the queue can hold duplicates.

**Follow-ups:**

- Travel times: Dijkstra (discussion).
- Closed links: discussion.
- Very large, slowly changing networks: discussion.
""",
]

DISCUSSION_ANSWERS["bb-subway"] = [
    """BFS per query is right when there are **few queries** or the graph **changes in ways
union-find can't follow** (removals). It needs no preprocessing and answers more than
connectivity (distance, the route).

Union-find is right for **many queries** on a graph that only **grows**: near-O(1) per query
and per added link.

At 10 million stations rebuilt hourly: build the components once per rebuild (union-find over
all links, or a parallel connected-components job), publish an immutable map from station to
component id, and serve queries from it with no locking. Swap in the new map atomically when
the next build finishes. Links added between rebuilds can go into a small union-find on top,
or wait for the next build if an hour of staleness is acceptable. That's the batch-versus-
incremental trade-off the report mentions.""",
    """Union-find can't split a component: it never records which link joined which pieces, so
there's nothing to undo. Options:

- **Recompute** components after a removal (or a batch of them): O(V + E), fine if removals
  are rare.
- **Answer queries with BFS** while removals are frequent; no stale structure to maintain.
- **Offline trick:** if all operations are known in advance, process them **in reverse**.
  Removals become additions, and union-find works again.
- **Fully dynamic connectivity** structures (for example Holm, de Lichtenberg and Thorup's)
  support insertions and deletions in polylogarithmic amortised time, but they're far beyond an
  interview. Naming them, and choosing recompute-on-removal, is the realistic answer.""",
    """BFS finds the fewest **links**, because every link counts the same. With travel times it
can pick a route with fewer, slower links. Use **Dijkstra**: a min-heap of
`(time so far, station)`, popping the closest unsettled station, relaxing its links, and
recording the predecessor whenever a link improves a time. Rebuild the route from the
predecessors as before. O((V + E) log V) with a heap.

Things to mention: times must be non-negative (they are); transfers between lines can be
modelled as extra edges with a transfer time; and if the same pair is asked for often, cache
results or precompute (A* with a straight-line-distance heuristic speeds up single queries on
geographic networks).""",
]
SUBWAY["editorial"] = EDITORIALS["bb-subway"]
SUBWAY["discussion_answers"] = DISCUSSION_ANSWERS["bb-subway"]


# ============================================================ top-k tickers
TICKERS_SOLUTION = '''import heapq


class TickerBoard:
    def __init__(self):
        self.counts = {}
        self.heap = []          # (-count, symbol); entries go stale when a count changes

    def insert(self, symbol: str) -> None:
        count = self.counts.get(symbol, 0) + 1
        self.counts[symbol] = count
        heapq.heappush(self.heap, (-count, symbol))

    def delete(self, symbol: str) -> None:
        count = self.counts.get(symbol, 0)
        if count == 0:
            return                               # nothing to remove: a no-op
        if count == 1:
            del self.counts[symbol]
        else:
            self.counts[symbol] = count - 1
            heapq.heappush(self.heap, (-(count - 1), symbol))

    def top_k(self, k: int) -> list:
        found, keep = [], []
        while self.heap and len(found) < k:
            neg, symbol = heapq.heappop(self.heap)
            if self.counts.get(symbol) != -neg:
                continue                         # stale: drop it for good
            if found and found[-1] == symbol:
                continue                         # a duplicate of the entry just taken
            found.append(symbol)
            keep.append((neg, symbol))
        for entry in keep:                       # the live entries go back
            heapq.heappush(self.heap, entry)
        return found
'''

TICKERS_HELPERS = '''
import random as _random


def ref_top(counts, k):
    return [s for s, c in sorted(counts.items(), key=lambda x: (-x[1], x[0])) if c > 0][:k]


def workload(board, seed, symbols, ops, sample_every):
    rng = _random.Random(seed)
    names = [f"T{i:04d}" for i in range(symbols)]
    for name in names:
        board.insert(name)
    seen = []
    for i in range(ops):
        name = names[rng.randrange(symbols)]
        if rng.random() < 0.7:
            board.insert(name)
        else:
            board.delete(name)
        top = board.top_k(10)
        if i % sample_every == 0:
            seen.append(top)
    return seen
'''

TICKERS = {
    "id": "bb-top-k-tickers",
    "title": "Top-K Frequent Tickers",
    "difficulty": "Medium",
    "category": CATEGORY,
    "stage": "Phone screen / onsite",
    "tags": ["design", "heap", "hash map"],
    "entry": "TickerBoard",
    "mode": "script",
    "target_minutes": 35,
    "timeout": 40,
    "description": """
*Reported from Bloomberg phone screens and onsite coding, last in January 2026: an online
top-K, where symbols arrive and leave and `topK` is the hot call. The report leaves two rules
to clarify; the statement fixes them: deleting an absent symbol does nothing, and ties go to
the **alphabetically smaller** symbol (the report's example allows either order).*

```python
class TickerBoard:
    def insert(self, symbol: str) -> None: ...    # one more occurrence
    def delete(self, symbol: str) -> None: ...    # one fewer; nothing happens at count 0
    def top_k(self, k: int) -> list[str]: ...
```

`top_k` returns up to `k` symbols with a **positive** count, highest count first; equal
counts go in alphabetical order (ordinary string comparison). If fewer than `k` symbols have
a positive count, return them all. `k >= 0`; `top_k(0)` is `[]`. Symbols are non-empty strings.

```python
board = TickerBoard()
for s in ["AAPL", "MSFT", "AAPL", "GOOG"]:
    board.insert(s)
board.top_k(2)      # ["AAPL", "GOOG"]: AAPL 2; GOOG and MSFT tie at 1, GOOG sorts first
board.delete("AAPL")
board.top_k(2)      # ["AAPL", "GOOG"]: all three at 1
board.top_k(5)      # ["AAPL", "GOOG", "MSFT"]
board.delete("IBM") # no-op
```
""",
    "parts": [
        {
            "title": "Insert, delete, top K",
            "description": """
Implement the class. Up to 2,000 operations: any correct approach fits.
""",
        },
        {
            "title": "top_k is the hot call",
            "description": """
Now there are 3,000 symbols and `top_k(10)` is called after **every** one of 60,000 inserts
and deletes. Sorting or scanning every symbol per `top_k` call is too slow; make `top_k`
cost about `k` operations plus whatever cleanup earlier changes left behind.
""",
        },
    ],
    "discussion": [
        "Compare three designs: re-scan the counts per call, a lazy max-heap, and LFU-style count buckets. Which would you ship when topK is called 1,000 times per insert, and when it's the other way round?",
        "Billions of ticks a day across many machines: how do you keep an exact top-K, and when is an approximate one acceptable?",
        "Why can't a min-heap of size k, maintained on insert, handle delete?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `heapq` is a min-heap on a plain list; push `(-count, symbol)` to get the highest count
  first and, on ties, the smaller symbol first, because tuples compare element by element.
- There's no decrease-key in `heapq` (nor in Java's `PriorityQueue`): push a new entry and
  skip stale ones when they surface ("lazy deletion").
- `heapq.nsmallest(k, iterable)` is the O(n log k) scan, the part 1 answer that part 2 rules
  out.
""",
    "starter": '''class TickerBoard:
    def __init__(self):
        pass

    def insert(self, symbol: str) -> None:
        pass

    def delete(self, symbol: str) -> None:
        pass

    def top_k(self, k: int) -> list:
        pass
''',
    "solution": TICKERS_SOLUTION,
    "tests": [
        T(1, '''
            board = TickerBoard()
            for s in ["AAPL", "MSFT", "AAPL", "GOOG"]:
                board.insert(s)
            out = [board.top_k(2)]
            board.delete("AAPL")
            out += [board.top_k(2), board.top_k(5)]
            board.delete("IBM")
            out.append(board.top_k(5))
            result = out
        ''', [["AAPL", "GOOG"], ["AAPL", "GOOG"], ["AAPL", "GOOG", "MSFT"], ["AAPL", "GOOG", "MSFT"]], label="example"),
        T(1, '''
            board = TickerBoard()
            out = [board.top_k(3)]
            board.insert("X"); board.delete("X"); board.delete("X")
            out.append(board.top_k(3))
            board.insert("X"); board.insert("Y"); board.insert("X"); board.delete("X"); board.insert("X")
            out += [board.top_k(1), board.top_k(0), board.top_k(3)]
            result = out
        ''', [[], [], ["X"], [], ["X", "Y"]], label="empty; back to zero; extra deletes; a count that goes up, down and up"),
        T(1, _with(TICKERS_HELPERS, """
            rng = _random.Random(1)
            wrong = 0
            for _ in range(100):
                board, counts = TickerBoard(), {}
                for _ in range(200):
                    s, x = rng.choice("ABCDEFG"), rng.random()
                    if x < 0.5:
                        board.insert(s); counts[s] = counts.get(s, 0) + 1
                    elif x < 0.75:
                        board.delete(s); counts[s] = max(counts.get(s, 0) - 1, 0)
                    else:
                        k = rng.randint(0, 9)
                        wrong += board.top_k(k) != ref_top(counts, k)
            result = wrong
        """), 0, label="100 random sessions against sorting the counts"),
        T(2, _with(TICKERS_HELPERS, """
            seen = workload(TickerBoard(), 7, 3000, 60_000, 6_000)
            result = [len({tuple(top) for top in seen}), seen[5], seen[-1]]
        """), [10, ["T1693", "T0164", "T0509", "T1926", "T2688", "T2984", "T0631", "T1200", "T2405", "T2820"],
               ["T0509", "T0160", "T1926", "T0164", "T0377", "T1369", "T0093", "T0599", "T0832", "T0869"]], label="3,000 symbols, top_k(10) after each of 60,000 updates", time_limit_ms=5000),
    ],
}

EDITORIALS["bb-top-k-tickers"] = [
    """
**What this part adds:** the rules: counts, the tie-break, deletes.

**How to spot it:** "top K of something that keeps changing" is a data-structure question, not
a one-shot sort. Settle the rules first (the report says to): what a delete of an absent symbol
does, and how ties break. Here: no-op, and alphabetical.

**Brute force:** a dict of counts; `top_k` sorts all positive counts by `(-count, symbol)` and
takes `k`. O(n log n) per call; correct, and enough for part 1.

**Idea (for part 2 already):** a dict of counts plus a **lazy max-heap** of `(-count, symbol)`
entries. Every change pushes the new entry; old entries become stale but stay in the heap.
`top_k` pops entries, discarding any whose count no longer matches the dict, until it has `k`
live ones, then pushes those back.

**Walkthrough** (the example):

```text
insert AAPL, MSFT, AAPL, GOOG
heap: (-1,AAPL) (-1,MSFT) (-2,AAPL) (-1,GOOG)        counts AAPL 2, MSFT 1, GOOG 1
top_k(2): pop (-2,AAPL) live; pop (-1,AAPL) stale (count is 2), dropped;
          pop (-1,GOOG) live -> ["AAPL", "GOOG"]; push both back
delete AAPL: counts AAPL 1, push (-1,AAPL)
top_k(2): pop (-2,AAPL) stale (count is 1 now), dropped; pop (-1,AAPL) live;
          pop (-1,GOOG) live -> ["AAPL", "GOOG"]
```

**Steps:**

1. `insert`: bump the count, push `(-count, symbol)`.
2. `delete`: no-op at 0; otherwise lower the count (remove the key at 0) and push the new entry.
3. `top_k`: pop until `k` live, distinct symbols; drop stale entries; push the live ones back.

**Complexity:** see part 2.

**Pitfalls:**

- Returning symbols whose count fell to 0.
- Ties by insertion order or arbitrary dict order: the statement fixes alphabetical.
- A delete that pushes nothing: the symbol's live entry would then be missing.
""",
    """
**What this part adds:** making the hot call cheap.

**Idea:** the lazy heap from part 1. Why it's fast: each insert or delete pushes one entry
(O(log n)). A `top_k` pops the `k` live entries it returns (and pushes them back), plus some
stale ones. A stale entry, once popped, is gone for good, and each update creates at most one
stale entry, so all the stale pops over the whole run cost at most the number of updates.
Per call that's O(k log n) plus amortised O(log n) per earlier update.

One subtlety: the same live entry can be in the heap twice (a count goes 2 -> 3 -> 2, and both
`(-2, s)` entries match again). Equal tuples pop one after the other, so skip a symbol equal to
the last one taken.

**Walkthrough** (a duplicate): insert X twice, then X again, then delete X: the heap holds
`(-1,X) (-2,X) (-3,X) (-2,X)`, and the count is 2. `top_k(1)` pops `(-3,X)`: stale, dropped.
Then `(-2,X)`: live, taken. The second `(-2,X)` is never reached for k = 1; for a larger k it's
skipped as a duplicate.

**Complexity:** O(log n) per update, O(k log n) amortised per `top_k`; the heap holds at most
one entry per update since the last time it was cleaned.

**Pitfalls:**

- Not pushing the live entries back: the next `top_k` loses them.
- `heapq.nsmallest(k, counts.items())` per call: O(n log k), about 3,000 steps per call here,
  over 20 times slower than the heap on this workload.

**Follow-ups:**

- LFU-style buckets for O(1) updates (discussion).
- Distributed and approximate top-K (discussion).
""",
]

DISCUSSION_ANSWERS["bb-top-k-tickers"] = [
    """- **Re-scan per call:** O(1) updates, O(n log k) per `top_k`. Best when `top_k` is rare.
- **Lazy max-heap:** O(log n) updates, about O(k log n) per `top_k` plus amortised cleanup.
  Simple and good when `top_k` is frequent and `k` is small.
- **Count buckets (as in an LFU cache):** a map from count to the symbols with that count, in
  a doubly linked list of buckets ordered by count. An insert moves a symbol up one bucket, a
  delete down one, O(1) each. `top_k` walks buckets from the top. Ties must be alphabetical, so
  each bucket needs a sorted structure (or a sort of only the bucket you stop in).

With `top_k` called 1,000 times per insert, the buckets or the heap both work. Buckets give
O(k) reads and O(1) updates, but the code is longer. Precomputing the answer after each update
(caching the top-K list) is also reasonable then. With updates 1,000 times more frequent than
reads, the re-scan is simplest and fastest overall.""",
    """**Exact:** partition symbols across machines by hash, so each symbol's count lives on one
machine. Each machine keeps its own local top-K. The global top-K is a merge of those per-shard
lists, because a symbol in the global top-K must be in its own shard's top-K. A periodic merger
(every second) serves reads from the merged list. Counts are often windowed ("last 5
minutes"), which needs time buckets per symbol.

**Approximate:** when exactness isn't needed or memory is tight, a **Count-Min Sketch** (a few
rows of counters indexed by hashes) estimates counts in fixed memory, with only over-counts
(the error is bounded by `epsilon * total` with probability `1 - delta`). Keep a heap of the
symbols with the highest estimates. **Space-Saving** / Misra-Gries keep a fixed number of
counters and give guaranteed heavy hitters. Say which errors are acceptable (a trading screen
can't show a wrong ranking; a "trending" widget can) before choosing.""",
    """A size-k min-heap keeps only the current top `k`. Its weakness is **forgetting**: anything
that falls out is gone. After a delete lowers a top-K symbol's count, the right replacement
might be a symbol that was evicted from the heap long ago, and the heap has no way to find it
without a full re-scan.

It also can't change an entry's priority in place (no decrease-key), so even updating the
deleted symbol's own count inside the heap needs a rebuild or lazy entries. That's why the
online version keeps **all** symbols in the structure (the lazy heap holds an entry for every
live symbol, and buckets hold every symbol) rather than only the current winners.""",
]
TICKERS["editorial"] = EDITORIALS["bb-top-k-tickers"]
TICKERS["discussion_answers"] = DISCUSSION_ANSWERS["bb-top-k-tickers"]


# ============================================================ flatten a multilevel list
FLATTEN_SOLUTION = '''class Node:
    def __init__(self, val, prev=None, next=None, child=None):
        self.val, self.prev, self.next, self.child = val, prev, next, child


def flatten(head):
    node = head
    while node:
        if node.child:
            child, after = node.child, node.next
            tail = child
            while tail.next:                     # the child level's last node
                tail = tail.next
            node.next, child.prev = child, node  # splice the child level in after node
            node.child = None
            tail.next = after
            if after:
                after.prev = tail                # the back link the report warns about
        node = node.next                         # walk into the spliced level next
    return head
'''

FLATTEN_HELPERS = '''
def build(spec):
    """[1, 2, (3, [7, 8]), 4]: a tuple is (value, child level). Iterative, so deep specs work."""
    def level(items):
        head = prev = None
        pending = []
        for item in items:
            val, kids = item if isinstance(item, tuple) else (item, None)
            node = Node(val)
            node.prev = prev
            if prev:
                prev.next = node
            else:
                head = node
            prev = node
            if kids:
                pending.append((node, kids))
        return head, pending
    if not spec:
        return None
    head, todo = level(spec)
    while todo:
        node, kids = todo.pop()
        node.child, more = level(kids)
        todo.extend(more)
    return head


def check(head):
    """The values in order, or what's wrong with the links."""
    values, prev, node = [], None, head
    while node:
        if node.prev is not prev:
            return f"wrong prev at {node.val}"
        if node.child is not None:
            return f"child left at {node.val}"
        values.append(node.val)
        prev, node = node, node.next
    return values


def nested(depth):
    spec = [depth]
    for v in range(depth - 1, 0, -1):
        spec = [(v, spec)]
    return spec
'''

FLATTEN = {
    "id": "bb-flatten-multilevel",
    "title": "Flatten a Multilevel Doubly Linked List",
    "difficulty": "Medium",
    "category": CATEGORY,
    "stage": "Phone screen / onsite",
    "tags": ["linked list", "recursion"],
    "entry": "flatten",
    "mode": "script",
    "target_minutes": 30,
    "timeout": 30,
    "description": """
*Reported from Bloomberg phone screens and onsite coding, last in January 2026. This is
LeetCode 430. The report says interviewers push for the iterative version after the recursive
one; part 2 makes that concrete with a list nested 100,000 levels deep.*

Each node has `val`, `prev`, `next` and `child`. A `child` points to the head of another
doubly linked list (whose `prev` is `None`), whose nodes may have children too.

```python
def flatten(head: Node) -> Node: ...
```

Flatten it **in place** into one level: a node's child list goes between the node and its
`next`, recursively. Afterwards every `child` is `None` and every `prev` points back to the
previous node. Return the head (`None` for an empty list). The `Node` class is in the starter;
don't rename it, the tests build lists with it.

In the examples, lists are written as `[1, 2, (3, [7, 8]), 4]`: a tuple is a node with a
child list.

```text
1 - 2 - 3 - 4 - 5 - 6
        |
        7 - 8 - 9 - 10
            |
            11 - 12
```

```python
flatten(build([1, 2, (3, [7, (8, [11, 12]), 9, 10]), 4, 5, 6]))
# 1 2 3 7 8 11 12 9 10 4 5 6

flatten(build([(1, [3]), 2]))    # 1 3 2
```
""",
    "parts": [
        {
            "title": "Flatten",
            "description": """
Lists have up to 1,000 nodes, nested up to 50 levels.

Edge cases to check: an empty list, a head with a child and no `next`, and a child list whose
last node has a child of its own.
""",
        },
        {
            "title": "Very deep nesting",
            "description": """
Now lists are nested up to **100,000 levels** deep (each level holding one node whose child is
the next level), and up to 200,000 nodes. Python's recursion limit is 1,000 frames.
""",
        },
    ],
    "discussion": [
        "Dry-run your pointer updates on [1, (2, [3]), 4], naming every assignment. Which one is the bug the report says interviewers catch?",
        "Write the recursive version and the explicit-stack version. Which uses O(1) extra space, if either?",
        "Why is depth-first the natural order here, and what would a breadth-first flatten produce?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `node.next, child.prev = child, node` assigns both at once; the right side is evaluated
  first, so no temporary is needed.
- `while node:` stops at `None`, Java's `while (node != null)`.
- `is` compares identity: in your own checks, use `node.prev is prev`, not `==`.
- Python's default recursion limit is 1,000; Java's stack typically allows a few thousand to
  tens of thousands of frames. Neither survives 100,000 levels.
""",
    "starter": '''class Node:
    def __init__(self, val, prev=None, next=None, child=None):
        self.val, self.prev, self.next, self.child = val, prev, next, child


def flatten(head):
    pass
''',
    "solution": FLATTEN_SOLUTION,
    "tests": [
        T(1, _with(FLATTEN_HELPERS, 'result = [check(flatten(build([1, 2, (3, [7, (8, [11, 12]), 9, 10]), 4, 5, 6]))), check(flatten(build([(1, [3]), 2])))]'),
          [[1, 2, 3, 7, 8, 11, 12, 9, 10, 4, 5, 6], [1, 3, 2]], label="examples"),
        T(1, _with(FLATTEN_HELPERS, 'result = [flatten(None), check(flatten(build([5]))), check(flatten(build([(1, [2])]))), check(flatten(build([1, (2, [3, (4, [5])])])))]'),
          [None, [5], [1, 2], [1, 2, 3, 4, 5]],
          label="empty; one node; a head with only a child; a child list's last node has a child"),
        T(1, _with(FLATTEN_HELPERS, 'result = [check(flatten(build([(1, [(2, [(3, [4])])]), 5]))), check(flatten(build([(1, [2]), (3, [4]), (5, [6])])))]'),
          [[1, 2, 3, 4, 5], [1, 2, 3, 4, 5, 6]], label="children of children at the head; several children on one level"),
        T(1, _with(FLATTEN_HELPERS, """
            import random
            rng = random.Random(1)
            counter = [0]

            def rand_level(depth):
                items = []
                for _ in range(rng.randint(1, 4)):
                    counter[0] += 1
                    v = counter[0]
                    items.append((v, rand_level(depth + 1)) if depth < 6 and rng.random() < 0.3 else v)
                return items

            def expected(spec):
                out = []
                for item in spec:
                    if isinstance(item, tuple):
                        out.append(item[0])
                        out += expected(item[1])
                    else:
                        out.append(item)
                return out

            wrong = 0
            for _ in range(300):
                counter[0] = 0
                spec = rand_level(0)
                wrong += check(flatten(build(spec))) != expected(spec)
            result = wrong
        """), 0, label="300 random lists"),
        T(1, _with(FLATTEN_HELPERS, """
            head = build([(1, [2, (3, [4])]), 5])
            first = head
            flat = flatten(head)
            result = [flat is first, check(flat)]
        """), [True, [1, 2, 3, 4, 5]], label="returns the same head node, rewired in place"),
        T(2, _with(FLATTEN_HELPERS, """
            values = check(flatten(build(nested(100_000))))
            result = [values == list(range(1, 100_001))]
        """), [True], label="100,000 levels deep", time_limit_ms=3000),
        T(2, _with(FLATTEN_HELPERS, """
            spec = nested(50_000) + list(range(50_001, 150_001))
            values = check(flatten(build(spec)))
            result = [values == list(range(1, 150_001))]
        """), [True], label="50,000 levels, then a long first level", time_limit_ms=3000),
    ],
}

EDITORIALS["bb-flatten-multilevel"] = [
    """
**What this part adds:** the splice, with both directions of every link.

**How to spot it:** "insert this sub-list between a node and its next" is a **splice**: four
pointer assignments around the join points. "Children inside children" sounds like recursion,
but the splice itself makes the nesting go away: after splicing a child level in, keep walking
forward, and you'll walk into the spliced nodes and splice their children too.

**Brute force:** collect the values in depth-first order into an array, then build a new list.
It gives the right values but isn't in place, and the tests check that the original head comes
back rewired.

**Idea:** walk with `node`. At a node with a child: find the child level's tail, then
link `node <-> child` and `tail <-> after` (the old `node.next`), and clear `node.child`.
Continue with `node.next`, which is now the child: any grandchildren get spliced when the walk
reaches them.

**Walkthrough** `[1, (2, [3]), 4]`:

```text
node 1: no child, move on
node 2: child 3, after 4, tail 3 (no next)
        2.next = 3, 3.prev = 2, 2.child = None
        3.next = 4, 4.prev = 3
node 3: no child
node 4: no child, done -> 1 2 3 4
```

**Steps:**

1. `node = head`.
2. While `node`: if it has a child, find the tail, splice, clear the child.
3. `node = node.next`. Return `head`.

**Complexity:** O(n) time: each node is passed once by the main walk and at most once by a
tail search (when its level is spliced). O(1) extra space.

**Pitfalls:**

- Forgetting `after.prev = tail`: forward links look right, but walking backwards skips the
  whole child level. This is the bug the report says interviewers catch in the dry run.
- Leaving `child` set.
- Forgetting `child.prev = node`: the child's head still has `prev = None`.
- Saving `after` after already changing `node.next`.
""",
    """
**What this part adds:** depth the call stack can't hold.

**Idea:** part 1's walk is already iterative and uses O(1) extra space, so it passes unchanged.
A recursive solution (flatten the child, get its tail, splice) needs one frame per level and
fails at 100,000 levels. The explicit-stack alternative pushes the saved `next` before going into
a child and pops it when a level ends: O(depth) space, but no recursion.

**Walkthrough** (`nested(3)` = `[(1, [(2, [3])])]`): at 1, splice level `[2]` in: 1 - 2. Walk
to 2, splice `[3]` in: 1 - 2 - 3. Walk to 3: done. The depth never builds up anywhere.

**Complexity:** O(n) time, O(1) space.

**Pitfalls:**

- `sys.setrecursionlimit(200_000)`: lifts Python's check but not the real C stack, which can
  crash the interpreter outright. In Java the equivalent is a `StackOverflowError`.

**Follow-ups:**

- Undo the flatten (rebuild the levels): impossible without having recorded where each level
  started; a flatten that also returns the splice points could.
- The same splice idea flattens a binary tree into a linked list in place (LeetCode 114).
""",
]

DISCUSSION_ANSWERS["bb-flatten-multilevel"] = [
    """Nodes: 1 <-> 2 <-> 4, and 2.child = 3.

```text
node = 2, child = 3, after = 4, tail = 3
2.next = 3          (was 4)
3.prev = 2          (was None)
2.child = None
3.next = 4          (was None)
4.prev = 3          (was 2)   <- the one people forget
```

Forward: 1 -> 2 -> 3 -> 4. Backward from 4: 4 -> 3 -> 2 -> 1. Without the last line, 4.prev
still points to 2, so walking backwards jumps from 4 to 2 and skips 3. The forward walk looks
perfect, which is why the bug survives until someone checks `prev`. Saying each assignment as
"node, field, new target" during the dry run is what the report means by narration.""",
    """Recursive: flatten a level, and on a child, recurse to flatten the child level and get its
tail, then splice.

```python
def flatten_rec(head):
    def walk(node):              # flattens from node on, returns the last node
        last = None
        while node:
            nxt = node.next
            if node.child:
                child_tail = walk(node.child)
                node.next, node.child.prev = node.child, node
                node.child = None
                child_tail.next = nxt
                if nxt:
                    nxt.prev = child_tail
                last = child_tail
            else:
                last = node
            node = nxt
        return last
    if head:
        walk(head)
    return head
```

Explicit stack: when a node has a child, push `node.next` (if any), link the node to its child,
and continue; when you reach a node with no `next` and the stack isn't empty, pop and link to
the popped node. Both use O(depth) extra space: frames or stack entries. The tail-search splice
in the editorial is the one that uses O(1), at the cost of walking each child level twice.""",
    """The required order puts a node's whole child list directly after it, before the node's own
`next`. That's **pre-order depth-first**: visit a node, then everything below it, then move
on. In the example, 7 8 11 12 9 10 all come before 4.

Breadth-first would emit level by level: `1 2 3 4 5 6 7 8 9 10 11 12`, all of the top level
first, then all children, then grandchildren. That's a different and much less useful
ordering: it separates a node from its children. So the structural insight is that "insert the
child between me and my next" is depth-first by definition, and any correct solution, recursive
or not, visits in that order.""",
]
FLATTEN["editorial"] = EDITORIALS["bb-flatten-multilevel"]
FLATTEN["discussion_answers"] = DISCUSSION_ANSWERS["bb-flatten-multilevel"]



# ============================================================ valid triangle number
TRIANGLE_SOLUTION = """from math import comb


def triangle_number(nums: list) -> int:
    nums = sorted(nums)
    total = 0
    for k in range(len(nums) - 1, 1, -1):         # nums[k] is the longest side
        i, j = 0, k - 1
        while i < j:
            if nums[i] + nums[j] > nums[k]:
                total += j - i                    # every i' in [i, j) works with this j
                j -= 1
            else:
                i += 1
    return total


def triangle_number_counts(nums: list) -> int:
    top = max(nums, default=0)
    count = [0] * (top + 1)
    for v in nums:
        count[v] += 1
    prefix = [0] * (top + 2)                      # prefix[v] = how many values are below v
    for v in range(top + 1):
        prefix[v + 1] = prefix[v] + count[v]

    def strictly_between(lo, hi):                 # how many values are in (lo, hi]
        hi = min(hi, top)
        return prefix[hi + 1] - prefix[lo + 1] if hi > lo else 0

    values = [v for v in range(1, top + 1) if count[v]]   # a 0 is never a side
    total = 0
    for a, x in enumerate(values):
        cx = count[x]
        total += comb(cx, 3)                                  # x, x, x
        total += comb(cx, 2) * strictly_between(x, 2 * x - 1) # x, x, z with x < z < 2x
        for y in values[a + 1:]:
            cy = count[y]
            total += cx * comb(cy, 2)                         # x, y, y
            total += cx * cy * strictly_between(y, x + y - 1) # x, y, z with y < z < x + y
    return total
"""

TRIANGLE_BRUTE = """
from itertools import combinations


def brute(nums):
    return sum(1 for a, b, c in combinations(nums, 3) if a + b > c and a + c > b and b + c > a)
"""

TRIANGLE = {
    "id": "bb-valid-triangle",
    "title": "Valid Triangle Number",
    "difficulty": "Medium",
    "category": CATEGORY,
    "stage": "Phone screen",
    "tags": ["two pointers", "sorting", "prefix sum"],
    "entry": "triangle_number",
    "mode": "script",
    "target_minutes": 25,
    "timeout": 30,
    "description": """
*From the Bloomberg question list, by title only: no date or details. Part 1 is LeetCode 611.
Part 2 is the app's own follow-up: the same count when the list is too long for O(n^2) but the
lengths are small.*

`nums` holds side lengths (non-negative integers). Count the **triples of positions**
`i < j < k` whose lengths can be the sides of a triangle: each side shorter than the sum of the
other two. A side of length 0 never works, and equal lengths at different positions count as
different triples.
""",
    "parts": [
        {
            "title": "Count the triangles",
            "description": """
```python
def triangle_number(nums: list[int]) -> int: ...
```

Up to 2,000 numbers, each from 0 to 1,000. Checking every triple is about 1.3 billion checks:
too slow.

```python
triangle_number([2, 2, 3, 4])   # 3: (2, 3, 4) twice (either 2), and (2, 2, 3)
triangle_number([4, 2, 3, 4])   # 4: (4, 2, 3), (4, 2, 4), (4, 3, 4), (2, 3, 4)
triangle_number([0, 1, 1])      # 0
```
""",
        },
        {
            "title": "Long lists of short sides",
            "description": """
```python
def triangle_number_counts(nums: list[int]) -> int: ...
```

The same count, but now up to **200,000** numbers, still each from 0 to 1,000. O(n^2) is too
slow; use the small range of lengths.

```python
triangle_number_counts([2, 2, 3, 4])        # 3
triangle_number_counts([7] * 4)             # 4: any 3 of the 4 sevens
triangle_number_counts([1, 2, 3] * 1000)    # 2496501000
```
""",
        },
    ],
    "discussion": [
        "After sorting, why is a + b > c the only check needed for a <= b <= c?",
        "Walk through why the two-pointer loop adds j - i at once. Why does the longest side go in the outer loop and not the shortest?",
        "Change the question to the largest perimeter of any triangle (LeetCode 976). What's the fastest answer?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `sorted(nums)` returns a new list; `nums.sort()` sorts in place (`Arrays.sort`).
- `range(len(nums) - 1, 1, -1)` counts down from the last index to 2.
- `math.comb(n, 3)` is "n choose 3", 0 when n < 3; Python ints don't overflow, but in Java
  the part 2 counts need a `long`.
- A prefix-count list (`prefix[v + 1] = prefix[v] + count[v]`) counts values in a range with
  one subtraction.
""",
    "starter": """def triangle_number(nums: list) -> int:
    pass


def triangle_number_counts(nums: list) -> int:
    pass
""",
    "solution": TRIANGLE_SOLUTION,
    "tests": [
        T(1, 'result = [triangle_number([2, 2, 3, 4]), triangle_number([4, 2, 3, 4]), triangle_number([0, 1, 1])]', [3, 4, 0],
          label="examples"),
        T(1, 'result = [triangle_number([]), triangle_number([5, 5]), triangle_number([0, 0, 0]), triangle_number([1, 2, 3]), triangle_number([7, 7, 7, 7]), triangle_number([1, 1, 1, 1000])]',
          [0, 0, 0, 0, 4, 1], label="too few; zeros; a flat triple (1 + 2 = 3); equal sides; one side too long"),
        T(1, _with(TRIANGLE_BRUTE, """
            import random
            rng = random.Random(1)
            wrong = []
            for _ in range(500):
                nums = [rng.randint(0, 12) for _ in range(rng.randint(0, 12))]
                if triangle_number(nums) != brute(nums):
                    wrong.append(nums)
            result = wrong[:3]
        """), [], label="500 random lists against checking every triple"),
        T(1, '''
            import random
            rng = random.Random(2)
            result = triangle_number([rng.randint(1, 1000) for _ in range(2000)])
        ''', 676969562, label="2,000 numbers", time_limit_ms=3000),
        T(2, 'result = [triangle_number_counts([2, 2, 3, 4]), triangle_number_counts([7] * 4), triangle_number_counts([1, 2, 3] * 1000)]',
          [3, 4, 2496501000], label="examples"),
        T(2, 'result = [triangle_number_counts([]), triangle_number_counts([0] * 10), triangle_number_counts([0, 5, 5, 5]), triangle_number_counts([1, 1000, 1000])]',
          [0, 0, 1, 1], label="empty; all zeros; a zero among valid sides; the widest range"),
        T(2, _with(TRIANGLE_BRUTE, """
            import random
            rng = random.Random(3)
            wrong = []
            for _ in range(500):
                nums = [rng.randint(0, 15) for _ in range(rng.randint(0, 14))]
                if triangle_number_counts(nums) != brute(nums):
                    wrong.append(nums)
            result = wrong[:3]
        """), [], label="500 random lists against checking every triple"),
        T(2, '''
            import random
            rng = random.Random(3)
            result = [triangle_number_counts([rng.randint(0, 1000) for _ in range(200_000)]), triangle_number_counts([7] * 200_000)]
        ''', [663513940097999, 1333313333400000], label="200,000 numbers", time_limit_ms=4000),
    ],
}

EDITORIALS["bb-valid-triangle"] = [
    """
**What this part adds:** sorting turns three checks into one, and two pointers count in bulk.

**How to spot it:** "count triples satisfying an inequality" on numbers you're allowed to sort
is the 3Sum family: fix one element, then sweep the other two with **two pointers**. Sorting
also simplifies the rule: for `a <= b <= c`, only `a + b > c` needs checking (discussion).

**Brute force:** three nested loops over positions: O(n^3), about 1.3 billion checks for 2,000
numbers. The tests use it on small lists.

**Idea:** sort. Fix the **longest** side at index `k`. Put `i` at 0 and `j` at `k - 1`. If
`nums[i] + nums[j] > nums[k]`, then every `i'` from `i` to `j - 1` also works with `j` (those
values are at least `nums[i]`), so add `j - i` at once and move `j` down. Otherwise `nums[i]`
is too short for any partner, so move `i` up.

**Walkthrough** `[2, 2, 3, 4]`:

```text
k = 3 (4):  i=0 (2), j=2 (3): 2 + 3 > 4 -> add 2 (both 2s pair with 3); j = 1
            i=0 (2), j=1 (2): 2 + 2 > 4? no -> i = 1; i == j, stop
k = 2 (3):  i=0 (2), j=1 (2): 2 + 2 > 3 -> add 1; j = 0, stop
total 3
```

**Steps:**

1. Sort.
2. For `k` from the end down to 2: two pointers over `[0, k)`, adding `j - i` on success.

**Complexity:** O(n^2) time after an O(n log n) sort; O(1) extra space besides the sort.

**Pitfalls:**

- Fixing the **shortest** side instead: the pointers no longer move monotonically
  (discussion).
- `>=` instead of `>`: `[1, 2, 3]` is flat, not a triangle.
- Zeros need no special case: `0 + b > c` fails when `b <= c`.
""",
    """
**What this part adds:** a long list of small values, so count by value instead of position.

**Idea:** with lengths at most 1,000, count how many times each length occurs. A triangle is
a choice of lengths `x <= y <= z` with `x + y > z`, and the number of position triples for it
depends only on the counts. Split by which lengths are equal:

```text
x = y = z           C(count[x], 3)
x = y < z           C(count[x], 2) * (how many values in (x, 2x - 1])
x < y = z           count[x] * C(count[y], 2)          (always valid: x + y > y)
x < y < z           count[x] * count[y] * (how many values in (y, x + y - 1])
```

A prefix-count array answers "how many values in a range" in O(1). Zero is skipped: it's
never a side.

**Walkthrough** `[2, 2, 3, 4]`, counts `{2: 2, 3: 1, 4: 1}`:

```text
x = 2         C(2, 3) = 0;  C(2, 2) * values in (2, 3] = 1 * 1 = 1     (2, 2, 3)
x = 2, y = 3  2 * C(1, 2) = 0;  2 * 1 * values in (3, 4] = 2           (2, 3, 4) twice
x = 2, y = 4  values in (4, 5] = 0
x = 3, y = 4  values in (4, 6] = 0
total 3
```

**Complexity:** O(n + V^2) for lengths up to V = 1,000: about a million pair steps, however
long the list is. O(V) space.

**Pitfalls:**

- Counting `x, x, z` with `count[x] ** 2`: that pairs a position with itself; it's
  `C(count, 2)`.
- Forgetting to cap the range at the largest value (`x + y - 1` can exceed it).
- Including 0 as a value: `0, y, y` would be counted by the `x < y = z` case.

**Follow-ups:**

- The largest perimeter (discussion).
- Listing the triangles: the output alone can be O(n^3), so counting is the only scalable form.
""",
]

DISCUSSION_ANSWERS["bb-valid-triangle"] = [
    """A triangle needs all three: `a + b > c`, `a + c > b`, `b + c > a`. Take `a <= b <= c` and
suppose `a + b > c`. Then `a > c - b >= 0`, so `a` is positive.

- `a + c > b`: `c >= b` and `a > 0`, so `a + c > b`.
- `b + c > a`: `c >= a` and `b >= a > 0`, so `b + c > a`.

So once the three are sorted, "the two shorter sides beat the longest" is the whole test. That's
why sorting first is the key step: it turns a three-way check into one comparison and makes the
two-pointer sweep possible.""",
    """With `k` fixed as the longest side and `nums` sorted, take `i < j < k`. If
`nums[i] + nums[j] > nums[k]`, then for every `i'` with `i <= i' < j`, `nums[i'] >= nums[i]`,
so `nums[i'] + nums[j] > nums[k]` too. That's `j - i` triangles found in one step, all using
`j`; then `j` is done, so move it down. If the check fails, `nums[i]` is too short even with the
largest remaining partner `nums[j]`, so it fails with every smaller partner too: move `i` up.

Each step moves one pointer, so the sweep for one `k` is O(k), and O(n^2) overall.

If you fix the **shortest** side `a` instead, you need `b <= c` with `a + b > c`, and moving
either pointer can make the check pass or fail. There's no rule for which pointer to move, so
the bulk count doesn't work.""",
    """Sort in descending order and return `a + b + c` for the first three **consecutive** values
`c >= b >= a` with `a + b > c` (0 if none).

Why consecutive values suffice: for a given longest side `c`, the best partners are the next
two largest values. If they don't beat `c`, no smaller pair does, so `c` can't be the longest
side of any triangle; move on. If they do, that's the largest perimeter with that `c`, and any
later `c` gives a smaller one.

O(n log n) for the sort and O(n) for the scan. A good contrast: counting needs pairs, the
maximum needs only neighbours.""",
]
TRIANGLE["editorial"] = EDITORIALS["bb-valid-triangle"]
TRIANGLE["discussion_answers"] = DISCUSSION_ANSWERS["bb-valid-triangle"]



# ============================================================ n-ary huffman decoding
HUFFMAN_SOLUTION = """def decode(tree: list, codes: list) -> str:
    out, node = [], tree
    for code in codes:
        node = node[code]                  # follow the child with that index
        if isinstance(node, str):          # a leaf: emit it and start again at the root
            out.append(node)
            node = tree
    return "".join(out)


class StreamDecoder:
    def __init__(self, tree: list):
        self.tree = tree
        self.node = tree                   # where the half-read code has got to

    def feed(self, codes: list) -> str:
        out = []
        for code in codes:
            self.node = self.node[code]
            if isinstance(self.node, str):
                out.append(self.node)
                self.node = self.tree
        return "".join(out)

    def at_boundary(self) -> bool:
        return self.node is self.tree


def encode(tree: list, text: str) -> list:
    table, stack = {}, [(tree, [])]
    while stack:                           # one walk builds every character's path
        node, path = stack.pop()
        if isinstance(node, str):
            table[node] = path
        else:
            for i, child in enumerate(node):
                stack.append((child, path + [i]))
    out = []
    for ch in text:
        out.extend(table[ch])
    return out
"""

HUFFMAN_HELPERS = """
import random as _random

TREE = [["a", "b"], "c", ["d", ["e", "f"]]]


def random_tree(rng, letters, arity):
    if len(letters) == 1:
        return letters[0] if rng.random() < 0.8 else [letters[0]]
    k = min(len(letters), rng.randint(2, arity))
    cuts = sorted(rng.sample(range(1, len(letters)), k - 1))
    return [random_tree(rng, letters[i:j], arity) for i, j in zip([0] + cuts, cuts + [len(letters)])]


def ref_paths(tree, path=()):
    if isinstance(tree, str):
        return {tree: list(path)}
    out = {}
    for i, child in enumerate(tree):
        out.update(ref_paths(child, path + (i,)))
    return out


def case(rng):
    letters = list("abcdefghijklmnopqrstuvwxyz"[:rng.randint(2, 26)])
    rng.shuffle(letters)
    tree = random_tree(rng, letters, rng.randint(2, 5))
    if isinstance(tree, str):
        tree = [tree]
    text = "".join(rng.choice(letters) for _ in range(rng.randint(0, 30)))
    paths = ref_paths(tree)
    return tree, text, [c for ch in text for c in paths[ch]]
"""

HUFFMAN = {
    "id": "bb-huffman-decode",
    "title": "N-ary Huffman Decoding",
    "difficulty": "Medium",
    "category": CATEGORY,
    "stage": "Phone screen",
    "tags": ["tree", "parsing", "simulation"],
    "entry": "decode",
    "mode": "script",
    "target_minutes": 25,
    "timeout": 30,
    "description": """
*From the Bloomberg question list, with a one-line description and no date. Part 1 is that
description; parts 2 and 3 are the app's own follow-ups (a stream of codes, and the reverse
direction). The report doesn't say how the tree is given; the statement fixes nested lists.*

An encoding tree is given as nested lists: an **internal node** is a list of its children, and
a **leaf** is a one-character string. The root is always a list. Each character appears in
exactly one leaf.

```python
tree = [["a", "b"], "c", ["d", ["e", "f"]]]
#            root
#        /    |    \\
#      0/    1|     \\2
#     [a, b]  c    [d, [e, f]]
```

A code is a child index. Start at the root and follow one child per code; on reaching a leaf,
output its character and go back to the root. So `b` is `0, 1`, `c` is `1`, and `e` is `2, 1, 0`.
""",
    "parts": [
        {
            "title": "Decode",
            "description": """
```python
def decode(tree: list, codes: list[int]) -> str: ...
```

The codes are valid: every index exists, and the sequence ends exactly at a leaf (or is empty).
Up to 1,000,000 codes.

```python
decode(tree, [0, 1, 1, 2, 1, 0, 2, 0, 0, 0])   # "bceda"
decode(tree, [2, 1, 1])                        # "f"
decode(tree, [])                               # ""
```
""",
        },
        {
            "title": "A stream of codes",
            "description": """
```python
class StreamDecoder:
    def __init__(self, tree: list): ...
    def feed(self, codes: list[int]) -> str: ...   # the characters completed by this chunk
    def at_boundary(self) -> bool: ...             # True when no character is half-read
```

Codes now arrive in chunks, and a chunk can end in the middle of a character. `feed` returns
only the characters completed so far; the half-read path carries over to the next chunk.

```python
d = StreamDecoder(tree)
d.feed([0])          # "": half of b
d.at_boundary()      # False
d.feed([1, 1, 2])    # "bc": b completes, c, then half of something under 2
d.feed([1])          # ""
d.feed([0])          # "e"
d.at_boundary()      # True
```
""",
        },
        {
            "title": "Encode",
            "description": """
```python
def encode(tree: list, text: str) -> list[int]: ...
```

The reverse: the codes for `text`. Every character of `text` is in the tree. Up to 200,000
characters, and trees with up to 26 leaves.

```python
encode(tree, "bcfa")   # [0, 1, 1, 2, 1, 1, 0, 0]
```
""",
        },
    ],
    "discussion": [
        "Why does decoding never need to look ahead, i.e. why can't one code sequence decode two ways?",
        "Part 2 keeps one pointer between chunks. What else would a real streaming decoder over bytes need?",
        "How would you build the tree in the first place for an N-ary Huffman code, and what goes wrong if (n - 1) isn't a multiple of (N - 1)?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `isinstance(node, str)` tells a leaf from an internal node (Java: `instanceof`, or a
  `Node` class with an `isLeaf()` method).
- `"".join(out)` builds the string once at the end; `+=` on a string in a loop copies it
  every time (Java's `StringBuilder` versus `String +`).
- `out.extend(path)` appends every code of a path at once.
- Keep state on `self` between calls for part 2: the current node is all a decoder needs.
""",
    "starter": """def decode(tree: list, codes: list) -> str:
    pass


class StreamDecoder:
    def __init__(self, tree: list):
        pass

    def feed(self, codes: list) -> str:
        pass

    def at_boundary(self) -> bool:
        pass


def encode(tree: list, text: str) -> list:
    pass
""",
    "solution": HUFFMAN_SOLUTION,
    "tests": [
        T(1, _with(HUFFMAN_HELPERS, 'result = [decode(TREE, [0, 1, 1, 2, 1, 0, 2, 0, 0, 0]), decode(TREE, [2, 1, 1]), decode(TREE, [])]'),
          ["bceda", "f", ""], label="examples"),
        T(1, _with(HUFFMAN_HELPERS, 'result = [decode(["x", "y"], [1, 0, 0, 1]), decode([["q"]], [0, 0, 0, 0]), decode([["a", ["b", ["c", ["d", "e"]]]]], [0, 1, 1, 1, 1, 0, 0])]'),
          ["yxxy", "qq", "ea"], label="two leaves; a chain of single children; a deep leaf"),
        T(1, _with(HUFFMAN_HELPERS, """
            rng = _random.Random(1)
            wrong = 0
            for _ in range(300):
                tree, text, codes = case(rng)
                wrong += decode(tree, codes) != text
            result = wrong
        """), 0, label="300 random trees"),
        T(1, _with(HUFFMAN_HELPERS, """
            codes = [0, 1, 1, 2, 1, 0, 2, 0, 0, 0] * 100_000
            out = decode(TREE, codes)
            result = [len(out), out[:10]]
        """), [500_000, "bcedabceda"], label="1,000,000 codes", time_limit_ms=3000),
        T(2, _with(HUFFMAN_HELPERS, '''
            d = StreamDecoder(TREE)
            result = [d.feed([0]), d.at_boundary(), d.feed([1, 1, 2]), d.feed([1]), d.feed([0]), d.at_boundary()]
        '''), ["", False, "bc", "", "e", True], label="example"),
        T(2, _with(HUFFMAN_HELPERS, '''
            d, e = StreamDecoder(TREE), StreamDecoder(TREE)
            out = [d.at_boundary(), d.feed([]), d.feed([2, 1]), e.feed([1]), d.feed([1, 1])]
            result = out + [d.at_boundary(), e.at_boundary()]
        '''), [True, "", "", "c", "fc", True, True], label="empty chunks; two decoders don't share state"),
        T(2, _with(HUFFMAN_HELPERS, """
            rng = _random.Random(2)
            wrong = 0
            for _ in range(300):
                tree, text, codes = case(rng)
                d, pieces, i = StreamDecoder(tree), [], 0
                while i < len(codes):
                    j = i + rng.randint(0, 4)
                    pieces.append(d.feed(codes[i:j]))
                    i = j
                wrong += "".join(pieces) != text or not d.at_boundary()
            result = wrong
        """), 0, label="300 random trees, codes cut into random chunks"),
        T(3, _with(HUFFMAN_HELPERS, 'result = [encode(TREE, "bcfa"), encode(TREE, ""), encode(TREE, "eee")]'),
          [[0, 1, 1, 2, 1, 1, 0, 0], [], [2, 1, 0, 2, 1, 0, 2, 1, 0]], label="examples"),
        T(3, _with(HUFFMAN_HELPERS, """
            rng = _random.Random(3)
            wrong = 0
            for _ in range(300):
                tree, text, codes = case(rng)
                wrong += encode(tree, text) != codes or decode(tree, encode(tree, text)) != text
            result = wrong
        """), 0, label="300 random trees: encode matches, and decode undoes it"),
        T(3, _with(HUFFMAN_HELPERS, """
            rng = _random.Random(4)
            letters = list("abcdefghijklmnopqrstuvwxyz")
            tree = random_tree(rng, letters, 4)
            text = "".join(rng.choice(letters) for _ in range(200_000))
            codes = encode(tree, text)
            result = decode(tree, codes) == text
        """), True, label="200,000 characters", time_limit_ms=3000),
    ],
}

EDITORIALS["bb-huffman-decode"] = [
    """
**What this part adds:** walking a tree with a pointer that resets.

**How to spot it:** "follow child i for each code, output at a leaf, go back to the root" is a
tiny state machine whose state is **the current node**. No recursion, no lookahead: one pointer
moved once per code.

**Brute force:** build a table from every character's full code to the character, then grow a
buffer of codes and look it up after each one. It works (codes are prefix-free), but it hashes
a growing tuple per step, where the pointer does O(1).

**Idea:** `node = tree`; for each code, `node = node[code]`; if `node` is a string, append it
and reset `node = tree`.

**Walkthrough** `[0, 1, 1, 2, 1, 0, 2, 0, 0, 0]`:

```text
0 -> [a, b]     1 -> b   emit b, back to root
1 -> c          emit c
2 -> [d, [e,f]] 1 -> [e, f]   0 -> e   emit e
2 -> [d, ...]   0 -> d   emit d
0 -> [a, b]     0 -> a   emit a
-> "bceda"
```

**Steps:**

1. Start at the root.
2. For each code: move to that child; at a leaf, record the character and return to the root.
3. Join the characters.

**Complexity:** O(number of codes) time, O(output) space.

**Pitfalls:**

- Resetting to the root *before* recording the leaf, or forgetting to reset.
- Building the output with `+=` on a string inside the loop: quadratic in the worst case.
- Recursing per character: fine, but a pointer is simpler and has no depth limit.
""",
    """
**What this part adds:** state that survives between calls.

**Idea:** the decoder's only state is the current node. Keep it on `self`; each `feed` runs the
part 1 loop from wherever the last chunk stopped. `at_boundary` is "the current node is the
root".

**Walkthrough** (the example): `feed([0])` stops at `[a, b]` and returns `""`.
`feed([1, 1, 2])` finishes `b`, decodes `c`, and stops at the `[d, [e, f]]` node. `feed([1])`
moves to `[e, f]`. `feed([0])` reaches `e` and returns to the root.

**Complexity:** O(codes in the chunk) per call, O(1) state.

**Pitfalls:**

- Resetting to the root at the start of every `feed`: a character split across chunks is lost.
- A class-level attribute for the current node: every decoder would share it (the second test
  runs two decoders side by side).
""",
    """
**What this part adds:** the reverse direction.

**Idea:** one walk of the tree builds a table from each character to its path (the list of
child indices from the root). Encoding is then a lookup per character.

**Walkthrough:** the table for the example tree is `a: [0, 0]`, `b: [0, 1]`, `c: [1]`,
`d: [2, 0]`, `e: [2, 1, 0]`, `f: [2, 1, 1]`. `"bcfa"` becomes `[0, 1] + [1] + [2, 1, 1] + [0, 0]`.

**Complexity:** O(tree size) to build the table, then O(output) to encode.

**Pitfalls:**

- Searching the tree for each character: O(tree) per character.
- Sharing one mutable path list across branches while walking: every leaf ends up with the
  same (last) path. Copy it (`path + [i]`) or append and pop carefully.

**Follow-ups:**

- Building the tree from frequencies (discussion).
- Real streams of bytes: discussion.
- Detecting corrupt input: an index past the node's children, or a stream that ends off a
  boundary (`at_boundary()` is False at the end).
""",
]

DISCUSSION_ANSWERS["bb-huffman-decode"] = [
    """Characters live only in **leaves**. A character's code is the path from the root to its
leaf, and no leaf lies on the path to another leaf, so no code is a prefix of another code (a
**prefix-free** code). While reading, as long as you're at an internal node, no character can
have ended yet; the moment you reach a leaf, exactly one character has ended. There's never a
choice, so there's never ambiguity and never a need to look ahead.

That's the property Huffman coding relies on. Codes where one is a prefix of another (say
`a = 0` and `b = 01`) would need lookahead or separators.""",
    """With bits or bytes on the wire:

- **Unpacking:** for a binary tree, each byte holds 8 codes; for N-ary, codes are
  `ceil(log2 N)` bits each, so you keep a bit buffer and pull codes out as enough bits arrive.
- **The end:** the last byte is usually padded, so the format must say where the data stops:
  a stored length, or a dedicated end-of-stream symbol in the tree.
- **Validation:** an index beyond the node's children means corrupt input; report it with the
  offset.
- **Speed:** decode several codes at once with a lookup table indexed by the next k bits
  (giving the character and how many bits it used), rather than one step per bit.
- **Back-pressure:** return output incrementally (a generator), so a huge stream isn't held in
  memory.""",
    """Huffman's construction generalises: put every character in a min-heap by frequency,
then repeatedly take the **N** least frequent nodes, make them children of a new node whose
weight is their sum, and push it back, until one node is left.

Each merge turns N nodes into 1, removing N - 1. To end with exactly one node from n
characters, `n - 1` must be divisible by `N - 1`. If it isn't, the last merge has fewer than N
children, and if that short merge happens at the top, the most frequent characters get longer
codes than necessary. The fix is to add **dummy characters with frequency 0** until
`(n - 1) % (N - 1) == 0`, so the short group is absorbed at the bottom, where it costs
nothing. For N = 2 the condition always holds, which is why binary Huffman never needs it.""",
]
HUFFMAN["editorial"] = EDITORIALS["bb-huffman-decode"]
HUFFMAN["discussion_answers"] = DISCUSSION_ANSWERS["bb-huffman-decode"]


# ============================================================ top k frequent words
WORDS_SOLUTION = """import heapq
from collections import Counter


def top_k_frequent(words: list, k: int) -> list:
    counts = Counter(words)
    return heapq.nsmallest(k, counts, key=lambda w: (-counts[w], w))


class WordStream:
    def __init__(self):
        self.counts = {}
        self.heap = []                     # (-count, word); older entries go stale

    def add(self, word: str) -> None:
        count = self.counts.get(word, 0) + 1
        self.counts[word] = count
        heapq.heappush(self.heap, (-count, word))

    def top(self, k: int) -> list:
        found, keep = [], []
        while self.heap and len(found) < k:
            neg, word = heapq.heappop(self.heap)
            if self.counts[word] != -neg:
                continue                   # stale: the word has been seen again since
            if found and found[-1] == word:
                continue
            found.append(word)
            keep.append((neg, word))
        for entry in keep:
            heapq.heappush(self.heap, entry)
        return found
"""

WORDS_HELPERS = """
import random as _random
from collections import Counter as _C


def ref_top(counts, k):
    return [w for w, c in sorted(counts.items(), key=lambda x: (-x[1], x[0]))][:k]


def workload(stream, seed):
    rng = _random.Random(seed)
    names = [f"w{i:05d}" for i in range(20_000)]
    seen = []
    for i in range(60_000):
        stream.add(names[int(rng.random() ** 3 * 20_000)])
        top = stream.top(10)
        if i % 6_000 == 0:
            seen.append(top)
    return seen
"""

WORDS = {
    "id": "bb-top-k-words",
    "title": "Top K Frequent Words, Then a Stream",
    "difficulty": "Medium",
    "category": CATEGORY,
    "stage": "Phone screen",
    "tags": ["heap", "hash map", "design"],
    "entry": "top_k_frequent",
    "mode": "script",
    "target_minutes": 30,
    "timeout": 30,
    "description": """
*From the Bloomberg question list: LeetCode 692, with the follow-up "how would you handle it if
the input were a stream?". The report doesn't say what the stream version must support; part 2
takes the usual reading (words keep arriving, and the top K is asked for at any time) and the
discussion covers the other readings.*

Words are lowercase strings. Rank words by **count, highest first**; equal counts go
**alphabetically**.
""",
    "parts": [
        {
            "title": "Top K of a list",
            "description": """
```python
def top_k_frequent(words: list[str], k: int) -> list[str]: ...
```

Return the `k` highest-ranked words. `1 <= k <=` the number of distinct words. Up to 200,000
words.

```python
top_k_frequent(["i", "love", "leetcode", "i", "love", "coding"], 2)
# ["i", "love"]: both twice; "i" sorts first

top_k_frequent(["the", "day", "is", "sunny", "the", "the", "the", "sunny", "is", "is"], 4)
# ["the", "is", "sunny", "day"]: 4, 3, 2, 1
```

The usual follow-up: can you do it in O(n log k)?
""",
        },
        {
            "title": "A stream of words",
            "description": """
```python
class WordStream:
    def add(self, word: str) -> None: ...
    def top(self, k: int) -> list[str]: ...    # the current top k (all words if fewer; [] for k = 0)
```

Words arrive one at a time, and `top` can be asked at any moment. In the tests, `top(10)` is
called after **every** one of 60,000 words, among 20,000 distinct words: recounting or
re-sorting per call is too slow.

```python
s = WordStream()
for w in ["b", "a", "b"]:
    s.add(w)
s.top(1)      # ["b"]
s.add("a")
s.top(2)      # ["a", "b"]: both twice now
s.top(5)      # ["a", "b"]
```
""",
        },
    ],
    "discussion": [
        "Part 1 in O(n log k): a min-heap of size k. Which element sits at the top of that heap when ties are alphabetical? (It's the trickiest part of LeetCode 692.)",
        "The stream is unbounded and has billions of distinct words. What do you keep, and what accuracy do you give up?",
        "The stream version is often meant as 'top K over the last 10 minutes'. What changes?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `Counter(words)` counts in one call; iterating it yields the distinct words.
- `heapq.nsmallest(k, items, key=...)` keeps a heap of size k internally: O(n log k).
  The key `(-count, word)` puts higher counts first and breaks ties alphabetically.
- Java's `PriorityQueue` needs a comparator for the same order; in Python, tuples compare
  element by element, so the key is the comparator.
- `heapq` has no decrease-key: push a new entry and skip stale ones as they surface.
""",
    "starter": """def top_k_frequent(words: list, k: int) -> list:
    pass


class WordStream:
    def __init__(self):
        pass

    def add(self, word: str) -> None:
        pass

    def top(self, k: int) -> list:
        pass
""",
    "solution": WORDS_SOLUTION,
    "tests": [
        T(1, '''
            result = [top_k_frequent(["i", "love", "leetcode", "i", "love", "coding"], 2),
                      top_k_frequent(["the", "day", "is", "sunny", "the", "the", "the", "sunny", "is", "is"], 4)]
        ''', [["i", "love"], ["the", "is", "sunny", "day"]], label="examples"),
        T(1, '''
            result = [top_k_frequent(["a"], 1), top_k_frequent(["c", "b", "a"], 3), top_k_frequent(["b", "b", "a", "a", "c"], 1),
                      top_k_frequent(["aa", "a", "ab", "a", "aa", "ab"], 2)]
        ''', [["a"], ["a", "b", "c"], ["a"], ["a", "aa"]], label="one word; all tied; a tie at the top; prefixes sort first"),
        T(1, _with(WORDS_HELPERS, """
            rng = _random.Random(1)
            wrong = 0
            for _ in range(300):
                words = [rng.choice(["ab", "a", "b", "ba", "c", "abc"]) for _ in range(rng.randint(1, 30))]
                k = rng.randint(1, len(set(words)))
                wrong += top_k_frequent(words, k) != ref_top(_C(words), k)
            result = wrong
        """), 0, label="300 random lists against sorting the counts"),
        T(1, _with(WORDS_HELPERS, """
            rng = _random.Random(9)
            words = [f"w{int(rng.random() ** 2 * 5000)}" for _ in range(200_000)]
            result = top_k_frequent(words, 25) == ref_top(_C(words), 25)
        """), True, label="200,000 words", time_limit_ms=3000),
        T(2, '''
            s = WordStream()
            for w in ["b", "a", "b"]:
                s.add(w)
            out = [s.top(1)]
            s.add("a")
            result = out + [s.top(2), s.top(5)]
        ''', [["b"], ["a", "b"], ["a", "b"]], label="example"),
        T(2, '''
            s, t = WordStream(), WordStream()
            out = [s.top(3), s.top(0)]
            s.add("x"); t.add("y")
            out += [s.top(3), t.top(3)]
            for w in ["y", "y", "z", "x", "z"]:
                s.add(w)
            result = out + [s.top(3), s.top(2), s.top(1)]
        ''', [[], [], ["x"], ["y"], ["x", "y", "z"], ["x", "y"], ["x"]], label="empty; separate streams; a three-way tie"),
        T(2, _with(WORDS_HELPERS, """
            rng = _random.Random(2)
            wrong = 0
            for _ in range(100):
                s, counts = WordStream(), _C()
                for _ in range(60):
                    w = rng.choice("abcdefg")
                    s.add(w)
                    counts[w] += 1
                    k = rng.randint(0, 8)
                    wrong += s.top(k) != ref_top(counts, k)
            result = wrong
        """), 0, label="100 random streams, top asked after every word"),
        T(2, _with(WORDS_HELPERS, """
            seen = workload(WordStream(), 5)
            result = [seen[0], seen[5], seen[-1]]
        """), [["w04833"], ["w00000", "w00001", "w00002", "w00003", "w00007", "w00005", "w00004", "w00006", "w00008", "w00011"],
               ["w00000", "w00001", "w00002", "w00003", "w00005", "w00004", "w00006", "w00007", "w00009", "w00008"]], label="60,000 words, top(10) after each", time_limit_ms=5000),
    ],
}

EDITORIALS["bb-top-k-words"] = [
    """
**What this part adds:** counting, then a ranking with a tie-break.

**How to spot it:** "the k most frequent" is count-then-select. Selecting k of n is a heap of
size k (O(n log k)) or a sort (O(n log n)); the tie-break decides the key.

**Brute force:** count, then sort all distinct words by `(-count, word)` and take k: O(n log n).
Fully correct, and what the tests compare against.

**Idea:** `Counter`, then `heapq.nsmallest(k, counts, key=lambda w: (-counts[w], w))`. The
smallest keys are the highest counts, then alphabetical. `nsmallest` keeps only k candidates.

**Walkthrough** (the second example): counts `the 4, is 3, sunny 2, day 1`. Keys
`(-4, the)`, `(-3, is)`, `(-2, sunny)`, `(-1, day)`. The 4 smallest in order:
`the, is, sunny, day`.

**Steps:**

1. Count the words.
2. Take the k smallest by `(-count, word)`.

**Complexity:** O(n + d log k) for n words and d distinct ones; O(d) space.

**Pitfalls:**

- `Counter.most_common(k)`: ties come out in first-seen order, not alphabetically.
- A hand-written min-heap of size k with key `(count, word)`: the heap pops the word to
  **evict**, which must be the *lowest* count and, on ties, the alphabetically **largest**.
  `(count, word)` evicts the smallest word instead (discussion).
""",
    """
**What this part adds:** answering `top` at any time while words keep coming.

**Idea:** a dict of counts plus a lazy max-heap of `(-count, word)`. Each `add` pushes the new
entry; the old one for that word becomes stale. `top(k)` pops until it has k live, distinct
words, discarding stale entries for good, then pushes the live ones back. It's the same
structure as [Top-K Frequent Tickers](/problem/bb-top-k-tickers), simpler because counts only
go up.

**Walkthrough** (the example): after `b, a, b`, the heap holds `(-1,b) (-1,a) (-2,b)`.
`top(1)` pops `(-2,b)`: live. After `a` again, `(-2,a)` is pushed. `top(2)` pops `(-2,a)` and
`(-2,b)`, both live: `["a", "b"]`.

**Complexity:** O(log n) per `add`; O(k log n) per `top` plus amortised cleanup, since each
stale entry is discarded once.

**Pitfalls:**

- Recomputing `nsmallest` over all counts per `top`: 20,000 words per call, 60,000 calls.
- Forgetting to push the live entries back after `top`.

**Follow-ups:**

- An unbounded stream with too many words to count exactly (discussion).
- A sliding window ("the last 10 minutes"): discussion.
""",
]

DISCUSSION_ANSWERS["bb-top-k-words"] = [
    """Keep a min-heap of at most k entries whose top is the **worst** of the current top k, so
it's the one evicted when a better word arrives. The worst is the lowest count and, among
equal counts, the alphabetically **largest** word. A min-heap with a plain tuple can't express
"largest word first", so wrap the word:

```python
import heapq
from collections import Counter

class Rev:
    def __init__(self, w): self.w = w
    def __lt__(self, other): return self.w > other.w   # reversed: larger words are "smaller"

def top_k(words, k):
    heap = []
    for w, c in Counter(words).items():
        heapq.heappush(heap, (c, Rev(w)))
        if len(heap) > k:
            heapq.heappop(heap)                          # evicts the worst
    return [r.w for c, r in sorted(heap, key=lambda e: (-e[0], e[1].w))]
```

In Java, the comparator is `(a, b) -> a.count != b.count ? a.count - b.count :
b.word.compareTo(a.word)`. Getting this comparator backwards is the classic bug.""",
    """Exact counts need memory for every distinct word, which isn't possible at billions. Two
standard approximations:

- **Space-Saving (Misra-Gries family):** keep exactly m counters. A new word when all are
  taken replaces the word with the smallest counter and inherits that count plus one. Any word
  more frequent than n / m is guaranteed to be kept, and each count is overestimated by at
  most the smallest counter.
- **Count-Min Sketch plus a heap:** a few rows of counters indexed by different hashes
  estimate any word's count (never too low, too high by at most epsilon * n with high
  probability), and a heap of size k tracks the words with the highest estimates.

Say what you give up: the ranking near the k-th place can be wrong, and counts are estimates.
Across machines, shard by hash and merge per-shard top lists, keeping more than k per shard so
the merge stays accurate.""",
    """A window means counts also **go down**: when a word leaves the window, its count drops.
Keep a queue of `(time, word)` and, before answering, pop words older than the window and
decrement their counts (removing a word at 0). The ranking structure must now support
decreases, as in [Top-K Frequent Tickers](/problem/bb-top-k-tickers): the lazy heap still works
(push the new, lower entry), and so do count buckets.

For very high rates, bucket time (one count map per second, with 600 of them for 10 minutes) and
subtract the expired bucket as a whole, instead of handling each word. With approximate counts,
a sliding-window sketch (or one sketch per time bucket) replaces the exact maps.""",
]
WORDS["editorial"] = EDITORIALS["bb-top-k-words"]
WORDS["discussion_answers"] = DISCUSSION_ANSWERS["bb-top-k-words"]


PROBLEMS = [WALLS, CACHE, FLIGHTS, SUBWAY, TICKERS, FLATTEN, TRIANGLE, HUFFMAN, WORDS]
