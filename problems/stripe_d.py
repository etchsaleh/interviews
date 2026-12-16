"""More Stripe phone-screen and onsite coding questions, from an older collection of reports.

Same live-round format as stripe_b.py: parts revealed one at a time, plain functions, your own
examples. Where the source prompt leaves a rule open, the statement here fixes it and says so.
"""
import textwrap

from problems.multipart import T

CATEGORY = "Stripe"
EDITORIALS = {}
DISCUSSION_ANSWERS = {}

CAPITAL_SOLUTION = '''def process_capital(lines: list[str]) -> list[str]:
    loans = {}                                    # (merchant_id, loan_id) -> outstanding cents

    def amount(text: str) -> int | None:
        text = text.strip()
        return int(text) if text.isascii() and text.isdigit() else None   # 0, 1, 2, ... or invalid

    for line in lines:
        action, sep, rest = line.partition(":")
        if not sep:
            continue                              # no "ACTION:" prefix
        fields = [field.strip() for field in rest.split(",")]
        action = action.strip()
        if action == "TRANSACTION_PROCESSED":
            if len(fields) != 4:
                continue
            merchant, loan, value, percent = fields[0], fields[1], amount(fields[2]), amount(fields[3])
            if value is None or percent is None or not 1 <= percent <= 100:
                continue
        elif action in ("CREATE_LOAN", "PAY_LOAN", "INCREASE_LOAN"):
            if len(fields) != 3:
                continue
            merchant, loan, value = fields[0], fields[1], amount(fields[2])
            if value is None:
                continue
        else:
            continue                              # unknown action
        if not merchant or not loan:
            continue
        key = (merchant, loan)
        if action == "CREATE_LOAN":
            if key not in loans:                  # an existing loan id is not reset
                loans[key] = value
        elif key not in loans:
            continue                              # paying or growing a loan that doesn't exist
        elif action == "INCREASE_LOAN":
            loans[key] += value
        else:
            repay = value if action == "PAY_LOAN" else value * percent // 100   # truncate cents
            loans[key] = max(0, loans[key] - repay)                             # never negative

    owed = {}
    for (merchant, _), balance in loans.items():
        owed[merchant] = owed.get(merchant, 0) + balance
    return [f"{merchant},{total}" for merchant, total in sorted(owed.items()) if total > 0]
'''

ACCEPT_SOLUTION = '''def parse_accept_language(header: str, supported: list[str]) -> list[str]:
    chosen, seen = [], set()                      # chosen: (tag, q), in matching order

    def add(tag: str, q: float) -> None:
        if tag not in seen:
            seen.add(tag)
            chosen.append((tag, q))

    for entry in (part.strip() for part in header.split(",")):
        if not entry:
            continue                              # an empty entry, e.g. a trailing comma
        tag, *params = [piece.strip() for piece in entry.split(";")]
        q = 1.0
        for param in params:
            if param.startswith("q="):
                q = float(param[2:])
        if tag == "*":                            # every supported tag not chosen yet
            for option in supported:
                add(option, q)
        elif "-" in tag:                          # a specific tag: exact match only
            if tag in supported:
                add(tag, q)
        else:                                     # a bare language: every variant of it
            for option in supported:
                if option == tag or option.startswith(tag + "-"):
                    add(option, q)
    chosen.sort(key=lambda tq: -tq[1])            # stable: equal weights keep their order
    return [tag for tag, _ in chosen]
'''

MUTUAL_SOLUTION = '''def has_mutual_pair_for_rank(wishlists: dict[str, list[str]], user: str, rank: int) -> bool:
    mine = wishlists.get(user, [])
    if not 0 <= rank < len(mine):
        return False
    theirs = wishlists.get(mine[rank], [])
    return rank < len(theirs) and theirs[rank] == user


def has_mutual_first_choice(wishlists: dict[str, list[str]], user: str) -> bool:
    return has_mutual_pair_for_rank(wishlists, user, 0)


def changed_pairings(wishlists: dict[str, list[str]], user: str, rank: int) -> list[str]:
    mine = wishlists.get(user, [])
    if not 1 <= rank < len(mine):
        return []                                 # nothing to bump (rank 0 is already first)

    def ranks_me_at(other: str, r: int) -> bool:
        theirs = wishlists.get(other, [])
        return r < len(theirs) and theirs[r] == user

    up, down = mine[rank], mine[rank - 1]         # up moves to rank - 1, down moves to rank
    changed = set()
    if ranks_me_at(up, rank) != ranks_me_at(up, rank - 1):
        changed.add(up)
    if ranks_me_at(down, rank - 1) != ranks_me_at(down, rank):
        changed.add(down)
    return sorted(changed)
'''

MONEY_SOLUTION = '''def balance_accounts(balances: dict[str, int], threshold: int = 100) -> list[tuple[str, str, int]] | None:
    if sum(balances.values()) < threshold * len(balances):
        return None                               # not enough money in total
    donors = [[name, amount - threshold] for name, amount in balances.items() if amount > threshold]
    transfers, d = [], 0
    for name, amount in balances.items():
        need = threshold - amount
        while need > 0:                           # the total check guarantees donors remain
            give = min(need, donors[d][1])
            transfers.append((donors[d][0], name, give))
            donors[d][1] -= give
            need -= give
            if donors[d][1] == 0:
                d += 1
    return transfers


def is_valid_plan(balances: dict[str, int], transfers: list[tuple[str, str, int]], threshold: int = 100) -> bool:
    current = dict(balances)
    for transfer in transfers:
        if len(transfer) != 3:
            return False
        source, target, amount = transfer
        if source not in current or target not in current or source == target:
            return False
        if type(amount) is not int or amount <= 0 or amount > current[source]:
            return False
        current[source] -= amount
        current[target] += amount
    return all(value >= threshold for value in current.values())
'''

# ============================================================ Stripe Capital
CAPITAL_EXAMPLE_2 = '''lines = [
    "CREATE_LOAN: acct_foobar,loan1,1000",
    "CREATE_LOAN: acct_foobar,loan2,2000",
    "CREATE_LOAN: acct_barfoo,loan1,3000",
    "TRANSACTION_PROCESSED: acct_foobar,loan1,100,1",
    "PAY_LOAN: acct_barfoo,loan1,1000",
    "INCREASE_LOAN: acct_foobar,loan2,1000",
]
result = process_capital(lines)'''

