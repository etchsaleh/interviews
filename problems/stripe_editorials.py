"""Editorials for the Stripe OA problems: one per part, all in the same shape.

Every part: **What this part adds**, **Idea**, a **Walkthrough** of that part's own example,
**Steps**, **Complexity**, **Pitfalls**. Part 1 also opens with **How to spot it** and
**Brute force**; the last part ends with **Follow-ups**. Walkthroughs only use the example of
their own part, so reading part 1's editorial never gives away a later part.
"""

EDITORIALS = {}

# ---------------------------------------------------------------- Chat Billing Calculation
EDITORIALS["stripe-chat-billing"] = [
    """
**What this part adds:** price each user's pay-as-you-go tokens in full blocks of 100 and print
the month's total per user, alphabetically.

**How to spot it:** **group by key, then price in integer cents.** Records become totals per
user (later, per user and plan), and a small pricing rule turns totals into cents. The algorithm
is trivial; the points are in the money handling: whole blocks, cents, formatting.

**Brute force:** price each session on its own and add the results. It's wrong, not just slow:
blocks count on the month's total, so two 150-token sessions are 3 blocks, not 2.

**Idea:** sum each user's input and output tokens over the month, then charge
`(input // 100) * 3 + (output // 100) * 4` cents and format the cents as dollars.

**Walkthrough** the statement's example:

```text
userA,100,120,payg   userA  in 100, out 120
userB,150,100,payg   userB  in 150, out 100
userB,100,130,payg   userB  in 250, out 230

userA: 1 * 3c + 1 * 4c =  7c -> "userA: $0.07"
userB: 2 * 3c + 2 * 4c = 14c -> "userB: $0.14"
```

**Steps:**

1. Split each record on `,` and `int()` the two token counts.
2. Add them into `totals[user] = [input, output]` (a `defaultdict`).
3. For each user in `sorted(totals)`: `cents = (inp // 100) * 3 + (out // 100) * 4`.
4. Format with `f"{user}: ${cents // 100}.{cents % 100:02d}"`.

**Complexity:** O(n + u log u) for n sessions and u users.

**Pitfalls:**

- Floats for money: keep everything in integer cents.
- `tokens / 100` instead of `tokens // 100`: partial blocks must be free.
- Dropping a user with no full blocks: they still appear, with `$0.00`.
- `$0.7` instead of `$0.07`: pad the cents with `:02d`.
- Ordering by first appearance instead of alphabetically.
""",
    """
**What this part adds:** a `fixed` plan: a $15.00 monthly fee that includes 40,000 input and
20,000 output tokens; only usage above that (the overage) is charged, at part 1's rates.

**Idea:** keep usage per `(user, plan)` instead of per user. For `fixed`, add 1,500 cents, take
the allowances off the month's totals (never below zero) and price what's left in full blocks.
`payg` is priced exactly as in part 1. A user's bill is the sum over their plans.

**Walkthrough** the statement's example:

```text
(userA, payg)   in 100, out 100
  1 * 3c + 1 * 4c                              =     7c
(userB, fixed)  in 45,000, out 22,000
  fee                                          = 1,500c
  in  45,000 - 40,000 = 5,000 -> 50 blocks * 3c =  150c
  out 22,000 - 20,000 = 2,000 -> 20 blocks * 4c =   80c

userA: 7c -> "$0.07"     userB: 1,730c -> "$17.30"
```

**Steps:**

1. Key the totals by `(user, plan)`.
2. For `fixed`: `cents = 1500`, then `inp = max(0, inp - 40000)` and `out = max(0, out - 20000)`.
3. Add the block price `(inp // 100) * 3 + (out // 100) * 4` for every plan.
4. Sum each user's plans; format as before.

**Complexity:** unchanged, O(n + u log u).

**Pitfalls:**

- Subtracting the allowance per session instead of from the month's total.
- A negative overage reducing the bill: clamp with `max(0, ...)`.
- Charging the fee per session instead of once.
- Letting unused input allowance cover output overage: the two allowances are separate.
""",
    """
**What this part adds:** a user can switch plans during the month. The fixed fee and both
allowances are prorated by the user's share of sessions on `fixed`, and blocks are counted
separately for each plan.

**Idea:** the share is `fixed_sessions / all_sessions` for that user. Multiply the fee and both
allowances by it, then price each plan's tokens as in part 2. A share like 1/7 makes the fee a
fraction of a cent, so keep amounts exact with `Fraction` and round only the user's total.

**Walkthrough** the statement's example, userA (4 sessions: 2 payg, 2 fixed):

```text
userA: 4 sessions, 2 on fixed -> share 2/4
payg   in 200, out 200
       2 * 3c + 2 * 4c                   =  14c
fixed  in 20,100, out 10,100
       fee 1,500 * 2/4                   = 750c
       allowance in  40,000 * 2/4 = 20,000
       allowance out 20,000 * 2/4 = 10,000
       overage 100 in, 100 out: 3c + 4c  =   7c
total  14 + 750 + 7 = 771c -> "userA: $7.71"
userB  payg only: 7c -> "userB: $0.07"
```

**Steps:**

1. Also count sessions per `(user, plan)` and per user.
2. For `fixed`: `share = Fraction(plan_sessions, user_sessions)`; fee `1500 * share`;
   overage `max(0, inp - 40000 * share)` and `max(0, out - 20000 * share)`.
3. Count blocks per plan: `overage // 100` works on a `Fraction` and gives an `int`.
4. Sum the user's cents exactly, then round once, halves up:
   `cents = math.floor(total + Fraction(1, 2))`.

**Complexity:** O(n + u log u).

**Pitfalls:**

- Counting blocks on all of a user's tokens together: 50 payg tokens plus 50 overage tokens is
  0 blocks, not 1, because each plan is costed separately.
- `2 // 4 == 0`: build the share with `Fraction`, not integer division.
- Rounding the fee before adding it: round the user's total only.
- Float allowances such as `40000 / 3 = 13333.33...`: exact fractions avoid comparing floats.

**Follow-ups:** OA strategy: write one `price(plan, inp, out, share)` helper so each part only
changes it, and check every example's arithmetic in cents before submitting. Real billing:
prorate by days rather than sessions, version the price table, and make the run idempotent
(one invoice id per user and month).
""",
]

# ---------------------------------------------------------------- Fraud Rings
EDITORIALS["stripe-fraud-rings"] = [
    """
**What this part adds:** group customers who share a device, transitively, and list every
group (ring), including customers who are alone.

**How to spot it:** **connected components with "shares an X" links.** "Same ring if they
share a device, and this is transitive" is union-find (or BFS over a customer-device graph).
Later parts add a second link type and a per-ring score, not a new algorithm.

**Brute force:** start with one set per customer and keep merging any two sets that share a
device until nothing changes: O(n²) or worse, but easy to trust, so the randomized test uses
it. Union-find does it in one pass.

**Idea:** customers are nodes and each device links everyone who used it. You never need the
edges themselves: remember the **first customer** seen with each device, and union every later
user of that device with that customer.

**Walkthrough** the statement's example:

```text
A:d1   d1 new: first_user[d1] = A   {A}
B:d2   d2 new: first_user[d2] = B   {A} {B}
C:d3   d3 new: first_user[d3] = C   {A} {B} {C}
D:d2   d2 seen (B): union(D, B)     {A} {B,D} {C}
B:d3   d3 seen (C): union(B, C)     {A} {B,C,D}

sort names, then rings by (-size, first name)
-> [["B", "C", "D"], ["A"]]
```

**Steps:**

1. Write an iterative union-find over a dict: `parent`, `find` with path compression, `union`.
2. For each entry `customer:device`: add the customer; if the device is in `first_user`, union
   with that customer, otherwise record it.
3. Group customers by `find(customer)` and sort each group.
4. Sort the groups with `key=lambda ring: (-len(ring), ring[0])`.

**Complexity:** O(n α(n)) for the unions plus O(n log n) for the sorting.

**Pitfalls:**

- Linking only consecutive transactions instead of everyone who shares the device.
- Forgetting customers with no shared device: they're rings of one.
- A recursive `find` or DFS: a 50,000-long chain hits Python's recursion limit.
- Returning sets: they're unordered; return sorted lists.
""",
    """
**What this part adds:** entries gain a credit card (`customer:device:card`). A shared card
links customers exactly like a shared device, and the two kinds of link mix. Add
`largest_ring`, the size of the biggest ring.

**Idea:** a card is just another key. Use the same "first customer per key" map, with keys
`("device", id)` and `("card", id)` so that a device and a card with the same id never link.
`largest_ring` is the maximum ring size, `0` with no transactions.

**Walkthrough** the statement's example:

```text
A:d1:123   device d1, card 123 new      {A}
B:d2:456   device d2, card 456 new      {A} {B}
C:d3:123   card 123 seen (A): union     {A,C} {B}
D:d2:789   device d2 seen (B): union    {A,C} {B,D}
E:d2:456   d2 and 456 seen (B): union   {A,C} {B,D,E}

largest_ring -> 3
```

**Steps:**

1. Parse up to three fields; the card is `None` when the line has only two.
2. In the same loop, union through both keys, skipping a `None` card.
3. Reuse the grouping from part 1 as a `group_customers` helper; `fraud_rings` sorts its result.
4. `largest_ring`: `max((len(r) for r in groups), default=0)`.

**Complexity:** unchanged.

**Pitfalls:**

- Grouping by device and by card separately and taking the larger answer: misses rings that
  need both kinds of link (A-B by device, B-C by card).
- One dict for devices and cards with raw ids: device `100` and card `100` would falsely link.
- Breaking part 1's two-field format.
""",
    """
**What this part adds:** a risk factor per entry. A ring's risk is the average risk of its
members after removing those with risk 0; return the risks, highest first.

**Idea:** group exactly as before, **then** score each ring. Removing zero-risk customers
happens after grouping, so a removed customer can still be the link that joins a ring. Each
customer's risk comes from their last entry; a ring with no members left is skipped.

**Walkthrough** the statement's example:

```text
rings (as in part 2): {A, C} and {B, D, E}
risk: A 90, B 50, C 0, D 100, E 30

{A, C}     drop C (0) -> [90]           -> 90 / 1  = 90.0
{B, D, E}  keep all   -> [50, 100, 30]  -> 180 / 3 = 60.0

sorted, highest first -> [90.0, 60.0]
```

**Steps:**

1. Build `risk[customer] = float(fields[3])` from every line, so the last entry wins.
2. For each ring from `group_customers`: `members = [risk[c] for c in ring if risk[c] != 0]`.
3. Skip the ring if `members` is empty; otherwise `round(sum(members) / len(members), 2)`.
4. Return `sorted(scores, reverse=True)`.

**Complexity:** O(n log n).

**Pitfalls:**

- Removing zero-risk customers before grouping: that can split a ring in two.
- Dividing by the ring's original size instead of the remaining members.
- Dividing by zero when every member has risk 0.
- Sorting rings by size instead of by risk.

**Follow-ups:** OA strategy: keep one `group_customers` helper and make each part a thin
function on top. If an example contradicts the stated rule, code the rule, note the
discrepancy, and check what the hidden tests reward. Production: streaming input (union-find is
already incremental), super-shared keys such as a café's device (cap the users per key), and
deletions (rebuild periodically, or keep a graph and BFS).
""",
]

