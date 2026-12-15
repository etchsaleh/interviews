"""Patterns, part 3: prefix sums, the core DP shapes (0/1 knapsack, 2-D strings, LIS), and
meeting rooms (intervals with a heap).

Candidates keep reporting DP in both onsite rounds; the four DP problems are the building blocks behind
Nesting Shipping Crates (LIS) and Nightly Jobs Under Two Budgets (knapsack).
"""

PROBLEMS = [
    {
        "id": "subarray-sum-k",
        "title": "Subarray Sum Equals K",
        "difficulty": "Medium",
        "category": "Patterns",
        "tags": ["prefix sum", "hash map", "counting"],
        "entry": "subarray_sum",
        "description": """
Return how many **contiguous** subarrays of `nums` sum to exactly `k`. Numbers can be negative
or zero.

```
subarray_sum([1, 1, 1], 2)                    ->  2
subarray_sum([1, 2, 3], 3)                    ->  2     ([1, 2] and [3])
subarray_sum([1, -1, 0], 0)                   ->  3     ([1, -1], [0], [1, -1, 0])
```
""",
        "java_tip": """
- `HashMap<Integer, Integer> counts` with `merge(key, 1, Integer::sum)` → `Counter`, or
  `counts[key] = counts.get(key, 0) + 1`.
- `Counter` returns 0 for a missing key, so `counts[prefix - k]` needs no check.
""",
        "starter": """def subarray_sum(nums: list[int], k: int) -> int:
    pass
""",
        "solution": """from collections import Counter


def subarray_sum(nums: list[int], k: int) -> int:
    seen = Counter({0: 1})  # prefix sum -> how many prefixes had it
    prefix = count = 0
    for num in nums:
        prefix += num
        count += seen[prefix - k]
        seen[prefix] += 1
    return count
""",
        "tests": [
            {"args": [[1, 1, 1], 2], "expected": 2},
            {"args": [[1, 2, 3], 3], "expected": 2},
            {"args": [[1, -1, 0], 0], "expected": 3, "label": "negatives and zeros"},
            {"args": [[3, 4, 7, 2, -3, 1, 4, 2], 7], "expected": 4},
            {"args": [[], 0], "expected": 0},
            {"args": [[5], 5], "expected": 1},
            {"args": [[-1, -1, 1], 0], "expected": 1},
            {"gen": "args = [[0] * 100_000, 0]\nexpected = 100_000 * 100_001 // 2",
             "label": "100,000 zeros: 5 billion subarrays, counted not listed", "time_limit_ms": 1500},
        ],
        "followups": ["Return the longest subarray with sum k (store the first index of each prefix sum).",
                      "Count subarrays whose sum is divisible by k (LeetCode 974): key by prefix % k.",
                      "All numbers are positive: why does a sliding window now work, in O(1) space?"],
        "editorial": """
**How to spot it:** "number of subarrays with sum (or count, or xor) equal to k", with negatives
allowed, is **prefix sums plus a hash map**: the sum of `nums[i:j]` is `prefix[j] - prefix[i]`.

**Brute force:** every start, extend to every end with a running sum: O(n²). Fine to say first;
100,000 numbers make it 5 billion steps. A sliding window doesn't work here: with negatives,
shrinking the window can make the sum go up.

**Idea:** walk once, keeping the running sum `prefix`. A subarray ending here sums to `k` exactly
when some earlier prefix equals `prefix - k`. Count earlier prefixes in a `Counter`, starting
with `{0: 1}` for the empty prefix (subarrays that start at index 0).

**Walkthrough** on `[1, 2, 3]`, k = 3:

```
num  prefix  need prefix - k  seen before        count
-    0       -                {0: 1}             0
1    1       -2               {0: 1}             0     then seen[1] = 1
2    3       0                {0: 1, 1: 1}       1     ([1, 2])
3    6       3                {0: 1, 1: 1, 3: 1} 2     ([3])
```

**Steps:** `seen = Counter({0: 1})`; for each num: `prefix += num`;
`count += seen[prefix - k]`; then `seen[prefix] += 1`.

**Complexity:** O(n) time, O(n) space.

**Pitfalls:** forgetting the initial `{0: 1}` (misses subarrays starting at 0); updating `seen`
before reading it (with k = 0 every element would match itself); a sliding window with
negatives.

**Follow-ups:** longest subarray with sum k: store the **first** index of each prefix instead of
a count. Divisible by k: key by `prefix % k` (Python's `%` is never negative for positive k,
unlike Java's). Positive numbers only: a two-pointer window in O(1) space.

**Python notes:** a `Counter` returns 0 for missing keys, so `seen[prefix - k]` needs no `get`.
""",
    },
    {
        "id": "partition-equal-subset",
        "title": "Partition Equal Subset Sum",
        "difficulty": "Medium",
        "category": "Patterns",
        "tags": ["dynamic programming", "0/1 knapsack", "subset sum", "bitset"],
        "entry": "can_partition",
        "description": """
Can the positive integers in `nums` be split into two groups with **equal sums**? Every number
goes into exactly one group.

```
can_partition([1, 5, 11, 5])   ->  True    ([1, 5, 5] and [11])
can_partition([1, 2, 3, 5])    ->  False
```

Up to 200 numbers, each at most 100.
""",
        "java_tip": """
- `boolean[] dp = new boolean[target + 1]` → `[False] * (target + 1)`.
- `for (int s = target; s >= x; s--)` → `for s in range(target, x - 1, -1)`.
- Python ints are unbounded, so one int can be a bitset of reachable sums: `reach |= reach << x`.
""",
        "starter": """def can_partition(nums: list[int]) -> bool:
    pass
""",
        "solution": """def can_partition(nums: list[int]) -> bool:
    total = sum(nums)
    if total % 2:
        return False
    target = total // 2
    reachable = [True] + [False] * target  # reachable[s]: some subset sums to s
    for num in nums:
        for s in range(target, num - 1, -1):  # downwards, so each number is used once
            if reachable[s - num]:
                reachable[s] = True
        if reachable[target]:
            return True
    return reachable[target]
""",
        "tests": [
            {"args": [[1, 5, 11, 5]], "expected": True},
            {"args": [[1, 2, 3, 5]], "expected": False},
            {"args": [[2, 2]], "expected": True},
            {"args": [[1]], "expected": False},
            {"args": [[3, 3, 3, 4, 5]], "expected": True},
            {"args": [[100, 1, 1]], "expected": False, "label": "even total, still impossible"},
            {"args": [[2, 2, 3, 5]], "expected": False, "label": "using a number twice would make it work"},
            {"gen": "args = [list(range(1, 201))]\nexpected = True",
             "label": "200 numbers: no 2^200", "time_limit_ms": 2000},
            {"gen": "args = [[100] * 199 + [2]]\nexpected = False",
             "label": "200 numbers, even total, impossible", "time_limit_ms": 2000},
        ],
        "followups": ["Split into two groups with the **smallest** difference (LeetCode 1049).",
                      "Count the subsets that sum to a target (the same DP with counts instead of booleans).",
                      "Split into k equal groups (LeetCode 698): backtracking with pruning."],
        "editorial": """
**How to spot it:** "choose some items so a total hits a target, each item at most once" is the
**0/1 knapsack** (subset sum). Two equal halves means one subset summing to `total / 2`.

**Brute force:** try both groups for every number: 2ⁿ splits, hopeless for 200 numbers.
Recursion on `(index, remaining)` with memoisation is already the DP: about 200 × 10,000 states.

**Idea:** `reachable[s]` says whether some subset of the numbers seen so far sums to `s`. Adding
a number `x` makes `s` reachable if `s - x` was. Iterate `s` **downwards** so the update for `x`
reads values from before `x` was added (each number used at most once).

**Walkthrough** on `[1, 5, 11, 5]`, target 11 (listing the reachable sums):

```
start      {0}
after 1    {0, 1}
after 5    {0, 1, 5, 6}
after 11   {0, 1, 5, 6, 11, ...}      11 reachable -> True
```

**Steps:** odd total → `False`; `target = total // 2`; `reachable = [True] + [False] * target`;
for each number, for `s` from `target` down to the number, set `reachable[s]` if
`reachable[s - num]`. Return `reachable[target]` (stop early once it's `True`).

**Complexity:** O(n × target) time, O(target) space.

**Pitfalls:** iterating `s` upwards (the first 2 marks 2, then 4, then 6 reachable, so one 2 is
used three times and `[2, 2, 3, 5]` wrongly passes); forgetting the odd-total check; greedy
"largest first into the smaller group".

**Follow-ups:** smallest difference: the reachable sum closest to `total / 2` gives it. Counting
subsets: store counts and add instead of OR. The two-budget version (two capacities) is Nightly
Jobs Under Two Budgets.

**Python notes:** a one-line bitset version: `reach = 1; for x in nums: reach |= reach << x`,
then test bit `target` with `reach >> target & 1`. Python's big integers make this fast.
""",
    },
    {
        "id": "longest-common-subsequence",
        "title": "Longest Common Subsequence",
        "difficulty": "Medium",
        "category": "Patterns",
        "tags": ["dynamic programming", "2-D DP", "strings"],
        "entry": "longest_common_subsequence",
        "description": """
Return the length of the longest sequence of characters that appears, **in order but not
necessarily contiguously**, in both strings.

```
longest_common_subsequence("abcde", "ace")   ->  3     ("ace")
longest_common_subsequence("abc", "abc")     ->  3
longest_common_subsequence("abc", "def")     ->  0
```

Strings have up to 1,200 characters.
""",
        "java_tip": """
- `int[][] dp = new int[n + 1][m + 1]` → `[[0] * (m + 1) for _ in range(n + 1)]`.
- Two rows are enough: keep `prev` and `cur` and swap them after each row.
- `@functools.cache` memoizes a recursive `lcs(i, j)`, but 1,200 × 1,200 recursion levels deep
  overflows Python's stack: go bottom-up.
""",
        "starter": """def longest_common_subsequence(a: str, b: str) -> int:
    pass
""",
        "solution": """def longest_common_subsequence(a: str, b: str) -> int:
    prev = [0] * (len(b) + 1)  # prev[j]: LCS of the previous prefix of a and b[:j]
    for ch in a:
        cur = [0] * (len(b) + 1)
        for j, other in enumerate(b, start=1):
            cur[j] = prev[j - 1] + 1 if ch == other else max(prev[j], cur[j - 1])
        prev = cur
    return prev[-1]
""",
        "tests": [
            {"args": ["abcde", "ace"], "expected": 3},
            {"args": ["abc", "abc"], "expected": 3},
            {"args": ["abc", "def"], "expected": 0},
            {"args": ["", "abc"], "expected": 0},
            {"args": ["bsbininm", "jmjkbkjkv"], "expected": 1},
            {"args": ["oxcpqrsvwf", "shmtulqrypy"], "expected": 2},
            {"args": ["abcba", "abcbcba"], "expected": 5},
            {"gen": "args = ['ab' * 600, 'ba' * 600]\nexpected = 1199",
             "label": "1,200 x 1,200 characters", "time_limit_ms": 4000},
        ],
        "followups": ["Return the subsequence itself: walk the full table back from the bottom-right corner.",
                      "Edit distance (LeetCode 72): the same table with insert, delete and replace costs.",
                      "Shortest common supersequence: len(a) + len(b) - LCS."],
        "editorial": """
**How to spot it:** two sequences and "longest common / fewest edits / number of ways to match"
is a **2-D DP over prefixes**: the answer for `a[:i]` and `b[:j]` depends on smaller prefixes.

**Brute force:** every subsequence of `a` (2ⁿ of them), checked against `b`. Plain recursion
`lcs(i, j)` without memoisation is also exponential.

**Idea:** compare the last characters of the prefixes. If `a[i-1] == b[j-1]`, they can end the
common subsequence: `dp[i][j] = dp[i-1][j-1] + 1`. Otherwise one of them isn't used:
`dp[i][j] = max(dp[i-1][j], dp[i][j-1])`.

**Walkthrough** for `"abcde"` and `"ace"`:

```
       ""  a  c  e
  ""    0  0  0  0
  a     0  1  1  1
  b     0  1  1  1
  c     0  1  2  2
  d     0  1  2  2
  e     0  1  2  3     -> 3
```

**Steps:** fill row by row; only the previous row is needed, so keep two rows. Return the last
cell.

**Complexity:** O(n × m) time, O(m) space with two rows.

**Pitfalls:** `[[0] * m] * n` (every row is the same object); off-by-one between string indices
and table indices (the table has an extra empty-prefix row and column); top-down recursion 1,200
levels deep hits Python's recursion limit.

**Follow-ups:** to recover the subsequence, keep the full table and walk back: diagonal on a
match, else toward the larger neighbour. Edit distance replaces `+1 on match` with costs for
insert, delete and replace.

**Python notes:** `enumerate(b, start=1)` gives the table index and the character together.
""",
    },
    {
        "id": "longest-increasing-subsequence",
        "title": "Longest Increasing Subsequence",
        "difficulty": "Medium",
        "category": "Patterns",
        "tags": ["dynamic programming", "binary search", "LIS"],
        "entry": "length_of_lis",
        "description": """
Return the length of the longest **strictly increasing** subsequence of `nums` (elements in
order, not necessarily adjacent).

```
length_of_lis([10, 9, 2, 5, 3, 7, 101, 18])  ->  4     (2, 3, 7, 18)
length_of_lis([0, 1, 0, 3, 2, 3])            ->  4
length_of_lis([7, 7, 7, 7])                  ->  1
```

Up to 100,000 numbers: O(n²) is too slow.
""",
        "java_tip": """
- `Collections.binarySearch` → `bisect.bisect_left(tails, x)`: the first index with `tails[i] >= x`.
- `bisect_right` would allow equal values, which aren't strictly increasing.
""",
        "starter": """def length_of_lis(nums: list[int]) -> int:
    pass
""",
        "solution": """from bisect import bisect_left


def length_of_lis(nums: list[int]) -> int:
    tails = []  # tails[k]: smallest last value of an increasing run of length k + 1
    for num in nums:
        k = bisect_left(tails, num)
        if k == len(tails):
            tails.append(num)
        else:
            tails[k] = num
    return len(tails)
""",
        "tests": [
            {"args": [[10, 9, 2, 5, 3, 7, 101, 18]], "expected": 4},
            {"args": [[0, 1, 0, 3, 2, 3]], "expected": 4},
            {"args": [[7, 7, 7, 7]], "expected": 1, "label": "equal values are not increasing"},
            {"args": [[]], "expected": 0},
            {"args": [[5, 4, 3, 2, 1]], "expected": 1},
            {"args": [[4, 10, 4, 3, 8, 9]], "expected": 3},
            {"args": [[-2, -1]], "expected": 2},
            {"gen": "args = [list(range(50_000, 0, -1)) + list(range(1, 50_001))]\nexpected = 50_000",
             "label": "100,000 numbers: O(n log n)", "time_limit_ms": 1500},
        ],
        "followups": ["Return one longest subsequence (store, for each element, its predecessor index).",
                      "Count the longest increasing subsequences (LeetCode 673).",
                      "Russian dolls / nesting boxes: sort one dimension, LIS on the other (see Nesting Shipping Crates)."],
        "editorial": """
**How to spot it:** "longest subsequence that keeps some order" (increasing, chain, nesting,
scheduling) is LIS. The O(n²) DP is the first answer; the O(n log n) patience-sorting version is
the follow-up.

**Brute force:** every subsequence: 2ⁿ. The O(n²) DP: `best[i] = 1 + max(best[j] for j < i if
nums[j] < nums[i])`.

**Idea:** you don't need every run, only the **best tail** for each length. `tails[k]` is the
smallest value that can end an increasing run of length `k + 1`; `tails` is always sorted. Each
number either extends the longest run (append) or improves some tail (replace the first tail
`>=` it, found by binary search).

**Walkthrough** on `[10, 9, 2, 5, 3, 7, 101, 18]`:

```
10   [10]
9    [9]              replaces 10
2    [2]              replaces 9
5    [2, 5]
3    [2, 3]           replaces 5
7    [2, 3, 7]
101  [2, 3, 7, 101]
18   [2, 3, 7, 18]    replaces 101     -> length 4
```

**Steps:** `tails = []`; for each number, `k = bisect_left(tails, num)`; append if
`k == len(tails)`, else `tails[k] = num`. Return `len(tails)`.

**Complexity:** O(n log n) time, O(n) space.

**Pitfalls:** `bisect_right` (counts equal values as increasing); treating `tails` as an actual
subsequence (it isn't: `[2, 3, 7, 18]` happens to be one here, but in general only the length is
right).

**Follow-ups:** recover the sequence by storing, for each element, the index of the element
before it in its run. 2-D chains (nesting boxes, envelopes) reduce to LIS after sorting one
dimension ascending and ties descending.

**Python notes:** `bisect` works on any sorted list; no custom comparator needed for ints.
""",
    },
    {
        "id": "meeting-rooms-ii",
        "title": "Meeting Rooms II",
        "difficulty": "Medium",
        "category": "Patterns",
        "tags": ["intervals", "heap", "sorting", "sweep line"],
        "entry": "min_meeting_rooms",
        "description": """
*LeetCode 253. The Google round [Booking the Conference Floor](/problem/g-meeting-rooms) starts
from this problem and adds follow-ups.*

Each meeting is a pair `[start, end]` of integers with `start < end`. A meeting occupies
`[start, end)`, so a meeting that ends at 10 and one that starts at 10 can use the same room.
Return the **fewest rooms** that hold every meeting without two overlapping meetings in one
room. The meetings come in no particular order.

```
min_meeting_rooms([[0, 30], [5, 10], [15, 20]])   ->  2
min_meeting_rooms([[7, 10], [2, 4]])              ->  1
min_meeting_rooms([[1, 3], [3, 5]])               ->  1     (back to back)
min_meeting_rooms([])                             ->  0
```

Up to 100,000 meetings; times are between 0 and 10^6.
""",
        "java_tip": """
- `PriorityQueue<Integer>` → `heapq` on a plain list: `heapq.heappush(ends, x)`, `ends[0]`
  peeks at the smallest, `heapq.heapreplace(ends, x)` pops the smallest and pushes `x` in one
  step.
- `Arrays.sort(intervals, (a, b) -> a[0] - b[0])` → `sorted(intervals)`: lists compare
  item by item, so this sorts by start (then end).
- `for (int[] m : intervals)` → `for start, end in sorted(intervals):` unpacks each pair.
""",
        "starter": """def min_meeting_rooms(intervals: list[list[int]]) -> int:
    pass
""",
        "solution": """import heapq


def min_meeting_rooms(intervals: list[list[int]]) -> int:
    ends: list[int] = []  # end times of the meetings holding rooms
    for start, end in sorted(intervals):
        if ends and ends[0] <= start:  # the earliest-ending meeting is over
            heapq.heapreplace(ends, end)  # reuse its room
        else:
            heapq.heappush(ends, end)  # every room is busy: open one
    return len(ends)
""",
        "tests": [
            {"args": [[[0, 30], [5, 10], [15, 20]]], "expected": 2},
            {"args": [[[7, 10], [2, 4]]], "expected": 1, "label": "unsorted input"},
            {"args": [[[1, 3], [3, 5]]], "expected": 1, "label": "back to back share a room"},
            {"args": [[]], "expected": 0, "label": "no meetings"},
            {"args": [[[4, 9]]], "expected": 1},
            {"args": [[[1, 10], [2, 9], [3, 8]]], "expected": 3, "label": "nested meetings"},
            {"args": [[[1, 5], [1, 5], [1, 5]]], "expected": 3, "label": "identical meetings"},
            {"args": [[[1, 5], [5, 10], [5, 7]]], "expected": 2, "label": "two meetings start as one ends"},
            {"args": [[[9, 10], [4, 9], [4, 17]]], "expected": 2},
            {"args": [[[2, 11], [6, 16], [11, 16]]], "expected": 2},
            {"args": [[[0, 5], [1, 2], [1, 10], [6, 9], [8, 12], [11, 13]]], "expected": 3},
            {"gen": "args = [[[i, i + 1] for i in range(100_000)]]\nexpected = 1",
             "label": "100,000 back-to-back meetings", "time_limit_ms": 1500},
            {"gen": "args = [[[i, 10**6 - i] for i in range(100_000)]]\nexpected = 100_000",
             "label": "100,000 nested meetings", "time_limit_ms": 1500},
            {"gen": "import random\n"
                    "rng = random.Random(253)\n"
                    "meetings = []\n"
                    "for _ in range(100_000):\n"
                    "    s = rng.randint(0, 10**6 - 1)\n"
                    "    meetings.append([s, min(10**6, s + rng.randint(1, 5_000))])\n"
                    "args = [meetings]\n"
                    "events = sorted([(e, -1) for _, e in meetings] + [(s, 1) for s, _ in meetings])\n"
                    "running = expected = 0\n"
                    "for _, change in events:\n"
                    "    running += change\n"
                    "    expected = max(expected, running)",
             "label": "100,000 random meetings, against a sweep of +1/-1 events", "time_limit_ms": 2000},
        ],
        "followups": ["Return which room each meeting gets (keep `(end, room)` in the heap, and a heap of free room numbers).",
                      "Rooms are numbered and a meeting takes the lowest free one, waiting if none is free: which room hosts the most meetings? (LeetCode 2402, part 2 of Booking the Conference Floor.)",
                      "Can one person attend every meeting (LeetCode 252)? Sort by start and check neighbours."],
        "editorial": """
**How to spot it:** "how many at once", "fewest rooms / servers / cars" over a list of
intervals is the **peak overlap**. Find it with a **min-heap of end times**, or a **sweep** over
`+1`/`-1` events.

**Brute force:** for each meeting, count the meetings running at its start time:
O(n²), about 10^10 steps for 100,000 meetings. The peak overlap is always reached at some
meeting's start, so this is correct, just slow.

**Idea:** go through the meetings by start time. Keep the end times of the meetings that hold a
room in a min-heap. The meeting that ends first is at the top. If it has ended by the time the
next meeting starts (`end <= start`), that room is free: replace its end time. If not, every room
is busy (all end times are later), so open a room. The heap never shrinks, so its final size is
the answer.

**Walkthrough** on `[[0, 30], [5, 10], [15, 20]]`:

```
meeting   heap before  top <= start?  action     heap after
[0, 30]   []           -              open room  [30]
[5, 10]   [30]         30 <= 5: no    open room  [10, 30]
[15, 20]  [10, 30]     10 <= 15: yes  reuse      [20, 30]
```

Two rooms.

**Steps:** `ends = []`; for `start, end in sorted(intervals)`: if `ends and ends[0] <= start`,
`heapreplace(ends, end)`; else `heappush(ends, end)`. Return `len(ends)`.

**Complexity:** O(n log n) time (the sort plus one heap operation per meeting), O(n) space.

**Pitfalls:** `<` instead of `<=` (back-to-back meetings would need two rooms); not sorting by
start first; popping every finished meeting instead of one, then returning the heap size at
the end (the size has dropped below the peak: track the maximum if you pop more than one).

**Follow-ups:** the sweep version needs no heap. Sort the starts and the ends separately and
walk both with two pointers. When `starts[i] < ends[j]`, a room opens; otherwise one frees.
Assigning actual room numbers needs a second heap of free room ids, as in Booking the
Conference Floor. A stream of meetings arriving in start order works the same way, one meeting
at a time.

**Python notes:** `heapq.heapreplace` pops then pushes in one O(log n) step. It's faster than
`heappop` followed by `heappush`, and it's safe here because the heap isn't empty.
""",
    },
]
