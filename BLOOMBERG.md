<!-- stage: bb-phone -->

## The format

What the 2026 reports describe:

- **Two problems in one slot is common.** A team phone screen asked
  [Add Two Numbers II](/problem/bb-add-two-numbers-ii) and then
  [Decode String](/problem/decode-string); another asked
  [Longest Palindromic Substring](/problem/bb-longest-palindrome) with
  [Validate a Binary Search Tree](/problem/validate-bst). With two problems the interviewer
  wants a **clean, bug-free implementation quickly**, not a long design discussion: the Add Two
  Numbers II report suggests about 20 minutes for it.
- **A complete dry run can be required.** One 60-minute screen
  ([Merge Intervals](/problem/merge-intervals)) made a full dry run after the code part of the
  format.
- **Senior screens add stream processing.** [Duplicate Records Within a Time
  Window](/problem/bb-duplicate-records) and [Active Users in the Last Five
  Minutes](/problem/bb-active-users) are small to code, but the follow-ups (memory bounded by
  the window, late events, sharding) are graded explicitly.
- **Warm-ups lead into harder follow-ups.** [Find the Tree Root](/problem/bb-tree-root) was a
  warm-up before a harder question on the same input format, so keep the first answer short
  and the code modular.
- **Some prompts leave a rule open on purpose.** In [Candy Crush 1D](/problem/bb-candy-crush-1d)
  the order of removals changes the answer, and in [Round-Robin Tournament
  Schedules](/problem/bb-round-robin-schedule) the count depends on whether reordered rounds
  are a new schedule. Ask before coding; each problem's statement shows the rule it settles on.

If your screen is 90 minutes with two problems, plan about 35 minutes for each problem,
including the dry run, and keep 10 minutes for follow-ups and your own questions.

## How to run each problem

1. **Restate and clarify.** Input format, sizes, and the rule the report says is probed:
   the window boundary (inclusive or not), what counts as a duplicate, whether input arrives
   in order. Write the answers down as one-line comments.
