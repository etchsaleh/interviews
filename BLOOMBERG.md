<!-- stage: bb-phone -->

## The format

**Your technical screen:** one **90-minute** interview on **HackerRank** with **two coding
problems** and their follow-ups. Bloomberg's candidate guide describes the coding as two
60-minute rounds, a day-1 screen and a day-2 coding round; in this loop they're one session, so
this tab covers both: every question reported for either round, and the language questions the
guide says the coding round adds.

| Part | Time | What happens |
|------|------|--------------|
| Introductions | about 5 min | The interviewers introduce themselves; you walk through recent projects, and they may dig into the technical detail. Have 2–3 reasons for wanting Bloomberg ready already here. |
| Problem 1 | about 35 min | An **open-ended** problem: clarify and gather requirements first, then implement, dry-run, test, and take the follow-up. |
| Problem 2 | about 35 min | The same, often harder, or a small class design (a cache, a todo list, a grep). |
| Your questions | 5–10 min | Impact, scale, projects, tech stack, culture. |

The guide asks candidates **not to use AI tools** (ChatGPT, Copilot or similar) at any point in
the technical interviews. Your code should **run** by the end: some teams execute it.

**What the guide says the coding round adds:** the discussion goes beyond the algorithm to
**concurrency and thread safety, object-oriented design (polymorphism, encapsulation,
inheritance), memory management and error handling**, plus questions on the language your CV
highlights. The section [Language questions to have
answers for](#bb-phone-language-questions-to-have-answers-for) covers these.

**What the reports add:**

- **Two problems in one slot is common.** A team phone screen asked
  [Add Two Numbers II](/problem/bb-add-two-numbers-ii) and then
  [Decode String](/problem/decode-string); another asked
  [Longest Palindromic Substring](/problem/bb-longest-palindrome) with
  [Validate a Binary Search Tree](/problem/validate-bst). The interviewer wants a **clean,
  bug-free implementation** of each, not a long design discussion.
- **A complete dry run can be required.** One screen
  ([Merge Intervals](/problem/merge-intervals)) made a full dry run part of the format.
- **Communication during implementation is graded.** In one coding round the interviewer
  explicitly graded that the candidate kept narrating while writing the code, as heavily as a
  correct first version.
- **The first answer gets pushed.** In [Equal Character
  Frequency](/problem/bb-equal-frequency) the interviewer asked for better time and space after
  the first working version; in [Gas Tank Grid Reachability](/problem/bb-gas-grid) the
  follow-ups test why the obvious BFS is wrong. Have the complexity argument ready, not just
  the code.
- **Known problems come back as variants.** One round asked a variant of Design Underground
  System (LeetCode 1396), and the report expects the interviewer to add a requirement
  mid-round. Ask your clarifying questions early, before committing to a data model.
- **Small class designs are common.** A todo list, a simplified grep, a subway map and caches
  were all reported, graded on the class layout (what each piece owns) as much as on
  correctness.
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

**Timing.** About 35 minutes per problem: roughly 5 to clarify and agree the approach, 20 to
code, and 5–10 to dry-run, test and take the follow-up. If the first problem is still open
around the 45-minute mark, say where you are and move on: leave yourself the full slot for the
second.

## How you're scored

The guide names four criteria. What each looks like in the room:

| Criterion | What it means in practice |
|-----------|---------------------------|
| **Problem solving** | Break the problem down, ask clarifying questions, compare approaches by their trade-offs, take hints, and adapt when the requirements change. Optimal, simple or creative solutions score best. |
| **Coding fluency** | Readable, well-structured code that handles the expected cases; the right data structures; error conditions and edge cases handled; and you test it. |
| **Communication** | Explain clearly at the right level of detail, listen to the question actually asked, and adjust to the interviewer. |
| **Culture add** | Collaboration, inclusivity and integrity; what you bring that's different. Shows in how you work with the interviewer, not only in the behavioural rounds. |

The guide's own tips for the coding part, condensed: ask before you code (and when stuck);
raise edge cases with the interviewer even if you won't handle them all; write a first version
and then **refine** it, which they value; **drive** the conversation, proposing approaches and
their pros and cons yourself; and watch the clock.

## What interviewers say goes wrong

Two Bloomberg engineers' advice in the guide, paraphrased:

- **Don't marry your first solution.** If the interviewer suggests another approach, or asks
  for one when you think you're done, you're probably off track: they're steering you. Being
  able to change direction counts for more than finishing a weak algorithm.
- **Think out loud, and offer options.** Early on there are no bad ideas. Give two or three
  approaches and ask which one they'd like you to pursue: an interviewer who chose the
  direction is on your side.
- **Treat it like a work project.** Pin down the data and the contracts (inputs, outputs,
  errors) before coding. If you hit a dead end or missed a requirement, step back and re-plan
  rather than piling code onto a wrong assumption.
- **Show real fluency.** Use the language's stronger features and the right advanced data
  structures, not just loops and arrays; candidates who list a language but don't show it
  stand out for the wrong reason.

## Before the day

- **Get used to HackerRank's editor.** The guide recommends it. The warm-ups in the guide's
  practice list (below) are on HackerRank, so do a few there: some read their input from
  standard input, as in the guide's screenshot.
- **Know your stdin template** in case the problem reads input:

  ```python
  import sys

  def main():
      data = sys.stdin.read().split()   # all tokens; or sys.stdin.readline() per line
      ...

  if __name__ == "__main__":
      main()
  ```

- **Pick your language deliberately.** The rounds are language-agnostic, but the guide says
  interviewers may ask about the language your CV highlights. If you'll code in Python but your
  CV is mostly another language, expect questions on both (listed further down this tab).
- **No AI tools** during any technical interview: practise the way you'll be tested.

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

Each question comes from a single report (2026 unless the date says otherwise), except the
ones marked "Not given": Collatz Sequence Steps, Pascal's Triangle, Trapping Rain Water and
Valid Triangle Number were listed by title only, and N-ary Huffman Decoding and Top K Frequent
Words with a one-line description. "Reported at" says which of the guide's two coding rounds
the report came from (the screen, the onsite coding round, or both); in your loop they're one
session. "Pattern" links to the template on the [80/20 page](/core).

| # | Problem | Last asked | Reported at | Pattern | What's probed |
|---|---------|-----------|-------------|---------|---------------|
| 1 | [Add Two Numbers II](/problem/bb-add-two-numbers-ii) | 2026-10-05 | Screen | [Linked list](/core#core-linked-list), [stack](/core#core-stack) | The no-reversal follow-up and its space cost; the final carry; lists of different lengths |
| 2 | [Decode String](/problem/decode-string) | 2026-10-05 (same slot) | Both | [Stack](/core#core-stack) | Nested brackets, counts with several digits; recursion against an explicit stack; complexity in terms of the output length |
| 3 | [Merge Intervals](/problem/merge-intervals) | 2026-08-07 | Screen | [Intervals](/core#core-intervals) | A complete dry run; whether touching ends overlap |
| 4 | [Duplicate Records Within a Time Window](/problem/bb-duplicate-records) | 2026-07-09 | Screen | [Sliding window](/core#core-window), [hash map](/core#core-hashmap) | Recognising the pattern (it isn't an LRU cache); evicting expired entries |
| 5 | [Longest Palindromic Substring](/problem/bb-longest-palindrome) | not given | Screen | [Two pointers](/core#core-two-pointers) (expand around center) | "Can you do better?": describe Manacher's O(n) |
| 6 | [Validate a Binary Search Tree](/problem/validate-bst) | not given | Screen | [Tree DFS](/core#core-tree-dfs) | Bounds against in-order traversal; the integer-overflow edge |
| 7 | [Active Users in the Last Five Minutes](/problem/bb-active-users) | 2026-05-03 | Screen | [Sliding window](/core#core-window), [heap](/core#core-heap) | Duplicate users in the window; the 300-second boundary; late events; sharding |
| 8 | [Find the Tree Root](/problem/bb-tree-root) | 2026-02-25 | Both | [Hash map / sets](/core#core-hashmap), [graph DFS](/core#core-graph-dfs) | Noisy input; forests and cycles; streaming |
| 9 | [Round-Robin Tournament Schedules](/problem/bb-round-robin-schedule) | 2026-02-22 | Both | [Backtracking](/core#core-backtracking) | Breaking symmetry so each schedule appears once; the bye for odd n; one schedule by the circle method |
| 10 | [Candy Crush 1D](/problem/bb-candy-crush-1d) | 2026-01-22 | Both | [Stack](/core#core-stack) | Runs longer than k; removal order; run-length input; streaming |
| 11 | [Meeting Rooms II](/problem/meeting-rooms-ii) | 2026-01-17 | Both | [Intervals](/core#core-intervals), [heap](/core#core-heap) | Heap of end times against the sweep; a meeting ending as another starts; which meeting goes in which room |
| 12 | [Collatz Sequence Steps](/problem/bb-collatz-steps) | not given | Not given | [Hash map](/core#core-hashmap) (memoisation) | No details reported; the app has the step count, the longest chain up to a limit, and the harder ranking question (LeetCode 1387) |
| 13 | [Pascal's Triangle](/problem/bb-pascal-triangle) | not given | Not given | [1-D DP](/core#core-dp-1d) | No details reported; the app has all rows, one row in O(k) space, and entries modulo a prime |
| 14 | [Wordle Feedback and a Minimax Solver](/problem/bb-wordle) | 2026-10-23 | Screen | [Hash map](/core#core-hashmap) (counting) | Repeated letters: greens first, then yellows left to right; a minimax solver built on your own feedback function |
| 15 | [Shortest Path with K Wall Breaks](/problem/bb-grid-wall-breaks) | 2026-08-07 | Both | [Graph BFS](/core#core-graph-bfs), [grid](/core#core-grid) | Breaks left as part of the state; the early exit; keeping the most breaks seen per cell |
| 16 | [LRU Cache](/problem/lru-cache), then [LRU, LFU and a Pluggable Policy](/problem/bb-cache-eviction) | 2026-07-28 | Both | [O(1) design](/core#core-design), [linked list](/core#core-linked-list) | Sentinels and private list helpers; LFU; eviction behind a policy interface; thread safety, TTL, eviction callbacks |
| 17 | [Top-K Frequent Tickers](/problem/bb-top-k-tickers) | 2026-01-26 | Both | [Heap](/core#core-heap), [hash map](/core#core-hashmap) | Which call is hot; the tie-break; deleting an absent symbol; exact against approximate at scale |
| 18 | [Flatten a Multilevel Doubly Linked List](/problem/bb-flatten-multilevel) | 2026-01-22 | Both | [Linked list](/core#core-linked-list) | Every `prev` rewired; the recursive version, then the iterative one |
| 19 | Lottery System: [Backend Pool with Random Picks](/problem/g-random-pool) | 2026-01-22 | Both | [O(1) design](/core#core-design) | Swap with the last element and fix the moved element's index; duplicates allowed (LeetCode 381) |
| 20 | [String to Integer (atoi)](/problem/bb-atoi) | 2026-01-04 | Screen | [Parse and simulate](/core#core-parse-simulate) | Naming the edge cases first; the overflow check before the multiply; INT_MIN's extra value |
| 21 | [Word Search](/problem/word-search) | 2026-01-01 | Both | [Backtracking](/core#core-backtracking), [grid](/core#core-grid) | DFS rather than BFS; marking cells in place and restoring them; Word Search II with a trie |
| 22 | [Minimum Steps to Make Two Strings Anagrams](/problem/bb-anagram-steps) | not given | Screen | [Hash map](/core#core-hashmap) | Counts, not positions; why the total shortfall is the answer |
| 23 | [Trapping Rain Water](/problem/trapping-rain-water) | not given | Not given | [Two pointers](/core#core-two-pointers) | Listed by title only, with no stage or details |
| 24 | [Underground System](/problem/underground-system) (a variant) | 2026-06-16 | Onsite | [O(1) design](/core#core-design) | Clarifying the twist; running totals against stored trips; an open check-in with no check-out; narrating throughout |
| 25 | [Gas Tank Grid Reachability](/problem/bb-gas-grid) | 2026-01-31 | Onsite | [Graph BFS](/core#core-graph-bfs), [grid](/core#core-grid) | Gas as part of the state; why visiting each cell once is wrong; optional refuelling |
| 26 | [Equal Character Frequency (Remove One)](/problem/bb-equal-frequency) | 2026-01-21 | Onsite | [Hash map](/core#core-hashmap) | The count-of-counts conditions, including the case of one distinct character; optimal time and space |
| 27 | [Minimum Cost Flight Split](/problem/bb-flight-split) | 2026-06-04 | Onsite | [Greedy](/core#core-greedy) | Why sorting by the cost difference is right (the exchange argument); exactly k to one city; the DP on request |
| 28 | [Subway Network Connectivity](/problem/bb-subway) | 2026-02-25 | Onsite | [Union-find](/core#core-union-find), [graph BFS](/core#core-graph-bfs) | One query against many; links added at runtime; the route itself; writing negative tests yourself |
| 29 | [Todo List (OOP Design)](/problem/bb-todo-list) | 2026-01-04 | Onsite | [O(1) design](/core#core-design) | Ids never reused; insertion order; done-state fetched, never cached |
| 30 | [Binary Tree Vertical Order Traversal](/problem/bb-vertical-order) | 2026-01-04 | Onsite | [Tree DFS](/core#core-tree-dfs) (here BFS) | BFS order inside a column; columns without a sort; the tie-by-value variant (LeetCode 987) |
| 31 | [Friends of Appropriate Ages](/problem/bb-friend-requests) | 2025-11-22 | Onsite | [Prefix sum](/core#core-prefix-sum), [hash map](/core#core-hashmap) (buckets) | Bucket by age instead of checking pairs; the strict lower bound; the self-request |
| 32 | [Simplified Grep](/problem/bb-grep) | 2025-11-22 | Onsite | [Parse and simulate](/core#core-parse-simulate) | Source, matcher and formatter kept apart; flags that compose; clarifying questions first |
| 33 | [Valid Triangle Number](/problem/bb-valid-triangle) | not given | Not given | [Two pointers](/core#core-two-pointers) | Listed by title only; the app has LeetCode 611 and a counting follow-up for long lists |
| 34 | [N-ary Huffman Decoding](/problem/bb-huffman-decode) | not given | Not given | [Parse and simulate](/core#core-parse-simulate) | One pointer that resets to the root at each leaf; the app adds a stream of codes and encoding |
| 35 | [Top K Frequent Words, Then a Stream](/problem/bb-top-k-words) | not given | Not given | [Heap](/core#core-heap), [hash map](/core#core-hashmap) | The alphabetical tie-break in a size-k heap; the stream follow-up |

## Mock rounds

Turn on **Interview mode** on each problem (hidden tests, timer, no editorial) and do both
problems of a mock back to back in one **90-minute** sitting: about 35 minutes each, with the
rest for introductions and questions, as on the day.

| Mock | First problem | Second problem | Source |
|------|---------------|----------------|--------|
| A | [Add Two Numbers II](/problem/bb-add-two-numbers-ii) | [Decode String](/problem/decode-string) | Reported pair (October 2026) |
| B | [Longest Palindromic Substring](/problem/bb-longest-palindrome) | [Validate a Binary Search Tree](/problem/validate-bst) | Reported pair |
| C | [Merge Intervals](/problem/merge-intervals) with a full dry run | [Find the Tree Root](/problem/bb-tree-root) | Not a reported pair: two shorter reported problems |
| D | [Active Users in the Last Five Minutes](/problem/bb-active-users) | [Duplicate Records Within a Time Window](/problem/bb-duplicate-records) | Not a reported pair: the two stream questions |
| E | [Meeting Rooms II](/problem/meeting-rooms-ii) | [Candy Crush 1D](/problem/bb-candy-crush-1d) | Not a reported pair: two January 2026 problems |
| F | [Collatz Sequence Steps](/problem/bb-collatz-steps) | [Round-Robin Tournament Schedules](/problem/bb-round-robin-schedule) | Not a reported pair: a short one, then a hard one |
| G | [Pascal's Triangle](/problem/bb-pascal-triangle) | [Duplicate Records Within a Time Window](/problem/bb-duplicate-records) | Not a reported pair: a warm-up, then a stream question |
| H | [Minimum Steps to Make Two Strings Anagrams](/problem/bb-anagram-steps) | [Flatten a Multilevel Doubly Linked List](/problem/bb-flatten-multilevel) | Not a reported pair: the anagram question was the first of two in its screen; the second wasn't named |
| I | [Wordle Feedback and a Minimax Solver](/problem/bb-wordle), all three parts | (none) | Reported as one round: the feedback function, then the solver |
| J | [String to Integer (atoi)](/problem/bb-atoi) | [Top-K Frequent Tickers](/problem/bb-top-k-tickers) | Not a reported pair: a warm-up, then a design question |
| K | [Todo List (OOP Design)](/problem/bb-todo-list) | [Binary Tree Vertical Order Traversal](/problem/bb-vertical-order) | Not a reported pair: two onsite questions from January 2026 |
| L | [Friends of Appropriate Ages](/problem/bb-friend-requests) | [Simplified Grep](/problem/bb-grep) | Not a reported pair: two onsite questions from November 2025 |
| M | [Valid Triangle Number](/problem/bb-valid-triangle) | [N-ary Huffman Decoding](/problem/bb-huffman-decode) | Not a reported pair: two title-only questions |
| N | [Top K Frequent Words, Then a Stream](/problem/bb-top-k-words) | [Subway Network Connectivity](/problem/bb-subway) | Not a reported pair: a heap question, then a graph design |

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
the steps to 1, then the longest chain up to a limit, where caching the answers for smaller
starts is the point. The harder version is LeetCode 1387 (sort a range by step count, then
pick the k-th): the same cache, then a sort with the key `(steps, value)`. In Python, use `//`
and note that ints don't overflow (Java's `long` does, past 2^63).

**Pascal's Triangle.** Also listed by title only. The usual ladder: all rows (LeetCode 118),
one row in O(k) space by updating right to left (LeetCode 119), then single entries for big
rows. Know where Java overflows (an `int` holds rows up to 33, a `long` up to 66) and, for
the last step, factorials modulo a prime with Fermat inverses.

**Wordle Feedback and a Minimax Solver.** Hand-trace the duplicate-letter examples before
coding: greens claim their letters first, then yellows go left to right while unclaimed copies
last. A set instead of a counter is the classic bug, and it silently breaks the solver built on
top. The report describes the minimax idea but not its tie-breaks; the app fixes them (prefer a
guess that could still be the answer, then alphabetical) so each turn has one right answer.

**Shortest Path with K Wall Breaks.** LeetCode 1293. Breaks left belong in the BFS state; a
visited flag per cell is wrong. The report's early exit (`k >= m + n - 3` gives `m + n - 2`)
relies on the start and end cells being open, which the problem guarantees. Its memory note
("O(m * n) with the max-breaks trick") is about the table: the queue can still hold a cell more
than once.

**LRU Cache.** The report lists a chain of follow-ups: the object model (sentinel nodes,
private list helpers), thread safety, TTL, an eviction callback, LFU, persistence. One loop
started from a given LRU implementation and asked for a refactor behind an eviction-policy
interface that also supports LFU. [LRU Cache](/problem/lru-cache) is the core;
[LRU, LFU and a Pluggable Policy](/problem/bb-cache-eviction) covers LFU (LeetCode 460), the
refactor and the callback, and its discussion covers thread safety and TTL.

**Top-K Frequent Tickers.** The online version of Top K Frequent Elements: counts change, and
`topK` is called far more often than insert or delete. Ask about the tie-break (the report says
interviewers like to add LeetCode 692's alphabetical rule) and what deleting an absent symbol
does. A lazy max-heap or LFU-style count buckets keep `topK` cheap; Count-Min Sketch is the
answer when exactness can go.

**Flatten a Multilevel Doubly Linked List.** LeetCode 430. The graded bug is the back link:
after splicing a child list in, the old next node's `prev` must point to the child list's tail.
Expect to write it recursively and then iteratively; the app's part 2 nests 100,000 levels so
only a version without recursion passes.

**Lottery System.** LeetCode 380 under another name (add a participant, remove one, pick a
winner, each O(1)). The app's [Backend Pool with Random Picks](/problem/g-random-pool) is the
same structure (a list plus a map from value to index; remove by swapping with the last
element) with weighted picks and retries as follow-ups. The lottery version returns -1 when
empty, where the pool raises; confirm which the interviewer wants. Be ready for duplicates
(LeetCode 381: a map from value to a set of indices).

**String to Integer (atoi).** LeetCode 8, as a warm-up. List the edge cases out loud before
coding (spaces only, a lone sign, two signs, leading zeros, overflow partway through). The
graded detail is overflow: in Java, compare against `Integer.MAX_VALUE / 10` before
multiplying. The report says "skip leading whitespace"; LeetCode skips spaces only, and the app
follows LeetCode.

**Word Search.** DFS with backtracking: mark a cell (for example with `#`), recurse into the
four neighbours, restore it. The report's follow-ups: why DFS and not BFS (BFS must store
partial paths), the O(m * n * 4^L) worst case, returning the path itself, and Word Search II
with a trie.

**Minimum Steps to Make Two Strings Anagrams.** The report gives no wording, only the
canonical form (LeetCode 1347): sum the positive differences between the letter counts. The
app adds the append-to-either-string variant (LeetCode 2186) as a follow-up.

**Trapping Rain Water and Decode String.** Trapping Rain Water was only listed by title. Decode
String came with follow-ups: recursion against an explicit stack (the stack survives deep
nesting), complexity in terms of the output's length, malformed input, and a variant with the
count after the group, `(ab){3}`, where only the parsing changes.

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

**Minimum Cost Flight Split.** LeetCode 1029, then exactly `k` people to one city. Write the
total as everyone's New York cost plus `sf - ny` for each person sent to San Francisco, and the
greedy (sort by that difference) follows. Interviewers test whether you can defend it with the
exchange argument, and some ask for the `dp[i][j]` version after the greedy; the problem's
discussion has both.

**Subway Network Connectivity.** Clarify direction (two-way by default) and how many queries
(many). One query is a BFS; many are union-find, which also absorbs links added at runtime.
The route itself needs an adjacency list and BFS with parent pointers, since union-find only
knows whether two stations are connected. The report says the candidate is expected to write
tests, including negative ones (two separate islands), without being asked.

**Todo List (OOP Design).** A dict from id to text gives O(1) add and delete and keeps
insertion order (Java's `LinkedHashMap`). Ids come from a counter that never resets.
Done-state belongs to the external `check_todo`, so `get_todo` asks it each time. The report
also says `get_todo` should be O(n) in its output size; with only `check_todo(id)` that's not
possible, since every live entry has to be checked, and the report's own notes later say O(n)
worst case.

**Binary Tree Vertical Order Traversal.** LeetCode 314: BFS with the column in the queue,
tracking the smallest and largest column so no sort is needed. A DFS puts deeper nodes first
in some columns. The live follow-up is LeetCode 987: ties within a column and row go by value,
which is a sort on `(row, value)`.

**Friends of Appropriate Ages.** LeetCode 825. The report says the third rule is implied by the
first two when ages are at most 120; in fact rule 2 alone implies it (`B > 100 > A` means
`B > A`), for any ages. Count people per age and multiply counts for each pair of ages in
range, subtracting the self-request on the diagonal. The prefix-sum version is the optional
follow-up; the app's part 2 removes the age bound, which needs sorting and binary search.

**Simplified Grep.** Graded on structure: a line source (an iterator, never read whole), a
matcher built once from the pattern and flags, and a formatter. Case-insensitive, invert and
regex change the matcher; line numbers change the formatter. Ask before coding about case, the
line-number format, line boundaries and the empty pattern; the app fixes all four.

**Valid Triangle Number.** Listed by title only; LeetCode 611 is the usual form. Sort, fix the
longest side, and sweep the other two with two pointers, adding `j - i` whenever the pair works:
O(n^2). Be ready to say why one check (`a + b > c`) is enough once sorted. The app adds a
follow-up where the list is long but lengths are small, solved by counting lengths.

**N-ary Huffman Decoding.** One pointer: follow child `code` from the current node, emit at a
leaf, reset to the root. Clarify how the tree is given and what happens on bad input (an index
out of range, or codes ending mid-character). Natural follow-ups, both in the app: codes arriving
in chunks (keep the pointer between calls) and encoding (one walk builds each character's path).

**Top K Frequent Words.** LeetCode 692: count, then the k highest by count with ties
alphabetical. The trap is the size-k heap's comparator: it must evict the lowest count and, on
ties, the alphabetically largest word. For the stream follow-up, ask what "stream" means:
words keep arriving and `top` is asked any time (a lazy heap, as in Top-K Frequent Tickers);
too many words to count exactly (Space-Saving or Count-Min Sketch); or only the last few
minutes (a window, where counts also go down).

## Patterns to have ready

The reported problems use templates from the [80/20 page](/core): [linked
lists](/core#core-linked-list), [stack](/core#core-stack), [intervals](/core#core-intervals),
[sliding window](/core#core-window), [hash map](/core#core-hashmap), [tree
DFS](/core#core-tree-dfs), [two pointers](/core#core-two-pointers), [heap](/core#core-heap),
[backtracking](/core#core-backtracking), [graph BFS](/core#core-graph-bfs),
[union-find](/core#core-union-find), [greedy](/core#core-greedy), [prefix
sums](/core#core-prefix-sum) and [O(1) design](/core#core-design). On the [problem list](/), the topic filter shows
every problem for each.

## The guide's practice list

The guide lists warm-up problems on HackerRank, one or two per topic. Five match a problem
here; the rest are short, so do them on HackerRank to get used to the editor.

| Topic | The guide's problems | Here |
|-------|----------------------|------|
| Arrays and strings | A Very Big Sum; Left Rotation | Do on HackerRank |
| Lists | Insert a Node at a Position; Cycle Detection | [Linked List Cycle](/problem/linked-list-cycle) is Cycle Detection |
| Stacks and queues | Balanced Brackets; Queue Using Two Stacks | [Valid Parentheses](/problem/valid-parentheses) is Balanced Brackets |
| Hash maps | Ice Cream Parlor | [Two Sum](/problem/two-sum): the same idea (HackerRank wants 1-based indices) |
| Sorting | Insertion Sort, parts 1 and 2 | Do on HackerRank |
| Trees | Binary Tree Insertion; Height of a Binary Tree | Do on HackerRank |
| Graphs (BFS, DFS) | Breadth First Search: Shortest Reach; Snakes and Ladders | [Fewest Hops Around Outages](/problem/fewest-hops) is the same BFS |
| Recursion | Fibonacci Numbers | [Climbing Stairs](/problem/climbing-stairs) is the Fibonacci recurrence |

The books it recommends for algorithms: *Cracking the Coding Interview* (McDowell),
*Programming Interviews Exposed* (Mongan, Giguère, Suojanen, Kindler), *Programming Pearls*
(Bentley) and *Introduction to Algorithms* (Cormen, Leiserson, Rivest, Stein).

## Language questions to have answers for

Short answers in Python, with the Java contrast an interviewer may ask about. The [Python
Reference](/reference#21-concurrency-in-one-page) has more on concurrency, and its [Java
section](/reference#24-syntax-for-java-developers) maps the syntax. For the wider discussion
(OOP, generators, decorators, closures, memory, testing, APIs), practise the 78 questions on
the [Python Q&A](/python-interview) page.

**Threads and the GIL.** In CPython's standard build, one thread runs Python bytecode at a
time (the global interpreter lock). It's released while a thread waits on I/O, so threads
speed up I/O-bound work; CPU-bound work needs processes (`ProcessPoolExecutor`). Python 3.13
added an optional free-threaded build without the GIL, but the default build still has it. In
Java, threads run truly in parallel.

**Thread safety.** The GIL doesn't make your code thread-safe: `count += 1` is a read, an add
and a write, and another thread can run in between. Protect shared state with
`threading.Lock` (`with lock:`), pass work through `queue.Queue` (already thread-safe), or
avoid sharing. Java equivalents: `synchronized` or `ReentrantLock`, `AtomicInteger`,
`ConcurrentHashMap`, `BlockingQueue`.

**Memory management.** CPython frees most objects at once by reference counting, when the last
reference goes; a cyclic garbage collector (the `gc` module) cleans up reference cycles. Java
uses a tracing, generational collector instead. Leaks in Python are references you forgot: a
module-level cache, a list that only grows, a closure holding a large object. Remedies:
bounded caches (`functools.lru_cache(maxsize=...)`), `weakref` for caches of objects owned
elsewhere, `tracemalloc` to find what grows, and `__slots__` to shrink many small objects.

**Object-oriented design.** Encapsulation is by convention: `_name` means internal,
`__name` triggers name mangling, and `@property` adds validation without changing callers.
Inheritance supports multiple bases, resolved by the method resolution order (`Cls.__mro__`);
call the parent with `super()`. Polymorphism is mostly duck typing; to enforce an interface,
use `abc.ABC` with `@abstractmethod`, or `typing.Protocol` for a structural interface. Define
`__eq__` and `__hash__` together (equal objects must hash equally) and `__lt__` if objects go
into a heap or get sorted.

**Error handling.** Python has no checked exceptions: document what you raise. Catch the
narrowest exception you can handle, never a bare `except:`; chain with `raise
NewError(...) from err` so the cause survives; use `with` (context managers) or `finally` for
cleanup; and define your own exception classes for your domain. Validate input at the
boundary and fail loudly inside.

**If your CV leads with Java**, be ready for Java depth too: the JVM heap and garbage
collectors, the `java.util.concurrent` toolkit, `equals` and `hashCode` contracts, and
checked against unchecked exceptions.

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

<!-- stage: bb-design -->

## The format

**What the guide says:** a 60-minute interactive discussion on HackerRank's **whiteboard**
tool. It can start with **a design you built**: its rationale and its impact. Then comes an
open-ended problem, usually about **improving scalability and reliability**. The interviewer
wants to see you go from high-level requirements to a design you could act on, and then down
to the detailed problems.

The guide's tips, condensed into the order you'd use them:

1. **Clarify:** the core problem, the users, the load (users, requests per second, data
   volume), latency, consistency and security needs.
2. **Write the requirements:** what it must do (functional) and the qualities it needs
   (scalability, reliability, cost).
3. **Scope down** to a core you can cover in the time, and say what you're leaving out.
4. **High-level design:** the main blocks (load balancers, APIs, services, databases, caches,
   queues), the data flow, and a technology for each with a reason (for example Kafka for
   messaging).
5. **Deep dives:** how a key component works, the alternatives you rejected (relational or
   NoSQL, and why), how it scales (horizontal scaling, sharding, replication), how it handles
   failures (redundancy, failover, retries), and its consistency and integrity.
6. Throughout: **think out loud, draw, take the interviewer's "what if" as a prompt, and lead**
   the conversation from requirements to components.

The app's [System Design page](/system-design#1-the-45-minute-flow) has this flow with timings,
a [clarifying checklist](/system-design#2-clarifying-questions-a-checklist), [numbers for
estimates](/system-design#3-back-of-the-envelope-numbers), [building
blocks](/system-design#4-building-blocks) and [trade-offs](/system-design#5-trade-offs-to-have-ready).

## A design you built

Prepare one system you know end to end, so you can present it in five minutes and defend it
for twenty. Write down:

- **Context:** what it does, for whom, and your role in it (what you designed, not only what
  the team built).
- **Numbers:** users, requests per second, data volume, latency targets.
- **The diagram:** practise redrawing it in two or three minutes with boxes and arrows, as on
  the whiteboard tool.
- **Two or three decisions** with the alternatives you rejected and why.
- **Something that went wrong:** an incident or a bottleneck, how you found it, and the fix.
- **Impact:** a metric that moved.
- **What you'd change now**, and how it would scale to ten times the load.

Keep confidential details out: describe the shape and the numbers' order of magnitude, not
client names or internal system names.

## Practice prompts

Each prompt on the System Design page has a timer, clarifying questions, requirements, one
reasonable design and trade-offs.

**Bloomberg-style** (written for this round; not reported questions):

- [Live prices on every terminal](/system-design#sd-bb-market-data): fan-out of market data to
  hundreds of thousands of clients; snapshots and sequence numbers; slow consumers.
- [Price alerts: late, duplicated and lost](/system-design#sd-bb-price-alerts): an existing
  service to diagnose and make reliable; the guide's "scalability and reliability
  improvements" focus, and production incident reasoning.

**Also good for this round:**

- [API rate limiting](/system-design#sd-rate-limiter) and [Notification
  service](/system-design#sd-notifications): classic building blocks.
- [Our dashboard is slow](/system-design#sd-slow-dashboard): performance debugging, which the
  guide lists.
- [Job scheduler](/system-design#sd-job-scheduler) and [Webhook
  delivery](/system-design#sd-webhooks): retries, idempotency and failure handling.
- [Meeting-room booking for an office](/system-design#sd-sd-room-booking): API design and
  object modelling, also on the guide's list.

The books the guide recommends: *Designing Data-Intensive Applications* (Kleppmann), *Grokking
the System Design Interview* (Educative) and *System Design Interview: An Insider's Guide*
(Alex Xu).

<!-- stage: bb-leadership -->

## The format

**What the guide says:** day 3 is onsite or virtual.

| Interview | Time | Content |
|-----------|------|---------|
| Team lead | 30–45 min | Technical and behavioural questions |
| Manager | 30 min | Technical and behavioural questions |
| HR | 30 min | Behavioural questions, then logistics |

Most managers want a high-level technical discussion of your current and past roles; some ask
a follow-up design or logical-thinking question. Both rounds are also your chance to learn
about the team and its plans.

## The themes to prepare

The guide lists the kinds of scenario questions asked. Grouped, with what each checks:

| Theme | Questions like | What they're checking |
|-------|----------------|-----------------------|
| Technical judgement | What tech stack would you use? Why that architecture over another? How would you scale and optimise this design? | You can justify choices with trade-offs, not habits |
| Delivery | What challenges did you face, and how did you overcome them? What metrics did you use to judge technical work? If you led it again, what would you do differently? | You measure outcomes and learn from them |
| Influence | A time you worked with difficult stakeholders, or challenged the status quo | You disagree well and get to a decision |
| Leadership | A time you led a high-performing team or improved one; a time you led an initiative or introduced something new (technical or people-focused) | You make others better, not only yourself |
| Collaboration | An example of working with other teams | You get things done across boundaries |
| Motivation | Why Bloomberg? Why leave your current role? | You've thought about it; the answer is specific |

Answer the behavioural ones with **STAR** (Situation, Task, Action, Result): a real past
example, your own actions ("I", not "we"), and a result you can measure. The [Role
Prep](/fde#behavioural-stories-to-prepare-star-2-minutes-each) page has a story bank and the
method for hypothetical questions.

## Map your stories to Bloomberg's values

The guide lists four values. Have at least one story for each; one strong story can cover two.

| Value | What the guide means | A story about... |
|-------|----------------------|------------------|
| **Innovate** | Try new approaches, take calculated risks, know when to start over, solve problems before being asked | A risk you took or proposed, and what happened; a time you stopped and changed course |
| **Collaborate** | Build trust and a network, share information at the right level of detail, seek other views | Getting something done that needed another team; changing your mind after hearing another view |
| **Know your customer** | Anticipate stakeholders' needs, understand the business, act with urgency for the customer | Something you built because you understood what a user needed before they asked |
| **Do the right thing** | Integrity, following and enforcing the rules, escalating appropriately, protecting confidential information | A time you raised a problem that was easier to ignore |

## Why Bloomberg

The guide asks for **2–3 specific reasons**, in the first technical rounds as well as here.
Specific means tied to what Bloomberg is and to what you want. From the guide: Bloomberg
describes itself as **a data company first** (collecting, cleaning, enriching and delivering
financial data), known for the **Terminal** (over 10,000 applications, used by more than
330,000 people in finance), **Bloomberg Data** (around 35 million instruments from 330+
exchanges and 5,000+ contributors) and **Bloomberg Media**. Connect one of those to work
you've done or want to do (real-time data at scale, reliability for users who act on it,
a particular team's product), and say why now.

## Questions to ask

The team leads and managers usually have years at Bloomberg and know the plans. Good questions
show you're thinking about the work:

- What does the team own, and who uses it? What would I work on in my first three months?
- What's the hardest scaling or reliability problem the team has right now?
- How are technical decisions made and written down? How does code review work?
- What does on-call look like, and what was the last serious incident?
- How do engineers grow here: what separates a senior engineer from the next level?
- How does the team work with others (data, product, other engineering groups)?

## HR

The last conversation, with your recruiter or an HR business partner, covers how you support
and grow teams and what you value, then logistics. Have ready:

- **What you're looking for** in your next role, and how this one fits, in your own words.
- **Complex situations you've handled** and how you approached them.
- **Your other processes:** other interviews or offers, and any deadlines. The guide asks you to
  flag urgency and concerns here, so be open about timing.
- **Compensation:** a considered range, and what matters beyond base pay.
- **Timeline:** your notice period and earliest start date.
