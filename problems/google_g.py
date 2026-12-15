"""Google L4 style rounds (set G): questions from recent Google reports, cross-referenced with
LeetCode where one matches (named in each statement).

Swapping L/R pieces (LeetCode 777), on-call and recurring-job timelines, car rentals and CPU
pools, weighted job scheduling (LeetCode 1235), duplicate-free range queries, template
expansion with cycle detection, and a URL router with placeholders.
Tests are snippets (mode "script") that store their answer in `result`.
"""
import textwrap

from problems.multipart import T


def TB(part, helpers, code, expected, **extra):
    """A test whose snippet starts with shared helper code (a brute force) at column 0."""
    return T(part, helpers + textwrap.dedent(code), expected, **extra)


# ============================================================ L and R pieces (LeetCode 777)
LR_SOLUTION = '''def _check(start: str, end: str) -> None:
    if set(start) - set("LRX") or set(end) - set("LRX"):
        raise ValueError("strings use only L, R and X")


def can_transform(start: str, end: str) -> bool:
    """True if `start` becomes `end` by moves XL -> LX and RX -> XR."""
    _check(start, end)
    if len(start) != len(end):
        return False
    n, i, j = len(start), 0, 0
    while True:
        while i < n and start[i] == "X":
            i += 1
        while j < n and end[j] == "X":
            j += 1
        if i == n or j == n:
            return i == n and j == n          # both must run out of pieces together
        if start[i] != end[j]:
            return False                      # pieces never pass each other
        if start[i] == "L" and i < j:
            return False                      # an L only moves left
        if start[i] == "R" and i > j:
            return False                      # an R only moves right
        i += 1
        j += 1


def count_moves(start: str, end: str) -> int:
    """Number of moves to turn start into end (every way takes the same number), or -1."""
    if not can_transform(start, end):
        return -1
    before = [i for i, c in enumerate(start) if c != "X"]
    after = [j for j, c in enumerate(end) if c != "X"]
    return sum(abs(i - j) for i, j in zip(before, after))   # each move shifts one piece by one
'''

LR_BRUTE = '''
from collections import deque as _deque

def _brute(start, end):
    """Breadth-first search over every reachable string: (reachable, fewest moves)."""
    seen = {start: 0}
    queue = _deque([start])
    while queue:
        s = queue.popleft()
        for i in range(len(s) - 1):
            pair = s[i:i + 2]
            if pair in ("XL", "RX"):
                t = s[:i] + pair[::-1] + s[i + 2:]
                if t not in seen:
                    seen[t] = seen[s] + 1
                    queue.append(t)
    return (end in seen, seen.get(end, -1))
'''

