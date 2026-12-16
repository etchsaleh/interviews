<!-- stage: oa -->

## The format

- **HackerRank, about 60 minutes, one problem in 3–4 cumulative parts.** Each part adds rules
  to the same system; earlier parts' tests keep running, so a later change must not break them.
  As in the OA, the Stripe problems here show **every part's statement from the start**; each
  part's tests run once the earlier ones pass, and editorials still unlock part by part.
- **Some questions are a whole program** that reads its input from **stdin** and prints lines
  (Request Routing System, Card Range Obfuscation, Weekly Deployment Window Scheduler). Most are
  a plain function that takes a list of strings and returns a list or one string.
- **Scoring is the hidden test cases.** Nobody grades style or complexity unless a test times
  out. Algorithms are easy; points come from handling every rule exactly.
- **Googling is allowed, but you may not paste more than 4 lines of code at once.** The idioms
  below must be automatic, not looked up.

## The rules that win points

1. **Passing every test case beats clean code.** Give priority to time over code quality and
   complexity: write the straightforward version, submit, then tidy only if time is left.
2. **Read every part's statement first** (when the platform shows them), so part 1's data model
   already fits part 3. Skim for words like *expire*, *refund*, *limit*, *time zone*.
3. **Parse → validate → mutate.** Never change state before every check passes. A malformed
   line prints the error output; it must never crash the program.
4. **One handler per command**, dispatched from a dict or an `if` chain on the first field, so
   each new part is a small addition.
5. **Output format is part of the spec.** Copy separators, padding, casing, `$0.07` vs
   `$0.7`, empty strings for commands with no output, and sorted order from the examples.
6. **Money in integer cents; rates as `Fraction` (or basis points).** Never floats.
7. **Run the examples before submitting** and compare line by line; then invent the edge case
   each rule implies (exactly at a limit, exactly at a boundary, empty input).
8. **When the statement is ambiguous, pick one reading, write it on one line, move on.** If a
   hidden test fails, that line is the first thing to flip.

## The ten reported questions

Suggested order: easiest first, stdin programs in the middle, the hardest last.

| # | Problem | Input | What it trains | The trap |
|---|---------|-------|----------------|----------|
| 1 | [Chat Billing Calculation](/problem/stripe-chat-billing) | function | money, per-user aggregation, formatting | blocks per plan, `$0.07` not `$0.7`, round only at the end |
| 2 | [Asynchronous Event Processing](/problem/stripe-async-events) | function | state machine, deduplication by event id | an ignored row still uses up its id; ignored rows leave `last_event_at` alone; a block stops only `authorize` |
| 3 | [Subscription and Usage-Based Billing](/problem/stripe-usage-billing) | function | proration, marginal tiers, per-user totals | keep totals × 30 as ints and floor once; sort changes by day; sum usage rows before tiering |
| 4 | [Fraud Rings](/problem/stripe-fraud-rings) | function | union-find, connected components | iterative `find` (recursion limit); removing nodes before grouping breaks rings |
| 5 | [Incident Monitor](/problem/stripe-merchant-alerts) | function | sliding window, alert state machine | window `[T-29, T]`; sum counts, not lines; a 200 can resolve a 500 |
| 6 | [Financial Account Ledger](/problem/stripe-ledger) | function | event simulation, calendar rules, limits | at the cutoff is late; limits on the *effective* day; equal to a limit is fine |
| 7 | [Split Tender Payments](/problem/stripe-split-tender) | function | greedy drain order, range lookup, refunds | `<` vs `<=` on expiry; float surcharge gives 114 not 115; sorted output |
| 8 | [Request Routing System](/problem/stripe-region-router) | **stdin** | validation, haversine, ranking | `bool("false")` is `True`; validate before storing; antipodal points |
| 9 | [Card Range Obfuscation](/problem/stripe-card-ranges) | **stdin** | intervals, gap filling | zero padding; 8-digit BINs; later overlapping range wins |
| 10 | [Weekly Deployment Window Scheduler](/problem/stripe-deploy-windows) | **stdin** | interval merge/subtract, time zones, wrap-around | `UTC = local - offset`; touching intervals merge; split an interval that wraps past 10080; check the minimum length after trimming |

Each problem's **Editorial** tab ends with an *OA strategy* follow-up, and the *Discussion*
tab has the follow-up questions an interviewer might ask.

## Patterns they share

- **Cumulative simulation.** Process events in order, keep state in dicts, answer queries.
  (Ledger, Split Tender, Incident Monitor, Router, Async Events.)
