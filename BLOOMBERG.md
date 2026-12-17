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

Every question below comes from a single 2026 report. "Pattern" links to the template on the
[80/20 page](/core).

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

## Mock rounds

Turn on **Interview mode** on each problem (hidden tests, timer, no editorial) and do both
problems of a mock back to back.

| Mock | First problem | Second problem | Source |
|------|---------------|----------------|--------|
| A | [Add Two Numbers II](/problem/bb-add-two-numbers-ii) | [Decode String](/problem/decode-string) | Reported pair (October 2026) |
| B | [Longest Palindromic Substring](/problem/bb-longest-palindrome) | [Validate a Binary Search Tree](/problem/validate-bst) | Reported pair |
| C | [Merge Intervals](/problem/merge-intervals) with a full dry run | [Find the Tree Root](/problem/bb-tree-root) | Not a reported pair: two shorter reported problems |
| D | [Active Users in the Last Five Minutes](/problem/bb-active-users) | [Duplicate Records Within a Time Window](/problem/bb-duplicate-records) | Not a reported pair: the two stream questions |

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

## Patterns to have ready

All eight problems use templates from the [80/20 page](/core): [linked
lists](/core#core-linked-list), [stack](/core#core-stack), [intervals](/core#core-intervals),
[sliding window](/core#core-window), [hash map](/core#core-hashmap), [tree
DFS](/core#core-tree-dfs), [two pointers](/core#core-two-pointers) and
[heap](/core#core-heap). On the [problem list](/), the topic filter shows every problem for each.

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

## The reported questions

| # | Problem | Last asked | Pattern | What's probed |
|---|---------|-----------|---------|---------------|
| 1 | [Underground System](/problem/underground-system) (a variant) | 2026-06-16 | [O(1) design](/core#core-design) | Clarifying the twist; running totals against stored trips; an open check-in with no check-out; narrating throughout |
| 2 | [Find the Tree Root](/problem/bb-tree-root) | 2026-02-25 | [Hash map / sets](/core#core-hashmap) | Noisy input, forests and cycles, streaming; then a harder follow-up |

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
