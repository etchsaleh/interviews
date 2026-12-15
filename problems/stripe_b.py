"""Stripe phone-screen and onsite coding questions: live rounds with an interviewer.

Unlike the OA, parts are revealed one at a time and there is no test runner: you call your own
function on examples. Each problem is plain functions built up over 3 to 5 parts.
"""
import textwrap

from problems.multipart import T

CATEGORY = "Stripe"

# ============================================================ email subscription scheduler
EMAIL_SOLUTION = '''def send_subscription_emails(users: list[str], schedule: list[str], changes: list[str]) -> list[str]:
    rules = []                                    # (key, title), in schedule order
    for entry in schedule:
        key, title = entry.split(",", 1)          # a title may contain commas
        rules.append((key.strip(), title.strip()))

    order, plan, begin, expiry = {}, {}, {}, {}
    for i, record in enumerate(users):
        name, user_plan, begin_day, duration = (field.strip() for field in record.split(","))
        order[name], plan[name] = i, user_plan
        begin[name] = int(begin_day)
        expiry[name] = begin[name] + int(duration)

    by_user = {name: [] for name in order}        # each user's changes, by day then input order
    for seq, record in enumerate(changes):
        name, day, kind, value = (field.strip() for field in record.split(","))
        by_user[name].append((int(day), seq, kind, value))

    def due(name: str, key: str) -> int:
        if key == "start":
            return begin[name]
        if key == "end":
            return expiry[name]
        return expiry[name] + int(key)            # a negative offset: days before expiry

    def line(day: int, title: str, name: str) -> str:
        return f"{day}: [{title}] Subscription for {name} ({plan[name]})"

    events = []                                   # (day, phase, tie, text); phase 0 = changes first
    for name in order:
        lo = begin[name]                          # the current state's emails fire on days in [lo, hi)
        for day, seq, kind, value in sorted(by_user[name]) + [(None, None, None, None)]:
            hi = float("inf") if day is None else day
            for r, (key, title) in enumerate(rules):
                d = due(name, key)
                if lo <= d < hi:
                    events.append((d, 1, (order[name], r), line(d, title, name)))
            if day is None:
                break
            if kind == "plan":
                plan[name] = value
                events.append((day, 0, (seq,), line(day, "Changed", name)))
            else:                                 # "extension": a renewal
                expiry[name] += int(value)
                events.append((day, 0, (seq,), line(day, "Renewed", name)))
            lo = day                              # from here on, the new state decides
    events.sort(key=lambda e: e[:3])
    return [text for *_, text in events]
'''

EMAIL_BRUTE = '''
def _brute(users, schedule, changes):
    """Day by day: apply that day's changes, then send every email due today."""
    rules = [tuple(x.strip() for x in e.split(",", 1)) for e in schedule]
    state = []
    for u in users:
        n, p, b, d = [x.strip() for x in u.split(",")]
        state.append({"n": n, "p": p, "b": int(b), "e": int(b) + int(d)})
    by_name = {s["n"]: s for s in state}
    recs = [[x.strip() for x in c.split(",")] for c in changes]
    last = max(s["e"] for s in state) + sum(int(c[3]) for c in recs if c[2] == "extension") + 1
    out = []
    for day in range(last + 1):
        for n, d, kind, v in recs:
            if int(d) == day:
                s = by_name[n]
                if kind == "plan":
                    s["p"] = v
                    out.append(f"{day}: [Changed] Subscription for {n} ({s['p']})")
                else:
                    s["e"] += int(v)
                    out.append(f"{day}: [Renewed] Subscription for {n} ({s['p']})")
        for s in state:
            for key, title in rules:
                when = s["b"] if key == "start" else s["e"] if key == "end" else s["e"] + int(key)
                if when == day and day >= s["b"]:
                    out.append(f"{day}: [{title}] Subscription for {s['n']} ({s['p']})")
    return out
'''

EMAIL_GEN = '''
import random

def _case(rng, with_changes):
    n = rng.randint(1, 4)
    users, spans = [], {}
    for i in range(n):
        b, d = rng.randint(0, 12), rng.randint(1, 20)
        users.append(f"u{i},p{rng.randint(0, 2)},{b},{d}")
        spans[f"u{i}"] = (b, b + d)
    keys = rng.sample(["start", "end", "-1", "-2", "-3", "-7", "-15"], rng.randint(1, 5))
    schedule = [f"{k},T{k}" for k in keys]
    changes = []
    for _ in range(rng.randint(0, 4) if with_changes else 0):
        name = f"u{rng.randrange(n)}"
        b, e = spans[name]
        if e - b < 2:
            continue
        day = rng.randint(b + 1, e - 1)
        if with_changes == "plan" or (with_changes == "both" and rng.random() < 0.5):
            changes.append(f"{name},{day},plan,q{rng.randint(0, 3)}")
        else:
            changes.append(f"{name},{day},extension,{rng.randint(1, 10)}")
    return users, schedule, changes
'''

U = '["A,X,0,30", "B,Y,1,15"]'
S = '["start,Welcome", "-15,Upcoming expiration", "end,Expired"]'

