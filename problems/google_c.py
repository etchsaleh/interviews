"""Google L4-style coding rounds, set C: DP, binary search on the answer, intervals.

Each round is one medium-to-hard algorithmic problem plus the follow-ups an interviewer adds
in a 45-minute slot: return the actual answer instead of a yes/no, count the answers, change a
constraint. Tests are script snippets (see `problems/multipart.py`); each part ends with a
scale test that only an approach of the right complexity passes.
"""
from problems.multipart import T


# ========================================================= query segmentation
SEGMENT_SOLUTION = '''MOD = 1_000_000_007


def _vocabulary(words: list[str]) -> tuple[set[str], list[int]]:
    vocab = {word for word in words if word}
    return vocab, sorted({len(word) for word in vocab})


def can_segment(query: str, words: list[str]) -> bool:
    vocab, lengths = _vocabulary(words)
    n = len(query)
    ok = [False] * (n + 1)          # ok[i]: query[i:] splits into dictionary words
    ok[n] = True
    for i in range(n - 1, -1, -1):
        ok[i] = any(ok[i + size] and query[i:i + size] in vocab for size in lengths if i + size <= n)
    return ok[0]


def fewest_words(query: str, words: list[str]) -> list[str] | None:
    vocab, lengths = _vocabulary(words)
    n = len(query)
    best = [None] * (n + 1)         # best[i]: (words needed for query[i:], first word)
    best[n] = (0, "")
    for i in range(n - 1, -1, -1):
        best[i] = min(((best[i + size][0] + 1, query[i:i + size]) for size in lengths
                       if i + size <= n and best[i + size] is not None and query[i:i + size] in vocab),
                      default=None)
    if best[0] is None:
        return None
    split, i = [], 0
    while i < n:
        word = best[i][1]
        split.append(word)
        i += len(word)
    return split


def count_segmentations(query: str, words: list[str]) -> int:
    vocab, lengths = _vocabulary(words)
    n = len(query)
    ways = [0] * (n + 1)            # ways[i]: segmentations of query[i:]
    ways[n] = 1
    for i in range(n - 1, -1, -1):
        ways[i] = sum(ways[i + size] for size in lengths
                      if i + size <= n and query[i:i + size] in vocab) % MOD
    return ways[0]
'''