LR = {
    "id": "g-lr-swaps",
    "title": "Sliding Parcels on a Conveyor",
    "difficulty": "Medium",
    "category": "Google L4",
    "tags": ["two pointers", "strings", "greedy", "invariants"],
    "entry": "can_transform",
    "mode": "script",
    "target_minutes": 45,
    "timeout": 30,
    "description": """
*Reported in Google interviews as LeetCode 777, "Swap Adjacent in LR String": first a working
search, then a faster one, then linear time.*

A conveyor has slots holding parcels. `L` parcels can only slide **left** and `R` parcels only
**right**, one slot at a time, into an empty slot `X`:

- `XL` → `LX` (an `L` moves left into an empty slot);
- `RX` → `XR` (an `R` moves right into an empty slot).

```python
def can_transform(start: str, end: str) -> bool: ...

can_transform("RXXLRXRXL", "XRLXXRRLX")   # True
can_transform("X", "L")                   # False
can_transform("XL", "LX")                 # True
can_transform("LX", "XL")                 # False: an L never moves right
```

Return whether `start` can become `end` by any number of moves. Strings of different lengths
give `False`; a character other than `L`, `R` or `X` in either string raises `ValueError`.
""",
    "parts": [
        {
            "title": "Can it get there?",
            "description": """
```python
def can_transform(start: str, end: str) -> bool: ...
```

Strings of up to 12 characters: trying moves is fine here.
""",
        },
        {
            "title": "Long conveyors",
            "description": """
Strings now have up to 3,000 characters, and a test with exponentially many reachable states
must finish in about a second. Same function, same rules.
""",
        },
        {
            "title": "How many moves?",
            "description": """
```python
def count_moves(start: str, end: str) -> int: ...

count_moves("RXXLRXRXL", "XRLXXRRLX")   # 4
count_moves("XL", "XL")                 # 0
count_moves("LX", "XL")                 # -1: impossible
```

Return the number of moves needed, or `-1` if `start` can't become `end` (validation as in
part 1). Strings now have up to 1,000,000 characters, for both functions.
""",
        },
    ],
    "discussion": [
        "Why do pieces never pass each other, and why does that make one left-to-right pass enough?",
        "Why does every successful sequence of moves have the same length?",
        "Add a third piece `B` that can move one slot either way. Which part of the check changes?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- Two indexes walking two strings: `while i < n and start[i] == "X": i += 1`.
- `set(s) - set("LRX")` is non-empty when `s` has another character.
- `[i for i, c in enumerate(s) if c != "X"]` lists the positions of the pieces.
- `sum(abs(i - j) for i, j in zip(a, b))` adds up pairwise distances.
- Python strings are immutable: building a new string per move (`s[:i] + ... + s[i + 2:]`)
  costs O(n) each time.
""",
    "starter": '''def can_transform(start: str, end: str) -> bool:
    pass
''',
    "solution": LR_SOLUTION,
    "editorial": [
        """
**Idea:** treat strings as states and moves as edges: a breadth-first (or depth-first) search
from `start`, with a `seen` set, finds `end` if it's reachable. With 12 characters there are
at most 3^12 ≈ 531,000 strings, and far fewer are reachable.

**Steps:** validate both strings; different lengths → `False`. Queue `start`; for each string,
try every `XL` and `RX` pair, swap it, and queue new strings. Return whether `end` was seen.

**Complexity:** O(S · n²) for S reachable strings (building each new string costs O(n)).

**Pitfalls:** no `seen` set (moves never undo, so the search ends, but it re-explores the same
strings exponentially often); swapping `LX` or `XR` (wrong direction);
forgetting the length check.
""",
        """
**Idea:** look at what moves can't change. Pieces only slide into empty slots, so they **never
pass each other**: the sequence of pieces, with the `X`s removed, stays the same. An `L` only
moves left and an `R` only right. So match the k-th piece of `start` with the k-th piece of
`end`: they must be the same letter, an `L` must not end to the right of where it started, and
an `R` not to the left. Those conditions are also enough: move the pieces one at a time in a
suitable order (leftmost `L`s first, rightmost `R`s first) and none blocks another.

**Steps:** two pointers `i`, `j` skipping `X`s. When both point at pieces: same letter? For
`L`, `i >= j`; for `R`, `i <= j`. Both must run out of pieces at the same time.

**Complexity:** O(n) time, O(1) space.

**Pitfalls:** comparing counts of `L` and `R` only (the order matters: `RL` vs `LR`); checking
`i > j` for `L` (staying put is allowed); stopping when one string runs out of pieces without
checking the other.
""",
        """
**Idea:** each move shifts exactly one piece by one slot, and pieces never pass each other, so
the k-th piece always ends at the k-th piece's position in `end`. The number of moves is the
total distance the pieces travel: `sum(|i - j|)` over matched positions. Every successful
sequence has this same length.

**Steps:** if `can_transform` is false, return `-1`. List the piece positions in both strings
and sum the absolute differences.

**Complexity:** O(n).

**Pitfalls:** counting swaps by simulating them (O(n²) moves for long distances); returning 0
for an impossible pair; matching pieces by letter type instead of by order.
""",
    ],
    "tests": [
        T(1, """
            result = [can_transform("RXXLRXRXL", "XRLXXRRLX"), can_transform("X", "L"),
                      can_transform("XL", "LX"), can_transform("LX", "XL"),
                      can_transform("RX", "XR"), can_transform("XR", "RX")]
        """, [True, False, True, False, True, False], label="examples from the statement; R moves right only"),
        T(1, """
            out = [can_transform("", ""), can_transform("RL", "LR"), can_transform("XXL", "LX"),
                   can_transform("XLRX", "LXXR"), can_transform("RXL", "XRL")]
            try:
                can_transform("XYZ", "XYZ"); out.append("no error")
            except ValueError:
                out.append("ValueError")
            result = out
        """, [True, False, False, True, True, "ValueError"],
           label="empty; pieces can't pass; different lengths; invalid characters"),
        TB(1, LR_BRUTE, """
            import itertools
            ok = True
            for n in range(0, 6):
                strings = ["".join(p) for p in itertools.product("LRX", repeat=n)]
                for s in strings:
                    for e in strings:
                        ok = ok and can_transform(s, e) == _brute(s, e)[0]
            result = ok
        """, True, label="every pair of strings up to length 5, against a search"),
        T(2, """
            n = 3000
            result = [can_transform("RX" * (n // 2), "XR" * (n // 2)),
                      can_transform("X" * (n - 1) + "L", "L" + "X" * (n - 1)),
                      can_transform("RX" * (n // 2), "XR" * (n // 2 - 1) + "RX")]
        """, [True, True, True], label="3,000 characters with exponentially many states", time_limit_ms=1500),
        T(2, """
            n = 3000
            result = [can_transform("R" + "X" * (n - 1), "X" * (n - 1) + "R"),
                      can_transform("XR" * (n // 2), "RX" * (n // 2)),
                      can_transform("LX" * (n // 2), "XL" * (n // 2))]
        """, [True, False, False], label="long slides; impossible pairs found fast", time_limit_ms=1500),
        T(3, """
            result = [count_moves("RXXLRXRXL", "XRLXXRRLX"), count_moves("XL", "XL"),
                      count_moves("LX", "XL"), count_moves("", ""), count_moves("XXXR", "XXXR")]
        """, [4, 0, -1, 0, 0], label="examples from the statement"),
        TB(3, LR_BRUTE, """
            import itertools
            ok = True
            for n in range(0, 6):
                strings = ["".join(p) for p in itertools.product("LRX", repeat=n)]
                for s in strings:
                    for e in strings:
                        ok = ok and count_moves(s, e) == _brute(s, e)[1]
            result = ok
        """, True, label="every pair up to length 5, against the fewest moves found by search"),
        T(3, """
            n = 1_000_000
            result = [count_moves("RX" * (n // 2), "XR" * (n // 2)),
                      count_moves("X" * (n - 1) + "L", "L" + "X" * (n - 1)),
                      can_transform("RX" * (n // 2), "XR" * (n // 2 - 1) + "RX"),
                      count_moves("L" + "X" * (n - 1), "X" * (n - 1) + "L")]
        """, [500000, 999999, True, -1], label="1,000,000 characters", time_limit_ms=4000),
    ],
}


# ============================================================ on-call timeline (sweep line)
ONCALL_SOLUTION = '''from collections import Counter, defaultdict

DAY = 1440   # minutes


def oncall_segments(rotations: list[tuple[str, int, int]]) -> list[list]:
    """Maximal [start, end, names] stretches where the set of people on call doesn't change."""
    changes = defaultdict(list)                  # time -> [(name, +1 or -1)]
    for name, start, end in rotations:
        if start >= end:
            raise ValueError(f"empty rotation for {name}")
        changes[start].append((name, 1))
        changes[end].append((name, -1))
    active = Counter()
    segments = []
    times = sorted(changes)
    for time, following in zip(times, times[1:]):
        for name, delta in changes[time]:
            active[name] += delta
            if active[name] == 0:
                del active[name]
        names = sorted(active)
        if not names:
            continue
        if segments and segments[-1][1] == time and segments[-1][2] == names:
            segments[-1][1] = following          # same people: extend the previous segment
        else:
            segments.append([time, following, names])
    return segments


def exact_concurrency(meetings: list[list[int]], x: int) -> tuple[int, list[list[int]]]:
    """(most meetings at once, maximal ranges with exactly x meetings running)."""
    if x < 1:
        raise ValueError("x must be at least 1")
    delta = defaultdict(int)
    for start, end in meetings:
        if start >= end:
            raise ValueError("a meeting needs start < end")
        delta[start] += 1
        delta[end] -= 1                          # summed per time: ends and starts at t cancel
    running, peak, ranges = 0, 0, []
    times = sorted(delta)
    for time, following in zip(times, times[1:]):
        running += delta[time]
        peak = max(peak, running)
        if running == x:
            if ranges and ranges[-1][1] == time:
                ranges[-1][1] = following
            else:
                ranges.append([time, following])
    return peak, ranges


def min_servers(jobs: list[tuple[int, int]]) -> int:
    """Servers for daily jobs: copies of one job share a server, different jobs don't."""
    delta = [0] * (DAY + 1)
    for start, duration in jobs:
        if not 0 <= start < DAY or duration < 1:
            raise ValueError("start is a minute of the day and duration is positive")
        if duration >= DAY:                      # always running: its own server all day
            delta[0] += 1
            delta[DAY] -= 1
            continue
        end = start + duration
        delta[start] += 1
        delta[min(end, DAY)] -= 1
        if end > DAY:                            # wraps past midnight into the next day
            delta[0] += 1
            delta[end - DAY] -= 1
    running = peak = 0
    for change in delta[:DAY]:
        running += change
        peak = max(peak, running)
    return peak
'''

ONCALL_BRUTE = '''
def _segments_brute(rotations):
    times = sorted({t for _, s, e in rotations for t in (s, e)})
    out = []
    for a, b in zip(times, times[1:]):
        names = sorted({n for n, s, e in rotations if s <= a < e})
        if not names:
            continue
        if out and out[-1][1] == a and out[-1][2] == names:
            out[-1][1] = b
        else:
            out.append([a, b, names])
    return out

def _concurrency_brute(meetings, x):
    if not meetings:
        return 0, []
    lo, hi = min(s for s, _ in meetings), max(e for _, e in meetings)
    counts = [sum(s <= t < e for s, e in meetings) for t in range(lo, hi)]
    ranges = []
    for i, c in enumerate(counts):
        if c == x:
            if ranges and ranges[-1][1] == lo + i:
                ranges[-1][1] += 1
            else:
                ranges.append([lo + i, lo + i + 1])
    return max(counts), ranges

def _servers_brute(jobs):
    best = 0
    for t in range(1440):
        running = 0
        for s, d in jobs:
            running += any(s + 1440 * day <= t + 1440 * k < s + 1440 * day + d
                           for day in range(-1, 3) for k in range(0, 3))
        best = max(best, running)
    return best
'''

ONCALL = {
    "id": "g-oncall-timeline",
    "title": "On-Call Coverage Timeline",
    "difficulty": "Medium",
    "category": "Google L4",
    "tags": ["intervals", "sweep line", "sorting", "hash map"],
    "entry": "oncall_segments",
    "mode": "script",
    "target_minutes": 45,
    "timeout": 30,
    "description": """
*Variants of the meeting-rooms family (LeetCode 253) reported in Google rounds: on-call
consolidation, exact concurrency, and recurring daily jobs. For room counts and room assignment
(LeetCode 253 and 2402) see "Booking the Conference Floor".*

An incident tool shows who is on call at every moment. Each rotation is `(name, start, end)`,
half-open `[start, end)` in minutes.

```python
def oncall_segments(rotations: list[tuple[str, int, int]]) -> list[list]: ...

oncall_segments([("A", 10, 50), ("B", 20, 60), ("C", 30, 40), ("D", 30, 40)])
# [[10, 20, ["A"]], [20, 30, ["A", "B"]], [30, 40, ["A", "B", "C", "D"]],
#  [40, 50, ["A", "B"]], [50, 60, ["B"]]]
```

Return the **maximal** stretches `[start, end, names]` during which the set of people on call
doesn't change, sorted by start; `names` is sorted. Leave out gaps with nobody on call. Two
back-to-back stretches with the same people are one stretch. A person may have overlapping or
back-to-back rotations (they're on call while any of them is active). `start >= end` raises
`ValueError`. Up to 100,000 rotations.
""",
    "parts": [
        {
            "title": "Who is on call?",
            "description": """
```python
def oncall_segments(rotations: list[tuple[str, int, int]]) -> list[list]: ...
```

100,000 rotations: checking every pair of rotations is too slow.
""",
        },
        {
            "title": "Exactly X at once",
            "description": """
```python
def exact_concurrency(meetings: list[list[int]], x: int) -> tuple[int, list[list[int]]]: ...

exact_concurrency([[1, 5], [2, 6], [4, 8], [5, 7]], 2)   # (3, [[2, 4], [6, 7]])
exact_concurrency([[1, 3], [3, 5]], 2)                   # (1, [])
```

Return `(peak, ranges)`: the most meetings running at once, and the maximal half-open ranges
`[a, b)` during which **exactly** `x` meetings run, sorted. A meeting ending at `t` and another
starting at `t` don't overlap (no zero-width overlap is counted). `x < 1` or a meeting with
`start >= end` raises `ValueError`. No meetings: `(0, [])`.
""",
        },
        {
            "title": "Jobs every day",
            "description": """
```python
def min_servers(jobs: list[tuple[int, int]]) -> int: ...

min_servers([(1380, 120), (0, 60)])   # 2: the first runs 23:00-01:00, overlapping the second
min_servers([(600, 3000)])            # 1: runs for days, so its server is always busy
```

Each job `(start, duration)` starts **every day** at minute `start` (`0 <= start < 1440`) and
runs `duration` minutes (`duration >= 1`), carrying past midnight into the next day. Copies of
the **same** job may overlap on one server; **different** jobs need different servers. Return
the fewest servers: the most different jobs running at the same moment. Invalid values raise
`ValueError`.
""",
        },
    ],
    "discussion": [
        "Return each person's employee id and team with every segment. What does that add to the time and space, and which symbol stands for what?",
        "The rotations live on 100 shards. How would you compute the segments without moving everything to one machine?",
        "In part 2, what changes if a meeting ending at `t` and one starting at `t` should count as overlapping?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `defaultdict(list)` groups changes by time; `sorted(d)` gives the times in order.
- `zip(times, times[1:])` walks consecutive pairs: each pair is one stretch.
- `Counter` keeps a count per name; delete a key when it reaches 0 so `sorted(active)` lists
  only people on call.
- A difference array `[0] * 1441`: `+1` at a start, `-1` at an end, then a running sum.
""",
    "starter": '''def oncall_segments(rotations: list[tuple[str, int, int]]) -> list[list]:
    pass
''',
    "solution": ONCALL_SOLUTION,
    "editorial": [
        """
**Idea:** a **sweep line**. The set of people on call only changes at rotation starts and ends.
Collect those times, apply every change at a time together, and between consecutive times the
set is constant: that stretch is one candidate segment. Join it to the previous segment when
they touch and have the same people.

**Steps:** `changes[time]` lists `(name, +1/-1)`. Sort the times; walk consecutive pairs
`(t, next)`: apply the changes at `t` to a `Counter` (drop names at 0); if anyone is on call,
extend the last segment (same names, touching) or start a new one `[t, next, sorted names]`.

**Complexity:** O(n log n) for sorting the times, plus O(output) for the name lists. Precisely:
O(n log n + Σ kᵢ log kᵢ), where kᵢ is the number of people in segment i.

**Pitfalls:** applying an end before a start at the same time one by one and emitting a
zero-width segment; a set instead of a count (a person with two overlapping rotations would
leave too early); not merging back-to-back segments with the same people.
""",
        """
**Idea:** the same sweep with counts instead of names: `+1` at each start, `-1` at each end,
**summed per time**, so an end and a start at the same time cancel out and no zero-width
overlap appears. Between consecutive times the count is constant: track the peak, and collect
the stretches where it equals `x`, joining touching ones.

**Steps:** `delta[time] += 1 / -= 1`; sort the times; for each consecutive pair add
`delta[t]` to `running`, update `peak`, and record `[t, next]` when `running == x`.

**Complexity:** O(n log n).

**Pitfalls:** processing a start before an end at the same time one event at a time (the peak
counts a zero-width overlap: `[[1, 3], [3, 5]]` would report 2); not joining touching
ranges; reporting ranges for `x = 0` across the whole timeline.
""",
        """
**Idea:** fold every day onto one 24-hour circle. A job with `duration < 1440` occupies
`[start, start + duration)`, split at midnight if it wraps; it never overlaps its own next copy
by more than that, and copies of one job share a server, so it counts once. A job lasting a
day or more is always running: it occupies the whole circle. The answer is the peak of the
number of jobs covering a minute, from a difference array over the 1,440 minutes.

**Steps:** `delta = [0] * 1441`. For each job: whole day if `duration >= 1440`; else add
`[start, min(end, 1440))` and, if `end > 1440`, `[0, end - 1440)`. Running sum, take the max.

**Complexity:** O(n + 1440).

**Pitfalls:** dropping the part after midnight (truncating instead of wrapping); counting a
multi-day job once per day it spans (copies share one server); `end % 1440` when `end` is
exactly a multiple of the day.
""",
    ],
    "tests": [
        T(1, """
            result = oncall_segments([("A", 10, 50), ("B", 20, 60), ("C", 30, 40), ("D", 30, 40)])
        """, [[10, 20, ["A"]], [20, 30, ["A", "B"]], [30, 40, ["A", "B", "C", "D"]], [40, 50, ["A", "B"]],
              [50, 60, ["B"]]], label="example from the statement"),
        T(1, """
            out = [oncall_segments([]),
                   oncall_segments([("A", 0, 10), ("A", 10, 20), ("B", 30, 40)]),
                   oncall_segments([("A", 0, 10), ("A", 5, 15), ("B", 10, 12)])]
            try:
                oncall_segments([("A", 5, 5)]); out.append("no error")
            except ValueError:
                out.append("ValueError")
            result = out
        """, [[], [[0, 20, ["A"]], [30, 40, ["B"]]], [[0, 10, ["A"]], [10, 12, ["A", "B"]], [12, 15, ["A"]]],
              "ValueError"], label="back-to-back rotations join; gaps left out; overlapping rotations of one person"),
        TB(1, ONCALL_BRUTE, """
            import random
            rng = random.Random(51)
            ok = True
            for _ in range(300):
                rots = []
                for _ in range(rng.randint(0, 7)):
                    s = rng.randint(0, 20)
                    rots.append((rng.choice("ABCD"), s, s + rng.randint(1, 8)))
                ok = ok and oncall_segments(rots) == _segments_brute(rots)
            result = ok
        """, True, label="randomized against checking every stretch"),
        T(1, """
            rots = [(f"p{i % 500}", i * 7 % 100_000, i * 7 % 100_000 + 50) for i in range(100_000)]
            out = oncall_segments(rots)
            result = [len(out), out[0], out[-1][:2]]
        """, [100049, [0, 1, ["p0"]], [100048, 100049]], label="100,000 rotations", time_limit_ms=6000),
        T(2, """
            result = [exact_concurrency([[1, 5], [2, 6], [4, 8], [5, 7]], 2),
                      exact_concurrency([[1, 3], [3, 5]], 2), exact_concurrency([], 1),
                      exact_concurrency([[1, 3], [3, 5]], 1)]
        """, [[3, [[2, 4], [6, 7]]], [1, []], [0, []], [1, [[1, 5]]]],
           label="examples; back-to-back meetings don't overlap, and their ranges join"),
        TB(2, ONCALL_BRUTE, """
            import random
            rng = random.Random(52)
            ok = True
            for _ in range(300):
                ms = []
                for _ in range(rng.randint(0, 7)):
                    s = rng.randint(0, 20)
                    ms.append([s, s + rng.randint(1, 8)])
                x = rng.randint(1, 4)
                ok = ok and exact_concurrency(ms, x) == _concurrency_brute(ms, x)
            for bad in (lambda: exact_concurrency([[1, 2]], 0), lambda: exact_concurrency([[3, 3]], 1)):
                try:
                    bad(); ok = False
                except ValueError:
                    pass
            result = ok
        """, True, label="randomized against counting every minute; invalid input"),
        T(3, """
            result = [min_servers([(1380, 120), (0, 60)]), min_servers([(600, 3000)]),
                      min_servers([(0, 1440), (0, 1440)]), min_servers([(1380, 60), (0, 60)]),
                      min_servers([(100, 1500), (50, 10)]), min_servers([])]
        """, [2, 1, 2, 1, 2, 0],
           label="examples; a job ending exactly at midnight doesn't overlap one starting then; a long job wraps"),
        TB(3, ONCALL_BRUTE, """
            import random
            rng = random.Random(53)
            ok = True
            for _ in range(60):
                jobs = [(rng.choice([0, 60, 700, 1380, 1439, rng.randint(0, 1439)]),
                         rng.choice([1, 60, 120, 1439, 1440, 1441, 3000, rng.randint(1, 2000)]))
                        for _ in range(rng.randint(0, 5))]
                ok = ok and min_servers(jobs) == _servers_brute(jobs)
            for bad in ([(1440, 5)], [(5, 0)], [(-1, 5)]):
                try:
                    min_servers(bad); ok = False
                except ValueError:
                    pass
            result = ok
        """, True, label="randomized against checking every minute of several days; invalid jobs"),
    ],
}


# ============================================================ car rentals and CPU pools (heaps)
FLEET_SOLUTION = '''import heapq


def _ordered(orders: list[tuple[str, int, int]]) -> list[tuple[int, int, int, str]]:
    for order_id, pickup, ret in orders:
        if pickup >= ret:
            raise ValueError(f"order {order_id} needs pickup < return")
    return sorted((pickup, ret, i, order_id) for i, (order_id, pickup, ret) in enumerate(orders))


def _allocate(orders, limit):
    """Cars (lists of order ids) and rejected ids; at most `limit` cars (None: no limit)."""
    cars: list[list[str]] = []
    busy: list[tuple[int, int]] = []             # (return time, car) for cars out on rental
    free: list[int] = []                         # ids of cars in the lot
    rejected = []
    for pickup, ret, _, order_id in _ordered(orders):
        while busy and busy[0][0] <= pickup:     # returned at or before this pickup
            heapq.heappush(free, heapq.heappop(busy)[1])
        if free:
            car = heapq.heappop(free)            # the smallest free car id
        elif limit is None or len(cars) < limit:
            car = len(cars)
            cars.append([])
        else:
            rejected.append(order_id)
            continue
        cars[car].append(order_id)
        heapq.heappush(busy, (ret, car))
    return cars, rejected


def assign_cars(orders: list[tuple[str, int, int]]) -> list[list[str]]:
    """Each car's orders, using as few cars as possible."""
    return _allocate(orders, None)[0]


def assign_with_cap(orders: list[tuple[str, int, int]], k: int) -> tuple[list[list[str]], list[str]]:
    """At most k cars: (each car's orders, ids of orders that found no car)."""
    if k < 0:
        raise ValueError("k must be non-negative")
    return _allocate(orders, k)


def last_finish(arrivals: list[int], run_time: int, cpus: int) -> int:
    """When the last task finishes; tasks wait in arrival order for the first free CPU."""
    if run_time < 1 or cpus < 1:
        raise ValueError("run_time and cpus must be positive")
    free_at = [0] * min(cpus, len(arrivals))     # when each CPU is next free
    finish = 0
    for arrival in sorted(arrivals):
        start = max(arrival, heapq.heappop(free_at))
        finish = start + run_time
        heapq.heappush(free_at, finish)
    return finish
'''

FLEET_BRUTE = '''
def _min_cars(orders):
    """Peak number of rentals out at once (the fewest cars possible)."""
    times = sorted({t for _, p, r in orders for t in (p, r)})
    return max((sum(p <= t < r for _, p, r in orders) for t in times), default=0)

def _valid(orders, cars):
    """Every order on exactly one car, and no car has two overlapping rentals."""
    span = {o: (p, r) for o, p, r in orders}
    if sorted(o for car in cars for o in car) != sorted(span):
        return False
    for car in cars:
        rentals = sorted(span[o] for o in car)
        if any(a[1] > b[0] for a, b in zip(rentals, rentals[1:])):
            return False
    return True

def _cpu_brute(arrivals, run, cpus):
    waiting = sorted(arrivals)
    running, t, finish = [], 0, 0
    while waiting or running:
        running = [end for end in running if end > t]
        while waiting and waiting[0] <= t and len(running) < cpus:
            waiting.pop(0)
            running.append(t + run)
            finish = max(finish, t + run)
        t += 1
    return finish
'''

FLEET = {
    "id": "g-rental-fleet",
    "title": "Rental Fleet and CPU Pool",
    "difficulty": "Medium",
    "category": "Google L4",
    "tags": ["heap", "greedy", "intervals", "simulation"],
    "entry": "assign_cars",
    "mode": "script",
    "target_minutes": 45,
    "timeout": 30,
    "description": """
*Variants of the meeting-rooms family (LeetCode 253) reported in Google rounds: car-rental
assignment, a capped fleet, and a CPU pool where tasks wait.*

A car-rental branch gets orders `(order_id, pickup, return)` with integer times,
`pickup < return`. A car returned at time `t` can go out again at time `t`.

```python
def assign_cars(orders: list[tuple[str, int, int]]) -> list[list[str]]: ...

assign_cars([("o1", 0, 30), ("o2", 5, 10), ("o3", 15, 20), ("o4", 10, 15)])
# [["o1"], ["o2", "o4", "o3"]]
```

Assign every order to a car so no car has two overlapping rentals, using **as few cars as
possible**. Return each car's orders in the order it serves them; car `i` is the `i`-th list.

To make the answer unique, process orders by pickup time (ties: earlier return first, then
input order). Give each order the **lowest-numbered car that is back** by its pickup time; if
none is, add a new car (the next number). `pickup >= return` raises `ValueError`. Up to 100,000
orders.
""",
    "parts": [
        {
            "title": "Fewest cars",
            "description": """
```python
def assign_cars(orders: list[tuple[str, int, int]]) -> list[list[str]]: ...
```

100,000 orders: scanning every car for every order is too slow when there are many cars.
""",
        },
        {
            "title": "A capped fleet",
            "description": """
```python
def assign_with_cap(orders: list[tuple[str, int, int]], k: int) -> tuple[list[list[str]], list[str]]: ...

assign_with_cap([("a", 0, 10), ("b", 1, 5), ("c", 2, 6), ("d", 5, 8)], 2)
# ([["a"], ["b", "d"]], ["c"])
```

The branch owns only `k` cars. Process orders exactly as in part 1; an order that finds no car
back and no unused car left is **rejected** (it takes no car). Return the cars' orders and the
rejected order ids in processing order. `k < 0` raises `ValueError`.
""",
        },
        {
            "title": "Tasks waiting for CPUs",
            "description": """
```python
def last_finish(arrivals: list[int], run_time: int, cpus: int) -> int: ...

last_finish([1, 4, 6], 5, 2)   # 11
```

Tasks arrive at the given times (in any order) and each runs `run_time` on one of `cpus` CPUs.
A task that arrives when every CPU is busy **waits** for the earliest CPU to free up; waiting
tasks start in arrival order. Return the time the last task finishes (`0` for no tasks).
`run_time < 1` or `cpus < 1` raises `ValueError`. Up to 100,000 tasks.

With `[1, 4, 6]`, run time 5 and 2 CPUs: the first task runs 1–6, the second 4–9, and the
third arrives at 6, when the first CPU frees up, so it runs 6–11.
""",
        },
    ],
    "discussion": [
        "Part 2 rejects whoever arrives when the lot is empty. How would you instead serve as many orders as possible with k cars?",
        "Why does giving each order any car that's back (not a clever choice) still use the fewest cars?",
        "Orders arrive live, by phone, before their pickup time. What changes, and what can you promise a customer at booking time?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `heapq` is a min-heap on a plain list: `heappush(h, x)`, `heappop(h)`, `h[0]` peeks.
- Push tuples to order by several keys: `(return_time, car_id)`.
- Two heaps: one of busy cars by return time, one of free car ids, so the smallest free id
  is `heappop(free)`.
- `sorted(... for i, (a, b, c) in enumerate(orders))` adds the input index as a tie-breaker.
""",
    "starter": '''def assign_cars(orders: list[tuple[str, int, int]]) -> list[list[str]]:
    pass
''',
    "solution": FLEET_SOLUTION,
    "editorial": [
        """
**Idea:** interval partitioning. Sort orders by pickup; keep the cars that are out in a
**min-heap by return time** and the cars in the lot in a **min-heap of car ids**. Before each
pickup, move every car returned by then to the lot. Take the smallest id in the lot, or buy a
new car if the lot is empty. A new car is only added when every existing car is out, i.e. when
that many rentals overlap, so the fleet equals the peak overlap: the minimum.

**Steps:** sort `(pickup, return, index, id)`. For each order: pop `busy` while
`busy[0][0] <= pickup` into `free`; choose `heappop(free)` or a new car; append the order to
its list; push `(return, car)` onto `busy`.

**Complexity:** O(n log n).

**Pitfalls:** `<` instead of `<=` (a car returned at `t` can go out at `t`); scanning all cars
per order (O(n·c)); choosing the car that returned earliest instead of the smallest free id
(also minimal, but a different assignment than asked).
""",
        """
**Idea:** the same allocator with a cap: when the lot is empty and `k` cars exist, the order is
rejected and nothing changes. Everything else is identical, so part 1 is the cap `None`.

**Steps:** in the "no free car" branch, add a car only if `len(cars) < k`; otherwise append the
id to `rejected` and continue.

**Complexity:** O(n log n).

**Pitfalls:** giving a rejected order a car later (it's gone); counting rejected orders toward
the fleet; `k = 0` (every order is rejected, the fleet is empty).
""",
        """
**Idea:** a min-heap of the times each CPU is next free. Tasks are taken in arrival order; each
one starts at `max(arrival, earliest free time)` and frees that CPU at `start + run_time`.
Because every task runs equally long, taking the earliest-free CPU for the next waiting task is
exactly first-come, first-served.

**Steps:** heap of `min(cpus, n)` zeros. For each arrival in sorted order: `start = max(arrival,
heappop(heap))`; push `start + run_time`. The last finish time is the answer (it's also the
largest, since starts never decrease).

**Complexity:** O(n log c) for c CPUs (after sorting).

**Pitfalls:** starting a task at its arrival even when all CPUs are busy; not sorting the
arrivals; a heap of `cpus` entries when `cpus` is huge (only `n` can ever be used).
""",
    ],
    "tests": [
        T(1, """
            result = assign_cars([("o1", 0, 30), ("o2", 5, 10), ("o3", 15, 20), ("o4", 10, 15)])
        """, [["o1"], ["o2", "o4", "o3"]], label="example from the statement"),
        T(1, """
            out = [assign_cars([]), assign_cars([("a", 0, 5), ("b", 5, 9), ("c", 0, 9)]),
                   assign_cars([("x", 0, 10), ("y", 0, 4), ("z", 4, 6), ("w", 12, 13)])]
            try:
                assign_cars([("bad", 4, 4)]); out.append("no error")
            except ValueError:
                out.append("ValueError")
            result = out
        """, [[], [["a", "b"], ["c"]], [["y", "z", "w"], ["x"]], "ValueError"],
           label="return at t, pickup at t share a car; ties by earlier return; lowest free car id"),
        TB(1, FLEET_BRUTE, """
            import random
            rng = random.Random(61)
            ok = True
            for _ in range(300):
                orders = []
                for i in range(rng.randint(0, 9)):
                    p = rng.randint(0, 20)
                    orders.append((f"o{i}", p, p + rng.randint(1, 8)))
                cars = assign_cars(orders)
                ok = ok and _valid(orders, cars) and len(cars) == _min_cars(orders)
            result = ok
        """, True, label="randomized: every order placed, no overlaps, as few cars as the peak"),
        T(1, """
            orders = [(f"o{i}", (i * 37) % 50_000, (i * 37) % 50_000 + 1 + i % 400) for i in range(100_000)]
            cars = assign_cars(orders)
            result = [len(cars), cars[0][:3], sum(map(len, cars))]
        """, [402, ["o0", "o22973", "o20275"], 100000], label="100,000 orders", time_limit_ms=6000),
        T(2, """
            result = [assign_with_cap([("a", 0, 10), ("b", 1, 5), ("c", 2, 6), ("d", 5, 8)], 2),
                      assign_with_cap([("a", 0, 10)], 0),
                      assign_with_cap([("a", 0, 4), ("b", 4, 8), ("c", 4, 9)], 1)]
        """, [[[["a"], ["b", "d"]], ["c"]], [[], ["a"]], [[["a", "b"]], ["c"]]],
           label="example; k = 0; the car back at t serves the first order at t"),
        TB(2, FLEET_BRUTE, """
            import random
            rng = random.Random(62)
            ok = True
            for _ in range(300):
                orders = []
                for i in range(rng.randint(0, 9)):
                    p = rng.randint(0, 20)
                    orders.append((f"o{i}", p, p + rng.randint(1, 8)))
                k = rng.randint(0, 4)
                cars, rejected = assign_with_cap(orders, k)
                served = [o for o in orders if o[0] not in rejected]
                ok = ok and len(cars) <= k and _valid(served, cars)
                ok = ok and (k >= _min_cars(orders)) == (rejected == []) and cars == assign_cars(served)
            try:
                assign_with_cap([], -1); ok = False
            except ValueError:
                pass
            result = ok
        """, True, label="randomized: at most k cars; no rejections exactly when k is enough"),
        T(3, """
            result = [last_finish([1, 4, 6], 5, 2), last_finish([], 5, 2), last_finish([6, 1, 4], 5, 1),
                      last_finish([0, 0, 0, 0], 3, 10)]
        """, [11, 0, 16, 3], label="example; no tasks; one CPU; more CPUs than tasks"),
        TB(3, FLEET_BRUTE, """
            import random
            rng = random.Random(63)
            ok = True
            for _ in range(200):
                arrivals = [rng.randint(0, 15) for _ in range(rng.randint(0, 8))]
                run, cpus = rng.randint(1, 6), rng.randint(1, 3)
                ok = ok and last_finish(arrivals, run, cpus) == _cpu_brute(arrivals, run, cpus)
            for bad in ((0, 1), (1, 0)):
                try:
                    last_finish([1], *bad); ok = False
                except ValueError:
                    pass
            result = ok
        """, True, label="randomized against a tick-by-tick simulation; invalid input"),
        T(3, """
            arrivals = [(i * 7919) % 1_000_000 for i in range(100_000)]
            result = [last_finish(arrivals, 50, 4), last_finish(arrivals, 50, 10**9)]
        """, [1250008, 999999], label="100,000 tasks; a huge number of CPUs", time_limit_ms=4000),
    ],
}


# ============================================================ weighted job scheduling (LeetCode 1235)
JOBS_SOLUTION = '''from bisect import bisect_right


def _sorted_jobs(jobs):
    for start, end, profit in jobs:
        if start >= end or profit < 0:
            raise ValueError("each job needs start < end and profit >= 0")
    return sorted((end, start, profit, i) for i, (start, end, profit) in enumerate(jobs))


def max_profit(jobs: list[tuple[int, int, int]]) -> int:
    """Most profit from jobs that don't overlap; one may start when another ends."""
    return best_schedule(jobs)[0]


def best_schedule(jobs: list[tuple[int, int, int]]) -> tuple[int, list[int]]:
    """(best profit, indexes of one best set of jobs, sorted)."""
    order = _sorted_jobs(jobs)
    ends = [end for end, _, _, _ in order]
    best = [0] * (len(order) + 1)          # best[k]: most profit using the first k jobs by end
    for k, (end, start, profit, _) in enumerate(order, 1):
        fits = bisect_right(ends, start, 0, k - 1)   # jobs ending at or before this start
        best[k] = max(best[k - 1], best[fits] + profit)
    chosen, k = [], len(order)
    while k:                               # walk back through the choices
        end, start, profit, index = order[k - 1]
        fits = bisect_right(ends, start, 0, k - 1)
        if best[k] == best[k - 1]:
            k -= 1
        else:
            chosen.append(index)
            k = fits
    return best[-1], sorted(chosen)


def max_profit_k(jobs: list[tuple[int, int, int]], k: int) -> int:
    """Most profit from at most k jobs that don't overlap."""
    if k < 0:
        raise ValueError("k must be non-negative")
    order = _sorted_jobs(jobs)
    ends = [end for end, _, _, _ in order]
    fits = [bisect_right(ends, start, 0, i) for i, (_, start, _, _) in enumerate(order)]
    previous = [0] * (len(order) + 1)      # most profit with at most (used - 1) jobs
    for _ in range(min(k, len(order))):
        current = [0] * (len(order) + 1)
        for i, (_, _, profit, _) in enumerate(order):
            current[i + 1] = max(current[i], previous[fits[i]] + profit)
        previous = current
    return previous[-1]
'''

JOBS_BRUTE = '''
import itertools as _it

def _ok(jobs, chosen):
    picked = sorted(jobs[i][:2] for i in chosen)
    return all(a[1] <= b[0] for a, b in zip(picked, picked[1:]))

def _brute(jobs, k=None):
    best = 0
    for r in range(len(jobs) + 1):
        if k is not None and r > k:
            break
        for combo in _it.combinations(range(len(jobs)), r):
            if _ok(jobs, combo):
                best = max(best, sum(jobs[i][2] for i in combo))
    return best

def _random_jobs(rng, n):
    out = []
    for _ in range(n):
        s = rng.randint(0, 15)
        out.append((s, s + rng.randint(1, 6), rng.randint(0, 20)))
    return out
'''

JOBS = {
    "id": "g-job-profit",
    "title": "Booking Paid Gigs",
    "difficulty": "Hard",
    "category": "Google L4",
    "tags": ["dynamic programming", "binary search", "sorting", "intervals"],
    "entry": "max_profit",
    "mode": "script",
    "target_minutes": 45,
    "timeout": 30,
    "description": """
*Reported in Google interviews as LeetCode 1235, "Maximum Profit in Job Scheduling", with
follow-ups to return the chosen jobs and to cap how many you take.*

A freelancer is offered gigs `(start, end, profit)`, each over `[start, end)`. They can work one
gig at a time; a gig ending at `t` and one starting at `t` don't overlap.

```python
def max_profit(jobs: list[tuple[int, int, int]]) -> int: ...

max_profit([(1, 3, 50), (2, 4, 10), (3, 5, 40), (3, 6, 70)])   # 120: gigs 0 and 3
max_profit([(1, 2, 5), (1, 3, 6), (1, 4, 4)])                  # 6
```

Return the most profit from gigs that don't overlap. A gig with `start >= end` or a negative
profit raises `ValueError`. Up to 50,000 gigs; times up to 10^9.
""",
    "parts": [
        {
            "title": "Most profit",
            "description": """
```python
def max_profit(jobs: list[tuple[int, int, int]]) -> int: ...
```

50,000 gigs: trying every subset is out, and so is comparing every pair.
""",
        },
        {
            "title": "Which gigs?",
            "description": """
```python
def best_schedule(jobs: list[tuple[int, int, int]]) -> tuple[int, list[int]]: ...

best_schedule([(1, 3, 50), (2, 4, 10), (3, 5, 40), (3, 6, 70)])   # (120, [0, 3])
```

Return the best profit and the indexes (into `jobs`, sorted) of one set of gigs that earns it.
If several sets tie, any of them is accepted.
""",
        },
        {
            "title": "At most k gigs",
            "description": """
```python
def max_profit_k(jobs: list[tuple[int, int, int]], k: int) -> int: ...

max_profit_k([(1, 2, 4), (2, 3, 4), (1, 3, 7)], 1)   # 7
max_profit_k([(1, 2, 4), (2, 3, 4), (1, 3, 7)], 2)   # 8
```

The freelancer takes **at most** `k` gigs. Return the most profit. `k < 0` raises `ValueError`.
Here `n · k` is at most 1,000,000.
""",
        },
    ],
    "discussion": [
        "Why sort by end time rather than start time for this recurrence?",
        "A gig ending at `t` now needs a one-unit break before the next. What's the smallest change?",
        "Gigs arrive one at a time, in order of end time, and you must report the best profit after each. Does the approach still work?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `bisect_right(ends, start)` counts the ends `<= start` in a sorted list (the gigs that fit
  before this one); `bisect_right(a, x, lo, hi)` searches only `a[lo:hi]`.
- Sort tuples whose first item is the key: `sorted((end, start, profit, i) for ...)`.
- A DP list one longer than the input, `best = [0] * (n + 1)`, avoids special-casing "no gigs".
""",
    "starter": '''def max_profit(jobs: list[tuple[int, int, int]]) -> int:
    pass
''',
    "solution": JOBS_SOLUTION,
    "editorial": [
        """
**Idea:** sort gigs by end time. Let `best[k]` be the most profit using only the first `k`
gigs. Gig `k` is either skipped (`best[k - 1]`) or taken: then the previous gigs used must all
end by its start, and those are exactly a prefix of the sorted list, found by binary search.

**Steps:** sort `(end, start, profit)`; `ends` lists the end times. For gig `k`:
`fits = bisect_right(ends, start, 0, k - 1)` and `best[k] = max(best[k - 1], best[fits] + profit)`.
Return `best[n]`.

**Complexity:** O(n log n) time, O(n) space.

**Pitfalls:** `bisect_left` (drops a gig that ends exactly at this start); sorting by start
time (the prefix of compatible gigs isn't contiguous); a DP over time values (up to 10^9).

""",
        """
**Idea:** keep the DP table and walk it backwards. At gig `k`, if `best[k] == best[k - 1]`,
skipping it is optimal: move to `k - 1`. Otherwise it was taken: record it and jump to `fits`,
the prefix that ends before it starts.

**Steps:** fill `best` as in part 1, keeping each gig's original index. From `k = n` while
`k > 0`: skip or take as above. Sort the recorded indexes.

**Complexity:** O(n log n).

**Pitfalls:** recording sorted positions instead of the original indexes; walking forwards
(the table only says what's optimal for prefixes); assuming the cheaper gig in a tie is
required (any optimal set is fine).
""",
        """
**Idea:** add the number of gigs used as a second dimension. `cur[i]` is the most profit from
the first `i` gigs using at most `j` of them; it's built from the previous row: `cur[i + 1] =
max(cur[i], prev[fits[i]] + profit[i])`. After `min(k, n)` rows, the last entry is the answer.

**Steps:** precompute `fits` once by binary search. Start with a row of zeros (zero gigs).
Repeat `min(k, n)` times, building a new row from the previous one.

**Complexity:** O(n log n + n · k) time, O(n) space (two rows).

**Pitfalls:** reusing the current row for the "take" case (that allows unlimited gigs); running
`k` rows when `k > n` (wasted work); "exactly k" instead of "at most k" (starting the row with
zeros gives "at most").
""",
    ],
    "tests": [
        T(1, """
            result = [max_profit([(1, 3, 50), (2, 4, 10), (3, 5, 40), (3, 6, 70)]),
                      max_profit([(1, 2, 5), (1, 3, 6), (1, 4, 4)]), max_profit([]),
                      max_profit([(1, 2, 5), (2, 3, 5), (3, 4, 5)])]
        """, [120, 6, 0, 15], label="examples; back-to-back gigs fit"),
        T(1, """
            out = []
            for bad in ([(3, 3, 1)], [(1, 2, -1)]):
                try:
                    max_profit(bad); out.append("no error")
                except ValueError:
                    out.append("ValueError")
            result = out
        """, ["ValueError", "ValueError"], label="invalid gigs"),
        TB(1, JOBS_BRUTE, """
            import random
            rng = random.Random(71)
            result = all(max_profit(js) == _brute(js) for js in (_random_jobs(rng, rng.randint(0, 9)) for _ in range(300)))
        """, True, label="randomized against trying every subset"),
        T(1, """
            jobs = [((i * 7919) % 10**9, (i * 7919) % 10**9 + 1 + (i * 31) % 10**6, i % 1000) for i in range(50_000)]
            result = max_profit(jobs)
        """, 1233655, label="50,000 gigs, times up to 10^9", time_limit_ms=3000),
        T(2, """
            result = [best_schedule([(1, 3, 50), (2, 4, 10), (3, 5, 40), (3, 6, 70)]), best_schedule([]),
                      best_schedule([(5, 9, 3), (1, 5, 3)])]
        """, [[120, [0, 3]], [0, []], [6, [0, 1]]], label="example; empty; indexes refer to the input order"),
        TB(2, JOBS_BRUTE, """
            import random
            rng = random.Random(72)
            ok = True
            for _ in range(300):
                js = _random_jobs(rng, rng.randint(0, 9))
                profit, chosen = best_schedule(js)
                ok = ok and profit == _brute(js) and chosen == sorted(set(chosen)) and _ok(js, chosen)
                ok = ok and sum(js[i][2] for i in chosen) == profit
            result = ok
        """, True, label="randomized: the chosen gigs don't overlap and earn the best profit"),
        T(3, """
            js = [(1, 2, 4), (2, 3, 4), (1, 3, 7)]
            result = [max_profit_k(js, 0), max_profit_k(js, 1), max_profit_k(js, 2), max_profit_k(js, 50), max_profit_k([], 3)]
        """, [0, 7, 8, 8, 0], label="examples; k = 0; k larger than the number of gigs"),
        TB(3, JOBS_BRUTE, """
            import random
            rng = random.Random(73)
            ok = True
            for _ in range(300):
                js = _random_jobs(rng, rng.randint(0, 8))
                k = rng.randint(0, 4)
                ok = ok and max_profit_k(js, k) == _brute(js, k)
            try:
                max_profit_k([], -1); ok = False
            except ValueError:
                pass
            result = ok
        """, True, label="randomized against trying every subset of at most k gigs"),
        T(3, """
            jobs = [((i * 7919) % 10**6, (i * 7919) % 10**6 + 1 + (i * 31) % 5000, i % 1000) for i in range(20_000)]
            result = [max_profit_k(jobs, 50), max_profit_k(jobs[:400], 10**9) == max_profit(jobs[:400])]
        """, [49910, True], label="n · k = 1,000,000; a huge k is capped at n", time_limit_ms=6000),
    ],
}


# ============================================================ duplicate-free ranges
RANGES_SOLUTION = '''from bisect import bisect_left


def _check_query(n, left, right):
    if not 0 <= left <= right < n:
        raise IndexError(f"bad range [{left}, {right}]")


class UniqueRanges:
    def __init__(self, values: list[int]):
        self.n = len(values)
        last = {}
        self.start = []                     # start[r]: smallest l with values[l..r] all different
        lowest = 0
        for r, value in enumerate(values):
            if value in last:
                lowest = max(lowest, last[value] + 1)
            last[value] = r
            self.start.append(lowest)
        # sparse table over the length of the longest run ending at each r
        run = [r - s + 1 for r, s in enumerate(self.start)]
        self.table = [run]
        width = 1
        while 2 * width <= self.n:
            prev = self.table[-1]
            self.table.append([max(prev[i], prev[i + width]) for i in range(self.n - 2 * width + 1)])
            width *= 2

    def all_different(self, left: int, right: int) -> bool:
        """True if values[left..right] (inclusive) has no repeated value. O(1)."""
        _check_query(self.n, left, right)
        return self.start[right] <= left

    def _range_max(self, lo, hi):
        level = (hi - lo + 1).bit_length() - 1
        row = self.table[level]
        return max(row[lo], row[hi - (1 << level) + 1])

    def longest_unique(self, left: int, right: int) -> int:
        """Length of the longest stretch inside values[left..right] with no repeated value."""
        _check_query(self.n, left, right)
        # start[] never decreases: find the first r whose run starts at or after left
        first = bisect_left(self.start, left, left, right + 1)
        best = first - left                 # runs ending before `first` are cut off at left
        if first <= right:
            best = max(best, self._range_max(first, right))
        return best


class LiveUniqueRanges:
    """all_different with point updates: O(log n) per update and per query."""

    def __init__(self, values: list[int]):
        self.values = list(values)
        self.n = len(values)
        self.positions: dict[int, list[int]] = {}
        for i, value in enumerate(values):
            self.positions.setdefault(value, []).append(i)
        self.size = 1
        while self.size < max(1, self.n):
            self.size *= 2
        self.tree = [-1] * (2 * self.size)  # max over i of prev[i]: the last equal value before i
        for indexes in self.positions.values():
            for before, i in zip([-1] + indexes, indexes):
                self.tree[self.size + i] = before
        for node in range(self.size - 1, 0, -1):
            self.tree[node] = max(self.tree[2 * node], self.tree[2 * node + 1])

    def _set_prev(self, i, before):
        node = self.size + i
        self.tree[node] = before
        node //= 2
        while node:
            self.tree[node] = max(self.tree[2 * node], self.tree[2 * node + 1])
            node //= 2

    def _neighbours(self, value, i):
        """(previous index, next index) holding value around position i, -1 / None if none."""
        indexes = self.positions.get(value, [])
        k = bisect_left(indexes, i)
        before = indexes[k - 1] if k else -1
        after_k = k + 1 if k < len(indexes) and indexes[k] == i else k
        after = indexes[after_k] if after_k < len(indexes) else None
        return before, after

    def update(self, index: int, value: int) -> None:
        if not 0 <= index < self.n:
            raise IndexError(f"bad index {index}")
        old = self.values[index]
        if old == value:
            return
        before, after = self._neighbours(old, index)
        self.positions[old].remove(index)
        if after is not None:
            self._set_prev(after, before)   # old value's next copy now points further back
        before, after = self._neighbours(value, index)
        indexes = self.positions.setdefault(value, [])
        indexes.insert(bisect_left(indexes, index), index)
        self._set_prev(index, before)
        if after is not None:
            self._set_prev(after, index)
        self.values[index] = value

    def all_different(self, left: int, right: int) -> bool:
        _check_query(self.n, left, right)
        best, lo, hi = -1, left + self.size, right + self.size + 1
        while lo < hi:                      # max of prev over [left, right]
            if lo & 1:
                best = max(best, self.tree[lo]); lo += 1
            if hi & 1:
                hi -= 1; best = max(best, self.tree[hi])
            lo //= 2; hi //= 2
        return best < left
'''

RANGES_BRUTE = '''
def _distinct(a, l, r):
    return len(set(a[l:r + 1])) == r - l + 1

def _longest(a, l, r):
    return max(j - i + 1 for i in range(l, r + 1) for j in range(i, r + 1) if _distinct(a, i, j))
'''

RANGES = {
    "id": "g-unique-ranges",
    "title": "Duplicate-Free Ranges",
    "difficulty": "Medium",
    "category": "Google L4",
    "tags": ["prefix arrays", "two pointers", "sparse table", "segment tree"],
    "entry": "UniqueRanges",
    "mode": "script",
    "target_minutes": 45,
    "timeout": 30,
    "description": """
*Reported in Google rounds: answer "are all values in this range different?" in O(1) per query
after preprocessing. Related to LeetCode 3 (longest substring without repeating characters).
Parts 2 and 3 go further than the reports (a sparse table, then a segment tree): treat them as
stretch goals.*

```python
class UniqueRanges:
    def __init__(self, values: list[int]): ...
    def all_different(self, left: int, right: int) -> bool: ...

r = UniqueRanges([1, 2, 1, 3, 4, 3])
r.all_different(0, 1)   # True:  [1, 2]
r.all_different(0, 2)   # False: 1 appears twice
r.all_different(1, 4)   # True:  [2, 1, 3, 4]
r.all_different(2, 5)   # False: 3 appears twice
```

Ranges are inclusive. A range with `left > right` or outside the list raises `IndexError`.
Up to 200,000 values and 200,000 queries.
""",
    "parts": [
        {
            "title": "O(1) per query",
            "description": """
```python
class UniqueRanges:
    def __init__(self, values: list[int]): ...
    def all_different(self, left: int, right: int) -> bool: ...
```

Preprocess in O(n), then answer each query in O(1).
""",
        },
        {
            "title": "Longest duplicate-free stretch",
            "description": """
```python
    def longest_unique(self, left: int, right: int) -> int: ...

r = UniqueRanges([1, 2, 1, 3, 4, 3])
r.longest_unique(0, 5)   # 4: [2, 1, 3, 4]
r.longest_unique(3, 5)   # 2: [3, 4] or [4, 3]
```

Return the length of the longest stretch (contiguous) inside `values[left..right]` whose values
are all different. Faster than O(length of the range) per query: O(log n) is the goal.
""",
        },
        {
            "title": "Values change",
            "description": """
```python
class LiveUniqueRanges:
    def __init__(self, values: list[int]): ...
    def update(self, index: int, value: int) -> None: ...
    def all_different(self, left: int, right: int) -> bool: ...

r = LiveUniqueRanges([1, 2, 1])
r.all_different(0, 2)   # False
r.update(2, 3)
r.all_different(0, 2)   # True
```

Now values change between queries. Support both operations in O(log n). A bad index raises
`IndexError`.
""",
        },
    ],
    "discussion": [
        "In part 1, why does `start[r]` never decrease as `r` grows, and where does part 2 rely on that?",
        "The query becomes \"does any value appear more than twice in the range?\" What do you store instead?",
        "The values are 10^9 numbers on disk and queries come all day. What would you keep in memory?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- A dict `last[value] = index` remembers where each value was last seen.
- `bisect_left(a, x, lo, hi)` binary-searches a sorted slice without copying it.
- `(length).bit_length() - 1` is ⌊log₂ length⌋, the level of a sparse table to use.
- A segment tree fits in one list of size `2 * size`: node `i` has children `2i` and `2i + 1`.
""",
    "starter": '''class UniqueRanges:
    def __init__(self, values: list[int]):
        pass

    def all_different(self, left: int, right: int) -> bool:
        pass
''',
    "solution": RANGES_SOLUTION,
    "editorial": [
        """
**Idea:** for each right end `r`, compute `start[r]`: the smallest `l` such that
`values[l..r]` has no repeat. That's the sliding-window left edge from "longest substring
without repeating characters": it moves past the previous copy of `values[r]`, and never moves
back. A range `[left, right]` is duplicate-free exactly when `start[right] <= left`.

**Steps:** `last = {}`, `lowest = 0`. For each `r`: if `values[r]` was seen,
`lowest = max(lowest, last[value] + 1)`; record `last[value] = r` and `start[r] = lowest`.
Query: `start[right] <= left`.

**Complexity:** O(n) preprocessing, O(1) per query, O(n) space.

**Pitfalls:** `lowest = last[value] + 1` without `max` (the window can jump back when an older
copy repeats: `[1, 2, 2, 1]` at `r = 3`); checking only `values[right]` against earlier values.

""",
        """
**Idea:** the longest duplicate-free stretch ending at `r` has length `r - start[r] + 1`, but
inside a query it can't start before `left`. Because `start[]` never decreases, the `r`s split
in two: those with `start[r] < left` (a prefix of the range), whose best stretch inside the
query is `[left, r]`, the longest being `first - left` where `first` is the first `r` with
`start[r] >= left`; and the rest, whose stretches fit entirely, so take the maximum of
`r - start[r] + 1` over `[first, right]` with a sparse table.

**Steps:** build a sparse table over `run[r] = r - start[r] + 1`. Query: `first =
bisect_left(start, left, left, right + 1)`; answer `max(first - left, range max over
[first, right])` (the second term only if `first <= right`).

**Complexity:** O(n log n) preprocessing, O(log n) per query (the binary search; the range
max is O(1)).

**Pitfalls:** taking the range max of `run` over the whole query (counts stretches that start
before `left`); forgetting the `first - left` term; an off-by-one in the sparse-table level.
""",
        """
**Idea:** reformulate. Let `prev[i]` be the index of the previous equal value (or -1). The
range `[left, right]` is duplicate-free exactly when **every** `prev[i] < left` for `i` in the
range: `max(prev[left..right]) < left`. Keep `prev` in a segment tree for range max, and for
each value a sorted list of its positions, so an update knows which `prev` entries change: the
changed index itself, the next copy of the old value (it now points further back), and the
next copy of the new value (it now points at this index).

**Steps:** update `(i, v)`: find the old value's neighbours of `i`; remove `i` and set
`prev[next_old] = prev_old`. Insert `i` among `v`'s positions; set `prev[i]` to the copy before
it and `prev[next_new] = i`. Query: segment-tree max over `[left, right]` `< left`.

**Complexity:** O(log n) per query; an update is O(log n) for the tree plus the list insert
(O(k) for k copies of a value; a balanced tree or `sortedcontainers.SortedList` makes it
O(log n)).

**Pitfalls:** updating only `prev[i]` (the next copy of the old value still points at `i`,
and the next copy of the new value still points past it); a plain `prev` list with an O(n) scan
per query.
""",
    ],
    "tests": [
        T(1, """
            r = UniqueRanges([1, 2, 1, 3, 4, 3])
            result = [r.all_different(0, 1), r.all_different(0, 2), r.all_different(1, 4),
                      r.all_different(2, 5), r.all_different(5, 5)]
        """, [True, False, True, False, True], label="examples from the statement"),
        T(1, """
            r = UniqueRanges([1, 2, 2, 1])
            out = [r.all_different(2, 3), r.all_different(0, 1), r.all_different(1, 3)]
            for bad in ((2, 1), (-1, 0), (0, 4)):
                try:
                    r.all_different(*bad); out.append("no error")
                except IndexError:
                    out.append("IndexError")
            result = out
        """, [True, True, False, "IndexError", "IndexError", "IndexError"],
           label="an older repeat doesn't move the window back; bad ranges"),
        TB(1, RANGES_BRUTE, """
            import random
            rng = random.Random(81)
            ok = True
            for _ in range(200):
                a = [rng.randint(0, 5) for _ in range(rng.randint(1, 12))]
                r = UniqueRanges(a)
                ok = ok and all(r.all_different(i, j) == _distinct(a, i, j)
                                for i in range(len(a)) for j in range(i, len(a)))
            result = ok
        """, True, label="randomized: every range against a set"),
        T(1, """
            n = 200_000
            a = [(i * 7919) % 150_000 for i in range(n)]
            r = UniqueRanges(a)
            result = sum(r.all_different(i % 1000, n - 1 - (i % 999) * 100) for i in range(200_000))
        """, 100495, label="200,000 values and 200,000 queries", time_limit_ms=4000),
        T(2, """
            r = UniqueRanges([1, 2, 1, 3, 4, 3])
            result = [r.longest_unique(0, 5), r.longest_unique(3, 5), r.longest_unique(2, 2), r.longest_unique(0, 2)]
        """, [4, 2, 1, 2], label="examples"),
        TB(2, RANGES_BRUTE, """
            import random
            rng = random.Random(82)
            ok = True
            for _ in range(150):
                a = [rng.randint(0, 6) for _ in range(rng.randint(1, 14))]
                r = UniqueRanges(a)
                ok = ok and all(r.longest_unique(i, j) == _longest(a, i, j)
                                for i in range(len(a)) for j in range(i, len(a)))
            result = ok
        """, True, label="randomized: every range against checking every stretch"),
        T(2, """
            n = 200_000
            a = [(i * 7919) % 150_000 for i in range(n)]
            r = UniqueRanges(a)
            result = sum(r.longest_unique(i % 1000, n - 1 - (i % 999) * 100) for i in range(200_000))
        """, 27450036141, label="200,000 queries over long ranges", time_limit_ms=6000),
        T(3, """
            r = LiveUniqueRanges([1, 2, 1])
            out = [r.all_different(0, 2)]
            r.update(2, 3)
            out += [r.all_different(0, 2)]
            r.update(0, 3)
            out += [r.all_different(0, 2), r.all_different(0, 1)]
            r.update(0, 3)
            out += [r.all_different(1, 2)]
            try:
                r.update(3, 1); out.append("no error")
            except IndexError:
                out.append("IndexError")
            result = out
        """, [False, True, False, True, True, "IndexError"], label="example; updating to the same value"),
        TB(3, RANGES_BRUTE, """
            import random
            rng = random.Random(83)
            ok = True
            for _ in range(150):
                a = [rng.randint(0, 5) for _ in range(rng.randint(1, 10))]
                r = LiveUniqueRanges(a)
                for _ in range(30):
                    i = rng.randrange(len(a))
                    v = rng.randint(0, 5)
                    a[i] = v
                    r.update(i, v)
                    l = rng.randrange(len(a)); h = rng.randrange(l, len(a))
                    ok = ok and r.all_different(l, h) == _distinct(a, l, h)
                ok = ok and all(r.all_different(i, j) == _distinct(a, i, j)
                                for i in range(len(a)) for j in range(i, len(a)))
            result = ok
        """, True, label="randomized updates and queries against a set"),
        T(3, """
            n = 100_000
            r = LiveUniqueRanges(list(range(n)))
            count = 0
            for i in range(100_000):
                r.update((i * 7919) % n, (i * 104729) % n)
                count += r.all_different(i % 50_000, i % 50_000 + 40)
            result = count
        """, 99748, label="100,000 updates and queries", time_limit_ms=8000),
    ],
}


# ============================================================ template expansion
TEMPLATE_SOLUTION = '''import re

REF = re.compile(r"%([A-Za-z0-9_]+)%")


def expand(template: str, values: dict[str, str]) -> str:
    """Replace each %NAME% with values[NAME] (values are used as they are)."""
    def lookup(match):
        name = match.group(1)
        if name not in values:
            raise KeyError(name)
        return values[name]
    return REF.sub(lookup, template)


def _resolve(root, values, done):
    """Fill done[root] with the fully expanded value of root, without recursion."""
    visiting = set()
    stack = [root]
    while stack:
        name = stack[-1]
        if name in done:
            stack.pop()
            continue
        if name not in values:
            raise KeyError(name)
        pending = [ref for ref in REF.findall(values[name]) if ref not in done]
        if not pending:
            done[name] = expand(values[name], done)
            visiting.discard(name)
            stack.pop()
            continue
        visiting.add(name)
        for ref in pending:
            if ref in visiting:
                raise ValueError(f"cycle through {ref}")
            stack.append(ref)


def expand_nested(template: str, values: dict[str, str]) -> str:
    """Like expand, but values may contain %NAME% references too."""
    done: dict[str, str] = {}
    for name in REF.findall(template):
        _resolve(name, values, done)
    return expand(template, done)


class TemplateStore:
    """Definitions that change over time; expanded values are cached until they go stale."""

    def __init__(self):
        self.values: dict[str, str] = {}
        self.users: dict[str, set[str]] = {}   # name -> names whose value mentions it
        self.cache: dict[str, str] = {}

    def _reaches(self, refs, target):
        seen, stack = set(), list(refs)
        while stack:
            name = stack.pop()
            if name == target:
                return True
            if name in seen or name not in self.values:
                continue
            seen.add(name)
            stack.extend(REF.findall(self.values[name]))
        return False

    def define(self, name: str, value: str) -> None:
        if not re.fullmatch(r"[A-Za-z0-9_]+", name):
            raise ValueError(f"bad name {name!r}")
        refs = set(REF.findall(value))
        if self._reaches(refs, name):
            raise ValueError(f"defining {name} would make a cycle")
        for ref in REF.findall(self.values.get(name, "")):
            self.users[ref].discard(name)
        for ref in refs:
            self.users.setdefault(ref, set()).add(name)
        self.values[name] = value
        stale = [name]                          # this name and everything that uses it
        while stale:
            current = stale.pop()
            if current in self.cache or current == name:
                self.cache.pop(current, None)
                stale.extend(self.users.get(current, ()))

    def render(self, template: str) -> str:
        for ref in REF.findall(template):
            _resolve(ref, self.values, self.cache)
        return expand(template, self.cache)
'''

TEMPLATE_BRUTE = '''
import re as _re

def _naive(template, values, depth=0):
    if depth > 50:
        raise ValueError("cycle")
    def lookup(m):
        if m.group(1) not in values:
            raise KeyError(m.group(1))
        return _naive(values[m.group(1)], values, depth + 1)
    return _re.sub(r"%([A-Za-z0-9_]+)%", lookup, template)

def _outcome(fn, *args):
    try:
        return fn(*args)
    except KeyError:
        return "KeyError"
    except ValueError:
        return "ValueError"

def _has_cycle(values, start):
    """Can start reach itself through the references (missing names are dead ends)?"""
    seen, stack = set(), _re.findall(r"%([A-Za-z0-9_]+)%", values.get(start, ""))
    while stack:
        name = stack.pop()
        if name == start:
            return True
        if name not in seen and name in values:
            seen.add(name)
            stack.extend(_re.findall(r"%([A-Za-z0-9_]+)%", values[name]))
    return False

def _random_values(rng, names):
    out = {}
    for name in names:
        if rng.random() < 0.85:
            out[name] = "".join(rng.choice(["x", "-", "%", f"%{rng.choice(names)}%"]) for _ in range(rng.randint(0, 3)))
    return out
'''

TEMPLATE = {
    "id": "g-template-expand",
    "title": "Expanding Config Templates",
    "difficulty": "Medium",
    "category": "Google L4",
    "tags": ["strings", "graphs", "DFS", "cycle detection", "caching"],
    "entry": "expand",
    "mode": "script",
    "target_minutes": 45,
    "timeout": 30,
    "description": """
*Reported in Google rounds: replace `%KEY%` placeholders, then allow values that reference other
keys, detect cycles, and keep a store of definitions.*

A deploy tool fills in config templates. A reference is `%NAME%`, where `NAME` is one or more
letters, digits or underscores. References are found left to right without overlapping (what
`re.sub(r"%([A-Za-z0-9_]+)%", ...)` does); any other `%` is kept as it is.

```python
def expand(template: str, values: dict[str, str]) -> str: ...

expand("Hi %USER%, 100% done", {"USER": "ada"})   # "Hi ada, 100% done"
expand("%A%B%", {"A": "1", "B": "2"})             # "1B%": %A% is used, then "B%" is plain text
```

Replace every reference with its value. A name with no value raises `KeyError`. Values are
plain text in this part: a `%` inside a value isn't expanded again.
""",
    "parts": [
        {
            "title": "Fill in the template",
            "description": """
```python
def expand(template: str, values: dict[str, str]) -> str: ...
```
""",
        },
        {
            "title": "Values that use other values",
            "description": """
```python
def expand_nested(template: str, values: dict[str, str]) -> str: ...

values = {"USER": "admin", "HOME": "/%USER%/home"}
expand_nested("I am %USER% My home is %HOME%", values)
# "I am admin My home is /admin/home"

expand_nested("%A%", {"A": "%B%", "B": "%A%"})   # ValueError: a cycle
```

Values may now contain references, expanded the same way, to any depth. A cycle among the
names the template needs raises `ValueError` (a cycle elsewhere in `values` doesn't matter); a
missing name raises `KeyError`. Chains may be 5,000 names deep. Each name is expanded once,
however often it's used.
""",
        },
        {
            "title": "A store of definitions",
            "description": """
```python
class TemplateStore:
    def define(self, name: str, value: str) -> None: ...
    def render(self, template: str) -> str: ...

store = TemplateStore()
store.define("HOME", "/%USER%/home")   # USER isn't defined yet: allowed
store.define("USER", "admin")
store.render("%HOME%")                 # "/admin/home"
store.define("USER", "ada")
store.render("%HOME%")                 # "/ada/home"
store.define("USER", "%HOME%")         # ValueError: a cycle; nothing changes
```

`define` adds or replaces a definition; it raises `ValueError` for a name that isn't letters,
digits or underscores, or if the new value would create a cycle (the store is left unchanged).
References to undefined names are allowed until `render`, which raises `KeyError` for them.
`render` is called far more often than `define`: cache expanded values, and when a definition
changes, drop exactly the cached values that depend on it.
""",
        },
    ],
    "discussion": [
        "How would you support a literal `%` next to a name, such as `100%USER%`, without it being read as a reference?",
        "In part 3, what is the cost of a `define` that changes a name used by thousands of others?",
        "Values can be huge after expansion (each level doubling the text). How would you return only the length, or stream the result?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `re.compile(r"%([A-Za-z0-9_]+)%")` once; `pattern.sub(func, text)` calls `func(match)` for
  each reference and uses what it returns; `match.group(1)` is the name.
- `pattern.findall(text)` lists the names referenced, in order.
- A list used as a stack (`append`, `pop`, `stack[-1]`) replaces recursion when chains are
  deeper than Python's limit of about 1,000 calls.
- `dict.setdefault(key, set()).add(x)` builds a reverse index.
""",
    "starter": '''def expand(template: str, values: dict[str, str]) -> str:
    pass
''',
    "solution": TEMPLATE_SOLUTION,
    "editorial": [
        """
**Idea:** one regular-expression substitution with a function: for each `%NAME%` match, look
the name up. The regex scan gives the left-to-right, non-overlapping rule for free, and leaves
stray `%` characters alone.

**Steps:** compile `%([A-Za-z0-9_]+)%`. `sub` with a function that returns `values[name]` or
raises `KeyError`.

**Complexity:** O(length of the template + length of the output).

**Pitfalls:** `str.replace` per key (a value containing `%OTHER%` would then be expanded,
and the order of keys matters); splitting on `%` (breaks on a stray `%`); `values.get(name, "")`
(hides a missing name).
""",
        """
**Idea:** the names form a graph: an edge from each name to the names its value references.
Expanding a name is a post-order DFS: expand everything it references, then substitute. A
reference to a name that is still being expanded (on the current path) is a cycle. Memoize each
expanded name so shared names are done once. Use an explicit stack: chains of 5,000 names are
deeper than Python's recursion limit.

**Steps:** `done = {}`, `visiting = set()`. Stack of names: look at the top; if it's done, pop
it; if all its references are done, substitute and pop; otherwise mark it visiting and push its
pending references, raising `ValueError` if one is already visiting.

**Complexity:** O(total length of the values used + output size).

**Pitfalls:** recursion (`RecursionError` at depth ~1,000); a single `seen` set instead of
"visiting" vs "done" (a name used twice by different parents looks like a cycle); expanding
until nothing changes (loops forever on a cycle, and re-expands shared names).
""",
        """
**Idea:** keep the definitions, a cache of expanded values, and a **reverse index**
`users[name]` of the names whose value references `name`. `render` resolves through the cache.
`define` checks for a cycle first (can the new value reach `name`?), then updates the reverse
index and removes from the cache this name and everything that transitively uses it, stopping
where nothing is cached.

**Steps:** `define`: validate the name; DFS from the new value's references through the current
definitions: reaching `name` → `ValueError`, nothing changed. Swap the name's entries in the
reverse index, store the value, invalidate. `render`: resolve each reference (part 2's stack,
with the cache as `done`), then substitute.

**Complexity:** `render` is O(output) once its names are cached. `define` is O(size of what
it can reach) for the cycle check plus O(cached dependants) for the invalidation.

**Pitfalls:** dropping only the redefined name (`HOME` keeps the old `USER`); changing the store
before the cycle check fails; clearing the whole cache on every `define` (correct, but
`render` then repeats the work the cache was for).
""",
    ],
    "tests": [
        T(1, """
            result = [expand("Hi %USER%, 100% done", {"USER": "ada"}), expand("%A%B%", {"A": "1", "B": "2"}),
                      expand("%A%", {"A": "%B%", "B": "x"}), expand("no refs %% here", {}), expand("", {}),
                      expand("%x_1%%x_1%", {"x_1": "ab"})]
        """, ["Hi ada, 100% done", "1B%", "%B%", "no refs %% here", "", "abab"],
           label="examples; values aren't expanded again; stray % kept"),
        T(1, """
            try:
                expand("%MISSING%", {"OTHER": "1"}); result = "no error"
            except KeyError:
                result = "KeyError"
        """, "KeyError", label="a missing name raises KeyError"),
        TB(1, TEMPLATE_BRUTE, """
            import random
            rng = random.Random(91)
            ok = True
            for _ in range(400):
                values = {n: rng.choice(["v", "%", "w%", ""]) for n in "ABC" if rng.random() < 0.8}
                t = "".join(rng.choice(["%", "A", "B", "C", "x", "%A%", "%C%"]) for _ in range(rng.randint(0, 8)))
                expected = _outcome(lambda: _re.sub(r"%([A-Za-z0-9_]+)%", lambda m: values[m.group(1)], t))
                ok = ok and _outcome(expand, t, values) == expected
            result = ok
        """, True, label="randomized templates with stray % signs"),
        T(2, """
            values = {"USER": "admin", "HOME": "/%USER%/home"}
            out = [expand_nested("I am %USER% My home is %HOME%", values),
                   expand_nested("%A%", {"A": "1", "B": "%B%"})]
            for bad in ({"A": "%B%", "B": "%A%"}, {"A": "%A%"}, {"A": "%B%"}):
                try:
                    expand_nested("%A%", bad); out.append("no error")
                except ValueError:
                    out.append("ValueError")
                except KeyError:
                    out.append("KeyError")
            result = out
        """, ["I am admin My home is /admin/home", "1", "ValueError", "ValueError", "KeyError"],
           label="example; a cycle the template doesn't need is ignored; cycles; missing name"),
        TB(2, TEMPLATE_BRUTE, """
            import random
            rng = random.Random(92)
            ok = True
            names = ["A", "B", "C", "D", "E"]
            for _ in range(600):
                values = _random_values(rng, names)
                t = "".join(rng.choice(["x", "%", "%A%", "%B%", "%E%"]) for _ in range(rng.randint(0, 4)))
                ok = ok and _outcome(expand_nested, t, values) == _outcome(_naive, t, values)
            result = ok
        """, True, label="randomized against expanding by recursion with a depth limit"),
        T(2, """
            n = 5000
            values = {f"N{i}": f"%N{i - 1}%" for i in range(1, n)}
            values["N0"] = "end"
            diamond = {f"D{i}": f"%D{i + 1}%%D{i + 1}%" for i in range(18)}
            diamond["D18"] = "ab"
            result = [expand_nested(f"%N{n - 1}%!", values), len(expand_nested("%D0%", diamond))]
        """, ["end!", 2 ** 19], label="a 5,000-deep chain; shared names expanded once", time_limit_ms=3000),
        T(3, """
            store = TemplateStore()
            store.define("HOME", "/%USER%/home")
            store.define("USER", "admin")
            out = [store.render("%HOME%")]
            store.define("USER", "ada")
            out.append(store.render("%HOME%"))
            for bad in (lambda: store.define("USER", "%HOME%"), lambda: store.define("bad name", "x")):
                try:
                    bad(); out.append("no error")
                except ValueError:
                    out.append("ValueError")
            out.append(store.render("%HOME% and %USER%"))
            try:
                store.render("%NOPE%"); out.append("no error")
            except KeyError:
                out.append("KeyError")
            store.define("HOME", "%USER%%USER%")
            out.append(store.render("%HOME%"))
            result = out
        """, ["/admin/home", "/ada/home", "ValueError", "ValueError", "/ada/home and ada", "KeyError", "adaada"],
           label="example; a rejected cycle leaves the store unchanged"),
        TB(3, TEMPLATE_BRUTE, """
            import random
            rng = random.Random(93)
            ok = True
            names = ["A", "B", "C", "D", "E"]
            for _ in range(150):
                store, values = TemplateStore(), {}
                for _ in range(25):
                    if rng.random() < 0.5:
                        name = rng.choice(names)
                        value = "".join(rng.choice(["x", "%", f"%{rng.choice(names)}%"]) for _ in range(rng.randint(0, 3)))
                        trial = dict(values); trial[name] = value
                        cyclic = _has_cycle(trial, name)
                        got = _outcome(store.define, name, value)
                        ok = ok and ((got == "ValueError") == cyclic)
                        if not cyclic:
                            values = trial
                    else:
                        t = f"%{rng.choice(names)}%-%{rng.choice(names)}%"
                        ok = ok and _outcome(store.render, t) == _outcome(_naive, t, values)
            result = ok
        """, True, label="randomized defines and renders against expanding from scratch"),
        T(3, """
            store = TemplateStore()
            store.define("N0", "x")
            for i in range(1, 3000):
                store.define(f"N{i}", f"y%N{i - 1}%")
            total = sum(len(store.render("%N2999%")) for _ in range(20_000))
            store.define("N1500", "z")
            result = [total, store.render("%N2999%")[-3:], len(store.render("%N2999%")), store.render("%N1499%")[-2:]]
        """, [60_000_000, "yyz", 1500, "yx"], label="20,000 renders of a 3,000-deep chain; one change in the middle",
           time_limit_ms=5000),
    ],
}


# ============================================================ URL router (trie)
ROUTER_SOLUTION = '''import re

NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")


def _segments(path: str) -> list[str]:
    return [part for part in path.split("/") if part]


class _Node:
    def __init__(self):
        self.literal: dict[str, "_Node"] = {}
        self.param: "_Node | None" = None
        self.handler = None                    # set when a route ends here
        self.names: list[str] = []             # placeholder names of that route, in order
        self.wildcard = None                   # (handler, names) of a route ending in "*"


class Router:
    def __init__(self):
        self.root = _Node()

    def add_route(self, pattern: str, handler: str) -> None:
        node, names = self.root, []
        parts = _segments(pattern)
        for i, part in enumerate(parts):
            if part == "*":
                if i != len(parts) - 1:
                    raise ValueError("* must be the last segment")
                node.wildcard = (handler, names)
                return
            if part.startswith("{") and part.endswith("}"):
                name = part[1:-1]
                if not NAME.fullmatch(name) or name in names:
                    raise ValueError(f"bad placeholder {part}")
                names.append(name)
                node.param = node.param or _Node()
                node = node.param
            elif "{" in part or "}" in part or "*" in part:
                raise ValueError(f"bad segment {part}")
            else:
                node = node.literal.setdefault(part, _Node())
        node.handler, node.names = handler, names

    def _find(self, node, parts, i, captured):
        """(handler, names, captured values) of the best route, or None. Backtracks."""
        if i == len(parts):
            if node.handler is not None:
                return node.handler, node.names, captured
            return None
        part = parts[i]
        if part in node.literal:
            found = self._find(node.literal[part], parts, i + 1, captured)
            if found:
                return found
        if node.param is not None:
            found = self._find(node.param, parts, i + 1, captured + [part])
            if found:
                return found
        if node.wildcard is not None:
            handler, names = node.wildcard
            return handler, names + ["*"], captured + ["/".join(parts[i:])]
        return None

    def get_handler(self, path: str) -> str | None:
        found = self._find(self.root, _segments(path), 0, [])
        return found[0] if found else None

    def match(self, path: str) -> tuple[str, dict[str, str]] | None:
        found = self._find(self.root, _segments(path), 0, [])
        if not found:
            return None
        handler, names, values = found
        return handler, dict(zip(names, values))
'''

ROUTER_BRUTE = '''
def _brute(routes, path):
    """Try every route; the best has the smallest rank per segment (literal 0, {x} 1, * 2)."""
    parts = [p for p in path.split("/") if p]
    best = None
    for pattern, handler in routes.items():
        segs = [p for p in pattern.split("/") if p]
        ranks, params = [], {}
        for i, seg in enumerate(segs):
            if seg == "*":
                if i >= len(parts):
                    break
                ranks.append(2); params["*"] = "/".join(parts[i:]); i = len(parts)
                break
            if i >= len(parts):
                break
            if seg.startswith("{"):
                ranks.append(1); params[seg[1:-1]] = parts[i]
            elif seg == parts[i]:
                ranks.append(0)
            else:
                break
        else:
            if len(segs) != len(parts):
                continue
        if len(ranks) != len(segs) or (segs and segs[-1] != "*" and len(segs) != len(parts)):
            continue
        if best is None or ranks < best[0]:
            best = (ranks, handler, params)
    return None if best is None else (best[1], best[2])

def _shape(pattern):
    return tuple("{}" if s.startswith("{") else s for s in pattern.split("/") if s)
'''

ROUTER = {
    "id": "g-url-router",
    "title": "Routing Requests to Handlers",
    "difficulty": "Medium",
    "category": "Google L4",
    "tags": ["trie", "backtracking", "strings", "design"],
    "entry": "Router",
    "mode": "script",
    "target_minutes": 45,
    "timeout": 30,
    "description": """
*Reported in Google rounds: register URL patterns with `{param}` placeholders and find the
handler for a path, with a trie. Similar to LeetCode 1166 ("Design File System") with
placeholders added.*

```python
class Router:
    def add_route(self, pattern: str, handler: str) -> None: ...
    def get_handler(self, path: str) -> str | None: ...

r = Router()
r.add_route("/users/{id}", "show_user")
r.add_route("/users/me", "show_me")
r.add_route("/users/{id}/posts", "user_posts")
r.get_handler("/users/42")         # "show_user"
r.get_handler("/users/me")         # "show_me": a literal beats a placeholder
r.get_handler("/users/me/posts")   # "user_posts": "me" has no /posts, so {id} is tried
r.get_handler("/users")            # None
```

Paths and patterns are split on `/`, ignoring empty pieces (`"/a//b/"` is `a`, `b`; `"/"` is
no segments). A segment `{name}` (a name of letters, digits and `_`, not starting with a digit)
matches **exactly one** segment; any other segment matches only itself.

**Precedence:** compare segments left to right; at the first place where routes differ, a
literal beats a placeholder. If the preferred branch can't match the rest of the path, try the
next one. Adding a pattern with the same shape as an existing one (placeholder names don't
matter) replaces it. A bad placeholder (`{}`, `{1x}`, a repeated name, or `{` / `}` elsewhere in
a segment) raises `ValueError`. Up to 100,000 routes and 100,000 lookups.
""",
    "parts": [
        {
            "title": "Find the handler",
            "description": """
```python
class Router:
    def add_route(self, pattern: str, handler: str) -> None: ...
    def get_handler(self, path: str) -> str | None: ...
```
""",
        },
        {
            "title": "Capture the parameters",
            "description": """
```python
    def match(self, path: str) -> tuple[str, dict[str, str]] | None: ...

r.match("/users/42/posts")   # ("user_posts", {"id": "42"})
r.match("/users/me")         # ("show_me", {})
r.add_route("/users/{uid}", "profile")   # same shape as /users/{id}: replaces it
r.match("/users/7")          # ("profile", {"uid": "7"})
```

Return the handler with the placeholder values, by name, or `None` when nothing matches.
""",
        },
        {
            "title": "Catch-all routes",
            "description": """
```python
r.add_route("/static/*", "files")
r.add_route("/static/{name}", "one_file")
r.match("/static/app.js")        # ("one_file", {"name": "app.js"})
r.match("/static/css/app.css")   # ("files", {"*": "css/app.css"})
r.match("/static")               # None: * needs at least one segment
```

A final segment `*` matches **one or more** remaining segments, captured as `"*"` (joined
with `/`). It ranks below a literal and a placeholder at its position. `*` anywhere but the end,
or inside a segment, raises `ValueError`.
""",
        },
    ],
    "discussion": [
        "How bad can backtracking get, and how would you bound it?",
        "Two routes `/a/{x}` and `/{y}/b` both match `/a/b`. Is left-to-right precedence the rule you'd ship, or something else?",
        "How would you add HTTP methods (GET, POST) and return 405 instead of 404 when the path exists but the method doesn't?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `[p for p in path.split("/") if p]` drops the empty pieces from leading, trailing or double
  slashes.
- A trie node can hold `literal: dict[str, Node]` plus one `param` child: placeholder names
  don't change the shape.
- `dict.setdefault(key, Node())` walks or creates a child in one step.
- `dict(zip(names, values))` pairs placeholder names with captured segments.
""",
    "starter": '''class Router:
    def __init__(self):
        pass

    def add_route(self, pattern: str, handler: str) -> None:
        pass

    def get_handler(self, path: str) -> str | None:
        pass
''',
    "solution": ROUTER_SOLUTION,
    "editorial": [
        """
**Idea:** a trie keyed by segment. Each node has a dict of literal children and at most one
placeholder child (all `{name}`s at a position share it, since names don't change which paths
match). Lookup is a DFS: at each segment try the literal child first, then the placeholder
child, and backtrack when a branch dead-ends.

**Steps:** `add_route`: split, validate, walk or create children, store the handler at the last
node (replacing any old one). `get_handler`: recursive `_find(node, parts, i)`; at the end of
the path, return the node's handler if one is stored.

**Complexity:** `add_route` O(segments). A lookup is O(segments) without backtracking; in the
worst case it explores several branches (see the discussion).

**Pitfalls:** no backtracking (`/users/me/posts` returns `None`); matching a placeholder
against zero segments; `path.split("/")` without dropping empty strings; a node that has
children treated as a match (only nodes with a stored handler match).

""",
        """
**Idea:** collect placeholder values on the way down and pair them with the names of the route
that matched. Store the names with the route's last node, because a node is shared by
`/users/{id}` and `/users/{uid}`, and the most recent route decides the names.

**Steps:** `_find` carries a list of captured segments (extended when it takes a placeholder
branch). On success return the handler, the route's names, and the captured values; `match`
zips them into a dict.

**Complexity:** as part 1.

**Pitfalls:** storing names on the placeholder node itself (two routes through the same node
with different names overwrite each other); a dict of captures mutated in place while
backtracking (a dead branch leaves stale values).
""",
        """
**Idea:** a wildcard is a third kind of child, tried last: it matches whatever is left, as long
as at least one segment is left. Store it on the node where `*` appears, with its handler and
names.

**Steps:** `add_route`: if a segment is `*` and it is the last one, set `node.wildcard =
(handler, names)`. `_find`: after the literal and placeholder branches fail, and if `i <
len(parts)`, use the wildcard, capturing `"/".join(parts[i:])`.

**Complexity:** as part 1.

**Pitfalls:** letting `*` match zero segments (`/static` would hit `files`); trying the wildcard
before the placeholder; allowing `*` mid-pattern.
""",
    ],
    "tests": [
        T(1, """
            r = Router()
            r.add_route("/users/{id}", "show_user")
            r.add_route("/users/me", "show_me")
            r.add_route("/users/{id}/posts", "user_posts")
            result = [r.get_handler("/users/42"), r.get_handler("/users/me"), r.get_handler("/users/me/posts"),
                      r.get_handler("/users"), r.get_handler("//users///42/"), r.get_handler("/")]
        """, ["show_user", "show_me", "user_posts", None, "show_user", None],
           label="examples; extra slashes ignored"),
        T(1, """
            r = Router()
            r.add_route("/", "home")
            r.add_route("/a/{x}", "first")
            r.add_route("/{y}/b", "second")
            r.add_route("/a/{x}", "replaced")
            out = [r.get_handler("/"), r.get_handler("/a/b"), r.get_handler("/c/b")]
            for bad in ("/a/{}", "/a/{1x}", "/a/{x}/{x}", "/a/x{y}", "/a/{x"):
                try:
                    r.add_route(bad, "h"); out.append("no error")
                except ValueError:
                    out.append("ValueError")
            result = out
        """, ["home", "replaced", "second"] + ["ValueError"] * 5,
           label="root route; left-to-right precedence; same shape replaces; bad placeholders"),
        TB(1, ROUTER_BRUTE, """
            import random
            rng = random.Random(101)
            ok = True
            for _ in range(300):
                r, routes = Router(), {}
                for k in range(rng.randint(0, 8)):
                    segs = [rng.choice(["a", "b", "{p}", "{q}"]) for _ in range(rng.randint(0, 3))]
                    if segs.count("{p}") > 1 or segs.count("{q}") > 1:
                        continue
                    pattern = "/" + "/".join(segs)
                    routes = {p: h for p, h in routes.items() if _shape(p) != _shape(pattern)}
                    routes[pattern] = f"h{k}"
                    r.add_route(pattern, f"h{k}")
                for _ in range(10):
                    path = "/" + "/".join(rng.choice("abc") for _ in range(rng.randint(0, 3)))
                    want = _brute(routes, path)
                    ok = ok and r.get_handler(path) == (want[0] if want else None)
            result = ok
        """, True, label="randomized against trying every route"),
        T(1, """
            r = Router()
            for i in range(100_000):
                r.add_route(f"/api/v{i % 10}/items/{{id}}/r{i}", f"h{i}")
            result = [r.get_handler(f"/api/v{i % 10}/items/{i * 3}/r{i}") for i in range(0, 100_000, 7)].count(None)
        """, 0, label="100,000 routes and lookups", time_limit_ms=5000),
        T(2, """
            r = Router()
            r.add_route("/users/{id}", "show_user")
            r.add_route("/users/me", "show_me")
            r.add_route("/users/{id}/posts", "user_posts")
            out = [r.match("/users/42/posts"), r.match("/users/me")]
            r.add_route("/users/{uid}", "profile")
            out += [r.match("/users/7"), r.match("/users/7/posts"), r.match("/nope")]
            r.add_route("/{a}/{b}", "pair")
            out.append(r.match("/x/y"))
            result = out
        """, [["user_posts", {"id": "42"}], ["show_me", {}], ["profile", {"uid": "7"}], ["user_posts", {"id": "7"}],
              None, ["pair", {"a": "x", "b": "y"}]], label="examples; renamed placeholders; several captures"),
        T(2, """
            r = Router()
            r.add_route("/{a}/x/y", "deep")
            r.add_route("/{b}/x", "short")
            r.add_route("/m/{c}/z", "other")
            result = [r.match("/m/x/y"), r.match("/m/x"), r.match("/m/q/z")]
        """, [["deep", {"a": "m"}], ["short", {"b": "m"}], ["other", {"c": "q"}]],
           label="captures from a dead branch are dropped when backtracking"),
        TB(2, ROUTER_BRUTE, """
            import random
            rng = random.Random(102)
            ok = True
            for _ in range(300):
                r, routes = Router(), {}
                for k in range(rng.randint(0, 8)):
                    segs = [rng.choice(["a", "b", "{p}", "{q}", "{s}"]) for _ in range(rng.randint(0, 3))]
                    if len(set(s for s in segs if s.startswith("{"))) != sum(s.startswith("{") for s in segs):
                        continue
                    pattern = "/" + "/".join(segs)
                    routes = {p: h for p, h in routes.items() if _shape(p) != _shape(pattern)}
                    routes[pattern] = f"h{k}"
                    r.add_route(pattern, f"h{k}")
                for _ in range(10):
                    path = "/" + "/".join(rng.choice("abc") for _ in range(rng.randint(0, 3)))
                    want = _brute(routes, path)
                    got = r.match(path)
                    ok = ok and (got if got is None else (got[0], got[1])) == want
            result = ok
        """, True, label="randomized handlers and captures against trying every route"),
        T(3, """
            r = Router()
            r.add_route("/static/*", "files")
            r.add_route("/static/{name}", "one_file")
            out = [r.match("/static/app.js"), r.match("/static/css/app.css"), r.match("/static")]
            r.add_route("/*", "fallback")
            out += [r.match("/static"), r.match("/"), r.match("/a/b/c")]
            for bad in ("/a/*/b", "/a/b*"):
                try:
                    r.add_route(bad, "h"); out.append("no error")
                except ValueError:
                    out.append("ValueError")
            result = out
        """, [["one_file", {"name": "app.js"}], ["files", {"*": "css/app.css"}], None, ["fallback", {"*": "static"}],
              None, ["fallback", {"*": "a/b/c"}], "ValueError", "ValueError"],
           label="examples; * needs a segment; * only at the end"),
        TB(3, ROUTER_BRUTE, """
            import random
            rng = random.Random(103)
            ok = True
            for _ in range(300):
                r, routes = Router(), {}
                for k in range(rng.randint(0, 9)):
                    segs = [rng.choice(["a", "b", "{p}"]) for _ in range(rng.randint(0, 2))]
                    if segs.count("{p}") > 1:
                        continue
                    if rng.random() < 0.4:
                        segs.append("*")
                    pattern = "/" + "/".join(segs)
                    routes = {p: h for p, h in routes.items() if _shape(p) != _shape(pattern)}
                    routes[pattern] = f"h{k}"
                    r.add_route(pattern, f"h{k}")
                for _ in range(10):
                    path = "/" + "/".join(rng.choice("abc") for _ in range(rng.randint(0, 4)))
                    want = _brute(routes, path)
                    got = r.match(path)
                    ok = ok and (got if got is None else (got[0], got[1])) == want
            result = ok
        """, True, label="randomized with catch-all routes against trying every route"),
    ],
}
PROBLEMS = [LR, ONCALL, FLEET, JOBS, RANGES, TEMPLATE, ROUTER]
