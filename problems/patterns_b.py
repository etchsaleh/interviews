"""Patterns, part 2: two pointers, binary search, backtracking, tries, design, DP.

Same editorial format as part 1: how to spot it, brute force, idea, walkthrough, steps,
complexity, pitfalls, follow-ups, Python notes.
"""

PROBLEMS = [
    # ------------------------------------------------------------------ two pointers
    {
        "id": "three-sum",
        "title": "3Sum",
        "difficulty": "Medium",
        "category": "Patterns",
        "tags": ["two pointers", "sorting", "dedupe"],
        "entry": "three_sum",
        "compare": "unordered_nested",
        "description": """
Return every **distinct** triple of values `[a, b, c]` from `nums` (at different indices)
with `a + b + c == 0`. The order of triples, and of values inside a triple, doesn't matter,
but the same triple must not appear twice.

```
three_sum([-1, 0, 1, 2, -1, -4])  ->  [[-1, -1, 2], [-1, 0, 1]]
three_sum([0, 1, 1])              ->  []
three_sum([0, 0, 0, 0])           ->  [[0, 0, 0]]
```

Aim for O(n²); the large test has 1,500 numbers.
""",
        "java_tip": """
- `Arrays.sort(nums)` → `nums.sort()` (in place) or `sorted(nums)` (a copy).
- `List<List<Integer>>` → a list of lists: `result.append([a, b, c])`.
- A set of tuples dedupes for free, but skipping equal neighbours after sorting is what interviewers expect.
""",
        "starter": """def three_sum(nums: list[int]) -> list[list[int]]:
    pass
""",
        "solution": """def three_sum(nums: list[int]) -> list[list[int]]:
    nums = sorted(nums)
    triples = []
    for i, first in enumerate(nums):
        if first > 0:
            break
        if i and first == nums[i - 1]:
            continue
        lo, hi = i + 1, len(nums) - 1
        while lo < hi:
            total = first + nums[lo] + nums[hi]
            if total < 0:
                lo += 1
            elif total > 0:
                hi -= 1
            else:
                triples.append([first, nums[lo], nums[hi]])
                lo += 1
                while lo < hi and nums[lo] == nums[lo - 1]:
                    lo += 1
                hi -= 1
    return triples
""",
        "tests": [
            {"args": [[-1, 0, 1, 2, -1, -4]], "expected": [[-1, -1, 2], [-1, 0, 1]]},
            {"args": [[0, 1, 1]], "expected": []},
            {"args": [[0, 0, 0, 0]], "expected": [[0, 0, 0]], "label": "duplicates collapse"},
            {"args": [[-2, 0, 1, 1, 2]], "expected": [[-2, 0, 2], [-2, 1, 1]]},
            {"args": [[1, 2, -2, -1]], "expected": []},
            {"args": [[-4, -2, -2, -2, 0, 1, 2, 2, 2, 3, 3, 4, 4, 6, 6]],
             "expected": [[-4, -2, 6], [-4, 0, 4], [-4, 1, 3], [-4, 2, 2], [-2, -2, 4], [-2, 0, 2]]},
            {"gen": "import random\n"
                    "rng = random.Random(7)\n"
                    "nums = [rng.randint(-20_000, 20_000) for _ in range(1500)]\n"
                    "values = sorted(nums)\n"
                    "found = set()\n"
                    "for i in range(len(values)):\n"
                    "    seen = set()\n"
                    "    for j in range(i + 1, len(values)):\n"
                    "        need = -values[i] - values[j]\n"
                    "        if need in seen:\n"
                    "            found.add((values[i], need, values[j]))\n"
                    "        seen.add(values[j])\n"
                    "args = [nums]\nexpected = [list(t) for t in found]",
             "label": "1,500 random numbers (O(n³) is too slow)", "time_limit_ms": 3000},
        ],
        "followups": ["3Sum closest to a target (LeetCode 16): same loop, track the best |total - target|.",
                      "4Sum (LeetCode 18): one more outer loop around the same two-pointer core.",
                      "Two Sum on a sorted array: the inner loop on its own."],
        "editorial": """
**How to spot it:** "find pairs/triples with a given sum" plus "no duplicates" is
**sort, then two pointers**. Sorting makes duplicates adjacent (easy to skip) and makes the
sum move predictably when you move a pointer.

**Brute force:** three nested loops and a set of sorted tuples to dedupe. O(n³): about 560
million combinations for 1,500 numbers.

**Idea:** sort. Fix the first value `nums[i]`; now you need two values to the right summing to
`-nums[i]`. With `lo` at the left end and `hi` at the right end of that range: too small →
move `lo` right (bigger); too big → move `hi` left (smaller); equal → record and move both.
Each fixed `i` costs O(n), so O(n²) overall.

**Walkthrough** on `[-1, 0, 1, 2, -1, -4]` → sorted `[-4, -1, -1, 0, 1, 2]`:

```
i=0 (-4): lo/hi sums -4-1+2=-3 <0 ... never reaches 0           (no triple)
i=1 (-1): lo=-1 hi=2 -> 0 record [-1,-1,2]; lo=0 hi=1 -> 0 record [-1,0,1]
i=2 (-1): same as previous value -> skip
i=3 (0):  lo=1 hi=2 -> 3 >0, hi-- -> lo==hi stop
i=4 (1):  1 > 0 -> break (three positives can't sum to 0)
```

**Steps:** sort; for each `i`: break if `nums[i] > 0`; skip if equal to the previous first
value; two pointers over `i+1 .. n-1`; after recording a triple, move `lo` past equal values.

**Complexity:** O(n²) time, O(n) for the sorted copy (O(1) extra if you sort in place).

**Pitfalls:** duplicates in the output (skip equal first values *and* equal `lo` values after a
hit); forgetting to move a pointer after recording (infinite loop); skipping duplicates
*before* using the first occurrence (`[-1, -1, 2]` needs both -1s).

**Follow-ups:** 3Sum closest keeps `best = min(best, total, key=lambda t: abs(t - target))`.
k-Sum generalises by recursing down to the 2-pointer case.

**Python notes:** `if i and first == nums[i - 1]` uses `i` as a boolean (0 is falsy) to avoid
looking at `nums[-1]`, which in Python silently wraps to the last element.
""",
    },
    {
        "id": "trapping-rain-water",
        "title": "Trapping Rain Water",
        "difficulty": "Hard",
        "category": "Patterns",
        "tags": ["two pointers", "prefix max", "array"],
        "entry": "trap",
        "description": """
`heights[i]` is the height of a bar of width 1. After it rains, how many units of water are
trapped between the bars?

```
trap([0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1])  ->  6
trap([4, 2, 0, 3, 2, 5])                    ->  9

          #
      #~~~##~#            (~ is water)
  #~~##~######
```
""",
        "java_tip": """
- `Math.max` → `max`; `int[] left = new int[n]` → `[0] * n`.
- `itertools.accumulate(heights, max)` builds a running-max list in one line.
""",
        "starter": """def trap(heights: list[int]) -> int:
    pass
""",
        "solution": """def trap(heights: list[int]) -> int:
    lo, hi = 0, len(heights) - 1
    left_max = right_max = water = 0
    while lo < hi:
        if heights[lo] < heights[hi]:
            left_max = max(left_max, heights[lo])
            water += left_max - heights[lo]
            lo += 1
        else:
            right_max = max(right_max, heights[hi])
            water += right_max - heights[hi]
            hi -= 1
    return water
""",
        "tests": [
            {"args": [[0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1]], "expected": 6},
            {"args": [[4, 2, 0, 3, 2, 5]], "expected": 9},
            {"args": [[]], "expected": 0},
            {"args": [[3]], "expected": 0},
            {"args": [[1, 2, 3, 4]], "expected": 0, "label": "rising: nothing holds water"},
            {"args": [[5, 0, 5]], "expected": 5},
            {"args": [[2, 0, 0, 0, 1]], "expected": 3, "label": "limited by the lower wall"},
            {"gen": "n = 50_000\n"
                    "args = [list(range(n, 0, -1)) + list(range(1, n + 1))]\n"
                    "expected = 2 * sum(n - h for h in range(1, n + 1))",
             "label": "a 100,000-bar valley (O(n²) is too slow)", "time_limit_ms": 1500},
        ],
        "followups": ["Do it with two prefix arrays (left max and right max) first, then reduce to O(1) space.",
                      "Solve it with a monotonic stack, filling water layer by layer.",
                      "Trapping Rain Water II (a 2-D grid): a heap of boundary cells, Dijkstra style."],
        "editorial": """
**How to spot it:** the water above bar `i` is `min(tallest bar to its left, tallest bar to
its right) - heights[i]`. Any problem whose answer at `i` depends on "best to the left" and
"best to the right" can be solved with prefix/suffix arrays, and often with two pointers.

**Brute force:** for every bar, scan left and right for the maxima. O(n²): 10¹⁰ steps on the
large test.

**Idea (two arrays):** precompute `left_max[i]` and `right_max[i]` in two passes, then sum
`min(left_max[i], right_max[i]) - heights[i]`. O(n) time and O(n) space. Say this first: it's
the clearest correct answer.

**Idea (two pointers):** walk inwards from both ends. If `heights[lo] < heights[hi]`, then the
right side already has a wall at least `heights[hi]`, which is taller than anything that limits
`lo` from the left... so the water at `lo` is decided by `left_max` alone. Add it and move
`lo`. Symmetrically for `hi`.

**Walkthrough** on `[4, 2, 0, 3, 2, 5]`:

```
lo hi  h[lo] h[hi]  move   left_max right_max  water added
0  5   4     5      lo     4        0          0
1  5   2     5      lo     4                   2
2  5   0     5      lo     4                   4
3  5   3     5      lo     4                   1
4  5   2     5      lo     4                   2     total 9
```

**Steps:** pointers at both ends, both maxima at 0; while `lo < hi`, process the **lower**
side: update its max, add `max - height`, move it inwards.

**Complexity:** O(n) time, O(1) space.

**Pitfalls:** processing the taller side (its water depends on the unseen middle); treating
`max(...)` of both sides as the water level instead of the `min`.

**Follow-ups:** the monotonic-stack version computes water in horizontal layers when a bar
taller than the stack top arrives. The 2-D version pushes all border cells into a min-heap
and always expands from the lowest wall.

**Python notes:** the two-array version is three lines:
`left = list(accumulate(h, max))`, `right = list(accumulate(reversed(h), max))[::-1]`,
`sum(min(a, b) - x for a, b, x in zip(left, right, h))`.
""",
    },

    # ------------------------------------------------------------------ binary search
    {
        "id": "search-rotated-array",
        "title": "Search in a Rotated Sorted Array",
        "difficulty": "Medium",
        "category": "Patterns",
        "tags": ["binary search", "array"],
        "entry": "search",
        "description": """
A sorted array of **distinct** integers was rotated at an unknown point, for example
`[0, 1, 2, 4, 5, 6, 7]` became `[4, 5, 6, 7, 0, 1, 2]`. Return the index of `target`, or -1.
It must be O(log n): the large tests count how many elements you read.

```
search([4, 5, 6, 7, 0, 1, 2], 0)  ->  4
search([4, 5, 6, 7, 0, 1, 2], 3)  ->  -1
search([1], 1)                    ->  0
```
""",
        "java_tip": """
- `int mid = lo + (hi - lo) / 2` → `mid = (lo + hi) // 2`: Python ints don't overflow.
- `//` is integer division; `/` always returns a float.
- `bisect` only works on fully sorted data, so here you write the loop yourself.
""",
        "starter": """def search(nums: list[int], target: int) -> int:
    pass
""",
        "solution": """def search(nums: list[int], target: int) -> int:
    lo, hi = 0, len(nums) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        value = nums[mid]
        if value == target:
            return mid
        first, last = nums[lo], nums[hi]
        if first <= value:  # the left half lo..mid is sorted
            if first <= target < value:
                hi = mid - 1
            else:
                lo = mid + 1
        elif value < target <= last:  # the right half mid..hi is sorted
            lo = mid + 1
        else:
            hi = mid - 1
    return -1
""",
        "tests": [
            {"args": [[4, 5, 6, 7, 0, 1, 2], 0], "expected": 4},
            {"args": [[4, 5, 6, 7, 0, 1, 2], 3], "expected": -1},
            {"args": [[1], 0], "expected": -1},
            {"args": [[1], 1], "expected": 0},
            {"args": [[3, 1], 1], "expected": 1},
            {"args": [[5, 1, 3], 5], "expected": 0},
            {"args": [[1, 2, 3, 4, 5], 4], "expected": 3, "label": "not rotated"},
            {"args": [[6, 7, 1, 2, 3, 4, 5], 7], "expected": 1},
            {"gen": "from practice_helpers import ProbedList\n"
                    "n, k = 1_000_000, 700_001\n"
                    "args = [ProbedList(list(range(k, n)) + list(range(k)), max_reads=200), 123_456]\n"
                    "expected = n - k + 123_456",
             "label": "a million values, at most 200 reads", "time_limit_ms": 2000},
            {"gen": "from practice_helpers import ProbedList\n"
                    "n, k = 1_000_000, 3\n"
                    "args = [ProbedList(list(range(k, n)) + list(range(k)), max_reads=200), -5]\n"
                    "expected = -1",
             "label": "missing value, at most 200 reads", "time_limit_ms": 2000},
        ],
        "followups": ["Find the minimum of a rotated array (LeetCode 153).",
                      "Duplicates allowed (LeetCode 81): why does the worst case become O(n)?",
                      "Find the rotation point first, then run an ordinary binary search on one side."],
        "editorial": """
**How to spot it:** "sorted" (even partly) plus "O(log n)" means binary search. The twist is
deciding which half to keep when the array isn't fully sorted.

**Brute force:** `nums.index(target)` or a loop: O(n). The large tests allow 200 reads out of
a million.

**Idea:** cut the range at `mid`. A rotation breaks sortedness in only one place, so at least
one of the halves `lo..mid` and `mid..hi` is sorted, and you can tell which by comparing
`nums[lo]` with `nums[mid]`. In the sorted half, checking whether `target` lies inside is a
simple range check: if it does, keep that half, otherwise keep the other one.

**Walkthrough** on `[4, 5, 6, 7, 0, 1, 2]`, target 0:

```
lo hi mid  nums[mid]  sorted half       target inside?   keep
0  6  3    7          left [4..7]       no               right: lo = 4
4  6  5    1          left [0..1]       0 <= 0 < 1 yes    left: hi = 4
4  4  4    0          found -> 4
```

**Steps:** `while lo <= hi`: compute `mid`; return if found; if `nums[lo] <= nums[mid]` the
left half is sorted: keep it when `nums[lo] <= target < nums[mid]`, else go right. Otherwise
the right half is sorted: keep it when `nums[mid] < target <= nums[hi]`, else go left.

**Complexity:** O(log n) time, O(1) space.

**Pitfalls:** `<` instead of `<=` in `nums[lo] <= nums[mid]` (when `lo == mid`, the one-element
left half is sorted); mixing up which ends are inclusive in the range checks; slicing
(`nums[mid:]`), which copies O(n) elements per step.

**Follow-ups:** with duplicates, `nums[lo] == nums[mid] == nums[hi]` tells you nothing; shrink
both ends by one, which degrades to O(n) on inputs like `[1, 1, 1, 1, 0, 1, 1]`.

**Python notes:** no overflow worries, so `(lo + hi) // 2` is fine.
""",
    },

    # ------------------------------------------------------------------ backtracking
    {
        "id": "subsets",
        "title": "Subsets",
        "difficulty": "Medium",
        "category": "Patterns",
        "tags": ["backtracking", "recursion", "bitmask"],
        "entry": "subsets",
        "compare": "unordered_nested",
        "description": """
Return every subset (the power set) of a list of **distinct** integers, in any order.

```
subsets([1, 2, 3])  ->  [[], [1], [2], [3], [1, 2], [1, 3], [2, 3], [1, 2, 3]]
subsets([0])        ->  [[], [0]]
```
""",
        "java_tip": """
- `new ArrayList<>(path)` (copy before storing) → `path[:]` or `list(path)`.
- A nested `def` can read the outer function's variables, so there's no need to pass `result` around.
- `itertools.combinations(nums, k)` exists, but interviewers want to see the recursion.
""",
        "starter": """def subsets(nums: list[int]) -> list[list[int]]:
    pass
""",
        "solution": """def subsets(nums: list[int]) -> list[list[int]]:
    result, path = [], []

    def choose(start: int) -> None:
        result.append(path[:])
        for i in range(start, len(nums)):
            path.append(nums[i])
            choose(i + 1)
            path.pop()

    choose(0)
    return result
""",
        "tests": [
            {"args": [[1, 2, 3]], "expected": [[], [1], [2], [3], [1, 2], [1, 3], [2, 3], [1, 2, 3]]},
            {"args": [[0]], "expected": [[], [0]]},
            {"args": [[]], "expected": [[]]},
            {"args": [[5, -1]], "expected": [[], [5], [-1], [5, -1]]},
            {"gen": "import itertools\n"
                    "nums = list(range(15))\n"
                    "args = [nums]\n"
                    "expected = [list(c) for k in range(16) for c in itertools.combinations(nums, k)]",
             "label": "15 numbers: 32,768 subsets", "time_limit_ms": 2000},
        ],
        "followups": ["The input has duplicates (LeetCode 90): sort, and skip a value equal to the previous one at the same depth.",
                      "Do it with bitmasks: subset `mask` contains nums[i] when bit i is set.",
                      "Permutations (LeetCode 46): the same template, with a 'used' set instead of a start index."],
        "editorial": """
**How to spot it:** "all subsets / combinations / permutations" asks you to enumerate, and the
output itself is exponential. That's **backtracking**: build a candidate step by step, record
it, undo the last step, try the next option.

**Brute force:** there's nothing slower to compare against: the answer has 2ⁿ subsets, so
any correct solution is O(n·2ⁿ). The question is about writing the enumeration cleanly.

**Idea:** `choose(start)` records the current `path`, then tries adding each remaining number
`nums[i]` for `i >= start`, recursing with `i + 1` so each subset is built in index order
(which is what prevents duplicates like `[2, 1]` and `[1, 2]`).

**Walkthrough** on `[1, 2, 3]` (each line is a recorded path):

```
[]
  [1]
    [1, 2]
      [1, 2, 3]
    [1, 3]
  [2]
    [2, 3]
  [3]
```

**Steps:** `result, path = [], []`; in `choose(start)`: append a **copy** of `path`; for
`i in range(start, n)`: append `nums[i]`, recurse on `i + 1`, pop.

**Complexity:** O(n·2ⁿ) time (2ⁿ subsets, each copied in O(n)), O(n) recursion depth plus the
output.

**Pitfalls:** `result.append(path)` without copying: every entry is the same list, which ends
up empty. Recursing with `start + 1` instead of `i + 1` creates duplicates.

**Follow-ups:** with duplicate values, sort first and skip `nums[i] == nums[i - 1]` when
`i > start`. The iterative version: `result = [[]]`; for each `x`:
`result += [s + [x] for s in result]`.

**Python notes:** `path[:]` copies a list; `path.pop()` undoes `path.append(...)` in O(1).
""",
    },
    {
        "id": "combination-sum",
        "title": "Combination Sum",
        "difficulty": "Medium",
        "category": "Patterns",
        "tags": ["backtracking", "pruning"],
        "entry": "combination_sum",
        "compare": "unordered_nested",
        "description": """
Given **distinct** positive `candidates` and a `target`, return every combination of candidates
summing to `target`. Each candidate may be used **any number of times**. Two combinations are
the same if they use the same numbers the same number of times.

```
combination_sum([2, 3, 6, 7], 7)  ->  [[2, 2, 3], [7]]
combination_sum([2, 3, 5], 8)     ->  [[2, 2, 2, 2], [2, 3, 3], [3, 5]]
combination_sum([2], 1)           ->  []
```
""",
        "java_tip": """
- Same template as Subsets; the difference is recursing with `i` (reuse allowed) rather than `i + 1`.
- `break` out of a loop over sorted candidates as soon as one is too big.
""",
        "starter": """def combination_sum(candidates: list[int], target: int) -> list[list[int]]:
    pass
""",
        "solution": """def combination_sum(candidates: list[int], target: int) -> list[list[int]]:
    candidates = sorted(candidates)
    result, path = [], []

    def choose(start: int, remaining: int) -> None:
        if remaining == 0:
            result.append(path[:])
            return
        for i in range(start, len(candidates)):
            value = candidates[i]
            if value > remaining:
                break
            path.append(value)
            choose(i, remaining - value)
            path.pop()

    choose(0, target)
    return result
""",
        "tests": [
            {"args": [[2, 3, 6, 7], 7], "expected": [[2, 2, 3], [7]]},
            {"args": [[2, 3, 5], 8], "expected": [[2, 2, 2, 2], [2, 3, 3], [3, 5]]},
            {"args": [[2], 1], "expected": []},
            {"args": [[1], 2], "expected": [[1, 1]]},
            {"args": [[7, 3, 2], 18], "expected": [[2, 2, 2, 2, 2, 2, 2, 2, 2], [2, 2, 2, 2, 2, 2, 3, 3],
                                                    [2, 2, 2, 2, 3, 7], [2, 2, 2, 3, 3, 3, 3], [2, 2, 7, 7],
                                                    [2, 3, 3, 3, 7], [3, 3, 3, 3, 3, 3]],
             "label": "unsorted candidates"},
            {"gen": "def count(cands, target):\n"
                    "    ways = [[] for _ in range(target + 1)]\n"
                    "    ways[0] = [[]]\n"
                    "    for c in cands:\n"
                    "        for t in range(c, target + 1):\n"
                    "            ways[t] += [w + [c] for w in ways[t - c]]\n"
                    "    return ways[target]\n"
                    "cands = [5, 7, 11, 13, 17, 19, 23, 29, 31]\n"
                    "args = [cands, 120]\nexpected = count(cands, 120)",
             "label": "target 120 with nine primes", "time_limit_ms": 2000},
        ],
        "followups": ["Each candidate used at most once, with duplicates in the input (LeetCode 40).",
                      "Count the combinations instead of listing them: that's Coin Change II, a DP.",
                      "Combinations of exactly k numbers from 1..9 (LeetCode 216)."],
        "editorial": """
**How to spot it:** "list every combination that sums to X" is backtracking (listing means
exponential output). If it asked only for the *number* of ways or the *fewest* items, it would
be DP instead (see Coin Change).

**Brute force:** generate every multiset of candidates up to the target and keep the ones
that sum to it, or recurse without an order constraint and dedupe with a set of sorted tuples.
Both explore the same combination many times in different orders.

**Idea:** build each combination in non-decreasing candidate order. `choose(start,
remaining)` may only pick candidates from index `start` on; recursing with the **same** `i`
allows reuse, and never going back to smaller indices prevents `[3, 2, 2]` duplicating
`[2, 2, 3]`. Sorting first lets you `break` as soon as a candidate exceeds `remaining`.

**Walkthrough** on `[2, 3, 6, 7]`, target 7:

```
[2] rem 5 -> [2,2] rem 3 -> [2,2,2] rem 1 -> every candidate > 1: break
                         -> [2,2,3] rem 0 -> record
          -> [2,3] rem 2 -> 3 > 2: break
[3] rem 4 -> [3,3] rem 1 -> break
[6] rem 1 -> break
[7] rem 0 -> record
```

**Steps:** sort; `choose(0, target)`; record at `remaining == 0`; loop `i` from `start`,
break when `candidates[i] > remaining`, else append, recurse with `(i, remaining - value)`,
pop.

**Complexity:** exponential in the worst case: O(N^(T/m)) where T is the target and m the
smallest candidate. Pruning keeps it practical.

**Pitfalls:** recursing with `i + 1` (forbids reuse) or `0` (creates permutations); forgetting
to copy `path`; not sorting before using `break`.

**Follow-ups:** with a "use once" rule and duplicate inputs, recurse with `i + 1` and skip
`candidates[i] == candidates[i - 1]` when `i > start`.

**Python notes:** a nested function closes over `result`, `path` and `candidates`; no `self`,
no extra parameters.
""",
    },
    {
        "id": "word-search",
        "title": "Word Search",
        "difficulty": "Medium",
        "category": "Patterns",
        "tags": ["backtracking", "grid", "DFS"],
        "entry": "exist",
        "description": """
Return `True` if `word` can be spelled by a path of horizontally or vertically adjacent cells
in the grid, using each cell at most once.

```
board = [["A", "B", "C", "E"],
         ["S", "F", "C", "S"],
         ["A", "D", "E", "E"]]

exist(board, "ABCCED")  ->  True
exist(board, "SEE")     ->  True
exist(board, "ABCB")    ->  False   (B would be used twice)
```
""",
        "java_tip": """
- `char[][] board` → a list of lists of 1-character strings; `board[r][c]`.
- Mark a visited cell in place (`board[r][c] = "#"`) and restore it afterwards, or keep a set of (r, c).
- `collections.Counter` counts letters in one line, which makes a cheap pre-check.
""",
        "starter": """def exist(board: list[list[str]], word: str) -> bool:
    pass
""",
        "solution": """from collections import Counter


def exist(board: list[list[str]], word: str) -> bool:
    rows, cols = len(board), len(board[0])
    available = Counter(ch for row in board for ch in row)
    if any(available[ch] < n for ch, n in Counter(word).items()):
        return False
    if available[word[0]] > available[word[-1]]:
        word = word[::-1]  # start from the rarer end: fewer starting points

    def dfs(r: int, c: int, i: int) -> bool:
        if board[r][c] != word[i]:
            return False
        if i == len(word) - 1:
            return True
        board[r][c] = "#"
        found = any(
            0 <= nr < rows and 0 <= nc < cols and dfs(nr, nc, i + 1)
            for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1))
        )
        board[r][c] = word[i]
        return found

    return any(dfs(r, c, 0) for r in range(rows) for c in range(cols))
""",
        "tests": [
            {"args": [[["A", "B", "C", "E"], ["S", "F", "C", "S"], ["A", "D", "E", "E"]], "ABCCED"], "expected": True},
            {"args": [[["A", "B", "C", "E"], ["S", "F", "C", "S"], ["A", "D", "E", "E"]], "SEE"], "expected": True},
            {"args": [[["A", "B", "C", "E"], ["S", "F", "C", "S"], ["A", "D", "E", "E"]], "ABCB"], "expected": False},
            {"args": [[["A"]], "A"], "expected": True},
            {"args": [[["A", "B"]], "BA"], "expected": True},
            {"args": [[["A", "A"]], "AAA"], "expected": False, "label": "can't reuse a cell"},
            {"args": [[["C", "A", "A"], ["A", "A", "A"], ["B", "C", "D"]], "AAB"], "expected": True},
            {"gen": "args = [[['A'] * 6 for _ in range(6)], 'A' * 20 + 'B']\nexpected = False",
             "label": "6x6 of A, word ends in B: prune first", "time_limit_ms": 1000},
            {"gen": "board = [['A'] * 6 for _ in range(6)]\nboard[5][5] = 'B'\n"
                    "args = [board, 'A' * 14 + 'B']\nexpected = True",
             "label": "the rare letter is last: search from it", "time_limit_ms": 1000},
        ],
        "followups": ["Find every word from a dictionary in the grid (Word Search II, LeetCode 212): put the words in a trie.",
                      "What is the worst-case complexity, and which inputs hit it?"],
        "editorial": """
**How to spot it:** "a path through a grid using each cell once" is DFS with **backtracking**:
mark a cell when you step on it, unmark it when you come back.

**Brute force:** that DFS on its own is the standard answer. It's exponential in the worst
case: an all-`A` grid and a word ending in a missing letter explores every self-avoiding path.
The pruning below is what turns that test from minutes into microseconds.

**Idea:** start a DFS from every cell. `dfs(r, c, i)` succeeds if this cell matches `word[i]`
and some neighbour continues with `i + 1`. Overwrite the cell with `#` while it's on the
current path, so it can't be reused, and restore it on the way back.

**Pruning:** (1) count letters first: if the grid has fewer of some letter than the word
needs, return `False` immediately. (2) If the word's last letter is rarer than its first,
search for the reversed word, which starts from fewer cells.

**Walkthrough** for "SEE" on the example board:

```
start (1,3) 'S' matches -> mark
  (2,3) 'E' matches     -> mark
    (2,2) 'E' matches, last letter -> True
```

**Steps:** pre-check counts; maybe reverse; `dfs` checks the letter, returns at the last
index, marks, tries four neighbours in bounds, restores, returns.

**Complexity:** O(R·C·3^L) time in the worst case (after the first step each cell has at most
three unvisited neighbours), O(L) recursion depth.

**Pitfalls:** forgetting to restore the cell (later starts see `#`); restoring only on failure;
checking bounds after indexing (`board[-1]` silently wraps around in Python).

**Follow-ups:** many words at once: insert them into a trie and walk the trie alongside the
DFS, so shared prefixes are explored once (see Implement a Trie).

**Python notes:** `any(...)` over a generator stops at the first `True`, like a short-circuit
`||` chain; `word[::-1]` reverses a string.
""",
    },

    # ------------------------------------------------------------------ tries
    {
        "id": "implement-trie",
        "title": "Implement a Trie",
        "difficulty": "Medium",
        "category": "Patterns",
        "tags": ["trie", "design", "dict"],
        "entry": "Trie",
        "mode": "class",
        "description": """
Implement a prefix tree with:

- `insert(word)` adds a word.
- `search(word)` returns `True` if that exact word was inserted.
- `starts_with(prefix)` returns `True` if any inserted word starts with `prefix`.

```python
t = Trie()
t.insert("apple")
t.search("apple")      # True
t.search("app")        # False
t.starts_with("app")   # True
t.insert("app")
t.search("app")        # True
```
""",
        "java_tip": """
- `TrieNode[] children = new TrieNode[26]` → a dict per node: `node.setdefault(ch, {})`.
- A sentinel key such as `"$"` (or `END = object()`) can mark the end of a word in the same dict.
- Methods are snake_case: `starts_with`, not `startsWith`.
""",
        "starter": """class Trie:
    def __init__(self):
        pass

    def insert(self, word: str) -> None:
        pass

    def search(self, word: str) -> bool:
        pass

    def starts_with(self, prefix: str) -> bool:
        pass
""",
        "solution": """class Trie:
    END = "$"

    def __init__(self):
        self.root = {}

    def insert(self, word: str) -> None:
        node = self.root
        for ch in word:
            node = node.setdefault(ch, {})
        node[self.END] = True

    def _walk(self, text: str) -> dict | None:
        node = self.root
        for ch in text:
            node = node.get(ch)
            if node is None:
                return None
        return node

    def search(self, word: str) -> bool:
        node = self._walk(word)
        return node is not None and self.END in node

    def starts_with(self, prefix: str) -> bool:
        return self._walk(prefix) is not None
""",
        "tests": [
            {"args": [["Trie", "insert", "search", "search", "starts_with", "insert", "search"],
                      [[], ["apple"], ["apple"], ["app"], ["app"], ["app"], ["app"]]],
             "expected": [None, None, True, False, True, None, True]},
            {"args": [["Trie", "insert", "insert", "search", "search", "starts_with", "starts_with"],
                      [[], ["car"], ["cart"], ["ca"], ["cart"], ["carts"], ["c"]]],
             "expected": [None, None, None, False, True, False, True]},
            {"args": [["Trie", "search", "starts_with"], [[], ["a"], [""]]],
             "expected": [None, False, True], "label": "empty trie; every word starts with ''"},
            {"gen": "import random\n"
                    "rng = random.Random(3)\n"
                    "words = [''.join(rng.choice('abcde') for _ in range(rng.randint(4, 12))) for _ in range(20_000)]\n"
                    "probes = [''.join(rng.choice('abcde') for _ in range(8)) for _ in range(20_000)]\n"
                    "stored = set(words)\n"
                    "prefixes = {w[:i] for w in words for i in range(len(w) + 1)}\n"
                    "ops = ['Trie'] + ['insert'] * len(words) + ['search', 'starts_with'] * len(probes)\n"
                    "arguments = [[]] + [[w] for w in words] + [x for p in probes for x in ([p], [p[:5]])]\n"
                    "expected = [None] * (len(words) + 1) + [x for p in probes for x in (p in stored, p[:5] in prefixes)]\n"
                    "args = [ops, arguments]",
             "label": "20,000 words, 40,000 queries", "time_limit_ms": 3000},
        ],
        "followups": ["Add delete(word), removing nodes nobody else uses.",
                      "Return the top 3 completions for a prefix (see Search Suggestions).",
                      "Support '.' as a one-character wildcard in search (LeetCode 211)."],
        "editorial": """
**How to spot it:** many strings and questions about **prefixes** (autocomplete, "does any word
start with", word games on a grid) point to a trie.

**Brute force:** keep a `set` of words. `search` is O(L), but `starts_with` scans every word:
O(N·L) per query. With 20,000 words and 20,000 prefix queries, that's 400 million comparisons.

**Idea:** a tree whose edges are letters. A word is a path from the root; every prefix of every
word is a path too. Mark the node where a word ends, so "app" isn't reported as a word just
because "apple" was inserted.

**Walkthrough** after `insert("app")` and `insert("apple")` (`$` marks a word end):

```
root
 └ a
   └ p
     └ p  $
       └ l
         └ e  $
search("app")       -> walk a,p,p; $ present  -> True
search("appl")      -> walk a,p,p,l; no $     -> False
starts_with("appl") -> walk succeeds           -> True
```

**Steps:** each node is a dict from letter to child; `insert` walks with `setdefault`, creating
nodes; a shared `_walk(text)` returns the final node or `None`; `search` also checks the end
marker.

**Complexity:** O(L) time per operation (L = word length), O(total characters) space.

**Pitfalls:** treating "the path exists" as "the word exists"; using an end marker that could
clash with a real character (`"$"` is safe for lowercase words; `object()` is safe for any).

**Follow-ups:** delete: walk down, remove the marker, then remove childless nodes on the way
back up. Wildcard search: at a `.`, recurse into every child.

**Python notes:** `node = node.setdefault(ch, {})` is the one-line "get or create" idiom;
`dict.get` returns `None` for a missing key instead of raising `KeyError`.
""",
    },
    {
        "id": "search-suggestions",
        "title": "Search Suggestions",
        "difficulty": "Medium",
        "category": "Patterns",
        "tags": ["sorting", "binary search", "trie", "autocomplete"],
        "entry": "suggested_products",
        "description": """
As a user types `search_word` one character at a time, show up to **three** product names
that start with what's been typed so far, smallest first in alphabetical order. Return one
list per typed prefix.

```
suggested_products(["mobile", "mouse", "moneypot", "monitor", "mousepad"], "mouse") ->
[["mobile", "moneypot", "monitor"],      # "m"
 ["mobile", "moneypot", "monitor"],      # "mo"
 ["mouse", "mousepad"],                  # "mou"
 ["mouse", "mousepad"],                  # "mous"
 ["mouse", "mousepad"]]                  # "mouse"
```
""",
        "java_tip": """
- `Collections.binarySearch` → `bisect.bisect_left(sorted_list, prefix)`: the first index whose value is >= prefix.
- `s.startsWith(p)` → `s.startswith(p)`.
- Slicing past the end is safe: `items[i:i + 3]` never raises.
""",
        "starter": """def suggested_products(products: list[str], search_word: str) -> list[list[str]]:
    pass
""",
        "solution": """from bisect import bisect_left


def suggested_products(products: list[str], search_word: str) -> list[list[str]]:
    products = sorted(products)
    result, prefix = [], ""
    for ch in search_word:
        prefix += ch
        start = bisect_left(products, prefix)
        result.append([p for p in products[start:start + 3] if p.startswith(prefix)])
    return result
""",
        "tests": [
            {"args": [["mobile", "mouse", "moneypot", "monitor", "mousepad"], "mouse"],
             "expected": [["mobile", "moneypot", "monitor"], ["mobile", "moneypot", "monitor"],
                          ["mouse", "mousepad"], ["mouse", "mousepad"], ["mouse", "mousepad"]]},
            {"args": [["havana"], "havana"], "expected": [["havana"]] * 6},
            {"args": [["bags", "baggage", "banner", "box", "cloths"], "bags"],
             "expected": [["baggage", "bags", "banner"], ["baggage", "bags", "banner"], ["baggage", "bags"], ["bags"]]},
            {"args": [["havana"], "tatiana"], "expected": [[], [], [], [], [], [], []], "label": "no matches"},
            {"args": [["apple", "apple", "app"], "ap"], "expected": [["app", "apple", "apple"], ["app", "apple", "apple"]],
             "label": "duplicates count"},
            {"gen": "import random\n"
                    "rng = random.Random(5)\n"
                    "products = [''.join(rng.choice('abc') for _ in range(12)) for _ in range(30_000)]\n"
                    "word = 'abcabcabcabc' * 20\n"
                    "ordered = sorted(products)\n"
                    "expected = [[p for p in ordered if p.startswith(word[:i])][:3] for i in range(1, 13)]\n"
                    "expected += [[] for _ in range(len(word) - 12)]\n"
                    "args = [products, word]",
             "label": "30,000 products, a 240-character search", "time_limit_ms": 2000},
        ],
        "followups": ["Build it with a trie whose nodes keep their three smallest words.",
                      "Rank by popularity instead of alphabetically: store (−count, word) and keep the top 3 per node.",
                      "Products are added while users type: which structure handles inserts best?"],
        "editorial": """
**How to spot it:** "words starting with a prefix, in sorted order" can be a trie, but once the
list is **sorted**, all words with a given prefix sit in one contiguous block, and
`bisect` finds the start of that block in O(log n).

**Brute force:** for each typed prefix, filter all products with `startswith`, sort, take
three. O(L·n·log n): 240 prefixes over 30,000 products is too slow.

**Idea:** sort once. For each prefix, `bisect_left(products, prefix)` gives the first product
`>= prefix`; if any product starts with the prefix, it's that one, and the next two candidates
follow it. Check `startswith` on just those three.

**Walkthrough** on the example (sorted: `mobile, moneypot, monitor, mouse, mousepad`):

```
"m"    bisect -> 0   next 3: mobile, moneypot, monitor   all match
"mo"   bisect -> 0   same
"mou"  bisect -> 3   mouse, mousepad                     both match
```

**Steps:** sort; build the prefix one character at a time; bisect; keep the up-to-3 items after
it that start with the prefix.

**Complexity:** O(n log n) to sort, then O(L·(log n + L)) for the queries; O(n) space for the
sorted copy.

**Pitfalls:** forgetting that once a prefix has no matches, every longer prefix has none too
(this solution handles it naturally; a trie walk must stop); returning more than three.

**Follow-ups:** the trie version stores the three smallest words at each node during insertion
(insert in sorted order and keep the first three), so each keystroke is O(1) after the walk.
Ranking by popularity changes what each node keeps, not the structure.

**Python notes:** `products[start:start + 3]` is safe at the end of the list; `bisect_left`
compares strings lexicographically, the same order `sorted` uses.
""",
    },

    # ------------------------------------------------------------------ design
    {
        "id": "underground-system",
        "title": "Underground System",
        "difficulty": "Medium",
        "category": "Patterns",
        "tags": ["design", "hash map", "Bloomberg"],
        "entry": "UndergroundSystem",
        "mode": "class",
        "description": """
A metro system tracks journeys and reports average travel times between stations.

- `check_in(id, station, t)`: customer `id` enters `station` at time `t`.
- `check_out(id, station, t)`: they leave at `station` at time `t`.
- `get_average_time(start, end)`: the average time of all **completed** journeys from `start`
  to `end` (direction matters). At least one such journey exists when it's called.

A customer is checked in to at most one place at a time; times are increasing per customer.

```python
u = UndergroundSystem()
u.check_in(45, "Leyton", 3)
u.check_out(45, "Waterloo", 15)
u.check_in(27, "Leyton", 10)
u.check_out(27, "Waterloo", 20)
u.get_average_time("Leyton", "Waterloo")   # (12 + 10) / 2 = 11.0
```
""",
        "java_tip": """
- `Map<Integer, Pair<String, Integer>>` → `dict[int, tuple[str, int]]`.
- Tuples are hashable, so `(start, end)` works directly as a dict key, with no string concatenation.
- `defaultdict(lambda: [0, 0])` creates a `[total, count]` pair on first use.
""",
        "starter": """class UndergroundSystem:
    def __init__(self):
        pass

    def check_in(self, id: int, station: str, t: int) -> None:
        pass

    def check_out(self, id: int, station: str, t: int) -> None:
        pass

    def get_average_time(self, start: str, end: str) -> float:
        pass
""",
        "solution": """from collections import defaultdict


class UndergroundSystem:
    def __init__(self):
        self.open_trips = {}  # customer id -> (start station, time)
        self.totals = defaultdict(lambda: [0, 0])  # (start, end) -> [total time, trips]

    def check_in(self, id: int, station: str, t: int) -> None:
        self.open_trips[id] = (station, t)

    def check_out(self, id: int, station: str, t: int) -> None:
        start, t0 = self.open_trips.pop(id)
        route = self.totals[start, station]
        route[0] += t - t0
        route[1] += 1

    def get_average_time(self, start: str, end: str) -> float:
        total, trips = self.totals[start, end]
        return total / trips
""",
        "tests": [
            {"args": [["UndergroundSystem", "check_in", "check_in", "check_in", "check_out", "check_out", "check_out",
                       "get_average_time", "get_average_time", "check_in", "get_average_time", "check_out", "get_average_time"],
                      [[], [45, "Leyton", 3], [32, "Paradise", 8], [27, "Leyton", 10], [45, "Waterloo", 15],
                       [27, "Waterloo", 20], [32, "Cambridge", 22], ["Paradise", "Cambridge"], ["Leyton", "Waterloo"],
                       [10, "Leyton", 24], ["Leyton", "Waterloo"], [10, "Waterloo", 38], ["Leyton", "Waterloo"]]],
             "expected": [None, None, None, None, None, None, None, 14.0, 11.0, None, 11.0, None, 12.0]},
            {"args": [["UndergroundSystem", "check_in", "check_out", "get_average_time", "check_in", "check_out",
                       "get_average_time", "check_in", "check_out", "get_average_time"],
                      [[], [10, "Leyton", 3], [10, "Paradise", 8], ["Leyton", "Paradise"], [5, "Leyton", 10],
                       [5, "Paradise", 16], ["Leyton", "Paradise"], [2, "Leyton", 21], [2, "Paradise", 30],
                       ["Leyton", "Paradise"]]],
             "expected": [None, None, None, 5.0, None, None, 5.5, None, None, 20 / 3]},
            {"args": [["UndergroundSystem", "check_in", "check_out", "check_in", "check_out", "get_average_time", "get_average_time"],
                      [[], [1, "A", 0], [1, "B", 4], [2, "B", 10], [2, "A", 20], ["A", "B"], ["B", "A"]]],
             "expected": [None, None, None, None, None, 4.0, 10.0], "label": "direction matters"},
            {"args": [["UndergroundSystem", "check_in", "check_out", "check_in", "check_out", "get_average_time"],
                      [[], [7, "A", 1], [7, "B", 3], [7, "A", 10], [7, "B", 16], ["A", "B"]]],
             "expected": [None, None, None, None, None, 4.0], "label": "the same customer travels twice"},
            {"gen": "n = 20_000\n"
                    "ops, arguments, expected = ['UndergroundSystem'], [[]], [None]\n"
                    "for i in range(n):\n"
                    "    ops += ['check_in', 'check_out', 'get_average_time']\n"
                    "    arguments += [[i, 'A', i], [i, 'B', i + 2 + (i % 2)], ['A', 'B']]\n"
                    "    done = i + 1\n"
                    "    expected += [None, None, (2 * done + done // 2) / done]\n"
                    "args = [ops, arguments]",
             "label": "20,000 journeys, average after each", "time_limit_ms": 2000},
        ],
        "followups": ["Also report the median journey time between two stations.",
                      "Only count journeys from the last hour (a sliding window per route).",
                      "A customer taps in twice without tapping out: what should happen?"],
        "editorial": """
**How to spot it:** a "design a class" question from Bloomberg's bank: a few operations, each
expected in O(1). The work is picking the right maps and naming things clearly.

**Brute force:** store every completed journey in a list and, for `get_average_time`, scan it
for matching routes. O(total journeys) per query; the large test makes 20,000 queries over a
growing list (200 million steps).

**Idea:** two dictionaries. `open_trips[id] = (station, time)` while a customer is travelling.
At check-out, add the journey to a running `[total time, count]` for the route
`(start, end)`. The average is then one division.

**Walkthrough** with the example's first three journeys:

```
check_in 45 Leyton 3      open {45: (Leyton, 3)}
check_in 27 Leyton 10     open {45: ..., 27: (Leyton, 10)}
check_out 45 Waterloo 15  totals {(Leyton, Waterloo): [12, 1]}
check_out 27 Waterloo 20  totals {(Leyton, Waterloo): [22, 2]}
get_average_time(Leyton, Waterloo) -> 22 / 2 = 11.0
```

**Steps:** `check_in` stores the open trip; `check_out` pops it, then updates the route's total
and count; `get_average_time` divides.

**Complexity:** O(1) per operation; O(customers travelling + routes) space.

**Pitfalls:** storing every journey (memory and time grow without bound); keying routes by
`start + end` string concatenation (`"AB" + "C"` and `"A" + "BC"` collide; use a tuple);
forgetting to remove the open trip at check-out; integer division (`//`) for the average.

**Follow-ups:** a median needs all journey times per route: keep two heaps per route (the
running-median technique). A last-hour window needs a deque of `(time, duration)` per route,
with old entries removed on each query.

**Python notes:** `self.totals[start, station]` is the same as `self.totals[(start,
station)]`; `/` always returns a float.
""",
    },

    # ------------------------------------------------------------------ DP
    {
        "id": "coin-change",
        "title": "Coin Change",
        "difficulty": "Medium",
        "category": "Patterns",
        "tags": ["dynamic programming", "BFS"],
        "entry": "coin_change",
        "description": """
Return the **fewest** coins that add up to `amount`, with an unlimited supply of each
denomination in `coins`, or -1 if it can't be done.

```
coin_change([1, 2, 5], 11)  ->  3      (5 + 5 + 1)
coin_change([2], 3)         ->  -1
coin_change([1], 0)         ->  0
```

Greedy (largest coin first) is wrong: `coin_change([1, 3, 4], 6)` is 2 (3 + 3), not 3 (4 + 1 + 1).
""",
        "java_tip": """
- `int[] dp = new int[amount + 1]; Arrays.fill(dp, Integer.MAX_VALUE)` → `[math.inf] * (amount + 1)`.
- `@functools.cache` memoizes a recursive function in one line (mind the recursion limit for large amounts).
""",
        "starter": """def coin_change(coins: list[int], amount: int) -> int:
    pass
""",
        "solution": """import math


def coin_change(coins: list[int], amount: int) -> int:
    fewest = [0] + [math.inf] * amount
    for total in range(1, amount + 1):
        for coin in coins:
            if coin <= total and fewest[total - coin] + 1 < fewest[total]:
                fewest[total] = fewest[total - coin] + 1
    return fewest[amount] if fewest[amount] != math.inf else -1
""",
        "tests": [
            {"args": [[1, 2, 5], 11], "expected": 3},
            {"args": [[2], 3], "expected": -1},
            {"args": [[1], 0], "expected": 0},
            {"args": [[1, 3, 4], 6], "expected": 2, "label": "greedy fails"},
            {"args": [[2, 5, 10, 1], 27], "expected": 4},
            {"args": [[186, 419, 83, 408], 6249], "expected": 20, "time_limit_ms": 1500,
             "label": "plain recursion without memo times out"},
            {"args": [[7, 11], 5000], "expected": 456, "time_limit_ms": 1500},
            {"gen": "args = [[3, 7, 405, 436], 8839]\n"
                    "best = [0] + [float('inf')] * 8839\n"
                    "for t in range(1, 8840):\n"
                    "    best[t] = min((best[t - c] + 1 for c in (3, 7, 405, 436) if c <= t), default=float('inf'))\n"
                    "expected = best[8839] if best[8839] != float('inf') else -1",
             "label": "amount 8,839", "time_limit_ms": 1500},
        ],
        "followups": ["Count the number of ways to make the amount (Coin Change II, LeetCode 518): loop coins outside, amounts inside.",
                      "Return the coins used, not just how many.",
                      "Solve it as a BFS where each level adds one coin."],
        "editorial": """
**How to spot it:** "fewest / most / number of ways" to build a total from reusable parts is
**dynamic programming** (unbounded knapsack). Listing the actual combinations would be
backtracking instead (see Combination Sum).

**Brute force:** recursion: `fewest(a) = 1 + min(fewest(a - c) for c in coins)`. Without
memoisation it recomputes the same amounts exponentially often; the 6,249 test never finishes.
Greedy (largest coin first) is fast but wrong (`[1, 3, 4]`, 6).

**Idea:** solve every amount from 0 up. `fewest[0] = 0`; for each `total`, the last coin used
was some `coin`, so `fewest[total] = 1 + min(fewest[total - coin])` over coins that fit. Each
smaller amount is already solved when you need it.

**Walkthrough** on `[1, 3, 4]`, amount 6:

```
total   0  1  2  3  4  5  6
fewest  0  1  2  1  1  2  2
              ^ 1+1    ^ 4+1   ^ 3+3 (fewest[3] + 1 = 2, beats fewest[5] + 1 = 3)
```

**Steps:** `fewest = [0] + [inf] * amount`; for `total` in 1..amount, for each coin `<= total`,
relax `fewest[total]` with `fewest[total - coin] + 1`; return -1 if still `inf`.

**Complexity:** O(amount × len(coins)) time, O(amount) space.

**Pitfalls:** using `-1` as "impossible" inside the table (then `min` picks it): keep `inf` and
convert at the end; greedy; recursion depth (top-down with `@cache` recurses `amount` levels
deep, over Python's limit of about 1,000).

**Follow-ups:** counting ways: `ways[0] = 1`; `for coin in coins: for t in range(coin,
amount + 1): ways[t] += ways[t - coin]`. Coins on the **outside** loop count combinations; on
the inside they'd count orderings. BFS view: amounts are nodes, coins are edges, and the
fewest coins is the shortest path from 0.

**Python notes:** `math.inf + 1` is still `inf`, so no overflow guard is needed (in Java,
`Integer.MAX_VALUE + 1` wraps negative).
""",
    },
]
