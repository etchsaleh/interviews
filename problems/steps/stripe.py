"""Per-part solutions for the Stripe track (see problems/steps/__init__.py)."""

STEPS = {
    "stripe-payout-reserve": [
        ('''import sys
from decimal import Decimal, ROUND_HALF_UP


def main() -> None:
    data = sys.stdin.read().split()
    if not data:
        return
    volume, rate, cap = map(Decimal, data)
    reserve = min(volume * rate / 100, cap)
    print(reserve.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


if __name__ == "__main__":
    main()
''', "Reserve = min(volume x rate%, cap). Use Decimal for money, never float, and quantize to "
     "cents only when printing. It's three lines of logic; the care is in the types."),
        (None, "Per-source policies need the same rule many times, so it moves into reserve() and the "
               "rounding into cents(): refactor, then extend. main() now tells the two input shapes "
               "apart by the first line (three numbers or one), because the part 1 tests still run. "
               "Each source uses its own policy or the default, is capped on its own, and the total is "
               "rounded once at the end."),
    ],
    "stripe-invoice-reconciliation": [
        ('''MARKERS = ("paying for:", "paying off:")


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

    matches = []                                  # (due, position, id): min() = earliest due
    for position, invoice in enumerate(invoices):
        invoice_id, due, _ = (field.strip() for field in invoice.split(","))
        if invoice_id == wanted:
            matches.append((due, position, invoice_id))
    if matches:
        due, _, invoice_id = min(matches)
        return f"Payment {payment_id} paid {amount} for invoice {invoice_id} due on {due}"
    return f"Payment {payment_id} could not be matched to any invoice"
''', "Parse carefully, because that's where this part's bugs live: split on ', ', re-join "
     "everything after the amount as the memo, find the marker case-insensitively but slice the "
     "id from the original memo so its case survives. Collect matches as (due, position, id) so "
     "min() applies the earliest-due, then first-listed rule for free."),
        ('''MARKERS = ("paying for:", "paying off:")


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

    by_id = [r for r in rows if r[2] == wanted]
    by_amount = [r for r in rows if r[3] == amount]
    for candidates in (by_id, by_amount):         # the id wins whenever it matches
        if candidates:
            due, _, invoice_id, _ = min(candidates)
            return f"Payment {payment_id} paid {amount} for invoice {invoice_id} due on {due}"
    return f"Payment {payment_id} could not be matched to any invoice"
''', "A fallback means an order of tiers. Parse every invoice once into rows (now keeping the "
     "amount), build the id matches and the exact-amount matches, and take the first non-empty "
     "list. The same min() picks within a tier."),
        (None, "A third tier would mean a third list, so generalise: tiers become a list of predicates "
               "tried in order, and the loop is unchanged. 'Close enough' excludes the exact amount "
               "(0 < difference) since tier 2 already covered it, and forgiveness 0 finds nothing new. "
               "Adding a fourth rule later is one more lambda: say that out loud."),
    ],
    "stripe-store-closing": [
        ('''def compute_penalty(log: str, closing_time: int) -> int:
    hours = log.split()
    if not 0 <= closing_time <= len(hours):
        return -1
    # open hours are [0, closing_time); closed hours are [closing_time, n)
    return hours[:closing_time].count("N") + hours[closing_time:].count("Y")
''', "Open before closing_time, closed from it on: count N's while open (staff idle) and Y's "
     "while closed (customers missed). Validate the range first; an empty log only allows 0."),
        ('''def compute_penalty(log: str, closing_time: int) -> int:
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
''', "Calling part 1 per closing time is O(n^2). Instead, move the closing time right one hour "
     "at a time: that hour switches from closed to open, so the penalty changes by +1 for an N "
     "and -1 for a Y. One pass, O(n); strict < keeps the earliest hour on ties."),
        (None, "Nested stores are a bracket-matching problem: a stack of hour lists. BEGIN pushes a new "
               "store, an hour goes to the innermost (top) store only, and END pops it and scores it "
               "with part 2. Results come out in the order stores end, which is pop order."),
    ],
    "stripe-accept-language": [
        ('''def parse_accept_language(header: str, supported: list[str]) -> list[str]:
    result = []
    for tag in (part.strip() for part in header.split(",")):
        if tag in supported and tag not in result:
            result.append(tag)
    return result
''', "Split on commas, strip, and keep the tags that are supported, in header order. The "
     "membership checks are on short lists here; a set would be the fix for big ones."),
        ('''def parse_accept_language(header: str, supported: list[str]) -> list[str]:
    result, seen = [], set()

    def add(tag: str) -> None:
        if tag not in seen:
            seen.add(tag)
            result.append(tag)

    for tag in (part.strip() for part in header.split(",")):
        if "-" in tag:                            # a specific tag: exact match only
            if tag in supported:
                add(tag)
        else:                                     # a bare language: every variant of it
            for option in supported:
                if option == tag or option.startswith(tag + "-"):
                    add(option)
    return result
''', "A tag can now add several results, so 'don't add twice' moves into a small add() helper "
     "with a seen set. Branch on the tag's shape: specific tags match exactly, a bare language "
     "matches itself or anything starting with 'lang-' (the dash matters: 'en' must not match "
     "'eng')."),
        ('''def parse_accept_language(header: str, supported: list[str]) -> list[str]:
    result, seen = [], set()

    def add(tag: str) -> None:
        if tag not in seen:
            seen.add(tag)
            result.append(tag)

    for tag in (part.strip() for part in header.split(",")):
        if tag == "*":                            # every supported tag not chosen yet
            for option in supported:
                add(option)
        elif "-" in tag:                          # a specific tag: exact match only
            if tag in supported:
                add(tag)
        else:                                     # a bare language: every variant of it
            for option in supported:
                if option == tag or option.startswith(tag + "-"):
                    add(option)
    return result
''', "The wildcard is one more branch, and add() already skips tags chosen earlier, which is "
     "exactly 'all other languages'. The helper from part 2 paid off."),
        (None, "Weights change what's stored: keep (tag, q) pairs in matching order, parse ';q=' "
               "parameters (spaces allowed, default 1), and finish with a stable sort by -q. Stability "
               "is what keeps equal weights in their part 1 to 3 order, and q=0 tags naturally sort "
               "last. Empty entries from a trailing comma are skipped."),
    ],
    "stripe-chat-billing": [
        ('''from collections import defaultdict

BLOCK = 100                                  # tokens per billed block; partial blocks are free
INPUT_CENTS, OUTPUT_CENTS = 3, 4             # $0.03 / $0.04 per full block


def calculate_monthly_billing(sessions: list[str]) -> list[str]:
    usage = defaultdict(lambda: [0, 0])      # user -> [input, output], summed before blocking
    for record in sessions:
        user, input_tokens, output_tokens, _plan = (field.strip() for field in record.split(","))
        usage[user][0] += int(input_tokens)
        usage[user][1] += int(output_tokens)

    lines = []
    for user in sorted(usage):
        input_tokens, output_tokens = usage[user]
        cents = (input_tokens // BLOCK) * INPUT_CENTS + (output_tokens // BLOCK) * OUTPUT_CENTS
        lines.append(f"{user}: ${cents // 100}.{cents % 100:02d}")
    return lines
''', "Sum each user's tokens first, then count full blocks of 100: blocking per session "
     "would lose the partial blocks that add up. Integer cents throughout; format with // and %."),
        ('''from collections import defaultdict

BLOCK = 100                                  # tokens per billed block; partial blocks are free
INPUT_CENTS, OUTPUT_CENTS = 3, 4             # $0.03 / $0.04 per full block
FIXED_FEE_CENTS = 1500                       # $15.00 a month
FIXED_INPUT, FIXED_OUTPUT = 40_000, 20_000   # tokens included in the fixed plan


def calculate_monthly_billing(sessions: list[str]) -> list[str]:
    usage = defaultdict(lambda: [0, 0])      # (user, plan) -> [input, output]
    for record in sessions:
        user, input_tokens, output_tokens, plan = (field.strip() for field in record.split(","))
        usage[user, plan][0] += int(input_tokens)
        usage[user, plan][1] += int(output_tokens)

    spend = defaultdict(int)                 # user -> cents
    for (user, plan), (input_tokens, output_tokens) in usage.items():
        if plan == "fixed":
            spend[user] += FIXED_FEE_CENTS
            input_tokens = max(0, input_tokens - FIXED_INPUT)      # only the overage is billed
            output_tokens = max(0, output_tokens - FIXED_OUTPUT)
        spend[user] += (input_tokens // BLOCK) * INPUT_CENTS + (output_tokens // BLOCK) * OUTPUT_CENTS

    lines = []
    for user in sorted(spend):
        cents = spend[user]
        lines.append(f"{user}: ${cents // 100}.{cents % 100:02d}")
    return lines
''', "Plans now matter, so key the sums by (user, plan) and price each plan separately. "
     "The fixed plan adds its fee and subtracts its allowance before blocking (max(0, ...) so "
     "unused allowance never goes negative). The rates move into named constants."),
        (None, "Switching plans prorates the fee and allowances by the share of a user's sessions on "
               "that plan, so also count sessions per (user, plan) and per user. Shares like 1/7 make "
               "fractions of a cent, so switch the money to Fraction (exact), and round each user's "
               "total once at the end, halves up."),
    ],
    "stripe-mutual-rank": [
        ('''def has_mutual_first_choice(wishlists: dict[str, list[str]], user: str) -> bool:
    mine = wishlists.get(user, [])
    if not mine:
        return False
    theirs = wishlists.get(mine[0], [])
    return bool(theirs) and theirs[0] == user
''', "Look up the user's first choice, then check that their first choice is the user. "
     "Guard both lists against being empty or missing."),
        ('''def has_mutual_pair_for_rank(wishlists: dict[str, list[str]], user: str, rank: int) -> bool:
    mine = wishlists.get(user, [])
    if not 0 <= rank < len(mine):
        return False
    theirs = wishlists.get(mine[rank], [])
    return rank < len(theirs) and theirs[rank] == user


def has_mutual_first_choice(wishlists: dict[str, list[str]], user: str) -> bool:
    return has_mutual_pair_for_rank(wishlists, user, 0)
''', "Generalise the rank, with a bounds check on both lists, and then do what the part "
     "asks: rewrite has_mutual_first_choice() as a call with rank 0, so one function holds the "
     "logic."),
        (None, "A bump only moves two entries, so only two pairings can change: the entry moving up "
               "(rank to rank - 1) and the one moving down. For each, compare 'mutual at the old rank' "
               "with 'mutual at the new rank' using a small helper, without touching the wishlists. "
               "O(1), not a recomputation of everything."),
    ],
    "stripe-money-transfer": [
        ('''def balance_accounts(balances: dict[str, int], threshold: int = 100) -> list[tuple[str, str, int]] | None:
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
''', "Check the total first: if there isn't threshold x accounts in total, no plan "
     "exists. Otherwise list each donor's surplus and fill each account's shortfall from the "
     "donors in order with a pointer, so every transfer either empties a donor or fills a need."),
        (None, "Validation is a separate concern from planning: copy the balances, then apply each "
               "transfer while checking its shape, accounts, a positive int amount, and that the "
               "sender has the money at that moment. Finally, every account must be at the threshold. "
               "The planner from part 1 is the natural thing to test it against."),
    ],
    "stripe-url-compression": [
        ('''def compress_word(w: str) -> str:
    return f"{w[0]}{len(w) - 2}{w[-1]}"


def compress(s: str) -> str:
    return "/".join(".".join(compress_word(m) for m in major.split(".")) for major in s.split("/"))
''', "Pull the word rule into compress_word() (first letter, count of the middle, last "
     "letter), then split on '/' and '.' and join back with the same separators."),
        (None, "Bounding reuses compress_word() unchanged: compress the first m - 1 minor parts, and "
               "join the rest (dots dropped) into one word before compressing it. A major part with at "
               "most m minors takes the part 1 path."),
    ],
    "stripe-payout-scheduler": [
        ('''def _dollars(cents: int) -> str:
    return f"{cents // 100}.{cents % 100:02d}"


def schedule_payouts(transactions: list[dict], payout_interval: int) -> list[dict]:
    groups = {}
    for t in transactions:
        day = (t["day"] // payout_interval + 1) * payout_interval   # next payout strictly after
        groups.setdefault(day, []).append(t)
    return [{"day": day, "amount": _dollars(sum(t["amount"] for t in ts)), "transaction_ids": [t["id"] for t in ts]}
            for day, ts in sorted(groups.items())]
''', "The next payout strictly after day d is (d // interval + 1) * interval; group "
     "transactions by it in a dict and output sorted by day. Money stays in integer cents until "
     "_dollars() formats it."),
        ('''def _dollars(cents: int) -> str:
    return f"{cents // 100}.{cents % 100:02d}"


def schedule_payouts(transactions: list[dict], payout_interval: int) -> list[dict]:
    groups = {}
    for t in transactions:
        day = (t["day"] // payout_interval + 1) * payout_interval   # next payout strictly after
        groups.setdefault(day, []).append(t)
    return [{"day": day, "amount": _dollars(sum(t["amount"] for t in ts)), "transaction_ids": [t["id"] for t in ts]}
            for day, ts in sorted(groups.items())]


def schedule_merchant_payouts(transactions: list[dict], merchants: list[dict]) -> list[dict]:
    by_name = {m["name"]: m for m in merchants}
    groups = {}
    for t in transactions:
        m = by_name[t["merchant"]]
        first, interval = m["first_payout"], m["payout_interval"]
        if t["day"] < first:
            day = first                                  # early transactions wait for the first payout
        else:
            day = first + ((t["day"] - first) // interval + 1) * interval   # next payout strictly after
        groups.setdefault((day, t["merchant"]), []).append(t)
    return [{"day": day, "merchant": name, "amount": _dollars(sum(t["amount"] for t in ts)),
             "transaction_ids": [t["id"] for t in ts]}
            for (day, name), ts in sorted(groups.items())]
''', "Schedules are now per merchant, so the key becomes (day, merchant): different "
     "merchants never combine, and sorting the tuple keys gives 'by day, then name' for free. The "
     "day rule shifts by first_payout, with early transactions going to the first payout."),
        (None, "The hold adds a second lower bound, so compute the earliest allowed day, max(d + 1, "
               "d + hold), and round it up to the merchant's schedule with a ceiling division. This "
               "replaces part 2's special case with one formula (hold 0 gives the same answers)."),
    ],
    "stripe-email-scheduler": [
        ('''def send_subscription_emails(users: list[str], schedule: list[str], changes: list[str]) -> list[str]:
    rules = []                                    # (key, title), in schedule order
    for entry in schedule:
        key, title = entry.split(",", 1)          # a title may contain commas
        rules.append((key.strip(), title.strip()))

    events = []                                   # (day, user order, rule order, text)
    for i, record in enumerate(users):
        name, plan, begin_day, duration = (field.strip() for field in record.split(","))
        begin = int(begin_day)
        expiry = begin + int(duration)
        for r, (key, title) in enumerate(rules):
            if key == "start":
                day = begin
            elif key == "end":
                day = expiry
            else:
                day = expiry + int(key)           # a negative offset: days before expiry
            if day >= begin:                      # a reminder due before the start is never sent
                events.append((day, i, r, f"{day}: [{title}] Subscription for {name} ({plan})"))
    events.sort(key=lambda e: e[:3])
    return [text for *_, text in events]
''', "Every email's day is known upfront: start is the begin day, end is the expiry, and a "
     "number is an offset from the expiry. Generate them all and sort once by (day, user "
     "order, rule order), which is the required tie-break. Split titles with maxsplit=1, since "
     "a title may contain commas."),
        ('''def send_subscription_emails(users: list[str], schedule: list[str], changes: list[str]) -> list[str]:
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

    by_user = {name: [] for name in order}        # each user's plan changes, by day then input order
    for seq, record in enumerate(changes):
        name, day, _kind, new_plan = (field.strip() for field in record.split(","))
        by_user[name].append((int(day), seq, new_plan))
    for name in by_user:
        by_user[name].sort()

    def plan_on(name: str, day: int) -> str:
        current = plan[name]
        for change_day, _, new_plan in by_user[name]:
            if change_day > day:
                break
            current = new_plan                    # a change on the same day already applies
        return current

    def due(name: str, key: str) -> int:
        if key == "start":
            return begin[name]
        if key == "end":
            return expiry[name]
        return expiry[name] + int(key)

    events = []                                   # (day, phase, tie, text); phase 0 = changes first
    for name in order:
        for r, (key, title) in enumerate(rules):
            d = due(name, key)
            if d >= begin[name]:                  # a reminder due before the start is never sent
                events.append((d, 1, (order[name], r), f"{d}: [{title}] Subscription for {name} ({plan_on(name, d)})"))
        for day, seq, new_plan in by_user[name]:
            events.append((day, 0, (seq,), f"{day}: [Changed] Subscription for {name} ({new_plan})"))
    events.sort(key=lambda e: e[:3])
    return [text for *_, text in events]
''', "Plan changes don't move any email, they only change the plan it shows. So keep the "
     "fixed due days, and look up the plan in force on each email's day (the latest change on "
     "or before it). A phase field in the sort key puts a day's Changed emails before its "
     "scheduled ones. Parsing moves into dicts per user, since the state is now per user."),
        (None, "Renewals break the assumption that due days are fixed: an extension moves every expiry "
               "email that hasn't gone out yet. So restructure around time: walk each user's changes "
               "in order, and between two changes emit only the emails due in [previous change, this "
               "change) under the state at that moment. Then apply the change (new plan, or a longer "
               "expiry) and continue. Emails already sent stay sent, and Upcoming expiration can "
               "legitimately fire twice."),
    ],
    "stripe-capital": [
        ('''def process_capital(lines: list[str]) -> list[str]:
    loans = {}                                    # (merchant_id, loan_id) -> outstanding cents
    for line in lines:
        action, _, rest = line.partition(":")
        merchant, loan, amount = (field.strip() for field in rest.split(","))
        key = (merchant, loan)                    # loan ids are per merchant
        if action.strip() == "CREATE_LOAN":
            loans[key] = int(amount)
        elif action.strip() == "PAY_LOAN":
            loans[key] = max(0, loans[key] - int(amount))

    owed = {}
    for (merchant, _), balance in loans.items():
        owed[merchant] = owed.get(merchant, 0) + balance
    return [f"{merchant},{total}" for merchant, total in sorted(owed.items()) if total > 0]
''', "Key loans by (merchant, loan id), since two merchants can both have loan1. Integer cents, "
     "never below zero. Sum per merchant at the end and list the ones that still owe, sorted."),
        ('''def process_capital(lines: list[str]) -> list[str]:
    loans = {}                                    # (merchant_id, loan_id) -> outstanding cents
    for line in lines:
        action, _, rest = line.partition(":")
        fields = [field.strip() for field in rest.split(",")]
        action = action.strip()
        key = (fields[0], fields[1])
        if action == "CREATE_LOAN":
            loans[key] = int(fields[2])
        else:
            if action == "PAY_LOAN":
                repay = int(fields[2])
            else:                                 # TRANSACTION_PROCESSED
                repay = int(fields[2]) * int(fields[3]) // 100   # truncate to whole cents
            loans[key] = max(0, loans[key] - repay)

    owed = {}
    for (merchant, _), balance in loans.items():
        owed[merchant] = owed.get(merchant, 0) + balance
    return [f"{merchant},{total}" for merchant, total in sorted(owed.items()) if total > 0]
''', "A transaction is another kind of repayment, so parse fields as a list (the count now "
     "varies) and compute `repay` per action. Truncation with integer // keeps cents exact; "
     "amount * percent // 100 never touches a float."),
        (None, "Invalid input means validating before acting: check the ':' prefix, the field count per "
               "action, non-empty ids, amounts that are plain non-negative integers (isdigit, so -5 and "
               "12.5 fail), the percentage range, and that the loan exists (or doesn't, for create). "
               "Every check is a `continue`, so a bad line changes nothing. INCREASE_LOAN is one more "
               "branch."),
    ],
    "stripe-time-slots": [
        ('''from datetime import datetime, timedelta

FMT = "%Y-%m-%d %H:%M"
SLOT = timedelta(minutes=30)


def _minutes(text: str) -> int:
    hours, minutes = text.split(":")
    return int(hours) * 60 + int(minutes)


def generate_time_slots(start_date: str, end_date: str, working_hours: list[dict]) -> list[tuple[str, str]]:
    by_day = {}
    for row in working_hours:
        by_day.setdefault(row["day_of_week"], []).append((_minutes(row["start_time"]), _minutes(row["end_time"])))

    lo, hi = datetime.strptime(start_date, FMT), datetime.strptime(end_date, FMT)
    slots = []
    day = lo.replace(hour=0, minute=0)
    while day <= hi:                               # every calendar day the range touches
        for start, end in sorted(by_day.get(day.weekday(), [])):
            cursor, work_end = day + timedelta(minutes=start), day + timedelta(minutes=end)
            while cursor + SLOT <= min(work_end, hi):
                if cursor >= lo:                   # a slot must start inside the range
                    slots.append((cursor.strftime(FMT), (cursor + SLOT).strftime(FMT)))
                cursor += SLOT
        day += timedelta(days=1)
    return slots
''', "Walk the calendar days the range touches; for each, take that weekday's intervals in "
     "order and step through them in 30-minute slots counted from the interval's start. Keep a "
     "slot only if it starts at or after start_date and ends by min(interval end, end_date). "
     "datetime does the date arithmetic, including month ends."),
        (None, "Messy input gets cleaned before slot generation, not inside it. Validate every row "
               "(weekday an int 0 to 6, start before end) and raise ValueError, then merge each "
               "weekday's intervals with the classic sort-and-sweep (touching counts as overlapping). "
               "The slot loop is unchanged except that it jumps straight to the first slot boundary "
               "at or after start_date instead of skipping slots one by one."),
    ],
    "stripe-worker-assignment": [
        ('''def assign_tasks(workers: list[str], tasks: list[dict]) -> list[dict]:
    load = {w: 0 for w in workers}
    out = []
    for task in tasks:
        if not workers:
            break
        best = min(workers, key=lambda w: load[w])    # min keeps the first of equal loads
        out.append({"taskId": task["id"], "worker": best})
        load[best] += task["duration"]
    return out
''', "min() over the workers by load: it returns the first of equal minimums, which is the "
     "list-order tie-break for free. O(workers) per task; a heap would help only with many "
     "workers, and later parts filter the candidates anyway."),
        ('''def assign_tasks(workers: list[str], tasks: list[dict]) -> list[dict]:
    load = {w: 0 for w in workers}
    out = []
    for task in tasks:
        if not workers:
            break
        best = min(workers, key=lambda w: load[w])    # min keeps the first of equal loads
        out.append({"taskId": task["id"], "worker": best})
        load[best] += task["duration"]
    return out


def assign_skilled_tasks(workers: list[dict], tasks: list[dict], offline_events: list[dict] | None = None) -> list[dict]:
    order = {w["name"]: i for i, w in enumerate(workers)}
    load = {name: 0 for name in order}
    out = []
    for task in tasks:
        needed = set(task["requiredSpecialties"])
        eligible = [w["name"] for w in workers if w["specialty"] in needed]
        if not eligible:
            continue                                   # nobody can do it: skipped
        best = min(eligible, key=lambda n: (load[n], order[n]))
        out.append({"taskId": task["id"], "worker": best})
        load[best] += task["duration"]
    return out
''', "Same greedy, applied to a filtered pool: eligible workers are those whose specialty is in "
     "the task's set. The tie-break is now explicit in the key, (load, list position), since the "
     "pool no longer has the original order's guarantees in later parts."),
        ('''def assign_tasks(workers: list[str], tasks: list[dict]) -> list[dict]:
    load = {w: 0 for w in workers}
    out = []
    for task in tasks:
        if not workers:
            break
        best = min(workers, key=lambda w: load[w])    # min keeps the first of equal loads
        out.append({"taskId": task["id"], "worker": best})
        load[best] += task["duration"]
    return out


def assign_skilled_tasks(workers: list[dict], tasks: list[dict], offline_events: list[dict] | None = None) -> list[dict]:
    order = {w["name"]: i for i, w in enumerate(workers)}
    load = {name: 0 for name in order}
    history = {name: set() for name in order}         # accounts each worker has handled
    out = []
    for task in tasks:
        needed = set(task["requiredSpecialties"])
        eligible = [w["name"] for w in workers if w["specialty"] in needed]
        if not eligible:
            continue                                   # nobody can do it: skipped
        account = task.get("accountId")
        familiar = [n for n in eligible if account is not None and account in history[n]]
        pool = familiar or eligible                    # skill first, then affinity
        best = min(pool, key=lambda n: (load[n], order[n]))
        out.append({"taskId": task["id"], "worker": best})
        load[best] += task["duration"]
        if account is not None:
            history[best].add(account)
    return out
''', "Affinity narrows the pool one more step: from the eligible workers, prefer those whose "
     "history has this account, falling back to all eligible (`familiar or eligible`). Filtering "
     "from `eligible` is what guarantees affinity never overrides skill."),
        (None, "Going offline happens after a task index whether or not that task was assigned, so the "
               "early `continue` for unassignable tasks has to go: it would skip the offline step. The "
               "loop becomes `if eligible: ...` followed by the offline events for that index. "
               "Eligibility also checks an `online` set; workload and history are kept."),
    ],
    "stripe-bitfont": [
        ('''PIXELS = {"0": ".", "1": "#"}


def render_character(grid: list[str]) -> list[str]:
    rows = []
    for row in grid:
        if any(cell not in PIXELS for cell in row):
            raise ValueError(f"invalid pixel in row {row!r}")
        rows.append("".join(PIXELS[cell] for cell in row))
    return rows
''', "A lookup table from pixel to character, and validation in the same pass: any cell "
     "not in the table raises. Empty grids and rows fall out naturally."),
        ('''PIXELS = {"0": ".", "1": "#"}


def render_character(grid: list[str]) -> list[str]:
    rows = []
    for row in grid:
        if any(cell not in PIXELS for cell in row):
            raise ValueError(f"invalid pixel in row {row!r}")
        rows.append("".join(PIXELS[cell] for cell in row))
    return rows


def render_word(text: str, font: dict) -> list[str]:
    chars = font["chars"]
    for c in text:
        if c not in chars:
            raise ValueError(f"no glyph for {c!r}")
    if not text:
        return []
    glyphs = [chars[c] for c in text]
    height = len(glyphs[0])                   # every glyph in a font has the same height
    rows = ["".join(glyph[r] for glyph in glyphs) for r in range(height)]
    return render_character(rows)             # glue the 0/1 rows, then render once
''', "Glue the glyphs' raw 0/1 rows side by side first, then render the result once with "
     "part 1. Reusing render_character means validation comes for free. Check every character "
     "has a glyph before building anything."),
        (None, "RLE fonts need the same two steps (find glyphs, put them side by side) with a decode in "
               "between, so extract _glyphs() and _side_by_side() and make render_word() a one-line "
               "composition. decode_rle() alternates off and on starting with off, and flips even "
               "after a zero-length run, which is the detail the '05' example tests."),
    ],
    "stripe-factory-cost": [
        ('''def find_minimum_cost(stages: list[list[list[int]]]) -> int:
    return sum(min(cost for cost, _ in stage) for stage in stages)   # transit is free: stages are independent
''', "With free transit the stages don't interact, so each one independently takes its "
     "cheapest factory. Spotting that independence is the point: part 2 is exactly where it "
     "breaks."),
        ('''from itertools import product


def find_minimum_cost(stages: list[list[list[int]]]) -> int:
    if not stages:
        return 0
    if len({pos for stage in stages for _, pos in stage}) == 1:
        return sum(min(cost for cost, _ in stage) for stage in stages)   # part 1: transit is free
    best = None
    for chosen in product(*stages):           # one factory per stage
        build = sum(cost for cost, _ in chosen)
        transit = sum(abs(a[1] - b[1]) for a, b in zip(chosen, chosen[1:]))
        if best is None or build + transit < best:
            best = build + transit
    return best
''', "Transit couples neighbouring stages, so try every combination with "
     "itertools.product and add build plus transit. With 3 stages of a few factories this is "
     "tiny, and it gives you a reference answer for the next part. Keep the part 1 shortcut for "
     "the all-same-position case: its tests still run, with thousands of stages."),
        ('''def find_minimum_cost(stages: list[list[list[int]]]) -> int:
    if not stages:
        return 0
    best = {}                                         # position -> cheapest total ending there
    for cost, pos in stages[0]:
        best[pos] = min(best.get(pos, cost), cost)
    for stage in stages[1:]:
        nxt = {}
        for cost, pos in stage:
            total = cost + min(prev + abs(p - pos) for p, prev in best.items())
            nxt[pos] = min(nxt.get(pos, total), total)
        best = nxt
    return min(best.values())
''', "Combinations explode with many stages, but the cost of the future only depends on "
     "where you are now. DP over stages: best[pos] = cheapest total ending at a factory at pos. "
     "Each new factory takes the best previous total plus transit. O(stages x factories^2)."),
        (None, "Skipping stage s joins the best plan for stages before s with the best plan for stages "
               "after it. Run the part 3 DP forwards (prefix tables) and backwards on the reversed "
               "list (suffix tables), then for each s combine pre[s - 1] and suf[s + 1] with the "
               "transit across the gap. Skipping the first or last stage is just suf[1] or pre[n - 2]."),
    ],
    "stripe-currency-converter": [
        ('''class CurrencyConverter:
    def __init__(self, rates: str):
        self.rates = {}                               # from -> {to: rate}, as listed
        for entry in filter(None, (e.strip() for e in rates.split(","))):
            source, target, rate = entry.split(":")
            self.rates.setdefault(source, {})[target] = float(rate)   # a later duplicate wins

    def get_rate(self, source: str, target: str) -> float | None:
        if source == target:
            return 1.0
        if target in self.rates.get(source, {}):
            return self.rates[source][target]
        if source in self.rates.get(target, {}):
            return 1.0 / self.rates[target][source]
        return None
''', "Store the listed rates as a nested dict; a reverse rate is 1 / rate. Same currency "
     "is 1.0. Return None, not 0, when there's no rate, so callers can't mistake it for a value."),
        ('''class CurrencyConverter:
    def __init__(self, rates: str):
        self.rates = {}                               # from -> {to: rate}, as listed
        for entry in filter(None, (e.strip() for e in rates.split(","))):
            source, target, rate = entry.split(":")
            self.rates.setdefault(source, {})[target] = float(rate)   # a later duplicate wins
        self.currencies = set(self.rates)
        for targets in self.rates.values():
            self.currencies.update(targets)

    def get_rate(self, source: str, target: str) -> float | None:
        if source == target:
            return 1.0
        if target in self.rates.get(source, {}):
            return self.rates[source][target]
        if source in self.rates.get(target, {}):
            return 1.0 / self.rates[target][source]
        return None

    def get_rate_one_hop(self, source: str, target: str) -> float | None:
        direct = self.get_rate(source, target)
        if direct is not None:
            return direct
        best = None
        for middle in self.currencies - {source, target}:
            first, second = self.get_rate(source, middle), self.get_rate(middle, target)
            if first is not None and second is not None and (best is None or first * second > best):
                best = first * second
        return best
''', "Collect every currency once in the constructor, then try each one as the middle: "
     "both legs use get_rate(), so reversed legs work for free. Keep the highest product; a "
     "direct rate short-circuits."),
        (None, "Any number of hops is a path search. The graph is small and each currency may be used "
               "once per path, so a DFS with a visited set explores every simple path, multiplying "
               "rates along the way and keeping the best at the target. Note: shortest-path tricks "
               "(Bellman-Ford on -log rates) only apply when no cycle multiplies above 1."),
    ],
    "stripe-rbac": [
        ('''class RBACRoleResolver:
    def __init__(self, accounts: list[dict], user_role_assignments: list[dict]):
        self.parent = {a["accountId"]: a["parent"] for a in accounts}
        self.roles = {}                               # (user, account) -> set of roles
        for a in user_role_assignments:
            self.roles.setdefault((a["userId"], a["accountId"]), set()).add(a["role"])

    def get_direct_roles(self, user_id: str, account_id: str) -> list[str]:
        return sorted(self.roles.get((user_id, account_id), ()))
''', "Index assignments by (user, account) into sets (a role can be assigned twice) and "
     "keep the parent map for later. Return sorted lists so output is deterministic."),
        ('''class RBACRoleResolver:
    def __init__(self, accounts: list[dict], user_role_assignments: list[dict]):
        self.parent = {a["accountId"]: a["parent"] for a in accounts}
        self.roles = {}                               # (user, account) -> set of roles
        for a in user_role_assignments:
            self.roles.setdefault((a["userId"], a["accountId"]), set()).add(a["role"])

    def _chain(self, account_id: str) -> list[str]:
        chain, current = [], account_id
        while current is not None:
            chain.append(current)
            current = self.parent.get(current)
        return chain

    def get_direct_roles(self, user_id: str, account_id: str) -> list[str]:
        return sorted(self.roles.get((user_id, account_id), ()))

    def get_user_roles(self, user_id: str, account_id: str) -> list[str]:
        found = set()
        for account in self._chain(account_id):
            found |= self.roles.get((user_id, account), set())
        return sorted(found)
''', "Inheritance flows down, so a user's roles on an account are the union over the "
     "account and its ancestors. _chain() walks the parent pointers once; get_user_roles() "
     "unions along it."),
        ('''class RBACRoleResolver:
    def __init__(self, accounts: list[dict], user_role_assignments: list[dict]):
        self.parent = {a["accountId"]: a["parent"] for a in accounts}
        self.roles = {}                               # (user, account) -> set of roles
        self.users = {}                               # account -> users assigned there
        for a in user_role_assignments:
            self.roles.setdefault((a["userId"], a["accountId"]), set()).add(a["role"])
            self.users.setdefault(a["accountId"], set()).add(a["userId"])

    def _chain(self, account_id: str) -> list[str]:
        chain, current = [], account_id
        while current is not None:
            chain.append(current)
            current = self.parent.get(current)
        return chain

    def get_direct_roles(self, user_id: str, account_id: str) -> list[str]:
        return sorted(self.roles.get((user_id, account_id), ()))

    def get_user_roles(self, user_id: str, account_id: str) -> list[str]:
        found = set()
        for account in self._chain(account_id):
            found |= self.roles.get((user_id, account), set())
        return sorted(found)

    def get_users_for_account(self, account_id: str) -> list[str]:
        found = set()
        for account in self._chain(account_id):
            found |= self.users.get(account, set())
        return sorted(found)
''', "Asking 'who' rather than 'what' needs the reverse index: account -> users assigned "
     "there. Then it's the same chain walk with a different union."),
        (None, "Compose the existing pieces: everyone with access, filtered by whether the set of "
               "required roles is a subset of their roles there. An empty filter is the empty set, "
               "a subset of anything, so it returns everyone with no special case."),
    ],
    "stripe-merchant-alerts": [
        ('''from collections import Counter, defaultdict, deque

WINDOW_SECONDS = 30
MIN_FAILURES = 5


def detect_incidents(logs: list[str]) -> list[str]:
    windows = defaultdict(deque)                 # merchant -> (timestamp, code, count), oldest first
    failures = defaultdict(Counter)              # merchant -> error code -> failures in the window
    active = defaultdict(set)                    # merchant -> codes with an alert raised
    events = []
    for line in logs:
        timestamp, merchant, code, count = (part.strip() for part in line.split(","))
        timestamp, code, count = int(timestamp), int(code), int(count)
        window, fails = windows[merchant], failures[merchant]
        window.append((timestamp, code, count))
        if code != 200:
            fails[code] += count
        while window and window[0][0] <= timestamp - WINDOW_SECONDS:   # keep [now - 29, now]
            _, old_code, old_count = window.popleft()
            if old_code != 200:
                fails[old_code] -= old_count
        for error_code, n in fails.items():
            if n >= MIN_FAILURES and error_code not in active[merchant]:
                active[merchant].add(error_code)
                events.append((timestamp, merchant, error_code, "TRIGGER"))
    events.sort()  # (timestamp, merchant, code, event type)
    return [f"{t},{kind},{merchant},{code}" for t, merchant, code, kind in events]
''', "A sliding window per merchant: a deque of recent logs plus a Counter of failures per "
     "error code, both updated incrementally (add the new log, pop expired ones from the left). "
     "The window is the last 30 seconds, [now - 29, now]. Trigger once per (merchant, code)."),
        ('''from collections import Counter, defaultdict, deque
from dataclasses import dataclass, field

WINDOW_SECONDS = 30
MIN_FAILURES = 5


@dataclass
class MerchantWindow:
    """One merchant's logs in the last 30 seconds, with running totals."""
    logs: deque = field(default_factory=deque)          # (timestamp, code, count), oldest first
    failures: Counter = field(default_factory=Counter)   # error code -> failures in the window
    successes: int = 0                                    # 200s in the window

    def add(self, timestamp: int, code: int, count: int) -> None:
        self.logs.append((timestamp, code, count))
        if code == 200:
            self.successes += count
        else:
            self.failures[code] += count

    def expire(self, now: int) -> None:
        """Drop logs outside [now - 29, now]."""
        while self.logs and self.logs[0][0] <= now - WINDOW_SECONDS:
            _, code, count = self.logs.popleft()
            if code == 200:
                self.successes -= count
            else:
                self.failures[code] -= count
                if not self.failures[code]:
                    del self.failures[code]

    def breached(self, code: int) -> bool:
        failures = self.failures[code]
        # > 1% of successes, in integers: failures / successes > 1/100
        return failures >= MIN_FAILURES and failures * 100 > self.successes


def detect_incidents(logs: list[str]) -> list[str]:
    windows: dict[str, MerchantWindow] = defaultdict(MerchantWindow)
    active: dict[str, set[int]] = defaultdict(set)       # merchant -> codes with an alert raised
    events = []
    for line in logs:
        timestamp, merchant, code, count = (part.strip() for part in line.split(","))
        timestamp, code, count = int(timestamp), int(code), int(count)
        window = windows[merchant]
        window.add(timestamp, code, count)
        window.expire(timestamp)
        open_codes = active[merchant]
        for error_code in list(window.failures):
            if error_code not in open_codes and window.breached(error_code):
                open_codes.add(error_code)
                events.append((timestamp, merchant, error_code, "TRIGGER"))
    events.sort()  # (timestamp, merchant, code, event type), all ascending
    return [f"{t},{kind},{merchant},{code}" for t, merchant, code, kind in events]
''', "The window now needs a second running total (successes), and the trigger rule gets "
     "more complex, so bundle the state into a MerchantWindow dataclass with add(), expire() and "
     "breached(). The 1% rule is compared in integers, failures * 100 > successes, which avoids "
     "float trouble and makes 'no successes' work naturally."),
        (None, "Resolution is the trigger rule checked in reverse: after updating a merchant's window, "
               "every open alert that no longer breaches resolves (iterate over a sorted copy, since the "
               "set changes). Only that merchant's alerts are checked, because only its log arrived. "
               "The dataclass from part 2 made this a few lines."),
    ],
    "stripe-card-ranges": [
        ('''import sys


def main() -> None:
    lines = [line.strip() for line in sys.stdin.read().splitlines() if line.strip()]
    bin_prefix, n = lines[0], int(lines[1])
    ranges = []
    for line in lines[2:2 + n]:
        start, end, brand = (field.strip() for field in line.split(","))
        ranges.append([int(start), int(end), brand])
    pieces = sorted(ranges)                       # they arrive in any order
    pieces[0][0] = 0                              # leading gap -> first range
    for prev, cur in zip(pieces, pieces[1:]):
        if prev[1] + 1 < cur[0]:
            prev[1] = cur[0] - 1                  # middle gap -> the range before it
    pieces[-1][1] = 10 ** 10 - 1                  # trailing gap -> last range
    print("\\n".join(f"{bin_prefix}{start:010d},{bin_prefix}{end:010d},{brand}" for start, end, brand in pieces))


if __name__ == "__main__":
    main()
''', "Sort by start, then stretch ranges over the gaps: the first range starts at 0, each "
     "range extends up to the next one's start, the last ends at all nines. Zero-padded "
     "formatting (:010d) restores the offsets' leading zeros."),
        ('''import sys

CARD_LENGTH = 16


def fill_ranges(bin_prefix: str, ranges: list[tuple[int, int, str]]) -> list[str]:
    digits = CARD_LENGTH - len(bin_prefix)        # 10 for a 6-digit BIN, 8 for an 8-digit one
    pieces = sorted([start, end, brand] for start, end, brand in ranges)
    pieces[0][0] = 0                              # leading gap -> first range
    for prev, cur in zip(pieces, pieces[1:]):
        if prev[1] + 1 < cur[0]:
            prev[1] = cur[0] - 1                  # middle gap -> the range before it
    pieces[-1][1] = 10 ** digits - 1              # trailing gap -> last range
    return [f"{bin_prefix}{start:0{digits}d},{bin_prefix}{end:0{digits}d},{brand}"
            for start, end, brand in pieces]


def main() -> None:
    lines = [line.strip() for line in sys.stdin.read().splitlines() if line.strip()]
    bin_prefix, n = lines[0], int(lines[1])
    ranges = []
    for line in lines[2:2 + n]:
        start, end, brand = (field.strip() for field in line.split(","))
        ranges.append((int(start), int(end), brand))
    print("\\n".join(fill_ranges(bin_prefix, ranges)))


if __name__ == "__main__":
    main()
''', "The offset width is now 16 minus the BIN length, so it's a variable, and the logic "
     "moves out of main() into fill_ranges() where it can be tested directly. Nested format "
     "specs ({start:0{digits}d}) pad to a computed width."),
        (None, "Overlaps need a sweep: walk the number line from start to start, with the ranges "
               "covering the current point in a max-heap keyed by input order (later wins). Each step "
               "emits a piece owned by the heap's top, up to its end or the next start, whichever is "
               "first; ended ranges leave the heap lazily. That makes disjoint pieces, and fill_ranges() "
               "then fills gaps exactly as before. O(n log n)."),
    ],
    "stripe-kyc-verification": [
        ('''def validate_businesses(csv_data: str) -> str:
    out = []
    for line in csv_data.strip().splitlines()[1:]:      # skip the header
        if not line.strip():
            continue
        fields = [field.strip() for field in line.split(",")]
        ok = len(fields) == 6 and all(fields)           # six fields, none empty
        name = fields[1] if len(fields) > 1 else ""
        out.append(f"{'VERIFIED' if ok else 'NOT VERIFIED'}: {name}".rstrip())
    return "\\n".join(out)
''', "Skip the header, split each row, and require exactly six non-empty fields after "
     "stripping. Format the name even when the row is malformed."),
        ('''def _rows(csv_data: str):
    for line in csv_data.strip().splitlines()[1:]:      # skip the header
        if line.strip():
            yield [field.strip() for field in line.split(",")]


def valid(fields: list[str]) -> bool:
    if len(fields) != 6 or not all(fields):
        return False
    full = fields[4]
    return 5 <= len(full) <= 31


def _line(status: str, fields: list[str]) -> str:
    name = fields[1] if len(fields) > 1 else ""
    return f"{status}: {name}".rstrip()                 # an empty name gives "NOT VERIFIED:"


def validate_businesses(csv_data: str) -> str:
    return "\\n".join(_line("VERIFIED" if valid(f) else "NOT VERIFIED", f) for f in _rows(csv_data))
''', "More checks are coming, so pull row parsing into _rows(), the decision into "
     "valid(fields) and the output into _line(). The length rule strips first (done by _rows) "
     "and is inclusive at both ends."),
        ('''BLOCKED = ("ONLINE STORE", "ECOMMERCE", "RETAIL", "SHOP", "GENERAL MERCHANDISE")


def _rows(csv_data: str):
    for line in csv_data.strip().splitlines()[1:]:      # skip the header
        if line.strip():
            yield [field.strip() for field in line.split(",")]


def valid(fields: list[str]) -> bool:
    if len(fields) != 6 or not all(fields):
        return False
    full = fields[4]
    if not 5 <= len(full) <= 31:
        return False
    return not any(term in full.upper() for term in BLOCKED)   # substring, ignoring case


def _line(status: str, fields: list[str]) -> str:
    name = fields[1] if len(fields) > 1 else ""
    return f"{status}: {name}".rstrip()                 # an empty name gives "NOT VERIFIED:"


def validate_businesses(csv_data: str) -> str:
    return "\\n".join(_line("VERIFIED" if valid(f) else "NOT VERIFIED", f) for f in _rows(csv_data))
''', "One more early return in valid(): a blocked term anywhere in the uppercased full "
     "description, as a substring (so WORKSHOP is caught too). Only col5 is checked."),
        ('''BLOCKED = ("ONLINE STORE", "ECOMMERCE", "RETAIL", "SHOP", "GENERAL MERCHANDISE")
IGNORED = {"llc", "inc"}


def _rows(csv_data: str):
    for line in csv_data.strip().splitlines()[1:]:      # skip the header
        if line.strip():
            yield [field.strip() for field in line.split(",")]


def _words(text: str) -> set[str]:
    return {w for w in text.lower().split() if w not in IGNORED}


def valid(fields: list[str]) -> bool:
    if len(fields) != 6 or not all(fields):
        return False
    _, name, _, short, full, _ = fields
    if not 5 <= len(full) <= 31:
        return False
    if any(term in full.upper() for term in BLOCKED):
        return False
    name_words = _words(name)
    matched = name_words & (_words(short) | _words(full))
    return bool(name_words) and 2 * len(matched) >= len(name_words)   # at least half, no floats


def _line(status: str, fields: list[str]) -> str:
    name = fields[1] if len(fields) > 1 else ""
    return f"{status}: {name}".rstrip()                 # an empty name gives "NOT VERIFIED:"


def validate_businesses(csv_data: str) -> str:
    return "\\n".join(_line("VERIFIED" if valid(f) else "NOT VERIFIED", f) for f in _rows(csv_data))
''', "Word matching works on sets: lower-case, split on whitespace, drop exactly 'llc' and "
     "'inc'. matched = name words found in short or full description. 'At least half' is "
     "2 * matched >= total, in integers; no name words left means a mismatch."),
        (None, "Error codes need to know which check failed, so valid() -> bool becomes check() -> code "
               "or None, keeping the checks in the same order (the first failure wins). Both public "
               "functions are now one-liners over check(), and validate_businesses keeps its output."),
    ],
}
