# 4-week study plan

[TOC]

> **Short on time?** The [fast track](/track) builds a shorter plan from the days and minutes you have:
> the highest-yield problems that fit, in order, with a drill queue sized to your day.

## How this plan works

The goal is to make Python automatic, then build problem-solving on top of it. Four ideas
drive the plan:

- **Fluency first.** You can't think about the problem while you're thinking about syntax.
  Drills and the quiz make the standard library and Python's behaviour automatic.
- **Patterns, then realism, then pressure.** Classic patterns (hashing, two pointers, BFS,
  heaps) come first. Then come realistic multi-part problems with messy input and changing
  rules, the format most practical coding rounds use. Interview conditions come last.
- **Spaced and mixed.** Drills and quiz questions come back on a schedule, and the redo queue
  brings old problems back from a blank editor. Re-solving something days later is what
  makes it stick.
- **Patterns over problems (80/20).** About twenty templates cover most problems. The
  [80/20 pattern map](/core) lists them with the intuition, how to spot each one, the steps,
  the template, an anchor problem and transfer problems, and has a drill for recognising
  which pattern a problem needs. Mastering a pattern means solving its anchor and one
  transfer problem. The problem list filters by topic and shows each topic's templates.
- **Feedback on every run.** The Pythonic review flags Java habits, the editorial shows the
  intended approach, and the timer tells you whether you're fast enough yet.

Plan on **60–90 minutes a day for 4 weeks**. With less time, keep the daily routine and
stretch each phase; don't skip phases.

## The daily routine

Every day, in this order. The [Progress](/progress) page shows what's due and what's weak.

| Block | Time | What and why |
|---|---|---|
| [Drills](/drills) | 20 min | Today's queue, from a blank starter, against the clock. Read the idiomatic answer after each one, even when you passed |
| [Quiz](/quiz) | 5–10 min | Today's questions on where Python behaves differently from Java. Good on a phone |
| One problem | 30–45 min | From the current phase below |
| Review | 10 min | Fix every *Pythonic review* note, then read the editorial and compare it with your approach. Write down one idiom you didn't know |
| Redo queue | 0–15 min | The top item on [Progress](/progress) → *Redo queue*, from a blank editor |

Once a week (from week 2), do a 45-minute [System Design](/system-design) mock instead of the
problem block.

## The sequence

### Phase 1: Python fundamentals (days 1–5)

Read [Python Reference](/reference) §24 (syntax for Java developers) on day 1, then §1
(choosing a data structure) and §3–8 (strings, lists, tuples, dicts, sets, `collections`)
over the next few days. Try things in the [Playground](/playground).

| Day | Solve (practice mode) |
|---|---|
| 1 | [Two Sum](/problem/two-sum), [Valid Anagram](/problem/valid-anagram) |
| 2 | [Valid Palindrome](/problem/valid-palindrome), [Valid Parentheses](/problem/valid-parentheses) |
| 3 | [Binary Search](/problem/binary-search), [Climbing Stairs](/problem/climbing-stairs) |
| 4 | [Group Anagrams](/problem/group-anagrams) + redo the slowest of days 1–3 |
| 5 | [Top K Frequent](/problem/top-k-frequent) + redo queue |

**Move on when** easy problems take under 10 minutes with at most one Pythonic note.

### Phase 2: Core patterns (days 6–12)

Read Reference §9–12 (heapq, bisect, itertools, functools) and §26 (interview patterns) as
problems need them.

| Day | Pattern | Solve |
|---|---|---|
| 6 | Intervals, prefix products | [Merge Intervals](/problem/merge-intervals), [Product Except Self](/problem/product-except-self) |
| 7 | Sliding window, Kadane | [Longest Substring](/problem/longest-substring), [Max Subarray](/problem/max-subarray) |
| 8 | Queues and heaps | [Moving Average](/problem/moving-average), [Round-Robin](/problem/round-robin), [Ticket Queue](/problem/ticket-queue) |
| 9 | Caching | [LRU Cache](/problem/lru-cache), [Cache Hit Counter](/problem/cache-hit-rate), [TTL Cache](/problem/ttl-cache) |
| 10 | Classes | [Bank Accounts](/problem/bank-accounts), [Leaderboard](/problem/leaderboard), [Rate Limiter](/problem/rate-limiter) |
| 11 | BFS / DFS | [Number of Islands](/problem/number-of-islands), [Fewest Hops](/problem/fewest-hops) |
| 12 | Topological sort, union-find, Dijkstra | [Build Order](/problem/build-order), [Team Groups](/problem/team-groups), [Broadcast Time](/problem/broadcast-time) |