# ---------------------------------------------------------------- Incident Monitor
EDITORIALS["stripe-merchant-alerts"] = [
    """
**What this part adds:** for each log, look at that merchant's last 30 seconds and trigger an
alert for every error code with at least 5 failures. An active alert is never triggered again.

**How to spot it:** **a sliding window per key, plus alert state.** "In the last 30 seconds"
over a sorted stream means a deque per merchant with running totals; "don't trigger again while
active" (and part 3's "resolve") means a set of active alerts per merchant.

**Brute force:** for every log, rescan that merchant's earlier logs with timestamps in
`[T - 29, T]` and recount: O(n²), too slow at 100,000 logs, but a perfect checker for random
tests. The deque adds and expires each log once.

**Idea:** per merchant, a deque of `(timestamp, code, count)` and a `Counter` of failures per
error code in the window. For each log: add it, drop logs at or before `T - 30` from the front,
then trigger every error code with `>= 5` failures that isn't already active.

**Walkthrough** the statement's example (failures in each merchant's window `[T - 29, T]`):

```text
log                  m1 500s   m2 500s   event
10,merchant1,500,2   2         -
10,merchant2,500,1   2         1
15,merchant1,500,2   4         1
20,merchant1,500,1   5         1         TRIGGER m1 500
20,merchant2,500,4   5         5         TRIGGER m2 500

-> ["20,TRIGGER,merchant1,500", "20,TRIGGER,merchant2,500"]
```

**Steps:**

1. Parse `timestamp, merchant, code, count`, all but the merchant as `int`.
2. Append the log to the merchant's deque and add `count` to `failures[code]` (codes other than 200).
3. While the oldest log has `timestamp <= T - 30`, pop it and subtract its count.
4. For each code with `failures[code] >= 5` not in `active[merchant]`: add it and record
   `(T, merchant, code, "TRIGGER")`.
5. Sort the events and format them as `T,TRIGGER,merchant,code`.

**Complexity:** O(n log n): each log is added and expired once, plus the final sort.

**Pitfalls:**

- Counting log lines instead of adding their `count` field.
- Off by one at the window edge: `[T - 29, T]` keeps `T - 29` and drops `T - 30`.
- Triggering again while the alert is active.
- Adding different error codes together: alerts are per `(merchant, code)`.
- Sorting status codes as strings.
""",
    """
**What this part adds:** an alert also needs **impact**: its failures must be more than 1% of
the merchant's successful volume (the `count` of 200 logs) in the same window.

**Idea:** keep a running success total in the same window, added and expired with the same
deque. The condition becomes `failures >= 5 and failures * 100 > successes`, compared in
integers. With no successes, any failures are more than 1%, and the integer form handles that
without dividing by zero.

**Walkthrough** the statement's example:

```text
check: failures * 100 > successes
10,merchant1,200,600   m1: 600 ok
12,merchant1,500,6     m1: 6 failures vs 600 ok
                       600 > 600? no: exactly 1%
15,merchant2,200,599   m2: 599 ok
16,merchant2,500,6     m2: 6 failures vs 599 ok
                       600 > 599? yes -> 16 TRIGGER
```

**Steps:**

1. In `add` and `expire`, update `successes` for code 200 and `failures[code]` otherwise.
2. Put the whole condition in one `breached(code)` helper:
   `failures[code] >= 5 and failures[code] * 100 > successes`.
3. Use `breached` in the trigger loop.

**Complexity:** unchanged.

**Pitfalls:**

- `failures / successes > 0.01`: divides by zero with no successes, and floats are fragile at
  exactly 1%.
- Counting successes over all time instead of the window.
- Adding all error codes together against the 1%: each code is checked on its own.
""",
    """
**What this part adds:** an active alert resolves when a log for that merchant arrives at `T`
and the window ending at `T` no longer meets the trigger conditions. A resolved alert can
trigger again later.

**Idea:** each `(merchant, code)` is a small state machine: inactive → TRIGGER → active →
RESOLVE → inactive. On every log for a merchant, first re-check **all** of that merchant's
active alerts with `breached` (resolving those that fail), then check for new triggers. The
incoming log's code doesn't matter: a 200 can resolve a 500 alert.

**Walkthrough** the statement's example:

```text
10,merchant1,500,6   m1: 6 failures        TRIGGER m1 500
16,merchant2,500,6   m2: 6 failures        TRIGGER m2 500
45,merchant1,200,1   m1 window [16, 45]:
                     no 500s left          RESOLVE m1 500
45,merchant2,200,1   m2 window [16, 45]:
                     6 failures vs 1 ok    stays active
```

**Steps:**

1. `active[merchant]` is a set of codes.
2. After updating the window, loop over `sorted(active[merchant])` (a copy, since the set
   changes): if `not breached(code)`, discard it and record `(T, merchant, code, "RESOLVE")`.
3. Then run the trigger loop from part 1.
4. The final sort on `(timestamp, merchant, code, event)` puts `RESOLVE` before `TRIGGER`.

**Complexity:** O(n · k) for k distinct error codes per merchant (small), plus the final sort.

**Pitfalls:**

- Re-checking only the incoming log's code: a 200 log can resolve a 500 alert.
- Resolving alerts of merchants that had no log at `T`.
- Changing a set while iterating over it: iterate over a sorted copy.
- Forgetting that a resolved alert may trigger again.

**Follow-ups:** OA strategy: put the condition in one `breached(code)` helper so part 2 is a
one-line change and part 3 reuses it; keep codes as `int` for the sort; compare the 1% in
integers. Production: late events (a watermark, emitting once it passes), noisy alerts (a
minimum volume, separate trigger and resolve thresholds) and memory (evict merchants whose
deque is empty).
""",
]

# ---------------------------------------------------------------- Financial Account Ledger
EDITORIALS["stripe-ledger"] = [
    """
**What this part adds:** accounts with a starting balance, funding requests that settle on a
day that depends on the method (WIRE the same day, ACH a day later), and balance queries.

**How to spot it:** **event simulation with a calendar.** Every `FUND` gets a settlement day;
a `BALANCE` on day `d` adds everything that has settled by `d`. Each later part only changes
how the settlement day is computed (weekends, cutoffs) or whether a request is accepted
(limits).

**Brute force:** on each `BALANCE`, rescan every earlier `FUND` and add the ones that have
settled by that day: O(n²), fine for 1,000 commands, and the randomized test's checker. A heap
keyed by settlement day makes it O(n log n).

**Idea:** keep each account's settled balance and a min-heap of pending funds
`(settle_day, seq, account, amount)`. A `BALANCE` on day `d` first pops and credits everything
with `settle_day <= d`. Because commands are processed in order, a query never sees a `FUND`
that comes after it.

**Walkthrough** the statement's example:

```text
INIT acct_1 10000         settled 10,000
FUND 1 acct_1 WIRE 5000   pending 5,000 (day 1)
FUND 1 acct_1 ACH 3000    pending 3,000 (day 2)
BALANCE 1 acct_1          day 1 settles: 15,000 -> 15000
BALANCE 2 acct_1          day 2 settles: 18,000 -> 18000

result -> "15000,18000"
```

**Steps:**

1. `INIT`: `balances.setdefault(account, int(parts[-1]))`, so only the first `INIT` counts (and
   `INIT acct USD 100` works too).
2. `FUND`: ignore unknown accounts; settle on `day` for WIRE, `day + 1` for ACH; push onto the
   heap with an increasing `seq` to break ties.
3. `BALANCE`: pop and credit while the top is due by `day`; append the balance, or `FAILURE`
   for an unknown account.
4. Return `",".join(results)`.

**Complexity:** O(n log n).

**Pitfalls:**

- Counting funds from commands after the query.
- A second `INIT` overwriting the first.
- Crediting funds to an unknown account.
- Returning a list instead of one comma-separated string.
""",
    """
**What this part adds:** weekends. Days 6 and 7 of each week are Saturday and Sunday. WIRE and
ACH submitted on a weekend count as submitted on Monday, and ACH settles one **business** day
later. New method STABLECOIN settles the same day, weekends included.

**Idea:** two helpers carry all the calendar work: `is_weekend(d)` is `d % 7 in (6, 0)`, and
`next_business_day(d)` is the first weekday strictly after `d`. First compute the effective
submission day (the day itself, or the next business day for a weekend WIRE or ACH), then the
settlement day: WIRE on the effective day, ACH on `next_business_day(effective)`.

**Walkthrough** the statement's example (day 5 is Friday, 6 Saturday, 8 Monday, 9 Tuesday):

```text
INIT acct_1 0
FUND 5 acct_1 WIRE 5000         Fri: settles 5
BALANCE 5 acct_1                -> 5000
FUND 6 acct_1 STABLECOIN 1000   settles 6 (no rules)
BALANCE 6 acct_1                -> 6000
FUND 6 acct_1 ACH 2000          Sat -> Mon 8; settles Tue 9
BALANCE 8 acct_1                -> 6000
BALANCE 9 acct_1                -> 8000
```

**Steps:**

1. Write `is_weekend` and `next_business_day` (skip forward while `is_weekend`).
2. `effective_day`: the day itself for STABLECOIN; `next_business_day(day)` on a weekend;
   otherwise the day.
3. `settlement_day`: `next_business_day(effective)` for ACH, `effective` otherwise.

**Complexity:** O(1) per request (at most two weekend days to skip).

**Pitfalls:**

- Friday ACH settling on Saturday: it settles Monday.
- A Saturday ACH settling Monday: it counts as submitted Monday, so it settles Tuesday.
- `d % 7 == 6 or d % 7 == 7`: the second is never true; Sunday is `0`.
""",
    """
**What this part adds:** submission hours (`day,hour`) and cutoffs: WIRE at 17, ACH at 20. A
weekday submission at or after the cutoff counts as the next business day. Weekends still move
to Monday at any hour; STABLECOIN still ignores both.

**Idea:** only the effective submission day changes: it becomes `next_business_day(day)` when
the day is a weekend **or** `hour >= cutoff`. Settlement then follows part 2's rules from the
effective day. Balances still compare whole days, so funds settling on day `d` are visible to
any later query on day `d`, whatever its hour.

**Walkthrough** the statement's example:

```text
FUND 1,16 acct_1 WIRE 5000   16 < 17: day 1, settles 1
FUND 1,17 acct_1 WIRE 3000   17 >= 17: day 2, settles 2
BALANCE 1,18 acct_1          -> 5000
BALANCE 2,0 acct_1           -> 8000
```

**Steps:**

1. Parse timestamps with `day, _, hour = text.partition(",")`, then `int(hour or 0)`, so a
   bare day still works.
2. In `effective_day`, add `or hour >= CUTOFF_HOUR[method]` to the weekend test.
3. `BALANCE` ignores the hour.

**Complexity:** unchanged.

**Pitfalls:**

- `hour > cutoff`: at the cutoff is already late.
- Applying the cutoff on top of the weekend move: Saturday 21:00 is Monday, not Tuesday.
- Comparing hours for settlement visibility: settlement is by whole day.
- Breaking the whole-day timestamps of parts 1 and 2.
""",
    """
**What this part adds:** ACH limits per account: 5,000,000 per effective day and 10,000,000 per
week. A request that would exceed either limit is rejected whole; reaching a limit exactly is
fine, and a rejected request uses no limit.

**Idea:** two counters per account, keyed by effective day and by week `(effective - 1) // 7`.
Check both before changing either; on rejection, don't schedule the request at all. Counting on
the effective day means part 3's cutoff and weekend moves also move the request's limit.

**Walkthrough** the statement's example:

```text
(acct_1 left out of each command)
FUND 1,10 ACH 5000000   day 1: 5.0M, week 5.0M     ok
FUND 1,11 ACH 1000      day 1 would be 5,001,000   rejected
FUND 1,21 ACH 4000000   21 >= 20 -> day 2
                        day 2: 4.0M, week 9.0M     ok
BALANCE 2,0 and 3,0     -> 5000000, 9000000
FUND 3,10 ACH 2000000   week would be 11.0M        rejected
BALANCE 4,0             -> 9000000
```

**Steps:**

1. `ach_by_day` and `ach_by_week` are `defaultdict(int)`s keyed by `(account, day)` and
   `(account, week)`.
2. For ACH: if `day_total + amount > 5_000_000` or `week_total + amount > 10_000_000`, return
   without scheduling.
3. Otherwise add the amount to both counters and schedule as before.

**Complexity:** O(1) per check.

**Pitfalls:**

- Counting on the calendar day instead of the effective day.
- `>=` in the check: reaching a limit exactly is allowed.
- Adding to one counter before the other check fails.
- Weeks as `day // 7`: day 7 (Sunday) would land in the next week.

**Follow-ups:** OA strategy: write the calendar helpers first and test them on days 5 to 9
(Friday to Tuesday); compute the effective day once and use it for settlement and limits alike.
Production: holidays (a business-day calendar instead of `% 7`), returning a reason for a
rejected ACH, and ordering guarantees when requests arrive from several servers at once.
""",
]

