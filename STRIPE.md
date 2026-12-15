# Stripe online assessment and phone screen

Everything for the Stripe OA in one place: the format, how it is scored, the eleven reported
questions to practise on, the traps they share, and the idioms to have in your fingers.
The [phone screen](#phone-screen-and-onsite-coding) is a live round with an interviewer, and
has its own section and questions below.
It pulls together the tips you collected, the reported write-ups behind each problem, and the
pitfalls found while building them.

[TOC]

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

## The eleven reported questions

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
| 8 | [Merchant Payout Reserve Calculator](/problem/stripe-payout-reserve) | **stdin** | money, per-key policies with a default | print `750.00`, not `750.0`; cap each source before summing; unknown sources use `default`; round only the total; part 1 input must still work |
| 9 | [Request Routing System](/problem/stripe-region-router) | **stdin** | validation, haversine, ranking | `bool("false")` is `True`; validate before storing; antipodal points |
| 10 | [Card Range Obfuscation](/problem/stripe-card-ranges) | **stdin** | intervals, gap filling | zero padding; 8-digit BINs; later overlapping range wins |
| 11 | [Weekly Deployment Window Scheduler](/problem/stripe-deploy-windows) | **stdin** | interval merge/subtract, time zones, wrap-around | `UTC = local - offset`; touching intervals merge; split an interval that wraps past 10080; check the minimum length after trimming |

Each problem's **Editorial** tab ends with an *OA strategy* follow-up, and the *Discussion*
tab has the follow-up questions an interviewer might ask.

### Patterns they share

- **Cumulative simulation.** Process events in order, keep state in dicts, answer queries.
  (Ledger, Split Tender, Incident Monitor, Router, Async Events.)
- **State machines and repeats.** A record moves through fixed states; keep the allowed
  (state, event) pairs in a table and ignore everything else. Skip an event whose id was
  already seen. (Async Events; Incident Monitor's active and resolved alerts.)
- **Money.** Integer cents, exact rates, rounding once at the end, exact output format.
  (Chat Billing, Usage Billing, Split Tender, Ledger, Payout Reserve.)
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

## Practice beyond the eleven

- [Stripe OA speed drills](/drills?section=Stripe%20OA%20speed): split, `zip`, loops,
  sorting nested JSON with a `lambda` key, `cmp_to_key`. Then the *Stripe OA traps* topic in
  the [Quiz](/quiz).
- [Sorting real records](/reference#sorting-real-records) and
  [splitting and joining](/reference#splitting-and-joining-the-workhorses-of-parsing) in the
  Python Reference.
- Problems → **Multi-level** and **Real-world** use the same cumulative, rule-heavy format.

## Phone screen and onsite coding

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

| # | Problem | What it trains | The trap |
|---|---------|----------------|----------|
| 1 | [Transaction Fee Calculator](/problem/stripe-transaction-fees) | CSV by hand, rate tables, per-merchant counters | columns from the header, not fixed positions; round down; failed and pending pay 0 and don't count; the discount uses the count **before** this row |
| 2 | [Invoice / Payment Reconciliation](/problem/stripe-invoice-reconciliation) | parsing a memo, tiered matching, tie-breaks | split the payment on `", "` and re-join the memo; ids keep their case; an exact amount beats an older close one; `<=` on the forgiveness boundary |
| 3 | [Email Subscription Scheduler](/problem/stripe-email-scheduler) | event simulation, stable ordering | sort by the integer day, not the text; any offset, not just `-15`; a day's changes come before its emails; a renewal adds to the current expiry and moves `Expired` |
| 4 | [Business Account Verification (KYC)](/problem/stripe-kyc-verification) | row validation, sets, error codes | strip every field; length 5 to 31 **inclusive**; blocked terms match as substrings (`WORKSHOP` contains `SHOP`); count **distinct** name words, at least half in integers; report the **first** failed check |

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

## The day before and the day of

- [ ] Solve two of the eleven cold, against the clock, without looking at the editorial.
- [ ] Type the cheat sheet once from memory.
- [ ] Have a blank local file ready with the stdin template, in case you want to test there.
- [ ] Know how HackerRank's "Run" (examples only) differs from "Submit" (hidden tests).
- [ ] In the OA: submit after every part. A passing part 2 beats a half-finished part 4.
