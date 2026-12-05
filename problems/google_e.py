"""Google L4 style rounds (set E): from recent candidate reports.

Rate-limited logging, nesting (Russian-doll) chains, a two-budget knapsack and brace
expansion: each one a 45-minute round whose follow-ups unlock as parts. Tests are snippets
(mode "script") that store their answer in `result`; later parts keep the earlier tests.
Several tests compare against a brute force written inside the test itself.
"""
import textwrap

from problems.multipart import T


def TB(part, helpers, code, expected, **extra):
    """A test whose snippet starts with shared helper code (a brute force) at column 0."""
    return T(part, helpers + textwrap.dedent(code), expected, **extra)


# ============================================================ message gate (logger rate limiter)
GATE_SOLUTION = '''from collections import deque


class MessageGate:
    """Decides whether a log line prints: at most `burst` copies of a message per `window` seconds.

    Memory holds only prints from the last `window` seconds: one global queue of
    (time, message) in print order, and per message a queue of its recent print times.
    """

    def __init__(self, window: int = 10, burst: int = 1) -> None:
        if window < 1 or burst < 1:
            raise ValueError("window and burst must be at least 1")
        self.window, self.burst = window, burst
        self._recent: dict[str, deque[int]] = {}   # message -> its print times in the window
        self._prints: deque[tuple[int, str]] = deque()  # every print in the window, oldest first
        self._last = None

    def _expire(self, now: int) -> None:
        while self._prints and self._prints[0][0] <= now - self.window:
            _, message = self._prints.popleft()
            times = self._recent[message]
            times.popleft()
            if not times:
                del self._recent[message]

    def should_print(self, timestamp: int, message: str) -> bool:
        if self._last is not None and timestamp < self._last:
            raise ValueError("timestamps must not decrease")
        self._last = timestamp
        self._expire(timestamp)
        times = self._recent.get(message)
        if times is not None and len(times) >= self.burst:
            return False
        if times is None:
            times = self._recent[message] = deque()
        times.append(timestamp)
        self._prints.append((timestamp, message))
        return True

    def tracked(self) -> int:
        """How many messages are currently remembered."""
        return len(self._recent)
'''

GATE_BRUTE = '''
class _Brute:
    def __init__(self, window=10, burst=1):
        self.window, self.burst, self.prints = window, burst, []
    def should_print(self, t, m):
        if sum(1 for pt, pm in self.prints if pm == m and pt > t - self.window) >= self.burst:
            return False
        self.prints.append((t, m))
        return True
'''