EMAIL = {
    "id": "stripe-email-scheduler",
    "title": "Email Subscription Scheduler",
    "difficulty": "Medium",
    "category": CATEGORY,
    "stage": "Phone screen / onsite",
    "tags": ["simulation", "scheduling", "sorting", "parsing"],
    "entry": "send_subscription_emails",
    "mode": "script",
    "target_minutes": 45,
    "timeout": 30,
    "description": """
*A Stripe phone-screen and onsite question, reported many times in 2025–26. The interviewer
reveals one part at a time; reaching part 3 is a strong signal, and several candidates got an
offer after finishing two parts.*

You send lifecycle emails to subscribers. Produce the full email timeline.

```python
def send_subscription_emails(users: list[str], schedule: list[str], changes: list[str]) -> list[str]: ...
```

- Each user is `"name,plan,begin_day,duration"`. The subscription **expires** on
  `begin_day + duration`.
- Each schedule entry is `"key,title"` (the title may contain commas). The key says when the
  email goes out:
  - `start`: on `begin_day`;
  - `end`: on the expiry day;
  - a negative integer such as `-15`: that many days **before** the expiry day.

  Treat the schedule as data: any negative offset can appear, not just `-15`.
- An email that would fall **before** the user's `begin_day` (a short subscription with a long
  reminder) is not sent.

Return one line per email, `"day: [title] Subscription for name (plan)"`, ordered by day.
Emails on the same day keep the order of `users`, then the order of `schedule`.

**Part 1: the scheduled emails** (`changes` is empty).

```python
send_subscription_emails(["A,X,0,30", "B,Y,1,15"],
                         ["start,Welcome", "-15,Upcoming expiration", "end,Expired"], [])
# ["0: [Welcome] Subscription for A (X)",
#  "1: [Welcome] Subscription for B (Y)",
#  "1: [Upcoming expiration] Subscription for B (Y)",
#  "15: [Upcoming expiration] Subscription for A (X)",
#  "16: [Expired] Subscription for B (Y)",
#  "30: [Expired] Subscription for A (X)"]
```

B starts on day 1 and expires on day 16, so its 15-day reminder is also on day 1, after the
welcome email (schedule order).
""",
    "parts": [
        {
            "title": "Scheduled emails",
            "description": """
Up to 100 users, days up to about 2 × 10^6.
""",
        },
        {
            "title": "Plan changes",
            "description": """
`changes` now holds plan changes, `"name,change_day,plan,new_plan"`. On `change_day`, send a
`Changed` email that shows the **new** plan, and use the new plan for every later email of
that user. The expiry day doesn't change.

A change day is always strictly after the user's `begin_day` and before their expiry. On a day
with changes, **the changes come first** (in the order of `changes`), then that day's
scheduled emails, which already use the new plan.

```python
send_subscription_emails(["A,X,0,30", "B,Y,1,15"],
                         ["start,Welcome", "-15,Upcoming expiration", "end,Expired"],
                         ["A,5,plan,Y"])
# ["0: [Welcome] Subscription for A (X)",
#  "1: [Welcome] Subscription for B (Y)",
#  "1: [Upcoming expiration] Subscription for B (Y)",
#  "5: [Changed] Subscription for A (Y)",
#  "15: [Upcoming expiration] Subscription for A (Y)",
#  "16: [Expired] Subscription for B (Y)",
#  "30: [Expired] Subscription for A (Y)"]
```
""",
        },
        {
            "title": "Renewals",
            "description": """
`changes` can also hold renewals, `"name,change_day,extension,days"`. On `change_day`, send a
`Renewed` email (current plan) and **add `days` to the user's current expiry**. The emails
already sent stay sent; the expiry-based emails that hadn't gone out yet are now computed from
the new expiry, so a user can get `Upcoming expiration` twice.

A user can have several changes of either kind; each is strictly between `begin_day` and the
expiry at that moment. The rule from part 2 still holds: a day's changes come first, so an
email that was due on the renewal day under the old expiry is not sent.

```python
send_subscription_emails(["A,X,0,30", "B,Y,1,15"],
                         ["start,Welcome", "-15,Upcoming expiration", "end,Expired"],
                         ["B,3,extension,15", "A,5,plan,Y"])
# ["0: [Welcome] Subscription for A (X)",
#  "1: [Welcome] Subscription for B (Y)",
#  "1: [Upcoming expiration] Subscription for B (Y)",
#  "3: [Renewed] Subscription for B (Y)",
#  "5: [Changed] Subscription for A (Y)",
#  "15: [Upcoming expiration] Subscription for A (Y)",
#  "16: [Upcoming expiration] Subscription for B (Y)",
#  "30: [Expired] Subscription for A (Y)",
#  "31: [Expired] Subscription for B (Y)"]
```

B expired on day 16; the renewal on day 3 moves it to 31, so the reminder is sent again on
day 16 (31 − 15) and `Expired` moves from day 16 to day 31.
""",
        },
    ],
    "discussion": [
        "How would you test this in the round, with no test runner? Which edge cases would you list?",
        "Millions of subscribers and the emails must go out on the right day. How would a real system schedule them, and what happens when a renewal arrives after the old reminder was queued?",
        "Before coding, which clarifying questions would you ask?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `key, title = entry.split(",", 1)` splits on the **first** comma only, so a title may contain
  commas. `name, plan, b, d = record.split(",")` unpacks like a destructuring assignment.
- `key.lstrip("-").isdigit()` or `try: int(key)` tells an offset from `"start"` / `"end"`.
- `sorted` and `list.sort` are **stable** (like `Collections.sort`): sort by day only and equal
  days keep the order you added them in. Or sort by a tuple `(day, phase, user_index, rule_index)`.
- `defaultdict(list)` groups each user's changes: `changes_of[name].append((day, kind, value))`.
""",
    "starter": '''def send_subscription_emails(users: list[str], schedule: list[str], changes: list[str]) -> list[str]:
    pass
''',
    "solution": EMAIL_SOLUTION,
    "tests": [
        T(1, f"result = send_subscription_emails({U}, {S}, [])", [
            "0: [Welcome] Subscription for A (X)", "1: [Welcome] Subscription for B (Y)",
            "1: [Upcoming expiration] Subscription for B (Y)", "15: [Upcoming expiration] Subscription for A (X)",
            "16: [Expired] Subscription for B (Y)", "30: [Expired] Subscription for A (X)"],
          label="example from the statement"),
        T(1, """
            result = send_subscription_emails(["B,Y,3,10", "A,X,3,10"], ["end,Bye", "start,Hi"], [])
        """, ["3: [Hi] Subscription for B (Y)", "3: [Hi] Subscription for A (X)",
              "13: [Bye] Subscription for B (Y)", "13: [Bye] Subscription for A (X)"],
          label="same day: users in input order, not alphabetical"),
        T(1, """
            result = send_subscription_emails(["S,basic,5,10", "L,pro,0,40"],
                                              ["start,Welcome", "-15,Reminder", "-3,Last call", "end,Expired"], [])
        """, ["0: [Welcome] Subscription for L (pro)", "5: [Welcome] Subscription for S (basic)",
              "12: [Last call] Subscription for S (basic)", "15: [Expired] Subscription for S (basic)",
              "25: [Reminder] Subscription for L (pro)", "37: [Last call] Subscription for L (pro)",
              "40: [Expired] Subscription for L (pro)"],
          label="any offset; a reminder before begin_day (S: day 0 < 5) isn't sent"),
        T(1, """
            result = send_subscription_emails(["A,X,2,3"], ["-3,Starts and ends soon", "start,Welcome, friend"], [])
        """, ["2: [Starts and ends soon] Subscription for A (X)", "2: [Welcome, friend] Subscription for A (X)"],
          label="a reminder on begin_day keeps schedule order; a title with a comma"),
        T(1, """
            users = [f"u{i:03d},p{i % 3},{i * 9973 % 1000000},{15 + i * 7919 % 1000000}" for i in range(100)]
            out = send_subscription_emails(users, ["start,Welcome", "-15,Upcoming expiration", "-1,Tomorrow", "end,Expired"], [])
            days = [int(line.split(":")[0]) for line in out]
            result = [len(out), days == sorted(days), out[0], out[-1]]
        """, [400, True, "0: [Welcome] Subscription for u000 (p0)", "1771323: [Expired] Subscription for u099 (p0)"],
          label="100 users, days up to about 2 million: don't loop over days"),
        T(2, f'result = send_subscription_emails({U}, {S}, ["A,5,plan,Y"])', [
            "0: [Welcome] Subscription for A (X)", "1: [Welcome] Subscription for B (Y)",
            "1: [Upcoming expiration] Subscription for B (Y)", "5: [Changed] Subscription for A (Y)",
            "15: [Upcoming expiration] Subscription for A (Y)", "16: [Expired] Subscription for B (Y)",
            "30: [Expired] Subscription for A (Y)"],
          label="example from the statement"),
        T(2, f'result = send_subscription_emails({U}, {S}, ["A,15,plan,Gold"])', [
            "0: [Welcome] Subscription for A (X)", "1: [Welcome] Subscription for B (Y)",
            "1: [Upcoming expiration] Subscription for B (Y)", "15: [Changed] Subscription for A (Gold)",
            "15: [Upcoming expiration] Subscription for A (Gold)", "16: [Expired] Subscription for B (Y)",
            "30: [Expired] Subscription for A (Gold)"],
          label="a change on a reminder's day comes first; the reminder uses the new plan"),
        T(2, """
            result = send_subscription_emails(["A,X,0,10", "B,Y,0,10"], ["start,Hi", "end,Bye"],
                                              ["B,4,plan,Z", "A,4,plan,W", "A,6,plan,V"])
        """, ["0: [Hi] Subscription for A (X)", "0: [Hi] Subscription for B (Y)",
              "4: [Changed] Subscription for B (Z)", "4: [Changed] Subscription for A (W)",
              "6: [Changed] Subscription for A (V)", "10: [Bye] Subscription for A (V)",
              "10: [Bye] Subscription for B (Z)"],
          label="same-day changes in input order; two changes for one user"),
        T(2, """
            result = send_subscription_emails(["A,X,0,20", "B,Y,3,20"], ["start,Hi", "-17,Early"], ["A,3,plan,Q"])
        """, ["0: [Hi] Subscription for A (X)", "3: [Changed] Subscription for A (Q)",
              "3: [Early] Subscription for A (Q)", "3: [Hi] Subscription for B (Y)",
              "6: [Early] Subscription for B (Y)"],
          label="a day's changes come before every user's scheduled emails"),
        T(2, EMAIL_BRUTE + EMAIL_GEN + textwrap.dedent("""
            rng = random.Random(5)
            result = all(send_subscription_emails(*c) == _brute(*c) for c in (_case(rng, "plan") for _ in range(400)))
        """), True, label="randomized against a day-by-day simulation"),
        T(3, f'result = send_subscription_emails({U}, {S}, ["B,3,extension,15", "A,5,plan,Y"])', [
            "0: [Welcome] Subscription for A (X)", "1: [Welcome] Subscription for B (Y)",
            "1: [Upcoming expiration] Subscription for B (Y)", "3: [Renewed] Subscription for B (Y)",
            "5: [Changed] Subscription for A (Y)", "15: [Upcoming expiration] Subscription for A (Y)",
            "16: [Upcoming expiration] Subscription for B (Y)", "30: [Expired] Subscription for A (Y)",
            "31: [Expired] Subscription for B (Y)"],
          label="example from the statement"),
        T(3, """
            result = send_subscription_emails(["A,X,0,30"], ["-15,Reminder", "end,Expired"], ["A,15,extension,10"])
        """, ["15: [Renewed] Subscription for A (X)", "25: [Reminder] Subscription for A (X)",
              "40: [Expired] Subscription for A (X)"],
          label="renewed on the old reminder's day: that reminder is never sent"),
        T(3, """
            result = send_subscription_emails(["A,X,0,20"], ["-5,Soon", "end,Expired"],
                                              ["A,8,extension,5", "A,12,plan,Pro", "A,22,extension,3"])
        """, ["8: [Renewed] Subscription for A (X)", "12: [Changed] Subscription for A (Pro)",
              "20: [Soon] Subscription for A (Pro)", "22: [Renewed] Subscription for A (Pro)",
              "23: [Soon] Subscription for A (Pro)", "28: [Expired] Subscription for A (Pro)"],
          label="two renewals add to the current expiry; a plan change in between"),
        T(3, """
            result = send_subscription_emails(["A,X,0,10"], ["end,Expired"], ["A,4,plan,Gold", "A,4,extension,5"])
        """, ["4: [Changed] Subscription for A (Gold)", "4: [Renewed] Subscription for A (Gold)",
              "15: [Expired] Subscription for A (Gold)"],
          label="a change and a renewal on the same day, in input order"),
        T(3, EMAIL_BRUTE + EMAIL_GEN + textwrap.dedent("""
            rng = random.Random(11)
            result = all(send_subscription_emails(*c) == _brute(*c) for c in (_case(rng, "both") for _ in range(600)))
        """), True, label="randomized against a day-by-day simulation"),
    ],
}


# ============================================================ invoice / payment reconciliation
RECON_SOLUTION = '''MARKERS = ("paying for:", "paying off:")


def reconcile_payment(payment: str, invoices: list[str], forgiveness: int = 0) -> str:
    parts = payment.split(", ")
    payment_id, amount = parts[0].strip(), int(parts[1])
    memo = ", ".join(parts[2:])                   # put a memo with ", " back together

    found = [(memo.lower().find(m), m) for m in MARKERS]
    found = [(at, m) for at, m in found if at >= 0]
    wanted = None
    if found:
        at, marker = min(found)                   # the first marker in the memo
        wanted = memo[at + len(marker):].strip()  # sliced from the original: keeps the id's case

    rows = []                                     # (due, position, id, amount): min() = earliest due
    for position, invoice in enumerate(invoices):
        invoice_id, due, invoice_amount = (field.strip() for field in invoice.split(","))
        rows.append((due, position, invoice_id, int(invoice_amount)))

    tiers = [
        lambda r: r[2] == wanted,                                      # 1. the id in the memo
        lambda r: r[3] == amount,                                      # 2. the exact amount
        lambda r: forgiveness > 0 and 0 < abs(r[3] - amount) <= forgiveness,  # 3. close enough
    ]
    for matches in tiers:
        candidates = [r for r in rows if matches(r)]
        if candidates:
            due, _, invoice_id, _ = min(candidates)
            return f"Payment {payment_id} paid {amount} for invoice {invoice_id} due on {due}"
    return f"Payment {payment_id} could not be matched to any invoice"
'''

RECON_BRUTE = '''
def _brute(payment, invoices, forgiveness):
    pid, amt, *rest = payment.split(", ")
    amt, memo = int(amt), ", ".join(rest)
    low = memo.lower()
    cut = [low.index(m) + len(m) for m in ("paying for:", "paying off:") if m in low]
    first = min((low.index(m), m) for m in ("paying for:", "paying off:") if m in low) if cut else None
    want = memo[first[0] + len(first[1]):].strip() if first else None
    invs = [[x.strip() for x in i.split(",")] for i in invoices]
    def pick(ok):
        best = None
        for i, (iid, due, a) in enumerate(invs):
            if ok(iid, int(a)) and (best is None or due < best[1]):
                best = (iid, due)
        return best
    for ok in (lambda iid, a: iid == want,
               lambda iid, a: a == amt,
               lambda iid, a: a != amt and amt - forgiveness <= a <= amt + forgiveness):
        hit = pick(ok)
        if hit:
            return f"Payment {pid} paid {amt} for invoice {hit[0]} due on {hit[1]}"
    return f"Payment {pid} could not be matched to any invoice"

import random

def _case(rng, part):
    n = rng.randint(0, 6)
    invoices = [f"INV-{rng.randint(1, 8)}, 2026-0{rng.randint(1, 9)}-{rng.randint(10, 28)}, {rng.randint(95, 105)}"
                for _ in range(n)]
    memo = rng.choice(["rent", "Paying for: INV-3", "paying off: INV-{}".format(rng.randint(1, 9)),
                       "thanks, PAYING FOR: INV-2", "q1, paying off:   INV-5  ", "paying for INV-1"])
    forgiveness = rng.randint(0, 4) if part == 3 else 0
    return f"pay_{rng.randint(1, 99)}, {rng.randint(95, 105)}, {memo}", invoices, forgiveness
'''

RECON = {
    "id": "stripe-invoice-reconciliation",
    "title": "Invoice / Payment Reconciliation",
    "difficulty": "Medium",
    "category": CATEGORY,
    "stage": "Phone screen / onsite",
    "tags": ["parsing", "strings", "matching", "tie-breaks"],
    "entry": "reconcile_payment",
    "mode": "script",
    "target_minutes": 45,
    "timeout": 30,
    "description": """
*A Stripe phone-screen favourite in late 2026, also asked onsite. The interviewer reveals one
part at a time and keeps asking you to re-run the earlier examples: the new rules must not
break the old ones.*

One payment arrives with a list of open invoices. Decide which invoice it settles.

```python
def reconcile_payment(payment: str, invoices: list[str], forgiveness: int = 0) -> str: ...
```

- `payment` is `"payment-id, amount, memo"`. Split it on `", "` (comma and space): the first
  piece is the id, the second the amount (integer cents), and **everything after that, joined
  back with `", "`, is the memo**, which can contain commas. The memo may be missing (empty).
- Each invoice is `"invoice-id, due-date, amount"`: `due-date` is `YYYY-MM-DD`, `amount` is
  integer cents.

Return `"Payment {payment-id} paid {amount} for invoice {invoice-id} due on {due-date}"` for a
match, or `"Payment {payment-id} could not be matched to any invoice"`.

When several invoices match, take the **earliest due date**; if those are equal too, the one
listed first. `YYYY-MM-DD` dates compare correctly as plain strings.

**Part 1: match by the id in the memo.** The memo may contain the marker `paying for:` or
`paying off:`, in any letter case. The invoice id is the rest of the memo after the marker,
with surrounding whitespace removed, in its **original case** (ids are case-sensitive). If both
markers appear, use the one that comes first. The invoice with that id matches, whatever its
amount.

```python
reconcile_payment("pay_1, 100, paying for: INV-7",
                  ["INV-7, 2026-03-01, 250", "INV-3, 2026-02-01, 100"])
# "Payment pay_1 paid 100 for invoice INV-7 due on 2026-03-01"
```

The id wins even though INV-7 is for 250, not 100.
""",
    "parts": [
        {
            "title": "Match by the id in the memo",
            "description": """
Up to 100,000 invoices.
""",
        },
        {
            "title": "Fall back to the amount",
            "description": """
If no invoice matches by id (no marker, or an id that isn't in the list), match an invoice
whose amount **equals** the payment amount. The id still wins when it matches.

```python
reconcile_payment("pay_2, 100, March rent, thanks",
                  ["INV-9, 2026-04-01, 100", "INV-4, 2026-01-15, 100"])
# "Payment pay_2 paid 100 for invoice INV-4 due on 2026-01-15"
```

No marker, two invoices for exactly 100: the earlier due date wins. The memo
`"March rent, thanks"` is one field.
""",
        },
        {
            "title": "Forgiveness",
            "description": """
Banks take fees, so an amount can be slightly off. Add `forgiveness` (integer cents, `>= 0`).
Only if the id and the exact amount both find nothing, match an invoice whose amount is within
`forgiveness` of the payment, **both ends included**: `|invoice - payment| <= forgiveness`.
An exact match always beats a close one, even if the close one is due earlier. With
`forgiveness == 0` this tier finds nothing new.

```python
reconcile_payment("pay_3, 98, bank transfer",
                  ["INV-1, 2026-05-01, 100", "INV-2, 2026-06-01, 130"], 2)
# "Payment pay_3 paid 98 for invoice INV-1 due on 2026-05-01"

reconcile_payment("pay_4, 500, no matching invoice here",
                  ["INV-1, 2026-05-01, 100", "INV-2, 2026-06-01, 130"], 0)
# "Payment pay_4 could not be matched to any invoice"
```

100 is exactly 2 away from 98, so it counts.
""",
        },
    ],
    "discussion": [
        'The interviewer asks: "What if there is an exact match with forgiveness applied?" How do you prioritise, and how would you show it in a test?',
        "In production, one payment can settle several invoices, or a payment arrives twice. How would you extend the design?",
        "Which edge cases would you test before saying you're done?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `pid, amount, *rest = payment.split(", ")` then `", ".join(rest)`: star-unpacking puts the
  remaining pieces in a list (empty when there's no memo).
- `memo.lower().find("paying for:")` returns `-1` when absent (Java's `indexOf`); slice the
  **original** string at the same index to keep the id's case.
- `min(candidates)` on tuples `(due, position, invoice_id)` gives the earliest due date, then
  the first listed: no comparator needed.
- `abs(a - b) <= forgiveness` is the inclusive range check; `<` would miss the boundary.
""",
    "starter": '''def reconcile_payment(payment: str, invoices: list[str], forgiveness: int = 0) -> str:
    pass
''',
    "solution": RECON_SOLUTION,
    "tests": [
        T(1, """
            result = reconcile_payment("pay_1, 100, paying for: INV-7", ["INV-7, 2026-03-01, 250", "INV-3, 2026-02-01, 100"])
        """, "Payment pay_1 paid 100 for invoice INV-7 due on 2026-03-01", label="example from the statement"),
        T(1, """
            result = reconcile_payment("p9, 40, Q3 invoice, PAYING OFF:  inv-12 ", ["INV-12, 2026-01-01, 40", "inv-12, 2026-02-01, 99"])
        """, "Payment p9 paid 40 for invoice inv-12 due on 2026-02-01",
          label="marker in any case; id keeps its case; memo with a comma"),
        T(1, """
            result = reconcile_payment("p2, 100, thanks", ["INV-1, 2026-01-01, 250"])
        """, "Payment p2 could not be matched to any invoice", label="part 1: no marker, no match"),
        T(1, """
            result = reconcile_payment("p3, 5, paying off: B, paying for: A", ["A, 2026-01-01, 6", "B, 2026-01-02, 7"])
        """, "Payment p3 could not be matched to any invoice",
          label='the first marker wins: the id is "B, paying for: A"'),
        T(1, """
            result = reconcile_payment("p4, 7, Paying For: X-1", ["X-1, 2026-05-05, 1", "X-1, 2026-04-04, 2"])
        """, "Payment p4 paid 7 for invoice X-1 due on 2026-04-04", label="duplicate ids: earliest due date"),
        T(1, """
            invoices = [f"INV-{i}, 2026-{1 + i % 12:02d}-{1 + i % 28:02d}, {i % 1000}" for i in range(100_000)]
            result = reconcile_payment("big, 1, paying for: INV-99999", invoices)
        """, "Payment big paid 1 for invoice INV-99999 due on 2026-04-12", label="100,000 invoices", time_limit_ms=3000),
        T(2, """
            result = reconcile_payment("pay_2, 100, March rent, thanks", ["INV-9, 2026-04-01, 100", "INV-4, 2026-01-15, 100"])
        """, "Payment pay_2 paid 100 for invoice INV-4 due on 2026-01-15", label="example from the statement"),
        T(2, """
            result = reconcile_payment("p5, 300, paying for: NOPE", ["A, 2026-02-01, 300", "B, 2026-02-01, 300"])
        """, "Payment p5 paid 300 for invoice A due on 2026-02-01",
          label="an unknown id falls back to the amount; equal dates: first listed"),
        T(2, """
            result = reconcile_payment("p6, 100, paying for: B", ["A, 2026-01-01, 100", "B, 2026-12-01, 999"])
        """, "Payment p6 paid 100 for invoice B due on 2026-12-01", label="the id still beats an exact amount"),
        T(2, """
            result = reconcile_payment("p7, 250", ["A, 2026-03-01, 250"])
        """, "Payment p7 paid 250 for invoice A due on 2026-03-01", label="no memo at all"),
        T(2, """
            result = reconcile_payment("p8, 101, rent", ["A, 2026-03-01, 100"])
        """, "Payment p8 could not be matched to any invoice", label="part 2 has no tolerance"),
        T(2, RECON_BRUTE + textwrap.dedent("""
            rng = random.Random(3)
            result = all(reconcile_payment(*c) == _brute(*c) for c in (_case(rng, 2) for _ in range(500)))
        """), True, label="randomized against a straightforward rewrite"),
        T(3, """
            result = [reconcile_payment("pay_3, 98, bank transfer", ["INV-1, 2026-05-01, 100", "INV-2, 2026-06-01, 130"], 2),
                      reconcile_payment("pay_4, 500, no matching invoice here", ["INV-1, 2026-05-01, 100", "INV-2, 2026-06-01, 130"], 0)]
        """, ["Payment pay_3 paid 98 for invoice INV-1 due on 2026-05-01",
              "Payment pay_4 could not be matched to any invoice"], label="examples from the statement"),
        T(3, """
            result = reconcile_payment("p1, 100, fees", ["OLD, 2025-01-01, 99", "NEW, 2026-09-01, 100"], 5)
        """, "Payment p1 paid 100 for invoice NEW due on 2026-09-01", label="an exact match beats an older close one"),
        T(3, """
            result = [reconcile_payment("p2, 100, x", ["A, 2026-02-01, 103", "B, 2026-01-01, 97"], 3),
                      reconcile_payment("p2, 100, x", ["A, 2026-02-01, 104"], 3)]
        """, ["Payment p2 paid 100 for invoice B due on 2026-01-01",
              "Payment p2 could not be matched to any invoice"],
          label="over or under, boundary included, earliest due; 4 away is out"),
        T(3, """
            result = reconcile_payment("p3, 100, paying for: Z", ["Z, 2026-08-01, 1", "A, 2026-01-01, 100"], 50)
        """, "Payment p3 paid 100 for invoice Z due on 2026-08-01", label="the id beats everything"),
        T(3, RECON_BRUTE + textwrap.dedent("""
            rng = random.Random(9)
            result = all(reconcile_payment(*c) == _brute(*c) for c in (_case(rng, 3) for _ in range(800)))
        """), True, label="randomized against a straightforward rewrite"),
    ],
}

PROBLEMS = [EMAIL, RECON]


# ============================================================ editorials (Stripe template)
EDITORIALS = {}
DISCUSSION_ANSWERS = {}

EDITORIALS["stripe-email-scheduler"] = [
    """
**What this part adds:** turn every user and schedule entry into a dated email and print the
timeline in day order.

**How to spot it:** **generate events, then sort.** Each (user, schedule entry) pair gives
exactly one email with a computable day; nothing interacts. The work is parsing the three
kinds of key and getting the same-day order right.

**Brute force:** loop over every day from 0 to the last expiry and check every user and rule.
It's correct, but days go up to about 2 × 10^6 and there are 100 users: hundreds of millions
of checks. Compute each email's day instead.

**Idea:** for each user (in input order) and each rule (in schedule order), compute the day:
`begin` for `start`, `expiry` for `end`, `expiry + offset` for a number. Skip days before
`begin`. Then sort by day only: Python's sort is stable, so equal days keep user order, then
schedule order.

**Walkthrough** the statement's example, A = (X, 0..30), B = (Y, 1..16):

```text
user  rule   day
A     start   0
A     -15    15
A     end    30
B     start   1
B     -15     1    (16 - 15)
B     end    16

sorted by day: 0 A Welcome, 1 B Welcome, 1 B Upcoming, 15 A Upcoming, 16 B Expired, 30 A Expired
```

**Steps:**

1. Parse the schedule with `split(",", 1)` (titles may contain commas).
2. For each user: `expiry = begin + duration`; for each rule compute the day; keep it if
   `day >= begin`.
3. Append `(day, text)`; `sort(key=lambda e: e[0])`; return the texts.

**Complexity:** O(U·S log(U·S)) for U users and S rules.

**Pitfalls:**

- Hard-coding `-15`: any negative offset can appear. Parse the key.
- Sorting by the whole line: `"16: ..."` sorts before `"2: ..."` as text, and names would
  break same-day ties. Sort by the integer day only.
- Sending a reminder before `begin_day` for a short subscription.
- `expiry - offset` instead of `expiry + offset` (the offset is already negative).
""",
    """
**What this part adds:** plan changes: a `Changed` email on the change day, and every later
email of that user shows the new plan. On a change day the change comes first.

**Idea:** an email's plan depends on **when** it's sent, so process each user's timeline in
day order: sort the user's changes, and between two changes send the scheduled emails that
fall in that window with the current plan. Give every event a sort key
`(day, phase, tie)` with phase 0 for changes (tie = position in `changes`) and phase 1 for
scheduled emails (tie = (user index, rule index)).

**Walkthrough** the statement's example: A changes X → Y on day 5.

```text
A's windows        emails in the window              plan
[0, 5)             0 Welcome                          X
day 5: change      5 Changed (phase 0)                Y
[5, inf)           15 Upcoming, 30 Expired            Y
```

B has no changes: one window `[1, inf)` with plan Y. Sorting all events by
`(day, phase, tie)` gives the expected 7 lines.

**Steps:**

1. Group changes by user as `(day, seq, kind, value)` and sort each list.
2. For each user: `lo = begin`; for each change (and a final sentinel), emit the scheduled
   emails with `lo <= day < change_day`, then apply the change and emit `Changed`; `lo = change_day`.
3. Sort every event by `(day, phase, tie)`.

**Complexity:** O(U·S·(C + 1) + E log E) with C changes per user and E emails: tiny here.

**Pitfalls:**

- Labelling all of a user's emails with the final plan (part 1's emails before the change keep
  the old plan).
- A reminder on the change day showing the old plan: changes come first.
- The `Changed` email showing the old plan.
- Breaking same-day ties by name instead of input order.
""",
    """
**What this part adds:** renewals move the expiry, so expiry-based emails that haven't been
sent are recomputed and can repeat.

**Idea:** the window approach from part 2 already handles it. In each window the emails are
computed from the **current** expiry; a renewal just changes `expiry` before the next window.
An email due under the old expiry after the renewal day is never in any window, so it isn't
sent; an email due under the new expiry is sent in a later window. This is exactly
"delete the user's pending notifications and regenerate them from the new expiry".

**Walkthrough** the statement's example: B = (Y, 1..16) renews +15 on day 3.

```text
B's windows    expiry   emails in the window
[1, 3)         16       1 Welcome, 1 Upcoming (16-15); 16 Expired is not < 3
day 3          16->31   3 Renewed (phase 0)
[3, inf)       31       16 Upcoming (31-15), 31 Expired
```

Welcome (`start`, day 1) isn't in `[3, inf)`, so it isn't sent twice.

**Steps:** same loop as part 2; for `extension`, `expiry += days` and emit `Renewed` with the
current plan.

**Complexity:** O(U·S·(C + 1) + E log E).

**Pitfalls:**

- Adding the extension to the change day instead of the current expiry.
- Keeping the old `Expired` on day 16 (it must move to 31).
- Re-sending `Welcome` after a renewal (only expiry-based emails move).
- Sending a reminder that was due on the renewal day under the old expiry: the renewal comes
  first that day, so the old day no longer applies.

**Follow-ups:** a plan change or renewal after expiry (reactivation: is there a new
`Welcome`?); cancelling a subscription (drop pending emails); a real scheduler storing
`(send_at, user, email_type)` rows and recomputing a user's rows in one transaction on every
change; idempotency keys so a retried send isn't delivered twice.
""",
]

EDITORIALS["stripe-invoice-reconciliation"] = [
    """
**What this part adds:** parse the payment and invoices, find the invoice id after a marker
in the memo, and report the match.

**How to spot it:** **tiered matching with tie-breaks.** Each part adds a looser rule that only
runs if the stricter ones found nothing. Write each tier as a filter and pick the best
candidate with one `min` over a tuple key, so later parts are one more line.

**Brute force:** there is no slow version to beat here: one pass over the invoices per tier is
already linear. The risk is in parsing: splitting the payment on `","` breaks a memo that
contains commas.

**Idea:** split the payment on `", "`, re-join everything after the amount as the memo, look
for either marker in `memo.lower()`, and slice the id from the original memo at the same index
so its case survives. Then scan the invoices for that id.

**Walkthrough** the statement's example:

```text
payment  "pay_1, 100, paying for: INV-7"
parts    ["pay_1", "100", "paying for: INV-7"]   memo "paying for: INV-7"
marker   "paying for:" at 0  ->  id "INV-7"
INV-7    due 2026-03-01, amount 250              id matches: amount doesn't matter
->       "Payment pay_1 paid 100 for invoice INV-7 due on 2026-03-01"
```

**Steps:**

1. `pid, amount, *rest = payment.split(", ")`; `memo = ", ".join(rest)`.
2. Find each marker in `memo.lower()`; take the earliest; `wanted = memo[at + len(marker):].strip()`.
3. Parse invoices into `(due, position, id, amount)`; keep those with `id == wanted`;
   return `min(...)` formatted, or the "could not be matched" line.

**Complexity:** O(n) for n invoices.

**Pitfalls:**

- `payment.split(",")`: the memo `"Q3 invoice, paying off: X"` would be cut.
- Lower-casing the id: ids are case-sensitive; only the marker search ignores case.
- `"paying for:" in memo` without `.lower()`: misses `Paying For:`.
- Forgetting `.strip()` on the id (`"  INV-12 "`).
""",
    """
**What this part adds:** when the id finds nothing, match on the exact amount, earliest due
date first.

**Idea:** a second tier. Keep the tiers in order and return from the first one that has a
candidate. Because each row is `(due, position, id, amount)`, `min(candidates)` is the earliest
due date and, on equal dates, the first listed.

**Walkthrough** the statement's example:

```text
memo "March rent, thanks"   no marker -> tier 1 empty
tier 2: amount == 100       INV-9 (2026-04-01), INV-4 (2026-01-15)
min by due date             INV-4
->  "Payment pay_2 paid 100 for invoice INV-4 due on 2026-01-15"
```

**Steps:** `tiers = [by_id, by_amount]`; for each, `candidates = [r for r in rows if tier(r)]`;
return `min(candidates)` formatted if not empty.

**Complexity:** O(n).

**Pitfalls:**

- Checking the amount before the id (the id must win even when the amount also matches
  another invoice).
- Stopping at a marker whose id is unknown: fall through to the amount.
- Comparing amounts as strings (`"100" != "0100"`): convert to `int`.
""",
    """
**What this part adds:** a third, loosest tier: amounts within `forgiveness` cents, inclusive.

**Idea:** one more filter, `0 < abs(invoice - amount) <= forgiveness`, run only when the first
two tiers are empty. The `0 <` keeps exact amounts out (they belong to tier 2, which already
ran); with `forgiveness == 0` the tier is empty.

**Walkthrough** the first example, payment 98, forgiveness 2:

```text
tier 1  no marker               empty
tier 2  amount == 98            empty
tier 3  |100 - 98| = 2 <= 2     INV-1
        |130 - 98| = 32         no
->  "Payment pay_3 paid 98 for invoice INV-1 due on 2026-05-01"
```

**Steps:** append `lambda r: forgiveness > 0 and 0 < abs(r[3] - amount) <= forgiveness` to the
tiers.

**Complexity:** O(n).

**Pitfalls:**

- `<` instead of `<=`: a difference equal to `forgiveness` must match.
- Merging tiers 2 and 3 into one filter: then an older close invoice beats a newer exact one.
- Only checking underpayments (`invoice - amount`): bank fees usually lower the payment, but
  the rule is symmetric.

**Follow-ups:** one payment covering several invoices (allocate oldest first, return a list);
partial payments leaving a balance; idempotency so a payment retried by the bank isn't applied
twice; the integration variant, where invoices come from an HTTP API with an `Authorization`
header and you send a unique reconciliation id with each call.
""",
]

DISCUSSION_ANSWERS["stripe-email-scheduler"] = [
    """
Keep the statement's examples as a list of `(args, expected)` pairs and loop over them after
every part, so part 3 can't silently break part 1:

```python
cases = [((users, schedule, []), expected_part1),
         ((users, schedule, ["A,5,plan,Y"]), expected_part2)]
for args, want in cases:
    got = send_subscription_emails(*args)
    assert got == want, (args, got)
```

Edge cases to name: a reminder that lands on `begin_day` (order within the day) or before it
(skipped); two users on the same day (input order); a change on the same day as a reminder
(change first, reminder shows the new plan); two changes for one user on one day; a renewal on
the old reminder's day; two renewals adding up; an offset other than `-15`; a title with a comma.
""",
    """
Store one row per pending email, `(send_at, user_id, email_type, version)`, in a database with
an index on `send_at`. A worker every minute claims the rows that are due
(`SELECT ... FOR UPDATE SKIP LOCKED`), sends them and marks them sent with an idempotency key
`(user_id, email_type, send_at)` so a crash and retry doesn't send twice.

A renewal or plan change updates the subscription and, in the same transaction, deletes the
user's unsent rows and inserts the recomputed ones. If a row was already claimed by a worker,
the `version` column (bumped on every change) lets the worker see the row is stale and skip it.
At millions of users, partition by `send_at` day or by user id.
""",
    """
Questions worth asking before writing code:

- Will schedule keys only be `start`, `end` and negative numbers? Can an offset be positive or
  zero?
- What if a reminder falls before the subscription starts (a 10-day plan with a `-15` reminder):
  skip it, or send it on the start day?
- When several emails fall on the same day, does their order matter, and what decides it?
- Can a change land on the same day as a scheduled email, and which goes first?
- Does a renewal extend from the current expiry or from the renewal day? Can a user renew more
  than once, or after expiring?
- Is the output a returned list or printed lines?

Write the answers you get as comments at the top: they are the spec you'll be graded against.
""",
]

DISCUSSION_ANSWERS["stripe-invoice-reconciliation"] = [
    """
State the rule: tiers run strictly in order, **id > exact amount > within forgiveness**, and
the first tier with a candidate wins. So an exact match beats a close one even when the close
invoice is older, and "forgiveness" never applies when an exact amount exists. Then prove it
with a test where the two would disagree:

```python
assert reconcile_payment("p1, 100, fees",
                         ["OLD, 2025-01-01, 99", "NEW, 2026-09-01, 100"], 5) \\
    == "Payment p1 paid 100 for invoice NEW due on 2026-09-01"
```

If the two tiers were merged into one filter, `min` by due date would pick OLD.
""",
    """
**Several invoices:** sort the customer's open invoices by due date and allocate the payment
oldest first; return a list of `(invoice, amount_applied)`, and keep a remaining balance on
the last invoice it touches (or as a credit if the payment is larger than everything owed).

**Duplicates:** banks retry. Give every incoming payment an idempotency key (the bank's
payment id), store the reconciliation result under that key, and on a repeat return the stored
result instead of applying it again. Record each allocation in a ledger table
`(payment_id, invoice_id, cents)` with a unique constraint on `(payment_id, invoice_id)`, so a
retry can't double-apply even under a race. Invoices also need a status (open, partially paid,
paid) so a paid invoice stops being a candidate.
""",
    """
Edge cases to test before saying you're done:

- The marker in different cases (`Paying For:`) and with extra spaces before the id.
- An id that differs only in case from an invoice id (must not match).
- A memo containing `", "` before or after the marker, and a payment with no memo at all.
- Both markers in one memo (the first wins).
- A marker whose id isn't in the list (fall through to the amount).
- Two invoices with the same amount and different dates, and with the same date (first listed).
- Exactly `forgiveness` away (matches) and one more (doesn't), above and below the payment.
- An exact match next to an older close match (exact wins).
- `forgiveness == 0` (no tolerance) and an empty invoice list.
""",
]

for _problem in PROBLEMS:
    _problem["editorial"] = EDITORIALS[_problem["id"]]
    _problem["discussion_answers"] = DISCUSSION_ANSWERS[_problem["id"]]


# ============================================================ transaction fee calculator
FEES_SOLUTION = '''from collections import defaultdict

HEADER = "id,transaction_type,payment_provider,fee"
STANDARD = {"card": (0.029, 30), "klarna": (0.035, 50), "bank_transfer": (0.008, 0)}
IRELAND = {"card": (0.019, 20), "klarna": (0.025, 40)}
TIERS = [(101, 0.20), (51, 0.15), (11, 0.10), (1, 0.0)]   # (from this completed tx on, discount)


def _rows(csv_data: str):
    """Yield each record as a dict keyed by the header's column names (any column order)."""
    lines = [line for line in csv_data.strip().splitlines() if line.strip()]
    if not lines:
        return
    columns = [name.strip() for name in lines[0].split(",")]
    for line in lines[1:]:
        yield dict(zip(columns, (field.strip() for field in line.split(","))))


def _line(row: dict, fee: int) -> str:
    return f"{row['id']},{row['transaction_type']},{row['payment_provider']},{fee}"


def basic_fees(csv_data: str) -> str:
    out = [HEADER]
    for row in _rows(csv_data):
        rate, fixed = STANDARD[row["payment_provider"]]
        out.append(_line(row, int(int(row["amount"]) * rate + fixed)))   # int() floors a positive fee
    return "\\n".join(out)


def get_fee_config(country: str, provider: str) -> tuple[float, int]:
    if country == "ie" and provider in IRELAND:
        return IRELAND[provider]
    return STANDARD[provider]


def conditional_fees(csv_data: str) -> str:
    out = [HEADER]
    for row in _rows(csv_data):
        fee = 0
        if row["status"] == "payment_completed":
            rate, fixed = get_fee_config(row["buyer_country"], row["payment_provider"])
            fee = int(int(row["amount"]) * rate + fixed)
        out.append(_line(row, fee))
    return "\\n".join(out)


def discount_for(nth_completed: int) -> float:
    return next(discount for start, discount in TIERS if nth_completed >= start)


def discounted_fees(csv_data: str, country_fees: dict) -> str:
    completed = defaultdict(int)                  # merchant -> completed transactions so far
    out = [HEADER]
    for row in _rows(csv_data):
        fee = 0
        if row["status"] == "payment_completed":
            merchant, provider = row["merchant_id"], row["payment_provider"]
            table = country_fees.get(row["buyer_country"], country_fees["default"])
            rate, fixed = table.get(provider, country_fees["default"][provider])
            discount = discount_for(completed[merchant] + 1)   # this is their (count + 1)-th
            fee = int((int(row["amount"]) * rate + fixed) * (1 - discount))
            completed[merchant] += 1
        out.append(_line(row, fee))
    return "\\n".join(out)
'''

FEES_HEAD = "id,reference,amount,currency,date,merchant_id,buyer_country,transaction_type,payment_provider,status"
FEES_P1 = FEES_HEAD + """
py_1,1,1000,eur,2024-12-24,acct_1,ie,payment,card,payment_completed
py_2,2,2500,eur,2024-12-24,acct_2,de,payment,card,payment_failed
py_3,3,3400,eur,2024-12-25,acct_2,ie,payment,klarna,payment_completed
py_4,4,5000,eur,2024-12-25,acct_1,fr,payment,bank_transfer,payment_completed"""
FEES_P2 = FEES_P1 + "\npy_5,5,2000,eur,2024-12-26,acct_1,ie,payment,card,payment_pending"
COUNTRY_FEES = '''{
    "ie": {"card": (0.019, 20), "klarna": (0.025, 40), "bank_transfer": (0.006, 0)},
    "de": {"card": (0.025, 25), "klarna": (0.030, 45), "bank_transfer": (0.007, 0)},
    "fr": {"card": (0.027, 28), "klarna": (0.032, 48), "bank_transfer": (0.008, 0)},
    "default": {"card": (0.029, 30), "klarna": (0.035, 50), "bank_transfer": (0.008, 0)},
}'''

FEES_BRUTE = '''
import csv, io, math, random
from fractions import Fraction

def _exact(rate):
    return Fraction(str(rate))

def _brute(csv_data, country_fees):
    """Exact arithmetic with the csv module; the discount comes from a scan of earlier rows."""
    rows = list(csv.DictReader(io.StringIO(csv_data.strip())))
    out = ["id,transaction_type,payment_provider,fee"]
    for i, r in enumerate(rows):
        fee = 0
        if r["status"] == "payment_completed":
            nth = 1 + sum(1 for p in rows[:i] if p["merchant_id"] == r["merchant_id"] and p["status"] == "payment_completed")
            pct = 20 if nth > 100 else 15 if nth > 50 else 10 if nth > 10 else 0
            table = country_fees.get(r["buyer_country"], country_fees["default"])
            rate, fixed = table[r["payment_provider"]] if r["payment_provider"] in table else country_fees["default"][r["payment_provider"]]
            fee = math.floor((int(r["amount"]) * _exact(rate) + fixed) * Fraction(100 - pct, 100))
        out.append(f"{r['id']},{r['transaction_type']},{r['payment_provider']},{fee}")
    return "\\n".join(out)

def _gen(rng, n):
    lines = ["id,reference,amount,currency,date,merchant_id,buyer_country,transaction_type,payment_provider,status"]
    for i in range(n):
        lines.append(",".join([f"py_{i}", str(i), str(rng.randint(1, 200000)), "eur", "2024-12-24",
                               f"acct_{rng.randint(1, 3)}", rng.choice(["ie", "de", "fr", "us", "es"]),
                               rng.choice(["payment", "refund"]), rng.choice(["card", "klarna", "bank_transfer"]),
                               rng.choice(["payment_completed"] * 4 + ["payment_failed", "payment_pending"])]))
    return "\\n".join(lines)
'''


def _fees_rows(rows):
    return FEES_HEAD + "\n" + "\n".join(rows)


FEES = {
    "id": "stripe-transaction-fees",
    "title": "Transaction Fee Calculator",
    "difficulty": "Easy",
    "category": CATEGORY,
    "stage": "Phone screen / onsite",
    "tags": ["parsing", "CSV", "money", "hash map"],
    "entry": "discounted_fees",
    "mode": "script",
    "target_minutes": 45,
    "timeout": 30,
    "description": """
*A Stripe phone-screen and tech-screen question, reported through late 2026. Fast, clean CSV
handling by hand (no pandas) and exact output formatting matter more than the algorithm.*

A payment platform charges a fee on each transaction. The transactions arrive as one CSV
string: the first line is the header, then one transaction per line.

```text
id,reference,amount,currency,date,merchant_id,buyer_country,transaction_type,payment_provider,status
```

- `amount` is in cents (`1000` = 10.00). `buyer_country` is a lower-case code (`ie`, `de`, …).
- `payment_provider` is `card`, `klarna` or `bank_transfer`.
- `status` is `payment_completed`, `payment_failed` or `payment_pending`.
- Read the column positions from the header: don't assume the order above.

Each part returns a CSV string: the header `id,transaction_type,payment_provider,fee`, then one
line per transaction in input order, joined with `"\\n"` and with no trailing newline. Every
fee is **rounded down** to a whole number of cents. Empty input (or a header with no rows)
gives just the header.

*In the interview you'd change one function as the parts arrive. Here each part has its own
function, so the earlier parts' examples stay valid (the interviewer will ask you to keep
them working).*

**Part 1: basic fees.** `basic_fees(csv_data)`: every transaction pays its provider's
percentage plus a fixed fee, whatever its status or country.

| provider | rate | fixed |
|---|---|---|
| `card` | 2.9% | 30 |
| `klarna` | 3.5% | 50 |
| `bank_transfer` | 0.8% | 0 |

```python
basic_fees(\"\"\"id,reference,amount,currency,date,merchant_id,buyer_country,transaction_type,payment_provider,status
py_1,1,1000,eur,2024-12-24,acct_1,ie,payment,card,payment_completed
py_2,2,2500,eur,2024-12-24,acct_2,de,payment,card,payment_failed
py_3,3,3400,eur,2024-12-25,acct_2,ie,payment,klarna,payment_completed
py_4,4,5000,eur,2024-12-25,acct_1,fr,payment,bank_transfer,payment_completed\"\"\")
# id,transaction_type,payment_provider,fee
# py_1,payment,card,59
# py_2,payment,card,102
# py_3,payment,klarna,169
# py_4,payment,bank_transfer,40
```

`py_2`: 2500 × 0.029 + 30 = 102.5, rounded down to 102.
""",
    "parts": [
        {
            "title": "Basic fees",
            "description": """
Up to 100,000 transactions.
""",
        },
        {
            "title": "Status and regional rates",
            "description": """
Write `conditional_fees(csv_data)`:

- Only `payment_completed` transactions pay a fee; `payment_failed` and `payment_pending` pay 0.
- Buyers in Ireland (`ie`) get cheaper rates for two providers. Everything else, including
  `ie` + `bank_transfer`, uses the part 1 rates.

| `ie` provider | rate | fixed |
|---|---|---|
| `card` | 1.9% | 20 |
| `klarna` | 2.5% | 40 |

Keep the status check and the rate lookup apart, for example a helper
`get_fee_config(country, provider) -> (rate, fixed)`.

```python
conditional_fees(part_1_input + "\\npy_5,5,2000,eur,2024-12-26,acct_1,ie,payment,card,payment_pending")
# id,transaction_type,payment_provider,fee
# py_1,payment,card,39          1000 × 0.019 + 20, Ireland
# py_2,payment,card,0           failed
# py_3,payment,klarna,125       3400 × 0.025 + 40, Ireland
# py_4,payment,bank_transfer,40 France: standard rate
# py_5,payment,card,0           pending
```
""",
        },
        {
            "title": "Volume discounts",
            "description": """
Write `discounted_fees(csv_data, country_fees)`. Rates now come from a dict passed in; use
`country_fees["default"]` for a country that isn't in it, and the default rate for a provider
missing from a country's table:

```python
country_fees = {
    "ie": {"card": (0.019, 20), "klarna": (0.025, 40), "bank_transfer": (0.006, 0)},
    "de": {"card": (0.025, 25), "klarna": (0.030, 45), "bank_transfer": (0.007, 0)},
    "fr": {"card": (0.027, 28), "klarna": (0.032, 48), "bank_transfer": (0.008, 0)},
    "default": {"card": (0.029, 30), "klarna": (0.035, 50), "bank_transfer": (0.008, 0)},
}
```

Merchants with more completed transactions get a discount. Process the rows **in input
order** and count each merchant's completed transactions. A completed transaction that is
the merchant's n-th completed one gets:

| n | discount |
|---|---|
| 1–10 | 0% |
| 11–50 | 10% |
| 51–100 | 15% |
| 101+ | 20% |

Failed and pending transactions still pay 0 and **don't count**. One count per merchant,
across all countries. Apply the discount, **then** round down:
`fee = floor((amount × rate + fixed) × (1 − discount))`.

Example: `acct_1` already has 10 completed transactions; its 11th is an `ie` card payment of
1500: base 1500 × 0.019 + 20 = 48.5, discounted 48.5 × 0.9 = 43.65, fee **43**.
""",
        },
    ],
    "discussion": [
        "Why does rounding before or after the discount matter, and which would you ask the interviewer about?",
        "A merchant's volume should reset every month, and the input isn't sorted by date. What changes?",
        "The CSV is 50 GB and the rate table changes every week. How would you run this in production?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `columns = header.split(",")` then `dict(zip(columns, line.split(",")))` gives a row keyed by
  column name, like a `Map<String, String>` per row, and survives a reordered header.
- `csv_data.strip().splitlines()` handles `\\n`, `\\r\\n` and a trailing newline.
- `int(x)` truncates toward zero, which is rounding down for a positive fee (`int(102.5) == 102`);
  `math.floor` is the explicit version.
- `"\\n".join(lines)`: no trailing newline, no manual `+=` on strings.
- `defaultdict(int)` counts per merchant: `count[merchant] += 1`. `dict.get(key, fallback)`
  does the "default" lookup.
""",
    "starter": '''def basic_fees(csv_data: str) -> str:
    pass


def conditional_fees(csv_data: str) -> str:
    pass


def discounted_fees(csv_data: str, country_fees: dict) -> str:
    pass
''',
    "solution": FEES_SOLUTION,
    "tests": [
        T(1, f"result = basic_fees({FEES_P1!r}).split(chr(10))",
          ["id,transaction_type,payment_provider,fee", "py_1,payment,card,59", "py_2,payment,card,102",
           "py_3,payment,klarna,169", "py_4,payment,bank_transfer,40"], label="example from the statement"),
        T(1, """
            data = "status,payment_provider,transaction_type,buyer_country,merchant_id,amount,id\\n" \\
                   "payment_failed,klarna,refund,us,m1,99,tx_a\\npayment_completed,bank_transfer,payment,de,m2,124,tx_b\\n"
            result = basic_fees(data)
        """, "id,transaction_type,payment_provider,fee\ntx_a,refund,klarna,53\ntx_b,payment,bank_transfer,0",
          label="columns in another order; trailing newline; 0.992 rounds down to 0"),
        T(1, f"result = [basic_fees(''), basic_fees({FEES_HEAD!r})]",
          ["id,transaction_type,payment_provider,fee", "id,transaction_type,payment_provider,fee"],
          label="empty input and a header with no rows"),
        T(1, FEES_BRUTE + textwrap.dedent("""
            rng = random.Random(1)
            data = _gen(rng, 100_000)
            out = basic_fees(data).split(chr(10))
            exact = {"card": (Fraction(29, 1000), 30), "klarna": (Fraction(35, 1000), 50), "bank_transfer": (Fraction(8, 1000), 0)}
            want = []
            for row in csv.DictReader(io.StringIO(data)):
                rate, fixed = exact[row["payment_provider"]]
                want.append(f"{row['id']},{row['transaction_type']},{row['payment_provider']},{math.floor(int(row['amount']) * rate + fixed)}")
            result = [len(out), out[1:] == want]
        """), [100001, True], label="100,000 rows, checked against exact arithmetic", time_limit_ms=4000),
        T(2, f"result = conditional_fees({FEES_P2!r}).split(chr(10))",
          ["id,transaction_type,payment_provider,fee", "py_1,payment,card,39", "py_2,payment,card,0",
           "py_3,payment,klarna,125", "py_4,payment,bank_transfer,40", "py_5,payment,card,0"],
          label="example from the statement"),
        T(2, "result = conditional_fees(" + repr(_fees_rows([
            "a,1,5000,eur,d,m,ie,payment,bank_transfer,payment_completed",
            "b,2,5000,eur,d,m,IE,payment,card,payment_completed",
            "c,3,1050,eur,d,m,ie,payment,card,payment_completed"])) + ").split(chr(10))",
          ["id,transaction_type,payment_provider,fee", "a,payment,bank_transfer,40", "b,payment,card,175",
           "c,payment,card,39"],
          label="ie + bank_transfer is standard; country codes are lower case; 39.95 rounds down"),
        T(2, "result = conditional_fees(" + repr(_fees_rows([
            "r,1,800,eur,d,m,de,refund,klarna,payment_completed",
            "s,2,800,eur,d,m,de,payment,klarna,payment_pending"])) + ").split(chr(10))",
          ["id,transaction_type,payment_provider,fee", "r,refund,klarna,78", "s,payment,klarna,0"],
          label="transaction_type is copied through; pending pays 0"),
        T(3, "rows = [f'h{i},{i},1000,eur,d,acct_1,ie,payment,card,payment_completed' for i in range(1, 11)]\n"
             "rows += ['py_11,11,1500,eur,d,acct_1,ie,payment,card,payment_completed',"
             " 'py_12,12,1500,eur,d,acct_1,ie,payment,card,payment_completed']\n"
             f"out = discounted_fees({FEES_HEAD!r} + chr(10) + chr(10).join(rows), {COUNTRY_FEES})\n"
             "result = out.split(chr(10))[-3:]",
          ["h10,payment,card,39", "py_11,payment,card,43", "py_12,payment,card,43"],
          label="example: the 10th pays full price, the 11th and 12th get 10%"),
        T(3, "rows = []\n"
             "for i in range(1, 102):\n"
             "    rows.append(f'ok{i},{i},10000,eur,d,m,fr,payment,card,payment_completed')\n"
             "    rows.append(f'no{i},{i},10000,eur,d,m,fr,payment,card,payment_failed')\n"
             f"out = discounted_fees({FEES_HEAD!r} + chr(10) + chr(10).join(rows), {COUNTRY_FEES})\n"
             "fee = dict(line.rsplit(',', 1) and (line.split(',')[0], int(line.split(',')[3])) for line in out.split(chr(10))[1:])\n"
             "result = [fee['ok10'], fee['ok11'], fee['ok50'], fee['ok51'], fee['ok100'], fee['ok101'], fee['no101']]",
          [298, 268, 268, 253, 253, 238, 0],
          label="tier boundaries 10/11, 50/51, 100/101; failed rows pay 0 and don't count"),
        T(3, "cfg = {'de': {'card': (0.025, 25)}, 'default': {'card': (0.029, 30), 'klarna': (0.035, 50), 'bank_transfer': (0.008, 0)}}\n"
             "result = discounted_fees(" + repr(_fees_rows([
                 "a,1,2000,eur,d,m1,de,payment,klarna,payment_completed",
                 "b,2,2000,eur,d,m1,de,payment,card,payment_completed",
                 "c,3,2000,eur,d,m2,jp,payment,card,payment_completed"])) + ", cfg).split(chr(10))",
          ["id,transaction_type,payment_provider,fee", "a,payment,klarna,120", "b,payment,card,75",
           "c,payment,card,88"],
          label="a provider missing from a country, and an unknown country, use the default"),
        T(3, FEES_BRUTE + "cfg = " + COUNTRY_FEES + "\n" + textwrap.dedent("""
            rng = random.Random(4)
            ok = True
            for n in (0, 1, 5, 30, 160, 400):
                data = _gen(rng, n)
                ok = ok and discounted_fees(data, cfg) == _brute(data, cfg)
            result = ok
        """), True, label="randomized against exact arithmetic and a rescan of earlier rows"),
    ],
}

PROBLEMS.append(FEES)

EDITORIALS["stripe-transaction-fees"] = [
    """
**What this part adds:** parse the CSV by its header, look up the provider's rate and fixed
fee, and print one rounded-down fee per row.

**How to spot it:** **parse, look up, format.** Rows are independent (until part 3), so it's a
single pass with a dict of rates. The points are in the details: column positions from the
header, rounding down, and the exact output format.

**Brute force:** there's nothing slower to improve on: one pass is O(n). The common mistake is
hard-coding column positions (`fields[2]` for the amount), which breaks when the header order
changes.

**Idea:** map column names to values with `dict(zip(header, fields))`, then
`fee = int(amount * rate + fixed)`. `int()` drops the fraction, which rounds a positive fee down.

**Walkthrough** the statement's example:

```text
py_1  card           1000 × 0.029 + 30 = 59.0    -> 59
py_2  card           2500 × 0.029 + 30 = 102.5   -> 102
py_3  klarna         3400 × 0.035 + 50 = 169.0   -> 169
py_4  bank_transfer  5000 × 0.008 + 0  = 40.0    -> 40
```

**Steps:**

1. `lines = csv_data.strip().splitlines()`; if empty, return the header only.
2. `columns = lines[0].split(",")`; for each other line, `row = dict(zip(columns, line.split(",")))`.
3. `rate, fixed = STANDARD[row["payment_provider"]]`; `fee = int(int(row["amount"]) * rate + fixed)`.
4. Append `f"{id},{type},{provider},{fee}"`; return `"\\n".join(out)`.

**Complexity:** O(n) for n rows.

**Pitfalls:**

- `round()` instead of rounding down (102.5 would become 102 by luck, 59.6 would become 60).
- Forgetting `int()` on the amount (`"1000" * 0.029` is a TypeError).
- A trailing newline or a blank last line producing an extra row.
- Treating `0.8%` as `0.8` instead of `0.008`.
""",
    """
**What this part adds:** a status gate (only completed transactions pay) and cheaper rates for
two providers in Ireland.

**Idea:** check the status first and use 0 otherwise. Put the rate choice in
`get_fee_config(country, provider)`: return the Irish rate when there is one for that
provider, else the standard rate.

**Walkthrough** the statement's example:

```text
py_1  ie card       completed  1000 × 0.019 + 20 = 39     -> 39
py_2  de card       failed                               -> 0
py_3  ie klarna     completed  3400 × 0.025 + 40 = 125    -> 125
py_4  fr bank       completed  standard: 5000 × 0.008     -> 40
py_5  ie card       pending                              -> 0
```

**Steps:** `fee = 0`; if `status == "payment_completed"`: `rate, fixed = get_fee_config(...)`;
compute and round down as in part 1.

**Complexity:** O(n).

**Pitfalls:**

- `ie` + `bank_transfer` has no Irish rate: falling over with a `KeyError` instead of using the
  standard one.
- Checking `status != "payment_failed"` (pending must pay 0 too).
- Computing a fee and then zeroing it in a second pass: harder to read, same result.
""",
    """
**What this part adds:** a per-merchant count of completed transactions that sets a discount,
and rates from a passed-in table with a `"default"` fallback.

**Idea:** one pass in input order with `completed = defaultdict(int)`. For a completed row,
`n = completed[merchant] + 1` is its position; pick the discount for `n`, apply it to the base
fee, round down, then increment the count. Failed and pending rows pay 0 and leave the count
alone.

**Walkthrough** the example: `acct_1` has 10 completed transactions, then two Irish card
payments of 1500.

```text
row     n    discount  base                    fee
h10     10   0%        1000 × 0.019 + 20 = 39  39
py_11   11   10%       1500 × 0.019 + 20 = 48.5  48.5 × 0.9 = 43.65 -> 43
py_12   12   10%       48.5                     43
```

**Steps:**

1. `table = country_fees.get(country, country_fees["default"])`;
   `rate, fixed = table.get(provider, country_fees["default"][provider])`.
2. `discount = next(d for start, d in TIERS if n >= start)` with `TIERS` from 101 down to 1.
3. `fee = int((amount * rate + fixed) * (1 - discount))`; then `completed[merchant] += 1`.

**Complexity:** O(n) time, O(m) for m merchants.

**Pitfalls:**

- Counting failed or pending rows towards the volume.
- Using the count **after** incrementing (the 10th would get the discount).
- Rounding the base fee before applying the discount: a base of 11.9 at 10% off gives
  `floor(11.9 × 0.9) = floor(10.71) = 10`, but `floor(floor(11.9) × 0.9) = floor(9.9) = 9`.
- Sorting the rows by date first: the statement says input order.

**Follow-ups:** a monthly reset (key the counter by `(merchant, month)` and process each month in
date order); rate tables that change over time (look up the table in force on the row's date);
`Decimal` amounts for money in general, though floats happen to round down correctly for these
rate tables; streaming a huge file with `csv.reader` line by line instead of reading it all.
""",
]

DISCUSSION_ANSWERS["stripe-transaction-fees"] = [
    """
Rounding loses up to one cent, and doing it at a different step changes the result.
Rounding the base fee down first and then applying the discount can give one cent less than
discounting the exact base and rounding once:

```python
base = 11.9                        # a base fee in cents, before the 10% discount
int(base * 0.9)                    # 10: discount the exact fee, round once
int(int(base) * 0.9)               # 9: round, discount, round again
```

Ask: "Is the discount applied to the exact fee and rounded once at the end, or to the already
rounded fee?" The statement here says once, at the end. Rounding once is also what keeps
totals fair across millions of transactions.
""",
    """
Key the counter by `(merchant, month)` instead of `merchant`, where the month is
`row["date"][:7]` (`"2024-12"`). Because the discount depends on order within the month, the
rows must be processed in date order: sort them by `(date, original position)` first so ties
keep the input order, then do the same single pass. Clarify what "order" means within a day:
the input order, a timestamp, or the transaction id. If data arrives continuously, store the
running count per `(merchant, month)` in a database and increment it in the same transaction
that records the fee, so two workers can't both see the 10th transaction as the 10th.
""",
    """
Stream it: read the file with `csv.reader` one line at a time (no `split` on the whole string),
compute the fee and write the output line immediately, so memory stays O(merchants) for the
counters, not O(rows).

To parallelise, partition by `merchant_id` (each merchant's count depends only on its own
rows), process partitions in parallel, keep each partition in input order.

For changing rates, version the rate table with an effective date and pick the table in force
on each row's date, so re-running last month gives last month's fees. Store results with the
transaction id as the key so a re-run is idempotent, and reconcile totals per merchant against
the payouts.
""",
]
FEES["editorial"] = EDITORIALS["stripe-transaction-fees"]
FEES["discussion_answers"] = DISCUSSION_ANSWERS["stripe-transaction-fees"]


# ============================================================ business account verification (KYC)
KYC_SOLUTION = '''BLOCKED = ("ONLINE STORE", "ECOMMERCE", "RETAIL", "SHOP", "GENERAL MERCHANDISE")
IGNORED = {"llc", "inc"}


def _rows(csv_data: str):
    for line in csv_data.strip().splitlines()[1:]:      # skip the header
        if line.strip():
            yield [field.strip() for field in line.split(",")]


def _words(text: str) -> set[str]:
    return {w for w in text.lower().split() if w not in IGNORED}


def check(fields: list[str]) -> str | None:
    """The first failed check's error code, or None when the account passes."""
    if len(fields) != 6 or not all(fields):
        return "ERROR_MISSING_FIELDS"
    _, name, _, short, full, _ = fields
    if not 5 <= len(full) <= 31:
        return "ERROR_INVALID_LENGTH"
    if any(term in full.upper() for term in BLOCKED):
        return "ERROR_GENERIC_NAME"
    name_words = _words(name)
    matched = name_words & (_words(short) | _words(full))
    if not name_words or 2 * len(matched) < len(name_words):   # at least half, no floats
        return "ERROR_NAME_MISMATCH"
    return None


def _line(status: str, fields: list[str]) -> str:
    name = fields[1] if len(fields) > 1 else ""
    return f"{status}: {name}".rstrip()                 # an empty name gives "NOT VERIFIED:"


def validate_businesses(csv_data: str) -> str:
    return "\\n".join(_line("NOT VERIFIED" if check(f) else "VERIFIED", f) for f in _rows(csv_data))


def verification_codes(csv_data: str) -> str:
    return "\\n".join(_line(check(f) or "VERIFIED", f) for f in _rows(csv_data))
'''

KYC_H = "col1,col2,col3,col4,col5,col6\n"
KYC_EX = [
    KYC_H + """BIZ001,Pawsome Pets Inc.,pawsomepets.com,Pawsome,PAWSOME PETS INC,Premium pet supplies
BIZ002,Bean Bliss Coffee,beanbliss.com,,,Artisan coffee roasters
BIZ003,,,,,
BIZ004,Tech Solutions,techsol.io,Tech,TECH SOLUTIONS,Software consulting""",
    KYC_H + """BIZ001,Pawsome Pets Inc.,pawsomepets.com,Pawsome,PAWSOME PETS INC,Premium pet supplies
BIZ002,Bean Bliss Coffee,beanbliss.com,Bean,Bean,Artisan coffee roasters
BIZ003,Oakridge Furniture,oakridge.com,Oak,OAKRIDGE CUSTOM WOODWORKING AND FURNITURE EMPORIUM,Custom furniture
BIZ004,Tech Solutions,techsol.io,Tech,ITCS,Software consulting""",
    KYC_H + """BIZ001,Pawsome Pets Inc.,pawsomepets.com,Pawsome,PAWSOME PETS INC,Premium pet supplies
BIZ002,Global Goods Market,globalgoods.com,Global,ONLINE STORE,Various products
BIZ003,Northwest Tech,nwtech.com,NW Tech,NORTHWEST INNOVATION TECH,Technology solutions
BIZ004,Sweet Dreams,sweetdreams.com,Sweet,SWEET DREAMS CREAMERY,Ice cream shop""",
    KYC_H + """BIZ001,land water,landwater.com,land,land water LLC,Environmental services
BIZ002,Acme Global Trading,acme.com,Acme,XYZ ENTERPRISES,Import export services
BIZ003,Maple Ridge Bakery,maplebakery.com,Maple,MAPLE RIDGE BAKERY LLC,Artisan baked goods
BIZ004,Innovation Labs Inc,innovlabs.com,Labs,INNOVATION RESEARCH,R&D services""",
    KYC_H + """BIZ001,Pawsome Pets Inc.,pawsomepets.com,Pawsome,PAWSOME PETS INC,Premium pet supplies
BIZ002,Bean Bliss Coffee,beanbliss.com,,,Artisan coffee roasters
BIZ003,Short Name,short.com,Short,SHRT,Products
BIZ004,Generic Store,generic.com,Store,RETAIL,Various items
BIZ005,Mismatched Corp,mismatch.com,Wrong,DIFFERENT BUSINESS,Services""",
]


def _kyc_block(text):
    return "```text\n" + text + "\n```"


def _kyc(rows):
    return KYC_H + "\n".join(rows)


KYC = {
    "id": "stripe-kyc-verification",
    "title": "Business Account Verification (KYC)",
    "difficulty": "Medium",
    "category": CATEGORY,
    "stage": "Phone screen / OA",
    "tags": ["parsing", "CSV", "strings", "sets", "validation"],
    "entry": "validate_businesses",
    "mode": "script",
    "target_minutes": 50,
    "timeout": 30,
    "description": """
*A Stripe phone-screen question, also reported as an OA. Five small rules, each one a new
part: the points are in reading the rules exactly, and in how many parts you finish.*

You're building a "Know Your Customer" (KYC) check for new business accounts. The accounts
arrive as one CSV string: a header line, then one account per line with 6 columns:

| column | meaning |
|---|---|
| col1 | business id |
| col2 | legal name |
| col3 | website |
| col4 | short description |
| col5 | full description |
| col6 | product details |

Fields never contain commas, so splitting on `,` is enough; strip spaces around every field.
Blank lines are ignored.

```python
def validate_businesses(csv_data: str) -> str: ...
```

Return one line per account, in input order, joined with `"\\n"`: `"VERIFIED: <legal name>"` or
`"NOT VERIFIED: <legal name>"`. If the name is empty the line is just `"NOT VERIFIED:"` (no
trailing space).

**Part 1: missing fields.** An account is verified only if all 6 fields have text after
stripping spaces. A row without exactly 6 fields is not verified.

""" + _kyc_block(KYC_EX[0]) + """

```text
VERIFIED: Pawsome Pets Inc.
NOT VERIFIED: Bean Bliss Coffee
NOT VERIFIED:
VERIFIED: Tech Solutions
```
""",
    "parts": [
        {
            "title": "Missing fields",
            "description": """
Up to 100,000 accounts.
""",
        },
        {
            "title": "Description length",
            "description": """
The full description (col5), after stripping spaces at both ends, must be **5 to 31
characters long, inclusive**. Spaces inside count.

""" + _kyc_block(KYC_EX[1]) + """

```text
VERIFIED: Pawsome Pets Inc.          "PAWSOME PETS INC" is 16
NOT VERIFIED: Bean Bliss Coffee      "Bean" is 4
NOT VERIFIED: Oakridge Furniture     50 characters
NOT VERIFIED: Tech Solutions         "ITCS" is 4
```
""",
        },
        {
            "title": "Blocked generic words",
            "description": """
Generic names hide what a business does. The full description (col5) must not contain any of
these terms, ignoring case: `ONLINE STORE`, `ECOMMERCE`, `RETAIL`, `SHOP`,
`GENERAL MERCHANDISE`. **Containing** means as a substring, so `WORKSHOP` is blocked too.
Only col5 is checked.

""" + _kyc_block(KYC_EX[2]) + """

```text
VERIFIED: Pawsome Pets Inc.
NOT VERIFIED: Global Goods Market    col5 is "ONLINE STORE"
VERIFIED: Northwest Tech
VERIFIED: Sweet Dreams               "shop" is in col6, which isn't checked
```
""",
        },
        {
            "title": "Name matches the descriptions",
            "description": """
At least **half** of the legal name's words must appear in the short or full description
(col4 or col5):

- Split col2, col4 and col5 into words on whitespace and lower-case them.
- Drop the words `llc` and `inc` (exactly those words: `Inc.` with a period stays a word).
- Count the **distinct** name words that appear among the description words (col4 and col5
  together). Verified if `matched / name_words >= 0.5`.
- A name with no words left after dropping is a mismatch.

""" + _kyc_block(KYC_EX[3]) + """

```text
VERIFIED: land water                 2 of 2 words in col5
NOT VERIFIED: Acme Global Trading    1 of 3
VERIFIED: Maple Ridge Bakery         3 of 3
VERIFIED: Innovation Labs Inc        "inc" dropped: 2 of 2
```
""",
        },
        {
            "title": "Error codes",
            "description": """
Write `verification_codes(csv_data)`: the same checks, but a failed account shows **why**,
using the first check it fails, in this order:

1. missing fields (or not 6 fields) → `ERROR_MISSING_FIELDS`
2. col5 length → `ERROR_INVALID_LENGTH`
3. blocked term → `ERROR_GENERIC_NAME`
4. name mismatch → `ERROR_NAME_MISMATCH`

A passing account is still `VERIFIED: <name>`. `validate_businesses` keeps its output.

""" + _kyc_block(KYC_EX[4]) + """

```text
VERIFIED: Pawsome Pets Inc.
ERROR_MISSING_FIELDS: Bean Bliss Coffee
ERROR_INVALID_LENGTH: Short Name
ERROR_GENERIC_NAME: Generic Store
ERROR_NAME_MISMATCH: Mismatched Corp
```
""",
        },
    ],
    "discussion": [
        "A legal name like \"Smith, Jones and Co\" breaks the split on commas. What changes, and what would you tell the interviewer?",
        "Is substring matching right for the blocked terms? Argue both sides and say what you'd ask.",
        "Compliance wants to add and reorder rules without code changes. How would you structure the checks?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `[f.strip() for f in line.split(",")]` then `all(fields)`: an empty string is falsy, like
  `isEmpty()` on every field.
- `5 <= len(s) <= 31` chains comparisons.
- `any(term in text.upper() for term in BLOCKED)`: `in` on strings is `contains`.
- Sets: `a & b` is intersection (`retainAll`), `a | b` is union (`addAll`).
- Keep "at least half" in integers: `2 * matched >= total` avoids float division.
- One `check(fields) -> error code or None` helper serves both functions.
""",
    "starter": '''def validate_businesses(csv_data: str) -> str:
    pass


def verification_codes(csv_data: str) -> str:
    pass
''',
    "solution": KYC_SOLUTION,
    "tests": [
        T(1, f"result = validate_businesses({KYC_EX[0]!r}).split(chr(10))",
          ["VERIFIED: Pawsome Pets Inc.", "NOT VERIFIED: Bean Bliss Coffee", "NOT VERIFIED:", "VERIFIED: Tech Solutions"],
          label="example from the statement"),
        T(1, "result = validate_businesses(" + repr(_kyc([
            "B1, Alpha Beta ,ab.com, Alpha , ALPHA BETA , goods ",
            "B2,Gamma Co,g.com,Gamma,   ,stuff",
            "",
            "B3,Delta Labs,d.com,Delta,DELTA LABS",
            "B4,Eta Works,e.com,Eta,ETA WORKS,x,extra"])) + ").split(chr(10))",
          ["VERIFIED: Alpha Beta", "NOT VERIFIED: Gamma Co", "NOT VERIFIED: Delta Labs", "NOT VERIFIED: Eta Works"],
          label="spaces stripped; spaces-only is empty; 5 or 7 columns fail; blank line ignored"),
        T(1, "result = [validate_businesses('col1,col2,col3,col4,col5,col6'), validate_businesses('')]", ["", ""],
          label="no accounts"),
        T(1, textwrap.dedent("""
            rows = [f"B{i},Name{i} Corp,site{i}.com,Name{i},NAME{i} CORP,goods" if i % 3 else f"B{i},Name{i} Corp,,,,"
                    for i in range(100_000)]
            out = validate_businesses("col1,col2,col3,col4,col5,col6\\n" + "\\n".join(rows)).split(chr(10))
            result = [len(out), out[0], out[1], sum(line.startswith("VERIFIED") for line in out)]
        """), [100000, "NOT VERIFIED: Name0 Corp", "VERIFIED: Name1 Corp", 66666], label="100,000 accounts", time_limit_ms=3000),
        T(2, f"result = validate_businesses({KYC_EX[1]!r}).split(chr(10))",
          ["VERIFIED: Pawsome Pets Inc.", "NOT VERIFIED: Bean Bliss Coffee", "NOT VERIFIED: Oakridge Furniture",
           "NOT VERIFIED: Tech Solutions"], label="example from the statement"),
        T(2, "result = validate_businesses(" + repr(_kyc([
            "A,Aaaaa,a.com,Aaaaa,AAAAA,x",
            "B,Bbbbb,b.com,Bbbbb,  BBBB  ,x",
            "C,Cc,c.com,Cc," + "CC " + "c" * 28 + ",x",
            "D,Dd,d.com,Dd," + "DD " + "d" * 29 + ",x"])) + ").split(chr(10))",
          ["VERIFIED: Aaaaa", "NOT VERIFIED: Bbbbb", "VERIFIED: Cc", "NOT VERIFIED: Dd"],
          label="boundaries: 5 and 31 pass, 4 and 32 fail; spaces at the ends don't count"),
        T(3, f"result = validate_businesses({KYC_EX[2]!r}).split(chr(10))",
          ["VERIFIED: Pawsome Pets Inc.", "NOT VERIFIED: Global Goods Market", "VERIFIED: Northwest Tech",
           "VERIFIED: Sweet Dreams"], label="example from the statement"),
        T(3, "result = validate_businesses(" + repr(_kyc([
            "A,Oak Workshop,o.com,Oak,OAK WORKSHOP,x",
            "B,Kim Retailers,k.com,Kim,kim retailers,x",
            "C,Peak eCommerce,p.com,Peak,Peak eCommerce,x",
            "D,Lumen Online,l.com,Lumen,LUMEN ONLINE STUDIO,online store",
            "E,Ace General,a.com,Ace,ACE GENERAL GOODS,x"])) + ").split(chr(10))",
          ["NOT VERIFIED: Oak Workshop", "NOT VERIFIED: Kim Retailers", "NOT VERIFIED: Peak eCommerce",
           "VERIFIED: Lumen Online", "VERIFIED: Ace General"],
          label="substring and any case; only col5; part of a phrase isn't the phrase"),
        T(4, f"result = validate_businesses({KYC_EX[3]!r}).split(chr(10))",
          ["VERIFIED: land water", "NOT VERIFIED: Acme Global Trading", "VERIFIED: Maple Ridge Bakery",
           "VERIFIED: Innovation Labs Inc"], label="example from the statement"),
        T(4, "result = validate_businesses(" + repr(_kyc([
            "A,Red Blue Green Gold,r.com,Red,BLUE THINGS,x",
            "B,Inc LLC,i.com,Inc,INC LLC CORP,x",
            "C,Nova Inc. Partners,n.com,Nova,NOVA GROUP,x",
            "D,Echo Echo Delta Moon,e.com,Echo,ECHO SOUNDS,x",
            "E,Zeta Group,z.com,zeta,FAST LANE CO,x"])) + ").split(chr(10))",
          ["VERIFIED: Red Blue Green Gold", "NOT VERIFIED: Inc LLC", "NOT VERIFIED: Nova Inc. Partners",
           "NOT VERIFIED: Echo Echo Delta Moon", "VERIFIED: Zeta Group"],
          label="exactly half passes; nothing left is a mismatch; 'Inc.' stays a word; distinct words; col4 counts"),
        T(5, f"result = verification_codes({KYC_EX[4]!r}).split(chr(10))",
          ["VERIFIED: Pawsome Pets Inc.", "ERROR_MISSING_FIELDS: Bean Bliss Coffee", "ERROR_INVALID_LENGTH: Short Name",
           "ERROR_GENERIC_NAME: Generic Store", "ERROR_NAME_MISMATCH: Mismatched Corp"], label="example from the statement"),
        T(5, "data = " + repr(_kyc([
            "A,,a.com,x,SHOP,x",
            "B,Bold Shop,b.com,Bold,SHOP,x",
            "C,Calm Corp,c.com,Calm,THE RETAIL HOUSE,x",
            "D,Dune Corp,d.com,Dune,DUNE CORP,x",
            "E,Elm Corp,e.com,Elm,ELM"])) + "\n"
             "result = [verification_codes(data).split(chr(10)), validate_businesses(data).split(chr(10))]",
          [["ERROR_MISSING_FIELDS:", "ERROR_INVALID_LENGTH: Bold Shop", "ERROR_GENERIC_NAME: Calm Corp",
            "VERIFIED: Dune Corp", "ERROR_MISSING_FIELDS: Elm Corp"],
           ["NOT VERIFIED:", "NOT VERIFIED: Bold Shop", "NOT VERIFIED: Calm Corp", "VERIFIED: Dune Corp",
            "NOT VERIFIED: Elm Corp"]],
          label="the first failed check wins; validate_businesses keeps its labels"),
    ],
}

PROBLEMS.append(KYC)

EDITORIALS["stripe-kyc-verification"] = [
    """
**What this part adds:** parse each account and verify it only if all 6 fields have text.

**How to spot it:** **a pipeline of row checks.** Every part adds one more check on the same
row, and the last part asks *which* check failed. Write one `check(fields)` that returns the
first failure (or `None`) from the start, and each part is one more `if`.

**Brute force:** nothing to speed up: one pass over the rows. The cost is in rewriting the
loop for every part; a single helper avoids that.

**Idea:** split each line on `,`, strip every field, and require `len(fields) == 6 and all(fields)`.
Print `VERIFIED` or `NOT VERIFIED` with col2.

**Walkthrough** the statement's example:

```text
BIZ001  6 fields, all filled          VERIFIED: Pawsome Pets Inc.
BIZ002  col4 and col5 empty           NOT VERIFIED: Bean Bliss Coffee
BIZ003  only col1                     NOT VERIFIED:          (empty name, no trailing space)
BIZ004  all filled                    VERIFIED: Tech Solutions
```

**Steps:**

1. `lines = csv_data.strip().splitlines()[1:]`, skipping blank lines.
2. `fields = [f.strip() for f in line.split(",")]`.
3. Fail if `len(fields) != 6 or not all(fields)`.
4. `f"{status}: {name}".rstrip()`; join with `"\\n"`.

**Complexity:** O(total characters).

**Pitfalls:**

- Not stripping, so `"   "` counts as filled.
- Crashing on a short row (`fields[4]` on 5 fields): check the count first.
- Printing the header row as an account.
- A trailing space after `NOT VERIFIED:` when the name is empty.
""",
    """
**What this part adds:** col5, stripped at both ends, must be 5 to 31 characters long.

**Idea:** one more check after the missing-fields one: `5 <= len(full) <= 31`. Spaces inside
the description count; the fields are already stripped.

**Walkthrough** the statement's example:

```text
BIZ001  "PAWSOME PETS INC"   16   pass
BIZ002  "Bean"                4   fail
BIZ003  "OAKRIDGE ... EMPORIUM" 50 fail
BIZ004  "ITCS"                4   fail
```

**Steps:** in `check`, after the empty-field test, `if not 5 <= len(full) <= 31: return failure`.

**Complexity:** unchanged.

**Pitfalls:**

- `<` instead of `<=` at either end (5 and 31 are allowed).
- Removing the spaces inside (`replace(" ", "")`): only the ends are stripped.
- Checking col4 or col6 instead of col5.
""",
    """
**What this part adds:** col5 must not contain a blocked generic term, ignoring case.

**Idea:** upper-case col5 once and test `any(term in upper for term in BLOCKED)`. The statement
says *contains*, so it's a substring test: `WORKSHOP` contains `SHOP`.

**Walkthrough** the statement's example:

```text
BIZ002  "ONLINE STORE"               contains ONLINE STORE   fail
BIZ003  "NORTHWEST INNOVATION TECH"  none                    pass
BIZ004  "SWEET DREAMS CREAMERY"      none (col6 "shop" ignored) pass
```

**Steps:** `BLOCKED = ("ONLINE STORE", ...)`; in `check`, after the length test, return the
failure if any term is in `full.upper()`.

**Complexity:** O(len(col5) × terms) per row.

**Pitfalls:**

- Splitting col5 into words and checking membership: two-word terms like `ONLINE STORE` can
  never match one word, and `WORKSHOP` wouldn't be caught.
- Upper-casing the terms but not the text (or the other way round).
- Checking col6 as well.
""",
    """
**What this part adds:** at least half of the name's distinct words must appear in col4 or col5,
after dropping `llc` and `inc`.

**Idea:** `_words(text)` returns the set of lower-cased words without `llc` / `inc`. The name
passes when `2 * len(name & (short | full)) >= len(name)` and the name isn't empty.

**Walkthrough** the statement's example:

```text
name                  name words               description words             matched
land water            {land, water}            {land, water}                 2 / 2
Acme Global Trading   {acme, global, trading}  {acme, xyz, enterprises}      1 / 3   fail
Maple Ridge Bakery    {maple, ridge, bakery}   {maple, ridge, bakery}        3 / 3
Innovation Labs Inc   {innovation, labs}       {labs, innovation, research}  2 / 2
```

**Steps:** build the three sets, intersect, compare with integers, return the failure.

**Complexity:** O(words) per row.

**Pitfalls:**

- Counting a repeated name word twice (`Echo Echo Delta Moon` has 3 distinct words, not 4).
- Dividing by zero for a name like `Inc LLC`: check for an empty set first.
- `matched / total > 0.5`: exactly half must pass.
- Comparing case-sensitively, or dropping `Inc.` with its period (only the exact words).
""",
    """
**What this part adds:** report the first failed check as an error code instead of a plain
`NOT VERIFIED`.

**Idea:** `check` already returns the first failure in order, so return a code
(`ERROR_MISSING_FIELDS`, …) instead of `True`. `verification_codes` prints `code or "VERIFIED"`;
`validate_businesses` prints `NOT VERIFIED` whenever `check` returns a code, so part 1–4
output doesn't change.

**Walkthrough** the statement's example:

```text
BIZ002  empty col4                    ERROR_MISSING_FIELDS
BIZ003  "SHRT" is 4                   ERROR_INVALID_LENGTH
BIZ004  "RETAIL"                      ERROR_GENERIC_NAME
BIZ005  0 of 2 name words             ERROR_NAME_MISMATCH
```

**Steps:** order the checks exactly as listed; one function returns the code; two thin
formatters use it.

**Complexity:** O(total characters).

**Pitfalls:**

- Collecting every failure and picking one at the end in the wrong order.
- Changing `validate_businesses`'s labels (its callers still expect `NOT VERIFIED`).
- A row with the wrong column count must still say `ERROR_MISSING_FIELDS`, not crash.

**Follow-ups:** fields with commas (use `csv.reader`, which handles quoted fields); whole-word
blocking with `re.search(r"\\\\bSHOP\\\\b", text, re.I)`; rules as data, a list of
`(code, predicate)` pairs so compliance can reorder them; streaming a large file line by line.
""",
]

DISCUSSION_ANSWERS["stripe-kyc-verification"] = [
    """
A plain `split(",")` turns `Smith, Jones and Co` into two fields, so the row has 7 columns and
fails as missing fields. Real CSV quotes such fields (`"Smith, Jones and Co"`), and the
standard library parses that:

```python
import csv, io

for row in csv.reader(io.StringIO(csv_data)):
    fields = [f.strip() for f in row]   # quoted commas stay inside one field
```

Say it out loud: "I'm splitting on commas because the statement says fields have none; with
quoted fields I'd switch to `csv.reader`." That shows you saw the risk without spending the
round on it, and asks the interviewer whether the input can contain quotes.
""",
    """
**Substring:** catches variants (`SHOPS`, `ESHOP`, `RETAILER`) and is what the statement's
"contains" says. It also blocks innocent words: `WORKSHOP`, `BISHOP`, `SHOPIFY CONSULTING`.

**Whole word:** `re.search(r"\\\\bSHOP\\\\b", text, re.IGNORECASE)` avoids those false positives,
but misses `SHOPS` unless you add plural forms, and multi-word terms need `\\\\s+` between words.

For a KYC check, a false positive means a human reviews the account (cheap); a false negative
lets a vague business through (riskier), so substring matching plus manual review is
defensible. Ask: "Should WORKSHOP be blocked?" and write the answer down as a test.
""",
    """
Make each rule data: a code and a predicate, checked in list order.

```python
RULES = [
    ("ERROR_MISSING_FIELDS", lambda f: len(f) != 6 or not all(f)),
    ("ERROR_INVALID_LENGTH", lambda f: not 5 <= len(f[4]) <= 31),
    ("ERROR_GENERIC_NAME", lambda f: any(t in f[4].upper() for t in BLOCKED)),
]

def check(fields):
    return next((code for code, failed in RULES if failed(fields)), None)
```

Reordering is editing the list; adding a rule is one entry. To change rules without a deploy,
keep the parameters (length limits, blocked terms, ignored words) in configuration, version
it, and record which version verified each account so a decision can be explained later.
""",
]
KYC["editorial"] = EDITORIALS["stripe-kyc-verification"]
KYC["discussion_answers"] = DISCUSSION_ANSWERS["stripe-kyc-verification"]


# ============================================================ store closing time
STORE_SOLUTION = '''def compute_penalty(log: str, closing_time: int) -> int:
    hours = log.split()
    if not 0 <= closing_time <= len(hours):
        return -1
    # open hours are [0, closing_time); closed hours are [closing_time, n)
    return hours[:closing_time].count("N") + hours[closing_time:].count("Y")


def get_closing_with_min_penalty(log: str) -> int:
    hours = log.split()
    penalty = hours.count("Y")              # closing at 0 misses every customer
    best, best_hour = penalty, 0
    for hour, seen in enumerate(hours, start=1):
        penalty += 1 if seen == "N" else -1     # that hour moves from closed to open
        if penalty < best:                      # strict: keep the earliest hour on ties
            best, best_hour = penalty, hour
    return best_hour


def get_all_closings(log: str) -> list[int]:
    stack, result = [], []
    for token in log.split():
        if token == "BEGIN":
            stack.append([])                    # a new store starts inside the current one
        elif token == "END":
            result.append(get_closing_with_min_penalty(" ".join(stack.pop())))
        else:
            stack[-1].append(token)             # an hour belongs to the innermost open store
    return result
'''

STORE_BRUTE = """
import random as _random

def _penalty(hours, c):
    return sum(h == "N" for h in hours[:c]) + sum(h == "Y" for h in hours[c:])

def _best(hours):
    scores = [_penalty(hours, c) for c in range(len(hours) + 1)]
    return scores.index(min(scores))           # index() finds the earliest minimum

def _all(tokens):
    # Recursive descent instead of a stack: returns (answers, position after END).
    out = []
    def block(i):                               # tokens[i] is just after a BEGIN
        own = []
        while tokens[i] != "END":
            if tokens[i] == "BEGIN":
                i = block(i + 1)
            else:
                own.append(tokens[i]); i += 1
        out.append(_best(own))
        return i + 1
    i = 0
    while i < len(tokens):
        i = block(i + 1)                        # every top-level token is a BEGIN
    return out

def _gen_blocks(rng, depth=0):
    parts = ["BEGIN"]
    for _ in range(rng.randint(0, 5)):
        if depth < 3 and rng.random() < .25:
            parts += _gen_blocks(rng, depth + 1)
        else:
            parts.append(rng.choice("YN"))
    return parts + ["END"]
"""

STORE = {
    "id": "stripe-store-closing",
    "title": "Store Closing Time Penalty",
    "difficulty": "Medium",
    "category": CATEGORY,
    "stage": "Phone screen",
    "tags": ["prefix sums", "strings", "stack", "parsing"],
    "entry": "get_all_closings",
    "mode": "script",
    "target_minutes": 45,
    "timeout": 30,
    "description": """
*A Stripe phone-screen question (senior SWE), in three parts. Part 2 is the same problem as
LeetCode 2483, Minimum Penalty for a Shop.*

A store logs, for each hour, whether any customer came: `"Y"` (yes) or `"N"` (no), separated
by spaces. Hour `i` is the `i`-th entry, counting from 0. If the store **closes at hour
`c`**, it is open for hours `0` to `c - 1` and closed from hour `c` to the end; `c` can be any
value from `0` (never opens) to `n` (open every logged hour).

The **penalty** for closing at `c`:

- **+1** for every hour the store is **open** and **no** customer comes (`N`), and
- **+1** for every hour the store is **closed** and a customer **does** come (`Y`).

```python
def compute_penalty(log: str, closing_time: int) -> int: ...
```

**Part 1:** return the penalty for closing at `closing_time`, or `-1` if `closing_time` is
outside `0..n`.

```text
compute_penalty("Y Y N Y", 0)  ->  3     closed all day: 3 customers missed
compute_penalty("Y Y N Y", 2)  ->  1     open 0-1 (no N), closed 2-3: one Y missed
compute_penalty("Y Y N Y", 4)  ->  1     open all day: one hour with no customer
compute_penalty("Y Y N Y", 5)  -> -1
```
""",
    "parts": [
        {
            "title": "Penalty for a closing time",
            "description": """
The log may be empty (`n = 0`, so only `closing_time = 0` is valid). Up to 100,000 hours.
""",
        },
        {
            "title": "Best closing time",
            "description": """
```python
def get_closing_with_min_penalty(log: str) -> int: ...
```

Return the closing time with the **minimum** penalty; if several tie, the **earliest**.

```text
"Y Y N Y":  penalties for closing at 0..4 are 3, 2, 1, 2, 1  ->  2
"N N N"  ->  0          "Y Y Y"  ->  3          ""  ->  0
```

Logs have up to 100,000 hours, so calling part 1 for every closing time (O(n²)) is too slow.
""",
        },
        {
            "title": "Many stores in one log",
            "description": """
```python
def get_all_closings(log: str) -> list[int]: ...
```

The log now holds several stores. Each store's hours sit between a `BEGIN` and its matching
`END`, and stores can be **nested**: a `BEGIN` inside a store starts a new store, and that inner
store's hours belong **only to it**, not to the store around it. Return each store's best
closing time (part 2), in the order the stores **end**.

The input is well-formed: `BEGIN` and `END` always match, and every `Y` / `N` is inside some
store. A store with no hours (`BEGIN END`) closes at 0.

```text
"BEGIN BEGIN BEGIN Y Y N Y END Y Y N N END Y N Y N END"

innermost store  Y Y N Y   ends first   ->  2
middle store     Y Y N N   ends second  ->  2
outer store      Y N Y N   ends last    ->  1     (penalties 2, 1, 2, 1, 2)

result: [2, 2, 1]
```

*Reports of this part differ on whether an outer store also counts its inner stores' hours;
this version doesn't. In the interview, ask.*
""",
        },
    ],
    "discussion": [
        "Why is the best closing time found in one pass, and how would you explain the running penalty to the interviewer?",
        "The log is a stream that never fits in memory and stores can nest deeply. What changes in part 3?",
        "Part 3's statement is ambiguous about nested hours. How would you handle that in the interview, and what would change if outer stores also count the inner hours?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `log.split()` splits on any whitespace and returns `[]` for an empty string; no need to
  special-case `""`.
- `list.count("N")` counts in C, fast; `hours[:c]` slices like `subList`, but copies.
- `for hour, seen in enumerate(hours, start=1):` gives the index too.
- A list is the stack: `stack.append(x)`, `stack.pop()`, `stack[-1]` to peek (`Deque.push` /
  `pop` / `peek`).
- `scores.index(min(scores))` is the earliest minimum, if you build the whole list.
""",
    "starter": '''def compute_penalty(log: str, closing_time: int) -> int:
    pass


def get_closing_with_min_penalty(log: str) -> int:
    pass


def get_all_closings(log: str) -> list[int]:
    pass
''',
    "solution": STORE_SOLUTION,
    "tests": [
        T(1, 'result = [compute_penalty("Y Y N Y", c) for c in range(5)]', [3, 2, 1, 2, 1],
          label="example: every closing time"),
        T(1, 'result = [compute_penalty("Y Y N Y", -1), compute_penalty("Y Y N Y", 5), compute_penalty("", 0), compute_penalty("", 1)]',
          [-1, -1, 0, -1], label="out of range is -1; an empty log only closes at 0"),
        T(1, 'result = [compute_penalty("N N N", 3), compute_penalty("N N N", 0), compute_penalty("Y", 1), compute_penalty("  Y   N ", 1)]',
          [3, 0, 0, 0], label="all N; one hour; extra spaces"),
        T(1, textwrap.dedent("""
            log = " ".join("Y" if i % 3 else "N" for i in range(100_000))
            result = [compute_penalty(log, 0), compute_penalty(log, 50_000), compute_penalty(log, 100_000)]
        """), [66666, 16667 + 33333, 33334], label="100,000 hours", time_limit_ms=2000),
        T(2, 'result = [get_closing_with_min_penalty(s) for s in ["Y Y N Y", "N N N", "Y Y Y", ""]]',
          [2, 0, 3, 0], label="examples"),
        T(2, 'result = [get_closing_with_min_penalty(s) for s in ["Y N Y N", "N Y", "Y N N Y Y Y N N N"]]',
          [1, 0, 6], label="ties keep the earliest hour"),
        T(2, textwrap.dedent("""
            log = " ".join(["Y"] * 60_000 + ["N"] * 40_000)
            log2 = " ".join(["N"] * 50_000 + ["Y"] * 50_000)
            result = [get_closing_with_min_penalty(log), get_closing_with_min_penalty(log2)]
        """), [60000, 0], label="100,000 hours: one pass, not part 1 at every hour", time_limit_ms=1500),
        T(2, STORE_BRUTE + textwrap.dedent("""
            rng = _random.Random(3)
            bad = []
            for _ in range(500):
                hours = [rng.choice("YN") for _ in range(rng.randint(0, 12))]
                if get_closing_with_min_penalty(" ".join(hours)) != _best(hours):
                    bad.append(" ".join(hours))
            result = bad[:3]
        """), [], label="randomized against trying every closing time"),
        T(3, 'result = get_all_closings("BEGIN BEGIN BEGIN Y Y N Y END Y Y N N END Y N Y N END")', [2, 2, 1],
          label="example from the statement"),
        T(3, 'result = [get_all_closings("BEGIN Y Y END BEGIN N N END"), get_all_closings("BEGIN END"), get_all_closings("")]',
          [[2, 0], [0], []], label="stores one after another; an empty store; an empty log"),
        T(3, 'result = get_all_closings("BEGIN Y BEGIN N END Y BEGIN END N END")', [0, 0, 2],
          label="the outer store's hours continue after an inner store ends (Y Y N -> 2)"),
        T(3, textwrap.dedent("""
            log = " ".join(["BEGIN"] * 5_000 + ["Y", "N"] + ["END", "Y"] * 4_999 + ["END"])
            result = get_all_closings(log)
            result = [len(result), result[0], result[1], result[-1]]
        """), [5000, 1, 1, 1], label="5,000 nested stores (deep nesting, no recursion limit)", time_limit_ms=3000),
        T(3, STORE_BRUTE + textwrap.dedent("""
            rng = _random.Random(9)
            bad = []
            for _ in range(300):
                tokens = []
                for _ in range(rng.randint(0, 3)):
                    tokens += _gen_blocks(rng)
                if get_all_closings(" ".join(tokens)) != _all(tokens):
                    bad.append(" ".join(tokens))
            result = bad[:3]
        """), [], label="randomized nested logs against a recursive parser"),
    ],
}

PROBLEMS.append(STORE)

EDITORIALS["stripe-store-closing"] = [
    """
**What this part adds:** count the penalty for one closing time: `N`s before it plus `Y`s from
it on, or `-1` if it's out of range.

**How to spot it:** **prefix sums over a binary string.** Each closing time splits the log into
an open prefix and a closed suffix; the penalty counts one letter in each. Part 2 then asks for
the best split, which is the classic "best split point" scan.

**Brute force:** for part 1 the direct count is already right: O(n). The brute force matters
in part 2, where calling this for every closing time is O(n²).

**Idea:** `hours = log.split()`; check `0 <= closing_time <= len(hours)`; return
`hours[:c].count("N") + hours[c:].count("Y")`.

**Walkthrough** `"Y Y N Y"`:

```text
hour        0  1  2  3
log         Y  Y  N  Y

close at 2: open 0-1 -> Y Y (no N: 0)    closed 2-3 -> N Y (one Y: 1)    penalty 1
close at 0: open none (0)                closed 0-3 -> three Y (3)       penalty 3
close at 4: open 0-3 -> one N (1)        closed none (0)                 penalty 1
```

**Steps:**

1. Split on whitespace.
2. Return `-1` unless `0 <= closing_time <= n` (`n` itself is allowed).
3. Count `N` in the open hours and `Y` in the closed hours.

**Complexity:** O(n).

**Pitfalls:**

- Iterating over the raw string, so the spaces count as hours.
- `closing_time < n` instead of `<= n`: closing after the last hour is valid.
- Counting the closing hour itself as open: the store is closed **at** hour `c`.
""",
    """
**What this part adds:** find the earliest closing time with the minimum penalty, in one pass.

**Idea:** start at closing time 0, where the penalty is the number of `Y`s. Moving the closing
time from `c` to `c + 1` moves hour `c` from closed to open: if it was a `Y`, that customer is
no longer missed (−1); if it was an `N`, it's now an empty open hour (+1). Track the minimum,
replacing it only on a **strictly** smaller penalty so ties keep the earliest hour.

**Walkthrough** `"Y Y N Y"`:

```text
close at   0   1   2   3   4
hour moved     Y   Y   N   Y
change        -1  -1  +1  -1
penalty    3   2   1   2   1
best       0   1   2   2   2      (1 at hour 4 ties, so 2 stays)
```

**Steps:**

1. `penalty = hours.count("Y")`, `best_hour = 0`.
2. For `hour = 1..n`: adjust by hour `hour - 1`; if `penalty < best`, record it.
3. Return `best_hour`.

**Complexity:** O(n) time, O(n) for the split list (O(1) extra if you scan the string).

**Pitfalls:**

- `<=` when updating the best: returns the **latest** tie, not the earliest.
- Calling part 1 for every hour: O(n²), about 10¹⁰ steps at 100,000 hours. (The reported hint
  does exactly this; say why you're not, then do the one-pass version.)
- Forgetting closing time `n`, after the last hour.
""",
    """
**What this part adds:** a log of many, possibly nested, stores between `BEGIN` and `END`;
return each store's best closing time in the order the stores end.

**Idea:** a stack of hour lists. `BEGIN` pushes an empty list; a `Y` or `N` goes on the top
list (the innermost store that's open); `END` pops the top list and runs part 2 on it. Because
`END` always closes the innermost store, the pops come out in exactly the order asked.

**Walkthrough** `"BEGIN BEGIN BEGIN Y Y N Y END Y Y N N END Y N Y N END"`:

```text
token       stack (top on the right)            output
BEGIN x3    [] [] []
Y Y N Y     [] [] [Y Y N Y]
END         [] []                                2     (best of Y Y N Y)
Y Y N N     [] [Y Y N N]
END         []                                   2
Y N Y N     [Y N Y N]
END                                              1
```

**Steps:**

1. For each token: `BEGIN` → push `[]`; `END` → pop and append part 2's answer; else append the
   hour to `stack[-1]`.
2. Return the answers.

**Complexity:** O(total tokens): every hour is pushed once and scanned once.

**Pitfalls:**

- Recursion for nesting: thousands of nested `BEGIN`s pass Python's recursion limit (1000);
  the explicit stack doesn't.
- Adding an inner store's hours to the outer store too (the other reading; ask first).
- Returning answers in `BEGIN` order: the outer store started first but ends last.
- Losing the outer store's hours that come **after** an inner store ends.

**Follow-ups:** the other reading of nesting (an outer store counts every hour inside it):
when you pop, also extend the new top list with the popped hours, and the walkthrough becomes
`[2, 6, ...]`. Streaming: keep only a running penalty, minimum and best hour per open store
(three ints) instead of the hours, so memory is O(depth). Validation: return an error for an
`END` with an empty stack or a `BEGIN` still open at the end, rather than crashing.
""",
]

DISCUSSION_ANSWERS["stripe-store-closing"] = [
    """
Moving the closing time one hour later changes exactly one hour's status: it was closed and
becomes open. Nothing else changes, so the penalty changes by exactly ±1:

```python
penalty = hours.count("Y")                 # close at 0
for hour, seen in enumerate(hours, start=1):
    penalty += 1 if seen == "N" else -1
```

Say it as "the penalty for closing at c + 1 is the penalty for c, adjusted by hour c". It's the
same idea as prefix sums: `penalty(c) = N's in [0, c) + Y's in [c, n)`, and both counts change
by one per step. Mention that it turns O(n²) into O(n), and that ties are kept by updating only
on a strictly smaller penalty.
""",
    """
Don't store the hours: each open store only needs its running penalty, its best penalty and
the best hour, plus how many hours it has seen. Part 2's scan works one hour at a time, except
that it starts from "the number of Y's", which you don't know yet. Fix that by tracking the
penalty **relative** to closing at 0: start at 0, add +1 for N and −1 for Y; the best hour is
where this relative value is smallest, because the true penalty is that value plus a constant
(the total Y count).

```python
stack.append([0, 0, 0, 0])                 # BEGIN: [relative, best, best_hour, hours_seen]
top = stack[-1]                            # an hour: update the innermost store
top[3] += 1
top[0] += 1 if token == "N" else -1
if top[0] < top[1]:
    top[1], top[2] = top[0], top[3]
emit(stack.pop()[2])                       # END
```

Memory is O(nesting depth) and the input can be read token by token from a stream.
""",
    """
Say the ambiguity out loud before coding: "Does an outer store include the hours of stores
nested inside it?" Show it on the example, where the two readings give different answers for
the middle store (`Y Y N N` alone gives 2; with the inner store's hours,
`Y Y N Y Y Y N N` gives 6). If the interviewer says "your choice", pick one, write it as a
comment at the top, and make the other easy to switch to.

With the stack, the other reading is one line: when a store ends, add its hours to the store
around it.

```python
hours = stack.pop()
result.append(get_closing_with_min_penalty(" ".join(hours)))
if stack:
    stack[-1].extend(hours)                # outer stores also count these hours
```

Asking this kind of question early is part of what the phone screen grades.
""",
]
STORE["editorial"] = EDITORIALS["stripe-store-closing"]
STORE["discussion_answers"] = DISCUSSION_ANSWERS["stripe-store-closing"]
