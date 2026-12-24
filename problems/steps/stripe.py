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
}
