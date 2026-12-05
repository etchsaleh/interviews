"""Google L4 style rounds (set D): O(1) design with randomness.

Same format as sets A to C: one 45-minute round, follow-ups unlock as parts, tests are
snippets (mode "script") that store their answer in `result`. Tests that check randomness
seed the `random` module and allow generous margins (6+ standard deviations), so a correct
solution passes every time and a biased or round-robin one fails.
"""
from problems.multipart import T


# ============================================================ backend pool
POOL_SOLUTION = '''import random


class BackendPool:
    """Healthy backends, picked at random in proportion to their weights.

    Servers live in a dense list (removal swaps the last one into the hole), a dict maps each
    server to its position, and a Fenwick tree over the weights finds the server that owns a
    random unit of weight in O(log n).
    """

    def __init__(self) -> None:
        self._servers: list[str] = []
        self._weights: list[int] = []
        self._pos: dict[str, int] = {}
        self._tree: list[int] = [0]  # 1-based Fenwick tree over _weights
        self._total = 0

    # ----------------------------------------------------------- Fenwick tree
    def _prefix(self, n: int) -> int:
        """Sum of the first n weights."""
        total = 0
        while n:
            total += self._tree[n]
            n &= n - 1
        return total

    def _update(self, index: int, delta: int) -> None:
        i = index + 1
        while i < len(self._tree):
            self._tree[i] += delta
            i += i & -i

    def _find(self, r: int) -> int:
        """Index of the server owning unit r of weight (0 <= r < total)."""
        n, i, step = len(self._tree) - 1, 0, 1 << (len(self._tree) - 1).bit_length()
        while step:
            nxt = i + step
            if nxt <= n and self._tree[nxt] <= r:
                i = nxt
                r -= self._tree[nxt]
            step >>= 1
        return i

    @staticmethod
    def _check_weight(weight: int) -> None:
        if not isinstance(weight, int) or isinstance(weight, bool) or weight < 1:
            raise ValueError(f"weight must be a positive integer, got {weight!r}")

    # ----------------------------------------------------------- public API
    def add(self, server: str, weight: int = 1) -> bool:
        self._check_weight(weight)
        if server in self._pos:
            return False
        self._pos[server] = len(self._servers)
        self._servers.append(server)
        self._weights.append(weight)
        i = len(self._tree)  # the new 1-based position: its node covers (i - lowbit(i), i]
        self._tree.append(weight + self._prefix(i - 1) - self._prefix(i - (i & -i)))
        self._total += weight
        return True

    def remove(self, server: str) -> bool:
        pos = self._pos.pop(server, None)
        if pos is None:
            return False
        self._total -= self._weights[pos]
        last = len(self._servers) - 1
        if pos != last:  # move the last server into the hole
            moved, weight = self._servers[last], self._weights[last]
            self._update(pos, weight - self._weights[pos])
            self._servers[pos], self._weights[pos] = moved, weight
            self._pos[moved] = pos
        self._servers.pop()
        self._weights.pop()
        self._tree.pop()  # only the last node covered the last position
        return True

    def set_weight(self, server: str, weight: int) -> bool:
        self._check_weight(weight)
        pos = self._pos.get(server)
        if pos is None:
            return False
        self._update(pos, weight - self._weights[pos])
        self._total += weight - self._weights[pos]
        self._weights[pos] = weight
        return True

    def pick(self, exclude: str | None = None) -> str:
        skip_at = skip_weight = 0
        pos = self._pos.get(exclude) if exclude is not None else None
        if pos is not None:
            skip_at, skip_weight = self._prefix(pos), self._weights[pos]
        if self._total - skip_weight <= 0:
            raise IndexError("no server to pick")
        r = random.randrange(self._total - skip_weight)
        if r >= skip_at:  # jump over the excluded server's block of weight
            r += skip_weight
        return self._servers[self._find(r)]
'''