- **State machines and repeats.** A record moves through fixed states; keep the allowed
  (state, event) pairs in a table and ignore everything else. Skip an event whose id was
  already seen. (Async Events; Incident Monitor's active and resolved alerts.)
- **Money.** Integer cents, exact rates, rounding once at the end, exact output format.
  (Chat Billing, Usage Billing, Split Tender, Ledger.)
- **Intervals.** Sort by start, merge touching ranges, subtract, fill gaps.
  (Card Ranges, Deployment Windows.)
- **Time.** Windows (`[T-29, T]`), expiry (`now < valid_before`), business days, cutoffs, time
  zones. Decide every boundary as inclusive or exclusive before coding.
- **Sorting with tie-breaks.** Almost every output is sorted: by id, by count descending then
  name, by expiry then id. Build the key as a tuple. The exception is Async Events, which
  lists payments in creation order: a plain dict keeps insertion order.

## Minute by minute in the OA

| Time | What to do |
|------|------------|
| 0–5 | Read all parts. Note the output format and every boundary word (*before*, *at or after*, *inclusive*). |
| 5–25 | Part 1: parse, one handler per command, run the example. Submit as soon as it passes. |
| 25–45 | Part 2 and 3: add rules as small helpers (`is_expired`, `effective_day`, `surcharge_for`). Re-run all earlier examples. |
| 45–55 | Last part. If stuck, submit what passes; partial credit counts. |
| 55–60 | Edge cases: empty input, exactly-at-limit, unknown ids. Remove debug prints. |

## Python traps for Java developers

- `round()` rounds halves to even: `round(0.5) == 0`, `round(2.5) == 2`. Half up on cents:
  `(x * 2 + 1) // 2` on integers, `math.floor(x + 0.5)` on floats, or
  `Decimal(x).quantize(Decimal("0.01"), ROUND_HALF_UP)`.
- `int(100 * (1 + 0.15))` is `114`. Use `Fraction("0.15")` or integer basis points.
- `bool("false")` is `True`: compare the text, `value == "true"`.
- `int("1.5")` raises `ValueError`; `float("nan")` parses. Wrap parsing in `try/except ValueError`.
- Numbers left as strings sort as text: `"10" < "9"`. Convert before sorting.
- `-7 // 2 == -4` and `-7 % 3 == 2`: floor division, and `%` is never negative for a positive divisor.
- Recursion limit is 1000: write union-find and DFS iteratively.
- Modifying a dict or set while iterating over it raises; iterate over `list(d)`.
- `print` adds a space between arguments and a newline at the end; build the line yourself.

## Cheat sheet

Drill these until each takes seconds: they're the lines you can't paste.

```python
import sys
from collections import defaultdict, Counter, deque
from fractions import Fraction
from functools import cmp_to_key
import bisect, heapq, json, math

lines = sys.stdin.read().splitlines()                     # read all input at once
cmd, *args = line.split()                                 # dispatch on the first field
key, _, value = pair.partition("=")                       # split on the first "=" only
_, method, path, msg = line.split(" ", 3)                 # fixed fields, then free text
day, _, hour = "5,16".partition(",")                      # optional second field: int(hour or 0)
print("\n".join(out))                                     # collect outputs, write once

[b - a for a, b in zip(ts, ts[1:])]                       # consecutive pairs
[sum(col) for col in zip(*rows)]                          # rows -> columns
for i, (name, cents) in enumerate(zip(names, amounts), start=1): ...

sorted(rows, key=lambda r: (r["customer"]["country"], -r["amount"]["value"], r["id"]))
sorted(rows, key=lambda r: (r.get("meta", {}).get("p") is None, r.get("meta", {}).get("p") or 0))
sorted(items, key=cmp_to_key(lambda a, b: (a + b < b + a) - (a + b > b + a)))  # Comparator
sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))    # count down, name up

f"{cents // 100}.{cents % 100:02d}"                       # cents -> "12.07"
f"{n:010d}"                                               # zero padding
i = bisect.bisect_right(starts, x) - 1                    # which range contains x
heapq.heappush(pending, (due_day, seq, item))             # seq breaks ties

parent = {}
def find(x):                                              # iterative union-find
    parent.setdefault(x, x)
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x
```

## Practice beyond the ten

- [Stripe OA speed drills](/drills?section=Stripe%20OA%20speed): split, `zip`, loops,
  sorting nested JSON with a `lambda` key, `cmp_to_key`. Then the *Stripe OA traps* topic in
  the [Quiz](/quiz).
- [Sorting real records](/reference#sorting-real-records) and
  [splitting and joining](/reference#splitting-and-joining-the-workhorses-of-parsing) in the
  Python Reference.
- Problems → **Multi-level** and **Real-world** use the same cumulative, rule-heavy format.

## The day before the OA

- [ ] Solve two of the ten cold, against the clock, without looking at the editorial.
- [ ] Type the cheat sheet once from memory.
- [ ] Have a blank local file ready with the stdin template, in case you want to test there.
- [ ] Know how HackerRank's "Run" (examples only) differs from "Submit" (hidden tests).
- [ ] In the OA: submit after every part. A passing part 2 beats a half-finished part 4.

<!-- stage: phone -->

## How the round works

The phone screen (and the onsite coding rounds) use the same kind of practical, rule-heavy
problem as the OA, but the round itself is different:

- **45–60 minutes, live, with an interviewer.** The parts are revealed **one at a time**, so the
  problems here unlock their parts as your tests pass instead of showing every part up front.
- **No test runner and no hidden tests.** You call your own function on the examples. The
  interviewer keeps asking you to re-run the earlier ones: *"you want to also make sure that
  you're still supporting the original use case as well."*
- **They watch how you test.** Keep the examples in a list and loop over them after every
  change; add the edge case each new rule implies before they ask for it.
- **Reading the long prompt eats the time.** Candidates report not finishing because parsing
  the spec took too long. Read once, write the data model and the output format as comments,
  then code.
- **Reaching the last part is a strong signal, but not required.** Several reports finished 2 of
  3 parts and still got an offer; for the reconciliation question, reports say 3 of 3 is the bar
  on the phone screen. Ask what's expected.
- **Expect drill-down questions** on your choices: why a stable sort, why a tuple key, what
  happens with ties.

## The reported questions

In the app, each one reveals its parts one at a time, as in the round.

| # | Problem | What it trains | The trap |
|---|---------|----------------|----------|
| 1 | [Transaction Fee Calculator](/problem/stripe-transaction-fees) | CSV by hand, rate tables, per-merchant counters | columns from the header, not fixed positions; round down; failed and pending pay 0 and don't count; the discount uses the count **before** this row |
| 2 | [Invoice / Payment Reconciliation](/problem/stripe-invoice-reconciliation) | parsing a memo, tiered matching, tie-breaks | split the payment on `", "` and re-join the memo; ids keep their case; an exact amount beats an older close one; `<=` on the forgiveness boundary |
| 3 | [Email Subscription Scheduler](/problem/stripe-email-scheduler) | event simulation, stable ordering | sort by the integer day, not the text; any offset, not just `-15`; a day's changes come before its emails; a renewal adds to the current expiry and moves `Expired` |
| 4 | [Business Account Verification (KYC)](/problem/stripe-kyc-verification) | row validation, sets, error codes | strip every field; length 5 to 31 **inclusive**; blocked terms match as substrings (`WORKSHOP` contains `SHOP`); count **distinct** name words, at least half in integers; report the **first** failed check |
| 5 | [Merchant Payout Reserve Calculator](/problem/stripe-payout-reserve) | stdin parsing, money, per-key policies with a default | print `750.00`, not `750.0`; cap each source before summing; unknown sources use `default`; round only the total; the part 1 input must still work |
| 6 | [Store Closing Time Penalty](/problem/stripe-store-closing) | prefix sums, one-pass scan, a stack for nested blocks | `0..n` inclusive; earliest hour on ties (`<`, not `<=`); one pass, not part 1 at every hour; an inner store's hours aren't the outer store's (ask); answers in the order stores end |
| 7 | [Stripe Capital Loan Ledger](/problem/stripe-capital) | command parsing, composite keys, integer money | loan ids are unique **per merchant**: key on `(merchant, loan)`; `amount * percent // 100`, multiply first, no floats; never below 0; leave out merchants owing 0; an invalid line changes nothing |
| 8 | [Accept-Language Header Parser](/problem/stripe-accept-language) | string parsing, ordered de-duplication | header order decides, not the supported list; `fr` matches `fr-CA` but not `fra-FR`; a tag appears once; `*` adds only the **remaining** tags, in supported order |
| 9 | [Mutually Ranked Apartment Swaps](/problem/stripe-mutual-rank) | lookups both ways, reasoning about a local change | same rank on both sides; `mine[-1]` is the last entry, not an error; a bump moves **two** users, check both; don't mutate the input to find out |
| 10 | [Merchant Payout Scheduler](/problem/stripe-payout-scheduler) | bucketing by a computed day, integer cents, per-key schedules | a transaction **on** a payout day waits for the next one; group by (merchant, day); `"10.50"`, not `10.5`; ask about the hold boundary |
| 11 | [Time Slots from Weekly Working Hours](/problem/stripe-time-slots) | datetime arithmetic, interval merging, writing your own tests | compare full datetimes on the first and last day; a slot ending exactly at the end counts; slots count from the interval's start; touching intervals merge |
| 12 | [Factory Cost: Cheapest Path Across Stages](/problem/stripe-factory-cost) | greedy, then a DP over layers, then prefix and suffix DPs | greedy breaks once transit counts; part 2 is exactly 3 stages, so loops are fine; skipping a stage bridges the gap; readability was graded over optimality |
| 13 | [Currency Exchange Rate Converter](/problem/stripe-currency-converter) | nested dicts, reverse rates, DFS over simple paths | a listed reverse rate beats `1 / rate`; the best path can be longer than the direct one; a visited set stops cycles; compare floats rounded |
| 14 | [RBAC Role Resolver](/problem/stripe-rbac) | a tree walked upwards, two indexes, set inclusion | roles flow **down** the tree, never up; each user once; a filter needs **all** roles; ask whether the hierarchy is on accounts or users |

## Variants in older reports

Rows 7–9 come from an older collection of Stripe reports and rows 10–14 from 2025 and 2026
reports. Accept-Language (row 8) has a fourth part in a 2025 report: `;q=` weights, sorted
highest first with a stable sort, `q=0` tags kept last. Another 2026 report, **Matching
Contacts**, matches contacts to people by email domain, then filters and ranks them by each
person's preferences, reading stdin; no full statement survives, so there's no problem for it.
Drill the stdin boilerplate, a group-by-domain dict and a stable multi-key sort instead. **Store Closing** appears there as a
server log instead: `1` means the server crashed that hour, `0` that it ran, and removing it
plays the role of closing (a crash hour while on the network costs 1, an up hour after removal
costs 1), so the digits mean the opposite of the store version: `find_best_removal_time("0 0 1 1")`
is 2. Its last part differs too: only **innermost** `BEGIN … END` pairs count and unmatched
`BEGIN`s are discarded, so `"BEGIN BEGIN BEGIN 1 1 BEGIN 0 0 END 1 1 BEGIN"` has the one log
`0 0` and returns `[2]`. Ask which nesting rule applies before coding the stack.

## A test harness for the round

A tiny harness to have in your fingers, since the round gives you none:

```python
cases = [
    (("pay_1, 100, paying for: INV-7", ["INV-7, 2026-03-01, 250"], 0),
     "Payment pay_1 paid 100 for invoice INV-7 due on 2026-03-01"),
]
for args, want in cases:
    got = reconcile_payment(*args)
    print("ok  " if got == want else "FAIL", args, "->", got)
```

<!-- stage: onsite -->

## The five rounds

*Backend / API engineer.* 
From Stripe's own interview guide for the role. The onsite is about **5 hours** of video calls
on one Zoom link (one day or split over two). The **first 5 minutes of each round** go to
settling in and checking your setup. There may be a second Stripe person on the call: they're
shadowing to learn to interview, and you work with the main interviewer. Expect an answer
within about a week.

**Two rules that differ from the OA and the phone screen:**

- **You code on your own computer**, in your own editor, in the language you're most fluent in
  (not your employer's machine). Docs and Stack Overflow are allowed.
- **No AI tools**, including AI answers in search results, except in the AI-enabled round,
  where only HackerRank's built-in assistant is allowed.

**What every round is judged on:** problem solving, the design and layout of your code,
correctness (explicit reasoning and tests, edge and error cases), debugging, idiomatic use of
the language, being productive in your tools, navigating an unfamiliar codebase,
communication, and fit with Stripe's operating principles (read them on Stripe's jobs culture
page before the day). Treat the interviewer as a collaborator: work out loud and ask about
constraints as they come up.

| Round | What happens | What they evaluate |
|---|---|---|
| Design challenge | No coding. The interviewer gives the context and you design a system together. It doesn't need Stripe knowledge or anything esoteric. | communication, interaction and collaboration, problem solving |
| Bug Squash | Clone a large, well-written repository in your language; its tests fail because of bugs in the code (the tests are correct). Track the bugs down and fix them. | tooling, forward progress, understanding code, collaboration |
| AI-enabled programming | 60 minutes in HackerRank's AI coding environment: about 10 minutes of intro and setup, then 45 on a multi-part problem whose parts are revealed as you go. Using the built-in agent is encouraged. | system architecting, critical oversight of AI output, correctness and debugging, collaboration |
| Integration | Implement a spec inside existing code, using libraries and the documentation you're given. One question in the onsite is built around **HTTP requests to a public API**. | helping yourself, abstractions and code, correctness / testing / debugging, collaboration |
| Experience & goals | One of the most technically challenging projects you've worked on (ideally one you led), and what you want next. | career fit, communication, work experience |

## Before the day: your machine

- [ ] Python and your editor work: create a virtual environment, `pip install requests pytest`,
  run a script and a test file, and set a breakpoint once (`breakpoint()` or your IDE's
  debugger).
- [ ] Do the environment-setup walkthrough the recruiter sends (about 15 minutes), and clone and
  run the repositories it lists. Check again on the day, even on a familiar machine.
- [ ] Pick a drawing tool for the design round and try sharing it on Zoom: a whiteboard app,
  Zoom's whiteboard, slides, or a camera pointed at paper.
- [ ] Practise with an IDE AI assistant (Copilot, Cursor or similar) before the AI-enabled round.

## Bug Squash: have a method, not luck

Finding the bug by accident without a strategy doesn't count for much, and fixing it isn't
strictly required to pass. They watch **how** you narrow it down.

1. **Run the failing test first** and read the assertion: expected vs actual is your first
   clue. `pytest path/to/test_file.py::test_name -x` runs just that one.
2. **Learn what the code is for** before reading it line by line: the README, the public entry
   point the test calls, and the one or two modules it goes through.
3. **State a hypothesis out loud** ("the index isn't advanced when an inner array closes"),
   then confirm or refute it with a breakpoint, and adjust. Stripe's guide says print
   debugging is fine, but the reports below say a working debugger is what's watched.
4. **Narrow, don't wander:** follow the data from the test's input to the wrong value;
   `git grep name` to find definitions and callers, `pytest --pdb` to stop at the failure,
   `pytest -l` to print the locals in the traceback.
5. **Fix minimally, then run the whole suite**, not just the one test.

The guide's sample is a JSON library (Moshi, in Java): a reader reports its current JSON path,
and array indices come out wrong. Consuming a string or number advanced the array index, but
finishing a nested array or object didn't. The fix advances the parent's index when the inner
array or object ends. The bug isn't in a parser's hard part: it's a missed line of bookkeeping
that a methodical trace from the test finds quickly. The streamjson kit (below) is a Python JSON
library built on Moshi's design, for practising on this kind of code.

**Reported Bug Squash repositories** (all Python; you get a downloaded archive or checkout with
the failing tests named):

| Repository | Frequency | What the bugs are |
|---|---|---|
| **Mako** (template engine) | high | 3 failing tests in a `debug-mako` folder, 45–60 minutes. Reported bugs: a missing folder-vs-file check on a path (`lookup.py`); a missing `visit_*` method so some AST arguments never reach the output (`_ast_util.py` / `pyparser.py`); a `ControlLine` check that filters comments where it should filter comment-only lines (`parsetree.py`); sometimes a template-compiler bug in the last 10 minutes. |
| **requests** (HTTP client) | medium | A `POST` that gets a **307** redirect must be re-sent with the same body. A string body works; a **stream** body (`io.BytesIO`) hangs until `ReadTimeout`, including one the caller already read part of (it must resume at that position, not at 0). |
| **Colander** (validation) | medium | Validators combine their errors into a dict with `asdict()`. Reported bugs: aggregation crashes on `None` or empty messages; nested errors aren't combined the same way; an empty list and a list of nulls get defaults differently during serialization. |

Older reports, from loops that let candidates use Java, name **Jackson-core** and **Moshi** (both
JSON libraries) as the Bug Squash repositories; the method is the same in any language.

**Time and scope:**

- **Timebox each bug to about 20 minutes.** If it isn't found by then, say your best
  hypothesis, leave a comment where you think the cause is, and move to the next failing test;
  a partial trace on two bugs beats silence on one.
- **Reproduce, trace, hypothesise, fix minimally, then run the full suite.** The fix is usually
  one or two lines; a large diff means you're patching the symptom.
- **Look for shared mutable state:** a default argument that's a list or dict, an object
  returned and then modified by the caller, a shallow copy where a deep one was needed
  (`list(x)` and `dict(x)` copy one level only; `copy.deepcopy` copies all of it).

**What the reports say about the bar:**

- **2 of 3 bugs is widely reported as passing.** One Colander candidate fixed about 2.5 of 3 and
  was hired; another fixed one. One interviewer stopped a candidate after bug 2: "good enough".
- **Debugger use is graded.** Two candidates whose setup broke (a Python version incompatible
  with the Mako checkout; a VS Code debugger failing on a package conflict, about 15 minutes
  lost) fell back to prints and were rejected. Check that the IDE **stops at a breakpoint
  inside the library**, not just that it's installed.
- **Interviewers help little, by design**, and may ask whether your change is the right fix or
  just one that makes the test pass. Explain the cause, not only the diff.
- **Read the neighbouring tests:** suites are often families of near-identical tests, and the
  passing neighbours of a failing one show which input breaks it.

**How requests rewinds a stream body** (checked against the library's current source): when
`PreparedRequest.prepare_body` (`models.py`) gets a body with `tell()`, it records
`self._body_position = body.tell()`. `PreparedRequest.copy` carries `_body_position` over, and
`SessionRedirectMixin.resolve_redirects` (`sessions.py`) calls `rewind_body` (`utils.py`) to
seek back to it before re-sending a 307 or 308. The planted bug breaks that chain: the
retried stream reads `b''` while `Content-Length` still promises the original length, so both
sides wait. Rewinding to `0` instead of the recorded position fails the partly read case
(`" world"` expected). The three tests the reports name are
`test_HTTP_307_ALLOW_REDIRECT_POST_DATA` (a string body, which passes),
`test_HTTP_307_ALLOW_REDIRECT_POST_WITH_SEEKABLE` and
`test_HTTP_307_ALLOW_REDIRECT_POST_WITH_PARTIAL_SEEKABLE`; they use the `httpbin` fixture from
`pytest-httpbin`, so check that it starts on your machine before the day.

**Practise it for real** (about 10 minutes; tried in this environment): clone requests,
`pip install -r requirements-dev.txt` in a virtual environment, and run
`python -m pytest tests/test_requests.py -k 307`; both tests pass. Now replace the
`rewind_body(prepared_request)` call in `sessions.py` with `pass` and run them again: the
string-body test still passes and the `io.BytesIO` one hangs, since the upstream tests set no
timeout. Trace from there with breakpoints in `resolve_redirects`. The requests kit (below)
is this exercise ready-made, with the bug planted elsewhere in the chain. The same works for Mako: `pip install -e ".[testing]"`, then
`python -m pytest test/ -v`. The latest Mako release is 1.4.3; use whatever version the
interviewer hands you. Plant a bug, close the file, and come back to it the next day.

**Full mock rounds:** the repository's `onsite_kits/` folder has five complete Bug Squash
kits to run on your own machine: a Mako checkout with three planted bugs (6 failing tests), a
Colander 2.0 checkout with three planted bugs in the reported areas (error aggregation in
`asdict()`, keys for nested list errors, serializing an empty list; 19 failing tests),
`streamjson`, a streaming JSON library in Moshi's design with three planted bugs (33 failing
tests), `paykit`, a small payments toolkit with many failing tests, and a requests 2.34.2
checkout with the 307 bug above planted (2 failing tests, which hang until a 60-second
timeout fails them). Copy one, set a 60-minute timer,
and work it exactly as above. Its `README.md` has the commands.

**Practise in the debugger you'll use on the day.** The [Kits & IDE](/kits) page opens four
of the Bug Squash kits in this app (requests is download-only) (editor, pytest and a step debugger across the library) and
downloads each one as a .zip. Use the app for quick reps, and do full rounds in PyCharm (or VS
Code), since that is what you'll use on the day. The Colander, streamjson and requests kits' `README.md` files have a PyCharm checklist: point the project at the kit's `.venv`, set pytest as the
test runner, Debug a failing test, and confirm a breakpoint inside the library stops. Then
practise Step Into / Step Over / Step Out, Evaluate Expression, a conditional breakpoint, and
an exception breakpoint (stops where a `TypeError` is raised, not where it is reported).

## AI-enabled programming

- **Plan before you prompt:** understand the part and sketch the solution's shape first, then
  give the agent clear intent and explicit constraints.
- **Review everything it writes:** push back on over-engineering, requirement mismatches and
  logic errors, and take over yourself when it misses.
- **Narrate why** you prompt, accept or reject.
- **Be ready for "How do you know this is correct?"**: test cases, manual checks and edge-case
  reasoning. The parts are revealed one at a time, so the [phone screen
  problems](#the-reported-questions) are the closest practice format here.

**The reported question: a transaction rule parser** (reported very often, most recently in
November 2026; also used as a tech screen). It has replaced one traditional coding round in
many loops since about April 2026, sometimes with only a few days' warning. You drive the
assistant rather than typing everything, and only about 30 minutes is coding time. A README
comes with the task: read it first.

- **Input:** a list of transactions and a list of rules. Each rule is an action (`accept` or
  `block`), then `if`, then a condition. Rules run **in order** and the **first matching rule
  wins**; later rules aren't evaluated.
- **Part 1:** flag conditions: `BLOCK if fraud_flag`, `ACCEPT if trusted_partner`.
- **Part 2:** comparisons (`amount > 10000`) combined with `AND` / `OR`.
- **Part 3:** nested conditions with parentheses. More parts follow than anyone finishes.
- **A variant** starts with string equality, where the field and the literal can be on either
  side of `=`. It defaults to `accept` when no rule matches, and the input is well-formed;
  boolean fields with `AND` / `OR` come next, then parentheses.
- **Ask about precedence:** one staff-level session wanted `AND` / `OR` **without** operator
  precedence. Don't assume Python's (`and` before `or`); get the rule from the README or the
  interviewer.
- **Expect the edge-case probe:** a merchant name containing `and` or `or`. Tokenize (quoted
  strings, identifiers, operators, parentheses) instead of splitting the raw text on the words.

**What the reports say:**

- **The task is easy and the rubric is inconsistent.** Lean too hard on the AI and they question
  whether you understand the code; write too much yourself and they say you underused it. An
  SDE-2 candidate finished two parts, narrated throughout, wrote good tests, and still got a No
  Hire on this round.
- **Passing every part isn't the end.** After all three parts passed, one interviewer asked the
  candidate to improve the structure of the AI-written part 3. Review generated code for
  readability before calling it done.
- **Check the model selector at the start.** One candidate stayed on a default model that made
  repeated mistakes; another reports a faster model was available. Naming and test cases get
  close scrutiny.
- **The AI may silently drop a condition or over-engineer.** Catching that is the signal, so keep
  narrating while it works.
- **Practising against an agent that plants bugs on purpose can mislead you** into treating
  bug-hunting as the goal.
- Some senior sessions used Codex as the agent, with string rules on excluded card or merchant
  names; that version's exact syntax isn't known.

**Practise it:** [Transaction Rule Parser](/problem/stripe-rule-parser) has the three parts
with every rule stated (precedence, missing fields, types). Solve it by driving your editor's AI
assistant the way the round expects: plan, delegate one piece, review, test.

A shape to ask the assistant for, so each part only adds grammar:

```text
tokenize(text) -> tokens        quoted strings, names, numbers, operators, ( )
parse(tokens)  -> tree          Flag(name) | Compare(field, op, value) | And(a, b) | Or(a, b)
evaluate(tree, txn) -> bool
decide(rules, txn) -> action    first rule whose condition is true; else the default
```

## Integration: HTTP and libraries

Read the spec and docs before coding, and test as you go: you're changing an existing system
and mustn't break it. The **APIs** problems (start with [GET: Active User Names](/problem/api-active-users)) practise
exactly the HTTP part (`GET`
with query parameters, `POST` with JSON, 404s, pagination, bearer tokens, retries, combining
two endpoints); they call a local mock API, so run them in the full app. The calls to know
without looking up:

```python
import requests

r = requests.get(url, params={"page": 2}, headers={"Authorization": f"Bearer {token}"}, timeout=10)
r.raise_for_status()                      # 4xx / 5xx -> exception
data = r.json()
r = requests.post(url, json={"title": "x"}, timeout=10)   # sends JSON with the right header
if r.status_code == 404: ...
```

**The reported question: Bikemap** (reported very often; most candidates finish 3 of 5 parts,
and 3.5 has passed). You clone a starter repository with data files and a task list, code on
your own machine, and share your screen. **AI tools aren't allowed in this round**, even in
loops where another round allows an agent. The interviewer may say little.

1. **Read the route** from a JSON file (a GeoJSON `FeatureCollection`; the track is the
   `LineString` at `features[0]["geometry"]["coordinates"]`) and print the first 10 points.
   Establish the **coordinate order** now: GeoJSON is `[longitude, latitude]`. Handle a missing
   or malformed file.
2. **Download the map:** `POST` the JSON payload from the starter code (center, width, height,
   zoom) to the static-map API and save the **binary** response as a PNG.
3. **Draw the route:** add markers (`color`, `label`, `coord`) and paths (`color`, ordered
   `positions`) to the payload. One reported prompt: a white `Start` marker on the first
   coordinate, a blue `Stripe` marker on the last, and paths alternating blue and brown
   **every ten line segments**. The payload in that version takes `{"lat": ..., "lon": ...}`
   objects, so swap carefully. Another version draws locally with Pillow instead.
4. **Landmarks:** read a second file and, for each landmark, find the nearest point on the
   track (a haversine function may be supplied). Ask whether distance to the segments is
   wanted, or just to the points.
5. A speed or timing calculation, rarely reached.

A variant reads the route from CSV and has four parts, ending with the landmark distances.

**Practise it:** [BikeMap: Ride to Map Integration](/problem/stripe-bikemap) rebuilds parts 1–4
(the GeoJSON swap, the render request, retries that skip `4xx`, pagination and invalid
landmark records) with a fake HTTP client, so the tests check exactly what you send. For the
full version (all 5 parts against a local mock API, on your own machine), use the BikeMap kit
in the repository's `onsite_kits/` folder.

**The traps:**

- **Coordinate order** backwards draws the route in the wrong place, silently.
- **Ten segments means eleven points per colour**, with neighbouring groups sharing an
  endpoint, and a last group shorter than ten must still be drawn:
  `[coords[i:i + 11] for i in range(0, len(coords) - 1, 10)]`.
- **Send JSON with `json=`:** `data=payload` form-encodes it, `json=json.dumps(payload)`
  encodes it twice, and passing both `data=` and `json=` ignores the JSON.
- **The response is bytes:** `r.raise_for_status()`, then
  `open("map.png", "wb").write(r.content)`, never `r.json()` or `r.text`.
- **Don't lose 5 minutes on auth headers and JSON parsing**: have the snippets warm.
- Reading the long prompt takes longer than coding it: map the starter code before editing.

**Another reported question: request replay** (older reports). Read recorded requests and
their responses from a JSON file, re-send each request to the API, and check that the new
response code matches the recorded one. Objects created during the replay get **new ids**, so
keep a map from each recorded id to the new one and rewrite later requests that refer to it
(a charge on a customer created earlier in the file). Only the outline survives in the source,
so there's no practice problem for it; the APIs problems cover the HTTP part, and the id map is
one `dict`.

**Other reported integration questions (2026):**

- **Payment reconciliation** (new in November 2026): load JSON payment files (amounts in
  cents) and print totals; turn them into a fixed-width, comma-separated "clearing file"
  (transaction id, timestamp, amount zero-padded on the left, currency), log in for a bearer
  token and submit it; download the bank's transactions, match them (timestamps may differ),
  and submit a report to a validation endpoint; then fold in disputes. The exact formats come
  with the starter files, so there's no practice problem; the APIs problems cover the HTTP
  part. One candidate's small bugs left them finishing part 2 with ten minutes to go, and the
  feedback rated integration below expectations: test each step as soon as it works.
- **Review assignment with JGit** (Java): diff two branches of a git repository with JGit,
  look each changed file up in a CSV of owners, and return the owner with the most changed
  files. One candidate's correct code didn't run because of a JGit setup mistake: build and
  run a "diff two branches" snippet before the day if you might get the Java version.

**Habits that save time in this round:**

- **Outline first, 3 to 5 minutes:** write the steps as comments (load, call, transform,
  output) and confirm them with the interviewer before coding.
- **Keep HTTP in a small client class** (base URL, auth header, timeout, one `get` method) and
  the logic in plain functions that take its results. The logic is then testable without the
  network, and retries live in one place.
- **Paginate with a generator** that yields items page by page (cursor pagination passes the
  last id seen, `starting_after` in Stripe's API, until `has_more` is false) rather than
  building one big list first.
- **Retry only what can succeed later:** `429`, `5xx` and timeouts, with exponential backoff
  and a little random jitter, and a cap on attempts. A `400` or `404` will fail the same way
  again.
- **Don't over-engineer:** no framework, no abstractions the task doesn't need.

```python
def iter_items(client, path):
    params = {"limit": 100}
    while True:
        page = client.get(path, params=params)
        yield from page["data"]
        if not page["has_more"]:
            return
        params["starting_after"] = page["data"][-1]["id"]
```

Follow-up questions reported: thousands of coordinates; running it as a service for many
users; a slow API or one that returns errors; how you'd test it.

```python
import json, math
import requests
from PIL import Image, ImageDraw          # pip install pillow, for the local-drawing version

with open("ride.json") as f:
    coords = json.load(f)["features"][0]["geometry"]["coordinates"]   # [lon, lat]
r = requests.post(url, json=payload, headers={"Authorization": f"Bearer {key}"}, timeout=10)
r.raise_for_status()
with open("map.png", "wb") as f:
    f.write(r.content)

img = Image.open("map.png"); draw = ImageDraw.Draw(img)
draw.line([(10, 10), (60, 40)], fill="blue", width=3)
draw.ellipse([(96, 96), (104, 104)], fill="white")   # an 8-pixel dot at (100, 100)
img.save("map.png")
```

Practise one full round against any free public JSON API: read JSON, `POST`, save bytes,
paginate, and draw on the image with Pillow.

## Onsite coding

Some loops have a coding round in the onsite, in the same style as the phone screen. The 2025
and 2026 reports:

| Problem | What it trains | The trap |
|---|---|---|
| [BitFont: Bitmap Text Renderer](/problem/stripe-bitfont) | grids as lists of strings, run-length decoding | glyphs side by side with no gap; a run of `0` still flips the pixel; ask whether part 2 wraps at a width instead |
| [URL Segment Compression](/problem/stripe-url-compression) | nested split and join, a reusable helper | counts can have two digits (`g10c`); fold the **original** letters; skip part 3 when told and write tests |
| [Support Task Assignment](/problem/stripe-worker-assignment) | greedy with tie-breaks, filters layered one per part | ties go to list position; a skill comes before affinity; an offline event after a skipped task still applies |
| [Currency Exchange Rate Converter](/problem/stripe-currency-converter) | graph search over rates | also reported on the phone screen (row 13 above) |
| [RBAC Role Resolver](/problem/stripe-rbac) | trees and indexes | also reported on the phone screen (row 14 above) |

Older reports: [Move Money Between Accounts](/problem/stripe-money-transfer) is the one with a full statement:
move money so every account ends at 100 or more, any working plan, then check a plan someone
hands you. The traps: feasibility is one sum (`total >= 100 * n`); a donor may give only what
is above the minimum; a plan is checked **step by step**, not just at the end. The follow-up
(fewest transfers) is NP-hard in general: say so and offer a heuristic. The same collection
lists load balancer, invoicer and rate limiter questions with no statement, so they aren't
rebuilt here.

**Account Scheduler with LRU** (2026, onsite): track when each account is locked until,
answer `is_available(account_id, t)`, then add `acquire(account_id, duration)` and, without an
id, acquire the **least recently used** available account. The report leaves out when
`acquire` happens (it has no time argument), what it does on a locked account, and whether an
account free exactly at `locked_until` is available, so it isn't rebuilt here. Ask those three
questions if you get it, and have an LRU ready both with `OrderedDict` (`move_to_end`,
`popitem(last=False)`) and by hand (a dict to doubly linked nodes that store their key).

## Design challenge and Experience & goals

- Design: use the flow and checklists in [System Design](/system-design): clarify requirements
  and scale, sketch the API and data model, then the components, then the trade-offs.
- Design topics in older reports: a **payment webhook** delivery system (retries, ordering,
  idempotent receivers), a **metrics / counter logging** system, **IAM** (roles, permissions,
  checking access fast), and a **ledger** (double entry, immutable records, balances).
- Experience & goals: have two or three flexible project stories ready (see
  [Behavioural prep](/plan#behavioural-prep)): a technically challenging project and how you
  approached it, a technical contribution that let others succeed, and a cross-functional
  project. Don't share anything your employers would consider confidential. Know what you want
  in your next role, and bring real questions for each interviewer, technical or not.

## The day before the onsite

- [ ] Run the setup checklist above on the machine you'll use, the day before and again that
  morning.
- [ ] Open a Bug Squash kit in your IDE and check that a breakpoint inside the library stops.
- [ ] Have the HTTP snippets (`requests.get` with params and headers, `post` with `json=`, saving
  bytes) and your two or three project stories ready.