**Move on when** mediums take under 20 minutes and you can name the pattern before coding.

### Phase 3: Realistic problems (days 13–20)

One a day in practice mode: messy input, business rules, follow-up parts, scale tests. This
is the closest thing to most practical coding rounds.

| Day | Solve |
|---|---|
| 13 | [Log Triage](/problem/rw-log-triage) |
| 14 | [Payment Reconciliation](/problem/rw-reconcile) |
| 15 | [Clinic Scheduling](/problem/rw-clinic-scheduler) |
| 16 | [Inventory Reorder](/problem/rw-inventory-reorder) |
| 17 | [Normalize Nested Records](/problem/rw-json-normalize) |
| 18 | [Config Diff and Merge](/problem/rw-config-diff) |
| 19 | [Monthly Sales Report](/problem/rw-sales-report) |
| 20 | Multi-part: [In-Memory Cache](/problem/mp-durable-cache) or [File Dedup](/problem/mp-file-dedup) |

Keep the remaining multi-part problems for spare time and the redo queue:
[IPv4 Iterator](/problem/mp-ip-iterator), [Monster Battle](/problem/mp-monster-battle),
[Cluster Messages](/problem/mp-cluster-messages), [GPU Credits](/problem/mp-gpu-credits).

**Move on when** you can finish all parts within the target time without opening the editorial.

### Phase 4: Interview conditions (days 21–28)

Turn on **Interview mode** for everything now: hidden tests, no solution or editorial, your
own asserts, and an honest scorecard at the end.

