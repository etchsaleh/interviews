"""Google L4 style rounds (set F): the topics recent L4 reports weight most.

Union-find over time (with unfriending), topological sort with terms and durations, a
"longest stretch with at most k changes" window that ends as a stream with bounded memory,
and a custom grid simulation with a 10**18-step follow-up. Each follows the usual L4 shape:
a medium core, then a twist, then scale (many queries, a stream, a huge repeat count).
Tests are snippets (mode "script") that store their answer in `result`.
"""
import textwrap

from problems.multipart import T


def TB(part, helpers, code, expected, **extra):
    """A test whose snippet starts with shared helper code (a brute force) at column 0."""
    return T(part, helpers + textwrap.dedent(code), expected, **extra)


# ============================================================ friend groups over time (union-find)
FRIENDS_SOLUTION = '''class _Groups:
    """Union-find with path compression and union by size; `count` is the number of groups."""

    def __init__(self, n: int) -> None:
        self.parent = list(range(n))
        self.size = [1] * n
        self.count = n

    def find(self, x: int) -> int:
        root = x
        while self.parent[root] != root:
            root = self.parent[root]
        while self.parent[x] != root:  # path compression, iteratively (no recursion limit)
            self.parent[x], x = root, self.parent[x]
        return root

    def union(self, a: int, b: int) -> bool:
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        if self.size[ra] < self.size[rb]:
            ra, rb = rb, ra
        self.parent[rb] = ra
        self.size[ra] += self.size[rb]
        self.count -= 1
        return True


def _check(n: int, people) -> None:
    if n < 2:
        raise ValueError("need at least two people")
    for person in people:
        if not 0 <= person < n:
            raise ValueError(f"unknown person {person}")


def earliest_all_friends(n: int, logs: list[tuple[int, int, int]]) -> int:
    """The first timestamp at which everyone is in one friend group, or -1."""
    _check(n, (p for _, a, b in logs for p in (a, b)))
    groups = _Groups(n)
    for timestamp, a, b in sorted(logs, key=lambda log: log[0]):
        if groups.union(a, b) and groups.count == 1:
            return timestamp
    return -1


def connected_by(n: int, logs: list[tuple[int, int, int]],
                 queries: list[tuple[int, int, int]]) -> list[bool]:
    """For each (a, b, t): were a and b in the same group once every log with time <= t applied?"""
    _check(n, [p for _, a, b in logs for p in (a, b)] + [p for a, b, _ in queries for p in (a, b)])
    logs = sorted(logs, key=lambda log: log[0])
    order = sorted(range(len(queries)), key=lambda i: queries[i][2])
    groups = _Groups(n)
    answers = [False] * len(queries)
    applied = 0
    for i in order:
        a, b, t = queries[i]
        while applied < len(logs) and logs[applied][0] <= t:
            groups.union(logs[applied][1], logs[applied][2])
            applied += 1
        answers[i] = groups.find(a) == groups.find(b)
    return answers


def groups_after_unfriends(n: int, friendships: list[tuple[int, int]],
                           unfriends: list[tuple[int, int]]) -> list[int]:
    """The number of friend groups after each unfriend, in order."""
    def key(pair):
        a, b = pair
        if a == b:
            raise ValueError("a person can't befriend themselves")
        return min(a, b), max(a, b)

    _check(n, [p for pair in friendships for p in pair] + [p for pair in unfriends for p in pair])
    current = {key(pair) for pair in friendships}
    removed = [key(pair) for pair in unfriends]
    if len(set(removed)) != len(removed) or not current.issuperset(removed):
        raise ValueError("each unfriend must remove an existing friendship once")
    # Removals are hard for union-find; additions are easy. Play the removals backwards.
    groups = _Groups(n)
    for a, b in current.difference(removed):
        groups.union(a, b)
    counts = []
    for a, b in reversed(removed):
        counts.append(groups.count)
        groups.union(a, b)
    return counts[::-1]
'''

FRIENDS_BRUTE = '''
def _brute_count(n, pairs):
    adj = {i: [] for i in range(n)}
    for a, b in pairs:
        adj[a].append(b); adj[b].append(a)
    seen, count = set(), 0
    for s in range(n):
        if s in seen:
            continue
        count += 1; stack = [s]; seen.add(s)
        while stack:
            for v in adj[stack.pop()]:
                if v not in seen:
                    seen.add(v); stack.append(v)
    return count

def _brute_same(n, pairs, a, b):
    adj = {i: [] for i in range(n)}
    for x, y in pairs:
        adj[x].append(y); adj[y].append(x)
    seen, stack = {a}, [a]
    while stack:
        for v in adj[stack.pop()]:
            if v not in seen:
                seen.add(v); stack.append(v)
    return b in seen
'''