POOL = {
    "id": "g-random-pool",
    "title": "Backend Pool with Random Picks",
    "difficulty": "Medium",
    "category": "Google L4",
    "tags": ["design", "hash map", "randomized", "Fenwick tree", "O(1)"],
    "entry": "BackendPool",
    "mode": "script",
    "target_minutes": 45,
    "timeout": 30,
    "description": """
A load balancer keeps the set of **healthy** backend servers. Health checks add and remove
servers all the time, and every incoming request is sent to a server chosen **at random**, so
load spreads evenly without any coordination. The pool can hold hundreds of thousands of
servers and handles millions of picks, so every operation has to be fast.

Build `BackendPool()`:

- `add(server)` adds a server id (a string) and returns `True`, or `False` if it's already in
  the pool.
- `remove(server)` removes it and returns `True`, or `False` if it isn't in the pool.
- `pick()` returns a server from the pool, each one **equally likely**. On an empty pool it
  raises `IndexError`.

```python
pool = BackendPool()
pool.add("web-1")      # True
pool.add("web-2")      # True
pool.add("web-1")      # False: already there
pool.remove("web-1")   # True
pool.remove("web-1")   # False
pool.pick()            # "web-2" (the only one left)
```

Use Python's `random` module for randomness: the tests seed it, and check the picks
statistically.
""",
    "parts": [
        {
            "title": "O(1) add, remove and pick",
            "description": """
```python
class BackendPool:
    def __init__(self) -> None: ...
    def add(self, server: str) -> bool: ...
    def remove(self, server: str) -> bool: ...
    def pick(self) -> str: ...
```

All three operations must run in **O(1) average time**. The last test adds 100,000 servers,
picks 100,000 times and removes every server in random order.

Picks must be uniformly random and independent: cycling through the servers in turn
spreads the load evenly too, but it isn't random (the tests check consecutive pairs).
""",
        },
        {
            "title": "Weighted servers",
            "description": """
The fleet now mixes machine sizes: a server with weight 3 should get three times the
traffic of a server with weight 1.

```python
def add(self, server: str, weight: int = 1) -> bool: ...
def set_weight(self, server: str, weight: int) -> bool: ...
```

- `add` takes an optional weight (default 1). If the server already exists, it returns `False`
  and its weight is unchanged.
- `set_weight` changes a server's weight and returns `True`, or `False` if the server isn't in
  the pool.
- `pick()` now returns each server with probability **weight / total weight**.
- A weight must be a positive `int`; anything else raises `ValueError` (and changes nothing).

Operators retune weights constantly, so `add`, `remove`, `set_weight` and `pick` must each be
**O(log n)**. Rebuilding a prefix-sum array after every change is O(n): too slow.

```python
pool = BackendPool()
pool.add("big", 3)
pool.add("small")       # weight 1
pool.pick()             # "big" 75% of the time
pool.set_weight("small", 3)
pool.pick()             # now 50 / 50
```
""",
        },
        {
            "title": "Retry somewhere else",
            "description": """
When a request to a server fails, the load balancer retries it on a **different** server.

```python
def pick(self, exclude: str | None = None) -> str: ...
```

- With `exclude`, pick among every server **except** that one, still in proportion to
  weights.
- If `exclude` isn't in the pool, it's ignored (pick among all servers).
- If no other server is left, raise `IndexError`.

Keep it O(log n). Picking repeatedly until you get a different server is **not** acceptable:
when the excluded server holds 99.99% of the weight, that loop runs about 10,000 times per
pick.

```python
pool = BackendPool()
pool.add("a", 1); pool.add("b", 2); pool.add("c", 3)
pool.pick(exclude="c")   # "a" one third of the time, "b" two thirds
```
""",
        },
    ],
    "discussion": [
        "Why does removing from the middle of the list break O(1), and why is swapping with the last element safe here (what does it change about the order)?",
        "Your `pick` in part 1 is O(1) but not O(1) worst case for the dict operations. When can a hash map degrade, and would you worry about it here?",
        "Weights are floats (0.5, 1.75). What changes in the Fenwick tree, and what goes wrong with rounding?",
        "Thousands of load-balancer processes share the same pool. How would you keep their views consistent, and does the randomness still balance load across processes?",
        "How would you test randomness in a unit test without making the test flaky?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `ArrayList<String>` + `HashMap<String, Integer>` → a `list` and a `dict`.
- `list.pop()` removes the **last** element in O(1); `list.remove(x)` and `list.pop(i)` are O(n).
- `random.choice(seq)` picks from a list in O(1); `random.choice(list(some_set))` copies the
  set first, which is O(n).
- `random.randrange(n)` is `rand.nextInt(n)`.
- `i & -i` is the lowest set bit of `i`, the step a Fenwick (binary indexed) tree uses; Python
  ints behave exactly like Java's here for positive values.
""",
    "starter": '''import random


class BackendPool:
    def __init__(self) -> None:
        pass

    def add(self, server: str) -> bool:
        pass

    def remove(self, server: str) -> bool:
        pass

    def pick(self) -> str:
        pass
''',
    "solution": POOL_SOLUTION,
    "editorial": [
        """
**Idea:** you need two things at once. A `set` gives O(1) membership but can't pick a random
element without copying it; a `list` picks in O(1) (`random.choice`) but removes in O(n). Use
**both**: a list of servers for picking and a dict from server to its index in the list. To
remove, move the **last** server into the removed one's slot and pop the end, so nothing shifts.

**Steps:** `add`: return `False` if present; otherwise record `pos[server] = len(servers)`
and append. `remove`: pop the server's index from `pos`; take the last server, put it at that
index, update its entry in `pos`, then `servers.pop()`. `pick`: raise `IndexError` if empty,
else `random.choice(servers)`.

**Complexity:** O(1) average for every operation; O(n) space.

**Pitfalls:** forgetting to update the moved server's index (later removals then delete the
wrong server); the self-swap case when the removed server **is** the last one (handle it, or
make sure the order of writes still works); `random.choice(list(self.set))`, which is O(n) per
pick; round-robin or "always the first one".
""",
        """
**Idea:** a weighted pick is "choose a random unit of weight, then find who owns it". With
weights `[3, 1, 2]` the units 0-2 belong to server 0, unit 3 to server 1, units 4-5 to server 2:
draw `r = randrange(6)` and find the first prefix sum greater than `r`. A static prefix-sum
array answers that with `bisect`, but every weight change rebuilds it in O(n). A **Fenwick
tree** (binary indexed tree) keeps prefix sums under point updates in O(log n), and can
search for the owner of `r` in O(log n) by descending powers of two.

**Steps:** keep the dense list and position dict from part 1, plus a weights list, a 1-based
Fenwick array and the total. `add` appends a node: the new node `i` covers positions
`(i - lowbit(i), i]`, so its value is the new weight plus `prefix(i - 1) - prefix(i - lowbit(i))`.
`set_weight` is a point update by the difference. `remove` updates the hole's weight to the
last server's weight, moves the last server there, and pops the last node (no other node
covers the last position). `pick` draws `r` and descends: from the highest power of two, step
right whenever that node's sum is `<= r`, subtracting it from `r`.