| Day | Do |
|---|---|
| 21, 23, 25, 27 | Redo a Phase 3 problem from a blank editor, talking out loud |
| 22 | Multi-level round (90 min): [In-Memory DB](/problem/ml-inmemory-db) |
| 24 | Multi-level round: [Bank System](/problem/ml-bank-system) |
| 26 | Multi-level round: [Cloud Storage](/problem/ml-cloud-storage) or [Job Queue](/problem/ml-job-queue) |
| 28 | Light day: redo queue, quiz, re-read the [gotchas](/reference#gotchas-that-bite-java-developers) |

If your target roles involve APIs or LLM apps, fit in the [API](/problem/api-active-users)
refresher (cap it at an hour) and the Applied AI problems
([Agent Tool-Use Loop](/problem/ai-agent-loop), [RAG](/problem/ai-rag-retrieval),
[Sensor Data Pipeline](/problem/ai-sensor-pipeline)). The API and LLM-client problems run only
in the full app on your machine.

## Rules that make it work

1. **Say the approach before you code**: data structure, algorithm, complexity.
2. **Timebox being stuck**: 10 minutes on easy, 20 on medium. Then read only the editorial's
   *Idea*, close it, and write the code yourself. Never paste the solution.
3. **Re-solve 2–3 days later** anything you went over time on, peeked at, or failed many
   times. The redo queue on [Progress](/progress) collects these for you.
4. **Write it twice**: once to pass, then once more the most Pythonic way. This is how Java
   habits disappear.
5. **Keep old topics in rotation.** After Phase 2, the redo queue and the drills mix earlier
   topics back in; don't skip them.
6. **Check Progress weekly** and spend spare time on the weakest topics and drill sections.

## You're ready when

- Most drills land on target and the [Progress](/progress) drill bars are mostly full.
- Medium problems take under 20 minutes.
- A Real-world problem (all parts) takes under 45 minutes in Interview mode, with your own
  asserts and at most one Pythonic note.
- You finish a Multi-level round's first three levels in 90 minutes.

## How to practise a problem

1. **Time it.** The timer starts on your first keystroke. Targets: Easy 10 min, Medium 20 min.
2. **Say the approach before you code.**
3. **Write Python, not Java-in-Python.** Fix every *Pythonic review* note under your results,
   then check the *Coming from Java* tab for anything else.
4. When the tests pass, **do one "twist to try"** from the description tab without tests.
   Interviewers love a twist on a familiar problem.
5. Over target time? It goes on the redo queue; solve it again from a blank editor 2–3 days later.

## In the coding round (≈45 min)

| Minutes | Do |
|---|---|
| 0–5 | Restate the problem. Find **the twist**: what's different from the textbook version? Ask about input size, edge cases, return format. |
| 5–10 | Walk a small example by hand. Name the data structure and algorithm, state the complexity, and get a nod. |
| 10–30 | Code it in Python. Narrate briefly. Use the stdlib (`deque`, `heapq`, `Counter`, `defaultdict`, `OrderedDict`). |
| 30–40 | Trace a test by hand, then the edge cases: empty input, one element, duplicates, cycles, ties. |
| 40–45 | Discuss improvements and the follow-up twist they'll probably ask. |

If you're stuck: say the brute force out loud, code it if it's quick, then optimise.
A working O(n²) beats an unfinished O(n).

## Behavioural prep

Prepare short (2-minute) stories in **Situation → Action → Result** form:

- **Ownership:** something you owned end to end, including a failure you fixed and what you changed afterwards.
- **Pressure / deadlines:** shipping under a real deadline. What you cut, how you communicated.
- **Breadth:** times you worked outside your lane: frontend, infra, talking directly to customers.
- **Working with AI tools:** how you use coding assistants day to day. Be concrete: what you delegate, how you review, where they help or don't.
- **Impact:** a time you worked close to the end user or the business outcome.

Questions worth asking them: what a typical week looks like; how work is scoped and
prioritised; what "ownership" means on the team; how they use AI tooling internally.

## Optional: Google L4

Everything for Google is also on the **[Google](/google)** page: the loop, a 45-minute round
minute by minute, coding in a Google Doc, all 41 Google problems by topic, the follow-up chain,
Python traps and templates to write from memory.

**What the loop looks like** (from candidate reports in 2025–26; ask your recruiter which rounds
**you** have, they'll tell you):

| Stage | What happens |
|---|---|
| Phone screen (1–2 × 45 min) | One algorithm problem, usually a reworked medium, almost always with a follow-up |
| Onsite (3–4 × 45 min) | 2–3 coding rounds: one main problem plus follow-ups each; 1 Googleyness & Leadership round |
| Solution Design (some L4 loops since Sep 2026, 60 min) | APIs, data model, how sub-systems fit, prioritisation and testing. Narrower than classic system design. See [System Design](/system-design) |
| No dedicated LLD round | Some coding problems feel like small class design (Snapshot Array, Message Gate) |
| Environment | Round 1 is usually a **Google Doc**: no highlighting, no autocomplete, no running code; you may have to write your own tree-node class. This trips up more people than the algorithms |

**Topics, by how often they show up:**

1. **Graphs, by far the most.** Union-find ("friend connections over time"), BFS/DFS on grids
   (Number of Islands variants), topological sort (Course Schedule variants). Know Dijkstra.
2. **Intervals:** meeting-room scheduling.
3. **Arrays, sliding window, two pointers:** "longest subarray with at most one change".
4. **Trees, heaps, hashing:** steady background.
5. **DP:** shows up, but less than graphs.

**Skip** segment trees, Fenwick trees and max-flow: no recent L4 report needed them. Union-find
and topological sort are the "advanced" topics that come up, so know them cold.

**Follow-ups decide the outcome.** The typical chain: a twist ("now friends can unfriend", "land
is added one cell at a time"), then K inputs or many queries, then a stream, then data too big
for memory. One candidate passed after only **discussing** the follow-up well; another was
rejected for not finishing a union-find follow-up. The multi-part Google problems here follow
that chain, and their Discussion section covers the stream and memory questions.

**How to practise for it here:**

1. Do Phases 1 and 2 in full: classic patterns matter more for Google than for practical-round companies.
2. In Phases 3 and 4, swap the Real-world problems for the **Google L4** set, one a day, with
   **Interview mode and Doc mode on**. Doc mode turns off highlighting, autocomplete and Run,
   and asks you to **predict one example's output by hand** before you Submit; Submit tells you
   whether your trace matched your code. Graph rounds first:
   [Friend Groups Over Time](/problem/g-friend-groups), [Islands Online](/problem/g-islands-online),
   [Course Plan](/problem/g-course-plan), [Word Ladder](/problem/g-word-ladder),
   [Alien Order](/problem/g-alien-order), [Meeting Rooms](/problem/g-meeting-rooms),
   [Longest Healthy Stretch](/problem/g-healthy-stretch), [Warehouse Robot](/problem/g-warehouse-robot)
   (a custom simulation, the kind you won't find on LeetCode), then the rest of the set.
   Thirteen more come from recent reports: interval sweeps
   ([On-Call Coverage Timeline](/problem/g-oncall-timeline), [Rental Fleet and CPU Pool](/problem/g-rental-fleet),
   [Booking Paid Gigs](/problem/g-job-profit)), graphs
   ([Hiking Across Rising Water](/problem/g-bottleneck-path), [Merging Ordered Playlists](/problem/g-merge-orders),
   [Expanding Config Templates](/problem/g-template-expand), [Disk Usage of a Folder](/problem/g-folder-sizes)),
   trees and tries ([Flipping One Input of a Circuit](/problem/g-expr-flips),
   [Routing Requests to Handlers](/problem/g-url-router)), and arrays, strings and counting
   ([Sliding Parcels on a Conveyor](/problem/g-lr-swaps), [Duplicate-Free Ranges](/problem/g-unique-ranges),
   [Most Active Users in a Chat Log](/problem/g-active-users), [Is This a Winning Mahjong Hand?](/problem/g-mahjong)).
   For the phone screen itself, the **Google Screen** set has seven reported 30-minute questions:
   [Tilt a 2048 Board](/problem/gs-tilt-2048), [Count Distinct Elements in Every Window](/problem/gs-distinct-window),
   [Find the Median of a Large Array](/problem/gs-median-large), [Root of the Largest Tree](/problem/gs-largest-tree-root),
   [Longest-Match String Tokenization](/problem/gs-tokenize), [Largest Value in Two BSTs](/problem/gs-common-bst)
   and [Largest Island Perimeter](/problem/gs-island-perimeter).
3. Every round: **clarify** (some problems are stated loosely on purpose), agree on the approach,
   code, **dry-run** one example line by line, then state the complexity; then take the follow-up.
4. Prepare **6–7 STAR stories with numbers** for Googleyness and practise them out loud with the
   timed scenarios on [Role Prep](/fde#google-googleyness-leadership). Disagreement comes up most.
   Expect "what would you do differently?" after every story. Many questions are **hypotheticals**
   ("your teammate keeps missing deadlines, what do you do?"): clarify, go to the person first,
   escalate only after, then bridge to a real story. There are model answers on
   [Role Prep](/fde#hypothetical-questions-what-would-you-do-if).

## Optional: Stripe online assessment

Reported format: **HackerRank, about 60 minutes, one problem in 3–4 cumulative parts**, scored
on hidden test cases. Everything for it is in the *Online assessment* stage of the **[Stripe](/stripe)** page: the format and
rules, the ten reported questions in a suggested order
(starting with [Chat Billing Calculation](/problem/stripe-chat-billing)), the patterns and traps
they share, a minute-by-minute plan, a cheat sheet of idioms you can't paste, and the
[Stripe OA speed drills](/drills?section=Stripe%20OA%20speed). For the live phone screen, do
[Transaction Fee Calculator](/problem/stripe-transaction-fees),
[Invoice / Payment Reconciliation](/problem/stripe-invoice-reconciliation),
[Email Subscription Scheduler](/problem/stripe-email-scheduler),
[Business Account Verification (KYC)](/problem/stripe-kyc-verification),
[Merchant Payout Reserve Calculator](/problem/stripe-payout-reserve) and
[Store Closing Time Penalty](/problem/stripe-store-closing), testing your own code as you go.
For the virtual onsite, read the onsite section of that page and do
[Transaction Rule Parser](/problem/stripe-rule-parser) (with an AI assistant) and
[BikeMap: Ride to Map Integration](/problem/stripe-bikemap) (without one).

## Optional: applied AI and forward-deployed roles

For AI product engineer or forward-deployed roles (Brain Co. is one example), add this on top
of the plan. Read [Role Prep](/fde) first.

| When | Add |
|---|---|
| Week 2 | [Permit Tracker](/problem/product-permit-tracker) parts 1–3. Reference §27 *LLM apps in Python*. Role-play scenarios: *Discovery*, *Write the spec* |
| Week 3 | Permit Tracker parts 4–5. [LLM API Client](/problem/ai-llm-client). Scenarios: *Prioritise*, *Scope a pilot*, *Scope creep* |
| Week 4 | Redo the Permit Tracker from a blank editor in under 60 minutes. Agent, RAG and Sensor problems as timed mocks. System design: *AI-assisted building permits* |