SEGMENT = {
    "id": "g-query-segmentation",
    "title": "Search Box Without Spaces",
    "difficulty": "Hard",
    "category": "Google L4",
    "tags": ["dynamic programming", "strings", "memoization", "reconstruction", "counting"],
    "entry": "can_segment",
    "mode": "script",
    "target_minutes": 45,
    "timeout": 25,
    "description": """
A slice of mobile search traffic arrives with the spaces stripped out, because a keyboard
bug swallows them: `"cheapflightstokyo"` instead of `"cheap flights tokyo"`. Before the query
reaches ranking, you want to recover the words using the query vocabulary.

- `query` is a string of lowercase ASCII letters, `0 <= len(query) <= 10_000`.
- `words` is the vocabulary: up to `10^5` lowercase strings, each at most 20 characters long.
  It may contain duplicates (they count once) and the empty string (ignore it).
- A **segmentation** splits `query` into consecutive pieces that are all in `words`; a word
  can be used any number of times. The empty query has exactly one segmentation: no words.

```python
can_segment("cheapflightstokyo", ["cheap", "flights", "tokyo", "flight"])   # -> True
can_segment("cheapflightstokio", ["cheap", "flights", "tokyo", "flight"])   # -> False
```
""",
    "parts": [
        {
            "title": "Can it be split?",
            "description": """
```python
def can_segment(query: str, words: list[str]) -> bool: ...
```

Return `True` when `query` has at least one segmentation. `can_segment("", [])` is `True`.
Queries can be 10,000 characters long, so a search that retries the same suffix again and
again is too slow.
""",
        },
        {
            "title": "Fewest words",
            "description": """
```python
def fewest_words(query: str, words: list[str]) -> list[str] | None: ...
fewest_words("cheapflightstokyo", ["cheap", "flights", "flight", "s", "tokyo", "cheapflights"])
# -> ["cheapflights", "tokyo"]
```

Ranking prefers the reading with the **fewest words**. Return that segmentation as a list of
words, or `None` when there is none (`[]` for the empty query).

**Ties:** among segmentations with the fewest words, return the lexicographically smallest
list (compare the lists word by word, as Python compares lists). For example, with
`["a", "b", "c", "d", "ab", "cd", "abc", "bcd"]`, `"abcd"` has three 2-word splits and the
answer is `["a", "bcd"]`.
""",
        },
        {
            "title": "How ambiguous is it?",
            "description": """
```python
def count_segmentations(query: str, words: list[str]) -> int: ...
count_segmentations("catsanddog", ["cat", "cats", "and", "sand", "dog"])   # -> 2
```

To flag ambiguous queries, return the **number of distinct segmentations** modulo
`1_000_000_007`. Two segmentations differ when they cut the query at different places, so a
duplicate entry in `words` does not create a new one. The empty query has 1; a query with no
segmentation has 0.
""",
        },
    ],
    "discussion": [
        "The vocabulary has 10 million entries and words up to 40 characters. How do you store it, and does a trie beat a hash set for this scan?",
        "Fewest words is a crude ranking signal. How would you score segmentations with word frequencies instead, and what changes in the DP?",
        "This runs on every query at serving time. What is the latency budget, and what would you cache or precompute?",
        "How would you test it by hand in the interview? Which tiny inputs exercise the empty query, an unusable word and a tie?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- A `set` gives O(1) average membership for `query[i:j] in vocab`; slicing a short piece is cheap.
- `functools.lru_cache` memoizes a recursive helper, but deep recursion on a 10,000-character query needs `sys.setrecursionlimit`; a bottom-up list indexed by position avoids both.
- `min(iterable, default=None)` handles the "no option" case without a separate check, and tuples compare element by element, so `(count, word)` orders by count first.
- `any(...)` stops at the first `True`; `sum(...) % MOD` keeps counts small.
""",
    "starter": '''def can_segment(query: str, words: list[str]) -> bool:
    pass
''',
    "solution": SEGMENT_SOLUTION,
    "editorial": [
        """
**Idea:** whether `query[i:]` can be split depends only on `i`, so there are just `n + 1`
subproblems. Solve each once.

**Steps:** put the non-empty words in a set and collect the distinct word lengths. Fill
`ok[i]` from right to left with `ok[n] = True`: `ok[i]` is true when some length `L` has
`query[i:i+L]` in the set and `ok[i+L]` true. Answer `ok[0]`.

**Complexity:** O(n · L · W) time for n characters, L distinct word lengths and W the longest
word (the slice); O(n + vocabulary) space.

**Pitfalls:** plain recursion without memoization is exponential on `"aaa...ab"`; forgetting
the empty query is `True`; the empty string in `words` making the scan loop on the spot.
""",
        """
**Idea:** the same table, but each position stores the best answer for its suffix: the fewest
words and the first word of that best split.

**Steps:** `best[n] = (0, "")`. For each `i` from the right, take the minimum of
`(best[i+L][0] + 1, query[i:i+L])` over usable words. Tuples compare count first, then the
word, which is exactly the tie rule: lists with different first words are decided by that
word, and equal first words share the same suffix. Rebuild by following first words from 0.

**Complexity:** O(n · L · W) time, O(n) space.

**Pitfalls:** storing whole lists per position (O(n²) copying); greedy longest-match, which
can fail or use too many words; returning `[]` instead of `None` when impossible.
""",
        """
**Idea:** count instead of decide: segmentations of `query[i:]` that start with a word of
length `L` are exactly the segmentations of `query[i+L:]`.

**Steps:** `ways[n] = 1`; `ways[i]` is the sum of `ways[i+L]` over lengths whose slice is in the
set, taken modulo `1_000_000_007`. Answer `ways[0]`.

**Complexity:** O(n · L · W) time, O(n) space.

**Pitfalls:** iterating over the raw `words` list, so duplicates are counted twice; reducing
modulo only at the end (Python copes, but the numbers grow to thousands of digits and slow
down); enumerating segmentations, which is exponential.
""",
    ],
    "tests": [
        T(1, """
            words = ["cheap", "flights", "flight", "tokyo", "stokyo"]
            result = [can_segment("cheapflightstokyo", words), can_segment("cheapflightstokio", words)]
        """, [True, False], label="the example, and a typo"),
        T(1, 'result = [can_segment("", []), can_segment("", ["a"]), can_segment("a", [])]',
          [True, True, False], label="empty query is always splittable; empty vocabulary"),
        T(1, 'result = [can_segment("x", ["x"]), can_segment("x", ["xy"]), can_segment("xy", ["xyz", "x"])]',
          [True, False, False], label="single character; word longer than the query"),
        T(1, 'result = can_segment("catsandog", ["cats", "dog", "sand", "and", "cat"])',
          False, label="every prefix splits, the whole does not"),
        T(1, 'result = [can_segment("abab", ["", "ab", "ab"]), can_segment("aba", ["", "ab"])]',
          [True, False], label="empty string and duplicates in the vocabulary are harmless"),
        T(1, 'result = can_segment("pineapplepenapple", ["apple", "pen", "applepen", "pine", "pineapple"])',
          True, label="several overlapping words"),
        T(1, """
            words = ["a", "aa", "aaa", "aaaa", "aaaaa"]
            result = [can_segment("a" * 3000 + "b", words), can_segment("a" * 3000, words)]
        """, [False, True], label="3,000 a's then b: recursion without memoization is exponential",
          time_limit_ms=2000),
        T(2, """
            words = ["cheap", "flights", "flight", "s", "tokyo", "cheapflights"]
            result = fewest_words("cheapflightstokyo", words)
        """, ["cheapflights", "tokyo"], label="the example"),
        T(2, 'result = fewest_words("abcd", ["a", "b", "c", "d", "ab", "cd", "abc", "bcd"])',
          ["a", "bcd"], label="tie on word count: lexicographically smallest list"),
        T(2, """
            words = ["cheapflight", "cheapflights", "stokyo", "tokyo"]
            result = fewest_words("cheapflightstokyo", words)
        """, ["cheapflight", "stokyo"], label="a prefix word sorts first"),
        T(2, 'result = [fewest_words("", []), fewest_words("ab", ["a"]), fewest_words("ab", ["", "a", "b"])]',
          [[], None, ["a", "b"]], label="empty query, impossible, empty word ignored"),
        T(2, 'result = fewest_words("aaaa", ["a", "aa", "aaa"])',
          ["a", "aaa"], label="greedy longest match is not the tie-break answer"),
        T(2, 'result = fewest_words("abcabc", ["abc", "ab", "c", "abcab"])',
          ["abc", "abc"], label="tie on word count: a shorter first word can win"),
        T(2, """
            out = fewest_words("a" * 5000, ["a", "aa", "aaa", "aaaa", "aaaaa", "aaaaaa", "aaaaaaa"])
            result = [len(out), out[0], set(out[1:]) == {"a" * 7}, sum(map(len, out))]
        """, [715, "aa", True, 5000], label="5,000 characters: rebuild from a table, don't copy lists",
          time_limit_ms=2000),
        T(3, 'result = count_segmentations("catsanddog", ["cat", "cats", "and", "sand", "dog"])',
          2, label="the example"),
        T(3, 'result = [count_segmentations("", []), count_segmentations("ab", ["a"])]',
          [1, 0], label="empty query has one; impossible has zero"),
        T(3, 'result = count_segmentations("aa", ["a", "a", "aa", ""])',
          2, label="duplicate words don't add segmentations"),
        T(3, 'result = count_segmentations("pineapplepenapple", ["apple", "pen", "applepen", "pine", "pineapple"])',
          3, label="three readings"),
        T(3, 'result = count_segmentations("aaaa", ["a", "aa"])',
          5, label="Fibonacci-shaped count"),
        T(3, """
            result = count_segmentations("a" * 3000, ["a", "aa", "aaa", "aaaa", "aaaaa"])
        """, 632480342, label="3,000 characters: count with a table, modulo 1e9+7", time_limit_ms=2000),
    ],
}


# ================================================================ ski routes
SKI_SOLUTION = '''MOD = 1_000_000_007
STEPS = ((-1, 0), (1, 0), (0, -1), (0, 1))


def _lower_neighbours(grid: list[list[int]], r: int, c: int):
    height = grid[r][c]
    for dr, dc in STEPS:
        nr, nc = r + dr, c + dc
        if 0 <= nr < len(grid) and 0 <= nc < len(grid[nr]) and grid[nr][nc] < height:
            yield nr, nc


def _runs(grid: list[list[int]]) -> tuple[dict, dict]:
    """For each cell: cells in the longest run starting there, and how many such runs.

    Cells are processed lowest first, so every lower neighbour is already done: no recursion.
    """
    run, ways = {}, {}
    for _, r, c in sorted((h, r, c) for r, row in enumerate(grid) for c, h in enumerate(row)):
        lower = list(_lower_neighbours(grid, r, c))
        longest = max((run[cell] for cell in lower), default=0)
        run[r, c] = longest + 1
        ways[r, c] = sum(ways[cell] for cell in lower if run[cell] == longest) % MOD if lower else 1
    return run, ways


def longest_run(grid: list[list[int]]) -> int:
    run, _ = _runs(grid)
    return max(run.values(), default=0)


def best_run(grid: list[list[int]]) -> list[list[int]]:
    run, _ = _runs(grid)
    if not run:
        return []
    cell = min(run, key=lambda p: (-run[p], p))
    path = [cell]
    while run[cell] > 1:
        cell = min(n for n in _lower_neighbours(grid, *cell) if run[n] == run[cell] - 1)
        path.append(cell)
    return [list(p) for p in path]


def count_longest_runs(grid: list[list[int]]) -> int:
    run, ways = _runs(grid)
    longest = max(run.values(), default=0)
    return sum(ways[cell] for cell, size in run.items() if size == longest) % MOD
'''

SKI_GRID = [[9, 9, 4], [6, 6, 8], [2, 1, 1]]

SKI = {
    "id": "g-ski-routes",
    "title": "Longest Downhill Ski Run",
    "difficulty": "Hard",
    "category": "Google L4",
    "tags": ["dynamic programming", "grid", "memoization", "topological order", "counting"],
    "entry": "longest_run",
    "mode": "script",
    "target_minutes": 45,
    "timeout": 25,
    "description": """
A mapping team has a terrain survey of a ski area as an elevation grid. A skier starts on any
cell and moves to one of the four adjacent cells (up, down, left, right) only when it is
**strictly lower**. The marketing page wants the longest possible run.

- `grid` is a list of rows of integers (elevations may be negative or repeated). It has up to
  300 rows and 300 columns, all rows the same length; `[]` and `[[]]` are empty grids.
- A **run** is a sequence of cells, each adjacent to and strictly lower than the previous one.
  Its length is the number of cells, so a single cell is a run of length 1.

```python
longest_run([[9, 9, 4],
             [6, 6, 8],
             [2, 1, 1]])     # -> 4: 9 (0,0) -> 6 (1,0) -> 2 (2,0) -> 1 (2,1)
```
""",
    "parts": [
        {
            "title": "Longest run",
            "description": """
```python
def longest_run(grid: list[list[int]]) -> int: ...
```

Return the length (number of cells) of the longest run, or 0 for an empty grid. A 300×300
grid can contain a single run through all 90,000 cells, so exploring from every cell without
remembering results is too slow, and a naive recursive DFS can exceed Python's recursion
limit.
""",
        },
        {
            "title": "Show the run",
            "description": """
```python
def best_run(grid: list[list[int]]) -> list[list[int]]: ...
best_run([[9, 9, 4], [6, 6, 8], [2, 1, 1]])   # -> [[0, 0], [1, 0], [2, 0], [2, 1]]
```

Return one longest run as a list of `[row, col]` pairs, highest cell first (`[]` for an
empty grid).

**Ties:** return the lexicographically smallest list of `[row, col]` pairs: the smallest
starting cell among those that begin a longest run, then at each step the smallest next cell
that still completes a longest run. `best_run([[1, 2, 1]])` is `[[0, 1], [0, 0]]`.
""",
        },
        {
            "title": "How many longest runs?",
            "description": """
```python
def count_longest_runs(grid: list[list[int]]) -> int: ...
count_longest_runs([[1, 2, 1]])   # -> 2
```

Return the number of **distinct longest runs** (different sequences of cells) modulo
`10^9 + 7`. When every cell is flat, each cell is its own longest run, so a 2×2 flat grid has
4. An empty grid has 0.
""",
        },
    ],
    "discussion": [
        "The survey becomes 20,000 × 20,000 and doesn't fit in memory. How would you tile it, and what has to cross tile borders?",
        "Elevations are floats from a sensor with noise. How does 'strictly lower' behave, and what would you change?",
        "Recursion with memoization versus processing cells sorted by height: what are the trade-offs in Python and in Java?",
        "Which small grids would you trace by hand to convince yourself the tie rule and the count are right?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `functools.lru_cache` on a `dfs(r, c)` helper memoizes, but a 90,000-cell run needs `sys.setrecursionlimit(...)` and may still overflow the C stack; sorting cells by height and filling a table lowest first is the iterative alternative.
- `sorted((h, r, c) for r, row in enumerate(grid) for c, h in enumerate(row))` lists cells by elevation.
- A dict keyed by `(r, c)` tuples, or a list of lists, stores per-cell results; `max(..., default=0)` handles "no lower neighbour".
- Tuples compare element by element, so `min(cells)` picks the smallest `(row, col)`.
""",
    "starter": '''def longest_run(grid: list[list[int]]) -> int:
    pass
''',
    "solution": SKI_SOLUTION,
    "editorial": [
        """
**Idea:** the longest run from a cell is 1 plus the longest run from its best strictly lower
neighbour. Moves only go downhill, so there are no cycles and each cell needs solving once.

**Steps:** sort all cells by elevation and process them lowest first: every lower neighbour is
already final, so `run[cell] = 1 + max(run of lower neighbours, default 0)`. Return the
largest value (0 for an empty grid). Memoized DFS works too if you raise the recursion limit.

**Complexity:** O(RC log(RC)) time for the sort, O(RC) space.

**Pitfalls:** DFS from every cell without memoization (exponential on a slope); counting
equal-height moves; recursion depth on a snake-shaped run; `[[]]` crashing on `max()`.
""",
        """
**Idea:** keep the `run` table and walk it: a longest run from a cell continues to a lower
neighbour whose run is exactly one shorter.

**Steps:** start at the smallest `(row, col)` among cells with the maximum run. Repeatedly
step to the smallest lower neighbour with `run == current - 1` until the run is 1. Picking the
smallest at each step gives the lexicographically smallest list, because the first
difference decides the comparison.

**Complexity:** O(RC log(RC)) time, O(RC) space; the walk itself is O(length).

**Pitfalls:** stepping to the lowest neighbour instead of one that keeps the run longest;
returning tuples or `(col, row)`; recomputing the table at every step.
""",
        """
**Idea:** count alongside the length. The longest runs from a cell are the longest runs from
each lower neighbour whose run is one shorter, prefixed by the cell.

**Steps:** in the same lowest-first pass, `ways[cell]` is 1 for a cell with no lower
neighbour, else the sum of `ways` over lower neighbours whose run equals the best, mod
10^9 + 7. The answer sums `ways` over cells whose run equals the global maximum.

**Complexity:** O(RC log(RC)) time, O(RC) space.

**Pitfalls:** summing over all lower neighbours instead of only the best ones; forgetting
that a flat grid has one run per cell; enumerating paths, which explodes on a slope.
""",
    ],
    "tests": [
        T(1, "result = longest_run(GRID)".replace("GRID", repr(SKI_GRID)), 4, label="the example"),
        T(1, "result = [longest_run([]), longest_run([[]]), longest_run([[5]])]",
          [0, 0, 1], label="empty grids and a single cell"),
        T(1, "result = [longest_run([[3, 3], [3, 3]]), longest_run([[1, 2, 2, 3]])]",
          [1, 2], label="equal heights are not downhill"),
        T(1, "result = longest_run([[1, 2, 3], [6, 5, 4], [7, 8, 9]])",
          9, label="a run through every cell"),
        T(1, "result = longest_run([[-1, -5], [0, -3]])",
          3, label="negative elevations"),
        T(1, "result = longest_run([[1], [3], [2], [5], [4]])",
          2, label="a single column"),
        T(1, """
            n = 300
            result = longest_run([[r + c for c in range(n)] for r in range(n)])
        """, 599, label="300×300 slope: DFS from every cell without memo explodes", time_limit_ms=2000),
        T(1, """
            n = 300
            result = longest_run([[r * n + (c if r % 2 == 0 else n - 1 - c) for c in range(n)] for r in range(n)])
        """, 90_000, label="300×300 snake: one 90,000-cell run (recursion depth)", time_limit_ms=2000),
        T(2, "result = best_run(GRID)".replace("GRID", repr(SKI_GRID)),
          [[0, 0], [1, 0], [2, 0], [2, 1]], label="the example"),
        T(2, "result = [best_run([]), best_run([[]]), best_run([[7]])]",
          [[], [], [[0, 0]]], label="empty and single cell"),
        T(2, "result = best_run([[1, 2, 1]])", [[0, 1], [0, 0]], label="tie on the next cell"),
        T(2, "result = best_run([[2, 1], [1, 2]])", [[0, 0], [0, 1]], label="tie on the starting cell"),
        T(2, "result = best_run([[3, 3], [3, 3]])", [[0, 0]], label="flat grid"),
        T(2, "result = best_run([[5, 4, 1], [9, 3, 2]])",
          [[1, 0], [0, 0], [0, 1], [1, 1], [1, 2], [0, 2]], label="the run must stay longest, not steepest"),
        T(2, """
            n = 300
            path = best_run([[r + c for c in range(n)] for r in range(n)])
            result = [len(path), path[0], path[1], path[299], path[-1]]
        """, [599, [299, 299], [298, 299], [0, 299], [0, 0]], label="300×300 slope with many ties",
          time_limit_ms=2000),
        T(3, "result = count_longest_runs(GRID)".replace("GRID", repr(SKI_GRID)), 1, label="the example"),
        T(3, "result = [count_longest_runs([]), count_longest_runs([[]]), count_longest_runs([[4]])]",
          [0, 0, 1], label="empty and single cell"),
        T(3, "result = [count_longest_runs([[1, 2, 1]]), count_longest_runs([[2, 1], [1, 2]])]",
          [2, 4], label="ties at the end and at the start"),
        T(3, "result = count_longest_runs([[3, 3], [3, 3]])", 4, label="flat grid: every cell is a run"),
        T(3, "result = count_longest_runs([[r + c for c in range(3)] for r in range(3)])",
          6, label="3×3 slope: C(4, 2) runs"),
        T(3, "result = count_longest_runs([[5, 4, 1], [9, 3, 2]])", 1, label="shorter branches don't count"),
        T(3, """
            n = 300
            result = count_longest_runs([[r + c for c in range(n)] for r in range(n)])
        """, 764315181, label="300×300 slope: C(598, 299) mod 1e9+7", time_limit_ms=2000),
    ],
}


# ============================================================ split workload
SPLIT_SOLUTION = '''from bisect import bisect_right
from itertools import accumulate, repeat


def _validate(jobs: list[int]) -> list[int]:
    if any(d < 0 for d in jobs):
        raise ValueError("durations must be non-negative")
    return [0, *accumulate(jobs)]


def _fits(prefix: list[int], capacities) -> bool:
    """Fill machines in order, each with as many whole jobs as its capacity allows."""
    done = 0
    for capacity in capacities:
        done = bisect_right(prefix, prefix[done] + capacity) - 1
        if done == len(prefix) - 1:
            return True
    return done == len(prefix) - 1


def _search(lo: int, hi: int, feasible) -> int:
    """Smallest value in [lo, hi] for which feasible() holds; hi must be feasible."""
    while lo < hi:
        mid = (lo + hi) // 2
        if feasible(mid):
            hi = mid
        else:
            lo = mid + 1
    return lo


def min_busiest(jobs: list[int], k: int) -> int:
    if k < 1:
        raise ValueError("need at least one machine")
    prefix = _validate(jobs)
    return _search(max(jobs, default=0), prefix[-1], lambda cap: _fits(prefix, repeat(cap, k)))


def split_plan(jobs: list[int], k: int) -> list[int]:
    cap = min_busiest(jobs, k)
    sizes, load = [], cap + 1
    for d in jobs:
        if load + d > cap:
            sizes.append(0)
            load = 0
        sizes[-1] += 1
        load += d
    return sizes


def min_finish_hours(jobs: list[int], speeds: list[int]) -> int:
    if not speeds or any(s <= 0 for s in speeds):
        raise ValueError("need at least one machine, all speeds positive")
    prefix = _validate(jobs)
    hi = -(-prefix[-1] // speeds[0])          # everything on the first machine
    return _search(0, hi, lambda hours: _fits(prefix, (hours * s for s in speeds)))
'''

SPLIT = {
    "id": "g-split-workload",
    "title": "Nightly Batch Across Machines",
    "difficulty": "Hard",
    "category": "Google L4",
    "tags": ["binary search on the answer", "greedy", "prefix sums", "arrays"],
    "entry": "min_busiest",
    "mode": "script",
    "target_minutes": 45,
    "timeout": 25,
    "description": """
A nightly indexing pipeline is a fixed sequence of batch jobs. Each job reads the output of
the one before it, so jobs must stay **in order**: the sequence is cut into **contiguous
groups**, and group `i` runs on machine `i`. You have `k` machines and the night is over when
the busiest machine finishes.

- `jobs` is a list of durations in minutes, `0 <= len(jobs) <= 10^5`, each `0 <= d <= 10^9`.
- `k` is the number of machines, `1 <= k <= 10^5`. Use **at most** `k` groups; a machine
  may stay idle.
- Raise `ValueError` if `k < 1` or any duration is negative.

```python
min_busiest([4, 8, 3, 6, 5], 2)   # -> 14: [4, 8] | [3, 6, 5]
min_busiest([4, 8, 3, 6, 5], 3)   # -> 11: [4] | [8, 3] | [6, 5]
```
""",
    "parts": [
        {
            "title": "Minimise the busiest machine",
            "description": """
```python
def min_busiest(jobs: list[int], k: int) -> int: ...
```

Return the smallest possible total of the busiest group. No jobs means 0. The answer can be
as large as `10^14`, so trying candidate totals one by one is far too slow.
""",
        },
        {
            "title": "Return the plan",
            "description": """
```python
def split_plan(jobs: list[int], k: int) -> list[int]: ...
split_plan([4, 8, 3, 6, 5], 3)   # -> [1, 2, 2]
split_plan([1, 1, 1, 10], 3)     # -> [3, 1]
```

Return the **group sizes** (job counts, in order) of an optimal split: every group is
non-empty, the sizes add up to `len(jobs)`, there are at most `k` of them, and no group's
total exceeds `min_busiest(jobs, k)`.

**Ties:** among optimal splits, fill the **earliest groups as full as possible** (each
group takes as many jobs as fit under the optimal total before the next one starts). This can
use fewer than `k` machines, as in the second example. No jobs gives `[]`. Same `ValueError`
rules as Part 1.
""",
        },
        {
            "title": "Machines with different speeds",
            "description": """
```python
def min_finish_hours(jobs: list[int], speeds: list[int]) -> int: ...
min_finish_hours([4, 8, 3, 6, 5], [2, 1])   # -> 11: [4, 8, 3] | [6, 5] takes ceil(15 / 2) = 8 and 11 hours
```

The fleet is upgraded unevenly. Now `jobs` are amounts of **work units**, and machine `i`
processes `speeds[i]` units per hour. Machines keep their order: group `i` still goes to
machine `i`, there are `len(speeds)` machines (up to `10^5`), and a machine may stay idle.
Billing is per started hour, so a group with `w` units on machine `i` takes
`ceil(w / speeds[i])` hours (0 hours for an empty or all-zero group).

Return the minimum number of hours until every machine is done. In the example, the split
`[4, 8] | [3, 6, 5]` takes 6 and 14 hours, while `[4, 8, 3] | [6, 5]` takes 8 and 11, and no
split does better than 11.
No jobs gives 0. Raise `ValueError` if `speeds` is empty, a speed is not positive, or a
duration is negative.
""",
        },
    ],
    "discussion": [
        "Why is 'can we finish within T?' monotone in T, and why does that make binary search valid? What would break it?",
        "Jobs are no longer a chain: any job can go on any machine. What happens to the problem's difficulty, and what heuristic would you ship?",
        "Durations are estimates and some jobs overrun. How would you rebalance during the night without moving finished work?",
        "For testing: how do you check optimality on small inputs, and what inputs stress the binary search boundaries?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `itertools.accumulate(jobs)` gives prefix sums; `[0, *accumulate(jobs)]` makes range sums `prefix[j] - prefix[i]`.
- `bisect.bisect_right(prefix, limit)` finds how far a group can reach in O(log n).
- Python ints don't overflow, but `(lo + hi) // 2` is still the habit to keep; `-(-a // b)` is ceiling division without floats.
- `itertools.repeat(cap, k)` yields the same capacity k times without building a list.
""",
    "starter": '''def min_busiest(jobs: list[int], k: int) -> int:
    pass
''',
    "solution": SPLIT_SOLUTION,
    "editorial": [
        """
**Idea:** binary search on the answer. For a cap `C`, "can the jobs be cut into at most `k`
groups with every group total `<= C`?" is easy greedily, and if `C` works, every larger cap
works too.

**Steps:** search `C` in `[max(jobs), sum(jobs)]`. Feasibility fills groups greedily: keep
adding jobs while the group stays within `C`, else start a new group; feasible when it uses
at most `k` groups. With prefix sums and `bisect_right` each group is one jump.

**Complexity:** O(n log S) time (S = sum of durations), O(n) space.

**Pitfalls:** a lower bound below `max(jobs)` (a single job can't be split); testing caps one
by one; forgetting `k < 1` and negative durations; empty input.
""",
        """
**Idea:** once you know the optimal cap, the greedy fill that proved it feasible is itself an
optimal plan, and it is exactly the "earliest groups as full as possible" one.

**Steps:** compute `cap = min_busiest(jobs, k)`. Walk the jobs, starting a new group whenever
adding the next job would exceed `cap`; record group sizes. The greedy uses the fewest
groups, so the count is at most `k`.

**Complexity:** O(n log S) time, O(n) space.

**Pitfalls:** padding with empty groups to reach `k`; returning totals instead of sizes;
zero-length jobs at the start creating an empty group.
""",
        """
**Idea:** the same binary search, now over hours `H`. Machine `i` can take up to `H · speeds[i]`
units, so feasibility is a greedy fill with a different capacity per machine, in machine
order.

**Steps:** search `H` in `[0, ceil(sum / speeds[0])]` (everything on the first machine is
always possible). For a given `H`, give each machine in turn as many whole jobs as fit in
`H · speeds[i]`; feasible when all jobs are placed.

**Complexity:** O(m log n log S) time for m machines, O(n) space.

**Pitfalls:** dividing first and rounding (`ceil(w / s) <= H` is the same as `w <= H · s` for
integers, so multiply); assuming the fastest machine can go first; floats.
""",
    ],
    "tests": [
        T(1, "result = [min_busiest([4, 8, 3, 6, 5], 2), min_busiest([4, 8, 3, 6, 5], 3)]",
          [14, 11], label="the examples"),
        T(1, "result = [min_busiest([4, 8, 3, 6, 5], 1), min_busiest([4, 8, 3, 6, 5], 5), min_busiest([4, 8, 3, 6, 5], 99)]",
          [26, 8, 8], label="one machine; at least as many machines as jobs"),
        T(1, "result = [min_busiest([], 3), min_busiest([7], 1), min_busiest([0, 0, 0], 2)]",
          [0, 7, 0], label="empty, single job, zero durations"),
        T(1, "result = min_busiest([1, 1, 1, 1, 100, 1, 1, 1, 1], 3)", 100, label="one huge job dominates"),
        T(1, "result = min_busiest([5, 5, 5, 5, 5, 5], 4)", 10, label="equal jobs"),
        T(1, """
            out = []
            for args in (([1, 2], 0), ([1, -2], 2)):
                try:
                    out.append(min_busiest(*args))
                except ValueError:
                    out.append("ValueError")
            result = out
        """, ["ValueError", "ValueError"], label="no machines, negative duration"),
        T(1, """
            import random
            rng = random.Random(7)
            jobs = [rng.randint(1, 10**9) for _ in range(100_000)]
            result = [min_busiest(jobs, 3), min_busiest(jobs, 1000), min_busiest([10**9] * 100_000, 2)]
        """, [16644005545625, 50257114065, 50000000000000], label="100,000 jobs: answers near 10^13, so scanning caps one by one times out",
          time_limit_ms=2000),
        T(2, "result = [split_plan([4, 8, 3, 6, 5], 2), split_plan([4, 8, 3, 6, 5], 3)]",
          [[2, 3], [1, 2, 2]], label="the examples"),
        T(2, "result = split_plan([1, 1, 1, 10], 3)", [3, 1], label="fewer groups than machines"),
        T(2, "result = [split_plan([], 2), split_plan([5], 4), split_plan([4, 8, 3, 6, 5], 5)]",
          [[], [1], [1, 1, 1, 1, 1]], label="empty, single job, one job per machine"),
        T(2, "result = [split_plan([3, 3, 3, 3], 2), split_plan([0, 0, 5, 0], 2)]",
          [[2, 2], [4]], label="ties fill early groups; zeros join the current group"),
        T(2, "result = split_plan([2, 2, 2, 2, 2], 3)", [2, 2, 1], label="earliest groups as full as possible"),
        T(2, """
            try:
                result = split_plan([1, 2], 0)
            except ValueError:
                result = "ValueError"
        """, "ValueError", label="no machines"),
        T(2, """
            import random
            rng = random.Random(11)
            jobs = [rng.randint(0, 10**6) for _ in range(100_000)]
            sizes = split_plan(jobs, 50)
            starts = [0]
            for s in sizes:
                starts.append(starts[-1] + s)
            totals = [sum(jobs[a:b]) for a, b in zip(starts, starts[1:])]
            result = [sum(sizes), len(sizes) <= 50, min(sizes) > 0, max(totals) == min_busiest(jobs, 50)]
        """, [100_000, True, True, True], label="100,000 jobs on 50 machines", time_limit_ms=2000),
        T(3, "result = min_finish_hours([4, 8, 3, 6, 5], [2, 1])", 11, label="the example"),
        T(3, "result = [min_finish_hours([4, 8, 3, 6, 5], [1, 1]), min_finish_hours([4, 8, 3, 6, 5], [1, 1, 1])]",
          [14, 11], label="equal speeds match Part 1"),
        T(3, "result = [min_finish_hours([4, 8, 3, 6, 5], [1, 100]), min_finish_hours([4, 8, 3, 6, 5], [100, 1])]",
          [1, 1], label="a fast machine anywhere can take everything"),
        T(3, "result = [min_finish_hours([], [3]), min_finish_hours([5], [2]), min_finish_hours([0, 0], [1])]",
          [0, 3, 0], label="empty, rounding up, zero work"),
        T(3, "result = min_finish_hours([10, 1, 1, 1], [1, 5])", 3, label="the slow first machine stays idle"),
        T(3, """
            out = []
            for speeds in ([], [1, 0], [-1]):
                try:
                    out.append(min_finish_hours([1, 2], speeds))
                except ValueError:
                    out.append("ValueError")
            result = out
        """, ["ValueError", "ValueError", "ValueError"], label="invalid speeds"),
        T(3, """
            import random
            rng = random.Random(3)
            jobs = [rng.randint(1, 10**9) for _ in range(100_000)]
            speeds = [rng.randint(1, 1000) for _ in range(1000)]
            result = [min_finish_hours(jobs, [1, 3]), min_finish_hours(jobs, speeds)]
        """, [12493919068254, 99627159], label="100,000 jobs: binary search over hours", time_limit_ms=2000),
    ],
}


# ============================================================== meeting rooms
ROOMS_SOLUTION = '''import heapq
from operator import itemgetter


def _validate(meetings: list[list[int]]) -> None:
    if any(start >= end for start, end in meetings):
        raise ValueError("every meeting needs start < end")


def min_rooms(meetings: list[list[int]]) -> int:
    _validate(meetings)
    ends = []                                   # end times of meetings holding a room
    for start, end in sorted(meetings):
        if ends and ends[0] <= start:
            heapq.heapreplace(ends, end)
        else:
            heapq.heappush(ends, end)
    return len(ends)


def busiest_room(n: int, meetings: list[list[int]]) -> int:
    if n < 1:
        raise ValueError("need at least one room")
    _validate(meetings)
    free = list(range(n))                       # free room ids; already a valid heap
    busy = []                                   # (free_at, room id)
    hosted = [0] * n
    for start, end in sorted(meetings, key=itemgetter(0)):   # stable: ties keep input order
        while busy and busy[0][0] <= start:
            heapq.heappush(free, heapq.heappop(busy)[1])
        if free:
            room = heapq.heappop(free)
            heapq.heappush(busy, (end, room))
        else:
            free_at, room = heapq.heappop(busy)
            heapq.heappush(busy, (free_at + end - start, room))
        hosted[room] += 1
    return hosted.index(max(hosted))


def free_windows(meetings: list[list[int]], horizon: int) -> list[list[int]]:
    if horizon < 0:
        raise ValueError("horizon must be non-negative")
    _validate(meetings)
    windows, cursor = [], 0                     # everything before cursor is covered or reported
    for start, end in sorted(meetings):
        if cursor >= horizon:
            break
        if start > cursor:
            windows.append([cursor, min(start, horizon)])
        cursor = max(cursor, end)
    if cursor < horizon:
        windows.append([cursor, horizon])
    return windows
'''

ROOMS = {
    "id": "g-meeting-rooms",
    "title": "Booking the Conference Floor",
    "difficulty": "Medium",
    "category": "Google L4",
    "tags": ["intervals", "heap", "sorting", "simulation"],
    "entry": "min_rooms",
    "mode": "script",
    "target_minutes": 45,
    "timeout": 25,
    "description": """
Facilities is planning a new conference floor for an all-hands week and has the full list of
requested meetings. You are writing the planner behind the booking tool.

- `meetings` is a list of `[start, end]` pairs of integers (minutes), half-open: a meeting
  occupies `[start, end)`, so one ending at 10 and one starting at 10 can share a room.
- Up to `10^5` meetings; times fit in `0 <= start < end <= 10^9`. Raise `ValueError` if any
  meeting has `start >= end`. The input is in no particular order.

```python
min_rooms([[0, 30], [5, 10], [15, 20]])   # -> 2
min_rooms([[1, 3], [3, 5]])               # -> 1 (back to back)
```
""",
    "parts": [
        {
            "title": "How many rooms?",
            "description": """
```python
def min_rooms(meetings: list[list[int]]) -> int: ...
```

Return the minimum number of rooms so every meeting runs at its requested time without two
meetings sharing a room at once. No meetings needs 0 rooms. With `10^5` meetings, comparing
every pair is too slow.
""",
        },
        {
            "title": "Only n rooms",
            "description": """
```python
def busiest_room(n: int, meetings: list[list[int]]) -> int: ...
busiest_room(2, [[0, 10], [1, 5], [2, 7], [3, 4]])   # -> 0
```

The floor has only `n` rooms, ids `0 .. n-1`. Book meetings in order of requested start time
(equal starts: input order):

- If some room is free at the meeting's start (its last meeting ended at or before it), use
  the free room with the **smallest id**.
- Otherwise the meeting waits for the room that frees up **earliest** (ties: smallest id) and
  is **delayed**: it starts when that room frees up and keeps its original duration.

Return the id of the room that hosted the most meetings (ties: smallest id). In the example,
`[2, 7]` waits for room 1 and runs `[5, 10)`, then `[3, 4]` waits until 10 and both rooms
are free, so it takes room 0: counts are 2 and 2, answer 0. `n` can be `10^5`; raise
`ValueError` if `n < 1`. No meetings returns 0.
""",
        },
        {
            "title": "When is the floor empty?",
            "description": """
```python
def free_windows(meetings: list[list[int]], horizon: int) -> list[list[int]]: ...
free_windows([[1, 3], [2, 5], [7, 8]], 10)   # -> [[0, 1], [5, 7], [8, 10]]
```

Cleaning crews need the times when **no meeting is running** (meetings at their requested
times, as in Part 1, with enough rooms). Return the maximal half-open windows `[a, b)` inside
`[0, horizon)` with no meeting in progress, sorted, each with `a < b`. Meetings may start
before 0 or end after `horizon`; only the part inside `[0, horizon)` matters. `horizon == 0`
gives `[]`; raise `ValueError` if `horizon < 0` or a meeting has `start >= end`.
""",
        },
    ],
    "discussion": [
        "Bookings arrive one at a time all week instead of as a batch. Which structures keep answering 'how many rooms now?' quickly?",
        "Rooms have different capacities and meetings have attendee counts. How does the assignment rule change, and can it stay greedy?",
        "Delaying meetings is a policy choice. What fairness or latency problems does it create, and how would you measure them?",
        "Which hand-traced cases catch half-open boundaries, ties on start time and the smallest-id rules?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `heapq` is a min-heap only: push `(free_at, room_id)` tuples so ties fall back to the smaller id; `heapq.heapreplace` pops and pushes in one step.
- A list `list(range(n))` is already a valid heap, no `heapify` needed.
- `sorted(meetings, key=operator.itemgetter(0))` is stable, so equal starts keep input order.
- `lst.index(max(lst))` returns the first (smallest) index holding the maximum.
""",
    "starter": '''def min_rooms(meetings: list[list[int]]) -> int:
    pass
''',
    "solution": ROOMS_SOLUTION,
    "editorial": [
        """
**Idea:** process meetings by start time and keep the end times of meetings currently holding
a room in a min-heap. The earliest-ending one is the only room that might be free.

**Steps:** sort by start. For each meeting, if the heap's smallest end is `<= start`, that
room is reused (`heapreplace` with the new end); otherwise push a new room. The heap's size
at the end is the answer. (Sorting starts and ends separately and sweeping works too.)

**Complexity:** O(n log n) time, O(n) space.

**Pitfalls:** `<` instead of `<=` (back-to-back meetings need one room); checking every pair
for overlap, O(n²); forgetting validation of `start >= end`.
""",
        """
**Idea:** two heaps: free room ids, and busy rooms as `(free_at, id)`. Before booking a
meeting, release every busy room whose `free_at <= start`.

**Steps:** if a free room exists, pop the smallest id and mark it busy until `end`. Otherwise
pop the earliest `(free_at, id)` and keep it busy until `free_at + (end - start)`. Count
meetings per room and return the first index of the maximum.

**Complexity:** O((m + n) log n) time for m meetings and n rooms, O(m + n) space.

**Pitfalls:** scanning all rooms per meeting, O(m · n); taking the delayed room's original
end time; releasing rooms freed by later delays in the wrong order; choosing the
earliest-freed free room instead of the smallest id.
""",
        """
**Idea:** the floor is empty exactly in the gaps of the union of all meetings, so merge
intervals and report the gaps, clipped to `[0, horizon)`.

**Steps:** sort by start and keep a cursor: the end of the covered stretch so far, starting at
0. A meeting starting after the cursor leaves a gap `[cursor, min(start, horizon))`. Advance
the cursor to `max(cursor, end)` and stop once it reaches the horizon. Add the final gap.

**Complexity:** O(n log n) time, O(n) space.

**Pitfalls:** emitting zero-length gaps; a nested meeting moving the cursor backwards;
meetings that start before 0 or end after the horizon.
""",
    ],
    "tests": [
        T(1, "result = [min_rooms([[0, 30], [5, 10], [15, 20]]), min_rooms([[1, 3], [3, 5]])]",
          [2, 1], label="the examples; back to back shares a room"),
        T(1, "result = [min_rooms([]), min_rooms([[4, 9]])]", [0, 1], label="empty and single"),
        T(1, "result = min_rooms([[2, 6], [2, 6], [2, 6]])", 3, label="identical meetings"),
        T(1, "result = min_rooms([[10, 20], [0, 100], [30, 40], [15, 35], [90, 95]])",
          3, label="unsorted, nested"),
        T(1, "result = min_rooms([[5, 8], [1, 5], [8, 9], [0, 1]])", 1, label="a chain, given out of order"),
        T(1, """
            try:
                result = min_rooms([[1, 2], [5, 5]])
            except ValueError:
                result = "ValueError"
        """, "ValueError", label="zero-length meeting is invalid"),
        T(1, """
            import random
            rng = random.Random(5)
            meetings = []
            for _ in range(100_000):
                start = rng.randint(0, 10**7)
                meetings.append([start, start + rng.randint(1, 5000)])
            result = min_rooms(meetings)
        """, 46, label="100,000 meetings: comparing every pair times out", time_limit_ms=2000),
        T(2, "result = busiest_room(2, [[0, 10], [1, 5], [2, 7], [3, 4]])", 0, label="the example"),
        T(2, "result = busiest_room(3, [[1, 20], [2, 10], [3, 5], [4, 9], [6, 8]])",
          1, label="three rooms with waiting"),
        T(2, "result = busiest_room(3, [[0, 10], [1, 2], [3, 4]])",
          1, label="smallest free id, not least recently used"),
        T(2, "result = busiest_room(3, [[0, 100], [1, 10], [2, 10], [3, 4]])",
          1, label="all busy: earliest free, ties smallest id"),
        T(2, "result = [busiest_room(1, [[0, 5], [1, 2], [2, 3]]), busiest_room(4, [])]",
          [0, 0], label="one room; no meetings"),
        T(2, "result = busiest_room(2, [[3, 4], [0, 10], [2, 7], [1, 5]])",
          0, label="unsorted input; delayed meeting keeps its duration"),
        T(2, """
            try:
                result = busiest_room(0, [[1, 2]])
            except ValueError:
                result = "ValueError"
        """, "ValueError", label="no rooms"),
        T(2, """
            import random
            rng = random.Random(9)
            meetings = []
            for _ in range(100_000):
                start = rng.randint(0, 10**6)
                meetings.append([start, start + rng.randint(1, 100_000)])
            result = [busiest_room(20_000, meetings), busiest_room(4_000, meetings)]
        """, [2605, 3512], label="100,000 meetings, thousands of rooms: scanning rooms per meeting times out",
          time_limit_ms=2000),
        T(3, "result = free_windows([[1, 3], [2, 5], [7, 8]], 10)",
          [[0, 1], [5, 7], [8, 10]], label="the example"),
        T(3, "result = [free_windows([], 5), free_windows([], 0), free_windows([[1, 2]], 0)]",
          [[[0, 5]], [], []], label="no meetings; zero horizon"),
        T(3, "result = free_windows([[-5, 2], [8, 20]], 10)", [[2, 8]], label="clipped to [0, horizon)"),
        T(3, "result = [free_windows([[0, 3], [3, 6]], 6), free_windows([[0, 3], [4, 6]], 6)]",
          [[], [[3, 4]]], label="back to back leaves no gap"),
        T(3, "result = free_windows([[2, 9], [3, 4], [12, 15], [5, 6]], 20)",
          [[0, 2], [9, 12], [15, 20]], label="nested meetings don't move the cursor back"),
        T(3, "result = free_windows([[30, 40]], 10)", [[0, 10]], label="meeting after the horizon"),
        T(3, """
            out = []
            for args in (([[1, 2]], -1), ([[3, 1]], 5)):
                try:
                    out.append(free_windows(*args))
                except ValueError:
                    out.append("ValueError")
            result = out
        """, ["ValueError", "ValueError"], label="negative horizon, invalid meeting"),
    ],
}

PROBLEMS = [SEGMENT, SKI, SPLIT, ROOMS]