# ---------------------------------------------------------------- Split Tender Payments
EDITORIALS["stripe-split-tender"] = [
    """
**What this part adds:** gift cards and charges. A charge takes from the customer's gift card
first and puts the rest on the credit card. Every event returns one string.

**How to spot it:** **a greedy drain in a fixed order, then money rules.** Each part adds one
rule to the same `charge` step: several cards and their order (part 2), a surcharge on the
credit-card part (part 3), refunds (part 4). Exact money is the hidden test throughout.

**Brute force:** there's no slow version to beat: a direct simulation is the answer. The risks
are output format and, from part 3, floats.

**Idea:** a dict from customer to their card and balance. A charge uses
`min(balance, amount)` from the card and puts the rest on the credit card.

**Walkthrough** the statement's example:

```text
(expiry and ZIP fields left out)
1 ADD_GIFTCARD cust1 gc1 5000   ""
2 ADD_GIFTCARD cust2 gc2 2000   ""
3 CHARGE chg1 cust2 3000        gc2 pays 2,000, card 1,000
                                -> "1000,gc2:2000"
4 CHARGE chg2 cust1 3000        gc1 pays 3,000, card 0
                                -> "0,gc1:3000"
```

**Steps:**

1. Split each event on `,` and dispatch on the second field.
2. `ADD_GIFTCARD`: store the card id and balance for the customer; output `""`.
3. `CHARGE`: `used = min(balance, amount)`; subtract it; output `f"{amount - used},{card}:{used}"`,
   or just `str(amount)` when `used` is 0.

**Complexity:** O(1) per event.

**Pitfalls:**

- Printing `gc1:0` for an empty card: list only cards that were actually debited.
- Forgetting the `""` for events with no output: one string per event.
- Using another customer's card.
""",
    """
**What this part adds:** several cards per customer, each with an expiry: a card is valid at
time `T` only while `T < valid_before`. Cards are used in order of earliest expiry (ties by
card id), and the output lists debited cards sorted by card id.

**Idea:** keep a list of cards per customer. On a charge, drop the expired ones for good, sort
the rest by `(valid_before, card_id)` with "no expiry" as infinity, and drain them in that
order. Then print the debits sorted by card id, not in the order they were used.

**Walkthrough** the statement's example:

```text
time 3: charge 6,000
  gc1 5,000 valid before 10; gc2 4,000 valid before 5
  use order (earliest expiry): gc2, then gc1
  gc2 pays 4,000; gc1 pays 2,000; the card pays 0
  sorted by card id -> "0,gc1:2000,gc2:4000"
time 11: charge 1,000
  11 >= 10 and 11 >= 5: both expired, balances gone
  -> "1000"
```

**Steps:**

1. `cards[customer]` is a list of `[card_id, balance, valid_before]`; an empty `valid_before`
   means no expiry (`float("inf")`, our convention).
2. On a charge: `valid = [c for c in cards if now < c.valid_before]`, and store it back.
3. Loop over `sorted(valid, key=lambda c: (c.valid_before, c.card_id))`, taking
   `min(c.balance, remaining)` and recording `used[card_id]`.
4. Output `[str(remaining)] + [f"{cid}:{amt}" for cid, amt in sorted(used.items())]`, joined
   by commas.

**Complexity:** O(c log c) per charge for c cards of that customer.

**Pitfalls:**

- `<=` instead of `<`: at exactly `valid_before` the card is expired.
- Printing in use order instead of sorted by card id.
- Letting an expired balance come back later.
- Case-insensitive sorting: plain string order puts `"B"` before `"a"`.
""",
    """
**What this part adds:** ZIP surcharges. Rates come as inclusive ranges `start-end:rate`; the
charge's ZIP picks a rate (0 if it's in no range), and only the credit-card part is surcharged.

**Idea:** split exactly as in part 2, then multiply what's left for the credit card by
`1 + rate`. Keep the rate exact with `Fraction("0.05")`: as a float,
`int(100 * (1 + 0.15))` is `114`, not `115`.

**Walkthrough** the statement's example:

```text
ranges: 80000-89999 -> 2%, 90000-99999 -> 5%
time 2: cust1 charges 15,000 at ZIP 90210
  gift card   gc1 pays 5,000; 10,000 left
  ZIP 90210   in 90000-99999 -> 5%
  card        10,000 * (1 + 1/20) = 10,500
  output      "10500,gc1:5000"
```

**Steps:**

1. Parse each range into `(low, high, Fraction(rate))` and sort them.
2. Find the range containing the ZIP: a scan, or `bisect_right(starts, zip) - 1` and check
   `zip <= high`.
3. `card_total = int(remaining * (1 + rate))`.

**Complexity:** O(log m) per lookup with `bisect` for m ranges (a scan is fine for small m).

**Pitfalls:**

- Surcharging the whole amount instead of the credit-card part.
- Float rates: `int()` of `114.99999999999999` is `114`.
- Exclusive range ends: both ends are inclusive.
- Mixing string and number comparisons for ZIPs: pick one (ints here) and be consistent.
""",
    """
**What this part adds:** refunds. A refund goes back to the credit card first, up to what that
charge put on it (surcharge included); the rest becomes store credit: a new gift card
`REFUND_{charge_id}` with no expiry.

**Idea:** remember each charge's customer and credit-card total when you process it. A refund
sends `min(amount, card_total)` to the card and adds the rest as a non-expiring card, which
later charges use like any other card: after every expiring card, because it never expires.

**Walkthrough** the statement's example:

```text
chg1 (part 3): card paid 10,500, gc1 paid 5,000
time 3: REFUND chg1 12,000
  to the card    min(12,000, 10,500) = 10,500
  store credit   12,000 - 10,500 = 1,500
                 -> card REFUND_chg1, no expiry
  output         "10500,1500"
```

**Steps:**

1. In `charge`, save `charges[charge_id] = (customer, card_total)`.
2. In `refund`: `to_card = min(amount, card_total)`, `store = amount - to_card`.
3. If `store > 0`, add `REFUND_{charge_id}` to the customer's cards with expiry infinity.
4. Output `f"{to_card},{store}"`.

**Complexity:** O(1) per refund.

**Pitfalls:**

- Capping at the pre-surcharge amount: the card total includes the surcharge.
- Giving the store credit an expiry.
- Using the refund card before expiring cards: it never expires, so it goes last.
- Printing in use order: `REFUND_chg_1` sorts before `gc_2`.

**Follow-ups:** OA strategy: write `charge` for parts 1 and 2 with plain loops, then add the
surcharge as a separate step on the remaining amount, so each part changes one place. Print with
exactly the separators in the examples. Production: idempotency keys on charges and refunds,
partial refunds that split by ratio across tenders, and an audit log of every balance change.
""",
]

# ---------------------------------------------------------------- Request Routing System
EDITORIALS["stripe-region-router"] = [
    """
**What this part adds:** a command interpreter over stdin: `REGISTER` datacenters and
`SET_HEALTHY` them, printing `OK` or `ERROR` for each line.

**How to spot it:** **a command interpreter, parse → validate → mutate.** The algorithms are
easy; points come from exact output on every rule and every malformed line, across all parts.
Code quality is reviewed too, so give each command its own method.

**Brute force:** one long `if/elif` inside the read loop works for part 1 but gets hard to
extend. A `Router` class with one method per command and one `try/except` dispatcher keeps each
part a small addition.

**Idea:** a `Router` owns a dict from name to a datacenter record. The dispatcher parses
arguments inside one `try` and turns `ValueError` (bad number) or `IndexError` (missing
argument) into `ERROR`. Every method validates everything before it changes anything.

**Walkthrough** the statement's example:

```text
REGISTER us-west 38 -122 100     OK     new
REGISTER us-east 41 -74 150      OK     new
REGISTER us-west 50 -100 50      ERROR  name exists
REGISTER invalid-node 91 0 100   ERROR  latitude 91 > 90
REGISTER invalid-cap 0 0 0       ERROR  capacity 0
SET_HEALTHY us-east false        OK     us-east unhealthy
SET_HEALTHY fake-node true       ERROR  unknown name
```

**Steps:**

1. Read all lines with `sys.stdin.read().splitlines()`; skip blank ones; `parts = line.split()`.
2. Dispatch on `parts[0]`; parse `float(parts[2])`, `int(parts[4])` and so on inside the `try`.
3. `register`: return `ERROR` if a coordinate is out of range, `capacity <= 0` or the name
   exists; otherwise store a record with `healthy=True` and `load=0`.
4. `set_healthy`: look the name up with `.get`; set the flag from `text.lower() == "true"`.
5. Collect the outputs and print them once.

**Complexity:** O(1) per command.

**Pitfalls:**

- Storing before validating: a failed `REGISTER` must leave no trace.
- `bool("false")` is `True`: compare the text instead.
- Crashing on a missing argument instead of printing `ERROR`.
- Resetting the load when health changes.
- `int()` for coordinates: `37.5` is valid.
""",
    """
**What this part adds:** `DISTANCE lat1 lon1 lat2 lon2`: the great-circle distance in km by the
haversine formula with `R = 6371`, rounded to the nearest integer.

**Idea:** implement the formula exactly as given, in radians, and `round()` the result. Clamp
`a` to at most 1: for two exactly opposite points rounding can push it just above 1, and
`sqrt(1 - a)` would raise `ValueError`, which the dispatcher would turn into a wrong `ERROR`.

**Walkthrough** `DISTANCE 0 0 10 10` (the statement's rounding example):

```text
φ1 = 0, φ2 = 0.174533 rad;  Δφ = Δλ = 0.174533 rad
a = sin²(Δφ/2) + cos φ1 · cos φ2 · sin²(Δλ/2)
  = 0.007596 + 0.984808 · 0.007596 = 0.015077
c = 2 · atan2(√0.015077, √0.984923) = 0.246197
d = 6371 · 0.246197 = 1568.52
round -> 1569        (int() would print 1568)
```

**Steps:**

1. Validate all four coordinates first; `ERROR` if any is out of range.
2. `math.radians` on both latitudes and on both differences.
3. `a = sin(dφ/2)**2 + cos(φ1) * cos(φ2) * sin(dλ/2)**2`, then `a = min(1.0, a)`.
4. `round(6371 * 2 * atan2(sqrt(a), sqrt(1 - a)))`.

**Complexity:** O(1).

**Pitfalls:**

- `int(d)` truncates: 1568.52 becomes 1568.
- Degrees passed to `sin` and `cos`.
- No clamp on `a`: exactly antipodal points crash (the statement's own reference prints
  `ERROR` there).
""",
    """
**What this part adds:** `ROUTE lat lon`: send one request to the nearest healthy datacenter
that still has room, and print the choice, its distance and every healthy candidate.

**Idea:** for each request, score every healthy datacenter, sort by `(distance, name)`, and
walk the list to the first with `load < capacity`. The candidate list is the whole sorted list,
full datacenters included.

**Walkthrough** the statement's example:

```text
node-A (0, 0) capacity 1, node-B (0, 0) capacity 1
node-C is unhealthy: not a candidate

ROUTE 0 0   A 0 km, B 0 km; A has room (load 1/1)
            -> node-A 0 node-A,node-B
ROUTE 0 0   A full; B has room (load 1/1)
            -> node-B 0 node-A,node-B
ROUTE 0 0   both full
            -> None node-A,node-B
```

**Steps:**

1. Validate the point.
2. `scored = sorted((haversine_km(...), dc.name) for dc in datacenters if dc.healthy)`.
3. `candidates = ",".join(name for _, name in scored)`.
4. The first entry with `load < capacity`: add 1 to its load and return
   `f"{name} {dist} {candidates}"`.
5. Otherwise return `f"None {candidates}".rstrip()` (just `None` when nobody is healthy).

**Complexity:** O(N log N) per request for N healthy datacenters (the output lists all of them,
so it's at least O(N) anyway).

**Pitfalls:**

- Dropping full datacenters from the candidates: only unhealthy ones are left out.
- Printing a distance after `None`.
- Spaces after the commas in the candidate list.
- Forgetting to add 1 to the chosen datacenter's load.
- A trailing space after `None` when nobody is healthy.

**Follow-ups:** OA strategy: read every part before coding; paste each sample as a local test
and diff the output; have haversine with `min(1.0, a)` ready and check it against a known pair.
Scaling: bucket datacenters on a coarse lat/lon grid (or geohash) and search outward from the
request's cell.
""",
]