GATE = {
    "id": "g-message-gate",
    "title": "Rate-Limited Log Printer",
    "difficulty": "Easy",
    "category": "Google L4",
    "tags": ["design", "hash map", "queue", "sliding window", "memory"],
    "entry": "MessageGate",
    "mode": "script",
    "target_minutes": 45,
    "timeout": 25,
    "description": """
A fleet of services writes to one shared log stream, and a flapping service can print the same
line thousands of times a second ("disk almost full" from 400 machines). The log printer should
drop repeats: **a message is printed only if the same message hasn't been printed in the last
10 seconds**.

Build `MessageGate()` with `should_print(timestamp, message) -> bool`. It returns `True` (and
records the print) if the message may be printed now, else `False`.

- `timestamp` is an integer number of seconds. Calls arrive in **non-decreasing** timestamp
  order; a smaller timestamp than the previous call raises `ValueError`.
- A message printed at time `t` is suppressed until `t + 10`: at `t + 10` it prints again.
- Suppressed messages don't count as prints (they don't extend the quiet period).

```python
gate = MessageGate()
gate.should_print(1, "foo")    # True
gate.should_print(2, "bar")    # True
gate.should_print(3, "foo")    # False (printed at 1)
gate.should_print(8, "bar")    # False (printed at 2)
gate.should_print(10, "foo")   # False (1 + 10 = 11 > 10)
gate.should_print(11, "foo")   # True
```
""",
    "parts": [
        {
            "title": "Print or suppress",
            "description": """
```python
class MessageGate:
    def __init__(self, window: int = 10) -> None: ...
    def should_print(self, timestamp: int, message: str) -> bool: ...
```

`window` is the quiet period in seconds (default 10). `window < 1` raises `ValueError`.
`should_print` must be O(1) on average. Memory doesn't matter yet.
""",
        },
        {
            "title": "Bounded memory",
            "description": """
The printer runs for months and sees billions of **distinct** messages (they contain request
ids and timestamps). A dict that remembers every message ever printed grows without bound and
eventually takes the process down.

Change the internals so memory is proportional to the number of messages printed in the **last
`window` seconds**, not all time. Add:

```python
def tracked(self) -> int: ...   # how many messages are remembered right now
```

After a call at time `t`, `tracked()` must count only messages printed after `t - window`
(anything older can never suppress a future call, since timestamps don't decrease).
`should_print` must stay O(1) amortized: scanning the whole dict on every call is too slow.
""",
        },
        {
            "title": "Allow bursts",
            "description": """
Operators want to see a little more: allow up to `burst` copies of a message in **any**
`window`-second period.

```python
def __init__(self, window: int = 10, burst: int = 1) -> None: ...
```

A message may print at time `t` if fewer than `burst` copies of it were printed at times in
`(t - window, t]`. `burst < 1` raises `ValueError`. With `burst = 1` the behaviour is exactly
parts 1 and 2. Memory stays proportional to prints in the window, and `tracked()` still counts
distinct messages remembered.

```python
gate = MessageGate(window=10, burst=2)
[gate.should_print(t, "x") for t in (0, 1, 2, 10, 11, 12)]
# [True, True, False, True, True, False]
```
""",
        },
    ],
    "discussion": [
        "Two threads call `should_print` at once. What can go wrong, and what's the smallest lock that fixes it?",
        "Timestamps can arrive up to 2 seconds out of order (several producers). What changes?",
        "Fixed-window counters vs your sliding log: memory, accuracy at window edges, and which you'd ship.",
        "The printer is now 50 processes on different machines. How do they agree on what was printed recently?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `HashMap<String, Integer>` → `dict`; `map.getOrDefault(k, d)` → `d.get(k, default)`.
- `ArrayDeque` → `collections.deque`: `append` at the right, `popleft()` from the left, both O(1).
- `del d[key]` removes an entry; `d.pop(key, None)` removes it if present.
- `deque[0]` peeks at the oldest entry without removing it.
""",
    "starter": '''class MessageGate:
    def __init__(self, window: int = 10) -> None:
        pass

    def should_print(self, timestamp: int, message: str) -> bool:
        pass
''',
    "solution": GATE_SOLUTION,
    "editorial": [
        """
**Idea:** remember when each message last printed. A dict from message to that time answers
"printed in the last `window` seconds?" in O(1): print when the message is new or
`timestamp - last >= window`.

**Steps:** validate `window`; keep `last_print = {}` and the previous timestamp. In
`should_print`, raise `ValueError` on a decreasing timestamp; if the message is missing or old
enough, store `last_print[message] = timestamp` and return `True`; otherwise return `False`
**without** updating the time.

**Complexity:** O(1) per call; O(distinct messages ever printed) memory.

**Pitfalls:** updating the time on a suppressed call (a message repeated every second would
then never print again); `>` instead of `>=` (at exactly `t + 10` it prints); forgetting the
non-decreasing check.
""",
        """
**Idea:** an entry can be forgotten once it's older than the window, because timestamps only
go forward. Keep prints in a **queue in time order**; on every call, pop entries older than
`now - window` from the front and delete them from the dict. Each print is pushed once and
popped once, so this is O(1) amortized.

**Steps:** `prints` is a `deque` of `(time, message)`. In `should_print`, first expire: while
`prints[0][0] <= timestamp - window`, pop it and delete that message from the dict. Then decide
as in part 1, appending to the queue when you print. `tracked()` returns `len(dict)`.

**Complexity:** O(1) amortized per call; memory O(prints in the last window).

**Pitfalls:** scanning the whole dict to clean up (O(n) per call); cleaning up only "every
1,000 calls" (memory still spikes, and `tracked()` is wrong in between); deleting a message from
the dict when a **newer** print of it is still in the window (can't happen with `burst = 1`,
but it will in part 3).
""",
        """
**Idea:** with a burst, each message needs its **own** queue of recent print times: it may print
when that queue holds fewer than `burst` times inside the window. The global queue still drives
expiry: because it's in time order, the entry it pops is always the oldest time in that
message's queue, so pop that too, and drop the message when its queue empties.

**Steps:** `recent[message]` is a `deque` of print times. Expire from the global queue as in
part 2, popping the matching per-message time. Then: if `len(recent[message]) >= burst`, return
`False`; otherwise append the time to both queues and return `True`.

**Complexity:** O(1) amortized per call; memory O(prints in the window).

**Pitfalls:** checking only the most recent print (that's `burst = 1` logic); counting suppressed
calls; keeping empty deques around (`tracked()` must drop them); per-message expiry done only for
the message being asked about, which leaves other messages' stale entries in memory.
""",
    ],
    "tests": [
        T(1, """
            gate = MessageGate()
            result = [gate.should_print(t, m) for t, m in
                      [(1, "foo"), (2, "bar"), (3, "foo"), (8, "bar"), (10, "foo"), (11, "foo")]]
        """, [True, True, False, False, False, True], label="example from the statement"),
        T(1, """
            gate = MessageGate()
            result = [gate.should_print(t, "ping") for t in range(0, 31)]
        """, [t % 10 == 0 for t in range(31)], label="suppressed calls don't extend the quiet period"),
        T(1, """
            gate = MessageGate(window=3)
            out = [gate.should_print(5, "a"), gate.should_print(5, "a"), gate.should_print(5, "b"),
                   gate.should_print(8, "a"), gate.should_print(8, "a")]
            errors = []
            for call in (lambda: gate.should_print(7, "c"), lambda: MessageGate(window=0)):
                try:
                    call()
                    errors.append("no error")
                except ValueError:
                    errors.append("ValueError")
            result = out + errors
        """, [True, False, True, True, False, "ValueError", "ValueError"],
          label="same second, custom window, decreasing time and bad window"),
        TB(1, GATE_BRUTE, """
            import random
            rng = random.Random(4)
            mismatches = 0
            for trial in range(60):
                window = rng.randint(1, 6)
                gate, brute, t = MessageGate(window=window), _Brute(window), 0
                for _ in range(120):
                    t += rng.choice([0, 0, 1, 1, 2, 5])
                    m = rng.choice("abc")
                    mismatches += gate.should_print(t, m) != brute.should_print(t, m)
            result = mismatches
        """, 0, label="randomized against a brute force"),
        T(1, """
            gate = MessageGate()
            printed = sum(gate.should_print(t // 4, f"msg-{t % 20}") for t in range(200_000))
            result = printed
        """, 100000, label="200,000 calls", time_limit_ms=2000),
        T(2, """
            gate = MessageGate()
            sizes = []
            for t in range(100):
                gate.should_print(t, f"request-{t}")
                sizes.append(gate.tracked())
            result = [sizes[0], sizes[5], sizes[9], sizes[10], sizes[99]]
        """, [1, 6, 10, 10, 10], label="tracked() counts only the last window"),
        T(2, """
            gate = MessageGate(window=5)
            gate.should_print(0, "a")
            gate.should_print(1, "b")
            gate.should_print(4, "a")
            before = gate.tracked()
            gate.should_print(5, "c")
            after_a = gate.tracked()
            gate.should_print(100, "d")
            result = [before, after_a, gate.tracked()]
        """, [2, 2, 1], label="expiry happens on any call, even for other messages"),
        T(2, """
            import tracemalloc
            tracemalloc.start()
            gate = MessageGate()
            for t in range(300_000):
                gate.should_print(t // 3, f"order {t} failed: card declined")
            _, peak = tracemalloc.get_traced_memory()
            tracemalloc.stop()
            result = [peak < 1_000_000, gate.tracked()]
        """, [True, 30], label="300,000 distinct messages: memory stays under 1 MB", time_limit_ms=4000),
        T(3, """
            gate = MessageGate(window=10, burst=2)
            result = [gate.should_print(t, "x") for t in (0, 1, 2, 10, 11, 12)]
        """, [True, True, False, True, True, False], label="example from part 3"),
        TB(3, GATE_BRUTE, """
            import random
            rng = random.Random(9)
            mismatches, peak_tracked = 0, 0
            for trial in range(60):
                window, burst = rng.randint(1, 6), rng.randint(1, 4)
                gate, brute, t = MessageGate(window, burst), _Brute(window, burst), 0
                for _ in range(150):
                    t += rng.choice([0, 0, 1, 1, 2, 7])
                    m = rng.choice("abcd")
                    mismatches += gate.should_print(t, m) != brute.should_print(t, m)
                    live = {pm for pt, pm in brute.prints if pt > t - window}
                    mismatches += gate.tracked() != len(live)
            result = mismatches
        """, 0, label="randomized against a brute force, tracked() included"),
        T(3, """
            errors = []
            for args in ((10, 0), (0, 3)):
                try:
                    MessageGate(*args)
                    errors.append("no error")
                except ValueError:
                    errors.append("ValueError")
            gate = MessageGate(window=60, burst=1000)
            printed = sum(gate.should_print(t // 50, "hot") for t in range(200_000))
            result = errors + [printed]
        """, ["ValueError", "ValueError", 67_000], label="bad burst; a large burst stays fast",
          time_limit_ms=3000),
    ],
}


# ============================================================ nesting boxes (Russian dolls)
NEST_SOLUTION = '''from bisect import bisect_left


def longest_nesting(boxes: list[list[int]], rotate: bool = False) -> int:
    """Length of the longest chain of boxes, each fitting strictly inside the next."""
    for box in boxes:
        if len(box) != 2 or any(not isinstance(x, int) or x <= 0 for x in box):
            raise ValueError(f"bad box {box!r}")
    if rotate:
        boxes = [sorted(box) for box in boxes]  # with turning allowed, compare short and long sides
    # Width ascending, and for equal widths height DESCENDING, so two boxes of the same width
    # can never both be picked by the increasing-heights search below.
    order = sorted(boxes, key=lambda box: (box[0], -box[1]))
    tails: list[int] = []  # tails[k]: smallest last height of a chain of length k + 1
    for _, height in order:
        k = bisect_left(tails, height)
        if k == len(tails):
            tails.append(height)
        else:
            tails[k] = height
    return len(tails)
'''

NEST_BRUTE = '''
def _brute(boxes, rotate=False):
    if rotate:
        boxes = [sorted(b) for b in boxes]
    boxes = sorted(boxes)
    best = [1] * len(boxes)
    for i in range(len(boxes)):
        for j in range(i):
            if boxes[j][0] < boxes[i][0] and boxes[j][1] < boxes[i][1]:
                best[i] = max(best[i], best[j] + 1)
    return max(best, default=0)
'''

NEST = {
    "id": "g-nesting-boxes",
    "title": "Nesting Shipping Crates",
    "difficulty": "Hard",
    "category": "Google L4",
    "tags": ["dynamic programming", "LIS", "sorting", "binary search"],
    "entry": "longest_nesting",
    "mode": "script",
    "target_minutes": 45,
    "timeout": 25,
    "description": """
A logistics depot sends empty crates back to suppliers. To save truck space, crates are
**nested**: a crate fits inside another if it is **strictly** smaller in both width and depth.
Crates ride a conveyor in a fixed orientation, so they can't be turned.

Given `boxes` as `[width, depth]` pairs, return the length of the longest chain
`b1 inside b2 inside b3 ...`, which is how deep the tallest stack of nested crates can be.

```python
longest_nesting([[5, 4], [6, 4], [6, 7], [2, 3]])   # 3: [2,3] in [5,4] in [6,7]
longest_nesting([[1, 1], [1, 1], [1, 1]])           # 1: equal crates don't nest
longest_nesting([])                                 # 0
```

Every side is a positive `int`; anything else (a missing side, `0`, a negative or a float)
raises `ValueError`.
""",
    "parts": [
        {
            "title": "Longest chain",
            "description": """
```python
def longest_nesting(boxes: list[list[int]]) -> int: ...
```

Up to 1,000 crates: an O(n²) solution is fine.
""",
        },
        {
            "title": "100,000 crates",
            "description": """
The depot's full inventory has up to **100,000** crates, and O(n²) is 10¹⁰ steps. Bring it to
**O(n log n)**.

Hint, if you want one: after sorting by width, the depths along a chain must strictly increase.
""",
        },
        {
            "title": "Crates can be turned",
            "description": """
A new loading bay lets workers rotate crates by 90° (swap width and depth) before nesting them.

```python
def longest_nesting(boxes: list[list[int]], rotate: bool = False) -> int: ...
```

With `rotate=True`, each crate may be used in either orientation. Without it, the behaviour is
unchanged. Keep it O(n log n).

```python
longest_nesting([[8, 1], [2, 9], [3, 4]])               # 1
longest_nesting([[8, 1], [2, 9], [3, 4]], rotate=True)  # 2: [8,1] turned is [1,8], inside [2,9]
```
""",
        },
    ],
    "discussion": [
        "Explain why sorting equal widths by depth **descending** makes the LIS strict in both dimensions. What breaks with ascending?",
        "Why is it enough, with rotation, to compare the short sides and the long sides? Could a crate ever fit only in its 'unsorted' orientation?",
        "Return the actual chain, not just its length. What do you store during the binary-search LIS?",
        "Crates are 3-D boxes. Does the sort-plus-LIS trick still work? What's the best you can do?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `Arrays.sort(a, (x, y) -> ...)` → `sorted(boxes, key=lambda b: (b[0], -b[1]))`: a tuple key
  sorts by the first item, then the second; negate to sort that part descending.
- `Collections.binarySearch` → `bisect.bisect_left(sorted_list, x)`, the first index whose
  value is `>= x`.
- `int[] dp = new int[n]; Arrays.fill(dp, 1)` → `[1] * n`.
""",
    "starter": '''def longest_nesting(boxes: list[list[int]]) -> int:
    pass
''',
    "solution": NEST_SOLUTION,
    "editorial": [
        """
**Idea:** sort the crates, then it's a longest-increasing-subsequence DP: `best[i]` is the
longest chain that **ends** with crate `i`, which is 1 plus the best chain ending in any crate
that fits inside it.

**Steps:** validate every crate. Sort by `(width, depth)`, so anything that fits inside crate
`i` comes before it. `best = [1] * n`; for each `i`, for each `j < i` with both sides strictly
smaller, `best[i] = max(best[i], best[j] + 1)`. Return `max(best, default=0)`.

**Complexity:** O(n²) time, O(n) space.

**Pitfalls:** `<=` instead of `<` (equal sides don't nest); forgetting that equal widths can't
nest even if the depths increase; `max(best)` on an empty list raises `ValueError`.
""",
        """
**Idea:** sort by width ascending and, **for equal widths, by depth descending**. Then a chain
is exactly a strictly increasing subsequence of the depths: two crates of the same width have
depths in decreasing order, so they can never both be in an increasing subsequence. LIS has
an O(n log n) algorithm: `tails[k]` is the smallest possible last depth of an increasing run of
length `k + 1`; each new depth replaces the first tail `>=` it (`bisect_left`), or extends the
list.

**Steps:** `order = sorted(boxes, key=lambda b: (b[0], -b[1]))`; `tails = []`; for each depth,
`k = bisect_left(tails, depth)`; append if `k == len(tails)`, else `tails[k] = depth`. Return
`len(tails)`.

**Complexity:** O(n log n) time, O(n) space.

**Pitfalls:** sorting depths ascending for equal widths (`[[2, 3], [2, 4], [2, 5]]` would
give 3 instead of 1); `bisect_right` (allows equal depths, which aren't strictly increasing);
thinking `tails` is a real chain (it isn't, only its length is meaningful).
""",
        """
**Idea:** with turning allowed, crate `a` fits inside `b` exactly when a's short side is
less than b's short side and a's long side is less than b's long side. So normalise every crate
to `(short, long)` and run part 2 unchanged.

**Steps:** if `rotate`, replace each crate with `sorted(box)`, then sort-and-LIS as before.

**Complexity:** O(n log n).

**Pitfalls:** adding both orientations of every crate as separate items (the same crate can
then appear twice in one chain); forgetting the default `rotate=False` path must not change.
""",
    ],
    "tests": [
        T(1, """
            result = [longest_nesting([[5, 4], [6, 4], [6, 7], [2, 3]]),
                      longest_nesting([[1, 1], [1, 1], [1, 1]]),
                      longest_nesting([])]
        """, [3, 1, 0], label="examples from the statement"),
        T(1, """
            result = [longest_nesting([[2, 3], [2, 4], [2, 5]]),
                      longest_nesting([[3, 2], [4, 2], [5, 2]]),
                      longest_nesting([[4, 5], [4, 6], [6, 7], [2, 3], [1, 1]])]
        """, [1, 1, 4], label="equal widths or depths never nest"),
        T(1, """
            outcomes = []
            for boxes in ([[1, 2], [3]], [[1, 0]], [[-1, 4]], [[1.5, 2]]):
                try:
                    longest_nesting(boxes)
                    outcomes.append("no error")
                except ValueError:
                    outcomes.append("ValueError")
            result = outcomes
        """, ["ValueError"] * 4, label="invalid crates raise ValueError"),
        TB(1, NEST_BRUTE, """
            import random
            rng = random.Random(12)
            mismatches = 0
            for _ in range(300):
                boxes = [[rng.randint(1, 8), rng.randint(1, 8)] for _ in range(rng.randint(0, 12))]
                mismatches += longest_nesting(boxes) != _brute(boxes)
            result = mismatches
        """, 0, label="randomized against O(n²)"),
        T(2, """
            import random
            rng = random.Random(13)
            n = 100_000
            boxes = [[i, i] for i in range(1, n + 1)]
            rng.shuffle(boxes)
            chain = longest_nesting(boxes)
            boxes = [[i // 2 + 1, n - i] for i in range(n)]
            rng.shuffle(boxes)
            result = [chain, longest_nesting(boxes)]
        """, [100_000, 1], label="100,000 crates", time_limit_ms=2500),
        TB(2, NEST_BRUTE, """
            import random
            rng = random.Random(14)
            boxes = [[rng.randint(1, 300), rng.randint(1, 300)] for _ in range(1500)]
            result = longest_nesting(boxes) == _brute(boxes)
        """, True, label="1,500 random crates against O(n²)"),
        T(3, """
            boxes = [[8, 1], [2, 9], [3, 4]]
            result = [longest_nesting(boxes), longest_nesting(boxes, rotate=True), boxes]
        """, [1, 2, [[8, 1], [2, 9], [3, 4]]], label="example from part 3; input unchanged"),
        TB(3, NEST_BRUTE, """
            import random
            rng = random.Random(15)
            mismatches = 0
            for _ in range(300):
                boxes = [[rng.randint(1, 8), rng.randint(1, 8)] for _ in range(rng.randint(0, 12))]
                mismatches += longest_nesting(boxes, rotate=True) != _brute(boxes, rotate=True)
                mismatches += longest_nesting(boxes, rotate=False) != _brute(boxes)
            result = mismatches
        """, 0, label="randomized with and without rotation"),
        T(3, """
            n = 100_000
            boxes = [[n - i, i + 1] if i % 2 else [i + 1, n - i] for i in range(n)]
            result = [longest_nesting(boxes), longest_nesting(boxes, rotate=True)]
        """, [1, 1], label="100,000 crates, rotation can't help a perfect anti-chain", time_limit_ms=2500),
    ],
}


# ============================================================ two-budget knapsack
PLAN_SOLUTION = '''def _check(jobs: list, cpu: int, mem: int) -> None:
    if cpu < 0 or mem < 0 or any(x < 0 for job in jobs for x in job):
        raise ValueError("budgets and job sizes must be non-negative")


def _layers(jobs: list[tuple[int, int, int]], cpu: int, mem: int) -> list[list[list[int]]]:
    """layers[i][c][m]: best total value using the first i jobs within budgets c and m."""
    best = [[0] * (mem + 1) for _ in range(cpu + 1)]
    layers = [best]
    for need_cpu, need_mem, value in jobs:
        nxt = [row[:] for row in best]
        for c in range(need_cpu, cpu + 1):
            before, row = best[c - need_cpu], nxt[c]
            for m in range(need_mem, mem + 1):
                candidate = before[m - need_mem] + value
                if candidate > row[m]:
                    row[m] = candidate
        best = nxt
        layers.append(best)
    return layers


def max_jobs(jobs: list[tuple[int, int]], cpu: int, mem: int) -> int:
    """The most jobs that fit both budgets (each job at most once)."""
    _check(jobs, cpu, mem)
    return max_value([(c, m, 1) for c, m in jobs], cpu, mem)


def max_value(jobs: list[tuple[int, int, int]], cpu: int, mem: int) -> int:
    """The largest total value of jobs that fit both budgets."""
    _check(jobs, cpu, mem)
    return _layers(jobs, cpu, mem)[-1][cpu][mem]


def best_plan(jobs: list[tuple[int, int, int]], cpu: int, mem: int) -> list[int]:
    """Indices (sorted) of one set of jobs achieving max_value."""
    _check(jobs, cpu, mem)
    layers = _layers(jobs, cpu, mem)
    c, m, chosen = cpu, mem, []
    for i in range(len(jobs) - 1, -1, -1):
        if layers[i + 1][c][m] != layers[i][c][m]:  # job i was needed for this optimum
            chosen.append(i)
            c, m = c - jobs[i][0], m - jobs[i][1]
    return sorted(chosen)
'''

PLAN_BRUTE = '''
import itertools
def _brute(jobs, cpu, mem):
    best = 0
    for r in range(len(jobs) + 1):
        for combo in itertools.combinations(jobs, r):
            if sum(j[0] for j in combo) <= cpu and sum(j[1] for j in combo) <= mem:
                best = max(best, sum(j[2] if len(j) > 2 else 1 for j in combo))
    return best
'''

PLAN = {
    "id": "g-two-budget-jobs",
    "title": "Nightly Jobs Under Two Budgets",
    "difficulty": "Medium",
    "category": "Google L4",
    "tags": ["dynamic programming", "knapsack", "2-D DP", "reconstruction"],
    "entry": "max_jobs",
    "mode": "script",
    "target_minutes": 45,
    "timeout": 30,
    "description": """
A shared build machine runs batch jobs overnight. Each job needs some **CPU** (core-hours) and
some **memory** (GB-hours) for the night, and the machine has a fixed budget of each. A job runs
at most once. Which jobs should run tonight?

```python
def max_jobs(jobs: list[tuple[int, int]], cpu: int, mem: int) -> int: ...

max_jobs([(2, 4), (3, 1), (1, 3), (4, 4)], cpu=5, mem=6)   # 2, e.g. (3, 1) and (1, 3)
max_jobs([(1, 1), (1, 1), (1, 1)], cpu=2, mem=5)           # 2: CPU runs out
max_jobs([], cpu=10, mem=10)                               # 0
```

All numbers are non-negative integers; a negative budget or job size raises `ValueError`.
Up to 60 jobs, and budgets up to 100 each. Trying every subset is 2⁶⁰.
""",
    "parts": [
        {
            "title": "Most jobs",
            "description": """
```python
def max_jobs(jobs: list[tuple[int, int]], cpu: int, mem: int) -> int: ...
```

Return the largest **number** of jobs whose total CPU is at most `cpu` and whose total memory is
at most `mem`. A job that needs `(0, 0)` always fits.
""",
        },
        {
            "title": "Most valuable",
            "description": """
Jobs now have a priority value (customer-facing reports are worth more than cache warmers):

```python
def max_value(jobs: list[tuple[int, int, int]], cpu: int, mem: int) -> int: ...
```

Each job is `(cpu, mem, value)`; return the largest total **value** that fits both budgets.
`max_jobs` must keep working.

```python
max_value([(2, 4, 10), (3, 1, 4), (1, 3, 5), (4, 4, 12)], cpu=5, mem=6)   # 14: jobs 0 and 1
```
""",
        },
        {
            "title": "Show the plan",
            "description": """
The scheduler needs to know **which** jobs to run:

```python
def best_plan(jobs: list[tuple[int, int, int]], cpu: int, mem: int) -> list[int]: ...
```

Return the indices (sorted ascending) of a set of jobs that fits both budgets and whose total
value equals `max_value(jobs, cpu, mem)`. If several sets tie, return any of them.

```python
best_plan([(2, 4, 10), (3, 1, 4), (1, 3, 5), (4, 4, 12)], cpu=5, mem=6)   # [0, 1]
```
""",
        },
    ],
    "discussion": [
        "Your table is jobs × cpu × mem. Which dimension can you drop, and why must the loops then run **backwards**?",
        "Budgets go up to 10⁹ but there are only 30 jobs. What would you do instead of a table?",
        "Jobs can run any number of times (unbounded knapsack). Which single change to the loop gives that?",
        "Would greedy by value-per-resource ever be optimal here? Give a counterexample.",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `int[][] dp = new int[C + 1][M + 1]` → `[[0] * (M + 1) for _ in range(C + 1)]`. Never
  `[[0] * (M + 1)] * (C + 1)`: that repeats the **same** row object.
- `@functools.cache` on `def best(i, c, m)` memoizes a recursive solution in one line.
- `range(cpu, need - 1, -1)` iterates backwards, for the 0/1 one-table version.
""",
    "starter": '''def max_jobs(jobs: list[tuple[int, int]], cpu: int, mem: int) -> int:
    pass
''',
    "solution": PLAN_SOLUTION,
    "editorial": [
        """
**Idea:** it's a 0/1 knapsack with **two** capacities. For each job you either skip it or take
it, and what matters afterwards is only how much CPU and memory are left. So the state is
`(next job, cpu left, mem left)`: at most 61 × 101 × 101 ≈ 620,000 states, each solved once.

**Steps:** keep a table `best[c][m]` = most jobs that fit in budgets `c` and `m` using the jobs
seen so far. For each job, build the next table: `nxt[c][m] = max(best[c][m],
best[c - jc][m - jm] + 1)` when the job fits. (Or iterate `c` and `m` **downwards** in one
table so a job can't be used twice.) Return `best[cpu][mem]`. A top-down `@cache` recursion on
`(i, c, m)` is equally good.

**Complexity:** O(n · cpu · mem) time, O(cpu · mem) space.

**Pitfalls:** greedy (fewest resources first) fails: with `cpu=4, mem=4` and jobs
`(2, 2), (2, 2), (1, 3)`, picking the "small" `(1, 3)` first leaves room for only one more;
`[[0] * m] * c` aliasing rows; iterating upwards in the one-table version (reuses a job).
""",
        """
**Idea:** the same table, storing the best **value** instead of a count: taking job `i` adds
`value_i` instead of 1. Counting jobs is just every value equal to 1, so `max_jobs` can call
`max_value`.

**Steps:** `nxt[c][m] = max(best[c][m], best[c - jc][m - jm] + value)`.

**Complexity:** O(n · cpu · mem) time.

**Pitfalls:** sorting by value and taking greedily; initialising with `-inf` (every cell is
reachable with value 0 by taking nothing, so 0 is right).
""",
        """
**Idea:** to recover the choices, keep every layer (the table after each job). Walk backwards
from `(cpu, mem)`: if the table after job `i` differs from the table before it at the current
budgets, job `i` was taken, so subtract its sizes; otherwise it wasn't.

**Steps:** store `layers[0..n]`; `c, m = cpu, mem`; for `i` from `n - 1` down to 0, compare
`layers[i + 1][c][m]` with `layers[i][c][m]`. Return the chosen indices sorted.

**Complexity:** O(n · cpu · mem) time and space (all layers); a bit per cell ("taken?")
instead of full layers keeps it to n · cpu · mem bits.

**Pitfalls:** reconstructing from a one-table (rolling) DP: the earlier layers are overwritten;
walking forwards instead of backwards; returning a set that fits but isn't optimal.
""",
    ],
    "tests": [
        T(1, """
            result = [max_jobs([(2, 4), (3, 1), (1, 3), (4, 4)], 5, 6),
                      max_jobs([(1, 1), (1, 1), (1, 1)], 2, 5),
                      max_jobs([], 10, 10)]
        """, [2, 2, 0], label="examples from the statement"),
        T(1, """
            result = [max_jobs([(2, 2), (2, 2), (1, 3)], 4, 4),
                      max_jobs([(0, 0), (0, 0), (5, 5)], 0, 0),
                      max_jobs([(3, 3)], 2, 10)]
        """, [2, 2, 0], label="greedy trap; free jobs; nothing fits"),
        T(1, """
            outcomes = []
            for args in (([(1, 1)], -1, 5), ([(1, 1)], 5, -1), ([(1, -2)], 5, 5)):
                try:
                    max_jobs(*args)
                    outcomes.append("no error")
                except ValueError:
                    outcomes.append("ValueError")
            result = outcomes
        """, ["ValueError"] * 3, label="negative budgets or sizes raise ValueError"),
        TB(1, PLAN_BRUTE, """
            import random
            rng = random.Random(16)
            mismatches = 0
            for _ in range(200):
                jobs = [(rng.randint(0, 6), rng.randint(0, 6)) for _ in range(rng.randint(0, 9))]
                cpu, mem = rng.randint(0, 15), rng.randint(0, 15)
                mismatches += max_jobs(jobs, cpu, mem) != _brute(jobs, cpu, mem)
            result = mismatches
        """, 0, label="randomized against trying every subset"),
        T(1, """
            jobs = [(1 + i % 7, 1 + (i * 3) % 11) for i in range(60)]
            result = max_jobs(jobs, 100, 100)
        """, 29, label="60 jobs, budgets of 100: no 2^60", time_limit_ms=5000),
        T(2, """
            result = [max_value([(2, 4, 10), (3, 1, 4), (1, 3, 5), (4, 4, 12)], 5, 6),
                      max_value([(1, 1, 1), (1, 1, 1), (2, 2, 5)], 2, 2),
                      max_jobs([(1, 1), (1, 1), (2, 2)], 2, 2)]
        """, [14, 5, 2], label="example; one big job beats two small ones; max_jobs still counts"),
        TB(2, PLAN_BRUTE, """
            import random
            rng = random.Random(17)
            mismatches = 0
            for _ in range(200):
                jobs = [(rng.randint(0, 6), rng.randint(0, 6), rng.randint(0, 20)) for _ in range(rng.randint(0, 9))]
                cpu, mem = rng.randint(0, 15), rng.randint(0, 15)
                mismatches += max_value(jobs, cpu, mem) != _brute(jobs, cpu, mem)
            result = mismatches
        """, 0, label="randomized against trying every subset"),
        T(2, """
            jobs = [(1 + i % 9, 2 + (i * 5) % 13, (i * 37) % 50) for i in range(60)]
            result = max_value(jobs, 100, 100)
        """, 715, label="60 valued jobs, budgets of 100", time_limit_ms=5000),
        T(3, """
            jobs = [(2, 4, 10), (3, 1, 4), (1, 3, 5), (4, 4, 12)]
            result = [best_plan(jobs, 5, 6), best_plan([], 3, 3), best_plan([(9, 9, 9)], 3, 3)]
        """, [[0, 1], [], []], label="example; nothing to run"),
        TB(3, PLAN_BRUTE, """
            import random
            rng = random.Random(18)
            problems = 0
            for _ in range(200):
                jobs = [(rng.randint(0, 6), rng.randint(0, 6), rng.randint(0, 20)) for _ in range(rng.randint(0, 9))]
                cpu, mem = rng.randint(0, 15), rng.randint(0, 15)
                plan = best_plan(jobs, cpu, mem)
                problems += (plan != sorted(set(plan)) or any(not 0 <= i < len(jobs) for i in plan)
                             or sum(jobs[i][0] for i in plan) > cpu or sum(jobs[i][1] for i in plan) > mem
                             or sum(jobs[i][2] for i in plan) != _brute(jobs, cpu, mem))
            result = problems
        """, 0, label="any optimal plan: fits, sorted, no repeats, best value"),
        T(3, """
            jobs = [(1 + i % 9, 2 + (i * 5) % 13, (i * 37) % 50) for i in range(60)]
            plan = best_plan(jobs, 100, 100)
            result = [sum(jobs[i][0] for i in plan) <= 100, sum(jobs[i][1] for i in plan) <= 100,
                      sum(jobs[i][2] for i in plan)]
        """, [True, True, 715], label="60 jobs: the plan is optimal", time_limit_ms=6000),
    ],
}


# ============================================================ brace expansion
EXPAND_SOLUTION = '''def _parse(pattern: str) -> list:
    """A sequence of parts: a literal character, or a list of alternatives (each a sequence)."""
    pos = 0

    def sequence() -> list:
        nonlocal pos
        parts = []
        while pos < len(pattern) and pattern[pos] not in ",}":
            if pattern[pos] == "{":
                pos += 1
                options = [sequence()]
                while pos < len(pattern) and pattern[pos] == ",":
                    pos += 1
                    options.append(sequence())
                if pos >= len(pattern) or pattern[pos] != "}":
                    raise ValueError("unclosed '{'")
                pos += 1
                parts.append(options)
            else:
                parts.append(pattern[pos])
                pos += 1
        return parts

    tree = sequence()
    if pos != len(pattern):
        raise ValueError(f"unexpected {pattern[pos]!r} at position {pos}")
    return tree


def _strings(parts: list) -> list[str]:
    results = [""]
    for part in parts:
        if isinstance(part, str):
            results = [r + part for r in results]
        else:
            options = [s for option in part for s in _strings(option)]
            results = [r + s for r in results for s in options]
    return results


def _count(parts: list) -> int:
    total = 1
    for part in parts:
        if not isinstance(part, str):
            total *= sum(_count(option) for option in part)
    return total


def expand(pattern: str) -> list[str]:
    """Every distinct name the pattern describes, sorted."""
    return sorted(set(_strings(_parse(pattern))))


def count_expansions(pattern: str) -> int:
    """How many names the pattern produces, counting repeats, without listing them."""
    return _count(_parse(pattern))
'''

EXPAND = {
    "id": "g-brace-expansion",
    "title": "Host-Name Patterns",
    "difficulty": "Medium",
    "category": "Google L4",
    "tags": ["backtracking", "recursion", "parsing", "combinatorics"],
    "entry": "expand",
    "mode": "script",
    "target_minutes": 45,
    "timeout": 25,
    "description": """
An infrastructure config names hosts with brace patterns, so one line can describe a whole
fleet:

```
web-{east,west}-{1,2}   ->  web-east-1, web-east-2, web-west-1, web-west-2
```

`{a,b,c}` means "one of these alternatives"; everything outside braces is literal. A pattern
expands to the cartesian product of its groups, left to right.

```python
def expand(pattern: str) -> list[str]: ...

expand("web-{east,west}-{1,2}")   # ["web-east-1", "web-east-2", "web-west-1", "web-west-2"]
expand("db")                      # ["db"]
expand("{a,a,b}")                 # ["a", "b"]: repeats removed
```

Return the **distinct** names, **sorted**. An alternative may be empty (`"x{,s}"` is `["x",
"xs"]`). A brace that isn't closed, or a `}` or `,` outside any braces, raises `ValueError`.
""",
    "parts": [
        {
            "title": "Flat groups",
            "description": """
```python
def expand(pattern: str) -> list[str]: ...
```

In this part, groups are never nested. A pattern has up to 16 groups, so up to 65,536 names
(the last test has exactly that many).
""",
        },
        {
            "title": "Nested groups",
            "description": """
Real configs nest groups:

```python
expand("db-{east-{1,2},west}")      # ["db-east-1", "db-east-2", "db-west"]
expand("{a,b}{c,{d,e}}")            # ["ac", "ad", "ae", "bc", "bd", "be"]
expand("{{a,b},{b,c}}")             # ["a", "b", "c"]
```

An alternative can contain literals and further groups, to any depth. A comma separates
alternatives of the **innermost** open group.
""",
        },
        {
            "title": "How many hosts?",
            "description": """
Before applying a config, the deploy tool shows how many hosts it would touch, and a bad
pattern can describe 2¹⁰⁰ names. Listing them is impossible, so count them:

```python
def count_expansions(pattern: str) -> int: ...

count_expansions("web-{east,west}-{1,2}")   # 4
count_expansions("{a,a,b}")                 # 3: count with repeats
count_expansions("{a,b}" * 100)             # 2 ** 100
```

Count the names the pattern **produces**, repeats included (removing repeats can't be done
without listing). Invalid patterns raise `ValueError`. It must run in time roughly linear in the
pattern's length.
""",
        },
    ],
    "discussion": [
        "What's the time complexity of `expand`, and why can no algorithm do better in the worst case?",
        "Would memoizing sub-patterns speed up `expand`? Speed up `count_expansions`? Why the difference?",
        "Return the names lazily, one at a time, in sorted order, without building the whole list.",
        "Counting **distinct** names: why is that hard, and when could you still do it fast?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `itertools.product(*groups)` is the cartesian product of several lists (flat groups only).
- `"".join(parts)` builds a string from pieces; `sorted(set(names))` dedupes and sorts.
- `nonlocal pos` lets a nested parsing function advance a shared index (like a field in Java).
- Python ints never overflow, so `2 ** 100` is just a number.
""",
    "starter": '''def expand(pattern: str) -> list[str]:
    pass
''',
    "solution": EXPAND_SOLUTION,
    "editorial": [
        """
**Idea:** split the pattern into pieces: literal runs and groups of alternatives. The names are
the cartesian product of the pieces, which is a backtracking enumeration (or
`itertools.product`). Then dedupe and sort.

**Steps:** scan left to right: outside braces, collect characters; at `{`, read up to the
matching `}` and split on `,`. Validate as you go (unclosed `{`, stray `}` or `,` raise
`ValueError`). Build `results = [""]` and extend it piece by piece:
`results = [r + s for r in results for s in options]`. Return `sorted(set(results))`.

**Complexity:** O(N · L) to build N names of length up to L, plus O(N log N · L) to sort; N can
be 2ᵍ for g groups, so this is **bounded by the output** and nothing faster exists.

**Pitfalls:** forgetting empty alternatives (`"x{,s}"`); splitting on every comma, including
literal text outside braces (that's invalid input here, so raise); not removing duplicates.
""",
        """
**Idea:** nesting makes the pattern a small grammar, so parse it recursively:

```
sequence := (literal | group)*
group    := "{" sequence ("," sequence)* "}"
```

A group's options are the union of its sequences' expansions; a sequence is the product of its
parts. A recursive-descent parser with a shared position handles any depth.

**Steps:** `sequence()` reads parts until `,`, `}` or the end; on `{` it reads a sequence, then
more sequences after each `,`, then requires `}`. After the top-level call, any leftover
character is a stray `,` or `}`: raise. Expand the tree bottom-up with the product step from
part 1.

**Complexity:** still bounded by the output size.

**Pitfalls:** splitting a group on commas inside **nested** braces; regex-based "expand the
innermost group" loops, which re-scan the string every time (quadratic or worse); deep
recursion (fine for configs; mention an explicit stack for pathological depth).
""",
        """
**Idea:** counting needs no strings. A sequence's count is the **product** of its parts' counts
(a literal counts 1), and a group's count is the **sum** of its alternatives' counts. That's one
pass over the parse tree: linear in the pattern's length, whatever the output size.

**Steps:** reuse the parser; `count(sequence) = prod(count(part))`, `count(group) =
sum(count(option))`. Python's integers handle `2 ** 100` exactly.

**Complexity:** O(pattern length).

**Pitfalls:** calling `len(expand(...))` (exponential, and it removes repeats); counting
distinct names (not asked, and hard: `{a,ab}{b,}` has duplicates that only listing reveals).
This is the point interviewers push on: memoising sub-patterns can't speed up `expand`, because
the **output** is exponential, but counting is cheap because sums and products compress it.
""",
    ],
    "tests": [
        T(1, """
            result = [expand("web-{east,west}-{1,2}"), expand("db"), expand("{a,a,b}"), expand("x{,s}"), expand("")]
        """, [["web-east-1", "web-east-2", "web-west-1", "web-west-2"], ["db"], ["a", "b"], ["x", "xs"], [""]],
          label="examples from the statement"),
        T(1, """
            result = [expand("{c,a,b}-{2,1}"), expand("{}"), expand("a{b}c")]
        """, [["a-1", "a-2", "b-1", "b-2", "c-1", "c-2"], [""], ["abc"]],
          label="output is sorted; one-option and empty groups"),
        T(1, """
            outcomes = []
            for pattern in ("{a,b", "a}b", "a,b", "{a,b}}"):
                try:
                    expand(pattern)
                    outcomes.append("no error")
                except ValueError:
                    outcomes.append("ValueError")
            result = outcomes
        """, ["ValueError"] * 4, label="unbalanced braces and stray commas raise ValueError"),
        T(1, """
            import itertools
            pattern = "n" + "".join("-{%d,%d}" % (i, i + 100) for i in range(16))
            names = expand(pattern)
            expected = sorted("n" + "".join(f"-{x}" for x in combo)
                              for combo in itertools.product(*[(i, i + 100) for i in range(16)]))
            result = [len(names), names == expected]
        """, [65_536, True], label="16 groups: 65,536 names", time_limit_ms=3000),
        T(2, """
            result = [expand("db-{east-{1,2},west}"), expand("{a,b}{c,{d,e}}"), expand("{{a,b},{b,c}}")]
        """, [["db-east-1", "db-east-2", "db-west"], ["ac", "ad", "ae", "bc", "bd", "be"], ["a", "b", "c"]],
          label="examples from part 2"),
        T(2, """
            deep = "{" * 30 + "x" + "}" * 30
            result = [expand(deep), expand("r{a{1,2}{3,4},b}"), expand("{a,{b,{c,{d}}}}z")]
        """, [["x"], ["ra13", "ra14", "ra23", "ra24", "rb"], ["az", "bz", "cz", "dz"]],
          label="deep nesting; groups inside an alternative multiply"),
        T(2, """
            import random
            import itertools
            rng = random.Random(19)

            def gen(depth):
                parts = []
                for _ in range(rng.randint(0, 3)):
                    if depth < 3 and rng.random() < 0.4:
                        parts.append("{" + ",".join(gen(depth + 1) for _ in range(rng.randint(1, 2))) + "}")
                    else:
                        parts.append(rng.choice("abc"))
                return "".join(parts)

            def slow(p):
                # expand the first innermost group, repeatedly (fine for tiny inputs)
                todo, done = [p], set()
                while todo:
                    s = todo.pop()
                    close = s.find("}")
                    if close < 0:
                        done.add(s)
                        continue
                    open_ = s.rfind("{", 0, close)
                    for option in s[open_ + 1:close].split(","):
                        todo.append(s[:open_] + option + s[close + 1:])
                return sorted(done)

            mismatches = 0
            for _ in range(300):
                p = gen(0)
                mismatches += expand(p) != slow(p)
            result = mismatches
        """, 0, label="randomized nested patterns against a slow reference", time_limit_ms=6000),
        T(3, """
            result = [count_expansions("web-{east,west}-{1,2}"), count_expansions("{a,a,b}"),
                      count_expansions("{a,b}" * 100) == 2 ** 100, count_expansions("db"),
                      count_expansions("{{a,b},{b,c}}"), count_expansions("r{a{1,2}{3,4},b}")]
        """, [4, 3, True, 1, 4, 5], label="examples; repeats are counted"),
        T(3, """
            outcomes = []
            for pattern in ("{a,b", "}", "{a,b},c"):
                try:
                    count_expansions(pattern)
                    outcomes.append("no error")
                except ValueError:
                    outcomes.append("ValueError")
            result = outcomes
        """, ["ValueError"] * 3, label="invalid patterns raise ValueError"),
        T(3, """
            pattern = "{a,b,c}" * 2000 + "{" + ",".join(f"x{i}" for i in range(5000)) + "}"
            result = count_expansions(pattern) == 3 ** 2000 * 5000
        """, True, label="3^2000 x 5000 names: count without listing", time_limit_ms=2000),
    ],
}

PROBLEMS = [GATE, NEST, PLAN, EXPAND]