**Complexity:** O(log n) for every operation; O(n) space.

**Pitfalls:** a cumulative-weights list rebuilt on change (O(n)); `random.choices(servers,
weights)`, which is O(n) per call; off-by-one between 0-based positions and the 1-based tree;
accepting `0`, negative or `True` weights (`bool` is a subclass of `int`); forgetting to keep
the total in sync on remove and `set_weight`.
""",
        """
**Idea:** excluding a server removes one contiguous block of units from the line of weight.
Draw from the smaller range `randrange(total - w_excluded)`, and if the draw lands at or after
the start of the excluded block, shift it past the block (`r += w_excluded`). Every other unit
stays equally likely, and the excluded server can never be hit.

**Steps:** if `exclude` is in the pool, `skip_at = prefix(pos)` (units before it) and
`skip_weight = weights[pos]`. If `total - skip_weight` is 0, raise `IndexError`. Draw, shift if
`r >= skip_at`, then search as before.

**Complexity:** O(log n) per pick.

**Pitfalls:** retrying until the pick differs (unbounded when the excluded server dominates);
temporarily setting the excluded weight to 0 and restoring it (works, but two extra updates
and easy to leave broken on an exception); treating an unknown `exclude` as an error instead
of ignoring it; raising the wrong error when the excluded server is the only one.
""",
    ],
    "tests": [
        T(1, """
            pool = BackendPool()
            result = [pool.add("web-1"), pool.add("web-2"), pool.add("web-1"),
                      pool.remove("web-1"), pool.remove("web-1"), pool.pick()]
        """, [True, True, False, True, False, "web-2"], label="example from the statement"),
        T(1, """
            pool = BackendPool()
            outcomes = []
            for setup in ([], ["a"]):
                for s in setup:
                    pool.add(s)
                    pool.remove(s)
                try:
                    pool.pick()
                    outcomes.append("no error")
                except IndexError:
                    outcomes.append("IndexError")
            result = outcomes + [pool.remove("never-added")]
        """, ["IndexError", "IndexError", False], label="empty pool: pick raises IndexError"),
        T(1, """
            import random
            random.seed(1)
            pool = BackendPool()
            for i in range(10):
                pool.add(f"s{i}")
            for i in range(1, 10, 2):
                pool.remove(f"s{i}")
            seen = {pool.pick() for _ in range(2000)}
            result = sorted(seen)
        """, ["s0", "s2", "s4", "s6", "s8"], label="picks only servers still in the pool, and all of them"),
        T(1, """
            import random
            from collections import Counter
            random.seed(7)
            pool = BackendPool()
            for s in "abcd":
                pool.add(s)
            picks = [pool.pick() for _ in range(40_000)]
            singles = Counter(picks)
            pairs = Counter(zip(picks, picks[1:]))
            result = [all(abs(singles[s] - 10_000) < 600 for s in "abcd"),
                      len(pairs) == 16 and all(abs(n - 2_500) < 320 for n in pairs.values())]
        """, [True, True], label="uniform, and consecutive picks are independent (not round-robin)"),
        T(1, """
            import random
            from collections import Counter
            random.seed(3)
            pool = BackendPool()
            for i in range(100):
                pool.add(i)
            for i in range(90):
                pool.remove(i)
            pool.add(5)
            counts = Counter(pool.pick() for _ in range(22_000))
            result = [sorted(counts) == [5] + list(range(90, 100)),
                      all(abs(n - 2_000) < 300 for n in counts.values())]
        """, [True, True], label="still uniform after many removals and a re-add"),
        T(1, """
            import random
            rng = random.Random(11)
            pool, model, problems = BackendPool(), set(), 0
            for step in range(3000):
                s = f"s{rng.randrange(40)}"
                op = rng.random()
                if op < 0.4:
                    problems += pool.add(s) != (s not in model)
                    model.add(s)
                elif op < 0.8:
                    problems += pool.remove(s) != (s in model)
                    model.discard(s)
                elif model:
                    problems += pool.pick() not in model
            result = problems
        """, 0, label="randomized against a set"),
        T(1, """
            import random
            random.seed(5)
            n = 100_000
            pool = BackendPool()
            added = sum(pool.add(f"srv-{i}") for i in range(n))
            hits = sum(pool.pick().startswith("srv-") for _ in range(n))
            order = list(range(n))
            random.Random(9).shuffle(order)
            removed = sum(pool.remove(f"srv-{i}") for i in order)
            try:
                pool.pick()
                empty = "no error"
            except IndexError:
                empty = "IndexError"
            result = [added, hits, removed, empty]
        """, [100_000, 100_000, 100_000, "IndexError"],
          label="100,000 adds, picks and removes in random order", time_limit_ms=3000),
        T(2, """
            import random
            from collections import Counter
            random.seed(21)
            pool = BackendPool()
            first = [pool.add("big", 3), pool.add("small"), pool.add("big", 10)]
            counts = Counter(pool.pick() for _ in range(40_000))
            result = first + [abs(counts["big"] - 30_000) < 700]
        """, [True, True, False, True], label="weight 3 gets three times the traffic; re-add keeps the weight"),
        T(2, """
            import random
            from collections import Counter
            random.seed(22)
            pool = BackendPool()
            pool.add("a")
            pool.add("b")
            changed = [pool.set_weight("a", 9), pool.set_weight("zz", 2)]
            counts = Counter(pool.pick() for _ in range(30_000))
            pool.set_weight("a", 1)
            again = Counter(pool.pick() for _ in range(30_000))
            result = changed + [abs(counts["a"] - 27_000) < 400, abs(again["a"] - 15_000) < 600]
        """, [True, False, True, True], label="set_weight changes the odds, both ways"),
        T(2, """
            pool = BackendPool()
            pool.add("a")
            outcomes = []
            for call in (lambda: pool.add("x", 0), lambda: pool.add("y", -2), lambda: pool.add("z", 1.5),
                         lambda: pool.add("t", True), lambda: pool.set_weight("a", 0)):
                try:
                    call()
                    outcomes.append("no error")
                except ValueError:
                    outcomes.append("ValueError")
            result = outcomes + [sorted({pool.pick() for _ in range(50)}), pool.remove("x")]
        """, ["ValueError"] * 5 + [["a"], False], label="bad weights raise ValueError and change nothing"),
        T(2, """
            import random
            from collections import Counter
            random.seed(23)
            pool = BackendPool()
            for i in range(10):
                pool.add(f"s{i}", i + 1)
            pool.remove("s9")
            pool.remove("s0")
            pool.add("s0", 4)
            pool.set_weight("s3", 1)
            weights = {f"s{i}": i + 1 for i in range(1, 9)} | {"s0": 4, "s3": 1}
            total = sum(weights.values())
            counts = Counter(pool.pick() for _ in range(48_000))
            result = all(abs(counts[s] - 48_000 * w / total) < 6 * (48_000 * w / total) ** 0.5 + 30
                         for s, w in weights.items()) and set(counts) == set(weights)
        """, True, label="weights stay right after removals, re-adds and changes"),
        T(2, """
            import random
            random.seed(24)
            rng = random.Random(25)
            n = 60_000
            pool = BackendPool()
            for i in range(n):
                pool.add(f"s{i}", rng.randint(1, 50))
            alive, ok = set(range(n)), 0
            for step in range(n):
                i = rng.randrange(n)
                if step % 3 == 0:
                    pool.set_weight(f"s{i}", rng.randint(1, 50))
                elif step % 3 == 1 and i in alive:
                    pool.remove(f"s{i}")
                    alive.discard(i)
                ok += int(pool.pick()[1:]) in alive
            result = ok
        """, 60_000, label="60,000 servers; weight changes and removals between picks", time_limit_ms=4000),
        T(3, """
            import random
            random.seed(31)
            pool = BackendPool()
            pool.add("a")
            pool.add("b")
            only_b = {pool.pick(exclude="a") for _ in range(300)}
            both = {pool.pick(exclude="zz") for _ in range(300)}
            pool.remove("b")
            try:
                pool.pick(exclude="a")
                last = "no error"
            except IndexError:
                last = "IndexError"
            result = [sorted(only_b), sorted(both), last, pool.pick(exclude="zz")]
        """, [["b"], ["a", "b"], "IndexError", "a"], label="exclude one server; unknown exclude is ignored"),
        T(3, """
            import random
            from collections import Counter
            random.seed(32)
            pool = BackendPool()
            pool.add("a", 1); pool.add("b", 2); pool.add("c", 3)
            counts = Counter(pool.pick(exclude="c") for _ in range(30_000))
            mid = Counter(pool.pick(exclude="b") for _ in range(32_000))
            result = ["c" not in counts and abs(counts["a"] - 10_000) < 500,
                      "b" not in mid and abs(mid["a"] - 8_000) < 450]
        """, [True, True], label="still proportional to weight among the others"),
        T(3, """
            import random
            random.seed(33)
            pool = BackendPool()
            pool.add("huge", 1_000_000_000)
            for i in range(5):
                pool.add(f"tiny{i}", 1)
            picks = {pool.pick(exclude="huge") for _ in range(20_000)}
            result = sorted(picks)
        """, ["tiny0", "tiny1", "tiny2", "tiny3", "tiny4"],
          label="excluded server holds almost all the weight: no retry loop", time_limit_ms=1500),
        T(3, """
            import random
            random.seed(34)
            rng = random.Random(35)
            n = 50_000
            pool = BackendPool()
            for i in range(n):
                pool.add(i, rng.randint(1, 20))
            ok = 0
            for _ in range(n):
                skip = rng.randrange(n)
                ok += pool.pick(exclude=skip) != skip
            result = ok
        """, 50_000, label="50,000 picks with exclude", time_limit_ms=3000),
    ],
}

PROBLEMS = [POOL]
