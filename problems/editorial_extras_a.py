"""Extra editorial sections for the single-part problems.

problems/__init__.py merges each entry into the problem's editorial: "How to spot it" and
"Brute force" before the Idea, "Walkthrough" before the Steps, "Follow-ups" at the end.
"""

EXTRAS = {
    # ------------------------------------------------------------ fundamentals
    "two-sum": {
        "spot": "\"find two items that combine to X\" in one pass is the **complement lookup**: for each "
                "item, ask a dict whether its partner has already been seen.",
        "brute": "try every pair with two nested loops: O(n²) time, O(1) space. Correct, and worth saying "
                 "first; with 10⁵ numbers it's 5·10⁹ pairs.",
        "walk": """on `[3, 2, 4]`, target 6:

```
i  num  need  seen before      action
0  3    3     {}               store 3 -> 0
1  2    4     {3: 0}           store 2 -> 1
2  4    2     {3: 0, 2: 1}     found 2 at index 1 -> [1, 2]
```""",
        "follow": "all pairs: keep a `Counter` instead of a single index, and skip pairs you've already "
                  "reported. A **sorted** input needs no dict: two pointers from both ends, moving the left "
                  "one up when the sum is too small and the right one down when it's too big (O(1) space).",
    },
    "valid-anagram": {
        "spot": "\"same letters, same counts\" is a **frequency comparison**: two `Counter`s, or a sort.",
        "brute": "for each letter of `s`, find and remove a matching letter in a list copy of `t`. O(n²); "
                 "sorting both strings is already O(n log n).",
        "walk": """on `"rat"` and `"car"`:

```
Counter("rat") = {r: 1, a: 1, t: 1}
Counter("car") = {c: 1, a: 1, r: 1}
t != c                                  -> False
```""",
        "follow": "Unicode input: normalise first (`unicodedata.normalize(\"NFC\", s)`) or accents compare "
                  "unequal. A stream of `t` characters: keep one `Counter` for `s` and decrement it; it's an "
                  "anagram when every count is 0 at the end.",
    },
    "valid-palindrome": {
        "spot": "\"reads the same both ways after cleaning\" means normalise, then compare from both ends.",
        "brute": "the normalise-and-reverse version is already O(n); the interview follow-up is O(1) space.",
        "walk": """on `"race a car"`:

```
cleaned   r a c e a c a r       "raceacar"
reversed  r a c a e c a r       "racaecar"
position 3: e != a                         -> False
```""",
        "follow": "O(1) space: `lo, hi` pointers that skip non-alphanumerics and compare lower-cased "
                  "characters. \"Valid if you may delete one character\" (LeetCode 680): on the first "
                  "mismatch, try skipping either side once.",
    },
    "valid-parentheses": {
        "spot": "\"matched and properly nested\" (brackets, tags, undo/redo) is a **stack**: the last thing "
                "opened is the first one that may close.",
        "brute": "repeatedly delete `\"()\"`, `\"[]\"` and `\"{}\"` until nothing changes, then check the "
                 "string is empty. O(n²) but easy to explain.",
        "walk": """on `"([)]"`:

```
(   push           stack [(]
[   push           stack [(, []
)   top is [, needs (      -> False
```""",
        "follow": "with a `*` wildcard (LeetCode 678), track the range of possible open counts "
                  "`[low, high]`: `(` raises both, `)` lowers both, `*` lowers `low` and raises `high`; fail if "
                  "`high < 0`, succeed if `low` can reach 0. To report the first bad index, push indices "
                  "instead of characters.",
    },
    "binary-search": {
        "spot": "**sorted** input plus a lookup, or \"O(log n)\": halve the search range each step.",
        "brute": "scan left to right: O(n). Python's `x in nums` and `nums.index(x)` are this scan.",
        "walk": """on `[-1, 0, 3, 5, 9, 12]`, target 2:

```
lo hi mid  nums[mid]  move
0  5  2    3          3 > 2  -> hi = 1
0  1  0    -1         -1 < 2 -> lo = 1
1  1  1    0          0 < 2  -> lo = 2
lo > hi                       -> -1
```""",
        "follow": "first/last position of a repeated value: keep searching after a hit (`hi = mid - 1` "
                  "for the first). `bisect_left` / `bisect_right` do exactly that. The same loop works on "
                  "any **monotonic yes/no question**: see Split Workload (binary search on the answer).",
    },
    "max-subarray": {
        "spot": "\"best contiguous run\" where each step either extends the run or restarts it is **Kadane**, "
                "a one-variable DP.",
        "brute": "try every start and extend to every end with a running sum: O(n²). Recomputing each sum "
                 "from scratch is O(n³).",
        "walk": """on `[-2, 1, -3, 4, -1, 2, 1, -5, 4]`:

```
num       -2  1  -3  4  -1  2  1  -5  4
current   -2  1  -2  4   3  5  6   1  5     max(num, current + num)
best      -2  1   1  4   4  5  6   6  6
```""",
        "follow": "return the indices too: remember where `current` last restarted. Maximum **product** "
                  "subarray: track both the largest and the smallest product ending here (a negative flips "
                  "them). Circular array: answer is `max(kadane, total - min_subarray)` unless all are "
                  "negative.",
    },
    "group-anagrams": {
        "spot": "\"group items that are equivalent\" means a **canonical key** per item and a "
                "`defaultdict(list)` keyed by it.",
        "brute": "compare every word with every group's first word using a `Counter`: O(n²·k).",
        "walk": """on `["eat", "tea", "tan", "ate", "nat", "bat"]`:

```
eat -> "aet"   tea -> "aet"   tan -> "ant"
ate -> "aet"   nat -> "ant"   bat -> "abt"
groups: aet [eat, tea, ate]   ant [tan, nat]   abt [bat]
```""",
        "follow": "long words over a small alphabet: use a 26-count tuple as the key, O(k) instead of "
                  "O(k log k). Same idea for \"group strings that are shifts of each other\": key by the "
                  "differences between consecutive letters.",
    },
    "top-k-frequent": {
        "spot": "\"the k most / least frequent\" is **count, then select**: `Counter` plus a heap or "
                "`most_common`.",
        "brute": "count, then sort every distinct value by count: O(n + m log m). Fine to say; a heap of "
                 "size k is O(m log k), and bucket sort is O(n).",
        "walk": """on `[1, 1, 1, 2, 2, 3]`, k = 2:

```
Counter      {1: 3, 2: 2, 3: 1}
most_common  [(1, 3), (2, 2)]     -> [1, 2]
```""",
        "follow": "bucket sort: `buckets[count]` lists the values with that count; walk counts from n down "
                  "until you have k values (O(n)). Ties by smallest value: sort by `(-count, value)`. A "
                  "stream: keep the counts in a dict and answer `top(k)` with `heapq.nlargest`.",
    },
    "product-except-self": {
        "spot": "\"everything except me\" without division means **prefix and suffix** aggregates: the "
                "answer at `i` is (all to the left) × (all to the right).",
        "brute": "for each `i`, multiply all the others: O(n²). Dividing the total product by `nums[i]` is "
                 "O(n) but forbidden, and breaks on zeros.",
        "walk": """on `[1, 2, 3, 4]`:

```
left-to-right (product of everything before i):   [1, 1, 2, 6]
right-to-left suffix:   i=3 x1   i=2 x4   i=1 x12   i=0 x24
answer                                            [24, 12, 8, 6]
```""",
        "follow": "the same prefix/suffix trick answers \"max to the left and right\" (Trapping Rain "
                  "Water) and \"sum of everything except me\". With division allowed, handle zeros: one "
                  "zero means only that index is non-zero; two zeros mean all zeros.",
    },
    "longest-substring": {
        "spot": "\"longest contiguous stretch with a property\" that breaks when something repeats is a "
                "**sliding window**: grow the right end, move the left end only when the window breaks.",
        "brute": "check every substring for repeats with a set: O(n³), or O(n²) if you extend each start "
                 "until the first repeat.",
        "walk": """on `"pwwkew"`:

```
i  ch  last seen  start  window   length
0  p   -          0      p        1
1  w   -          0      pw       2
2  w   1          2      w        1     (jump past the old w)
3  k   -          2      wk       2
4  e   -          2      wke      3
5  w   2          3      kew      3     best 3
```""",
        "follow": "at most k distinct characters (LeetCode 340): a `Counter` of the window, shrink while "
                  "`len(counts) > k`. Longest repeating character replacement (LeetCode 424): shrink while "
                  "`window - most_common_count > k`.",
    },
    "merge-intervals": {
        "spot": "overlapping ranges, calendars or bookings: **sort by start**, then one sweep, because "
                "overlaps become neighbours.",
        "brute": "repeatedly scan all pairs, merging any two that overlap, until nothing changes: O(n²) "
                 "or worse.",
        "walk": """on `[[1, 3], [2, 6], [8, 10], [15, 18]]` (already sorted):

```
[1, 3]     merged [[1, 3]]
[2, 6]     2 <= 3: extend to 6        [[1, 6]]
[8, 10]    8 > 6: new interval        [[1, 6], [8, 10]]
[15, 18]   15 > 10: new interval      [[1, 6], [8, 10], [15, 18]]
```""",
        "follow": "insert one interval into a merged list: copy the ones ending before it, merge the "
                  "overlapping ones into it, copy the rest (O(n), no sort). Total covered length: merge, "
                  "then sum `end - start`. Meeting rooms needed at once: see Meeting Rooms.",
    },
    "climbing-stairs": {
        "spot": "\"how many ways to reach n\" where each step depends on the last one or two answers is a "
                "**recurrence**: Fibonacci-shaped DP.",
        "brute": "plain recursion `ways(n - 1) + ways(n - 2)` recomputes the same values exponentially "
                 "often: about 1.6ⁿ calls, hopeless at n = 50.",
        "walk": """for n = 5:

```
n      1  2  3  4  5
ways   1  2  3  5  8      each = previous two added
```""",
        "follow": "steps of size 1, 2 or 3: add a third term. Steps from a set `S`: "
                  "`ways[i] = sum(ways[i - s] for s in S if s <= i)`. Minimum cost to climb (LeetCode 746): "
                  "same shape with `min` instead of `+`.",
    },

    # ------------------------------------------------------------ graphs
    "number-of-islands": {
        "spot": "a grid where cells connect to neighbours and you count or measure **connected regions**: "
                "flood fill with BFS or DFS (or union-find).",
        "brute": "there's no simpler correct approach; the risk is re-counting cells. Each cell must be "
                 "visited once, which is what the visited marking does.",
        "walk": """on the example grid (4 x 5):

```
scan (0,0): land, islands = 1, flood (0,0) (0,1) (1,0) (1,1)
scan (2,2): land, islands = 2, flood (2,2)
scan (3,3): land, islands = 3, flood (3,3) (3,4)
every other cell is water or already visited -> 3
```""",
        "follow": "largest island: return the flood's size and keep the max. Cells turning into land one "
                  "at a time: union-find (see Islands Online). Islands that don't touch the border "
                  "(LeetCode 1254): flood from the border first and remove those.",
    },
    "build-order": {
        "spot": "\"X must happen before Y\" for every pair, and you need an order: **topological sort**. "
                "\"Smallest first among the ready ones\" swaps the queue for a heap.",
        "brute": "repeatedly scan all tasks for one whose dependencies are all done: O(n²) and still needs "
                 "cycle detection (no progress in a full scan means a cycle).",
        "walk": """on the example (`build -> test`, `lint -> test`, `test -> deploy`):

```
in-degree   build 0, lint 0, test 2, deploy 1     heap [build, lint]
pop build   test -> 1                             heap [lint]
pop lint    test -> 0, push test                  heap [test]
pop test    deploy -> 0, push deploy              heap [deploy]
pop deploy                                         -> [build, lint, test, deploy]
```""",
        "follow": "parallel waves: process the queue level by level (everything ready at once is one "
                  "wave). Minimum total time with durations: the longest path through the DAG, computed in "
                  "topological order. Report a cycle: DFS with three colours, and the back edge you find "
                  "closes the cycle.",
    },
    "fewest-hops": {
        "spot": "\"fewest steps\" on an **unweighted** graph is BFS. Blocked nodes are simply never "
                "enqueued.",
        "brute": "DFS over every path, keeping the shortest: exponential in the worst case, and DFS does "
                 "not find shortest paths on its own.",
        "walk": """on the example, `api` to `db`:

```
hops 0   api
hops 1   auth, cache
hops 2   db (from auth)        -> 2
with cache and auth down: api has no usable neighbour -> -1
```""",
        "follow": "the path itself: record `parent[next] = node` when you enqueue and walk back from the "
                  "target. Weighted links: Dijkstra (see Broadcast Time). Single points of failure: "
                  "articulation points (Tarjan), or try removing each node and re-run BFS for small graphs.",
    },
    "broadcast-time": {
        "spot": "shortest times from one source with **non-negative weights**: Dijkstra. \"When does "
                "everyone have it?\" is the maximum of those shortest times.",
        "brute": "Bellman-Ford relaxes every edge n - 1 times: O(n·E). BFS is wrong here because edges "
                 "have different weights.",
        "walk": """on `n = 4`, links `2->1 (1)`, `2->3 (1)`, `3->4 (1)`, source 2:

```
heap (0, 2)     pop 2 at 0: push (1, 1), (1, 3)
pop 1 at 1      no outgoing links
pop 3 at 1      push (2, 4)
pop 4 at 2      every server reached; max time = 2
```""",
        "follow": "which server is last: track the argmax with the smallest label on ties. A processing "
                  "delay k per server: add k to every edge out of a server that isn't the source. "
                  "Negative weights would need Bellman-Ford.",
    },
    "team-groups": {
        "spot": "\"transitively connected\" groups from pairs, especially when pairs arrive over time: "
                "**union-find** (or BFS over an adjacency list for a one-off).",
        "brute": "BFS from every unvisited person over an adjacency list is O(n + pairs) too; union-find "
                 "shines when you need the answer after each pair.",
        "walk": """on `n = 5`, pairs `[0, 1], [1, 2], [3, 4]`:

```
start      groups 5   {0} {1} {2} {3} {4}
union 0 1  groups 4   {0, 1} ...
union 1 2  groups 3   {0, 1, 2}
union 3 4  groups 2   {0, 1, 2} {3, 4}      -> [2, 3]
```""",
        "follow": "after each pair: keep `groups` and `size[root]` up to date inside `union`. List the "
                  "groups: bucket people by `find(person)`. Which pair would split a group: that's a "
                  "**bridge** (Tarjan's low-link), not a union-find question.",
    },

    # ------------------------------------------------------------ queues
    "moving-average": {
        "spot": "\"the last k items\" with O(1) updates is a **fixed-size window**: a deque plus a running "
                "total.",
        "brute": "store everything and recompute `sum(values[-size:])` on each call: O(size) per call.",
        "walk": """with `size = 3`:

```
next(1)  window [1]        total 1    -> 1.0
next(3)  window [1, 3]     total 4    -> 2.0
next(5)  window [1, 3, 5]  total 9    -> 3.0
next(7)  drop 1: [3, 5, 7] total 15   -> 5.0
```""",
        "follow": "time-based window: store `(timestamp, value)` and pop from the left while the oldest is "
                  "too old. Window maximum in O(1) amortised: a monotonic deque of decreasing values.",
    },
    "rate-limiter": {
        "spot": "\"at most N events in any window of W\" is a **sliding window log**: a deque of accepted "
                "timestamps, expired from the left.",
        "brute": "keep every timestamp and count the ones in `(t - window, t]` on each call: O(n) per "
                 "call, and memory grows forever.",
        "walk": """with `RateLimiter(3, 10)`:

```
allow(1)   accepted [1]          True
allow(2)   accepted [1, 2]       True
allow(3)   accepted [1, 2, 3]    True
allow(4)   none expire (<= -6); 3 in window      False (not recorded)
allow(11)  drop 1 (<= 1); 2 in window -> [2, 3, 11]    True
```""",
        "follow": "per user: a dict of deques. Fixed-window counter: O(1) memory but allows bursts of 2N "
                  "across a window edge. Token bucket: `tokens = min(capacity, tokens + elapsed * rate)`, "
                  "allow if `tokens >= 1`.",
    },
    "round-robin": {
        "spot": "\"take from the front, maybe put back at the end\" is a **queue simulation**: `deque` with "
                "`popleft` and `append`.",
        "brute": "simulate one time unit at a time: O(total duration), which is huge for long jobs. Run "
                 "whole slices instead.",
        "walk": """on `[["A", 5], ["B", 2], ["C", 4]]`, quantum 2:

```
time 0   A runs 2 -> t 2, 3 left, back      queue B C A
time 2   B runs 2 -> t 4, done   [B, 4]     queue C A
time 4   C runs 2 -> t 6, 2 left            queue A C
time 6   A runs 2 -> t 8, 1 left            queue C A
time 8   C runs 2 -> t 10, done  [C, 10]    queue A
time 10  A runs 1 -> t 11, done  [A, 11]
```""",
        "follow": "arrival times: before each slice, move arrived jobs into the queue, and jump the clock "
                  "forward when it's empty. Two workers: a heap of `(free_at, worker)` decides who takes the "
                  "next slice. Priorities: one queue per level, always serve the highest non-empty one.",
    },
    "ticket-queue": {
        "spot": "\"always serve the most urgent, ties by arrival\" is a **priority queue** with a sequence "
                "number as the tie-breaker.",
        "brute": "a list and `max(...)` on every `next()`: O(n) per call. Sorting after every `add` is "
                 "O(n log n) per call.",
        "walk": """on the example (`heapq` is a min-heap, so priorities are negated):

```
add t1 (1)  push (-1, 0, t1)
add t2 (5)  push (-5, 1, t2)
add t3 (5)  push (-5, 2, t3)
add t4 (3)  push (-3, 3, t4)
next -> (-5, 1, t2)   next -> (-5, 2, t3)   next -> (-3, 3, t4)   next -> (-1, 0, t1)
```""",
        "follow": "cancel in O(log n): lazy deletion, mark the id cancelled and skip it when it reaches the "
                  "top. Ageing: store the arrival time and bump priorities periodically, or compute an "
                  "effective priority when popping.",
    },

    # ------------------------------------------------------------ caching
    "lru-cache": {
        "spot": "O(1) lookup **and** O(1) \"which is oldest?\" means a hash map plus an ordering structure: "
                "`OrderedDict` in Python, a dict plus a doubly linked list in Java.",
        "brute": "a dict plus a list of keys in use order: `list.remove(key)` on every access is O(n).",
        "walk": """with capacity 2:

```
put(1, 1)   order [1]
put(2, 2)   order [1, 2]
get(1) -> 1 order [2, 1]       (1 is now the most recent)
put(3, 3)   over capacity: evict 2      order [1, 3]
get(2) -> -1
```""",
        "follow": "without `OrderedDict`: a dict from key to node, and a doubly linked list with sentinel "
                  "head and tail; move a node to the tail on use, evict from the head. LFU cache "
                  "(LeetCode 460): buckets of keys per frequency, plus the current minimum frequency.",
    },
    "cache-hit-rate": {
        "spot": "\"how would a cache behave on this stream?\" is a **simulation**: run the real eviction "
                "policy and count.",
        "brute": "a list in recency order with `remove` and `insert`: O(capacity) per request. "
                 "`OrderedDict` makes it O(1).",
        "walk": """on `[1, 2, 1, 3, 2, 4, 1]`, capacity 2:

```
1 miss [1]       2 miss [1, 2]     1 hit [2, 1]
3 miss evict 2 -> [1, 3]           2 miss evict 1 -> [3, 2]
4 miss evict 3 -> [2, 4]           1 miss evict 2 -> [4, 1]
hits 1, misses 6
```""",
        "follow": "FIFO instead of LRU: don't `move_to_end` on a hit. Smallest capacity for a 50% hit rate: "
                  "hits only grow with capacity for LRU, so binary search the capacity.",
    },
    "ttl-cache": {
        "spot": "LRU plus expiry: the same `OrderedDict`, with an expiry time stored next to each value.",
        "brute": "scan every entry for expired ones on every operation: O(n) each. Here a scan only on an "
                 "over-capacity `put` is acceptable; the follow-up makes it cheap.",
        "walk": """on the example (capacity 2):

```
put a (expires 2), put b (expires 100)    order [a, b]
get(a, 1) -> 1                            order [b, a]
put c at 5: over capacity; a expired (5 >= 2) -> drop it; no LRU eviction needed
get(b, 6) -> 2
```""",
        "follow": "O(log n) cleanup: a min-heap of `(expiry, key)`, popping while the top has expired "
                  "(skip stale heap entries whose key was overwritten). Stats: three counters. Threads: one "
                  "`threading.Lock` around each public method, since `move_to_end` mutates shared state.",
    },
    "cached-prices": {
        "spot": "repeated slow calls with the same inputs: **memoise** within the request, then rebuild "
                "the answer in input order.",
        "brute": "one HTTP call per SKU in the list, repeats included: the grader counts the calls.",
        "walk": """on `["A1", "B2", "A1"]`:

```
A1  not cached -> GET /price/A1   cache {A1: 33.99}
B2  not cached -> GET /price/B2   cache {A1: 33.99, B2: 35.99}
A1  cached
result [33.99, 35.99, 33.99]      2 HTTP calls
```""",
        "follow": "a batch endpoint: one call with `skus=\",\".join(distinct)`. A 60-second cache across "
                  "calls: store `(price, fetched_at)` and refetch when stale. Concurrency: "
                  "`ThreadPoolExecutor().map(fetch, distinct)` for the distinct SKUs.",
    },

    # ------------------------------------------------------------ OOP
    "bank-accounts": {
        "spot": "a class with a few operations on shared state: one dict as the **single source of "
                "truth**, and every method validates before it mutates.",
        "brute": "a list of `[id, balance]` pairs scanned on each call: O(n) per operation and easy to get "
                 "wrong on transfers.",
        "walk": """on a short session:

```
open("a", 100)            True       {a: 100}
open("b", 0)              True       {a: 100, b: 0}
transfer("a", "b", 150)   False      not enough money: nothing moves
transfer("a", "b", 40)    True       {a: 60, b: 40}
withdraw("zz", 5)         -1         unknown account
```""",
        "follow": "history: a list of `(kind, amount, balance_after)` per account. Overdraft: compare "
                  "against `-limit` instead of 0. A `@dataclass Account` puts the rules next to the data; "
                  "say which you'd pick and why (fewer moving parts vs. room to grow).",
    },
    "leaderboard": {
        "spot": "totals per player plus \"top k\": a dict of totals and a **sort key** `(-score, name)` "
                "(or a heap of size k).",
        "brute": "re-sorting all players on every `top(k)` is O(n log n); fine for small boards, and "
                 "`heapq.nsmallest(k, ...)` with the same key is O(n log k).",
        "walk": """on the example:

```
ann +50, bob +80, cat +50, ann +40      totals {ann: 90, bob: 80, cat: 50}
key (-score, name): (-90, ann) (-80, bob) (-50, cat)
top(2) -> [ann, bob]
reset(bob); top(2) -> [ann, cat]
```""",
        "follow": "`rank(player)` fast: a sorted container of `(-score, name)` (e.g. `bisect` on a sorted "
                  "list for small n, or a balanced tree / `sortedcontainers` at scale). A 7-day window: "
                  "store timestamped scores and subtract the ones that expire.",
    },

    # ------------------------------------------------------------ APIs
    "api-active-users": {
        "spot": "fetch, then shape the data in Python: one GET, a comprehension, `sorted`.",
        "brute": "there's nothing slower to compare with; the risk is skipping `timeout=` and "
                 "`raise_for_status()`.",
        "walk": """of the calls:

```
GET /users           200  [{"name": "Ada", "active": true}, {"name": "Bob", "active": false}, ...]
keep active          ["Ada", ...]
sorted               -> ["Ada", ...]
```""",
        "follow": "thousands of users: the endpoint would paginate (see Pagination). Case-insensitive "
                  "sorting: `sorted(names, key=str.casefold)`.",
    },
    "api-user-email": {
        "spot": "a status code that means \"not found\" is an **answer**, not an error: check it before "
                "`raise_for_status()`.",
        "brute": "wrapping everything in `try/except Exception: return None` also hides real failures "
                 "(500s, timeouts), which is the wrong behaviour.",
        "walk": """of two calls:

```
GET /users/1    200 {"email": "ada@example.com", ...}   -> "ada@example.com"
GET /users/42   404 {"error": "user 42 not found"}       -> None
GET /users/7    500                                      -> raise_for_status() raises
```""",
        "follow": "distinguish \"not found\" from \"server down\" for the caller: return `None` for 404 "
                  "and let other errors raise. Retries for 5xx: see Retry.",
    },
    "api-team-filter": {
        "spot": "the API can filter: pass **query parameters** with `params=` and let the server do the "
                "work.",
        "brute": "fetch every user and filter in Python: correct, but more data over the wire, and the "
                 "task asks for server-side filtering.",
        "walk": """of the call:

```
GET /users?team=platform&active=true     (requests builds the query string from params)
200 [{"id": 3, ...}, {"id": 1, ...}]
sorted ids -> [1, 3]
```""",
        "follow": "booleans in query strings are strings: send `\"true\"`, not `True` (which `requests` "
                  "sends as `\"True\"`). Several teams: `params={\"team\": [\"a\", \"b\"]}` repeats the key.",
    },
    "api-create-todo": {
        "spot": "creating something is a **POST with a JSON body**; the response (201) carries the new "
                "object's id.",
        "brute": "building the JSON string yourself with `data=json.dumps(...)` works but forgets the "
                 "`Content-Type` header; `json=` sets both.",
        "walk": """of the call:

```
POST /todos  {"title": "Buy milk", "completed": false}
201 {"id": 7, "title": "Buy milk", "completed": false}     -> 7
POST /todos  {"title": ""}  -> 400 -> raise_for_status() raises
```""",
        "follow": "idempotency: a retried POST can create duplicates; real APIs accept an "
                  "`Idempotency-Key` header (Stripe does). Validate the title before sending to save a "
                  "round trip.",
    },
    "api-pagination": {
        "spot": "a `next_page` (or cursor) field means a **loop until it's null**.",
        "brute": "guessing a page count, or fetching only page 1, misses data; looping on the field the "
                 "API gives you is the only correct approach.",
        "walk": """of the calls:

```
GET /orders?page=1   data [25.5, 10.0]   next_page 2     total 35.5
GET /orders?page=2   data [4.25]         next_page null  total 39.75   -> 39.75
```""",
        "follow": "cursor pagination (`next_cursor`) works the same way. Money: sum in `Decimal` or cents "
                  "and round once at the end, not per page.",
    },
    "api-auth-profile": {
        "spot": "log in once, then send the token on every call: a `requests.Session` with "
                "`session.headers[\"Authorization\"] = f\"Bearer {token}\"`.",
        "brute": "passing `headers=` to every call works; a session just removes the repetition and reuses "
                 "the connection.",
        "walk": """of the calls:

```
POST /login {"username": "ada", "password": "..."}   200 {"token": "t-123"}
GET /profile  Authorization: Bearer t-123            200 {"display_name": "Ada"}  -> "Ada"
bad password: POST /login -> 401                      -> None
```""",
        "follow": "an expired token (401 on the profile call): log in again once and retry. Never log the "
                  "token or the password.",
    },
    "api-retry": {
        "spot": "an unreliable dependency with a **retryable** status (503, 429): a bounded retry loop with "
                "backoff.",
        "brute": "`while True:` retrying forever hangs the caller when the service is really down; no "
                 "sleep hammers it while it's struggling.",
        "walk": """of the calls:

```
attempt 1   503   sleep 0.05
attempt 2   503   sleep 0.10
attempt 3   200 {"value": 21}   -> 21
five 503s in a row -> raise
```""",
        "follow": "exponential backoff with jitter (`base * 2 ** attempt * random.random()`); honour a "
                  "`Retry-After` header; never retry 4xx errors other than 429.",
    },
    "api-spend-by-user": {
        "spot": "combining two endpoints by id is a **client-side join**: index one side in a dict, walk "
                "the other.",
        "brute": "for every order, scan the user list for its owner: O(users × orders).",
        "walk": """of the calls:

```
GET /users          [{"id": 1, "name": "Ada"}, {"id": 2, "name": "Linus"}]   totals {1: 0, 2: 0}
GET /orders?page=1  user 1: 25.5, user 2: 13.37                                totals {1: 25.5, 2: 13.37}
GET /orders?page=2  user 1: 24.25, next_page null                              totals {1: 49.75, 2: 13.37}
names -> {"Ada": 49.75, "Linus": 13.37}
```""",
        "follow": "orders for unknown users: decide (skip, or report them). Money: accumulate in cents. "
                  "Many pages: fetch them concurrently once you know the page count.",
    },
}
