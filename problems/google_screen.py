"""Google phone-screen questions (2026 reports): one well-defined function each, about 30 minutes.

Only questions whose full statement was available are here. Small randomized cases are checked
against a separate brute force when this module loads; large inputs are generated in the test.
"""
import random
from collections import Counter, deque

CATEGORY = "Google Screen"


# --------------------------------------------------------------------------- brute forces
def _tilt_brute(board, direction):
    """Move tiles one cell at a time, like the game animates it, marking merged tiles."""
    grid = [row[:] for row in board]
    dr, dc = {"left": (0, -1), "right": (0, 1), "up": (-1, 0), "down": (1, 0)}[direction]
    merged = [[False] * 4 for _ in range(4)]
    rows = range(4) if dr <= 0 else range(3, -1, -1)
    cols = range(4) if dc <= 0 else range(3, -1, -1)
    for r in rows:
        for c in cols:
            if not grid[r][c]:
                continue
            cr, cc = r, c
            while True:
                nr, nc = cr + dr, cc + dc
                if not (0 <= nr < 4 and 0 <= nc < 4):
                    break
                if grid[nr][nc] == 0:
                    grid[nr][nc], grid[cr][cc] = grid[cr][cc], 0
                    merged[nr][nc], merged[cr][cc] = merged[cr][cc], False
                    cr, cc = nr, nc
                elif grid[nr][nc] == grid[cr][cc] and not merged[nr][nc] and not merged[cr][cc]:
                    grid[nr][nc] *= 2
                    grid[cr][cc] = 0
                    merged[nr][nc] = True
                    break
                else:
                    break
    return grid


def _distinct_brute(nums, k):
    return [len(set(nums[i:i + k])) for i in range(len(nums) - k + 1)]