2. **Say the approach and its complexity before coding.** Name the pattern ("sort, then
   sweep"; "two stacks, prepend the result"). If you start with brute force, say so, and say
   what you'll improve.
3. **Code it cleanly**, narrating decisions as you go, not every keystroke.
4. **Dry run on the example, out loud**, tracking the variables in a small table: the current
   merged interval, the stack contents, the carry. This catches most off-by-one errors before
   the interviewer does.
5. **Test the edges:** empty input, one element, the exact boundary, duplicates, a long input
   (would recursion overflow?).
6. **Answer the follow-up**: state time and space, then the variant they ask for.

## The reported questions

Each question below comes from a single 2026 report, except Collatz Sequence Steps, which was
only listed by title (no date or details). "Pattern" links to the template on the [80/20
page](/core).

| # | Problem | Last asked | Pattern | What's probed |
|---|---------|-----------|---------|---------------|
| 1 | [Add Two Numbers II](/problem/bb-add-two-numbers-ii) | 2026-10-05 | [Linked list](/core#core-linked-list), [stack](/core#core-stack) | The no-reversal follow-up and its space cost; the final carry; lists of different lengths |
| 2 | [Decode String](/problem/decode-string) | 2026-10-05 (same slot) | [Stack](/core#core-stack) | Nested brackets, counts with several digits |
| 3 | [Merge Intervals](/problem/merge-intervals) | 2026-08-07 | [Intervals](/core#core-intervals) | A complete dry run; whether touching ends overlap |
| 4 | [Duplicate Records Within a Time Window](/problem/bb-duplicate-records) | 2026-07-09 | [Sliding window](/core#core-window), [hash map](/core#core-hashmap) | Recognising the pattern (it isn't an LRU cache); evicting expired entries |
| 5 | [Longest Palindromic Substring](/problem/bb-longest-palindrome) | not given | [Two pointers](/core#core-two-pointers) (expand around center) | "Can you do better?": describe Manacher's O(n) |
| 6 | [Validate a Binary Search Tree](/problem/validate-bst) | not given | [Tree DFS](/core#core-tree-dfs) | Bounds against in-order traversal; the integer-overflow edge |
| 7 | [Active Users in the Last Five Minutes](/problem/bb-active-users) | 2026-05-03 | [Sliding window](/core#core-window), [heap](/core#core-heap) | Duplicate users in the window; the 300-second boundary; late events; sharding |
| 8 | [Find the Tree Root](/problem/bb-tree-root) | 2026-02-25 | [Hash map / sets](/core#core-hashmap), [graph DFS](/core#core-graph-dfs) | Noisy input; forests and cycles; streaming |
| 9 | [Round-Robin Tournament Schedules](/problem/bb-round-robin-schedule) | 2026-02-22 | [Backtracking](/core#core-backtracking) | Breaking symmetry so each schedule appears once; the bye for odd n; one schedule by the circle method |
| 10 | [Candy Crush 1D](/problem/bb-candy-crush-1d) | 2026-01-22 | [Stack](/core#core-stack) | Runs longer than k; removal order; run-length input; streaming |
| 11 | [Meeting Rooms II](/problem/meeting-rooms-ii) | 2026-01-17 | [Intervals](/core#core-intervals), [heap](/core#core-heap) | Heap of end times against the sweep; a meeting ending as another starts; which meeting goes in which room |
| 12 | [Collatz Sequence Steps](/problem/bb-collatz-steps) | not given | [Hash map](/core#core-hashmap) (memoisation) | No details reported; the app has the standard step count and the longest-chain follow-up |

## Mock rounds

Turn on **Interview mode** on each problem (hidden tests, timer, no editorial) and do both
problems of a mock back to back.

| Mock | First problem | Second problem | Source |
|------|---------------|----------------|--------|
| A | [Add Two Numbers II](/problem/bb-add-two-numbers-ii) | [Decode String](/problem/decode-string) | Reported pair (October 2026) |
| B | [Longest Palindromic Substring](/problem/bb-longest-palindrome) | [Validate a Binary Search Tree](/problem/validate-bst) | Reported pair |
| C | [Merge Intervals](/problem/merge-intervals) with a full dry run | [Find the Tree Root](/problem/bb-tree-root) | Not a reported pair: two shorter reported problems |
| D | [Active Users in the Last Five Minutes](/problem/bb-active-users) | [Duplicate Records Within a Time Window](/problem/bb-duplicate-records) | Not a reported pair: the two stream questions |
| E | [Meeting Rooms II](/problem/meeting-rooms-ii) | [Candy Crush 1D](/problem/bb-candy-crush-1d) | Not a reported pair: two January 2026 problems |
| F | [Collatz Sequence Steps](/problem/bb-collatz-steps) | [Round-Robin Tournament Schedules](/problem/bb-round-robin-schedule) | Not a reported pair: a short one, then a hard one |

## What each report adds

**Add Two Numbers II.** The prompt was LeetCode 445 unchanged. Implement it twice: once by
reversing both lists, once with two stacks and head insertion so the inputs stay untouched,
then compare the space costs out loud (O(1) extra against O(m + n)). Drill
Add Two Numbers (LeetCode 2) first so the carry loop is automatic. Common bugs: dropping the
final carry, misaligning lists of different lengths, building the result in the wrong order.

**Merge Intervals.** Sort by start, then sweep once. In the standard form touching ends
overlap (`[1, 4]` and `[4, 5]` merge); confirm it if the interviewer changes the problem.
Keep the dry run concrete: show how the current merged interval changes as each interval is
processed, then state O(n log n) time for the sort.

**Duplicate Records Within a Time Window.** Candidates shorthand it as "the LRU question",
which costs time: it's sliding-window duplicate detection, and only the eviction looks like
LRU. Before coding, ask what defines a duplicate (the text alone, or text and title), the
output format (full lines or ids), and whether timestamps arrive in order. The memory
discussion is graded: content mapped to its latest timestamp, with expired entries removed, keeps
memory proportional to the window.

**Longest Palindromic Substring.** Expand around each center (odd and even); that's the
expected baseline at O(n^2) time and O(1) space. For "can you do better", describe Manacher's
algorithm: reuse the mirror center's radius inside the furthest-reaching palindrome.

**Validate a Binary Search Tree.** Expect to compare the two approaches: passing `(low, high)`
bounds down, against checking that an in-order traversal is strictly increasing. The overflow
edge is a Java one: a node equal to `Integer.MAX_VALUE` breaks bounds that start at
`Integer.MAX_VALUE`, so use `long` bounds or `null` for "no bound". In Python,
`float("-inf")` and `float("inf")` have no such problem; say so.

**Active Users in the Last Five Minutes.** Settle the boundary first (is an event exactly
300 seconds old still active?) and test exactly that second. Keep a count per user so a user
leaves only when their last event in the window expires. If timestamps can arrive out of
order, a queue no longer works: use a min-heap (Java: a `TreeMap` of timestamp buckets). At
scale, shard by user id so each user is on one shard and the per-shard counts add up without
double counting.

**Find the Tree Root.** The set difference (all nodes minus children) is five lines; it's the
warm-up that should leave time for the harder follow-up. Raise input problems before you're
asked: a node with two parents, a cycle, several roots, a child that's never defined. The
report's harder follow-up ("bucketize by boundary") isn't described, so it isn't in the app;
if you get it, ask for the exact definition before coding.

**Round-Robin Tournament Schedules.** The report asks for every schedule, so it's
backtracking, and the hard part is symmetry: the lowest unmatched team takes the left slot
(so pairs aren't built twice), and team 1's opponent names the round (so the same rounds in
another order aren't counted again). Check the counts: 1 schedule for 4 teams and 6 for 6.
For odd n, add a ghost team: playing it is the bye. If the interviewer only wants one
schedule, the circle method builds it in O(n^2).

**Candy Crush 1D.** A stack of `[char, count]` runs, but pop a run only when it's
**complete** (a different character arrives, or the input ends). The report's own note pops
when the count reaches k, which leaves `"a"` for `"aaaa"` instead of `""`. Ask which run
goes first when several can be removed: the order changes the answer (the problem shows an
example). The run-length and streaming variants reuse the same stack.

**Meeting Rooms II.** Two accepted answers: sort by start with a min-heap of end times, or
sort the starts and the ends separately and sweep. A meeting that ends at 10 frees its room
for one starting at 10 (pop when the earliest end is `<=` the start). The follow-up asks
which room each meeting gets; that needs the heap version, with the room id stored next to
each end time. LeetCode 252 (can one person attend all meetings?) is the warm-up form.

**Collatz Sequence Steps.** Only the title was listed, so expect the standard question: count
the steps to 1, then the longest chain below a limit, where caching the answers for smaller
starts is the point. In Python, use `//` and note that ints don't overflow (Java's `long`
does, past 2^63).

## Patterns to have ready

The phone-screen problems use templates from the [80/20 page](/core): [linked
lists](/core#core-linked-list), [stack](/core#core-stack), [intervals](/core#core-intervals),
[sliding window](/core#core-window), [hash map](/core#core-hashmap), [tree
DFS](/core#core-tree-dfs), [two pointers](/core#core-two-pointers), [heap](/core#core-heap)
and [backtracking](/core#core-backtracking). On the [problem list](/), the topic filter shows
every problem for each.

<!-- stage: bb-onsite -->

## The format

What the reports describe:

- **Communication during implementation is graded.** In one onsite coding round the
  interviewer explicitly graded that the candidate kept narrating while writing the code, as
  heavily as a correct first version.
- **Known problems come back as variants.** The same round asked a variant of Design
  Underground System (LeetCode 1396), and the report expects the interviewer to add a
  requirement mid-round. Ask your clarifying questions early, before committing to a data model.
- **Warm-ups lead into follow-ups.** [Find the Tree Root](/problem/bb-tree-root) was also
  reported at the onsite stage, as a warm-up before a harder question on the same edge format.
- **The first answer gets pushed.** In [Equal Character
  Frequency](/problem/bb-equal-frequency) the interviewer asked for better time and space after
  the first working version; in [Gas Tank Grid Reachability](/problem/bb-gas-grid) the
  follow-ups test why the obvious BFS is wrong. Have the complexity argument ready, not just
  the code.
- **Phone-screen questions come back.** [Round-Robin Tournament
  Schedules](/problem/bb-round-robin-schedule), [Candy Crush 1D](/problem/bb-candy-crush-1d)
  and [Meeting Rooms II](/problem/meeting-rooms-ii) were reported at both stages; their notes
  are on the phone-screen tab.

## The reported questions

| # | Problem | Last asked | Pattern | What's probed |
|---|---------|-----------|---------|---------------|
| 1 | [Underground System](/problem/underground-system) (a variant) | 2026-06-16 | [O(1) design](/core#core-design) | Clarifying the twist; running totals against stored trips; an open check-in with no check-out; narrating throughout |
| 2 | [Find the Tree Root](/problem/bb-tree-root) | 2026-02-25 | [Hash map / sets](/core#core-hashmap) | Noisy input, forests and cycles, streaming; then a harder follow-up |
| 3 | [Round-Robin Tournament Schedules](/problem/bb-round-robin-schedule) | 2026-02-22 | [Backtracking](/core#core-backtracking) | Symmetry breaking; the bye; one schedule directly |
| 4 | [Gas Tank Grid Reachability](/problem/bb-gas-grid) | 2026-01-31 | [Graph BFS](/core#core-graph-bfs), [grid](/core#core-grid) | Gas as part of the state; why visiting each cell once is wrong; optional refuelling |
| 5 | [Candy Crush 1D](/problem/bb-candy-crush-1d) | 2026-01-22 | [Stack](/core#core-stack) | Runs longer than k; removal order; run-length input; streaming |
| 6 | [Equal Character Frequency (Remove One)](/problem/bb-equal-frequency) | 2026-01-21 | [Hash map](/core#core-hashmap) | The count-of-counts conditions, including the case of one distinct character; optimal time and space |
| 7 | [Meeting Rooms II](/problem/meeting-rooms-ii) | 2026-01-17 | [Intervals](/core#core-intervals), [heap](/core#core-heap) | Heap against sweep; touching meetings; room assignment |

## What the onsite-only reports add

**Gas Tank Grid Reachability.** The trap the report names: a BFS that marks each cell visited
once is wrong, because a later visit can arrive with more gas (after a detour to a station).
Make gas part of the state, `(row, col, gas)`, or keep the most gas seen per cell and only
revisit with more. Clarify whether stations refill every time and whether you can wait in
place. For the fewest moves, plain BFS is enough because every move costs 1; the report's
notes suggest Dijkstra, which is only needed when moves cost different amounts.

**Equal Character Frequency (Remove One).** Count the characters, then count the counts. One
removal works only if the counts have one of a few shapes: all equal with each character once
or only one character; one character with count 1 and the rest equal; or one character one
above the rest. The report's part 2 wording ("exactly one position") is off: `aaa` is True
and any of three positions works, so it means "remove exactly one character". The
generalisation in the report's notes is LeetCode 1224 (the longest prefix), which the app
includes as part 3.

## Underground System: preparing for the variant

The app's [Underground System](/problem/underground-system) is the base problem: two hash maps,
one from customer id to the open `(station, time)` check-in, and one from the route
`(start, end)` to a running `(total_time, count)`. Every operation, including the average, is
O(1). Write it cold first.

The report doesn't say which variant was asked. It names possible twists: an average over a
time window, rules about direction, or filtering by customer. Before any code, write your
clarifying questions where the interviewer can see them, for example:

- Is A to B the same route as B to A?
- Can a customer check in again without checking out? Reject, overwrite, or count the open
  trip as abandoned?
- Does the average cover all trips, or only recent ones (and recent by check-in or by
  check-out time)?
- Which operations are called most often, and how many trips can there be?

Then practise extending your solution live, talking as you go. These are practice prompts to
write yourself; the app has no tests for them:

1. **Recent trips only:** `get_average_time(start, end, since)` averages the trips that ended
   at or after `since`. A running total can't do this; keep each route's `(end_time,
   duration)` list in time order and use prefix sums with `bisect` to sum a suffix in
   O(log n).
2. **Busiest routes:** `top_routes(k)` returns the `k` routes with the most trips. Sort the
   route counts (O(r log r)), or `heapq.nlargest(k, ...)` for O(r log k).
3. **Abandoned check-ins:** report customers checked in for more than an hour without a
   check-out, given the current time.

The follow-ups from the report: running `(total, count)` against storing every trip (O(1)
memory per route, but no medians or time windows), and a customer with an open check-in and
no check-out yet (it must not count in any average until it's closed).

## Narrating while you code

What "keeps narrating" sounds like in practice:

- Before a data structure: "I'll key open check-ins by customer id, because check-out has to
  find them in O(1)."
- Before a branch: "If the customer has no open check-in, I'll raise, because silently
  ignoring it would hide a bug upstream. Is that what you'd want?"
- After a block: "That's check-in and check-out done; the average is just total over count."
- When you change your mind: say so and why, rather than going quiet while you rewrite.

Keep it to decisions and reasons; reading the code aloud line by line doesn't help.