# ---------------------------------------------------------------- Card Range Obfuscation
EDITORIALS["stripe-card-ranges"] = [
    """
**What this part adds:** read a BIN and its card-number ranges from stdin, and fill every gap
so the ranges cover the BIN's whole range: the first extends back to offset 0, a middle gap
goes to the range before it, the last extends to the maximum offset.

**How to spot it:** **sort intervals, then fix the boundaries in one pass.** Covering the whole
range never needs the 10¹⁰ card numbers, only the N starts and ends. The traps are formatting
(16 digits with leading zeros) and off-by-one errors on ranges that already touch.

**Brute force:** paint every card number and read off the runs: correct, but there are 10¹⁰
numbers. On a tiny range it makes a good randomized checker.

**Idea:** sort by start. Set the first start to 0; for each neighbouring pair with
`prev.end + 1 < cur.start`, set `prev.end = cur.start - 1`; set the last end to `9999999999`.
Then print each offset padded to 10 digits after the BIN.

**Walkthrough** the part's example (BIN 123456):

```text
sorted offsets            after the pass
1000000000-2000000000 V   0000000000-2999999999 V
3000000000-4000000000 M   3000000000-4999999999 M
5000000000-6000000000 A   5000000000-9999999999 A
(V = VISA, M = MASTERCARD, A = AMEX)

first start -> 0; each gap -> the range before it;
last end -> 9999999999. Printed after the BIN:
1234560000000000,1234562999999999,VISA
1234563000000000,1234564999999999,MASTERCARD
1234565000000000,1234569999999999,AMEX
```

**Steps:**

1. Read the non-blank lines: the BIN as a **string**, then N, then N lines of
   `start,end,brand`.
2. Parse each range into `[int(start), int(end), brand]` and sort.
3. Fix the boundaries as above.
4. Print `f"{bin}{start:010d},{bin}{end:010d},{brand}"` for each range.

**Complexity:** O(N log N) for the sort, O(N) for the pass.

**Pitfalls:**

- Printing offsets without zero padding: `4242420500` isn't a 16-digit card number.
- Building the card number as an `int` from the BIN: a leading zero in the BIN is lost.
- Extending ranges that already touch (`prev.end + 1 == cur.start`).
- Forgetting the leading or trailing gap.
- Reading fixed line positions when the input has blank lines.
""",
    """
**What this part adds:** the BIN may have 6 **or 8** digits. Card numbers stay 16 digits, so
the offsets have `16 - len(BIN)` digits.

**Idea:** compute the offset width once and use it everywhere the 10 was hard-coded: the
maximum offset `10**width - 1` and the zero padding.

**Walkthrough** the part's example:

```text
BIN 42424242: width 16 - 8 = 8, max offset 99999999
00000500-00000999 AMEX is the only range:
  start -> 00000000, end -> 99999999
printed: 4242424200000000,4242424299999999,AMEX
```

**Steps:**

1. `digits = 16 - len(bin_prefix)`.
2. Last end: `10 ** digits - 1`.
3. Format with a variable width: `f"{x:0{digits}d}"`.

**Complexity:** unchanged.

**Pitfalls:**

- A hard-coded `9999999999` or `:010d`: every 8-digit test fails.
- Taking the width from the input offsets' length instead of from the BIN.
""",
    """
**What this part adds:** ranges may overlap. Where they do, the range that comes **later in the
input** wins, and an earlier range keeps only what it alone covers, which can split it in two.
Then fill the gaps as before.

**Idea:** first resolve overlaps into disjoint pieces, then run part 1's gap filling on the
pieces. Sweep left to right over the boundaries with a max-heap of the ranges covering the
current point, ordered by input position: the top of the heap owns the stretch until it ends or
the next range starts.

**Walkthrough** the part's example (input order: VISA 0, MASTERCARD 1):

```text
input: VISA 0-999 (#0), MASTERCARD 300-399 (#1)
x = 0     heap VISA        piece [0, 299] VISA
                           (MASTERCARD starts at 300)
x = 300   heap MC, VISA    piece [300, 399] MASTERCARD
x = 400   MC ended         piece [400, 999] VISA
fill gaps: the last end -> 9999999999
4242420000000000,4242420000000299,VISA
4242420000000300,4242420000000399,MASTERCARD
4242420000000400,4242429999999999,VISA
```

**Steps:**

1. Tag each range with its input index and sort by start.
2. At point `x`: push every range with `start <= x` as `(-index, end, brand)`; pop tops that
   ended before `x`.
3. Empty heap: jump `x` to the next start. Otherwise the piece runs to
   `min(top.end, next_start - 1)`.
4. If the previous piece came from the same range and touches, extend it instead of adding one.
5. Set `x = piece_end + 1` and repeat; then fill the gaps as in part 1.

**Complexity:** O(N log N): at most 2N pieces, each with heap operations.

**Pitfalls:**

- Clipping each range to start after the previous one (`start = max(start, prev_end + 1)`):
  that makes the earlier-**starting** range win, not the later one in the input.
- Painting ranges one at a time over a list: O(N²), too slow at 100,000.
- Ending a piece at the next start without checking whether the new range actually wins.

**Follow-ups:** OA strategy: read the BIN as a string, print with `f"{x:0{width}d}"`, and test
the example by hand before submitting. Say out loud that the statement leaves the direction of a
middle gap open and that you follow the example (to the range before). Lookups: keep the filled
starts and answer "which brand is this card?" with `bisect_right(starts, offset) - 1`.
""",
]

# ---------------------------------------------------------------- Deployment Window Scheduler
EDITORIALS["stripe-deploy-windows"] = [
    """
**What this part adds:** a minute is deployable if some `allowed` interval covers it and no
`freeze` interval does. Read the rows from stdin and print the deployable stretches, merged and
sorted, one `start end` line each.

**How to spot it:** **interval algebra.** "In an allowed interval and in no freeze" is the union
of allowed minus the union of freezes: merge, then subtract. Part 2 only changes how intervals
are produced (time zones, the week boundary) and which results are kept, so keep `merge` and
`subtract` as reusable helpers.

**Brute force:** test every minute of the week (10,080 of them) against every row: fine for a
few rows, and the randomized checker here, but too slow at 100,000 rows. Only the endpoints
matter.

**Idea:** merge the allowed intervals, merge the freezes, and subtract the freezes from the
allowed intervals with two pointers. The pieces come out sorted, and no two touch: merged
allowed intervals have gaps between them, and so do merged freezes.

**Walkthrough** the statement's example:

```text
allowed, merged     [540, 600)
freeze, merged      [570, 585)
before the freeze   [540, 570)
after the freeze    [585, 600)
-> prints "540 570" and "585 600"
```

**Steps:**

1. Read all lines, strip them, skip blanks; the first is the mode. Route on it, so part 2 is a
   separate function.
2. `merge`: sort; skip empty intervals; extend the last interval while `start <= last_end`
   (touching counts).
3. `subtract`: for each allowed interval, skip freezes that end before it; for each freeze that
   overlaps, output the part before it (if any) and set `start = max(start, freeze_end)`;
   output whatever remains.
4. `print(start, end)` for each piece, in order.

**Complexity:** O(n log n) for the sorts; the subtraction is linear.

**Pitfalls:**

- Treating `[100, 200)` and `[200, 300)` as having a gap: they touch.
- Dropping an allowed interval after its first freeze instead of continuing past it.
- Advancing the freeze pointer past a freeze that also covers the next allowed interval.
- Printing `[540, 570]` or `540,570`: the format is `540 570`.
""",
    """
**What this part adds:** a configuration line (`utc_now`, lead time, minimum length, `k`),
local times with a time-zone offset, intervals that wrap past the end of the week, and a filter
on the results: start no earlier than `utc_now + lead_time`, at least the minimum length, at
most `k`.

**Idea:** convert each interval to UTC and keep it inside the week: `(start - offset) % 10080`
for the start, the same length as before, and split it at `10080` if it runs past the end.
Then part 1's `deployable` does the rest. Walk the result in order: trim each window's start
to the earliest start, keep it if it's still at least the minimum length, and stop at `k`.

**Walkthrough** the statement's example:

```text
config: utc_now 1020, lead 0 -> earliest 1020
        min length 10, k 5
offset -480: UTC = local + 480
allowed [540, 600)  -> [1020, 1080)
freeze  [550, 565)  -> [1030, 1045)
deployable          -> [1020, 1030), [1045, 1080)
trim at 1020        -> unchanged
lengths 10 and 35, both >= 10
-> prints "1020 1030" and "1045 1080"
```

**Steps:**

1. `now, lead, min_len, k` from the first row after the mode.
2. For each window row: `length = end - start`; `s = (start - offset) % 10080`. If
   `s + length <= 10080`, the UTC interval is `[s, s + length)`; otherwise it's
   `[s, 10080)` and `[0, s + length - 10080)`.
3. `deployable(rows)` with part 1's helpers.
4. For each window: `start = max(start, earliest)`; keep it if `start < end` and
   `end - start >= min_len`; stop after `k`.

**Complexity:** O(n log n); each row becomes at most two intervals.

**Pitfalls:**

- The offset sign: `UTC = local - offset`, so `-480` adds 480 minutes.
- `% 10080` on both ends: a whole-week `[0, 10080)` becomes `[x, x)`, which a check like
  `start < end` throws away. Convert the start and keep the length (or treat `start == end`
  after conversion as a full wrap).
- Checking the minimum length before trimming, or dropping a window that is exactly the
  minimum length (`>=`, not `>`).
- Keeping a window that ends at or before the earliest start (after trimming it's empty).
- An allowed interval in one zone and a freeze in another: convert both before subtracting.

**Follow-ups:** OA strategy: route on the mode first; write and test `merge` and `subtract`
before any time-zone code; then add `to_utc` and the final filter as separate steps. Write
your reading of each open point (pieces checked separately, length after trimming) on one line,
so you can flip it if a hidden test fails. Production: real time zones change with daylight
saving, so store zone names, not offsets, and convert per date.
""",
]


# ---------------------------------------------------------------- Discussion follow-ups
# One sample answer per discussion question, in the same order.

DISCUSSION_ANSWERS = {}