FRIENDS = {
    "id": "g-friend-groups",
    "title": "Friend Groups Over Time",
    "difficulty": "Medium",
    "category": "Google L4",
    "tags": ["union-find", "graphs", "offline queries", "sorting"],
    "entry": "earliest_all_friends",
    "mode": "script",
    "target_minutes": 45,
    "timeout": 30,
    "description": """
A social app logs every new friendship as `(timestamp, a, b)`: at `timestamp`, people `a` and
`b` became friends. People are numbered `0` to `n - 1`. Friendship is **transitive for groups**:
if `a` is friends with `b` and `b` with `c`, all three are in one group.

```python
def earliest_all_friends(n: int, logs: list[tuple[int, int, int]]) -> int: ...

earliest_all_friends(4, [(20, 0, 1), (5, 2, 3), (30, 1, 2), (40, 0, 3)])   # 30
earliest_all_friends(3, [(1, 0, 1)])                                       # -1: 2 never joins
```

Return the **earliest timestamp** at which everyone belongs to one group, or `-1` if that never
happens. Logs are **not sorted**. `n < 2`, or a person outside `0..n-1`, raises `ValueError`.
Up to 100,000 people and 200,000 logs.
""",
    "parts": [
        {
            "title": "Everyone connected",
            "description": """
```python
def earliest_all_friends(n: int, logs: list[tuple[int, int, int]]) -> int: ...
```

Up to 100,000 people and 200,000 logs: re-running a BFS after every log is too slow.
""",
        },
        {
            "title": "Connected by time t?",
            "description": """
Support asks many questions like "were Ana and Ben in the same group by Tuesday?":

```python
def connected_by(n: int, logs: list[tuple[int, int, int]],
                 queries: list[tuple[int, int, int]]) -> list[bool]: ...

logs = [(20, 0, 1), (5, 2, 3), (30, 1, 2), (40, 0, 3)]
connected_by(4, logs, [(0, 2, 29), (0, 2, 30), (3, 2, 4), (1, 1, 0)])
# [False, True, False, True]
```

Each query `(a, b, t)` asks whether `a` and `b` were in one group once every log with
`timestamp <= t` had happened. Answer in the order asked. A person is always connected to
themselves. Up to 100,000 logs **and** 100,000 queries. `earliest_all_friends` must keep
working.
""",
        },
        {
            "title": "Unfriending",
            "description": """
Now people can unfriend each other. You get today's friendships and a list of upcoming
unfriend events:

```python
def groups_after_unfriends(n: int, friendships: list[tuple[int, int]],
                           unfriends: list[tuple[int, int]]) -> list[int]: ...

groups_after_unfriends(4, [(0, 1), (1, 2), (2, 0), (2, 3)], [(2, 3), (0, 1), (1, 2)])
# [2, 2, 3]: 3 leaves; the triangle survives one cut; then 0-1-2 splits
```

Return the number of friend groups **after each** unfriend. Pairs are unordered (`(1, 0)` is
the same friendship as `(0, 1)`). An unfriend of a friendship that doesn't exist (or was already
removed), or a pair `(a, a)`, raises `ValueError`. Up to 100,000 people, 200,000 friendships
and 100,000 unfriends: recomputing the groups after every event is too slow.
""",
        },
    ],
    "discussion": [
        "Part 3 knew every unfriend in advance. What if friend and unfriend events arrive live, mixed together? (Recompute, a link-cut tree, or offline divide-and-conquer over time; say which you'd ship.)",
        "The logs are a stream that never ends. What does `earliest_all_friends` keep in memory, and when can it stop reading?",
        "A billion people: the parent array no longer fits on one machine. How would you shard union-find?",
        "Part 2 without sorting the queries (they arrive one at a time): store each union's timestamp on the edge and answer by walking up the tree.",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `int[] parent` → `parent = list(range(n))`.
- Sort by a field: `sorted(logs, key=lambda log: log[0])` (Java: `Comparator.comparingInt(...)`).
- Sort **indices** by a field and keep the answer slots: `sorted(range(len(q)), key=lambda i: q[i][2])`.
- A recursive `find` hits Python's recursion limit (1,000) on a long chain: write it with loops.
- Unordered pair as a key: `(min(a, b), max(a, b))` or `frozenset((a, b))`.
""",
    "starter": '''def earliest_all_friends(n: int, logs: list[tuple[int, int, int]]) -> int:
    pass
''',
    "solution": FRIENDS_SOLUTION,
    "editorial": [
        """
**Idea:** process the logs in time order and keep the groups in a **union-find**. Each
successful union merges two groups; when the group count reaches 1, that log's timestamp is the
answer.

**Steps:** validate; `parent = list(range(n))`, sizes, `count = n`. Sort the logs by
timestamp. For each, `union(a, b)`; if it merged two groups, decrement `count`; at `count == 1`
return the timestamp. Return `-1` after the loop.

**Complexity:** O(L log L) for the sort, plus O(L · α(n)) for the unions.

**Pitfalls:** forgetting to sort (logs are unordered); decrementing `count` when `a` and `b`
were already in the same group; a recursive `find` on a 100,000-long chain.
""",
        """
**Idea:** the queries are all known up front, so answer them **offline**: sort the queries by
time and sweep through the sorted logs once, applying every log up to each query's `t` before
answering it. Union-find only ever grows, which matches time only moving forward.

**Steps:** sort the logs; sort the query **indices** by `t`. Keep a pointer into the logs. For
each query in time order, apply logs while `logs[pointer].timestamp <= t`, then answer with
`find(a) == find(b)` into `answers[i]`.

**Complexity:** O(L log L + Q log Q + (L + Q) · α(n)).

**Pitfalls:** answering in sorted order instead of the asked order; `<` instead of `<=` for a
log at exactly `t`; rebuilding the union-find for every query (O(Q · L)).
""",
        """
**Idea:** union-find can't split groups, but every unfriend is known in advance. Run time
**backwards**: start from the final state (today's friendships minus every unfriended pair),
then add the unfriended pairs back in reverse order. The group count just **before** adding
back unfriend `i` is the answer after unfriend `i`.

**Steps:** normalise pairs to `(min, max)`; validate that each unfriend removes a distinct
existing friendship. Union all friendships that are never removed. For the unfriends in reverse:
record `count`, then union the pair. Reverse the recorded counts.

**Complexity:** O((F + U) · α(n)).

**Pitfalls:** recording the count **after** adding the pair back (off by one event); forgetting
that `(1, 0)` and `(0, 1)` are the same friendship; trying to "un-union" in a union-find.
""",
    ],
    "tests": [
        T(1, """
            result = [earliest_all_friends(4, [(20, 0, 1), (5, 2, 3), (30, 1, 2), (40, 0, 3)]),
                      earliest_all_friends(3, [(1, 0, 1)])]
        """, [30, -1], label="examples from the statement"),
        T(1, """
            out = []
            for bad in [(1, []), (3, [(1, 0, 3)]), (3, [(1, -1, 0)])]:
                try:
                    earliest_all_friends(*bad); out.append("no error")
                except ValueError:
                    out.append("ValueError")
            result = out + [earliest_all_friends(2, [(7, 1, 0), (3, 0, 1)]),
                            earliest_all_friends(3, [(5, 0, 1), (5, 0, 1), (9, 1, 0)])]
        """, ["ValueError"] * 3 + [3, -1], label="invalid input; repeated friendships"),
        TB(1, FRIENDS_BRUTE, """
            import random
            rng = random.Random(11)
            ok = True
            for _ in range(200):
                n = rng.randint(2, 8)
                logs = [(rng.randint(0, 30), rng.randrange(n), rng.randrange(n)) for _ in range(rng.randint(0, 12))]
                want = -1
                for t in sorted({l[0] for l in logs}):
                    if _brute_count(n, [(a, b) for s, a, b in logs if s <= t]) == 1:
                        want = t; break
                ok = ok and earliest_all_friends(n, logs) == want
            result = ok
        """, True, label="randomized against BFS"),
        T(1, """
            n = 100_000
            logs = [(n - i, i, i - 1) for i in range(1, n)] + [(10 ** 9, 0, 1)] * 100_000
            result = earliest_all_friends(n, logs)
        """, 99_999, label="100,000 people in one long chain, 200,000 logs", time_limit_ms=4000),
        T(2, """
            logs = [(20, 0, 1), (5, 2, 3), (30, 1, 2), (40, 0, 3)]
            result = connected_by(4, logs, [(0, 2, 29), (0, 2, 30), (3, 2, 4), (1, 1, 0)])
        """, [False, True, False, True], label="example from the statement"),
        TB(2, FRIENDS_BRUTE, """
            import random
            rng = random.Random(12)
            ok = True
            for _ in range(150):
                n = rng.randint(2, 8)
                logs = [(rng.randint(0, 20), rng.randrange(n), rng.randrange(n)) for _ in range(rng.randint(0, 10))]
                qs = [(rng.randrange(n), rng.randrange(n), rng.randint(-1, 21)) for _ in range(8)]
                want = [_brute_same(n, [(a, b) for s, a, b in logs if s <= t], a, b) for a, b, t in qs]
                ok = ok and connected_by(n, logs, qs) == want
            result = ok
        """, True, label="randomized against BFS, queries in any order"),
        T(2, """
            n = 100_000
            logs = [(i, i, i - 1) for i in range(1, n)]
            queries = [(0, i, i - (i % 2)) for i in range(1, n)]
            ans = connected_by(n, logs, queries)
            result = [sum(ans), ans[:4]]
        """, [49_999, [False, True, False, True]], label="100,000 logs and 100,000 queries",
          time_limit_ms=4000),
        T(3, """
            result = groups_after_unfriends(4, [(0, 1), (1, 2), (2, 0), (2, 3)], [(2, 3), (0, 1), (1, 2)])
        """, [2, 2, 3], label="example from the statement"),
        T(3, """
            out = []
            for unf in [[(0, 2)], [(1, 0), (0, 1)], [(1, 1)], [(0, 5)]]:
                try:
                    groups_after_unfriends(3, [(0, 1), (1, 2)], unf); out.append("no error")
                except ValueError:
                    out.append("ValueError")
            result = out + [groups_after_unfriends(3, [(0, 1), (1, 2)], [(1, 0)]),
                            groups_after_unfriends(3, [(0, 1)], [])]
        """, ["ValueError"] * 4 + [[2], []], label="invalid unfriends; reversed pairs; no events"),
        TB(3, FRIENDS_BRUTE, """
            import random
            rng = random.Random(13)
            ok = True
            for _ in range(150):
                n = rng.randint(2, 8)
                pairs = list({(a, b) for a in range(n) for b in range(a + 1, n) if rng.random() < 0.4})
                rng.shuffle(pairs)
                unf = pairs[:rng.randint(0, len(pairs))]
                left, want = set(pairs), []
                for p in unf:
                    left.discard(p); want.append(_brute_count(n, left))
                flipped = [(b, a) if rng.random() < 0.5 else (a, b) for a, b in unf]
                ok = ok and groups_after_unfriends(n, pairs, flipped) == want
            result = ok
        """, True, label="randomized against BFS"),
        T(3, """
            n = 100_000
            friends = [(i - 1, i) for i in range(1, n)] + [(i - 2, i) for i in range(2, n)]
            unf = [(i - 1, i) for i in range(1, n)]
            counts = groups_after_unfriends(n, friends, unf)
            result = [counts[0], counts[-1], len(counts)]
        """, [1, 2, 99_999], label="200,000 friendships, 100,000 unfriends", time_limit_ms=4000),
    ],
}

# ============================================================ course plan (topological sort)
COURSES_SOLUTION = '''from collections import deque


def _graph(n: int, prereqs: list[tuple[int, int]]) -> tuple[list[list[int]], list[int]]:
    """Adjacency lists (course -> courses that need it) and in-degrees."""
    if n < 0:
        raise ValueError("n must be non-negative")
    after = [[] for _ in range(n)]
    indegree = [0] * n
    for before, later in prereqs:
        if not (0 <= before < n and 0 <= later < n):
            raise ValueError(f"unknown course in {(before, later)}")
        after[before].append(later)
        indegree[later] += 1
    return after, indegree


def _levels(after: list[list[int]], indegree: list[int]):
    """Kahn's algorithm one term at a time: yields each term's list of courses."""
    term = [c for c, d in enumerate(indegree) if d == 0]
    while term:
        yield term
        nxt = []
        for course in term:
            for later in after[course]:
                indegree[later] -= 1
                if indegree[later] == 0:
                    nxt.append(later)
        term = nxt


def course_order(n: int, prereqs: list[tuple[int, int]]) -> list[int]:
    """Some order taking every course after its prerequisites, or [] if impossible."""
    order = [c for term in _levels(*_graph(n, prereqs)) for c in term]
    return order if len(order) == n else []


def min_terms(n: int, prereqs: list[tuple[int, int]]) -> int:
    """Fewest terms to finish everything (unlimited courses per term), or -1."""
    terms = taken = 0
    for term in _levels(*_graph(n, prereqs)):
        terms += 1
        taken += len(term)
    return terms if taken == n else -1


def min_finish_time(durations: list[int], prereqs: list[tuple[int, int]]) -> int:
    """Earliest time every course is done when courses run in parallel, or -1."""
    if any(d < 0 for d in durations):
        raise ValueError("durations must be non-negative")
    n = len(durations)
    after, indegree = _graph(n, prereqs)
    start = [0] * n
    queue = deque(c for c in range(n) if indegree[c] == 0)
    done = 0
    while queue:
        course = queue.popleft()
        done += 1
        finish = start[course] + durations[course]
        for later in after[course]:
            start[later] = max(start[later], finish)
            indegree[later] -= 1
            if indegree[later] == 0:
                queue.append(later)
    if done < n:
        return -1
    return max((s + d for s, d in zip(start, durations)), default=0)
'''

COURSES_BRUTE = '''
def _valid(n, prereqs, order):
    pos = {c: i for i, c in enumerate(order)}
    return sorted(order) == list(range(n)) and all(pos[a] < pos[b] for a, b in prereqs)

def _has_cycle(n, prereqs):
    reach = [[False] * n for _ in range(n)]
    for a, b in prereqs:
        reach[a][b] = True
    for k in range(n):
        for i in range(n):
            if reach[i][k]:
                for j in range(n):
                    if reach[k][j]:
                        reach[i][j] = True
    return any(reach[i][i] for i in range(n))

def _brute_finish(durations, prereqs):
    n = len(durations)
    if _has_cycle(n, prereqs):
        return -1
    finish = list(durations)
    for _ in range(n):
        for a, b in prereqs:
            finish[b] = max(finish[b], finish[a] + durations[b])
    return max(finish, default=0)
'''

COURSES = {
    "id": "g-course-plan",
    "title": "Course Plan",
    "difficulty": "Medium",
    "category": "Google L4",
    "tags": ["topological sort", "graphs", "BFS", "DAG longest path"],
    "entry": "course_order",
    "mode": "script",
    "target_minutes": 45,
    "timeout": 30,
    "description": """
An internal training portal has `n` courses, numbered `0` to `n - 1`, and prerequisite pairs
`(before, later)`: `before` must be finished before `later` starts.

```python
def course_order(n: int, prereqs: list[tuple[int, int]]) -> list[int]: ...

course_order(4, [(0, 1), (0, 2), (1, 3), (2, 3)])   # [0, 1, 2, 3] or [0, 2, 1, 3]
course_order(2, [(0, 1), (1, 0)])                   # []: impossible
```

Return **any** order that takes every course after all its prerequisites, or `[]` if no order
exists. A course number outside `0..n-1` raises `ValueError`. Up to 100,000 courses and 200,000
prerequisites.
""",
    "parts": [
        {
            "title": "Any valid order",
            "description": """
```python
def course_order(n: int, prereqs: list[tuple[int, int]]) -> list[int]: ...
```

Any valid order passes. A course can't be its own prerequisite: `(3, 3)` makes it impossible.
""",
        },
        {
            "title": "Fewest terms",
            "description": """
Each term, you may take **any number** of courses, as long as all their prerequisites were
finished in **earlier** terms:

```python
def min_terms(n: int, prereqs: list[tuple[int, int]]) -> int: ...

min_terms(4, [(0, 1), (0, 2), (1, 3), (2, 3)])   # 3: {0}, {1, 2}, {3}
min_terms(3, [])                                 # 1
min_terms(2, [(0, 1), (1, 0)])                   # -1
```

Return the fewest terms that finish every course, or `-1` if impossible (`0` when `n = 0`).
`course_order` must keep working.
""",
        },
        {
            "title": "Courses take time",
            "description": """
Courses are self-paced and run **in parallel**: course `i` takes `durations[i]` weeks and can
start the moment all its prerequisites are done.

```python
def min_finish_time(durations: list[int], prereqs: list[tuple[int, int]]) -> int: ...

min_finish_time([3, 2, 5, 1], [(0, 1), (0, 2), (1, 3), (2, 3)])   # 9: 0 ends at 3, 2 at 8, 3 at 9
min_finish_time([4, 4], [])                                       # 4
```

Return the earliest week by which **every** course is finished, or `-1` if impossible.
`n = len(durations)`. A negative duration raises `ValueError`.
""",
        },
    ],
    "discussion": [
        "At most `k` courses per term (LeetCode 1494). Why does the greedy \"take the k with the longest remaining chain\" fail, and what works for n <= 15?",
        "Prerequisites now arrive one at a time and each must be rejected if it creates a cycle. Faster than re-running Kahn every time?",
        "Return the order that's **lexicographically smallest**: what replaces the queue?",
        "Kahn's algorithm vs DFS with three colours: which reports the actual cycle more easily?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `List<List<Integer>> adj` → `[[] for _ in range(n)]` (not `[[]] * n`: that's n references to one list).
- `ArrayDeque` → `collections.deque` with `popleft()`.
- Recursive DFS on 100,000 courses hits Python's recursion limit: prefer Kahn's (BFS) here.
- `max(values, default=0)` handles an empty list without an exception.
""",
    "starter": '''def course_order(n: int, prereqs: list[tuple[int, int]]) -> list[int]:
    pass
''',
    "solution": COURSES_SOLUTION,
    "editorial": [
        """
**Idea:** **Kahn's algorithm**. A course with no unfinished prerequisites (in-degree 0) can be
taken now. Take it, and decrement the in-degree of every course that needed it; any that reach
0 become available. If some courses never become available, there's a cycle.

**Steps:** validate; build `after[before]` lists and `indegree`. Queue every course with
in-degree 0; pop, append to the order, decrement its dependents, enqueue the ones that hit 0.
Return the order if its length is `n`, else `[]`.

**Complexity:** O(n + p) time and space.

**Pitfalls:** edges the wrong way round; `[[]] * n`; a recursive DFS 100,000 deep; returning a
partial order when there's a cycle.
""",
        """
**Idea:** run Kahn's algorithm **one level at a time**: everything available now is one term.
The number of levels is the longest prerequisite chain, which is the fewest possible terms.

**Steps:** start with the in-degree-0 courses as term 1. Build the next term from the courses
whose in-degree drops to 0 while processing the current term. Count terms and courses taken;
`-1` if not all courses were taken.

**Complexity:** O(n + p).

**Pitfalls:** adding newly available courses to the **current** term (they'd be taken in the
same term as their prerequisite); counting a cycle's courses as taken.
""",
        """
**Idea:** the earliest start of a course is the latest **finish** of its prerequisites. In
topological order, every prerequisite is final before its dependents are processed, so one pass
computes `start[c]`, and the answer is `max(start[c] + durations[c])`. This is the
**longest path** in a DAG, weighted by durations.

**Steps:** Kahn's algorithm with a `start` array. When course `c` is popped, its finish is
`start[c] + durations[c]`; for each dependent, `start[later] = max(start[later], finish)`.
Return `-1` on a cycle, else the largest finish (0 with no courses).

**Complexity:** O(n + p).

**Pitfalls:** summing durations along one path (parallel branches overlap); taking the max of
prerequisite **durations** instead of **finish times**; forgetting a course's own duration.
""",
    ],
    "tests": [
        TB(1, COURSES_BRUTE, """
            o = course_order(4, [(0, 1), (0, 2), (1, 3), (2, 3)])
            result = [_valid(4, [(0, 1), (0, 2), (1, 3), (2, 3)], o), course_order(2, [(0, 1), (1, 0)])]
        """, [True, []], label="examples from the statement"),
        T(1, """
            out = []
            try:
                course_order(3, [(0, 3)]); out.append("no error")
            except ValueError:
                out.append("ValueError")
            result = out + [course_order(3, [(1, 1)]), course_order(0, []), course_order(1, [])]
        """, ["ValueError", [], [], [0]], label="invalid course; self-loop; empty"),
        TB(1, COURSES_BRUTE, """
            import random
            rng = random.Random(21)
            ok = True
            for _ in range(200):
                n = rng.randint(1, 7)
                pre = [(rng.randrange(n), rng.randrange(n)) for _ in range(rng.randint(0, 9))]
                o = course_order(n, pre)
                ok = ok and (o == [] if _has_cycle(n, pre) else _valid(n, pre, o))
            result = ok
        """, True, label="randomized: valid order or [] exactly on a cycle"),
        TB(1, COURSES_BRUTE, """
            n = 100_000
            pre = [(i, i + 1) for i in range(n - 1)] + [(i, i + 2) for i in range(n - 2)]
            pre.reverse()
            o = course_order(n, pre)
            result = [o[:3], o[-1], _valid(n, pre, o)]
        """, [[0, 1, 2], 99_999, True], label="100,000 courses in one long chain", time_limit_ms=4000),
        T(2, """
            result = [min_terms(4, [(0, 1), (0, 2), (1, 3), (2, 3)]), min_terms(3, []),
                      min_terms(2, [(0, 1), (1, 0)]), min_terms(0, [])]
        """, [3, 1, -1, 0], label="examples from the statement"),
        TB(2, COURSES_BRUTE, """
            import random
            rng = random.Random(22)
            ok = True
            for _ in range(200):
                n = rng.randint(1, 7)
                pre = [(rng.randrange(n), rng.randrange(n)) for _ in range(rng.randint(0, 9))]
                ok = ok and min_terms(n, pre) == _brute_finish([1] * n, pre)
            result = ok
        """, True, label="randomized against a brute force"),
        T(2, """
            n = 100_000
            pre = [(i, i + 1) for i in range(0, n - 1, 2)] + [(i, i + 2) for i in range(0, n - 2, 2)]
            result = min_terms(n, pre)
        """, 50_001, label="100,000 courses", time_limit_ms=4000),
        T(3, """
            result = [min_finish_time([3, 2, 5, 1], [(0, 1), (0, 2), (1, 3), (2, 3)]),
                      min_finish_time([4, 4], []), min_finish_time([], []),
                      min_finish_time([1, 1], [(0, 1), (1, 0)])]
        """, [9, 4, 0, -1], label="examples; empty; cycle"),
        TB(3, COURSES_BRUTE, """
            import random
            rng = random.Random(23)
            ok = True
            for _ in range(200):
                n = rng.randint(1, 7)
                dur = [rng.randint(0, 9) for _ in range(n)]
                pre = [(rng.randrange(n), rng.randrange(n)) for _ in range(rng.randint(0, 9))]
                ok = ok and min_finish_time(dur, pre) == _brute_finish(dur, pre)
            try:
                min_finish_time([1, -1], []); ok = False
            except ValueError:
                pass
            result = ok
        """, True, label="randomized against a brute force; negative duration"),
        T(3, """
            n = 100_000
            dur = [i % 7 for i in range(n)]
            pre = [(i, i + 1) for i in range(n - 1)] + [(0, i) for i in range(2, n)]
            result = min_finish_time(dur, pre)
        """, sum(i % 7 for i in range(100_000)), label="100,000 courses, 200,000 prerequisites",
          time_limit_ms=4000),
    ],
}

# ============================================================ longest stretch with k changes (window)
STRETCH_SOLUTION = '''from collections import deque


class StretchTracker:
    """Streaming: the longest run of 1s seen so far if up to k zeros may be changed.

    Memory is O(k): only the positions of the last k + 1 zeros are kept.
    """

    def __init__(self, k: int = 1) -> None:
        if k < 0:
            raise ValueError("k must be non-negative")
        self.k = k
        self._zeros: deque[int] = deque()  # positions of zeros inside the current window
        self._left = 0                     # start of the current window
        self._next = 0                     # position of the next check
        self.best = 0

    def add(self, check: int) -> int:
        if check not in (0, 1):
            raise ValueError("a check is 0 or 1")
        i = self._next
        self._next += 1
        if check == 0:
            self._zeros.append(i)
            if len(self._zeros) > self.k:  # one zero too many: start just after the oldest
                self._left = self._zeros.popleft() + 1
        self.best = max(self.best, i - self._left + 1)
        return self.best


def longest_stretch(checks: list[int], k: int = 1) -> int:
    """Longest run of 1s after changing at most k zeros to 1."""
    tracker = StretchTracker(k)
    for check in checks:
        tracker.add(check)
    return tracker.best
'''

STRETCH_BRUTE = '''
def _brute(checks, k):
    best = 0
    for i in range(len(checks)):
        zeros = 0
        for j in range(i, len(checks)):
            zeros += checks[j] == 0
            if zeros > k:
                break
            best = max(best, j - i + 1)
    return best
'''

STRETCH = {
    "id": "g-healthy-stretch",
    "title": "Longest Healthy Stretch",
    "difficulty": "Medium",
    "category": "Google L4",
    "tags": ["sliding window", "two pointers", "streaming", "memory"],
    "entry": "longest_stretch",
    "mode": "script",
    "target_minutes": 45,
    "timeout": 30,
    "description": """
A monitoring job checks a service once a minute: `1` if healthy, `0` if the check failed. For an
SLO report, a team may **excuse one failed check** (a known deploy, a flaky probe). What's the
longest stretch of consecutive healthy minutes they can claim?

```python
def longest_stretch(checks: list[int]) -> int: ...

longest_stretch([1, 1, 0, 1, 1, 1, 0, 1])   # 6: excuse the first 0 -> minutes 0..5
longest_stretch([0, 0, 0])                  # 1
longest_stretch([1, 1, 1])                  # 3
```

Change **at most one** `0` to `1` and return the longest run of `1`s. A value other than `0` or
`1` raises `ValueError`. Up to 1,000,000 checks.
""",
    "parts": [
        {
            "title": "Excuse one failure",
            "description": """
```python
def longest_stretch(checks: list[int]) -> int: ...
```

1,000,000 checks: trying every start and end is too slow.
""",
        },
        {
            "title": "Excuse k failures",
            "description": """
The SLO policy now allows `k` excused failures:

```python
def longest_stretch(checks: list[int], k: int = 1) -> int: ...

longest_stretch([1, 0, 1, 0, 0, 1, 1, 0, 1], k=2)   # 5: minutes 4..8, excusing 4 and 7
longest_stretch([1, 0, 1], k=0)                     # 1
```

`k` defaults to 1 (part 1 still passes); a negative `k` raises `ValueError`.
""",
        },
        {
            "title": "A live feed",
            "description": """
The checks now arrive live, forever, from thousands of services: you can't keep the history.

```python
class StretchTracker:
    def __init__(self, k: int = 1) -> None: ...
    def add(self, check: int) -> int: ...   # the best stretch so far, including this check

tracker = StretchTracker(k=1)
[tracker.add(c) for c in [1, 1, 0, 1, 1, 1, 0, 1]]   # [1, 2, 3, 4, 5, 6, 6, 6]
```

Memory must be **O(k)**, independent of how many checks have arrived: a test feeds 200,000
checks and fails if memory grows with them. Validation is as before. `longest_stretch` must keep
working.
""",
        },
    ],
    "discussion": [
        "Readings are now any values, not 0/1: the longest run of **equal** readings after changing at most k (LeetCode 424). What does the window track now?",
        "Report the stretch itself (its start and end minute) from the stream, still in O(k) memory.",
        "The best stretch in the **last 24 hours** only, not all time. What else must expire, and how?",
        "Ten billion checks across 50 machines, each with a contiguous slice. What does each machine send back so you can combine the answers?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- Two pointers over a list: `for right, value in enumerate(checks):` with an int `left`.
- `ArrayDeque<Integer>` → `collections.deque`; `deque.popleft()` is O(1), `list.pop(0)` is O(n).
- `value not in (0, 1)` checks membership in a small tuple.
- `max(best, right - left + 1)` updates a running maximum.
""",
    "starter": '''def longest_stretch(checks: list[int]) -> int:
    pass
''',
    "solution": STRETCH_SOLUTION,
    "editorial": [
        """
**Idea:** a **sliding window** that contains at most one `0`. Extend the right end every step;
when a second zero enters, move the left end to just past the **first** zero. The window is
always a stretch that one excuse can make healthy, so its longest size is the answer.

**Steps:** `left = 0`, `last_zero = -1`. For each `right`: validate; on a `0`, set
`left = last_zero + 1` and `last_zero = right`. Update `best = max(best, right - left + 1)`.

**Complexity:** O(n) time, O(1) space.

**Pitfalls:** splitting into runs of 1s and joining neighbours (works, but fiddly at the
edges and doesn't generalise to k); returning `len(checks)` with no zeros correctly but
`len + 1` by mistake; an O(n²) "try every zero".
""",
        """
**Idea:** the same window, with at most `k` zeros inside. Moving `left` forward one step at a
time until a zero leaves is the classic version; it's still O(n) overall because `left` only
moves forward.

**Steps:** count zeros in the window. On a `0`, increment the count; while `count > k`, if
`checks[left] == 0` decrement it, and advance `left`. Update `best`. With `k = 0` this is the
longest run of 1s.

**Complexity:** O(n) time, O(1) space.

**Pitfalls:** shrinking with `if` instead of `while` when a zero arrives (still correct with a
count, but easy to break); not validating `k`; treating `k >= number of zeros` specially (no
need: the window simply never shrinks).
""",
        """
**Idea:** the window's left end only needs to know **where the zeros are**: when a zero arrives
and the window holds `k + 1` zeros, the new left end is just past the oldest one. Keep the
positions of the window's zeros in a **deque of at most k + 1** items, plus counters. That's
O(k) memory, no matter how many checks arrive. Part 2's version can't do this: it reads
`checks[left]`, which needs the history.

**Steps:** a class with `k`, a deque of zero positions, `left`, the next position, and `best`.
In `add`: validate; on a `0`, append its position, and if the deque has more than `k` items,
`left = popleft() + 1`. Update and return `best`. `longest_stretch` feeds a tracker.

**Complexity:** O(1) per check; O(k) memory.

**Pitfalls:** keeping a list of all checks (memory grows); `list.pop(0)` (O(k) per pop);
returning the current window size instead of the best so far.
""",
    ],
    "tests": [
        T(1, """
            result = [longest_stretch([1, 1, 0, 1, 1, 1, 0, 1]), longest_stretch([0, 0, 0]),
                      longest_stretch([1, 1, 1]), longest_stretch([])]
        """, [6, 1, 3, 0], label="examples from the statement; empty"),
        T(1, """
            out = []
            for bad in ([1, 2, 1], [0, -1]):
                try:
                    longest_stretch(bad); out.append("no error")
                except ValueError:
                    out.append("ValueError")
            result = out + [longest_stretch([0]), longest_stretch([1, 0, 1, 1, 0, 1, 1, 1])]
        """, ["ValueError", "ValueError", 1, 6], label="invalid checks; edges"),
        TB(1, STRETCH_BRUTE, """
            import random
            rng = random.Random(31)
            result = all(longest_stretch(c) == _brute(c, 1)
                         for c in ([rng.choice([0, 1, 1]) for _ in range(rng.randint(0, 15))] for _ in range(300)))
        """, True, label="randomized against a brute force"),
        T(1, """
            checks = ([1] * 999 + [0]) * 1000
            result = longest_stretch(checks)
        """, 1999, label="1,000,000 checks", time_limit_ms=3000),
        T(2, """
            result = [longest_stretch([1, 0, 1, 0, 0, 1, 1, 0, 1], k=2), longest_stretch([1, 0, 1], k=0),
                      longest_stretch([0, 0, 1], k=5), longest_stretch([1, 0, 1], 1)]
        """, [5, 1, 3, 3], label="examples; k larger than the number of zeros"),
        TB(2, STRETCH_BRUTE, """
            import random
            rng = random.Random(32)
            ok = True
            for _ in range(300):
                c = [rng.choice([0, 1]) for _ in range(rng.randint(0, 15))]
                k = rng.randint(0, 4)
                ok = ok and longest_stretch(c, k) == _brute(c, k)
            try:
                longest_stretch([1], -1); ok = False
            except ValueError:
                pass
            result = ok
        """, True, label="randomized against a brute force; negative k"),
        T(2, """
            checks = ([1] * 9 + [0]) * 100_000
            result = longest_stretch(checks, k=50)
        """, 509, label="1,000,000 checks, k = 50", time_limit_ms=3000),
        T(3, """
            tracker = StretchTracker(k=1)
            result = [tracker.add(c) for c in [1, 1, 0, 1, 1, 1, 0, 1]]
        """, [1, 2, 3, 4, 5, 6, 6, 6], label="example from the statement"),
        TB(3, STRETCH_BRUTE, """
            import random
            rng = random.Random(33)
            ok = True
            for _ in range(200):
                c = [rng.choice([0, 1]) for _ in range(rng.randint(1, 12))]
                k = rng.randint(0, 3)
                t = StretchTracker(k)
                ok = ok and [t.add(x) for x in c] == [_brute(c[:i + 1], k) for i in range(len(c))]
            for bad in (lambda: StretchTracker(-1), lambda: StretchTracker().add(3)):
                try:
                    bad(); ok = False
                except ValueError:
                    pass
            result = ok
        """, True, label="randomized: best so far after every check"),
        T(3, """
            import tracemalloc
            tracker = StretchTracker(k=3)
            tracemalloc.start()
            for i in range(200_000):
                tracker.add(0 if i % 97 == 0 else 1)
            _, peak = tracemalloc.get_traced_memory()
            tracemalloc.stop()
            result = [tracker.best, peak < 200_000]
        """, [96 * 4 + 3, True], label="200,000 checks with memory measured: must stay O(k)",
          time_limit_ms=5000),
    ],
}

# ============================================================ warehouse robot (simulation + cycles)
ROBOT_SOLUTION = '''DIRECTIONS = [(-1, 0), (0, 1), (1, 0), (0, -1)]  # north, east, south, west as (row, col)


def _start(grid: list[str], commands: str, times: int) -> tuple[int, int, int]:
    if any(len(row) != len(grid[0]) for row in grid) or any(set(row) - set(".#R") for row in grid):
        raise ValueError("grid must be rectangular and use only . # R")
    if set(commands) - set("FLR"):
        raise ValueError("commands are F, L and R")
    if times < 0:
        raise ValueError("times must be non-negative")
    robots = [(r, c) for r, row in enumerate(grid) for c, cell in enumerate(row) if cell == "R"]
    if len(robots) != 1:
        raise ValueError("the grid needs exactly one robot")
    return robots[0][0], robots[0][1], 0


def _run_once(grid, commands, state, visited):
    """Run the program once from `state` = (row, col, direction); record cells in `visited`."""
    row, col, facing = state
    for command in commands:
        if command == "L":
            facing = (facing + 3) % 4
        elif command == "R":
            facing = (facing + 1) % 4
        else:
            dr, dc = DIRECTIONS[facing]
            r, c = row + dr, col + dc
            if 0 <= r < len(grid) and 0 <= c < len(grid[0]) and grid[r][c] != "#":
                row, col = r, c
                visited.add((row, col))
    return row, col, facing


def _simulate(grid, commands, times):
    """Final state and every cell visited, skipping whole cycles of repetitions."""
    state = _start(grid, commands, times)
    visited = {state[:2]}
    first_seen = {}  # state at the start of a repetition -> which repetition
    done = 0
    while done < times:
        if state in first_seen:  # from here the robot repeats a cycle of repetitions
            cycle = done - first_seen[state]
            for _ in range((times - done) % cycle):
                state = _run_once(grid, commands, state, visited)
            break
        first_seen[state] = done
        state = _run_once(grid, commands, state, visited)
        done += 1
    return state, visited


def patrol(grid: list[str], commands: str, times: int = 1) -> list[int]:
    """[row, col] of the robot after running `commands` `times` times."""
    (row, col, _), _ = _simulate(grid, commands, times)
    return [row, col]


def cells_visited(grid: list[str], commands: str, times: int = 1) -> int:
    """How many distinct cells the robot stands on at some point (the start included)."""
    _, visited = _simulate(grid, commands, times)
    return len(visited)
'''

ROBOT_BRUTE = '''
def _brute(grid, commands, times):
    dirs = [(-1, 0), (0, 1), (1, 0), (0, -1)]
    r, c = next((i, j) for i, row in enumerate(grid) for j, x in enumerate(row) if x == "R")
    d, seen = 0, {(r, c)}
    for _ in range(times):
        for ch in commands:
            if ch == "L": d = (d + 3) % 4
            elif ch == "R": d = (d + 1) % 4
            else:
                nr, nc = r + dirs[d][0], c + dirs[d][1]
                if 0 <= nr < len(grid) and 0 <= nc < len(grid[0]) and grid[nr][nc] != "#":
                    r, c = nr, nc; seen.add((r, c))
    return [r, c], len(seen)

def _random_case(rng):
    h, w = rng.randint(1, 6), rng.randint(1, 6)
    cells = [["#" if rng.random() < 0.25 else "." for _ in range(w)] for _ in range(h)]
    cells[rng.randrange(h)][rng.randrange(w)] = "R"
    cmds = "".join(rng.choice("FFFLR") for _ in range(rng.randint(0, 10)))
    return ["".join(row) for row in cells], cmds
'''

ROBOT = {
    "id": "g-warehouse-robot",
    "title": "Warehouse Robot",
    "difficulty": "Medium",
    "category": "Google L4",
    "tags": ["simulation", "grid", "cycle detection", "hashing"],
    "entry": "patrol",
    "mode": "script",
    "target_minutes": 45,
    "timeout": 30,
    "description": """
A warehouse floor is a grid of strings: `.` is floor, `#` is a shelf, and `R` is the robot,
which starts **facing north** (up, towards row 0). It runs a program of single-letter
commands:

- `F`: move one cell forward. If that cell is a shelf or outside the grid, the robot **stays
  put** (the command is used up, and the robot keeps its direction).
- `L` / `R`: turn 90° left / right on the spot.

```python
def patrol(grid: list[str], commands: str) -> list[int]: ...

grid = ["....",
        ".#..",
        "R..."]
patrol(grid, "FFRFF")   # [0, 2]: north twice, turn east, two steps
patrol(grid, "RFFLF")   # [1, 2]: east to (2, 2), turn north, one step
patrol(grid, "RFLF")    # [2, 1]: east to (2, 1), north is a shelf: stays
```

Return the robot's final `[row, col]`. Raise `ValueError` for a non-rectangular grid, a
character other than `.#R`, not exactly one `R`, or a command other than `F`, `L`, `R`. Grids
are up to 60 × 60.
""",
    "parts": [
        {
            "title": "Run the program",
            "description": """
```python
def patrol(grid: list[str], commands: str) -> list[int]: ...
```

The robot's starting cell is floor (the `R` marks where it starts).
""",
        },
        {
            "title": "Run it forever (almost)",
            "description": """
The robot runs its program on a loop overnight:

```python
def patrol(grid: list[str], commands: str, times: int = 1) -> list[int]: ...

patrol(["...", ".R.", "..."], "FR", times=4)       # [1, 1]: a little square, back home
patrol(["...", ".R.", "..."], "FR", times=10**18)  # [1, 1]: 10**18 is a multiple of 4
patrol(["...", ".R.", "..."], "FR", times=5)       # [0, 1]
```

Run the whole program `times` times in a row (the robot keeps its position **and direction**
between runs). `times` can be up to `10**18`; programs are up to 200 commands. `times = 0`
returns the start; negative raises `ValueError`.
""",
        },
        {
            "title": "Floor coverage",
            "description": """
The cleaning team wants to know how much floor the robot covers:

```python
def cells_visited(grid: list[str], commands: str, times: int = 1) -> int: ...

cells_visited(["...", ".R.", "..."], "FR", times=10**18)   # 4
cells_visited(["R#"], "RF", times=5)                       # 1
```

Count the distinct cells the robot stands on at some point, **including its start**, over all
`times` runs. Same limits and validation as `patrol`, which must keep working.
""",
        },
    ],
    "discussion": [
        "Without shelves or walls (an infinite floor), what does the robot's position after 4 runs tell you? (LeetCode 1041.)",
        "Two robots move on alternate commands and can't enter each other's cell. What's the state now, and how big can the cycle get?",
        "The program is 10⁶ commands and the grid 10⁴ × 10⁴. Precompute, per state, where one run ends (functional graph) and use binary lifting for `times`.",
        "Which part of your code would you unit-test first, and with what grids?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- Directions as a list of `(dr, dc)` tuples; turning right is `(d + 1) % 4`, left `(d + 3) % 4`.
- Tuples are hashable, so `(row, col, facing)` works as a dict key or set member (no `equals`/`hashCode`).
- Python ints are unbounded: `10**18` needs no `long`.
- `set(commands) - set("FLR")` finds invalid characters in one line.
""",
    "starter": '''def patrol(grid: list[str], commands: str) -> list[int]:
    pass
''',
    "solution": ROBOT_SOLUTION,
    "editorial": [
        """
**Idea:** a straightforward simulation. Store the direction as an index into a list of
`(dr, dc)` steps, so turning is modular arithmetic and moving is one addition with a bounds
and shelf check.

**Steps:** validate the grid, find the single `R`, validate the commands. Facing north is index
0 in `[(-1, 0), (0, 1), (1, 0), (0, -1)]`. For each command, turn, or compute the next cell and
move only if it's inside the grid and not `#`. Return `[row, col]`.

**Complexity:** O(rows × cols) to validate and find the robot, O(len(commands)) to run.

**Pitfalls:** rows and columns swapped (north is row - 1); `L` as `(d - 1) % 4` is fine in
Python but not in Java; moving into a shelf; forgetting that a blocked `F` still keeps the
direction.
""",
        """
**Idea:** after each full run, the robot's **state** is `(row, col, facing)`, and the next run
depends only on that state. There are at most 60 × 60 × 4 states, so within 14,400 runs a state
repeats, and from then on the runs cycle. Record the run number at which each state was first
seen; on a repeat, the cycle length is `now - first`, so skip `(times - now) // cycle` whole
cycles and simulate only the remainder.

**Steps:** `first_seen = {}`; loop while `done < times`: if the state was seen, simulate
`(times - done) % cycle` more runs and stop; else record it, run once, `done += 1`.

**Complexity:** O(min(times, 4 · rows · cols) × len(commands)) time, O(4 · rows · cols) space.

**Pitfalls:** keying on position only (the direction matters); detecting the cycle per
**command** instead of per run (also correct, but the state must then include the command
index); off-by-one in the remainder.
""",
        """
**Idea:** record every cell the robot moves to in a set. Once a run-start state repeats, every
run of the cycle has already been simulated once, so the set is complete: later repetitions
can't reach new cells. No need to simulate the remainder at all for coverage.

**Steps:** share the simulation between `patrol` and `cells_visited`: it returns the final
state and the visited set (seeded with the start). Count the set.

**Complexity:** same as part 2.

**Pitfalls:** forgetting the start cell; counting moves instead of distinct cells; stopping
before the first repeated state (the cycle's runs must each be simulated once).
""",
    ],
    "tests": [
        T(1, """
            grid = ["....", ".#..", "R..."]
            result = [patrol(grid, "FFRFF"), patrol(grid, "RFFLF"), patrol(grid, "RFLF")]
        """, [[0, 2], [1, 2], [2, 1]], label="examples from the statement"),
        T(1, """
            out = []
            for grid, cmds in [(["R.", "."], "F"), (["R.x"], "F"), (["..", ".."], "F"),
                               (["RR"], "F"), (["R."], "FX")]:
                try:
                    patrol(grid, cmds); out.append("no error")
                except ValueError:
                    out.append("ValueError")
            result = out + [patrol(["R"], "FFLFRRF"), patrol([".R."], "")]
        """, ["ValueError"] * 5 + [[0, 0], [0, 1]], label="invalid input; walls on every side; empty program"),
        TB(1, ROBOT_BRUTE, """
            import random
            rng = random.Random(41)
            ok = True
            for _ in range(300):
                grid, cmds = _random_case(rng)
                ok = ok and patrol(grid, cmds) == _brute(grid, cmds, 1)[0]
            result = ok
        """, True, label="randomized against a step-by-step simulation"),
        T(2, """
            g = ["...", ".R.", "..."]
            result = [patrol(g, "FR", times=4), patrol(g, "FR", times=10**18), patrol(g, "FR", 0),
                      patrol(g, "FR", times=5)]
        """, [[1, 1], [1, 1], [1, 1], [0, 1]], label="examples; zero runs"),
        TB(2, ROBOT_BRUTE, """
            import random
            rng = random.Random(42)
            ok = True
            for _ in range(200):
                grid, cmds = _random_case(rng)
                t = rng.randint(0, 40)
                ok = ok and patrol(grid, cmds, t) == _brute(grid, cmds, t)[0]
            try:
                patrol(["R"], "F", -1); ok = False
            except ValueError:
                pass
            result = ok
        """, True, label="randomized against running every repetition"),
        T(2, """
            grid = ["." * 60 for _ in range(59)] + ["R" + "." * 59]
            cmds = "F" * 59 + "R" + "F" + "R" + "F" * 59 + "LFL"
            result = [patrol(grid, cmds, times=10**18), patrol(grid, cmds, times=10**18 + 1)]
        """, [[59, 59], [59, 59]], label="60 x 60 floor swept column by column, 10**18 runs", time_limit_ms=4000),
        T(3, """
            result = [cells_visited(["...", ".R.", "..."], "FR", times=10**18),
                      cells_visited(["R#"], "RF", times=5), cells_visited(["R."], "RF", times=0)]
        """, [4, 1, 1], label="examples; zero runs counts the start"),
        TB(3, ROBOT_BRUTE, """
            import random
            rng = random.Random(43)
            ok = True
            for _ in range(200):
                grid, cmds = _random_case(rng)
                t = rng.randint(0, 40)
                ok = ok and cells_visited(grid, cmds, t) == _brute(grid, cmds, t)[1]
            result = ok
        """, True, label="randomized against running every repetition"),
        T(3, """
            grid = ["." * 60 for _ in range(59)] + ["R" + "." * 59]
            cmds = "F" * 59 + "R" + "F" + "R" + "F" * 59 + "LFL"
            result = [cells_visited(grid, cmds, times=10**18), patrol(grid, cmds, times=3)]
        """, [3600, [59, 6]], label="the robot sweeps the whole 60 x 60 floor", time_limit_ms=4000),
    ],
}

PROBLEMS = [FRIENDS, COURSES, STRETCH, ROBOT]
