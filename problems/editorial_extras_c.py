"""How to spot it / Brute force / Walkthrough / Follow-ups for the Google L4 sets G and H."""

EXTRAS = {
    "g-lr-swaps": {
        "spot": "moves that only slide pieces into empty slots, in one direction each: look for "
                "**invariants**. The order of the pieces never changes, so match the k-th piece "
                "of each string and compare positions with **two pointers**.",
        "brute": "a breadth-first search over every reachable string: fine for 12 characters, "
                 "hopeless for 3,000 (the number of reachable strings grows exponentially).",
        "walk": """on `start = "RXXLRXRXL"`, `end = "XRLXXRRLX"` (pieces only, with their indexes):

```
k  start piece  end piece  rule          ok
0  R at 0       R at 1     R: 0 <= 1     yes
1  L at 3       L at 2     L: 3 >= 2     yes
2  R at 4       R at 5     R: 4 <= 5     yes
3  R at 6       R at 6     R: 6 <= 6     yes
4  L at 8       L at 7     L: 8 >= 7     yes
```

Moves: 1 + 1 + 1 + 0 + 1 = 4.""",
        "follow": "a piece that moves both ways (only the direction check changes); counting "
                  "moves when pieces may also jump over one empty slot; the same invariant idea "
                  "drives LeetCode 2337 (\"Move Pieces to Obtain a String\"), which uses `_` for "
                  "empty slots.",
    },
    "g-oncall-timeline": {
        "spot": "\"who or how many are active at each moment\" over intervals is a **sweep "
                "line**: changes only happen at starts and ends, so sort those times and walk "
                "them.",
        "brute": "for every pair of consecutive interesting times, check every rotation: "
                 "O(n²) for 100,000 rotations, about 10¹⁰ steps.",
        "walk": """on A[10, 50], B[20, 60], C[30, 40], D[30, 40]:

```
time  changes     on call       stretch
10    +A          A             [10, 20]
20    +B          A B           [20, 30]
30    +C +D       A B C D       [30, 40]
40    -C -D       A B           [40, 50]
50    -A          B             [50, 60]
60    -B          (nobody)
```""",
        "follow": "attach employee details to each segment; shards by time range with "
                  "stitching at the boundaries; closed intervals (touching counts as overlapping); "
                  "\"minimum meeting rooms\" (LeetCode 253) is the peak of the same sweep.",
    },
    "g-rental-fleet": {
        "spot": "assign intervals to as few resources as possible: **interval partitioning** with "
                "a heap of busy resources ordered by when they free up. A queue that waits for "
                "the first free server is the same heap, with start = max(arrival, free time).",
        "brute": "for each order, scan every car for one that's back: O(n · cars), up to O(n²) "
                 "when many cars are needed.",
        "walk": """on o1[0, 30], o2[5, 10], o4[10, 15], o3[15, 20] (sorted by pickup):

```
order  pickup  cars back by then  car    busy after (return, car)
o1     0       none               new 0  (30, 0)
o2     5       none               new 1  (10, 1) (30, 0)
o4     10      car 1 (back at 10) 1      (15, 1) (30, 0)
o3     15      car 1 (back at 15) 1      (20, 1) (30, 0)
```

Cars: `[["o1"], ["o2", "o4", "o3"]]`.""",
        "follow": "serve as many orders as possible with k cars (greedy by return time, best "
                  "fit); bookings that arrive before pickup (accept while the peak overlap stays "
                  "≤ k); tasks with different run times on the CPU pool (the same heap works, "
                  "LeetCode 1834 \"Single-Threaded CPU\" is a one-CPU variant with a different "
                  "choice rule).",
    },
    "g-job-profit": {
        "spot": "choose non-overlapping intervals to **maximize a sum** (not a count): greedy "
                "fails, so it's **DP over intervals sorted by end**, with a binary search for "
                "the last compatible interval.",
        "brute": "try every subset of gigs and keep the valid ones: O(2ⁿ · n). Fine for 15 gigs, "
                 "impossible for 50,000.",
        "walk": """on `[(1, 3, 50), (2, 4, 10), (3, 5, 40), (3, 6, 70)]`, sorted by end (ends
`[3, 4, 5, 6]`):

```
k  gig         fits  skip  take              best[k]
1  (1, 3, 50)  0     0     best[0] + 50 = 50  50
2  (2, 4, 10)  0     50    best[0] + 10 = 10  50
3  (3, 5, 40)  1     50    best[1] + 40 = 90  90
4  (3, 6, 70)  1     90    best[1] + 70 = 120 120
```""",
        "follow": "a break between gigs (`bisect_left` instead of `bisect_right`); at most k "
                  "gigs (a second DP dimension, as LeetCode 1751 does for events with inclusive "
                  "ends); gigs arriving in end order (the DP extends one step at a time).",
    },
    "g-unique-ranges": {
        "spot": "\"is every value in `[left, right]` different?\" with many queries: precompute, "
                "for each right end, how far left a duplicate-free window can reach (the "
                "**sliding window** from LeetCode 3). Then each query is one comparison.",
        "brute": "a set per query: O(length) each, so 200,000 long queries take about 4 × 10¹⁰ "
                 "steps.",
        "walk": """on `[1, 2, 1, 3, 4, 3]`:

```
r  value  seen before at  start[r]
0  1      -               0
1  2      -               0
2  1      0               1
3  3      -               1
4  4      -               1
5  3      3               4
```

Query `(1, 4)`: `start[4] = 1 <= 1`, so True. Query `(2, 5)`: `start[5] = 4 > 2`, so False.""",
        "follow": "no value more than twice (track the second previous occurrence); queries on "
                  "data too big for memory (store `start` as a step function); counting distinct "
                  "values in a range (offline, sorted by right end, with a Fenwick tree).",
    },
    "g-template-expand": {
        "spot": "placeholders that refer to other placeholders form a **graph**: expanding is a "
                "post-order DFS with memoization, and \"infinite expansion\" is a **cycle**.",
        "brute": "replace references repeatedly until nothing changes: it never ends on a cycle, "
                 "and re-expands shared names, which can be exponential.",
        "walk": """on `{"USER": "admin", "HOME": "/%USER%/home"}` and
`"I am %USER% My home is %HOME%"`:

```
stack          action
[USER]         USER has no references: done[USER] = "admin"
[HOME]         HOME needs USER (done): done[HOME] = "/admin/home"
template       "I am admin My home is /admin/home"
```""",
        "follow": "an escape for a literal `%` (`%%`); returning only the length of a huge "
                  "expansion; streaming the output; detecting a cycle at definition time "
                  "(part 3).",
    },
    "g-url-router": {
        "spot": "matching paths segment by segment against many patterns is a **trie** keyed by "
                "segment, with a separate child for placeholders, and **backtracking** when the "
                "preferred branch dead-ends.",
        "brute": "test the path against every route and pick the best by the precedence rule: "
                 "O(routes · segments) per lookup, too slow for 100,000 routes.",
        "walk": """on `/users/me/posts` with `/users/{id}`, `/users/me` and `/users/{id}/posts`:

```
node          next segment  try            result
root          users         literal        go down
users         me            literal me     go down
users/me      posts         no child       back up
users         me            {id}           go down
users/{id}    posts         literal posts  go down
users/{id}/p  (end)         handler?       user_posts
```""",
        "follow": "HTTP methods with 405 vs 404; bounding backtracking with memoized failures; "
                  "rejecting ambiguous routes at registration; LeetCode 1166 (\"Design File "
                  "System\") is the literal-only version of the trie.",
    },
    "g-expr-flips": {
        "spot": "\"what if one input changed?\" for every input of a tree: compute values "
                "bottom-up once, then pass a **sensitivity** flag top-down. Each node knows "
                "whether a change in one child reaches its output.",
        "brute": "flip each leaf and re-evaluate the whole tree: O(n²), about 4 × 10¹⁰ steps for "
                 "200,000 leaves.",
        "walk": """on `("OR", ("AND", True, False), ("NOT", False))` (value True):

```
node       value  does a change here reach the root?
OR         True   yes (it is the root)
  AND      False  no: OR's other input (NOT) is True
    True   True   no  -> result True
    False  False  no  -> result True
  NOT      True   yes: OR's other input (AND) is False
    False  False  yes -> result False
```

Result: `[True, True, False]`.""",
        "follow": "shared inputs (a DAG: reconvergent paths can cancel); incremental "
                  "re-evaluation that stops when a value doesn't change; the fewest flips to "
                  "reach a value (part 3, close to LeetCode 1896).",
    },
    "g-active-users": {
        "spot": "\"distinct partners\" means a **set per user**; \"top k\" means a **heap of "
                "size k**; an O(1) leader works because counts only go up by one.",
        "brute": "count messages per user without deduplication (wrong), or recount every "
                 "user's partners from the whole log after each pair: O(pairs) per update.",
        "walk": """on `ann-bob, bob-cat, cat-ann` registered one at a time:

```
pair     counts after           best (count)
ann-bob  ann 1, bob 1           ann (1): ann reached 1 first
bob-cat  ann 1, bob 2, cat 1    bob (2)
cat-ann  ann 2, bob 2, cat 2    bob (2): cat and ann only tie
```""",
        "follow": "unfriending (counts go down: buckets, as in LeetCode 432); a fixed small k "
                  "asked often (maintain the top list); 10¹⁰ pairs across machines (dedupe, "
                  "count, merge local top lists).",
    },
    "g-folder-sizes": {
        "spot": "sizes of folders are **sums over subtrees**: a DFS. Shared entries or cycles "
                "need a **seen set**; many queries with updates need the sizes stored and a "
                "**parent map** to push changes up.",
        "brute": "recompute the subtree for every query: O(n) per query, 4 × 10¹⁰ steps for "
                 "200,000 queries on a big tree.",
        "walk": """on the statement's file system:

```
pop      entry                    total
/        docs, pics, a.txt        0
a.txt    file 5                   5
pics     empty                    5
docs     cv.pdf, notes            5
notes    n1.md                    5
n1.md    file 20                  25
cv.pdf   file 40                  65
```""",
        "follow": "hard links counted once (`du` does this by inode); moving an entry (subtract "
                  "from old ancestors, add to new ones); O(log n) updates on very deep trees "
                  "with an Euler tour and a Fenwick tree.",
    },
    "g-bottleneck-path": {
        "spot": "the path's cost is its **worst** cell, not the sum: Dijkstra still works when "
                "extending a path never makes it better (max for the cheapest, min for the "
                "safest). \"Distance to the nearest of many\" is a **multi-source BFS**.",
        "brute": "binary search on the answer with a BFS per guess also works (O(R·C·log V)); "
                 "trying every path is exponential.",
        "walk": """on the statement grid from `(0, 0)` to `(4, 0)`:

```
popped       cost  note
(0,0)..(0,4) 0..4  the top row, cheap
(1,4)        5     the only cell below 21 in row 1
(2,4)        16    every way down passes here
(2,3)..(2,0) 16    15, 14, 13, 12 don't raise it
(3,0), (4,0) 16    11, then 10: the end, cost 16
```""",
        "follow": "returning the path (parent pointers); union-find over cells sorted by height "
                  "(the Kruskal view); a grid too big for memory (precompute costs between tile "
                  "borders); Network Delay Time (LeetCode 743) is the plain-sum Dijkstra.",
    },
    "g-mahjong": {
        "spot": "splitting a multiset into groups: try each **pair**, then a **greedy over "
                "counts** from the smallest value: the smallest tile must start its runs, and "
                "three equal runs can be swapped for triplets.",
        "brute": "backtracking over every way to take a triplet, a run or the pair from the "
                 "smallest remaining tile: correct and fast enough for 14 tiles, but the greedy "
                 "has no search at all.",
        "walk": """on `[1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 5, 9, 9, 9]` with the pair `4 4`:

```
value  count  runs = count % 3  then
1      2      2                 (1 2 3) (1 2 3)
2      0      -
3      0      -
5      3      0                 triplet 5 5 5
9      3      0                 triplet 9 9 9
```

Everything is used: winning. The pairs `1 1`, `2 2`, `3 3`, `5 5`, `9 9` fail, but one
success is enough.""",
        "follow": "hands of any length 3k + 2; the best discard (most waiting tiles, weighted by "
                  "copies still available); \"shanten\" (tiles away from ready), which needs a "
                  "search.",
    },
    "g-merge-orders": {
        "spot": "\"one order that keeps several orders\" is a **topological sort** of the graph "
                "of neighbour pairs; impossible exactly when it has a **cycle**; unique exactly "
                "when one item is ready at every step.",
        "brute": "try every permutation of the items and check each list: O(n! · n).",
        "walk": """on `[1, 2, 3]` and `[2, 4, 5]`:

```
edges      1→2, 2→3, 2→4, 4→5
ready      placed  newly ready
{1}        1       2
{2}        2       3, 4
{3, 4}     3       -
{4}        4       5
{5}        5       -
```

Order `[1, 2, 3, 4, 5]`; two items were ready at once, so it isn't unique.""",
        "follow": "lists arriving one at a time (incremental cycle detection); the smallest order "
                  "(a min-heap); LeetCode 444 (\"Sequence Reconstruction\") is part 3; the "
                  "prerequisite form is \"Course Plan\".",
    },
}