DISCUSSION_ANSWERS["stripe-region-router"] = [
    f"""
`RELEASE <name>`: `ERROR` for an unknown name or a load already at 0; otherwise `load -= 1` and
`OK`.

Keep the load when a datacenter turns unhealthy. The requests already routed there are still in
flight and still occupy its capacity. Resetting load to 0 would let the datacenter accept a
full batch of new requests the moment it recovers, on top of the old ones, and the old
requests' `RELEASE`s would then free slots the new requests are using (or fail at 0), so the
count no longer matches reality. Health decides whether **new** requests go there;
load counts what is **already** there. If unhealthy means "those requests failed", the caller
retries them elsewhere and releases them explicitly, which keeps the bookkeeping in one place.
""",
    f"""
Index datacenters by location so a request only looks at nearby ones:

- **Grid or geohash buckets:** put each datacenter in a cell (say 1° × 1°, or a geohash
  prefix). For a request, search its cell, then rings of neighbouring cells outward, and stop
  once the next ring is farther than the best datacenter with room found so far.
- **k-d tree / ball tree:** convert lat/lon to 3-D unit vectors (no wrap-around at ±180°) and
  query nearest neighbours; straight-line distance on the sphere ranks the same as
  great-circle distance.

Health and capacity: keep only datacenters that are healthy **and** have room in the index.
Remove one when it turns unhealthy or fills up, re-insert it when it recovers or a slot
frees: O(log n) in a tree, O(1) in a bucket. Also say that the output's full candidate list is
O(n) per request by itself, so at this scale that part of the format would have to go.
""",
    """
Follow the statement: it says to sort by the rounded km, and the tie then goes to the name.
Sorting by the exact distance is arguably "more correct" (1111.6 km really is nearer), but it
changes visible output, so it's a spec decision, not yours.

In an OA, implement the literal rule, leave a one-line comment, and keep the choice in one
place so a failing hidden test can be fixed by changing one line:

```python
# spec: rounded km, then name
scored = sorted((round(d), n) for d, n in exact)
# alternative: sort by (d, name), print round(d)
```

In a live interview, say both readings out loud and ask which one they want.
""",
    """
Separate the layers so each part only adds code:

- `Datacenter`: a small `@dataclass` (name, lat, lon, capacity, healthy, load).
- Pure helpers: `valid_point(lat, lon)` and `haversine_km(...)`, testable alone.
- `Router`: one method per command (`register`, `set_healthy`, `distance`, `route`), each
  validating everything before it changes state and returning the output line.
- A dispatcher: a dict from command name to a parser + method; parsing errors
  (`ValueError`, `IndexError`) become `ERROR` in one `try`.
- `main()`: read stdin once, write stdout once.

Part 3 is then one new method and one new dict entry, reusing `valid_point` and
`haversine_km`; nothing written for parts 1 and 2 changes.
""",
]

DISCUSSION_ANSWERS["stripe-merchant-alerts"] = [
    f"""
Per merchant: a deque of the last 30 seconds of `(timestamp, code, count)` entries, a
`Counter` of failures per code, the success total, and the set of active alerts. That's
bounded by the window (at most one entry per second and status code over 30 seconds), not by
the stream's length.

Dropping quiet merchants: when a merchant's deque empties and it has no active alert, delete
its state. A deque is only trimmed when that merchant logs again, so a merchant that goes quiet
never empties its own; run a periodic sweep as well: keep a
min-heap of `(last_seen, merchant)` (or a TTL cache) and drop merchants unseen for more than 30
seconds with no active alerts. Memory is then proportional to the merchants active in the last
30 seconds.
""",
    """
Switch from "process each log as it arrives" to **event time with a watermark**:

- Keep a watermark `W = max_timestamp_seen - 5`. Buffer incoming logs in a min-heap by
  timestamp.
- Only process logs with `timestamp <= W`, in timestamp order. The window `[T - 29, T]` is
  complete once `W >= T`, so that's when it's safe to evaluate and emit for `T`.
- Logs older than the watermark (more than 5 seconds late) are dropped or sent to a side
  output, and counted in a metric.

The cost is latency: alerts fire 5 seconds later. Stream processors such as Flink and Kafka
Streams handle exactly this with "bounded out-of-orderness" watermarks.
""",
    f"""
Combine a few standard techniques:

- **Minimum volume:** only alert when the window has, say, at least 100 transactions, or
  require more failures at low volume.
- **Longer windows or persistence:** require the condition to hold for N consecutive checks
  or a few minutes, not one burst.
- **Hysteresis:** trigger above 1%, resolve only below 0.5% and after a quiet period, so an
  alert doesn't flap on and off around the threshold.
- **Per-merchant baselines:** compare with that merchant's normal error rate, not a global 1%.
- **Burn-rate alerts:** page when the error budget is being spent fast over both a short and
  a long window (the SRE approach).
""",
    f"""
Shard by `merchant_id`: all of a merchant's state lives on one worker, so the window and
alerts never need cross-machine coordination.

- Partition the input by merchant (for example a Kafka topic keyed by `merchant_id`), which
  keeps each merchant's logs in order within its partition.
- Map merchants to workers with consistent hashing, so adding a worker moves only a fraction
  of merchants.
- Each worker emits its own alert stream; merge-sort the streams by
  `(timestamp, merchant, code, event)` if one global order is needed.
- A hot merchant can be split further by status code, since alerts are per
  `(merchant, code)`; only the success total must then be shared.
""",
]

DISCUSSION_ANSWERS["stripe-fraud-rings"] = [
    f"""
Union-find is already incremental: each new transaction adds its customer and unions with the
first customer seen for its device and card, in nearly O(1) amortized time.

Keep per-root aggregates and merge them in `union`: ring size, the sum and count of non-zero
risk factors (for part 3), and, if you need members, a member list per root, appending the
smaller list to the larger (O(n log n) in total).

What it can't do: **split** a ring. Union-find only merges; there's no way to undo a link (see
the deletion question). It also can't say **why** two customers are linked (the path of shared
keys) unless you store the edges separately.
""",
    """
Treat very common keys as weak evidence instead of a hard link:

- **Cap the degree:** ignore (or flag for review) a device or card shared by more than K
  distinct customers, say 20. A café tablet or a family card stops merging everyone.
- **Weight links:** a device shared within the same hour is stronger evidence than one shared
  a year apart; require a minimum total weight, or two independent links, before merging.
- **Time windows:** only link customers whose shared use overlaps in time.
- **Better algorithms:** replace connected components with community detection on a weighted
  graph, which tolerates a few spurious edges.

Mention the trade-off: caps make it easier for fraudsters to hide behind a busy key, so flag
those keys rather than silently ignoring them.
""",
    """
Union-find merges sets but doesn't remember which link caused each merge, so removing a
customer can't tell you whether the ring must split: the removed customer may have been the
only bridge.

Options, simplest first:

- **Soft delete:** mark the customer closed but keep their links. This matches part 3, where
  removed customers still connect a ring, and is often what investigators want.
- **Rebuild:** recompute rings from the current data periodically or on demand; O(n α(n)) is
  fast enough for many systems.
- **Local recompute:** keep the graph's adjacency lists; on deletion, BFS from the removed
  customer's neighbours to find the new components of that ring only.
- **Fully dynamic connectivity:** algorithms exist (Holm, de Lichtenberg and Thorup), but
  they're complex and rarely worth it.
""",
    """
Under the stated rule, `E:d2:123` links E to B and D through device d2 **and** to A and C
through card 123, so all five customers form one ring. Any rule that links through both devices and cards
transitively merges them; only a non-transitive rule (say, each customer joins the ring of its
first shared key) gives `{A, C}` and `{B, D, E}`. The most likely explanation is a typo (E on
card 456, which is the version this problem uses).

How to raise it:

- **Live interview:** "Under the rule as written, E's card 123 joins both groups, so I'd
  expect one ring of five. Did you mean card 456, or is there a rule I'm missing?" Show the
  trace in two lines.
- **OA:** implement the stated rule (the hidden tests are generated from the rule, not the
  typo), and leave a one-line comment noting the discrepancy.
""",
]

DISCUSSION_ANSWERS["stripe-card-ranges"] = [
    """
The statement says to "extend neighbouring ranges" without saying which one, so use the
example as the tie-breaker: in example 2, each gap is absorbed by the range **before** it.
Without an example, pick one, say why, and keep it in one line:

```python
if prev[1] + 1 < cur[0]:
    # gap goes left, as in example 2
    prev[1] = cur[0] - 1
    # to go right instead: cur[0] = prev[1] + 1
```

In the interview, say it out loud: "The statement doesn't say which side gets a middle gap.
The example extends the earlier range, so I'll do that; if you meant the later one it's a
one-line change."
""",
    f"""
**Card testing** is fraudsters trying stolen or generated card numbers in bulk to find which
work. A gap means some card numbers have no brand. If those numbers take a different path
(an "unknown brand" error, no brand-specific checks), the response leaks information about
which ranges exist, and unchecked paths can be abused.

Extending a neighbour gives every number in the BIN a brand, so all numbers behave alike and
the response reveals nothing.

What can go wrong: a real card in the gap may get the **wrong** brand, so it's routed to the
wrong network, quoted the wrong fees or declined. Filling also hides bad source data, so log
every gap you fill and alert when gaps appear or grow.
""",
    """
Sorting and printing stay the same; only the pass changes. Instead of stretching a
neighbour, insert a new range for each gap:

```python
filled, nxt = [], 0
for start, end, brand in pieces:
    if start > nxt:        # leading or middle gap
        filled.append([nxt, start - 1, "UNKNOWN"])
    filled.append([start, end, brand])
    nxt = end + 1
if nxt <= max_offset:      # trailing gap
    filled.append([nxt, max_offset, "UNKNOWN"])
```

Ranges that touch produce no `UNKNOWN` entry, exactly as they produced no extension before.
""",
    f"""
After filling, the ranges are sorted, disjoint and contiguous, so a lookup is a binary search
over the starts:

```python
import bisect
starts = [s for s, _, _ in filled]
def brand_of(offset):
    i = bisect.bisect_right(starts, offset) - 1
    return filled[i][2]
```

`bisect_right(starts, x) - 1` is the last range starting at or before `x`, which must contain
it because there are no gaps. For many BINs, keep a dict from BIN to its `(starts, brands)`
arrays, or one sorted array of full 16-digit numbers across all BINs. Build once, query in
O(log n), and rebuild (or swap in a new copy) when the metadata changes.
""",
]

DISCUSSION_ANSWERS["stripe-chat-billing"] = [
    f"""
Binary floats can't represent most decimal fractions exactly, so money computed with them is
off by tiny amounts that rounding then exposes:

```python
0.1 + 0.2          # 0.30000000000000004
round(2.675, 2)    # 2.67, not 2.68
                   # (stored as 2.67499999...)
f"{{0.145:.2f}}"     # '0.14': the half rounds down
int(100 * 1.15)    # 114, not 115
```

Integer cents are exact for sums. `Fraction` is exact for proration (`1500 * Fraction(2, 7)`).
`Decimal` is exact for decimal amounts and lets you choose the rounding:
`Decimal("2.675").quantize(Decimal("0.01"), ROUND_HALF_UP)` is `2.68`.
""",
    """
Prorate by **time on each plan**, not by session count: someone on `fixed` for 10 days of a
30-day month pays `1500 * 10/30` cents and gets a third of the allowances, however many
sessions they opened.

Data you need: a plan history per user, `(plan, start, end)` with timestamps for each switch,
plus timestamps on usage records so tokens are assigned to the plan that was active when they
were used. This is how subscription billing systems such as Stripe Billing prorate: by the
fraction of the billing period on each price.
""",
    f"""
Make prices **versioned and immutable**: never edit a price; add a new version with an
`effective_from` timestamp.

```python
# per plan: versions sorted by effective_from
t = session_time
i = bisect.bisect_right(effective_from, t) - 1
rate = versions[i]
```

Each session is billed at the version in effect when it happened. Group usage by
`(user, plan, price_version)` and count blocks per group, just as part 3 counts them per
plan. The invoice lists one line per version, so the customer can see the change. Stripe
models it the same way: a price's amount can't be changed after it's created, so you create a
new price and archive the old one.
""",
    """
Make every step safe to repeat:

- **Deterministic key:** one invoice per `(user_id, billing_month)`, enforced by a unique
  constraint. A re-run finds the existing invoice and skips it (or upserts the same values).
- **Immutable input:** bill from a snapshot of the month's usage, so a re-run computes the
  same totals.
- **Atomic write:** write the invoice and mark the user as billed in one transaction.
- **Idempotent charging:** send the charge with an idempotency key derived from the invoice id
  (Stripe's `Idempotency-Key` header), so a retry after a timeout can't charge twice.
- **Checkpoints:** process users in batches and record progress, so a crash resumes instead
  of restarting.
""",
]