def _median_brute(nums):
    s = sorted(nums)
    n = len(s)
    return float(s[n // 2]) if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2


def _root_brute(relations):
    parent = {c: p for c, p in relations}
    nodes = {x for pair in relations for x in pair}

    def root(x):
        while x in parent:
            x = parent[x]
        return x
    sizes = Counter(root(x) for x in nodes)
    return min(sizes, key=lambda r: (-sizes[r], r))


def _tokenize_brute(text, dictionary):
    ids = dict(entry.rsplit(":", 1) for entry in dictionary)
    out, i = [], 0
    while i < len(text):
        best = max((k for k in ids if text.startswith(k, i)), key=len, default=None)
        out.append(ids[best] if best else text[i])
        i += len(best) if best else 1
    return out


def _bst_level_order(values):
    """Level-order list (LeetCode style, None for gaps) of a BST built by inserting values."""
    tree = {}  # value -> [left, right]
    root = None
    for v in values:
        if root is None:
            root = v
            tree[v] = [None, None]
            continue
        cur = root
        while True:
            side = 0 if v < cur else 1
            if tree[cur][side] is None:
                tree[cur][side] = v
                tree[v] = [None, None]
                break
            cur = tree[cur][side]
    out, queue = [], deque([root])
    while queue:
        node = queue.popleft()
        out.append(node)
        if node is not None:
            queue.extend(tree[node])
    while out and out[-1] is None:
        out.pop()
    return out


def _perimeter_brute(grid):
    rows, cols = len(grid), len(grid[0]) if grid else 0
    seen, best = set(), 0
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] != "1" or (r, c) in seen:
                continue
            stack, cells = [(r, c)], []
            seen.add((r, c))
            while stack:
                cr, cc = stack.pop()
                cells.append((cr, cc))
                for nr, nc in ((cr + 1, cc), (cr - 1, cc), (cr, cc + 1), (cr, cc - 1)):
                    if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == "1" and (nr, nc) not in seen:
                        seen.add((nr, nc))
                        stack.append((nr, nc))
            edges = sum(not (0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == "1")
                        for cr, cc in cells
                        for nr, nc in ((cr + 1, cc), (cr - 1, cc), (cr, cc + 1), (cr, cc - 1)))
            best = max(best, edges)
    return best


_rng = random.Random(2026)


def _random_board():
    return [[_rng.choice([0, 0, 2, 2, 4, 4, 8, 16, 2048]) for _ in range(4)] for _ in range(4)]


# --------------------------------------------------------------------------- 2048
TILT = {
    "id": "gs-tilt-2048",
    "title": "Tilt a 2048 Board",
    "difficulty": "Medium",
    "category": CATEGORY,
    "tags": ["matrix", "simulation", "two pointers"],
    "entry": "tilt",
    "description": """
*Reported in Google phone screens; a variation of LeetCode 2460 ("Apply Operations to an
Array").*

A 2048 board is a 4 × 4 grid. `board[r][c]` is `0` for an empty cell, otherwise a tile whose
value is a power of two from 2 to 2048. `direction` is `"left"`, `"right"`, `"up"` or `"down"`.

When the board is tilted, every tile slides as far as it can toward that edge, so no gaps are
left between tiles in a row (or column). Two equal neighbouring tiles **merge** into one tile
with twice the value. Merges are resolved starting from the destination edge, and each tile,
including one just created by a merge, takes part in **at most one** merge per tilt. Empty
cells end up on the opposite side.

Return the board after the tilt (don't add a new tile).

```
tilt([[2, 0, 2, 2],
      [4, 4, 4, 4],
      [0, 0, 0, 0],
      [2, 2, 4, 0]], "left")
->   [[4, 2, 0, 0],
      [8, 8, 0, 0],
      [0, 0, 0, 0],
      [4, 4, 0, 0]]
```

Row `[2, 0, 2, 2]` becomes `[4, 2, 0, 0]`: the two 2s nearest the left edge merge first.
Row `[2, 2, 4, 0]` becomes `[4, 4, 0, 0]`: the new 4 does not merge again with the old 4.
""",
    "java_tip": """
- `int[] row = board[r]` and a write index `w` → the same in Python; or build a new list:
  `tiles = [v for v in row if v]` drops the zeros in one step.
- `list(zip(*board))` transposes a grid (rows become columns); `row[::-1]` reverses a row.
  With those two, every direction becomes "left".
- `[0] * 4` is a row of zeros; `[[0] * 4 for _ in range(4)]` is a grid (not `[[0] * 4] * 4`,
  which repeats one row four times).
""",
    "starter": """def tilt(board: list[list[int]], direction: str) -> list[list[int]]:
    pass
""",
    "solution": """def _slide_left(row: list[int]) -> list[int]:
    tiles = [v for v in row if v]
    out = []
    i = 0
    while i < len(tiles):
        if i + 1 < len(tiles) and tiles[i] == tiles[i + 1]:
            out.append(tiles[i] * 2)  # merge the pair nearest the edge
            i += 2
        else:
            out.append(tiles[i])
            i += 1
    return out + [0] * (len(row) - len(out))


def tilt(board: list[list[int]], direction: str) -> list[list[int]]:
    if direction == "left":
        return [_slide_left(row) for row in board]
    if direction == "right":
        return [_slide_left(row[::-1])[::-1] for row in board]
    columns = [list(col) for col in zip(*board)]
    if direction == "up":
        moved = [_slide_left(col) for col in columns]
    elif direction == "down":
        moved = [_slide_left(col[::-1])[::-1] for col in columns]
    else:
        raise ValueError(f"unknown direction {direction!r}")
    return [list(row) for row in zip(*moved)]
""",
    "tests": [
        {"args": [[[2, 0, 2, 2], [4, 4, 4, 4], [0, 0, 0, 0], [2, 2, 4, 0]], "left"],
         "expected": [[4, 2, 0, 0], [8, 8, 0, 0], [0, 0, 0, 0], [4, 4, 0, 0]]},
        {"args": [[[2, 0, 2, 2], [4, 4, 4, 4], [0, 0, 0, 0], [2, 2, 4, 0]], "right"],
         "expected": [[0, 0, 2, 4], [0, 0, 8, 8], [0, 0, 0, 0], [0, 0, 4, 4]],
         "label": "right: the pair nearest the right edge merges first"},
        {"args": [[[2, 4, 0, 2], [2, 4, 0, 0], [2, 8, 0, 2], [2, 8, 0, 4]], "up"],
         "expected": [[4, 8, 0, 4], [4, 16, 0, 4], [0, 0, 0, 0], [0, 0, 0, 0]], "label": "up"},
        {"args": [[[2, 4, 0, 2], [2, 4, 0, 0], [2, 8, 0, 2], [2, 8, 0, 4]], "down"],
         "expected": [[0, 0, 0, 0], [0, 0, 0, 0], [4, 8, 0, 4], [4, 16, 0, 4]], "label": "down"},
        {"args": [[[4, 4, 8, 0], [2, 2, 2, 0], [0, 0, 0, 0], [8, 0, 0, 8]], "left"],
         "expected": [[8, 8, 0, 0], [4, 2, 0, 0], [0, 0, 0, 0], [16, 0, 0, 0]],
         "label": "a merged tile doesn't merge again; three equal tiles; a gap between equal tiles"},
        {"args": [[[4, 2, 2, 2], [2, 2, 2, 4], [8, 8, 8, 8], [0, 2, 2, 2]], "right"],
         "expected": [[0, 4, 2, 4], [0, 2, 4, 4], [0, 0, 16, 16], [0, 0, 2, 4]],
         "label": "right: merges start from the right edge, not the left"},
        {"args": [[[4, 2, 8, 0], [2, 2, 8, 2], [2, 2, 8, 2], [2, 4, 8, 2]], "down"],
         "expected": [[0, 0, 0, 0], [4, 2, 0, 0], [2, 4, 16, 2], [4, 4, 16, 4]],
         "label": "down: merges start from the bottom edge"},
        {"args": [[[0] * 4 for _ in range(4)], "up"], "expected": [[0] * 4 for _ in range(4)],
         "label": "empty board"},
        {"args": [[[2, 4, 8, 16], [4, 8, 16, 32], [8, 16, 32, 64], [16, 32, 64, 128]], "left"],
         "expected": [[2, 4, 8, 16], [4, 8, 16, 32], [8, 16, 32, 64], [16, 32, 64, 128]],
         "label": "nothing can move"},
        {"args": [[[1024, 1024, 2048, 2048], [0] * 4, [0] * 4, [0] * 4], "left"],
         "expected": [[2048, 4096, 0, 0], [0] * 4, [0] * 4, [0] * 4], "label": "largest tiles"},
    ] + [
        {"args": [b, d], "expected": _tilt_brute(b, d), "label": "random board, against a tile-by-tile simulation"}
        for b, d in ((_random_board(), _rng.choice(["left", "right", "up", "down"])) for _ in range(12))
    ],
    "followups": ["Report the score of a tilt: the sum of the tiles created by merges.",
                  "Return whether a tilt changes anything (a move is only legal if it does).",
                  "Is the game over? No empty cell and no two equal neighbours in any direction."],
    "editorial": """
**How to spot it:** a grid where every row (or column) is processed the same way toward one
edge: solve **one row toward the left**, then turn the other directions into that case by
reversing rows and transposing the grid.

**Brute force:** simulate the animation: move each tile one cell at a time, remembering which
cells already merged. It works for a 4 × 4 board, but it's long and easy to get wrong (the
"merged once" flags, and the order in which tiles are visited).

**Idea:** for one row tilted left, drop the zeros first: `[2, 0, 2, 2]` → `[2, 2, 2]`. Then
scan from the left edge: if the next two tiles are equal, emit their sum and skip both;
otherwise emit the tile and move one step. Skipping both tiles is what makes each tile merge at
most once. Pad with zeros back to length 4.

**Walkthrough** on the row `[4, 4, 8, 0]`, tilted left:

```
tiles       i  pair       emit   out
[4, 4, 8]   0  4 == 4     8      [8]        skip both
[4, 4, 8]   2  8 (alone)  8      [8, 8]
pad                              [8, 8, 0, 0]
```

The new 8 is never compared with the old 8: the scan has already moved past it.

**Steps:** `_slide_left(row)` as above. `left`: apply to each row. `right`: reverse, slide,
reverse back. `up` / `down`: transpose with `zip(*board)`, do left / right on the columns,
transpose back.

**Complexity:** O(16) per tilt: each cell is read and written a constant number of times. For
an n × n board it's O(n²).

**Pitfalls:** merging before removing the gaps (`[2, 0, 2]` must merge); merging a new tile
again (`[4, 4, 8]` → `[16]` is wrong); merging from the wrong end for `right` (`[4, 2, 2, 2]`
tilted right is `[0, 4, 2, 4]`: the two rightmost 2s merge; sliding left and reversing gives the
wrong `[0, 2, 4, 4]`); `[[0] * 4] * 4` (four references to one
row).

**Follow-ups:** the move's score (sum of merged tiles); whether the move changed the board;
detecting game over; an n × n board (nothing changes but the sizes).

**Python notes:** `zip(*board)` yields tuples, so convert with `list(...)` when you need lists
back. Returning a new board is simpler than editing `board` in place, and doesn't surprise the
caller.
""",
}


# --------------------------------------------------------------------------- distinct in window
DISTINCT = {
    "id": "gs-distinct-window",
    "title": "Count Distinct Elements in Every Window",
    "difficulty": "Easy",
    "category": CATEGORY,
    "tags": ["sliding window", "hash map", "counting"],
    "entry": "count_distinct",
    "description": """
*Reported in Google phone screens and onsites.*

Given `nums` and a window size `k`, return, for every contiguous window of `k` elements from
left to right, how many **different** values it contains.

```
count_distinct([1, 2, 1, 3, 4, 2, 3], 4)   ->  [3, 4, 4, 3]
count_distinct([1, 1, 1, 1], 2)            ->  [1, 1, 1]
count_distinct([5, -1, 0], 3)              ->  [3]
```

`1 <= k <= len(nums) <= 10^5`. Values can be any integers (negative or zero too).
""",
    "java_tip": """
- `HashMap<Integer, Integer>` with `merge` → `collections.Counter`: `count[x] += 1` works for a
  missing key.
- A key with count 0 still counts in `len(count)`: `del count[x]` when it drops to 0.
- `zip(nums, nums[k:])` pairs the element leaving each window with the one entering.
""",
    "starter": """def count_distinct(nums: list[int], k: int) -> list[int]:
    pass
""",
    "solution": """from collections import Counter


def count_distinct(nums: list[int], k: int) -> list[int]:
    window = Counter(nums[:k])
    out = [len(window)]
    for leaving, entering in zip(nums, nums[k:]):
        window[leaving] -= 1
        if window[leaving] == 0:
            del window[leaving]  # len(window) counts only values still inside
        window[entering] += 1
        out.append(len(window))
    return out
""",
    "tests": [
        {"args": [[1, 2, 1, 3, 4, 2, 3], 4], "expected": [3, 4, 4, 3]},
        {"args": [[1, 1, 1, 1], 2], "expected": [1, 1, 1]},
        {"args": [[5, -1, 0], 3], "expected": [3], "label": "one window"},
        {"args": [[7], 1], "expected": [1]},
        {"args": [[1, 2, 3, 4], 1], "expected": [1, 1, 1, 1], "label": "k = 1"},
        {"args": [[0, 0, -3, 0, -3], 3], "expected": [2, 2, 2], "label": "zeros and negatives"},
        {"args": [[1, 2, 1, 2, 3, 3], 2], "expected": [2, 2, 2, 2, 1]},
    ] + [
        {"args": [a, k], "expected": _distinct_brute(a, k), "label": "random, against a set per window"}
        for a, k in (([_rng.randint(-3, 3) for _ in range(n)], _rng.randint(1, n)) for n in (5, 8, 13, 21, 30))
    ] + [
        {"gen": "args = [[i % 5000 for i in range(100_000)], 50_000]\nexpected = [5000] * 50_001",
         "label": "100,000 values, k = 50,000: no set per window", "time_limit_ms": 1500},
        {"gen": "args = [list(range(100_000)), 1000]\nexpected = [1000] * 99_001",
         "label": "all different", "time_limit_ms": 1500},
    ],
    "followups": ["Return the windows with the most distinct values.",
                  "Count windows with exactly m distinct values (LeetCode 992 counts subarrays of any length).",
                  "The numbers arrive as a stream: what do you keep in memory?"],
    "editorial": """
**How to spot it:** "for every window of size k" plus "how many different values" is a
**fixed-size sliding window** with a **count per value**: one value enters and one leaves at each
step.

**Brute force:** `len(set(nums[i:i + k]))` for every window: O(n · k), up to 5 × 10⁹ steps for
n = 100,000 and k = 50,000.

**Idea:** keep a `Counter` of the values inside the window. Moving the window right lowers the
count of the value that leaves (deleting it at 0) and raises the count of the value that enters.
The number of keys in the Counter is the number of distinct values.

**Walkthrough** on `[1, 2, 1, 3, 4, 2, 3]`, k = 4:

```
window        leaves  enters  counts                    distinct
[1, 2, 1, 3]  -       -       {1: 2, 2: 1, 3: 1}        3
[2, 1, 3, 4]  1       4       {1: 1, 2: 1, 3: 1, 4: 1}  4
[1, 3, 4, 2]  2       2       {1: 1, 2: 1, 3: 1, 4: 1}  4
[3, 4, 2, 3]  1       3       {2: 1, 3: 2, 4: 1}        3
```

**Steps:** `window = Counter(nums[:k])`; answer starts `[len(window)]`. For each
`leaving, entering` in `zip(nums, nums[k:])`: decrement (delete at 0), increment, append
`len(window)`.

**Complexity:** O(n) time, O(k) space.

**Pitfalls:** not deleting keys at 0 (`len` then counts values that left); adding before
removing when `leaving == entering` (fine with a Counter, but a set-based version breaks);
producing `n - k` windows instead of `n - k + 1`.

**Follow-ups:** windows with exactly m distinct values; the most distinct values; a stream with
O(k) memory (the same Counter plus a deque of the last k values).

**Python notes:** `Counter` returns 0 for missing keys, so `window[entering] += 1` needs no
check. `zip(nums, nums[k:])` stops at the shorter list, which is exactly the number of moves.
""",
}


# --------------------------------------------------------------------------- median
MEDIAN = {
    "id": "gs-median-large",
    "title": "Find the Median of a Large Array",
    "difficulty": "Medium",
    "category": CATEGORY,
    "tags": ["quickselect", "binary search", "selection"],
    "entry": "find_median",
    "description": """
*Reported in Google phone screens; a variation of LeetCode 295 ("Find Median from Data
Stream").*

`nums` is a large, unsorted list of integers. Return its **median** as a float: the middle
value after sorting for an odd length, or the average of the two middle values for an even
length.

Aim for **O(n) average time**: sorting the whole list (O(n log n)) is what the interviewer
asks you to avoid.

```
find_median([3, 1, 2, 4, 5])                    ->  3.0
find_median([7, 4, 1, 2])                       ->  3.0     (2 and 4)
find_median([9, 2, 5, 3, 5, 8, 9, 7, 9, 3, 2])  ->  5.0
```

`1 <= len(nums) <= 10^5`; `-2^31 <= nums[i] <= 2^31 - 1`.
""",
    "java_tip": """
- Quickselect partitions around a pivot like quicksort, but recurses into one side only.
  In Python, three list comprehensions (`< pivot`, `== pivot`, `> pivot`) are the clearest
  partition.
- `random.choice(nums)` picks the pivot; a random pivot makes the bad O(n²) case unlikely.
- `/` always gives a float in Python (`(2 + 4) / 2 == 3.0`); no cast needed, and ints never
  overflow.
""",
    "starter": """def find_median(nums: list[int]) -> float:
    pass
""",
    "solution": """import random


def _kth_smallest(nums: list[int], k: int) -> int:
    \"\"\"The k-th smallest value (0-based), by quickselect: O(n) on average.\"\"\"
    while True:
        pivot = random.choice(nums)
        lower = [x for x in nums if x < pivot]
        if k < len(lower):
            nums = lower
            continue
        equal = sum(x == pivot for x in nums)
        if k < len(lower) + equal:
            return pivot
        k -= len(lower) + equal
        nums = [x for x in nums if x > pivot]


def find_median(nums: list[int]) -> float:
    n = len(nums)
    if n % 2:
        return float(_kth_smallest(nums, n // 2))
    return (_kth_smallest(nums, n // 2 - 1) + _kth_smallest(nums, n // 2)) / 2
""",
    "tests": [
        {"args": [[3, 1, 2, 4, 5]], "expected": 3.0},
        {"args": [[7, 4, 1, 2]], "expected": 3.0, "label": "even length: average of the two middles"},
        {"args": [[9, 2, 5, 3, 5, 8, 9, 7, 9, 3, 2]], "expected": 5.0, "label": "duplicates"},
        {"args": [[42]], "expected": 42.0, "label": "one value"},
        {"args": [[1, 2]], "expected": 1.5, "label": "half values"},
        {"args": [[-2147483648, 2147483647]], "expected": -0.5, "label": "the extreme values"},
        {"args": [[5, 5, 5, 5]], "expected": 5.0, "label": "all equal"},
        {"args": [[-3, -1, -2]], "expected": -2.0},
    ] + [
        {"args": [a], "expected": _median_brute(a), "label": "random, against sorting"}
        for a in ([_rng.randint(-10, 10) for _ in range(n)] for n in (6, 9, 17, 40))
    ] + [
        {"gen": "args = [[(i * 7919) % 100_003 - 50_000 for i in range(100_000)]]\n"
                "s = sorted(args[0])\nexpected = (s[49_999] + s[50_000]) / 2",
         "label": "100,000 values", "time_limit_ms": 2000},
        {"gen": "args = [[7] * 99_999 + [1]]\nexpected = 7.0",
         "label": "100,000 values, almost all equal", "time_limit_ms": 2000},
    ],
    "followups": ["The numbers arrive as a stream and the median is asked after each one (LeetCode 295: two heaps).",
                  "Guarantee O(n) in the worst case (median of medians pivots).",
                  "Binary search over the value range instead: count values <= mid in one pass. What does it cost?"],
    "editorial": """
**How to spot it:** "the k-th smallest" or "the median" of an unsorted array, faster than
sorting, is **selection**: quickselect in O(n) on average. (For a stream, two heaps; for a
bounded value range, a binary search over values.)

**Brute force:** `sorted(nums)` and take the middle: O(n log n). Correct, and the right first
thing to say, but the question asks for linear time.

**Idea:** quickselect. Pick a random pivot and split the values into `< pivot`, `== pivot` and
`> pivot`. The k-th smallest is in exactly one group, decided by the group sizes, so continue
in that group only. On average each round keeps a constant fraction of the values, so the total
work is n + n/2 + n/4 + … = O(n). An even length needs two order statistics (or one, then the
smallest value of the upper part).

**Walkthrough** on `[9, 2, 5, 3, 5, 8, 9, 7, 9, 3, 2]` (n = 11, k = 5), with pivot 7:

```
round  pivot  lower                  equal  upper      k  where k is
1      7      [2, 5, 3, 5, 3, 2]     1      [9, 8, 9, 9]  5  lower (5 < 6)
2      3      [2, 2]                 2      [5, 5]     5  upper: k = 5 - 4 = 1
3      5      []                     2      []         1  equal: answer 5
```

**Steps:** `_kth_smallest(nums, k)`: loop: random pivot; if `k < len(lower)` keep `lower`;
elif `k < len(lower) + equal` return the pivot; else subtract and keep `upper`. Median: one call
for odd n, the average of two for even n.

**Complexity:** O(n) average time (O(n²) in the very unlikely worst case), O(n) extra space for
the partitions (an in-place partition makes it O(1)).

**Pitfalls:** a fixed first-element pivot (sorted input makes it O(n²)); losing values equal to
the pivot (the three-way split handles duplicates; a two-way split with many equal values can
loop forever); integer division for the even case (`//` would give 3 instead of 3.5).

**Follow-ups:** a stream (two heaps, O(log n) per value); worst-case O(n) with median of medians;
the value-range binary search: about 32 passes over the data for 32-bit values, which is O(n)
with a constant of 32 and works when the data doesn't fit in memory, since each pass just
counts.

**Python notes:** `statistics.median` exists but sorts. `heapq.nsmallest(k, nums)` is
O(n log k), which is fine for small k but not for the median.
""",
}


# --------------------------------------------------------------------------- largest tree root
ROOTS = {
    "id": "gs-largest-tree-root",
    "title": "Root of the Largest Tree",
    "difficulty": "Medium",
    "category": CATEGORY,
    "tags": ["trees", "graphs", "BFS", "hash map"],
    "entry": "largest_tree_root",
    "description": """
*Reported in Google phone screens.*

A forest is given as `relations`, where `[child, parent]` means `parent` is the direct parent of
`child`. The relations form a valid forest: no cycles, and every child has at most one parent.

A node that appears in `relations` but never as a child is the **root** of its tree. A tree's
size is the number of distinct nodes in it, root included. Return the root of the **largest**
tree; if several trees are equally large, return the **smallest** root id.

```
largest_tree_root([[2, 1], [3, 1], [4, 2], [5, 2], [6, 3], [7, 3], [9, 8]])   ->  1
largest_tree_root([[30, 1], [31, 1], [40, 32], [41, 32], [42, 31], [43, 44]])  ->  1
largest_tree_root([[15, 1], [16, 15], [17, 16], [18, 17], [10, 9], [8, 9], [7, 9]])  ->  1
```

In the first example the tree under 1 has 7 nodes (1 to 7) and the tree under 8 has 2.

`1 <= len(relations) <= 10^5`; ids are between 1 and 10^9. Trees can be one long chain.
""",
    "java_tip": """
- `Map<Integer, List<Integer>> children` → `defaultdict(list)`.
- `Set<Integer> isChild` → a set comprehension: `{child for child, _ in relations}`.
- Recursion on a chain of 100,000 nodes overflows Python's stack (about 1,000 frames): use a
  `deque` or a list as an explicit stack.
- `min(roots, key=lambda r: (-size[r], r))` picks the largest size, then the smallest id.
""",
    "starter": """def largest_tree_root(relations: list[list[int]]) -> int:
    pass
""",
    "solution": """from collections import defaultdict


def largest_tree_root(relations: list[list[int]]) -> int:
    children = defaultdict(list)
    for child, parent in relations:
        children[parent].append(child)
    is_child = {child for child, _ in relations}
    roots = {parent for _, parent in relations if parent not in is_child}

    def size(root: int) -> int:
        count, stack = 0, [root]
        while stack:  # iterative: a chain can be 100,000 deep
            node = stack.pop()
            count += 1
            stack.extend(children[node])
        return count

    sizes = {root: size(root) for root in roots}
    return min(sizes, key=lambda r: (-sizes[r], r))
""",
    "tests": [
        {"args": [[[2, 1], [3, 1], [4, 2], [5, 2], [6, 3], [7, 3], [9, 8]]], "expected": 1},
        {"args": [[[30, 1], [31, 1], [40, 32], [41, 32], [42, 31], [43, 44]]], "expected": 1},
        {"args": [[[15, 1], [16, 15], [17, 16], [18, 17], [10, 9], [8, 9], [7, 9]]], "expected": 1},
        {"args": [[[5, 9], [6, 2]]], "expected": 2, "label": "tie: the smallest root id"},
        {"args": [[[1, 10], [2, 10], [3, 20], [4, 20], [5, 4]]], "expected": 20},
        {"args": [[[7, 3]]], "expected": 3, "label": "one relation"},
        {"args": [[[2, 1000000000], [3, 999999999], [4, 3]]], "expected": 999999999, "label": "large ids"},
    ] + [
        {"args": [rel], "expected": _root_brute(rel), "label": "random forest, against walking up from every node"}
        for rel in (
            [[c, _rng.choice(range(1, c))] for c in _rng.sample(range(2, 40), m) if _rng.random() < 0.8]
            or [[2, 1]]
            for m in (4, 9, 15, 25, 30)
        )
    ] + [
        {"gen": "args = [[[i + 1, i] for i in range(1, 100_000)] + [[200_001, 200_000]]]\nexpected = 1",
         "label": "a chain of 100,000 nodes", "time_limit_ms": 2000},
        {"gen": "args = [[[i, 10**9 - (i % 3)] for i in range(1, 99_999)]]\nexpected = 10**9 - 2",
         "label": "three wide trees with sizes 33,334, 33,334 and 33,333: tie on size", "time_limit_ms": 2000},
    ],
    "followups": ["Detect invalid input: a cycle, or a child with two parents.",
                  "Solve it with union-find instead, without building child lists.",
                  "Return the depth of the deepest tree instead of the largest."],
    "editorial": """
**How to spot it:** parent links describe a forest; "roots" are the nodes that are never a
child, and "size of each tree" is a **traversal from each root** (or union-find over the links).

**Brute force:** for every node, follow parent links up to its root and count per root: O(n · h)
for trees of height h, which is O(n²) for one long chain.

**Idea:** build `children[parent]` lists and the set of nodes that are children. The roots are
parents that aren't children. Count each tree with an iterative DFS from its root: every node is
visited once overall. Pick the root with the largest size, smallest id on ties.

**Walkthrough** on `[[5, 9], [6, 2]]`:

```
children   {9: [5], 2: [6]}
is_child   {5, 6}
roots      {9, 2}
sizes      9 -> 2, 2 -> 2
answer     tie on size 2: smallest root, 2
```

**Steps:** `children` with `defaultdict(list)`; `is_child` set; roots = parents not in it;
`size(root)` with an explicit stack; `min(sizes, key=lambda r: (-sizes[r], r))`.

**Complexity:** O(n) time and space for n relations.

**Pitfalls:** recursion on a deep chain (RecursionError); treating every parent as a root (a
parent can be someone's child); breaking ties by the first root found instead of the smallest
id; counting relations instead of nodes (the root itself counts).

**Follow-ups:** validate the forest (a child with two parents, or a cycle, which shows up as
nodes no root reaches); union-find: union each child with its parent, keep sizes at the
representatives, then map each representative's set to its root; the deepest tree instead of
the largest (BFS by levels from each root).

**Python notes:** `min` with a tuple key `(-size, root)` replaces a manual comparison loop. A
set comprehension `{child for child, _ in relations}` unpacks each pair directly.
""",
}


# --------------------------------------------------------------------------- tokenization
TOKENS = {
    "id": "gs-tokenize",
    "title": "Longest-Match String Tokenization",
    "difficulty": "Medium",
    "category": CATEGORY,
    "tags": ["trie", "strings", "greedy"],
    "entry": "tokenize",
    "description": """
*Reported in Google phone screens.*

`dictionary` holds entries `"<key>:<id>"`: a token string and its identifier (keys are unique).
Split `text` into tokens from left to right:

- **Longest match:** at the current position, among the keys that start there, take the
  **longest** one.
- **Greedy:** consume it and continue right after it (never backtrack).
- **Literal:** if no key starts at the current position, emit that single character.

Return the tokens: a matched key becomes its `id`, a literal stays the character itself.

```
tokenize("applepiepear", ["app:10", "apple:20", "pie:30"])
->  ["20", "30", "p", "e", "a", "r"]

tokenize("acdebe", ["a:1", "b:2", "cd:3"])
->  ["1", "3", "e", "2", "e"]

tokenize("programmingprogrampropro",
         ["pro:1", "program:2", "programming:3", "gram:4", "ming:5", "pr:6", "og:7"])
->  ["3", "2", "1", "1"]
```

`text` has up to 10^5 characters; `dictionary` up to 10^4 entries, keys up to 100 characters.
Ids are digits, so the last `:` separates key and id.
""",
    "java_tip": """
- A trie node is a `dict` of children: `node = node.setdefault(ch, {})` walks or creates.
  Store the id under a key that can't be a character, like `node["#"] = id`, or use a small
  class.
- `entry.rsplit(":", 1)` splits on the last colon only.
- `"".join` isn't needed: the answer is a list of strings.
""",
    "starter": """def tokenize(text: str, dictionary: list[str]) -> list[str]:
    pass
""",
    "solution": """END = object()  # marks a node where a key ends (a key never equals this)


def tokenize(text: str, dictionary: list[str]) -> list[str]:
    trie: dict = {}
    for entry in dictionary:
        key, token_id = entry.rsplit(":", 1)
        node = trie
        for ch in key:
            node = node.setdefault(ch, {})
        node[END] = token_id

    tokens, i = [], 0
    while i < len(text):
        node, best, best_end = trie, None, i + 1
        for j in range(i, len(text)):
            node = node.get(text[j])
            if node is None:
                break
            if END in node:  # a complete key: remember the longest so far
                best, best_end = node[END], j + 1
        tokens.append(best if best is not None else text[i])
        i = best_end
    return tokens
""",
    "tests": [
        {"args": ["applepiepear", ["app:10", "apple:20", "pie:30"]], "expected": ["20", "30", "p", "e", "a", "r"]},
        {"args": ["acdebe", ["a:1", "b:2", "cd:3"]], "expected": ["1", "3", "e", "2", "e"]},
        {"args": ["programmingprogrampropro", ["pro:1", "program:2", "programming:3", "gram:4", "ming:5", "pr:6", "og:7"]],
         "expected": ["3", "2", "1", "1"]},
        {"args": ["hello", []], "expected": ["h", "e", "l", "l", "o"], "label": "empty dictionary"},
        {"args": ["abcab", ["abcd:1", "ab:2"]], "expected": ["2", "c", "2"],
         "label": "a longer key that fails halfway falls back to the longest complete one"},
        {"args": ["aaaa", ["a:1", "aa:2", "aaa:3"]], "expected": ["3", "1"], "label": "greedy, no backtracking"},
        {"args": ["xyz", ["xyz:007"]], "expected": ["007"], "label": "ids stay strings"},
    ] + [
        {"args": [t, d], "expected": _tokenize_brute(t, d), "label": "random, against trying every key"}
        for t, d in (
            ("".join(_rng.choice("ab") for _ in range(n)),
             [f"{key}:{i}" for i, key in enumerate(sorted({"".join(_rng.choice("abc") for _ in range(_rng.randint(1, 4)))
                                                            for _ in range(8)}))])
            for n in (5, 12, 20, 33, 50)
        )
    ] + [
        {"gen": "args = ['a' * 100_000, ['a' * 100 + ':1', 'a' * 99 + 'b:2']]\nexpected = ['1'] * 1000",
         "label": "100,000 characters, 100-character keys", "time_limit_ms": 3000},
        {"gen": "args = ['ab' * 50_000, [f'{\"ab\" * k}:{k}' for k in range(1, 51)]]\nexpected = ['50'] * 1000",
         "label": "many keys sharing prefixes", "time_limit_ms": 3000},
    ],
    "followups": ["The dictionary is too big for memory and lives on disk: what would you load, and how?",
                  "Choose tokens to minimize the number of tokens overall (no longer greedy: dynamic programming).",
                  "Many keys share prefixes: how much does the trie save over a set of keys?"],
    "editorial": """
**How to spot it:** "longest key that starts here" over a dictionary of strings is a **trie**:
walk the text from the current position down the trie and remember the last node where a key
ended.

**Brute force:** at each position, try every key with `text.startswith(key, i)` and keep the
longest: O(n · m · L) for m keys of length L. Better: put the keys in a set and try every length
from the longest down: O(n · L²), since each slice costs O(L).

**Idea:** build a trie of the keys, marking the node where each key ends with its id. At
position `i`, walk down the trie character by character. Every time the walk passes an end mark,
record it as the best match so far. When the walk falls off the trie, the last recorded match is
the longest key starting at `i`. If none, emit `text[i]` and move one step.

**Walkthrough** on `"abcab"` with `["abcd:1", "ab:2"]`:

```
i  walk            end marks passed   emit  next i
0  a, b, c, (d?)   "ab" ends at 2     2     2
2  c not in trie   none               c     3
3  a, b            "ab" ends at 5     2     5
```

At i = 0 the walk reaches `abc` but `abcd` needs a `d`: the walk stops and falls back to the
last complete key, `ab`.

**Steps:** build the trie with `setdefault`. Loop `i` over the text: walk `j` from `i`; on a
missing child stop; on an end mark record `(id, j + 1)`. Append the id or the literal; jump.

**Complexity:** building O(total key length). Tokenizing O(n · L) in the worst case (each walk
is at most L long), and usually much less.

**Pitfalls:** stopping at the first complete key (`app` instead of `apple`); returning the
deepest node reached instead of the deepest **complete** key (`abc` isn't a key); splitting
entries on the first colon if a key could contain one; recursion over the text (deep for long
inputs).

**Follow-ups:** a huge external dictionary (keep the top trie levels in memory, or shard keys by
prefix); minimum number of tokens (DP over positions, like word break, LeetCode 139); prefix
compression (a radix trie merges single-child chains).

**Python notes:** a nested dict is a perfectly good trie in an interview. A unique sentinel
object (`END = object()`) can't collide with any character key.
""",
}


# --------------------------------------------------------------------------- common BST value
_BST_CASES = []
for _n1, _n2 in ((5, 5), (8, 3), (12, 12), (20, 15), (3, 20)):
    _a = _rng.sample(range(-40, 40), _n1)
    _b = _rng.sample(range(-40, 40), _n2)
    _common = set(_a) & set(_b)
    _BST_CASES.append(([_bst_level_order(_a), _bst_level_order(_b)], max(_common) if _common else -1))

COMMON_BST = {
    "id": "gs-common-bst",
    "title": "Largest Value in Two BSTs",
    "difficulty": "Medium",
    "category": CATEGORY,
    "tags": ["BST", "iterators", "two pointers", "stack"],
    "entry": "largest_common",
    "structures": {"args": ["tree", "tree"]},
    "description": """
*Reported in Google phone screens and onsites.*

Given the roots of two binary search trees, return the **largest value that appears in both**,
or `-1` if they share no value.

```
       5                 6
      / \\               / \\
     3   8             2   9
    / \\   \\                /
   1   4   9              8

largest_common(root1, root2)   ->  9
```

Trees are given (and built for you) in LeetCode's level order: `[5, 3, 8, 1, 4, None, 9]` and
`[6, 2, 9, None, None, 8]`. Each tree has 1 to 10^5 nodes with distinct values in
`[-10^9, 10^9]`. Aim for O(h1 + h2) extra memory, where h is a tree's height.
""",
    "java_tip": """
- A `Deque<TreeNode>` stack → a plain list: `stack.append(node)`, `stack.pop()`, `stack[-1]`.
- A reverse in-order walk (right, node, left) visits a BST from largest to smallest.
- `TreeNode` is predefined, with `val`, `left`, `right`.
""",
    "starter": """# Predefined (like LeetCode):
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right

def largest_common(root1: TreeNode | None, root2: TreeNode | None) -> int:
    pass
""",
    "solution": """def _descending(root):
    \"\"\"Values of a BST from largest to smallest, keeping only one path on a stack.\"\"\"
    stack = []
    node = root
    while stack or node:
        while node:  # go as far right as possible
            stack.append(node)
            node = node.right
        node = stack.pop()
        yield node.val
        node = node.left


def largest_common(root1: TreeNode | None, root2: TreeNode | None) -> int:
    first, second = _descending(root1), _descending(root2)
    a, b = next(first, None), next(second, None)
    while a is not None and b is not None:
        if a == b:
            return a
        if a > b:
            a = next(first, None)  # a is too big to be in the second tree
        else:
            b = next(second, None)
    return -1
""",
    "tests": [
        {"args": [[5, 3, 8, 1, 4, None, 9], [6, 2, 9, None, None, 8]], "expected": 9},
        {"args": [[2, 1, 3], [5, 4, 6]], "expected": -1, "label": "nothing in common"},
        {"args": [[7], [7]], "expected": 7, "label": "one node each"},
        {"args": [[10, 5, 15], [5, 1, 6]], "expected": 5},
        {"args": [[0, -10, 10], [-5, -10, 0]], "expected": 0, "label": "zero and negatives"},
        {"args": [[-3, -7, -1], [-7, -9]], "expected": -7, "label": "negative common value"},
        {"args": [_bst_level_order([1, 2, 3, 4, 5]), _bst_level_order([5, 4, 3, 2, 1])], "expected": 5,
         "label": "skewed trees"},
    ] + [
        {"args": args, "expected": expected, "label": "random trees, against a set intersection"}
        for args, expected in _BST_CASES
    ] + [
        {"gen": "n = 2 ** 16 - 1\norder, queue = [], [(0, n)]\nfor lo, hi in queue:\n    if lo < hi:\n"
                "        mid = (lo + hi) // 2\n        order.append(mid)\n        queue += [(lo, mid), (mid + 1, hi)]\n"
                "args = [[2 * v for v in order], [2 * v + 1 if v != 12_345 else 2 * v for v in order]]\n"
                "expected = 24_690",
         "label": "65,535 nodes each, one common value deep inside", "time_limit_ms": 3000},
    ],
    "followups": ["Return all common values in descending order (keep both iterators going).",
                  "The smallest common value instead (forward in-order iterators).",
                  "One tree is tiny and the other huge: search the big tree for each small value, O(s · h)."],
    "editorial": """
**How to spot it:** two BSTs and "largest common value" is the **merge step of two sorted
lists**, run from the largest end: an in-order walk of a BST is sorted, and a reverse in-order
walk gives the values largest first.

**Brute force:** collect one tree's values in a set and scan the other for the largest member:
O(n1 + n2) time but O(n) extra memory. Fine to mention; the target memory is O(h).

**Idea:** iterate both trees from the largest value down with an explicit stack (the
"BST iterator" pattern, LeetCode 173, reversed). Compare the current values: equal means it's
the answer, since nothing larger was common. Otherwise the larger value can't be in the other
tree (every remaining value there is smaller), so advance that tree's iterator.

**Walkthrough** on the statement's trees (descending: `9, 8, 5, 4, 3, 1` and `9, 8, 6, 2`):

```
a  b  compare
9  9  equal: answer 9
```

With the second tree `[6, 2, 8]` instead (descending `8, 6, 2`):

```
a  b  compare
9  8  9 > 8: advance the first
8  8  equal: answer 8
```

**Steps:** a generator `_descending(root)`: push the right spine; pop, yield, move to the left
child, repeat. Then the two-pointer loop with `next(it, None)`; return -1 when one runs out.

**Complexity:** O(n1 + n2) time in the worst case (it stops at the first match), O(h1 + h2)
extra memory.

**Pitfalls:** recursion on a skewed tree of 10^5 nodes (RecursionError); a forward in-order walk
(finds the smallest common value first, then you must walk everything); advancing the smaller
value's iterator (skips the match).

**Follow-ups:** all common values, the smallest one, or the k-th largest common value: the same
merge; very different sizes: binary-search the big tree for each value of the small one.

**Python notes:** a generator function (`yield`) is a natural iterator: `next(gen, None)`
returns `None` when it's exhausted instead of raising `StopIteration`.
""",
}


# --------------------------------------------------------------------------- island perimeter
def _grid(rows, cols, density):
    return [["1" if _rng.random() < density else "0" for _ in range(cols)] for _ in range(rows)]


ISLAND = {
    "id": "gs-island-perimeter",
    "title": "Largest Island Perimeter",
    "difficulty": "Medium",
    "category": CATEGORY,
    "tags": ["grid", "DFS", "BFS", "graphs"],
    "entry": "max_island_perimeter",
    "description": """
*Reported in Google phone screens and onsites; a variation of LeetCode 200 ("Number of
Islands") and 463 ("Island Perimeter").*

`grid` is an m × n matrix of `"1"` (land) and `"0"` (water). Land cells connected up, down,
left or right form an island. Each land cell has four edges; an edge is part of its island's
**perimeter** when the cell on the other side is water or outside the grid.

Return the **largest perimeter** among all islands, or `0` if there is no land.

```
max_island_perimeter([["1", "1", "0", "0"],
                      ["1", "1", "0", "1"],
                      ["0", "0", "0", "1"]])   ->  8
```

The 2 × 2 island has perimeter 8; the vertical pair on the right has perimeter 6.

`1 <= m, n <= 300`.
""",
    "java_tip": """
- `int[][] DIRS` → a tuple of tuples: `((1, 0), (-1, 0), (0, 1), (0, -1))`.
- A `boolean[][] visited` → a set of `(r, c)` tuples, or overwrite visited land with `"0"` on a
  copy of the grid.
- `0 <= r < rows` chains comparisons like a math interval.
""",
    "starter": """def max_island_perimeter(grid: list[list[str]]) -> int:
    pass
""",
    "solution": """STEPS = ((1, 0), (-1, 0), (0, 1), (0, -1))


def max_island_perimeter(grid: list[list[str]]) -> int:
    rows, cols = len(grid), len(grid[0])

    def land(r: int, c: int) -> bool:
        return 0 <= r < rows and 0 <= c < cols and grid[r][c] == "1"

    seen = set()
    best = 0
    for r in range(rows):
        for c in range(cols):
            if not land(r, c) or (r, c) in seen:
                continue
            seen.add((r, c))
            stack, perimeter = [(r, c)], 0
            while stack:  # iterative DFS over one island
                cr, cc = stack.pop()
                for dr, dc in STEPS:
                    nr, nc = cr + dr, cc + dc
                    if not land(nr, nc):
                        perimeter += 1  # this edge faces water or the border
                    elif (nr, nc) not in seen:
                        seen.add((nr, nc))
                        stack.append((nr, nc))
            best = max(best, perimeter)
    return best
""",
    "tests": [
        {"args": [[["1", "1", "0", "0"], ["1", "1", "0", "1"], ["0", "0", "0", "1"]]], "expected": 8},
        {"args": [[["0", "0"], ["0", "0"]]], "expected": 0, "label": "no land"},
        {"args": [[["1"]]], "expected": 4, "label": "one cell"},
        {"args": [[["0", "1", "0", "0"], ["1", "1", "1", "0"], ["0", "1", "0", "0"], ["1", "1", "0", "0"]]],
         "expected": 16, "label": "LeetCode 463's example: one island"},
        {"args": [[["1", "0", "1", "1", "1", "1"]]], "expected": 10,
         "label": "a long thin island beats a single cell"},
        {"args": [[["1", "1", "1"], ["1", "0", "1"], ["1", "1", "1"]]], "expected": 16,
         "label": "a lake inside: its edges count too"},
        {"args": [[["1", "0"], ["0", "1"]]], "expected": 4, "label": "diagonal cells are separate islands"},
    ] + [
        {"args": [g], "expected": _perimeter_brute(g), "label": "random grid, against counting each island's edges"}
        for g in (_grid(r, c, d) for r, c, d in ((3, 4, 0.5), (5, 5, 0.6), (6, 7, 0.45), (8, 3, 0.7), (7, 9, 0.55)))
    ] + [
        {"gen": "args = [[['1'] * 300 for _ in range(300)]]\nexpected = 1200",
         "label": "300 × 300 of land: one island, deep DFS", "time_limit_ms": 3000},
        {"gen": "args = [[['1' if (r + c) % 2 == 0 else '0' for c in range(300)] for r in range(300)]]\nexpected = 4",
         "label": "45,000 one-cell islands", "time_limit_ms": 3000},
    ],
    "followups": ["Return the island with the largest area too (LeetCode 695), or both at once.",
                  "Count each island's perimeter without a traversal: 4 per land cell minus 2 per adjacent land pair.",
                  "The grid streams in row by row and doesn't fit in memory: union-find over two rows at a time."],
    "editorial": """
**How to spot it:** "islands" on a grid is a **flood fill** (DFS/BFS from each unvisited land
cell). The twist is the measure: instead of counting cells, count the **edges that face water
or the border** while you visit each cell.

**Brute force:** for every island, collect its cells, then for each cell check its four
neighbours. That's already O(m · n) overall: the "brute force" here is recounting islands from
every cell (O((m · n)²)), which the visited set avoids.

**Idea:** flood-fill each island once with an explicit stack. For each cell popped, look at its
four neighbours: a neighbour that isn't land (water or outside the grid) adds 1 to the
perimeter; an unvisited land neighbour is pushed. Keep the maximum over islands.

**Walkthrough** on the statement's grid, the 2 × 2 island:

```
cell    neighbours that aren't land    perimeter so far
(0, 0)  up, left                       2
(1, 0)  down, left                     4
(1, 1)  right, down                    6
(0, 1)  up, right                      8
```

The pair on the right: (1, 3) has up, left, right → 3; (2, 3) has left, right, down → 3.
Total 6. The maximum is 8.

**Steps:** `land(r, c)` checks bounds and `"1"`. Double loop over cells; on new land, mark it,
DFS with a stack, count non-land neighbours, then update `best`.

**Complexity:** O(m · n) time (each cell visited once, four neighbour checks each), O(m · n)
space for the visited set and stack.

**Pitfalls:** recursion on a 300 × 300 island (90,000 frames: RecursionError); counting an edge
between two land cells; marking cells visited when popped instead of when pushed (cells get
pushed twice, which is still correct here but slower); summing perimeters of all islands instead
of taking the max.

**Follow-ups:** area and perimeter together; the formula 4 · cells − 2 · shared edges (count
each pair of adjacent land cells once, e.g. only to the right and down); a streamed grid with
union-find over consecutive rows.

**Python notes:** a nested `land` function keeps the bounds check in one place. A set of tuples
as `seen` avoids changing the caller's grid.
""",
}


PROBLEMS = [TILT, DISTINCT, MEDIAN, ROOTS, TOKENS, COMMON_BST, ISLAND]
