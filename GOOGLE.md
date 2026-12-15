# Google coding interviews

Everything for Google's coding rounds in one place: the loop, how a 45-minute round goes,
writing code in a Google Doc, the 41 practice problems grouped by topic, the follow-up chain
interviewers use, Python traps, and the templates to have in your fingers. It pulls together
the candidate reports behind the problems and the pitfalls found while building them.

[TOC]

## The loop

From candidate reports in 2025–26. Ask your recruiter which rounds **you** have; they'll tell you.

| Stage | What happens |
|---|---|
| Phone screen (1–2 × 45 min) | One algorithm problem, usually a reworked medium, almost always with a follow-up |
| Onsite (3–4 × 45 min) | 2–3 coding rounds (one main problem plus follow-ups each) and 1 Googleyness & Leadership round |
| Solution Design (some L4 loops since Sep 2026, 60 min) | APIs, data model, how sub-systems fit, prioritisation and testing. Narrower than classic system design. See [the Solution Design round](/system-design#google-l4-the-solution-design-round) |
| No dedicated low-level design round | Some coding problems feel like small class design ([Versioned Settings Store](/problem/g-snapshot-array), [Rate-Limited Log Printer](/problem/g-message-gate)) |
| Environment | Often a **Google Doc**: no highlighting, no autocomplete, no running code. You may have to write your own tree-node class. This trips up more people than the algorithms |

## What the interviewer is judging

Unlike an OA, nobody runs hidden tests. The interviewer watches how you get to the code and
writes it up. Four things show up in every write-up:

1. **Problem solving.** You ask the right clarifying questions, find a working idea, and
   improve it. Saying the brute force first and why it's too slow counts in your favour.
2. **Algorithms and data structures.** You pick the right structure and can say why, with
   the time and space complexity.
3. **Coding.** Correct, readable code without the editor's help: good names, small helpers,
   no off-by-one errors on the boundaries you discussed.
4. **Communication.** You think out loud, take hints well, and test your own code by tracing it.

**Follow-ups decide the outcome.** The typical chain: a twist ("now friends can unfriend", "land
is added one cell at a time"), then K inputs or many queries, then a stream, then data too big
for memory. One candidate passed after only **discussing** the follow-up well; another was
rejected for not finishing a union-find follow-up. Leave 10–15 minutes for it.

## Minute by minute in a 45-minute round

| Time | What to do |
|------|------------|
| 0–5 | Restate the problem. Ask about input size, duplicates, empty input, negative numbers, what to return when there's no answer. Write one small example in the doc. |
| 5–10 | Say the brute force and its complexity. Then the better idea, with its complexity. Get a nod before you code. |
| 10–25 | Code it. Helpers with clear names; say what each part does as you write it. |
| 25–30 | **Dry-run** the small example line by line, writing the variables' values. Fix bugs out loud. Then name the edge cases and check one. |
| 30–45 | The follow-up. Discuss first (what changes, what the new complexity is); code it if asked. |

## Writing code in a Google Doc

- **Nothing runs.** Your trace *is* the test. Practise with **Interview mode + Doc mode** on a
  problem page: Doc mode turns off highlighting, autocomplete and Run, and asks you to predict
  one example's output by hand before you Submit; Submit tells you whether the trace matched.
- **Indentation is yours.** Use 4 spaces and keep functions short so blocks stay readable.
- **Nothing is predefined.** Be ready to write `class TreeNode` or `class ListNode` (fields and
  constructor) at the top, and the imports you use.
- **Write the signature first** with type hints: `def merge(intervals: list[list[int]]) -> list[list[int]]:`.
  It tells the interviewer what you think the input and output are.
- **Don't erase a wrong idea in silence.** Say why it fails and what replaces it.

## The 41 practice problems

Two sets, both reported in Google interviews and cross-referenced with LeetCode where one
matches. Do them with **Interview mode** on; **Doc mode** for the second time through.

### Google Screen: one function, about 30 minutes

The questions whose full statement was known. Suggested order: easiest first.

| # | Problem | The idea | The trap |
|---|---------|----------|----------|
| 1 | [Count Distinct Elements in Every Window](/problem/gs-distinct-window) | fixed-size sliding window with a `Counter` | delete a key when its count drops to 0, or `len` counts values that left |
| 2 | [Largest Island Perimeter](/problem/gs-island-perimeter) | flood fill; count edges facing water or the border | recursion on a 300 × 300 island; a lake's edges count too |
| 3 | [Root of the Largest Tree](/problem/gs-largest-tree-root) | child lists, roots are parents never seen as children | a 100,000-node chain (no recursion); ties go to the smallest root id |
| 4 | [Tilt a 2048 Board](/problem/gs-tilt-2048) | solve one row tilted left; reverse and transpose for the rest | a merged tile can't merge again; `right` merges from the right edge |
| 5 | [Longest-Match String Tokenization](/problem/gs-tokenize) | trie; remember the last complete key while walking | the deepest node reached may not be a key (`abc` when only `ab` is) |
| 6 | [Find the Median of a Large Array](/problem/gs-median-large) | quickselect with a random pivot, O(n) on average | a three-way split for duplicates; `/ 2`, not `// 2`, for even lengths |
| 7 | [Largest Value in Two BSTs](/problem/gs-common-bst) | two reverse in-order iterators, like merging sorted lists | advance the iterator holding the **larger** value |

### Google L4: one problem plus follow-ups, 45 minutes

Each problem has 3 parts: the main question, then the follow-ups the interviewer would ask,
unlocked one at a time. Graphs come up most, so start there.

- **Graphs: union-find, BFS, topological sort, shortest paths.**
  [Friend Groups Over Time](/problem/g-friend-groups),
  [Islands on a Live Map](/problem/g-islands-online),
  [Course Plan](/problem/g-course-plan),
  [Relabelling Product Codes](/problem/g-word-ladder),
  [The Catalogue's Secret Alphabet](/problem/g-alien-order),
  [Merging Ordered Playlists](/problem/g-merge-orders),
  [Hiking Across Rising Water](/problem/g-bottleneck-path),
  [Expanding Config Templates](/problem/g-template-expand),
  [Disk Usage of a Folder](/problem/g-folder-sizes).
- **Intervals and sweeps.**
  [Booking the Conference Floor](/problem/g-meeting-rooms),
  [On-Call Coverage Timeline](/problem/g-oncall-timeline),
  [Rental Fleet and CPU Pool](/problem/g-rental-fleet),
  [Booking Paid Gigs](/problem/g-job-profit),
  [Ad Slot Timeline Overwrites](/problem/g-range-overwrite).
- **Arrays, windows and two pointers.**
  [Longest Healthy Stretch](/problem/g-healthy-stretch),
  [Sliding Parcels on a Conveyor](/problem/g-lr-swaps),
  [Duplicate-Free Ranges](/problem/g-unique-ranges),
  [Nightly Batch Across Machines](/problem/g-split-workload).
- **Design a small structure.**
  [Versioned Settings Store](/problem/g-snapshot-array),
  [Feature Flags as of a Time](/problem/g-timestamped-store),
  [Latency Dashboard Moving Average](/problem/g-stream-average),
  [Backend Pool with Random Picks](/problem/g-random-pool),
  [Rate-Limited Log Printer](/problem/g-message-gate),
  [Most Active Users in a Chat Log](/problem/g-active-users).
- **Trees and tries.**
  [Who Do We Both Report To?](/problem/g-org-chart),
  [Flipping One Input of a Circuit](/problem/g-expr-flips),
  [Routing Requests to Handlers](/problem/g-url-router).
- **Dynamic programming.**
  [Search Box Without Spaces](/problem/g-query-segmentation),
  [Longest Downhill Ski Run](/problem/g-ski-routes),
  [Nesting Shipping Crates](/problem/g-nesting-boxes),
  [Nightly Jobs Under Two Budgets](/problem/g-two-budget-jobs).
- **Backtracking and simulation.**
  [Host-Name Patterns](/problem/g-brace-expansion),
  [Is This a Winning Mahjong Hand?](/problem/g-mahjong),
  [Warehouse Robot](/problem/g-warehouse-robot) (a custom simulation, the kind you won't find on LeetCode).

Each problem's **Editorial** tab starts with *How to spot it* and a *Brute force*, has a
*Walkthrough* you can compare your dry run with, and ends with *Follow-ups*. The
**Discussion** section (after the last part) has the stream and memory questions.

### Topics, by how often they show up

1. **Graphs, by far the most.** Union-find ("friend connections over time"), BFS/DFS on grids
   (Number of Islands variants), topological sort (Course Schedule variants). Know Dijkstra.
2. **Intervals:** meeting-room scheduling, sweeps over start and end events.
3. **Arrays, sliding window, two pointers:** "longest subarray with at most one change".
4. **Trees, heaps, hashing:** steady background.
5. **DP:** shows up, but less than graphs.

**Skip** segment trees, Fenwick trees and max-flow: no recent L4 report needed them. Union-find
and topological sort are the "advanced" topics that come up, so know them cold.

## The follow-up chain

Have an answer ready for each step, for any problem:

| The interviewer says | What usually changes |
|---|---|
| "Now the input changes over time" (add, remove, toggle) | An online structure: union-find for adds, a heap with lazy deletion, a balanced order kept with `bisect` |
| "Answer many queries" | Precompute once (prefix sums, sorting, an index), then answer each in O(1) or O(log n); or sort the queries offline |
| "The data arrives as a stream" | Keep only a window or a summary: a deque, a `Counter`, two heaps for the median |
| "It doesn't fit in memory" | Process in chunks, external sort and merge (`heapq.merge`), shard by key, or binary search over values with one counting pass each |
| "Return the actual path / items, not just the number" | Store a parent pointer or the choice at each step, then walk back |
| "What if there are ties / duplicates?" | Say the tie-break rule, put it in the sort key or heap tuple |

## Python traps for Java developers

- **Recursion limit is about 1,000 frames.** A 10,000-node chain or a 300 × 300 grid needs an
  explicit stack or a `deque`. Say this when you choose DFS.
- **`heapq` is a min-heap of plain values.** For a max-heap push `-value`. Push tuples
  `(priority, seq, item)` with a counter `seq` so ties never compare the items.
- **`[[0] * n] * m`** repeats one row `m` times; use `[[0] * n for _ in range(m)]`.
- **`/` is always a float, `//` floors toward minus infinity:** `-7 // 2 == -4`. Ints never overflow.
- **Mutable default arguments** (`def f(seen=set())`) are shared between calls; use `None`.
- **`list.pop(0)` is O(n);** use `collections.deque.popleft()` for BFS.
- **Strings are immutable:** build a list and `"".join(parts)`, not `+=` in a loop.
- **`@functools.cache` on a method** keeps `self` alive; for DP, put the cached helper inside
  the function so each call gets a fresh cache.

## Cheat sheet

Templates to write from memory in a doc, without autocomplete.

```python
from collections import defaultdict, deque, Counter
import heapq, bisect
from functools import cache

# BFS on a grid: shortest number of steps
def bfs(grid, start, goal):
    rows, cols = len(grid), len(grid[0])
    queue, seen = deque([(start, 0)]), {start}
    while queue:
        (r, c), dist = queue.popleft()
        if (r, c) == goal:
            return dist
        for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "#" and (nr, nc) not in seen:
                seen.add((nr, nc))  # mark when pushed, not when popped
                queue.append(((nr, nc), dist + 1))
    return -1

# Union-find with path halving and union by size
parent, size = {}, {}
def find(x):
    parent.setdefault(x, x)
    size.setdefault(x, 1)
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x
def union(a, b):
    ra, rb = find(a), find(b)
    if ra == rb:
        return False
    if size[ra] < size[rb]:
        ra, rb = rb, ra
    parent[rb] = ra
    size[ra] += size[rb]
    return True

# Topological sort (Kahn): returns None when there is a cycle
def topo_order(nodes, edges):
    graph, indegree = defaultdict(list), {n: 0 for n in nodes}
    for a, b in edges:  # a must come before b
        graph[a].append(b)
        indegree[b] += 1
    queue = deque(n for n in nodes if indegree[n] == 0)
    order = []
    while queue:
        node = queue.popleft()
        order.append(node)
        for nxt in graph[node]:
            indegree[nxt] -= 1
            if indegree[nxt] == 0:
                queue.append(nxt)
    return order if len(order) == len(indegree) else None

# Dijkstra: graph[u] = [(v, weight), ...], weights >= 0
def dijkstra(graph, source):
    dist = {source: 0}
    heap = [(0, source)]
    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:
            continue  # a stale entry
        for v, w in graph[u]:
            if d + w < dist.get(v, float("inf")):
                dist[v] = d + w
                heapq.heappush(heap, (d + w, v))
    return dist

# Binary search on the answer: the smallest x in [lo, hi] where ok(x) is True
def first_true(lo, hi, ok):
    while lo < hi:
        mid = (lo + hi) // 2
        if ok(mid):
            hi = mid
        else:
            lo = mid + 1
    return lo

# Merge intervals
def merge(intervals):
    merged = []
    for start, end in sorted(intervals):
        if merged and start <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])
    return merged

bisect.bisect_left(sorted_list, x)       # first index with value >= x
bisect.bisect_right(sorted_list, x) - 1  # last index with value <= x
```

## Googleyness and Leadership

One onsite round is behavioural. Prepare **6–7 STAR stories with numbers** and practise them
out loud with the timed scenarios on [Role Prep](/fde#google-googleyness-leadership).
Disagreement comes up most, and expect "what would you do differently?" after every story.
Many questions are **hypotheticals** ("your teammate keeps missing deadlines, what do you do?"):
clarify, go to the person first, escalate only after, then bridge to a real story. There are
model answers on [Role Prep](/fde#hypothetical-questions-what-would-you-do-if).

## The day before and the day of

- [ ] Solve two problems cold in Doc mode, against the clock, without the editorial.
- [ ] Write the cheat sheet once from memory: BFS, union-find, topological sort, Dijkstra.
- [ ] Have your clarifying questions ready: size of n, duplicates, empty input, what to return when there's no answer.
- [ ] Have your stories ready, each with a number in it.
- [ ] In the round: say the brute force, agree on the approach, code, **dry-run**, state the complexity, then take the follow-up.