DISCUSSION_ANSWERS["stripe-deploy-windows"] = [
    """
It's wrong whenever the minimum length matters: a 90-minute window from Sunday 23:00 to
Monday 00:30 UTC is one continuous stretch in real time, but as two pieces of 60 and 30
minutes it fails a 60-minute minimum on the Monday side and loses half its length.

To return it as one window, stop cutting the timeline at the week boundary. Lay the week out
starting from the earliest start time instead of from Monday 00:00:

```python
WEEK = 10080
def rotate(t, earliest):
    # minutes after `earliest`, 0 .. WEEK - 1
    return (t - earliest) % WEEK
```

Convert every interval's start with `rotate`, keep its length, split only at the new end of
the line, then merge, subtract and filter as before. A stretch that crosses Monday 00:00 is now
continuous. Add `earliest` back (mod 10080) when printing, and say in the output whether a
window runs into next week.
""",
    """
"The next k windows" really means looking forward in time from `utc_now + lead_time`, and the
week repeats. Ask first: should a window earlier in the week count as next week's occurrence,
and how should a window that ends after Sunday 23:59 be printed?

If it should wrap:

- Take `earliest % 10080` as the starting point, and search one full week from there:
  `[earliest, earliest + 10080)`.
- The rotation from the previous answer does exactly this: everything before `earliest` in
  this week moves to the end of the search, as next week's occurrence.
- Print in agreed coordinates: either minutes from this week's Monday (values can pass
  10080), or minutes modulo 10080 plus a "next week" flag.

The version in this problem doesn't wrap: it searches only the rest of this week.
""",
    """
With daylight saving, a zone's UTC offset changes during the year: New York is UTC−5 in winter
and UTC−4 in summer. "Monday 09:00 local" lands on a different UTC minute depending on the
date, so one fixed offset per interval is wrong for part of the year. Some local times don't
exist (the skipped hour in spring) and some happen twice (the repeated hour in autumn).

Fix: store **IANA zone names** (`America/New_York`), not offsets. For the week you're
scheduling, turn each local interval into concrete dates and convert each with the rules for
that date:

```python
from datetime import datetime
from zoneinfo import ZoneInfo
ny = ZoneInfo("America/New_York")
local = datetime(2026, 3, 9, 9, 0, tzinfo=ny)
# the offset is picked for that date
utc = local.astimezone(ZoneInfo("UTC"))
```
""",
    """
The windows change rarely; the questions are constant. So compute once, answer from a sorted
list:

- **Precompute** each service's deployable intervals for the week (this problem's
  `deployable`), including organization-wide freezes, and store them sorted by start.
- **Answer** "can I deploy now, and when next?" with a binary search on the starts:

```python
import bisect
def next_window(starts, ends, t):
    i = bisect.bisect_right(starts, t) - 1
    if i >= 0 and t < ends[i]:
        return t, ends[i]  # open now
    if i + 1 < len(starts):
        return starts[i + 1], ends[i + 1]
    return None            # nothing this week
```

- **Recompute** only when a window or freeze changes, and push the new list to every server
  that caches it. An emergency freeze must reach all of them quickly, so the cache should
  be invalidated by an event, not just expire on a timer.
""",
]

DISCUSSION_ANSWERS["stripe-split-tender"] = [
    f"""
Python compares strings by code point, and every uppercase letter comes before every
lowercase one (`"R"` is 82, `"g"` is 103):

```python
ids = ["gc_2", "REFUND_chg_1", "Gc_1"]
sorted(ids)
# ['Gc_1', 'REFUND_chg_1', 'gc_2']
sorted(ids, key=str.lower)
# ['Gc_1', 'gc_2', 'REFUND_chg_1']
```

In the OA, use the plain sort: the hidden tests compare exact strings, and the plain order is
what the reference produces. In production, IDs are case-sensitive identifiers (Stripe ids
are), so compare them exactly. For **display** to people, a case-insensitive order
(`key=str.casefold`) reads better. Either way, the order must be deterministic.
""",
    """
Store credit first suits a merchant who wants to keep the money in their business (gift-card
style returns), avoid card refund costs, or handle a closed or expired card. Card networks and
consumer rules often require refunds to go back to the original payment method, so this is a
policy question, not just code.

Make it configurable with a strategy per merchant:

```python
class RefundPolicy(Enum):
    CARD_FIRST = "card_first"
    STORE_CREDIT_FIRST = "store_credit_first"
    # split by how the charge was paid
    PROPORTIONAL = "proportional"
```

`refund()` asks the policy for the order of destinations and walks it, capping each at what
that tender paid. The tests then cover each policy separately.
""",
    f"""
`0.05` and `1.15` have no exact binary representation, so products land just below or above
the true value, and `int()` truncates:

```python
1.15 * 100          # 114.99999999999999
int(100 * 1.15)     # 114: one cent short
10000 * 1.05        # 10500.0 here, by luck
```

Safer options:

- `Fraction("0.05")`: exact rational arithmetic; `int(10000 * (1 + Fraction("0.05")))` is
  exactly 10500.
- `Decimal("0.05")`: exact decimal arithmetic with an explicit rounding mode.
- **Basis points** as integers (5% = 500 bps):
  `portion * (10_000 + bps) // 10_000` uses only integers, and you choose the rounding.
""",
    f"""
Keep each customer's cards in a **min-heap** keyed by `(valid_before, card_id)`, which is
exactly the order they're used in:

- A charge pops expired cards from the top (`now >= valid_before`) and drops them, then drains
  from the top, popping each card whose balance reaches 0. A card that's only partly used
  stays on top for the next charge.
- Adding a card is one `heappush`: O(log c).
- A charge costs O(k log c) for the k cards it touches, not O(c log c) to re-sort all c.

Expired cards deeper in the heap are removed lazily when they reach the top, so no full scan is
needed. For the sorted-by-id output, sort only the k cards actually debited. At very large
scale, shard customers across machines; a customer's cards stay together.
""",
]

DISCUSSION_ANSWERS["stripe-ledger"] = [
    f"""
Skip holidays as well as weekends:

```python
def next_business_day(day, holidays):
    day += 1
    while is_weekend(day) or day in holidays:
        day += 1
    return day
```

The holiday list depends on the payment rail and country. US ACH and Fedwire follow the
Federal Reserve's holiday schedule; other countries and rails have their own. Store it as data
(a table per rail, versioned by year and loaded at start-up), not hard-coded dates. The
`holidays` package on PyPI is useful for prototypes, but production should use the operator's
published calendar.
""",
    f"""
With a heap, each fund is pushed once and popped once, so all `BALANCE` queries together cost
O(n log n). A scan rechecks every earlier fund on each query: O(n) per query, O(n²) overall.

The scan is fine when n is small (1,000 commands is about a million cheap checks), when queries
are rare, or as a brute-force checker in tests, which is how this problem's randomized test
uses it. The heap matters for long-running ledgers and streams with many queries.

A production ledger would store settled and pending entries in a database, with indexes on
`(account, settle_day)`.
""",
    f"""
Return an explicit rejection the caller can act on, not silence:

```json
{{"status": "rejected",
  "code": "ach_daily_limit_exceeded",
  "limit": 5000000, "remaining": 0,
  "resets_at": "day 2"}}
```

Use a 4xx status with a machine-readable code (as Stripe's API errors do) and log it for
support.

Retrying automatically the next day is a product decision, so don't do it silently: the
customer may no longer want the transfer, or may already have sent it another way, so a hidden
retry risks double funding. Offer it as an explicit option (a scheduled transfer), and make
every request carry an idempotency key so a client's own retry can't be counted twice.
""",
    f"""
The limit check is check-then-update: read the totals, compare, add. Two servers can both read
4.0M, both see room for 1.0M, and both add, ending at 6.0M. You need each account's updates
**serialized**:

- **Single writer per account:** route all requests for an account to one partition or
  worker, which processes them in order.
- **Database locking:** `SELECT ... FOR UPDATE` on the account's limit row inside a
  transaction.
- **Atomic conditional update:**
  `UPDATE limits SET used = used + :amt WHERE account = :a AND day = :d AND used + :amt <= 5000000`
  and check the row count.

For a deterministic order among same-timestamp requests, assign a sequence number at one
place (the partition or the database) and break ties by `(timestamp, sequence)`. Without a
central sequencer, Lamport timestamps with the server id as a tie-break still give every
server the same total order.
""",
]