CAPITAL = {
    "id": "stripe-capital",
    "title": "Stripe Capital Loan Ledger",
    "difficulty": "Medium",
    "category": CATEGORY,
    "stage": "Phone screen",
    "tags": ["parsing", "hash map", "money", "simulation"],
    "entry": "process_capital",
    "mode": "script",
    "target_minutes": 45,
    "timeout": 30,
    "description": """
*A Stripe phone-screen question from older reports, in three parts.*

Stripe Capital lends merchants money. Instead of interest over time, Stripe charges a fixed fee
up front, and the merchant pays the loan back by hand or through a share of each future sale.
You're writing the bookkeeping.

```python
def process_capital(lines: list[str]) -> list[str]: ...
```

Each line is an action: the action name, a colon and a space, then comma-separated fields in
the order below. Fields may have spaces around them (`merchant1, loan1, 1000`). Money is in
**US cents**, as integers (`1000` is $10.00).

After all the lines, return one `"merchant_id,outstanding"` string per merchant that **still owes
money** (the total over all its loans), sorted by merchant id. Merchants that owe nothing are
left out.

- A merchant may have several loans. **Loan ids are unique per merchant only**: `acct_a`'s
  `loan1` and `acct_b`'s `loan1` are different loans.
- A loan's balance **never goes negative**: an overpayment is ignored past zero.

*The original prompt reads the lines from stdin and prints the result; here they come in as a
list and go back as a list.*
""",
    "parts": [
        {
            "title": "Create and pay loans",
            "description": """
| Action | Fields | Effect |
|---|---|---|
| `CREATE_LOAN` | merchant_id, loan_id, amount | a new loan of `amount` cents |
| `PAY_LOAN` | merchant_id, loan_id, amount | pays `amount` off that loan |

```text
CREATE_LOAN: acct_foobar,loan1,5000
PAY_LOAN: acct_foobar,loan1,1000          ->  ["acct_foobar,4000"]
```

*The prompt this comes from has `PAY_LOAN: acct_foobar,loan,1000` in this example, a typo for
`loan1` (the expected output only works with `loan1`).*
""",
        },
        {
            "title": "Repayment from transactions",
            "description": """
| Action | Fields | Effect |
|---|---|---|
| `TRANSACTION_PROCESSED` | merchant_id, loan_id, amount, repayment_percentage | `repayment_percentage`% of `amount` pays down that loan |

`repayment_percentage` is an integer from 1 to 100. **Truncate** the repayment to whole cents
(433.64 cents repays 433).

```text
CREATE_LOAN: acct_foobar,loan1,5000
CREATE_LOAN: acct_foobar,loan2,5000
TRANSACTION_PROCESSED: acct_foobar,loan1,500,10      10% of 500 = 50
TRANSACTION_PROCESSED: acct_foobar,loan2,500,1       1% of 500 = 5
                                                  ->  ["acct_foobar,9945"]
```
""",
        },
        {
            "title": "Increase a loan, and invalid actions",
            "description": """
| Action | Fields | Effect |
|---|---|---|
| `INCREASE_LOAN` | merchant_id, loan_id, amount | adds `amount` to that loan |

```text
CREATE_LOAN: acct_foobar,loan1,1000
CREATE_LOAN: acct_foobar,loan2,2000
CREATE_LOAN: acct_barfoo,loan1,3000
TRANSACTION_PROCESSED: acct_foobar,loan1,100,1       1 cent
PAY_LOAN: acct_barfoo,loan1,1000
INCREASE_LOAN: acct_foobar,loan2,1000
                                   ->  ["acct_barfoo,2000", "acct_foobar,3999"]
```

The prompt also says to "handle invalid API actions appropriately". Here, an invalid line is
**ignored** (it changes nothing). A line is invalid when:

- the action is unknown, or there's no `:`;
- it has the wrong number of fields, or an empty merchant or loan id;
- an amount isn't a non-negative integer (`-5`, `12.5`, `ten`), or the percentage isn't 1 to 100;
- `PAY_LOAN`, `INCREASE_LOAN` or `TRANSACTION_PROCESSED` names a loan that doesn't exist;
- `CREATE_LOAN` names a loan that **already exists** for that merchant (even one paid off):
  the existing loan is kept as it is.

*The prompt gives one example (paying off a loan that doesn't exist) and leaves unparsable
input "as you see fit", so the other rules are this version's choices; in the interview, say
which you picked.*
""",
        },
    ],
    "discussion": [
        "Why store a loan's balance in integer cents rather than dollars as floats, and where exactly does truncation happen?",
        "The prompt says to handle invalid actions 'appropriately'. What are the options (ignore, raise, log, report), and which would you pick for a real ledger?",
        "Stripe charges a fixed fee instead of interest. How would you add the fee, and what would change if a transaction's repayment were split across all of a merchant's loans?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- A tuple is a ready-made composite key: `loans[(merchant, loan)]`, no `merchant + "|" + loan`
  string building and no nested `Map<String, Map<String, Integer>>`.
- `line.partition(":")` splits once and never throws: `(before, ":", after)`, or
  `(line, "", "")` when there's no colon.
- `//` is floor division on ints; for non-negative values it's the truncation you want.
  `int(500 * 0.1)` goes through a float: avoid it for money.
- `sorted(d.items())` sorts by key, then value; strings compare like `String.compareTo`.
- `text.isdigit()` is also true for `"²"`; `text.isascii() and text.isdigit()` is the strict check.
""",
    "starter": '''def process_capital(lines: list[str]) -> list[str]:
    pass
''',
    "solution": CAPITAL_SOLUTION,
    "tests": [
        T(1, 'result = process_capital(["CREATE_LOAN: acct_foobar,loan1,5000", "PAY_LOAN: acct_foobar,loan1,1000"])',
          ["acct_foobar,4000"], label="example"),
        T(1, textwrap.dedent("""
            result = process_capital([
                "CREATE_LOAN: m2, loan1, 700",
                "CREATE_LOAN: m1, loan1, 500",
                "CREATE_LOAN: m1, loan2, 250",
                "PAY_LOAN: m2, loan1, 100",
            ])
        """), ["m1,750", "m2,600"], label="spaces around fields; several loans add up; sorted by merchant"),
        T(1, textwrap.dedent("""
            result = process_capital([
                "CREATE_LOAN: m1,loan1,500",
                "CREATE_LOAN: m2,loan1,300",
                "PAY_LOAN: m1,loan1,900",
                "CREATE_LOAN: m3,loan1,0",
            ])
        """), ["m2,300"], label="overpaying stops at 0; merchants owing nothing are left out"),
        T(1, 'result = [process_capital([]), process_capital(["CREATE_LOAN: b,l,1", "CREATE_LOAN: B,l,2", "CREATE_LOAN: a,l,3"])]',
          [[], ["B,2", "a,3", "b,1"]], label="no lines; ids are case-sensitive and sort like strings"),
        T(1, textwrap.dedent("""
            lines = [f"CREATE_LOAN: m{i % 1000:04d},loan{i // 1000},1000" for i in range(50_000)]
            lines += [f"PAY_LOAN: m{i % 1000:04d},loan{i // 1000},400" for i in range(50_000)]
            result = process_capital(lines)
            result = [len(result), result[0], result[-1]]
        """), [1000, "m0000,30000", "m0999,30000"], label="100,000 lines", time_limit_ms=3000),
        T(2, textwrap.dedent("""
            result = process_capital([
                "CREATE_LOAN: acct_foobar,loan1,5000",
                "CREATE_LOAN: acct_foobar,loan2,5000",
                "TRANSACTION_PROCESSED: acct_foobar,loan1,500,10",
                "TRANSACTION_PROCESSED: acct_foobar,loan2,500,1",
            ])
        """), ["acct_foobar,9945"], label="example"),
        T(2, textwrap.dedent("""
            result = process_capital([
                "CREATE_LOAN: m,a,10000",
                "TRANSACTION_PROCESSED: m,a,4364,10",
                "TRANSACTION_PROCESSED: m,a,99,1",
                "TRANSACTION_PROCESSED: m,a,199,50",
            ])
        """), ["m,9465"], label="truncate each repayment: 436.4 -> 436, 0.99 -> 0, 99.5 -> 99"),
        T(2, textwrap.dedent("""
            result = process_capital([
                "CREATE_LOAN: m,a,300",
                "CREATE_LOAN: m,b,300",
                "TRANSACTION_PROCESSED: m,a,1000,100",
                "TRANSACTION_PROCESSED: m,b,1000,25",
            ])
        """), ["m,50"], label="a transaction repays only its own loan, never below 0"),
        T(3, CAPITAL_EXAMPLE_2, ["acct_barfoo,2000", "acct_foobar,3999"], label="example"),
        T(3, textwrap.dedent("""
            result = process_capital([
                "CREATE_LOAN: m,a,500",
                "PAY_LOAN: m,a,500",
                "INCREASE_LOAN: m,a,200",
                "CREATE_LOAN: m,a,9999",
            ])
        """), ["m,200"], label="a paid-off loan still exists: it can grow, and can't be created again"),
        T(3, textwrap.dedent("""
            result = process_capital([
                "CREATE_LOAN: m,a,1000",
                "PAY_LOAN: m,nope,100",
                "PAY_LOAN: other,a,100",
                "INCREASE_LOAN: m,nope,100",
                "TRANSACTION_PROCESSED: m,nope,1000,10",
                "REFUND_LOAN: m,a,100",
                "PAY_LOAN m,a,100",
                "",
            ])
        """), ["m,1000"], label="loans that don't exist, unknown actions, no colon, blank lines"),
        T(3, textwrap.dedent("""
            result = process_capital([
                "CREATE_LOAN: m,a,1000",
                "PAY_LOAN: m,a,-5",
                "PAY_LOAN: m,a,12.5",
                "PAY_LOAN: m,a,ten",
                "PAY_LOAN: m,a",
                "PAY_LOAN: m,a,1,2",
                "PAY_LOAN: ,a,100",
                "TRANSACTION_PROCESSED: m,a,1000,0",
                "TRANSACTION_PROCESSED: m,a,1000,101",
                "TRANSACTION_PROCESSED: m,a,1000",
                "CREATE_LOAN: m,,500",
                "CREATE_LOAN: m,b,-1",
            ])
        """), ["m,1000"], label="bad amounts, percentages, field counts and empty ids"),
        T(3, textwrap.dedent("""
            import random as _random
            rng = _random.Random(7)
            ok = True
            for _ in range(300):
                model, lines = {}, []
                for _ in range(rng.randint(0, 25)):
                    m, l, v = rng.choice("xyz"), rng.choice("ab"), rng.randint(0, 900)
                    act = rng.choice(["CREATE_LOAN", "PAY_LOAN", "INCREASE_LOAN", "TRANSACTION_PROCESSED"])
                    if act == "TRANSACTION_PROCESSED":
                        p = rng.randint(1, 100)
                        lines.append(f"{act}: {m},{l},{v},{p}")
                        if (m, l) in model:
                            model[(m, l)] = max(0, model[(m, l)] - v * p // 100)
                    else:
                        lines.append(f"{act}: {m}, {l}, {v}")
                        if act == "CREATE_LOAN":
                            model.setdefault((m, l), v)
                        elif (m, l) in model:
                            model[(m, l)] = model[(m, l)] + v if act == "INCREASE_LOAN" else max(0, model[(m, l)] - v)
                totals = {}
                for (m, _), v in model.items():
                    totals[m] = totals.get(m, 0) + v
                want = [f"{m},{v}" for m, v in sorted(totals.items()) if v > 0]
                if process_capital(lines) != want:
                    ok = False
            result = ok
        """), True, label="randomized against a simple model"),
    ],
}

EDITORIALS["stripe-capital"] = [
    """
**What this part adds:** parse `ACTION: a, b, c` lines, keep a balance per loan, and report
each merchant's total, sorted, leaving out merchants at 0.

**How to spot it:** a **command log replayed into a dictionary**, the same shape as most Stripe
phone screens. The work is careful parsing and a good key, not an algorithm.

**Brute force:** there isn't a slower approach worth naming; the trap is the data model.
Keying loans by `loan_id` alone merges two merchants' `loan1`.

**Idea:** one dict keyed by `(merchant_id, loan_id)` holding the outstanding cents. At the end,
sum per merchant, sort, and skip zeros.

**Walkthrough** the example:

```text
line                                    loans
CREATE_LOAN: acct_foobar,loan1,5000     {(acct_foobar, loan1): 5000}
PAY_LOAN: acct_foobar,loan1,1000        {(acct_foobar, loan1): 4000}
totals: acct_foobar -> 4000             ["acct_foobar,4000"]
```

**Steps:**

1. `action, _, rest = line.partition(":")`; fields are `rest.split(",")`, each stripped.
2. `CREATE_LOAN` stores the amount; `PAY_LOAN` subtracts with `max(0, ...)`.
3. Sum per merchant, `sorted(...)`, keep totals above 0, format `f"{m},{total}"`.

**Complexity:** O(L + M log M) for L lines and M merchants.

**Pitfalls:**

- `split(": ")` with a fixed space breaks on `ACTION:merchant` and on extra spaces; strip
  instead.
- Forgetting to strip each field: `" loan1"` is a different key.
- Printing merchants that owe 0 (the Java answer this comes from does).
""",
    """
**What this part adds:** a transaction repays `percentage`% of its amount from one loan,
truncated to whole cents.

**Idea:** `repay = amount * percentage // 100`. Multiply first, then floor-divide: every value
is a non-negative integer, so `//` truncates exactly, with no float involved. Then the same
`max(0, balance - repay)` as a payment.

**Walkthrough:**

```text
TRANSACTION_PROCESSED: m,a,4364,10    4364 * 10 // 100 = 436    (436.4 truncated)
TRANSACTION_PROCESSED: m,a,99,1       99 * 1 // 100   = 0       (0.99 truncated)
TRANSACTION_PROCESSED: m,a,199,50     199 * 50 // 100 = 99      (99.5 truncated)
```

**Steps:**

1. Parse four fields; the fourth is the percentage.
2. `repay = amount * percent // 100`, then pay it off like `PAY_LOAN`.

**Complexity:** O(1) per line.

**Pitfalls:**

- `amount * (percent / 100)` goes through a float: `100 * (29 / 100)` is
  `28.999999999999996`, which truncates to 28 instead of 29.
- `amount // 100 * percent` truncates before multiplying: 199 → 1 × 50 = 50, not 99.
- `round()` instead of truncation: `round(99.5)` is 100 (and Python rounds halves to even).
""",
    """
**What this part adds:** `INCREASE_LOAN`, and a precise rule for invalid lines: ignore them.

**Idea:** validate before acting. Parse the line into `(action, fields)`; check the field count
for that action, that every amount is a plain non-negative integer and the percentage is
1–100; then check existence: `CREATE_LOAN` needs the loan **absent**, everything else needs
it **present**. Anything that fails is skipped, so one bad line never corrupts the ledger.

**Walkthrough** the example:

```text
CREATE_LOAN x3                     foobar/loan1 1000, foobar/loan2 2000, barfoo/loan1 3000
TRANSACTION_PROCESSED foobar loan1 100 * 1 // 100 = 1  -> 999
PAY_LOAN barfoo loan1 1000         -> 2000
INCREASE_LOAN foobar loan2 1000    -> 3000
totals: acct_barfoo 2000, acct_foobar 999 + 3000 = 3999
```

**Steps:**

1. A helper `amount(text)` returns an int for `text.isascii() and text.isdigit()`, else `None`.
2. Look the action up in a table of field counts; skip unknown actions and wrong counts.
3. Skip empty ids, bad amounts, bad percentages, then the existence rules.
4. Apply the action.

**Complexity:** O(L + M log M), unchanged.

**Pitfalls:**

- `int(text)` accepts `"-5"` and `" 7 "`, and raises on `"12.5"`: validate first, or catch
  `ValueError` **and** check the sign.
- Letting `CREATE_LOAN` overwrite an existing loan resets a debt the merchant still owes.
- Deleting a loan when it reaches 0: then `INCREASE_LOAN` on it is wrongly invalid.
- Validating with `try/except Exception` around the whole line hides real bugs; keep the
  checks explicit.

**Follow-ups:** report invalid lines (line number and reason) instead of silently skipping;
apply the fixed fee at creation (`amount * (100 + fee_pct) // 100`); spread a transaction's
repayment over all of a merchant's loans (oldest first, or proportionally, and say where the
leftover cent goes); make the ledger append-only with an event log, so a balance can be
rebuilt for any past time.
""",
]

DISCUSSION_ANSWERS["stripe-capital"] = [
    """
Integer cents make every operation exact: adding, subtracting and comparing never drift, and
`== 0` really means paid off. Floats can't represent most decimal amounts (`0.1 + 0.2 !=
0.3`), so a balance can end at `0.00000001` and a merchant who paid everything still "owes".

Truncation happens in exactly one place: when a transaction's share is computed,
`amount * percent // 100`, multiplying first so no precision is lost before the division.
Everything else is already whole cents. If the business wanted rounding instead, you'd say
which (half up, or half to even, which is Python's `round`) and use `decimal.Decimal` with an
explicit rounding mode, never `round()` on a float.
""",
    """
The options:

- **Ignore** the line (this version): the ledger stays consistent and processing continues,
  but the caller never learns something was wrong.
- **Raise** an exception: loud and simple, but one bad line in a batch stops everything after it.
- **Collect errors**: process what's valid and return or log the rejected lines with a reason
  (`line 7: PAY_LOAN for unknown loan m/loan9`).
- **Reject the whole batch** atomically if any line is invalid.

For a real ledger I'd validate every line, apply only valid ones, and record each rejection
with its reason somewhere durable (an error list in the response, plus a log line), so an
operator can fix and replay it. Money must never be silently lost: an ignored repayment means
a merchant is charged twice in effect. In the interview, say the choice out loud and make it a
single function (`validate(line) -> error | None`) so it's easy to change.
""",
    """
A fixed fee: at `CREATE_LOAN`, the amount owed is principal plus fee, for example
`amount * (100 + fee_percent) // 100`, or a flat fee field. Keep principal and fee as separate
fields if reports need them; repayments usually go to the fee or the principal first by
policy, so ask.

Splitting a transaction across loans needs a rule:

```python
def repay_all(loans: list[int], repay: int) -> list[int]:   # oldest loan first
    out = []
    for balance in loans:
        take = min(balance, repay)
        out.append(balance - take)
        repay -= take
    return out
```

Proportional splitting has to place the leftover cents (largest remainder, or the oldest loan),
so the parts always add up to exactly the withheld amount. Either way the loans need an order
(creation order, kept in a list or by a sequence number), which the dict-of-balances model
doesn't have yet.
""",
]
CAPITAL["editorial"] = EDITORIALS["stripe-capital"]
CAPITAL["discussion_answers"] = DISCUSSION_ANSWERS["stripe-capital"]

# ============================================================ Accept-Language
ACCEPT = {
    "id": "stripe-accept-language",
    "title": "Accept-Language Header Parser",
    "difficulty": "Easy",
    "category": CATEGORY,
    "stage": "Phone screen",
    "tags": ["strings", "parsing", "HTTP", "ordering"],
    "entry": "parse_accept_language",
    "mode": "script",
    "target_minutes": 40,
    "timeout": 30,
    "description": """
*A Stripe phone-screen question, in four parts: the first three from older reports, the
fourth (quality weights) from a 2025 report. The prompt asks you to show it works with tests,
either in an existing framework or one you write.*

In an HTTP request, the `Accept-Language` header lists the languages the client would like,
most preferred first, as comma-separated **language tags**:
`Accept-Language: en-US, fr-CA, fr-FR` means English as spoken in the US first, then French as
spoken in Canada, then French as spoken in France.

Our server supports some languages. Write

```python
def parse_accept_language(header: str, supported: list[str]) -> list[str]: ...
```

that returns the supported tags that work for the request, **most preferred first**. Each tag
appears **at most once** in the result. Tags match exactly, case included. Entries in the
header may have spaces around them; empty entries (`"en-US, , fr-FR"`) are skipped.
""",
    "parts": [
        {
            "title": "Exact tags",
            "description": """
Every tag in the header is specific (`en-US`). Return the ones in `supported`, in the
header's order.

```python
parse_accept_language("en-US, fr-CA, fr-FR", ["fr-FR", "en-US"])  ->  ["en-US", "fr-FR"]
parse_accept_language("fr-CA, fr-FR", ["en-US", "fr-FR"])         ->  ["fr-FR"]
parse_accept_language("en-US", ["en-US", "fr-CA"])                ->  ["en-US"]
```
""",
        },
        {
            "title": "Language without a region",
            "description": """
A tag with no region, like `en`, means **any variant** of that language: it matches every
supported tag that is `en` itself or starts with `en-`, in the order of `supported`. Tags
already in the result aren't added again.

```python
parse_accept_language("en", ["en-US", "fr-CA", "fr-FR"])         ->  ["en-US"]
parse_accept_language("fr", ["en-US", "fr-CA", "fr-FR"])         ->  ["fr-CA", "fr-FR"]
parse_accept_language("fr-FR, fr", ["en-US", "fr-CA", "fr-FR"])  ->  ["fr-FR", "fr-CA"]
```
""",
        },
        {
            "title": "Wildcard",
            "description": """
`*` means "all other languages": every supported tag not already in the result, in the order
of `supported`.

```python
parse_accept_language("en-US, *", ["en-US", "fr-CA", "fr-FR"])      ->  ["en-US", "fr-CA", "fr-FR"]
parse_accept_language("fr-FR, fr, *", ["en-US", "fr-CA", "fr-FR"])  ->  ["fr-FR", "fr-CA", "en-US"]
```

""",
        },
        {
            "title": "Quality weights",
            "description": """
An entry may carry a **quality weight**: `tag;q=value`, with `value` from 0 to 1 (spaces
around `;` are allowed). An entry without `q` has weight 1.

- Match tags exactly as in parts 1 to 3. Each supported tag takes the weight of the header
  entry that **first** matched it.
- Then order the result by weight, **highest first**. Equal weights keep the order from
  parts 1 to 3 (a stable sort).
- `q=0` tags are **kept, last** (this report's rule; see the first discussion question for the
  standard's rule).

```python
parse_accept_language("fr-FR;q=1, fr-CA;q=0, fr;q=0.5", ["fr-FR", "fr-CA", "fr-BG"])
->  ["fr-FR", "fr-BG", "fr-CA"]               fr-CA matched first, at 0
parse_accept_language("fr-FR;q=1, fr-CA;q=0, *;q=0.5", ["fr-FR", "fr-CA", "fr-BG", "en-US"])
->  ["fr-FR", "fr-BG", "en-US", "fr-CA"]
parse_accept_language("en;q=0.8, fr;q=0.9, de;q=0.7", ["en-US", "fr-FR", "de-DE"])
->  ["fr-FR", "en-US", "de-DE"]
```
""",
        },
    ],
    "discussion": [
        "The HTTP standard (RFC 9110) says q=0 means 'not acceptable', but this prompt keeps those tags last. How would you implement the standard's rule, and which would you ship?",
        "Language tags are case-insensitive in HTTP. What would you change to match 'EN-us' with 'en-US', and what would you return?",
        "How did you test this, and which cases would you write before the interviewer asks?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `[part.strip() for part in header.split(",")]` is `Arrays.stream(header.split(",")).map(String::trim)`.
- `tag.startswith("fr-")` is `startsWith`; `"-" in tag` is `contains`.
- A `set` beside the result list gives O(1) "already added?" while the list keeps the order;
  `dict.fromkeys(items)` is an insertion-ordered set in one line.
- `for option in supported if ...` doesn't exist: write a plain loop or a comprehension.
""",
    "starter": '''def parse_accept_language(header: str, supported: list[str]) -> list[str]:
    pass
''',
    "solution": ACCEPT_SOLUTION,
    "tests": [
        T(1, textwrap.dedent("""
            result = [
                parse_accept_language("en-US, fr-CA, fr-FR", ["fr-FR", "en-US"]),
                parse_accept_language("fr-CA, fr-FR", ["en-US", "fr-FR"]),
                parse_accept_language("en-US", ["en-US", "fr-CA"]),
            ]
        """), [["en-US", "fr-FR"], ["fr-FR"], ["en-US"]], label="examples"),
        T(1, textwrap.dedent("""
            result = [
                parse_accept_language("de-DE, ja-JP", ["en-US"]),
                parse_accept_language("", ["en-US"]),
                parse_accept_language("en-US", []),
                parse_accept_language("  fr-FR ,en-US  ", ["en-US", "fr-FR"]),
                parse_accept_language("en-US, , fr-FR,", ["fr-FR", "en-US"]),
            ]
        """), [[], [], [], ["fr-FR", "en-US"], ["en-US", "fr-FR"]],
          label="nothing matches; empty header or list; spaces; empty entries"),
        T(1, 'result = [parse_accept_language("en-US, fr-FR, en-US", ["en-US", "fr-FR"]), parse_accept_language("en-us", ["en-US"])]',
          [["en-US", "fr-FR"], []], label="a tag listed twice appears once; case matters"),
        T(2, textwrap.dedent("""
            supported = ["en-US", "fr-CA", "fr-FR"]
            result = [
                parse_accept_language("en", supported),
                parse_accept_language("fr", supported),
                parse_accept_language("fr-FR, fr", supported),
            ]
        """), [["en-US"], ["fr-CA", "fr-FR"], ["fr-FR", "fr-CA"]], label="examples"),
        T(2, textwrap.dedent("""
            supported = ["en-GB", "fr-FR", "en", "en-US", "fra-FR"]
            result = [
                parse_accept_language("en", supported),
                parse_accept_language("fr", supported),
                parse_accept_language("en-US, en, fr", supported),
                parse_accept_language("es", supported),
            ]
        """), [["en-GB", "en", "en-US"], ["fr-FR"], ["en-US", "en-GB", "en", "fr-FR"], []],
          label="supported order; a bare supported tag; 'fr' doesn't match 'fra-FR'"),
        T(3, textwrap.dedent("""
            supported = ["en-US", "fr-CA", "fr-FR"]
            result = [
                parse_accept_language("en-US, *", supported),
                parse_accept_language("fr-FR, fr, *", supported),
            ]
        """), [["en-US", "fr-CA", "fr-FR"], ["fr-FR", "fr-CA", "en-US"]], label="examples"),
        T(3, textwrap.dedent("""
            supported = ["en-US", "fr-CA", "fr-FR"]
            result = [
                parse_accept_language("*", supported),
                parse_accept_language("*, fr-FR", supported),
                parse_accept_language("de, *, *", supported),
                parse_accept_language("*", []),
            ]
        """), [["en-US", "fr-CA", "fr-FR"], ["en-US", "fr-CA", "fr-FR"], ["en-US", "fr-CA", "fr-FR"], []],
          label="wildcard alone, first, or twice"),
        T(3, textwrap.dedent("""
            supported = [f"l{i}-R{j}" for i in range(300) for j in range(10)]
            header = ", ".join([f"l{i}" for i in range(299, -1, -1)] + ["*"])
            out = parse_accept_language(header, supported)
            result = [len(out), out[0], out[10], out[-1]]
        """), [3000, "l299-R0", "l298-R0", "l0-R9"], label="3,000 supported tags", time_limit_ms=3000),
        T(4, textwrap.dedent("""
            result = [
                parse_accept_language("fr-FR;q=1, fr-CA;q=0, fr;q=0.5", ["fr-FR", "fr-CA", "fr-BG"]),
                parse_accept_language("fr-FR;q=1, fr-CA;q=0, *;q=0.5", ["fr-FR", "fr-CA", "fr-BG", "en-US"]),
                parse_accept_language("en;q=0.8, fr;q=0.9, de;q=0.7", ["en-US", "fr-FR", "de-DE"]),
            ]
        """), [["fr-FR", "fr-BG", "fr-CA"], ["fr-FR", "fr-BG", "en-US", "fr-CA"], ["fr-FR", "en-US", "de-DE"]],
          label="examples"),
        T(4, textwrap.dedent("""
            supported = ["en-US", "fr-FR", "de-DE", "es-ES"]
            result = [
                parse_accept_language("de-DE;q=0.5, en-US, fr-FR ; q=0.5, es-ES;q=1.0", supported),
                parse_accept_language("en-US;q=0.2, *;q=0.9", supported),
                parse_accept_language("fr;q=0.3, fr-FR;q=0.9", supported),
                parse_accept_language("en-US;q=0.001, es-ES;q=0.01", supported),
            ]
        """), [["en-US", "es-ES", "de-DE", "fr-FR"], ["fr-FR", "de-DE", "es-ES", "en-US"], ["fr-FR"], ["es-ES", "en-US"]],
          label="no q is 1; ties keep order; spaces around ';'; the first match sets the weight"),
        T(4, textwrap.dedent("""
            result = [
                parse_accept_language("en-US, fr-CA, fr-FR", ["fr-FR", "en-US"]),
                parse_accept_language("fr-FR, fr, *", ["en-US", "fr-CA", "fr-FR"]),
                parse_accept_language("*;q=0", ["en-US", "fr-FR"]),
            ]
        """), [["en-US", "fr-FR"], ["fr-FR", "fr-CA", "en-US"], ["en-US", "fr-FR"]],
          label="headers without weights behave as before; q=0 tags are kept"),
    ],
}

EDITORIALS["stripe-accept-language"] = [
    """
**What this part adds:** keep the header's tags that the server supports, in header order.

**How to spot it:** **filter one list by membership in another, keeping the first list's
order.** The order comes from the header (the client's preference), membership from
`supported`.

**Brute force:** for each header tag, scan the supported list: O(h·s). Fine at these sizes, but
a set makes it O(h + s) and reads just as clearly.

**Idea:** split the header on commas, strip each tag, skip empties, and keep tags found in
`set(supported)`, adding each only once.

**Walkthrough** `"en-US, fr-CA, fr-FR"` with `["fr-FR", "en-US"]`:

```text
tag     in supported?   result
en-US   yes             [en-US]
fr-CA   no              [en-US]
fr-FR   yes             [en-US, fr-FR]
```

**Steps:**

1. `tags = [t.strip() for t in header.split(",")]`.
2. For each non-empty tag in `supported` and not already added: append it.

**Complexity:** O(h + s).

**Pitfalls:**

- Returning in `supported`'s order: the client's preference decides.
- Splitting on `", "`: breaks on `"en-US,fr-FR"` and on extra spaces.
- `"".split(",")` is `[""]`, not `[]`: skip empty tags.
""",
    """
**What this part adds:** a bare language (`fr`) expands to every supported variant, in
`supported` order, without repeats.

**Idea:** branch on the tag's shape. A tag containing `-` is specific: exact match as before. A
bare tag matches each supported option equal to it or starting with `tag + "-"`. An
insertion-ordered "seen" set keeps each tag once, so a specific tag earlier in the header keeps
its earlier position.

**Walkthrough** `"fr-FR, fr"` with `["en-US", "fr-CA", "fr-FR"]`:

```text
tag     matches              added          result
fr-FR   fr-FR                fr-FR          [fr-FR]
fr      fr-CA, fr-FR         fr-CA (fr-FR seen)   [fr-FR, fr-CA]
```

**Steps:**

1. Keep `result` and `seen`; an `add(tag)` helper appends only new tags.
2. Specific tag: `add` if supported. Bare tag: `add` every option that is the tag or starts
   with `tag + "-"`.

**Complexity:** O(h·s) in the worst case (each bare tag scans `supported`); precompute
`{language: [variants]}` for O(h + s).

**Pitfalls:**

- `option.startswith(tag)` without the dash: `fr` would match `fra-FR`.
- Adding `fr-FR` twice when both `fr-FR` and `fr` appear.
- Removing used tags from a shared map while iterating it (the Java solution's approach) is
  easy to get wrong; a `seen` set is simpler.
""",
    """
**What this part adds:** `*` adds every supported tag not chosen yet, in `supported` order.

**Idea:** one more branch: `*` calls `add` on every supported option. Because `add` skips tags
already seen, the wildcard naturally means "all **other** languages", and a second `*` adds
nothing.

**Walkthrough** `"fr-FR, fr, *"`:

```text
tag     added                   result
fr-FR   fr-FR                   [fr-FR]
fr      fr-CA                   [fr-FR, fr-CA]
*       en-US (others seen)     [fr-FR, fr-CA, en-US]
```

**Steps:**

1. Check `tag == "*"` first, before the dash check.
2. `for option in supported: add(option)`.

**Complexity:** O(h·s) worst case, O(h + s) with the per-language map and a single pass for
`*` (it can only add each tag once overall).

**Pitfalls:**

- Treating `*` as a bare language and looking for options starting with `*-`.
- Expanding `*` to tags in header order or sorted order: it's the server's list order.

**Follow-ups:** quality weights (part 4). Case-insensitive matching: compare `tag.lower()`
but return the server's spelling. Returning just the best tag, or a default when nothing
matches.
""",
    """
**What this part adds:** `;q=value` weights, and the result sorted by weight.

**How to spot it:** **match first, then a stable sort by a key**. The part 3 loop doesn't
change; each chosen tag just carries the weight of the entry that chose it.

**Idea:** split each entry on `;`: the first piece is the tag, a piece starting with `q=` is
the weight (default 1.0). Store `(tag, q)` pairs in matching order, then
`pairs.sort(key=lambda tq: -tq[1])`. Python's sort is stable, so equal weights keep the
matching order.

**Walkthrough** `"fr-FR;q=1, fr-CA;q=0, *;q=0.5"` with `[fr-FR, fr-CA, fr-BG, en-US]`:

```text
entry        adds                 pairs
fr-FR;q=1    fr-FR                (fr-FR, 1)
fr-CA;q=0    fr-CA                (fr-CA, 0)
*;q=0.5      fr-BG, en-US         (fr-BG, .5) (en-US, .5)
sorted by -q: fr-FR, fr-BG, en-US, fr-CA
```

**Complexity:** O(h·s + s log s).

**Pitfalls:**

- Sorting the header entries by weight before matching: changes which entry matches first
  (`fr;q=0.3, fr-FR;q=0.9` would give fr-FR 0.9 instead of 0.3).
- `sorted(..., reverse=True)` on `(q, tag)` pairs: equal weights then sort by tag name,
  descending. Sort on the weight alone.
- `float("1.0 ")` works, but `"q = 0.5"` needs the strip.

**Follow-ups:** the standard's rule for `q=0` (exclude, even from `*`) and its "more specific
tag wins" rule; case-insensitive matching that returns the server's spelling; returning just
the best tag, or a default when nothing matches.
""",
]

DISCUSSION_ANSWERS["stripe-accept-language"] = [
    """
In RFC 9110, `q=0` means "not acceptable": that tag must be **excluded**, even if a wildcard
would otherwise add it (`fr-CA;q=0, *` means "anything but fr-CA"). This prompt instead keeps
q=0 tags at the end, so a client never gets nothing back. For the standard's rule, weigh the
entries first and remember the excluded tags so `*` doesn't bring them back:

```python
def weighted(header: str) -> list[tuple[str, float]]:
    out = []
    for entry in filter(None, (e.strip() for e in header.split(","))):
        tag, _, params = entry.partition(";")
        q = 1.0
        if params.strip().startswith("q="):
            q = float(params.strip()[2:])
        out.append((tag.strip(), q))
    return sorted(out, key=lambda tq: -tq[1])   # sorted is stable: ties keep header order
```

Then run the part 3 logic over the sorted tags, skipping q=0 ones (the standard also says a
more specific tag's weight wins over a broader one, which a first-match rule doesn't do).
Validate q (0 to 1, at most three decimals) or ignore malformed entries, and say which. For a
real server I'd follow the standard and fall back to a default language when nothing is
left; in the interview, implement what the prompt says and mention the difference.
""",
    """
HTTP compares language tags case-insensitively (`EN-us` and `en-US` are the same tag). Match
on a normalized key but return the server's own spelling, because that's what the server will
use to pick content:

```python
by_key = {}
for option in supported:
    by_key.setdefault(option.lower(), option)   # first spelling wins if two differ in case
tag_key = tag.lower()
```

The bare-language check becomes `key == tag_key or key.startswith(tag_key + "-")`. Mention it
in the interview as a known simplification of the exact-match version, and ask whether the
supported list is already normalized; if it is, normalize only the header.
""",
    """
I'd keep a table of cases and loop over it after every change, because the interviewer
reveals parts one at a time and earlier behaviour must keep working:

```python
cases = [
    (("en-US, fr-CA, fr-FR", ["fr-FR", "en-US"]), ["en-US", "fr-FR"]),
    (("fr-FR, fr", ["en-US", "fr-CA", "fr-FR"]), ["fr-FR", "fr-CA"]),
    (("fr-FR, fr, *", ["en-US", "fr-CA", "fr-FR"]), ["fr-FR", "fr-CA", "en-US"]),
]
for args, want in cases:
    got = parse_accept_language(*args)
    assert got == want, (args, got, want)
```

The cases worth adding unprompted: no matches, an empty header (`"".split(",")` gives
`[""]`), irregular spaces, a tag listed twice, a specific tag and its bare language together
(no duplicate), `fr` not matching `fra-FR`, and `*` first, last and twice.
""",
]
ACCEPT["editorial"] = EDITORIALS["stripe-accept-language"]
ACCEPT["discussion_answers"] = DISCUSSION_ANSWERS["stripe-accept-language"]

# ============================================================ mutual rank
MUTUAL_DATA = '''WISHLISTS = {
    "a": ["c", "d"],
    "b": ["d", "a", "c"],
    "c": ["a", "b"],
    "d": ["c", "a", "b"],
}
'''

MUTUAL = {
    "id": "stripe-mutual-rank",
    "title": "Mutually Ranked Apartment Swaps",
    "difficulty": "Medium",
    "category": CATEGORY,
    "stage": "Phone screen",
    "tags": ["hash map", "lists", "incremental updates"],
    "entry": "changed_pairings",
    "mode": "script",
    "target_minutes": 40,
    "timeout": 30,
    "description": """
*A phone-screen question from an older collection of Stripe reports, in three parts.*

A vacation-rental service lets users swap apartments for a week. Each user keeps an
**ordered** wishlist of other users' apartments: position 0 is their first choice. You're
writing part of the code that finds pairs of users who'd like to swap with each other.

```python
wishlists = {
    "a": ["c", "d"],
    "b": ["d", "a", "c"],
    "c": ["a", "b"],
    "d": ["c", "a", "b"],
}
```

Two users are a **mutually ranked pair at rank `r`** when each has the other at position `r`
of their wishlist. A user may be missing from `wishlists` (treat their list as empty), and
lists have different lengths.
""",
    "parts": [
        {
            "title": "Mutual first choice",
            "description": """
```python
def has_mutual_first_choice(wishlists: dict[str, list[str]], user: str) -> bool: ...
```

Return whether `user` and the user they ranked first each have the other as first choice.

```text
has_mutual_first_choice(wishlists, "a")  ->  True     a's first is c, c's first is a
has_mutual_first_choice(wishlists, "b")  ->  False    b's first is d, d's first is c
```
""",
        },
        {
            "title": "Any rank",
            "description": """
```python
def has_mutual_pair_for_rank(wishlists: dict[str, list[str]], user: str, rank: int) -> bool: ...
```

Return whether `user` and the user at position `rank` of their wishlist are each other's
choice **at that same rank**. Return `False` when `rank` is outside `user`'s list. Then
rewrite `has_mutual_first_choice` to call this with rank 0.

```text
has_mutual_pair_for_rank(wishlists, "a", 0)  ->  True     a and c
has_mutual_pair_for_rank(wishlists, "a", 1)  ->  True     a and d are each other's second choice
has_mutual_pair_for_rank(wishlists, "a", 2)  ->  False    a has no third choice
```
""",
        },
        {
            "title": "Which pairings change",
            "description": """
The most common operation is **bumping** one wishlist entry up: the entry at position `rank`
swaps places with the entry at `rank - 1`. Before running it, the system wants to know which
pairings it would affect.

```python
def changed_pairings(wishlists: dict[str, list[str]], user: str, rank: int) -> list[str]: ...
```

Return the users whose mutually-ranked status **with `user`** would change (gain or lose) if
`user`'s entry at `rank` were bumped up, **sorted**. Don't modify `wishlists`. If there's
nothing to bump (`rank` is 0 or outside the list), return `[]`.

```text
changed_pairings(wishlists, "d", 1)  ->  ["a"]   d becomes [a, c, b]: a and d were mutual
                                                  second choices, and no longer are
changed_pairings(wishlists, "b", 2)  ->  ["c"]   b becomes [d, c, a]: b and c become
                                                  mutual second choices
changed_pairings(wishlists, "b", 1)  ->  []      b becomes [a, d, c]: nothing changes
```
""",
        },
    ],
    "discussion": [
        "Why does a bump only ever affect two users, and how would you prove your changed_pairings is right without trusting the reasoning?",
        "The network has millions of users and bumps happen constantly. How would you keep the set of mutually ranked pairs up to date?",
        "What should happen with bad input: a user ranking themselves, a duplicate entry in a wishlist, or a wishlist naming a user who doesn't exist?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `wishlists.get(user, [])` is `getOrDefault(user, List.of())`: no `containsKey` dance.
- `0 <= rank < len(lst)` is a chained comparison, one bounds check.
- `a, b = b, a` swaps; `lst[i], lst[i - 1] = lst[i - 1], lst[i]` swaps two entries in place.
- `copy = {k: list(v) for k, v in wishlists.items()}` copies the dict **and** its lists;
  `dict(wishlists)` would share the lists.
- `sorted(set_of_names)` returns a new sorted list.
""",
    "starter": '''def has_mutual_first_choice(wishlists: dict[str, list[str]], user: str) -> bool:
    pass


def has_mutual_pair_for_rank(wishlists: dict[str, list[str]], user: str, rank: int) -> bool:
    pass


def changed_pairings(wishlists: dict[str, list[str]], user: str, rank: int) -> list[str]:
    pass
''',
    "solution": MUTUAL_SOLUTION,
    "tests": [
        T(1, MUTUAL_DATA + 'result = [has_mutual_first_choice(WISHLISTS, u) for u in "abcd"]',
          [True, False, True, False], label="examples, and c and d"),
        T(1, 'result = [has_mutual_first_choice({"a": []}, "a"), has_mutual_first_choice({"a": ["z"]}, "a"), has_mutual_first_choice({}, "q"), has_mutual_first_choice({"x": ["y"], "y": ["x"]}, "y")]',
          [False, False, False, True], label="empty list; first choice has no list; unknown user"),
        T(2, MUTUAL_DATA + 'result = [has_mutual_pair_for_rank(WISHLISTS, "a", 0), has_mutual_pair_for_rank(WISHLISTS, "a", 1), has_mutual_pair_for_rank(WISHLISTS, "a", 2), has_mutual_pair_for_rank(WISHLISTS, "a", -1)]',
          [True, True, False, False], label="examples; rank outside the list"),
        T(2, MUTUAL_DATA + 'result = [[has_mutual_pair_for_rank(WISHLISTS, u, r) for r in range(3)] for u in "abcd"]',
          [[True, True, False], [False, False, False], [True, False, False], [False, True, False]],
          label="every user at every rank"),
        T(2, 'result = [has_mutual_pair_for_rank({"x": ["p", "y"], "y": ["x"]}, "x", 1), has_mutual_pair_for_rank({"x": ["p", "y"], "y": ["q", "x"]}, "x", 1)]',
          [False, True], label="the other user's list is too short at that rank"),
        T(3, MUTUAL_DATA + 'result = [changed_pairings(WISHLISTS, "d", 1), changed_pairings(WISHLISTS, "b", 2), changed_pairings(WISHLISTS, "b", 1)]',
          [["a"], ["c"], []], label="examples"),
        T(3, MUTUAL_DATA + textwrap.dedent("""
            before = {k: list(v) for k, v in WISHLISTS.items()}
            out = [changed_pairings(WISHLISTS, "a", 0), changed_pairings(WISHLISTS, "a", 2), changed_pairings(WISHLISTS, "zz", 1)]
            result = [out, WISHLISTS == before]
        """), [[[], [], []], True], label="nothing to bump; wishlists unchanged"),
        T(3, 'result = changed_pairings({"u": ["x", "y"], "x": ["p", "u"], "y": ["u"]}, "u", 1)', ["x", "y"],
          label="both users change: y gains first choice, x loses second (sorted)"),
        T(3, textwrap.dedent("""
            import random as _random

            def _mutual_set(w, user):
                return {w[user][r] for r in range(len(w.get(user, [])))
                        if r < len(w.get(w[user][r], [])) and w[w[user][r]][r] == user}

            rng = _random.Random(5)
            bad = []
            for _ in range(400):
                names = list("abcdef")
                w = {}
                for n in names:
                    others = [m for m in names if m != n]
                    rng.shuffle(others)
                    w[n] = others[:rng.randint(0, 5)]
                user = rng.choice(names)
                rank = rng.randint(-1, 6)
                snapshot = {k: list(v) for k, v in w.items()}
                got = changed_pairings(w, user, rank)
                want = []
                if 1 <= rank < len(w[user]):
                    after = {k: list(v) for k, v in w.items()}
                    after[user][rank], after[user][rank - 1] = after[user][rank - 1], after[user][rank]
                    want = sorted(_mutual_set(w, user) ^ _mutual_set(after, user))
                if got != want or w != snapshot:
                    bad.append((w, user, rank, got, want))
            result = len(bad)
        """), 0, label="randomized: compare mutual pairs before and after a real swap"),
    ],
}

EDITORIALS["stripe-mutual-rank"] = [
    """
**What this part adds:** check whether a user and their first choice rank each other first.

**How to spot it:** **two dictionary lookups and a comparison**: follow the user's first choice
to that user's list and look back. Parts 2 and 3 generalise the same check, so write it to
take a rank from the start.

**Brute force:** scanning every user's list for pairs is O(total entries); only two lists
matter, so it's O(1).

**Idea:** `other = wishlists[user][0]`, then check `wishlists[other][0] == user`, guarding
empty or missing lists.

**Walkthrough** the example:

```text
a: first is c;  c: first is a   -> True
b: first is d;  d: first is c   -> False
```

**Steps:**

1. `mine = wishlists.get(user, [])`; if empty, `False`.
2. `theirs = wishlists.get(mine[0], [])`; return `bool(theirs) and theirs[0] == user`.

**Complexity:** O(1).

**Pitfalls:**

- `wishlists[other]` raises `KeyError` for a user with no wishlist; use `.get(..., [])`.
- Indexing `[0]` on an empty list raises `IndexError`.
""",
    """
**What this part adds:** the same check at any rank, and part 1 rewritten on top of it.

**Idea:** `other = mine[rank]` when `0 <= rank < len(mine)`; mutual when `other`'s list is long
enough and `theirs[rank] == user`. Then `has_mutual_first_choice` is one line: rank 0. The
interviewer asked for that refactor on purpose: it shows you remove duplication rather than
copy the function.

**Walkthrough** user `a` (`["c", "d"]`):

```text
rank 0: other c, c's list [a, b], c[0] = a          -> True
rank 1: other d, d's list [c, a, b], d[1] = a       -> True
rank 2: a has no third choice                       -> False
```

**Steps:**

1. Bounds-check `rank` against the user's list.
2. Bounds-check it against the other user's list, then compare.

**Complexity:** O(1).

**Pitfalls:**

- Negative ranks: `mine[-1]` is the **last** entry in Python, not an error. Check `0 <= rank`.
- Checking whether the other user ranks you **anywhere**: it must be the same rank.
""",
    """
**What this part adds:** predict which users' mutual status with `user` changes when the entry
at `rank` moves up one place.

**Idea:** a bump only moves two entries: `up = mine[rank]` goes to `rank - 1`, and
`down = mine[rank - 1]` goes to `rank`. Every other position, and every other user's list, is
unchanged, so only `up` and `down` can change status. For each, compare "ranks me at my old
position" with "ranks me at my new position": status changes exactly when those differ.

**Walkthrough** `changed_pairings(w, "b", 2)`, b = `[d, a, c]`:

```text
up = c (rank 2 -> 1)     c's list [a, b]:  c[2]? none -> not mutual before
                                           c[1] = b   -> mutual after      changed
down = a (rank 1 -> 2)   a's list [c, d]:  a[1] = d   -> not mutual before
                                           a[2]? none -> not mutual after  same
result ["c"]
```

**Steps:**

1. If not `1 <= rank < len(mine)`: return `[]`.
2. `ranks_me_at(other, r)`: `r < len(theirs) and theirs[r] == user`.
3. Add `up` if `ranks_me_at(up, rank) != ranks_me_at(up, rank - 1)`; add `down` if
   `ranks_me_at(down, rank - 1) != ranks_me_at(down, rank)`.
4. Return them sorted.

**Complexity:** O(1); no copying and no mutation.

**Pitfalls:**

- Actually swapping the entries in `wishlists` to find out: the caller's data changes.
  If you simulate, copy the lists (`dict(wishlists)` shares them).
- Checking only the moved-up user: the moved-down user can lose (or gain) status too.
- Recomputing every pair in the network: correct but O(total entries) for a change that
  touches two users.

**Follow-ups:** apply the bump and keep a set of mutual pairs up to date incrementally (update
just these two); bump by more than one place (every entry between the old and new positions
shifts, so check each); a user removing an entry.
""",
]

DISCUSSION_ANSWERS["stripe-mutual-rank"] = [
    """
Mutual status for the pair (user, X) depends only on two facts: where X sits in user's list,
and where user sits in X's list. A bump changes only user's list, and only two positions in
it, so only the two users at those positions can have a different status. Everyone else is
at the same position as before.

To check it without trusting the argument, compare against brute force on random inputs:
compute the set of user's mutual partners before, apply the swap to a **copy**, compute it
after, and the symmetric difference is the answer:

```python
def partners(w, user):
    return {x for r, x in enumerate(w.get(user, []))
            if r < len(w.get(x, [])) and w[x][r] == user}

after = {k: list(v) for k, v in w.items()}
after[user][rank], after[user][rank - 1] = after[user][rank - 1], after[user][rank]
assert changed_pairings(w, user, rank) == sorted(partners(w, user) ^ partners(after, user))
```

Run a few hundred random wishlists, including short lists and missing users.
""",
    """
Store the wishlists as lists plus a position index, `pos[user][other] = rank`, so "does X rank
me at r" is O(1) even for long lists. Keep the mutual pairs in a set of
`(min(u, v), max(u, v), rank)` tuples.

On each bump, compute the changed pairings as in part 3 (O(1)), apply the swap, update the
position index for the two moved entries, and add or remove those pairs from the set. The
matching job then reads the set instead of scanning everyone.

At millions of users this lives in a database: wishlists as rows `(user, rank, other)`, an
index on `(other, user)` for the reverse lookup, and the bump plus the pair updates in one
transaction, so the pair table never disagrees with the wishlists. If bumps for the same user
can race, serialize them per user (row lock or a per-user queue).
""",
    """
Decide and validate at the boundary, then keep the core functions simple:

- **Ranking yourself**: reject it when the wishlist is saved; a user can't swap with
  themselves. If it slips through, `has_mutual_pair_for_rank` would report the user as
  mutual with themselves, which is wrong, so the check is worth having.
- **Duplicates**: reject them, or keep the first occurrence. With duplicates, "the entry at
  rank r" is still well defined, but a user could appear mutual at two ranks.
- **Unknown users**: treat their wishlist as empty (as here) so lookups never crash, and
  report the dangling reference, since it probably means a deleted account whose entries
  should be cleaned up.

In the interview, say the assumption out loud ("I'll assume wishlists are valid: no self or
duplicate entries") and offer a `validate(wishlists)` function rather than scattering checks.
""",
]
MUTUAL["editorial"] = EDITORIALS["stripe-mutual-rank"]
MUTUAL["discussion_answers"] = DISCUSSION_ANSWERS["stripe-mutual-rank"]

# ============================================================ money transfer
MONEY_CHECK = '''def _check(balances, plan, threshold=100):
    if plan is None:
        return "None"
    current = dict(balances)
    for t in plan:
        if not (isinstance(t, (tuple, list)) and len(t) == 3):
            return f"not a (from, to, amount) triple: {t!r}"
        source, target, amount = t
        if source not in current or target not in current or source == target:
            return f"bad accounts: {t!r}"
        if type(amount) is not int or amount <= 0:
            return f"amount must be a positive int: {t!r}"
        if amount > current[source]:
            return f"{source} sends more than it has: {t!r}"
        current[source] -= amount
        current[target] += amount
    low = sorted(k for k, v in current.items() if v < threshold)
    return "ok" if not low else f"still below {threshold}: {low}"
'''

MONEY = {
    "id": "stripe-money-transfer",
    "title": "Move Money Between Accounts",
    "difficulty": "Medium",
    "category": CATEGORY,
    "stage": "Onsite coding",
    "tags": ["greedy", "two pointers", "money", "validation"],
    "entry": "balance_accounts",
    "mode": "script",
    "target_minutes": 40,
    "timeout": 30,
    "description": """
*An onsite coding question from an older collection of Stripe reports, in two parts.*

Stripe moves money between its bank accounts so that none falls below a minimum balance, for
operational and regulatory reasons (enough funds to pay users, and users' funds kept apart
from Stripe's own). There are at most 500 accounts; some are above the minimum and some below.

```python
def balance_accounts(balances: dict[str, int], threshold: int = 100) -> list[tuple[str, str, int]] | None: ...
```

Return a list of transfers `(from_account, to_account, amount)` that, applied in order, leaves
**every** account with at least `threshold`. *"We are not looking for the optimal solution,
but a working one"*: any valid plan passes. Each amount must be a positive integer and an
account can't send more than it holds at that moment.

```text
balances = {"AU": 80, "US": 140, "MX": 110, "SG": 120, "FR": 70}

one valid answer:
("US", "AU", 20)      AU 80 -> 100
("US", "FR", 20)      FR 70 -> 90
("MX", "FR", 10)      FR 90 -> 100
```

If it's impossible (the total is less than `threshold` × the number of accounts), return
`None`. If every account is already at the threshold, return `[]`.

*The tests check your plan by applying it, not by comparing it to one answer.*
""",
    "parts": [
        {
            "title": "A working plan",
            "description": """
Balances are integers (cents, or whole units). Up to 500 accounts.
""",
        },
        {
            "title": "Check a plan",
            "description": """
The reverse question: someone hands you a plan.

```python
def is_valid_plan(balances: dict[str, int], transfers: list[tuple[str, str, int]], threshold: int = 100) -> bool: ...
```

Return `True` if applying the transfers in order is valid **and** leaves every account at
`threshold` or more. A transfer is valid when it's a triple, both accounts exist and differ,
the amount is a positive `int`, and the sender has at least that much **at that moment**.
Don't modify `balances`.

```text
is_valid_plan(balances, [("US", "AU", 20), ("US", "FR", 20), ("MX", "FR", 10)])  ->  True
is_valid_plan(balances, [("US", "AU", 20)])                                       ->  False   FR still 70
is_valid_plan(balances, [("US", "FR", 30), ("SG", "AU", 20), ("XX", "AU", 1)])    ->  False   XX doesn't exist
```

*The source's follow-ups also ask whether a plan is "best effort" when the minimum can't be
reached, and for the plan with the fewest transfers; see the discussion questions.*
""",
        },
    ],
    "discussion": [
        "The follow-up asks for the fewest transfers. Why is that hard in general, and what would you do with 500 accounts?",
        "If the accounts can't all reach the minimum, what should 'best effort' mean, and how would you check a plan against it?",
        "These are real bank transfers. What changes when a transfer can fail halfway through the plan, or takes a day to settle?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `dict` keeps insertion order, so `balances.items()` walks accounts in the order given.
- `sum(balances.values())` totals in one call.
- A list of small lists (`[[name, surplus], ...]`) is a mutable record; a tuple isn't.
- Return `None` for "impossible" and annotate it: `-> list[...] | None` (Python 3.10+).
- `type(x) is int` rejects `True` (a `bool` is an `int` subclass), where `isinstance` wouldn't.
""",
    "starter": '''def balance_accounts(balances: dict[str, int], threshold: int = 100) -> list[tuple[str, str, int]] | None:
    pass


def is_valid_plan(balances: dict[str, int], transfers: list[tuple[str, str, int]], threshold: int = 100) -> bool:
    pass
''',
    "solution": MONEY_SOLUTION,
    "tests": [
        T(1, MONEY_CHECK + textwrap.dedent("""
            balances = {"AU": 80, "US": 140, "MX": 110, "SG": 120, "FR": 70}
            plan = balance_accounts(dict(balances))
            result = _check(balances, plan)
        """), "ok", label="example (any valid plan)"),
        T(1, MONEY_CHECK + textwrap.dedent("""
            result = [
                balance_accounts({"A": 100, "B": 250}),
                balance_accounts({"A": 50, "B": 120}),
                balance_accounts({}),
                _check({"A": 0, "B": 200}, balance_accounts({"A": 0, "B": 200})),
            ]
        """), [[], None, [], "ok"], label="already fine; impossible; no accounts; exactly enough"),
        T(1, MONEY_CHECK + textwrap.dedent("""
            balances = {"low1": 10, "rich": 1000, "low2": 99, "mid": 100, "low3": 0}
            r1 = _check(balances, balance_accounts(dict(balances)))
            b2 = {"a": 1, "b": 199, "c": 1, "d": 199}
            r2 = _check(b2, balance_accounts(dict(b2), 100))
            b3 = {"x": 5, "y": 15, "z": 40}
            r3 = _check(b3, balance_accounts(dict(b3), threshold=20), threshold=20)
            result = [r1, r2, r3]
        """), ["ok", "ok", "ok"], label="one rich account; exactly enough in total; another threshold"),
        T(1, MONEY_CHECK + textwrap.dedent("""
            import random as _random
            rng = _random.Random(11)
            problems = []
            for _ in range(300):
                n = rng.randint(1, 12)
                b = {f"acct{i}": rng.randint(0, 250) for i in range(n)}
                plan = balance_accounts(dict(b))
                possible = sum(b.values()) >= 100 * n
                verdict = _check(b, plan)
                if (possible and verdict != "ok") or (not possible and plan is not None):
                    problems.append((b, plan, verdict))
            result = problems[:2]
        """), [], label="randomized: every plan is applied and checked"),
        T(1, MONEY_CHECK + textwrap.dedent("""
            b = {f"r{i}": 0 for i in range(250)}
            b.update({f"d{i}": 200 for i in range(250)})
            plan = balance_accounts(dict(b))
            result = [_check(b, plan), len(plan) <= 1000]
        """), ["ok", True], label="500 accounts", time_limit_ms=2000),
        T(2, textwrap.dedent("""
            balances = {"AU": 80, "US": 140, "MX": 110, "SG": 120, "FR": 70}
            result = [
                is_valid_plan(balances, [("US", "AU", 20), ("US", "FR", 20), ("MX", "FR", 10)]),
                is_valid_plan(balances, [("US", "AU", 20)]),
                is_valid_plan(balances, [("US", "FR", 30), ("SG", "AU", 20), ("XX", "AU", 1)]),
            ]
        """), [True, False, False], label="examples"),
        T(2, textwrap.dedent("""
            b = {"A": 50, "B": 150, "C": 100}
            result = [
                is_valid_plan(b, [("B", "A", 50)]),
                is_valid_plan(b, [("B", "A", 0), ("B", "A", 50)]),
                is_valid_plan(b, [("B", "A", -10), ("B", "A", 60)]),
                is_valid_plan(b, [("B", "A", 50.0)]),
                is_valid_plan(b, [("B", "A", True), ("B", "A", 49)]),
                is_valid_plan(b, [("A", "A", 10), ("B", "A", 50)]),
                is_valid_plan(b, [("B", "A")]),
            ]
        """), [True, False, False, False, False, False, False],
          label="zero, negative, float and bool amounts; self-transfer; not a triple"),
        T(2, textwrap.dedent("""
            b = {"A": 50, "B": 150, "C": 100}
            result = [
                is_valid_plan(b, [("A", "C", 60), ("B", "A", 110)]),
                is_valid_plan(b, [("B", "A", 150), ("A", "B", 100)]),
                is_valid_plan(b, []),
                is_valid_plan({"A": 100}, []),
                is_valid_plan(b, [("B", "A", 50)], threshold=50),
                b == {"A": 50, "B": 150, "C": 100},
            ]
        """), [False, True, False, True, True, True],
          label="balance checked at each step, in order; threshold; balances unchanged"),
    ],
}

EDITORIALS["stripe-money-transfer"] = [
    """
**What this part adds:** produce any list of transfers that lifts every account to the
threshold, or `None` when the total can't cover it.

**How to spot it:** **match surpluses to deficits**, like settling debts. Feasibility is one
sum: there's a plan exactly when `sum(balances) >= threshold * n`, because money only moves
between accounts.

**Brute force:** repeatedly move 1 unit from any account above the threshold to any below:
correct, but O(total deficit) transfers. Moving `min(surplus, deficit)` at a time gives at most
`donors + receivers - 1` transfers.

**Idea:** check the total first. Then two pointers: walk the accounts that need money; for each,
take from the current donor as much as it can spare (`balance - threshold`), moving to the next
donor when one is used up. Because the total suffices, the donors never run out.

**Walkthrough** `{"AU": 80, "US": 140, "MX": 110, "SG": 120, "FR": 70}`:

```text
donors (surplus): US 40, MX 10, SG 20        receivers (need): AU 20, FR 30

AU needs 20   US gives 20 (US has 20 left)    ("US", "AU", 20)
FR needs 30   US gives 20 (US done)           ("US", "FR", 20)
              MX gives 10 (MX done)           ("MX", "FR", 10)
```

**Steps:**

1. If `sum(values) < threshold * len(balances)`: return `None`.
2. `donors = [[name, balance - threshold] ...]` for balances above the threshold.
3. For each account below: while it needs money, transfer `min(need, donor surplus)` and
   advance the donor pointer when its surplus hits 0.

**Complexity:** O(n) time, and at most `donors + receivers - 1` transfers (each transfer
finishes a donor or a receiver).

**Pitfalls:**

- Letting a donor drop **below** the threshold to help someone: it then needs money itself.
  Only `balance - threshold` is spare.
- Floats for money (the Java version uses `double` and compares with `==`): keep integers.
- Sorting by surplus first (as the Java version does) isn't needed for a working plan; it only
  changes which plan you get.
- Not checking feasibility first and looping forever (or indexing past the last donor).
""",
    """
**What this part adds:** validate someone else's plan step by step.

**Idea:** simulate on a **copy**: for each transfer check the shape, both accounts, a positive
`int` amount, and that the sender holds enough **now**; apply it; at the end check every
account. Order matters: an account can receive money and then send it on.

**Walkthrough** `{"A": 50, "B": 150, "C": 100}` with `[("A", "C", 60), ("B", "A", 110)]`:

```text
("A", "C", 60)   A has 50 < 60          -> False (even though the reverse order works)
```

and with `[("B", "A", 150), ("A", "B", 100)]`:

```text
("B", "A", 150)  A 200, B 0
("A", "B", 100)  A 100, B 100           all >= 100 -> True
```

**Steps:**

1. `current = dict(balances)`.
2. For each transfer: return `False` on any invalid field or if `amount > current[source]`;
   otherwise apply it.
3. Return `all(v >= threshold for v in current.values())`.

**Complexity:** O(n + t).

**Pitfalls:**

- Applying to `balances` itself: the caller's data changes.
- `isinstance(amount, int)` accepts `True` (a `bool` is an `int`); `type(amount) is int`
  doesn't.
- Checking only the final balances: an intermediate overdraft is invalid even if it ends well.

**Follow-ups:** fewest transfers (hard in general, see the discussion); best effort when the
total is short; transfers that can fail or settle late.
""",
]

DISCUSSION_ANSWERS["stripe-money-transfer"] = [
    """
Any plan needs at least one transfer per account below the threshold, and the two-pointer plan
uses at most `donors + receivers - 1`. Finding the true minimum means grouping accounts into
as many independent groups as possible, where each group's donors can cover its receivers: a
group of k accounts needs k - 1 transfers, so more groups means fewer transfers. That's a set
partition problem (the same family as LeetCode 465, Optimal Account Balancing), NP-hard in
general; exact search is exponential and only works for a dozen or so accounts, for example
with a DP over subsets.

For 500 accounts I'd say so, then use a good heuristic: first match a donor and receiver
whose amounts are exactly equal (one transfer settles both), then give the largest deficits
the largest surpluses so donors are used up whole. Report the count and the lower bound
(`receivers`) so it's clear how far from optimal it might be. Ask the interviewer what
"optimal" means first: fewest transfers, least money moved, or lowest fees.
""",
    """
First define it, because there are several reasonable meanings:

- **Fewest accounts below the minimum**: fill the smallest deficits first (more accounts
  reach 100 with the same money).
- **Smallest total shortfall**: any plan that moves all spare money to accounts below the
  minimum is optimal, since every unit moved reduces the shortfall by one.
- **Fairness**: bring every low account up to the same level (a "water filling" level).

A checker for "smallest total shortfall" is then exact: a plan is best effort when it's valid
step by step, no donor ends below the threshold, and either every account reaches the minimum
or **no** account is left with money above the threshold (all spare money was used). For
"fewest accounts below", compare the count against the greedy smallest-deficits-first result.
In the interview, ask which one the business wants before coding.
""",
    """
Real transfers aren't atomic across a plan:

- **Each transfer needs an idempotency key** so a retry after a timeout doesn't move the money
  twice.
- **Persist the plan and each step's state** (pending, sent, settled, failed) so a crash
  resumes instead of restarting.
- **A failure halfway** leaves some accounts fixed and others not; recompute a new plan from
  the actual current balances rather than replaying the old one.
- **Settlement delay**: count in-flight money separately. Don't let an account send money it
  has been promised but hasn't received, and don't plan new transfers to an account whose
  incoming transfer will already cover it.
- **Cut-off times and fees** differ per bank and country, which may change which donor to use.

The plan itself stays a pure function of balances (easy to test); the executor around it
handles retries, state and reconciliation against bank statements.
""",
]
MONEY["editorial"] = EDITORIALS["stripe-money-transfer"]
MONEY["discussion_answers"] = DISCUSSION_ANSWERS["stripe-money-transfer"]

PROBLEMS = [CAPITAL, ACCEPT, MUTUAL, MONEY]