# ---------------------------------------------------------------- Asynchronous Event Processing
EDITORIALS["stripe-async-events"] = [
    """
**What this part adds:** payments that are created, authorized and captured. Amounts add up
over several events, a repeated `event_id` is skipped, and the output is one row per payment
in the order the payments were created.

**How to spot it:** **a state machine per payment, plus deduplication by id.** Every later
part adds one rule to the same "process one event" step: ignore changes the current state
doesn't allow (part 2), a `refunded` state (part 3), blocked merchants (part 4). Write the
allowed changes as a table now, and parts 2 and 3 become one-line changes.

**Brute force:** there's no slow version to beat: a direct simulation is the answer. The
points are in the details: which rows count as repeats, and the exact output row.

**Idea:** a set of seen `event_id`s, and a dict from `payment_id` to a small record (merchant,
state, two amounts, last event time). A plain dict keeps insertion order, so listing its
values gives the payments in creation order.

**Walkthrough** the second example:

```text
evt_1 create p1 (m1)    p1 created
evt_2 create p2 (m2)    p2 created
evt_3 authorize p1 10   p1 authorized, 10
evt_4 authorize p1 10   p1 authorized, 20
evt_5 authorize p2 15   p2 authorized, 15
evt_6 capture p1 10     p1 partially_captured
                        20 / 10, at time 5
evt_6 (again)           already seen: skipped
evt_7 capture p2 15     p2 successful
                        15 / 15, at time 6
-> payment_1,merchant_1,partially_captured,20,10,5
   payment_2,merchant_2,successful,15,15,6
```

**Steps:**

1. Unpack each row into its seven fields.
2. If `event_id` is in `seen`, skip the row; otherwise add it.
3. `create`: store a new record with state `created`, both amounts 0 and
   `last_event_at = event_time`.
4. `authorize`: add the amount to `authorized`; state `authorized`.
5. `capture`: add the amount to `captured`; state `successful` if
   `captured == authorized`, else `partially_captured`.
6. Set `last_event_at` to this event's time, then output one row per record, in dict order.

**Complexity:** O(1) per event, O(n) in total; the `seen` set holds up to n ids.

**Pitfalls:**

- Sorting the output by `payment_id`: the order is creation order.
- Printing `-` for a missing value; the output never contains one.
- `int("-")` on a `create` row: convert `amount` only for `authorize` and `capture`.
- Deduplicating on the whole row instead of the `event_id`: a repeat can differ in its other
  fields.
""",
    """
**What this part adds:** events in any order. An event the current state doesn't allow is
ignored completely; its `event_id` still counts as used.

**Idea:** turn the table into data: `VALID[state]` is the set of events that state accepts,
with `None` for "the payment doesn't exist yet". Look up the state, check the table, and only
then change anything. An ignored event touches nothing, so `last_event_at` stays as it was.

**Walkthrough** the statement's example:

```text
evt_1 create p1          p1 created
evt_2 capture p2 20      p2 doesn't exist: ignored
evt_3 capture p1 10      created: ignored
evt_4 create p2          p2 created
evt_5 authorize p1 10    p1 authorized 10
evt_6 authorize p2 20    p2 authorized 20
evt_7 capture p1 10      p1 successful, time 6
evt_8 authorize p1 5     successful: ignored
evt_9 capture p2 10      p2 partially_captured
evt_10 capture p2 10     p2 successful, time 9
-> payment_1,...,successful,10,10,6
   payment_2,...,successful,20,20,9
```

The statement's own note names `evt_5` and `evt_6`, but by its table and its output the
ignored rows are `evt_2`, `evt_3` and `evt_8`: trust the table and the expected output.

**Steps:**

1. Mark the `event_id` as seen **before** checking validity (an invalid row still uses its
   id).
2. `payment = payments.get(payment_id)`; `state = payment.state if payment else None`.
3. If the event isn't in `VALID[state]`, return.
4. Otherwise apply it exactly as in part 1.

**Complexity:** O(1) per event.

**Pitfalls:**

- A second `create` for an existing payment overwriting it (and resetting its amounts): the
  table only allows `create` when the payment doesn't exist.
- `payments[payment_id]` on a payment that doesn't exist: a `KeyError` instead of an ignored
  row.
- Updating `last_event_at` before the validity check.
- Adding the id to `seen` only for valid events: a later row with the same id would then be
  processed.
""",
    """
**What this part adds:** refunds. A refund is valid only for a `successful` payment, which
becomes `refunded`; a `refunded` payment accepts nothing. Only the state and
`last_event_at` change.

**Idea:** two new rows in the table: `successful` accepts `refund`, and `refunded` accepts
nothing. A refund row has `-` in its `payment_event_type` field, so name its action from the
`event_type` instead, then reuse the same check.

**Walkthrough** the statement's example:

```text
after evt_1..evt_6:
  p1 successful 10/10, p2 successful 20/20
evt_7 refund p1          p1 refunded, time 6
evt_8 refund p2          p2 refunded, time 7
evt_9 refund p1          refunded: ignored
-> payment_1,merchant_1,refunded,10,10,6
   payment_2,merchant_2,refunded,20,20,7
```

**Steps:**

1. If `event_type == "refund"`, treat the action as `"refund"`.
2. Add `"successful": {"refund"}` and `"refunded": set()` to the table.
3. Applying a refund sets the state to `refunded` and `last_event_at` to the event's time.

**Complexity:** O(1) per event.

**Pitfalls:**

- Accepting a refund on a `partially_captured` payment.
- Zeroing the amounts on refund: they stay as they were.
- Dispatching on `payment_event_type` and getting `-` for refunds.
- Refunding twice: the second refund finds `refunded` and is ignored.
""",
    """
**What this part adds:** merchant risk updates. A score of 80 or more blocks the merchant for
the rest of the input; a blocked merchant's `authorize` events are ignored, while `create`,
`capture` and `refund` carry on.

**Idea:** a set of blocked merchants. A merchant update with a score `>= 80` adds to it and
nothing ever removes from it. One extra check sits after the table check: an `authorize`
for a payment whose merchant is blocked is ignored. Updates never touch any payment.

**Walkthrough** the statement's example:

```text
evt_1 create p1 (m1)        p1 created
evt_2 authorize p1 10       p1 authorized 10
evt_3 update m1, score 85   85 >= 80: m1 blocked
evt_4 create p2 (m1)        p2 created, time 3
evt_5 authorize p2 20       m1 blocked: ignored
evt_6 capture p1 10         p1 successful, time 5
evt_7 update m1, score 10   still blocked
-> payment_1,merchant_1,successful,10,10,5
   payment_2,merchant_1,created,0,0,3
```

**Steps:**

1. Seen-id check first, as for every event.
2. `merchant_update`: if `int(amount) >= 80`, add `merchant_id` to `blocked`; return.
3. After the table check, if the action is `authorize` and the payment's merchant (from its
   `create`) is in `blocked`, return.

**Complexity:** O(1) per event.

**Pitfalls:**

- `> 80` instead of `>= 80`: exactly 80 blocks.
- Unblocking on a later low score.
- Blocking `create`, `capture` or `refund`: only `authorize` is stopped.
- Updating payments' `last_event_at` (or state) when a merchant is blocked.
- Reading the merchant from the `authorize` row: it's `-` there; use the one stored at
  `create`.

**Follow-ups:** OA strategy: write the transition table and a single `process(line)` with
early returns in part 1; each later part is then a row in the table or one more early return,
and earlier tests keep passing. Production: deduplicate with a store that expires old ids,
park early events instead of dropping them, keep an audit log of every change, and partition
by payment id so each payment's events are handled in order.
""",
]

DISCUSSION_ANSWERS["stripe-async-events"] = [
    """
Keep ids only as long as a duplicate can realistically arrive, and make the check atomic:

- **A retention window.** Senders retry for a bounded time, so remember each id for longer
  than that (say a few days) and expire it afterwards: a TTL in Redis, or a database table
  of processed ids with a periodic cleanup. Stripe does the same with idempotency keys,
  which can be removed once they're at least 24 hours old.
- **Store the id with the change it caused**, in one transaction: a unique constraint on
  `event_id` makes the second insert fail, so a crash between "apply" and "mark as seen"
  can't apply an event twice.

```sql
INSERT INTO processed_events (event_id)
VALUES ('evt_6')
ON CONFLICT (event_id) DO NOTHING;
-- 0 rows inserted: a duplicate, skip it
```

Avoid a Bloom filter as the only check: a false positive would silently drop a real
payment event.
""",
    """
Dropping is wrong when the event is **early, not invalid**: a `capture` delivered before its
`authorize` because of retries or parallel delivery. Ignoring it loses real money movement,
and the payment ends up stuck as `authorized`. Stripe's own webhook docs say events aren't
guaranteed to arrive in the order they were generated.

Better options:

- **Park and replay:** keep events the state can't accept yet in a per-payment buffer, and
  retry them after each change to that payment. Give up (and alert) after a timeout.
- **Order by a sequence number** set by the producer, per payment, and process in that order.
- **Treat the event as a signal:** on any event, fetch the payment's current state from the
  source of truth instead of applying the event's delta.
- Still reject what is truly impossible (a refund of a payment that was never captured), and
  log it for investigation rather than dropping it silently.
""",
    """
Keep the rules as **data**, in one place, and the effects as small functions:

```python
TRANSITIONS = {
    ("created", "authorize"): authorize,
    ("authorized", "authorize"): authorize,
    ("authorized", "capture"): capture,
    ("partially_captured", "capture"): capture,
    ("successful", "refund"): refund,
    ("authorized", "cancel"): cancel,
}

handler = TRANSITIONS.get((state, action))
if handler is None:
    return  # not allowed: ignore it
handler(payment, event)
```

A new state is then a few new keys and one handler. Use an `Enum` for states so a typo fails
loudly, and generate tests from the table: every (state, event) pair not in it must be
ignored. Write a sequence of real events as a test for each path through the lifecycle.
""",
    """
**Partition by `payment_id`:** use it as the message key (for example in Kafka), so all of a
payment's events go to one partition, in order, and one worker owns each payment. Workers
need no locks, and deduplication can live per partition.

`merchant_update` crosses partitions: it must reach every worker that handles that merchant's
payments.

- **Broadcast it:** a separate, compacted topic of merchant risk that every worker reads into
  a local table of blocked merchants.
- **Or check a shared store** (a database or cache of blocked merchants) at authorize time.

Either way, an `authorize` can race a block that is in flight. Decide the rule explicitly:
by event time (compare against the block's timestamp) or by processing time ("blocked once
this worker has seen it"). For risk, err on the side of blocking, and accept that a few
authorizations near the cutoff may need review.
""",
]

# ---------------------------------------------------------------- Subscription and Usage-Based Billing
EDITORIALS["stripe-usage-billing"] = [
    """
**What this part adds:** subscriptions, summed per user, one row per user sorted by user ID.

**How to spot it:** **per-user money aggregation with exact fractions.** Later parts add
prorated plan changes (part 2), additions and flat usage (part 3), tiered usage (part 4), and
one combined invoice (part 5). Every part ends in the same place: one exact total per user,
floored once. Pick that representation now: an integer **multiplied by 30**.

**Brute force:** there's no slow version to beat; a direct sum is the answer. The traps are
output format and, from part 2, rounding.

**Idea:** a `defaultdict(int)` from user to total. Return `[user, str(total)]` for each user
in `sorted` order.

**Walkthrough** the statement's example:

```text
user_1: 1000 + 2500         = 3500
user_2: 500 + 3000 + 1500   = 5000
user_3: 2000                = 2000
sorted by user ID -> [["user_1","3500"],
                      ["user_2","5000"],
                      ["user_3","2000"]]
```

**Steps:**

1. Split each subscription into `user, sub, cost`; add `int(cost)` to `totals[user]`.
2. Return `[[user, str(totals[user])] for user in sorted(totals)]`.

**Complexity:** O(n + u log u) for n subscriptions and u users.

**Pitfalls:**

- Numbers as strings in the output: `"3500"`, not `3500`.
- Sorting numerically by the digits in the ID: the order is plain string order
  (`"user_10" < "user_2"`).
- Dropping a user whose subscriptions cost 0.
""",
    """
**What this part adds:** plan changes partway through the cycle, prorated by days active,
possibly chained (`sub_a` → `sub_a_plus` → `sub_a_pro`) and given in any order. Only each
user's final total is floored.

**Idea:** keep every user's total **multiplied by 30**, so each version adds the integer
`cost × days`. Sort the changes by day: a chain's days strictly increase, so its changes come
out in order. Track the active versions in a dict `sub → (user, cost, start_day)`. A change on
day `d` closes the old version with `cost × (d - start)` and opens the new one at `d`; at the
end, each still-active version adds `cost × (31 - start)`. Answer `total // 30`.

**Walkthrough** the statement's chained example, for user_1:

```text
active: sub_a 1000 from 1, sub_b 2500 from 1
day 11: sub_a -> sub_a_plus 1500
        sub_a adds 1000 × (11 - 1) = 10000
day 21: sub_a_plus -> sub_a_pro 3000
        sub_a_plus adds 1500 × 10 = 15000
end:    sub_a_pro adds 3000 × (31 - 21) = 30000
        sub_b adds 2500 × 30 = 75000
total × 30 = 130000 -> 130000 // 30 = 4333
```

**Steps:**

1. `active[sub] = (user, cost, 1)` for each initial subscription; register the user.
2. Parse the changes and sort them by `change_day`.
3. For each: pop the old version, add `old_cost × (day - start)`, then
   `active[new] = (user, cost, day)`.
4. For every version left: add `cost × (31 - start)`.
5. Output `total // 30` per user, sorted by user ID.

**Complexity:** O((n + c) log c + u log u) for n subscriptions and c changes.

**Pitfalls:**

- Rounding each segment (`333` + ...) or each subscription: floor only the user's total.
- Floats: `cost * (days / 30)` summed in floating point can land at `2046.9999999999998`
  and floor a cent short.
- Processing changes in input order: a chain listed backwards replaces an ID that doesn't
  exist yet.
- Off by one: replaced on day `t` means `t - start` days; active to the end means
  `31 - start`.
""",
    """
**What this part adds:** additions (`-` as the old ID), usage rows `user,product,quantity`,
and flat prices `product,unit_price`. Every user mentioned anywhere gets a row, even at 0.

**Idea:** an addition is a change with nothing to close: just open the new version. For
usage, sum quantities per `(user, product)` first, then charge `quantity × price`, multiplied
by 30 to match the subscription totals. Touch `totals[user]` for every user you see, so a
zero total still produces a row.

**Walkthrough** the statement's example:

```text
u1: s1 3000 × 30                 = 90000
    s_extra (added day 21) 900 × 10 = 9000
    api 10 + 5 = 15 units × 3 = 45 -> × 30 = 1350
    100350 // 30 = 3345
u2: storage 5 × 2 = 10            -> 10
u3: api 0 units                   -> 0
u4: s4 (added day 16) 600 × 15 / 30 -> 300
```

**Steps:**

1. In the change loop: if `old == "-"`, skip closing; always open `active[new]`.
2. `quantities[user, product] += int(quantity)` for every usage row; register the user.
3. `prices[product] = int(price)`; for each pair add `30 × quantity × price`.
4. Output as before.

**Complexity:** O(r) more for r usage and pricing rows.

**Pitfalls:**

- Forgetting users who appear only in `changes` or `usage`, or dropping zero totals.
- Charging usage per row before summing (harmless with one flat price, wrong once tiers
  arrive in part 4).
- Adding usage to the total before multiplying by 30: then `// 30` divides it too.
""",
    """
**What this part adds:** marginal tiers: `product,upper_bound,unit_price` rows (unordered,
one `INF` tier per product; a two-field row also means `INF`). Each unit pays its own tier's
price.

**Idea:** per product, sort its `(bound, price)` pairs with `INF` as `float("inf")`, so the
unlimited tier sorts last. Walk the ladder with `below` = units already priced: each tier
prices `min(quantity, bound) - below` units, until the quantity is used up.

**Walkthrough** the second example (`api`: 100 up to 2 units, then 40):

```text
ladder api: (2, 100), (inf, 40)
u1 api 3:  tier 1: min(3, 2) - 0 = 2 units × 100
           tier 2: 3 - 2 = 1 unit × 40   -> 240
           storage flat: 10 × 2 = 20      -> 260
u2 api 1:  tier 1: 1 unit × 100           -> 100
```

**Steps:**

1. Parse each pricing row: `product = fields[0]`, `price = int(fields[-1])`, bound `INF` if
   the row has two fields or says `INF`, else `int(fields[1])`.
2. Sort each product's ladder.
3. `charge = 0; below = 0`; for `(bound, price)`: stop if `quantity <= below`; add
   `(min(quantity, bound) - below) × price`; set `below = bound`.

**Complexity:** O(t log t) to sort t tiers, then O(t) per user-product pair.

**Pitfalls:**

- Pricing every unit at the highest tier reached (that's volume pricing, not marginal).
- Treating bounds as tier sizes rather than cumulative quantities.
- Charging each usage row separately, restarting the ladder each time.
- Sorting bounds as strings (`"10" < "4"`), or `"INF"` mixed with numbers.
""",
    """
**What this part adds:** nothing new to compute: the whole invoice at once. Subscriptions,
chains and additions in any order, flat and tiered usage, floored once per user, zero totals
kept, sorted by user ID.

**Idea:** the pieces from parts 2 to 4 already share one representation (a total × 30 per
user), so the invoice is their sum, floored with `// 30`. The work here is checking that the
pieces compose: one total per user, one floor.

**Walkthrough** the statement's example:

```text
a: s2 700 × 15 (days 1-15) + s3 1000 × 15 = 25500
   api 150 + 50 = 200: 100 × 2 + 100 × 1 = 300
   25500 + 300 × 30 = 34500 -> 1150
b: s1 1000 × 30 + s4 (day 30) 100 × 1 = 30100
   storage 0                 -> 30100 // 30 = 1003
c: s5 costs 0                -> 0
```

**Steps:**

1. Subscription totals × 30 (part 2, with additions).
2. Usage per user and product, charged on its ladder, × 30 (parts 3 and 4).
3. `[[user, str(total // 30)] for user in sorted(totals)]`.

**Complexity:** O(n log n) overall for n records.

**Pitfalls:**

- Flooring subscriptions and usage separately, then adding.
- Losing a user whose only record is a zero-cost addition or a zero-quantity usage row.
- Mixing scaled and unscaled amounts in one total.

**Follow-ups:** OA strategy: write `subscription_totals`, `usage_charge` and the final
assembly as separate functions from part 1, so each part changes one of them; keep every
amount an `int` scaled by 30 from the start. Production: per-second proration with exact
decimals, invoices that store the inputs they were computed from, and idempotent usage
events.
""",
]

DISCUSSION_ANSWERS["stripe-usage-billing"] = [
    """
`days / 30` has no exact binary value, so a sum of float segments can land just below a
whole number and `floor` loses a cent. This case comes from the tests:

```python
223 * (10 / 30) + 2690 * (22 / 30)
# 2046.9999999999998, but exactly 61410 / 30
# = 2047
```

Multiplying by 30 keeps every segment an integer (`cost × days`), and one `// 30` at the
end is the single floor the rules ask for.

With 28 to 31 days, the denominator changes per cycle. Either scale by that cycle's length
(`cost × days // days_in_cycle`, still one division at the end), or use `Fraction` and floor
once. Real billing systems often prorate by seconds, not days; the principle stays the same:
keep exact values until the final charge, and round once with a documented rule.
""",
    """
Validate each change against the subscription's history before accepting it, and never
silently guess:

- **Unknown old ID, or owned by another user:** reject it and send it to a review queue
  with the reason. Charging the wrong customer is worse than a delay.
- **A change before the version it replaces started:** usually a late or reordered event.
  Store every change with its effective date and recompute the versions from scratch when
  the invoice is built, so the order of arrival doesn't matter.
- **Duplicates:** give each change an idempotency key and ignore repeats.

Keep the versions as rows (`subscription_id, cost, start, end`). The invoice is then a pure
function of those rows, easy to test and to recompute when a correction arrives before the
period closes. After it closes, corrections become credit notes, not edits.
""",
    """
In **volume** pricing, the tier the total quantity falls in sets the price of **every**
unit. For a ladder of 100 up to 2 units, then 40, 3 units cost `3 × 40 = 120` instead of
`2 × 100 + 40 = 240`. Stripe calls these two modes graduated and volume tiers.

Keep one ladder per product and a mode flag:

```python
def charge(qty, ladder, mode):
    if mode == "volume":
        for bound, price in ladder:
            if qty <= bound:
                return qty * price
    total, below = 0, 0
    for bound, price in ladder:
        if qty <= below:
            break
        total += (min(qty, bound) - below) * price
        below = bound
    return total
```

The unlimited tier has bound `inf`, so the volume loop always returns. Test both modes on
quantities exactly at, just below and just above each bound: that's where they differ most.
""",
    """
**Aggregate on the way in:** keep one counter per `(customer, product, billing period)` and
add each event's quantity as it arrives. The invoice only needs those totals, not the rows.

- Give each event an id and deduplicate within a window, so retries don't double-count.
- Assign each event to a period by its own timestamp, not by its arrival time, and accept
  late events until the period closes (with a grace period).
- Keep the raw events in cheap storage for a while, for audits and disputes.

**Reproducible invoices:** when a period closes, store the exact inputs used (the quantities,
the price ladder version, the subscription versions) next to the invoice. Recomputing from
those must give the same total, and later price changes never alter a past invoice.
""",
]

EDITORIALS["stripe-payout-reserve"] = [
    """
**What this part adds:** read `volume rate_percent max_reserve` from one line and print
`min(volume * rate / 100, max_reserve)` with two decimal places.

**How to spot it:** **money arithmetic plus exact output format.** There is no algorithm to
find; the points are in parsing, using exact decimal arithmetic, and printing `750.00`
rather than `750.0` or `750`.

**Brute force:** this is already the direct formula. The only slow way to get it wrong is
trial and error on the output format, so print with an explicit format from the start.

**Idea:** parse the three tokens as `Decimal` (exact for inputs like `5.0` or `12345.67`),
apply the rate, cap with `min`, and round to cents once with `quantize`.

**Walkthrough** both examples:

```text
15000 5.0 1500   15000 * 5.0 / 100 = 750      min(750, 1500)  = 750     -> 750.00
35000 5 1500     35000 * 5   / 100 = 1750     min(1750, 1500) = 1500    -> 1500.00
```

**Steps:**

1. `volume, rate, cap = map(Decimal, sys.stdin.read().split())`.
2. `reserve = min(volume * rate / 100, cap)`.
3. `print(reserve.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))`.

**Complexity:** O(1).

**Pitfalls:**

- `print(round(x, 2))` prints `750.0`: format with two places (`f"{x:.2f}"` or `quantize`).
- `int()` on the inputs: rates and amounts can have decimals (`5.0`, `12345.67`).
- Dividing by 100 too early with floats and losing cents on large amounts; `Decimal` built
  from the strings is exact.
- Capping at `max_reserve` with `max` instead of `min`.
""",
    """
**What this part adds:** the volume and the policy become maps by source. Apply each source's
own rate and cap (or `default`'s), sum, and round the total once. The part 1 input must still
work.

**Idea:** read the policies into a dict `name -> (rate, cap)`; for each source, look up
`policies.get(name, policies["default"])`, compute the capped reserve, and add it up. Tell the
two inputs apart by the first line: three tokens is part 1, one token is part 2.

**Walkthrough** the statement's example plus a source without a policy:

```text
source          amount   policy          rate * amount   capped
subscriptions   10000    subscriptions   300             300   (cap 750)
charity          2000    charity           0               0   (cap 0)
total                                                    300  -> 300.00

with sales 30000 instead: default 5% = 1500, capped at 1000
```

**Steps:**

1. Split the non-blank lines into tokens; if the first has 3 tokens, run part 1 and stop.
2. `n = int(first)`; the next `n` lines are sources; then `m` and `m` policy lines.
3. `total = sum(min(amount * rate / 100, cap) for each source)` with `Decimal` values.
4. Print the total rounded to cents.

**Complexity:** O(n + m) time, O(m) space for the policy dict.

**Pitfalls:**

- Capping the **sum** instead of each source: subscriptions 30,000 and advertising 30,000 give
  750 + 1,200 = 1,950, not a single capped total.
- `policies[name]` raising `KeyError` for `sales`: fall back to `default`.
- Rounding each source and summing the rounded values: three sources of 0.3333 give 0.99, but
  the total is 1.00.
- Breaking part 1: the first line `15000 5.0 1500` is not a count.
- Reading `m` from a fixed line number when there are blank lines.

**Follow-ups:** Interview strategy: write `reserve(amount, rate, cap)` and `cents(x)` in
part 1, so part 2 is just parsing two maps and a sum, and part 1 keeps passing through the same
helpers. Re-run the part 1 examples after the change, before the interviewer asks.
Production: store money as integer minor units or `Decimal`, never floats; version the policy
table so a payout can be explained later; and record which policy (named or default) each
source used.
""",
]

DISCUSSION_ANSWERS["stripe-payout-reserve"] = [
    """
Binary floats can't represent most decimal fractions, so `0.1 + 0.2 == 0.30000000000000004`,
and errors grow with large amounts and long sums. Two safe choices in Python:

```python
from decimal import Decimal, ROUND_HALF_UP

rate = Decimal("2.5")                    # from the string, never Decimal(2.5) via a float
reserve = Decimal("12345.67") * rate / 100
print(reserve.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))   # 308.64

cents = 1234567                          # or integer minor units throughout
```

Integer cents are fastest and exact for sums; `Decimal` is easier when rates have decimals.
Either way, round once, at the point the amount becomes real money (the payout line).
""",
    """
It's a business and regulatory decision, not a coding one, so ask. Common choices: **half up**
(0.005 becomes 0.01, what most people expect on invoices) and **half even**, also called
banker's rounding (0.005 becomes 0.00 and 0.015 becomes 0.02, which removes the upward bias over
many transactions). Python's built-in `round` on floats is half even **and** works on the
binary value, so `round(2.675, 2)` gives `2.67`. With `Decimal`, the mode is explicit:
`quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)` or `ROUND_HALF_EVEN`. For a reserve,
rounding in the merchant's favour (down) is another defensible policy. Whatever is chosen, put
it in one helper and test the exact half-cent case.
""",
    """
Keep a ledger of holds instead of one number. Each day creates a hold with its release date;
the reserve balance is the sum of holds not yet released.

```python
from collections import deque

class RollingReserve:
    def __init__(self, hold_days):
        self.hold_days = hold_days
        self.holds = deque()                 # (release_day, amount), in day order
        self.balance = 0

    def add_day(self, day, amount):
        self.holds.append((day + self.hold_days, amount))
        self.balance += amount

    def release_until(self, day):
        released = 0
        while self.holds and self.holds[0][0] <= day:
            released += self.holds.popleft()[1]
        self.balance -= released
        return released                      # paid out to the merchant today
```

A cap then applies to the balance (hold only `min(amount, cap - balance)`). Store holds in a
table keyed by merchant and release date, so a daily job can release them and every payout
can be traced to the holds it includes.
""",
]
