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
    "stripe-transaction-fees": [
        ('''HEADER = "id,transaction_type,payment_provider,fee"
STANDARD = {"card": (0.029, 30), "klarna": (0.035, 50), "bank_transfer": (0.008, 0)}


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
''', "Read the header to map column names to positions (the order isn't fixed), so each "
     "row becomes a dict. A rate table keyed by provider, int() to round a positive fee down, "
     "and _line() for the output format."),
        ('''HEADER = "id,transaction_type,payment_provider,fee"
STANDARD = {"card": (0.029, 30), "klarna": (0.035, 50), "bank_transfer": (0.008, 0)}
IRELAND = {"card": (0.019, 20), "klarna": (0.025, 40)}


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
''', "Two independent rules: the status decides whether there's a fee at all, and "
     "get_fee_config() decides the rate. Keeping them apart is what the prompt asks for, and "
     "it means part 3 only has to change where the rates come from."),
        (None, "Rates now come from the caller's table, with two fallbacks (unknown country, then a "
               "provider missing from a country). The discount depends on how many completed "
               "transactions the merchant has had so far, so keep a running count per merchant and "
               "look up the tier for count + 1 before incrementing. Discount first, then round down."),
    ],
    "stripe-split-tender": [
        ('''def process_events(events: list[str], surcharge_rates: list[str]) -> list[str]:
    cards = {}                                   # customer -> [card_id, balance] (one card each)
    out = []
    for event in events:
        fields = event.split(",")
        if fields[1] == "ADD_GIFTCARD":
            _, _, customer, card_id, amount = fields[:5]
            card = cards.setdefault(customer, [card_id, 0])
            card[1] += int(amount)
            out.append("")
        elif fields[1] == "CHARGE":
            _, _, charge_id, customer, amount, zip_code = fields
            amount = int(amount)
            card_id, balance = cards.get(customer, [None, 0])
            take = min(balance, amount)          # gift card first
            if take:
                cards[customer][1] -= take
                out.append(f"{amount - take},{card_id}:{take}")
            else:
                out.append(str(amount))
        else:
            out.append("")
    return out
''', "One card per customer, so a dict of [card_id, balance] is enough. A charge takes "
     "min(balance, amount) from the gift card and the rest goes to the credit card; the output "
     "only lists the card when it was actually debited."),
        ('''from collections import defaultdict
from dataclasses import dataclass

NEVER = float("inf")   # valid_before of a card that doesn't expire


@dataclass
class GiftCard:
    card_id: str
    balance: int
    valid_before: float


class SplitTender:
    def __init__(self):
        self.cards: dict[str, list[GiftCard]] = defaultdict(list)  # customer -> cards

    def add_gift_card(self, customer: str, card_id: str, amount: int, valid_before: float) -> str:
        self.cards[customer].append(GiftCard(card_id, amount, valid_before))
        return ""

    def charge(self, now: int, charge_id: str, customer: str, amount: int, zip_code: str) -> str:
        valid = [card for card in self.cards[customer] if now < card.valid_before]
        self.cards[customer] = valid                     # expired balances are gone for good
        used = {}
        remaining = amount
        for card in sorted(valid, key=lambda c: (c.valid_before, c.card_id)):
            if remaining == 0:
                break
            take = min(card.balance, remaining)
            if take:
                card.balance -= take
                remaining -= take
                used[card.card_id] = take
        return ",".join([str(remaining)] + [f"{cid}:{amt}" for cid, amt in sorted(used.items())])


def process_events(events: list[str], surcharge_rates: list[str]) -> list[str]:
    tender = SplitTender()
    out = []
    for event in events:
        fields = event.split(",")
        kind = fields[1]
        if kind == "ADD_GIFTCARD":
            _, _, customer, card_id, amount, *rest = fields
            valid_before = int(rest[0]) if rest and rest[0] else NEVER
            out.append(tender.add_gift_card(customer, card_id, int(amount), valid_before))
        elif kind == "CHARGE":
            now, _, charge_id, customer, amount, zip_code = fields
            out.append(tender.charge(int(now), charge_id, customer, int(amount), zip_code))
        else:
            out.append("")
    return out
''', "Several cards with expiry and an ordering rule: time for a GiftCard dataclass and a "
     "SplitTender class holding the state, with process_events() reduced to parsing. Drop "
     "expired cards first, then drain the rest sorted by (valid_before, card_id); a missing "
     "expiry is infinity, so it sorts last. Output is sorted by card id, not usage order."),
        ('''import bisect
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction

NEVER = float("inf")   # valid_before of a card that doesn't expire


@dataclass
class GiftCard:
    card_id: str
    balance: int
    valid_before: float


class SplitTender:
    def __init__(self, surcharge_rates: list[str]):
        ranges = []
        for entry in surcharge_rates:
            zips, rate = entry.split(":")
            low, high = zips.split("-")
            ranges.append((int(low), int(high), Fraction(rate)))   # Fraction("0.05"): exact
        ranges.sort()
        self.range_starts = [low for low, _, _ in ranges]
        self.ranges = ranges
        self.cards: dict[str, list[GiftCard]] = defaultdict(list)  # customer -> cards

    def rate_for(self, zip_code: str) -> Fraction:
        z = int(zip_code)
        i = bisect.bisect_right(self.range_starts, z) - 1
        if i >= 0 and z <= self.ranges[i][1]:
            return self.ranges[i][2]
        return Fraction(0)

    def add_gift_card(self, customer: str, card_id: str, amount: int, valid_before: float) -> str:
        self.cards[customer].append(GiftCard(card_id, amount, valid_before))
        return ""

    def charge(self, now: int, charge_id: str, customer: str, amount: int, zip_code: str) -> str:
        valid = [card for card in self.cards[customer] if now < card.valid_before]
        self.cards[customer] = valid                     # expired balances are gone for good
        used = {}
        remaining = amount
        for card in sorted(valid, key=lambda c: (c.valid_before, c.card_id)):
            if remaining == 0:
                break
            take = min(card.balance, remaining)
            if take:
                card.balance -= take
                remaining -= take
                used[card.card_id] = take
        card_total = int(remaining * (1 + self.rate_for(zip_code)))   # surcharge: card part only
        return ",".join([str(card_total)] + [f"{cid}:{amt}" for cid, amt in sorted(used.items())])


def process_events(events: list[str], surcharge_rates: list[str]) -> list[str]:
    tender = SplitTender(surcharge_rates)
    out = []
    for event in events:
        fields = event.split(",")
        kind = fields[1]
        if kind == "ADD_GIFTCARD":
            _, _, customer, card_id, amount, *rest = fields
            valid_before = int(rest[0]) if rest and rest[0] else NEVER
            out.append(tender.add_gift_card(customer, card_id, int(amount), valid_before))
        elif kind == "CHARGE":
            now, _, charge_id, customer, amount, zip_code = fields
            out.append(tender.charge(int(now), charge_id, customer, int(amount), zip_code))
        else:
            out.append("")
    return out
''', "Surcharge ranges are sorted and non-overlapping, so bisect on their starts finds the "
     "candidate range in O(log n). Fraction('0.05') keeps the rate exact, so "
     "remaining * (1 + rate) has no float error before rounding. Only the credit-card part is "
     "surcharged."),
        (None, "A refund needs to know what the charge put on the credit card, so charge() now records "
               "(customer, card total) per charge id. Refund to the card first, capped at that total; "
               "the rest becomes a non-expiring REFUND_<id> gift card via add_gift_card(), which the "
               "part 2 ordering already places after the expiring cards."),
    ],
    "stripe-ledger": [
        ('''import heapq

SETTLE_DELAY = {"WIRE": 0, "ACH": 1}   # days after submission


class Ledger:
    def __init__(self) -> None:
        self.balances: dict[str, int] = {}                  # settled balance per account
        self.pending: list[tuple[int, int, str, int]] = []  # (settle day, seq, account, amount)
        self.seq = 0

    def init(self, account: str, balance: int) -> None:
        self.balances.setdefault(account, balance)          # only the first INIT counts

    def fund(self, day: int, account: str, method: str, amount: int) -> None:
        if account not in self.balances:
            return
        self.seq += 1
        heapq.heappush(self.pending, (day + SETTLE_DELAY[method], self.seq, account, amount))

    def balance(self, day: int, account: str) -> str:
        while self.pending and self.pending[0][0] <= day:   # settle everything due by today
            _, _, settled_account, amount = heapq.heappop(self.pending)
            self.balances[settled_account] += amount
        return str(self.balances[account]) if account in self.balances else "FAILURE"


def process_ledger(commands: list[str]) -> str:
    ledger = Ledger()
    results = []
    for command in commands:
        parts = command.split()
        if parts[0] == "INIT":
            ledger.init(parts[1], int(parts[-1]))           # also accepts INIT acct USD 100
        elif parts[0] == "FUND":
            ledger.fund(int(parts[1]), parts[2], parts[3], int(parts[4]))
        elif parts[0] == "BALANCE":
            results.append(ledger.balance(int(parts[1]), parts[2]))
    return ",".join(results)
''', "Funding settles in the future, so keep pending amounts in a min-heap by settlement "
     "day (a sequence number keeps ties stable) and move everything due into balances when a "
     "BALANCE asks. A Ledger class keeps the parsing loop thin."),
        ('''import heapq


def is_weekend(day: int) -> bool:
    return day % 7 in (6, 0)            # day 1 is Monday


def next_business_day(day: int) -> int:
    """The first business day strictly after `day`."""
    day += 1
    while is_weekend(day):
        day += 1
    return day


def effective_day(method: str, day: int) -> int:
    if method != "STABLECOIN" and is_weekend(day):
        return next_business_day(day)    # a weekend WIRE or ACH counts from Monday
    return day


def settlement_day(method: str, effective: int) -> int:
    return next_business_day(effective) if method == "ACH" else effective


class Ledger:
    def __init__(self) -> None:
        self.balances: dict[str, int] = {}                  # settled balance per account
        self.pending: list[tuple[int, int, str, int]] = []  # (settle day, seq, account, amount)
        self.seq = 0

    def init(self, account: str, balance: int) -> None:
        self.balances.setdefault(account, balance)          # only the first INIT counts

    def fund(self, day: int, account: str, method: str, amount: int) -> None:
        if account not in self.balances:
            return
        self.seq += 1
        settle = settlement_day(method, effective_day(method, day))
        heapq.heappush(self.pending, (settle, self.seq, account, amount))

    def balance(self, day: int, account: str) -> str:
        while self.pending and self.pending[0][0] <= day:   # settle everything due by today
            _, _, settled_account, amount = heapq.heappop(self.pending)
            self.balances[settled_account] += amount
        return str(self.balances[account]) if account in self.balances else "FAILURE"


def process_ledger(commands: list[str]) -> str:
    ledger = Ledger()
    results = []
    for command in commands:
        parts = command.split()
        if parts[0] == "INIT":
            ledger.init(parts[1], int(parts[-1]))           # also accepts INIT acct USD 100
        elif parts[0] == "FUND":
            ledger.fund(int(parts[1]), parts[2], parts[3], int(parts[4]))
        elif parts[0] == "BALANCE":
            results.append(ledger.balance(int(parts[1]), parts[2]))
    return ",".join(results)
''', "The calendar rules go into small pure helpers: is_weekend(), next_business_day(), "
     "effective_day() (when the request counts as submitted) and settlement_day() (when it "
     "lands). Keeping 'effective' and 'settlement' separate is the key: part 3 changes the "
     "first and part 4 counts limits on it."),
        ('''import heapq

CUTOFF_HOUR = {"WIRE": 17, "ACH": 20}


def is_weekend(day: int) -> bool:
    return day % 7 in (6, 0)            # day 1 is Monday


def next_business_day(day: int) -> int:
    """The first business day strictly after `day`."""
    day += 1
    while is_weekend(day):
        day += 1
    return day


def parse_time(text: str) -> tuple[int, int]:
    day, _, hour = text.partition(",")   # "5" or "5,16"
    return int(day), int(hour or 0)


def effective_day(method: str, day: int, hour: int) -> int:
    if method == "STABLECOIN":
        return day                       # no cutoffs, no weekends
    if is_weekend(day) or hour >= CUTOFF_HOUR[method]:
        return next_business_day(day)
    return day


def settlement_day(method: str, effective: int) -> int:
    return next_business_day(effective) if method == "ACH" else effective


class Ledger:
    def __init__(self) -> None:
        self.balances: dict[str, int] = {}                  # settled balance per account
        self.pending: list[tuple[int, int, str, int]] = []  # (settle day, seq, account, amount)
        self.seq = 0

    def init(self, account: str, balance: int) -> None:
        self.balances.setdefault(account, balance)          # only the first INIT counts

    def fund(self, day: int, hour: int, account: str, method: str, amount: int) -> None:
        if account not in self.balances:
            return
        effective = effective_day(method, day, hour)
        self.seq += 1
        heapq.heappush(self.pending, (settlement_day(method, effective), self.seq, account, amount))

    def balance(self, day: int, account: str) -> str:
        while self.pending and self.pending[0][0] <= day:   # settle everything due by today
            _, _, settled_account, amount = heapq.heappop(self.pending)
            self.balances[settled_account] += amount
        return str(self.balances[account]) if account in self.balances else "FAILURE"


def process_ledger(commands: list[str]) -> str:
    ledger = Ledger()
    results = []
    for command in commands:
        parts = command.split()
        if parts[0] == "INIT":
            ledger.init(parts[1], int(parts[-1]))           # also accepts INIT acct USD 100
        elif parts[0] == "FUND":
            day, hour = parse_time(parts[1])
            ledger.fund(day, hour, parts[2], parts[3], int(parts[4]))
        elif parts[0] == "BALANCE":
            day, _ = parse_time(parts[1])
            results.append(ledger.balance(day, parts[2]))
    return ",".join(results)
''', "Timestamps gain an optional hour, so parse_time() returns (day, hour) and a bare day "
     "means hour 0. Cutoffs live in a table, and effective_day() gains one condition: at or "
     "after the cutoff, use the next business day. Settlement is unchanged."),
        (None, "ACH limits are counted on the effective day and its week, per account, so keep two "
               "running totals keyed by (account, day) and (account, week). Check both before "
               "accepting and only add to them when accepted, so a rejected request uses no limit. "
               "Week number is (day - 1) // 7."),
    ],
    'stripe-region-router': [
        ('''import sys

class Datacenter:
    __slots__ = ("name", "lat", "lon", "capacity", "healthy", "load")

    def __init__(self, name: str, lat: float, lon: float, capacity: int):
        self.name = name
        self.lat = lat
        self.lon = lon
        self.capacity = capacity
        self.healthy = True
        self.load = 0


def valid_point(lat: float, lon: float) -> bool:
    return -90 <= lat <= 90 and -180 <= lon <= 180      # False for NaN too


class Router:
    def __init__(self) -> None:
        self.datacenters: dict[str, Datacenter] = {}

    def register(self, name: str, lat: float, lon: float, capacity: int) -> str:
        if not valid_point(lat, lon) or capacity <= 0 or name in self.datacenters:
            return "ERROR"                                # validate everything before mutating
        self.datacenters[name] = Datacenter(name, lat, lon, capacity)
        return "OK"

    def set_healthy(self, name: str, healthy: bool) -> str:
        datacenter = self.datacenters.get(name)
        if datacenter is None:
            return "ERROR"
        datacenter.healthy = healthy                      # load is kept
        return "OK"

    def execute(self, parts: list[str]) -> str:
        command = parts[0]
        try:
            if command == "REGISTER":
                return self.register(parts[1], float(parts[2]), float(parts[3]), int(parts[4]))
            if command == "SET_HEALTHY":
                return self.set_healthy(parts[1], parts[2].lower() == "true")
        except (ValueError, IndexError, TypeError):       # bad number, missing argument
            return "ERROR"
        return "ERROR"                                    # unknown command


def main() -> None:
    router = Router()
    out = [router.execute(line.split()) for line in sys.stdin.read().splitlines() if line.strip()]
    if out:
        sys.stdout.write("\\n".join(out) + "\\n")


if __name__ == "__main__":
    main()
''',
         'A command processor: a Router holding datacenters by name, one method per command, and execute() mapping a split line to a method. Bad numbers and missing arguments become ERROR in one try/except around the parsing. Validate everything before inserting, so a rejected REGISTER leaves no trace.'),
        ('''import math
import sys

R_KM = 6371


class Datacenter:
    __slots__ = ("name", "lat", "lon", "capacity", "healthy", "load")

    def __init__(self, name: str, lat: float, lon: float, capacity: int):
        self.name = name
        self.lat = lat
        self.lon = lon
        self.capacity = capacity
        self.healthy = True
        self.load = 0


def valid_point(lat: float, lon: float) -> bool:
    return -90 <= lat <= 90 and -180 <= lon <= 180      # False for NaN too


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> int:
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = math.radians(lat2 - lat1), math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    a = min(1.0, a)   # antipodal points: rounding can make a = 1.0000000000000002
    return round(R_KM * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a)))


class Router:
    def __init__(self) -> None:
        self.datacenters: dict[str, Datacenter] = {}

    def register(self, name: str, lat: float, lon: float, capacity: int) -> str:
        if not valid_point(lat, lon) or capacity <= 0 or name in self.datacenters:
            return "ERROR"                                # validate everything before mutating
        self.datacenters[name] = Datacenter(name, lat, lon, capacity)
        return "OK"

    def set_healthy(self, name: str, healthy: bool) -> str:
        datacenter = self.datacenters.get(name)
        if datacenter is None:
            return "ERROR"
        datacenter.healthy = healthy                      # load is kept
        return "OK"

    def distance(self, lat1: float, lon1: float, lat2: float, lon2: float) -> str:
        if not (valid_point(lat1, lon1) and valid_point(lat2, lon2)):
            return "ERROR"
        return str(haversine_km(lat1, lon1, lat2, lon2))

    def execute(self, parts: list[str]) -> str:
        command = parts[0]
        try:
            if command == "REGISTER":
                return self.register(parts[1], float(parts[2]), float(parts[3]), int(parts[4]))
            if command == "SET_HEALTHY":
                return self.set_healthy(parts[1], parts[2].lower() == "true")
            if command == "DISTANCE":
                return self.distance(*(float(p) for p in parts[1:5]))
        except (ValueError, IndexError, TypeError):       # bad number, missing argument
            return "ERROR"
        return "ERROR"                                    # unknown command


def main() -> None:
    router = Router()
    out = [router.execute(line.split()) for line in sys.stdin.read().splitlines() if line.strip()]
    if out:
        sys.stdout.write("\\n".join(out) + "\\n")


if __name__ == "__main__":
    main()
''',
         'Haversine is a pure function, so write it on its own: radians, the formula, round(). Clamp a to at most 1.0, since floating-point rounding on antipodal points can push it just past 1 and make sqrt(1 - a) fail. DISTANCE validates both points and reuses valid_point() from part 1.'),
        (None,
         "ROUTE composes what exists: score healthy datacenters by (rounded distance, name), so a plain sort gives the tie-break, then take the first with spare capacity and bump its load. The candidates list includes full ones; with none healthy the line is just 'None', hence the rstrip()."),
    ],
    'stripe-fraud-rings': [
        ('''from collections import defaultdict


class UnionFind:
    def __init__(self):
        self.parent: dict[str, str] = {}
        self.size: dict[str, int] = {}

    def add(self, x: str) -> None:
        if x not in self.parent:
            self.parent[x] = x
            self.size[x] = 1

    def find(self, x: str) -> str:
        root = x
        while self.parent[root] != root:
            root = self.parent[root]
        while x != root:                      # path compression, no recursion
            nxt = self.parent[x]
            self.parent[x] = root
            x = nxt
        return root

    def union(self, a: str, b: str) -> None:
        a, b = self.find(a), self.find(b)
        if a == b:
            return
        if self.size[a] < self.size[b]:
            a, b = b, a
        self.parent[b] = a
        self.size[a] += self.size[b]


def fraud_rings(transactions: list[str]) -> list[list[str]]:
    uf = UnionFind()
    first_user = {}                           # device -> first customer seen with it
    for line in transactions:
        customer, device = (f.strip() for f in line.split(":"))
        uf.add(customer)
        if device in first_user:
            uf.union(customer, first_user[device])
        else:
            first_user[device] = customer
    groups = defaultdict(list)
    for customer in uf.parent:
        groups[uf.find(customer)].append(customer)
    rings = [sorted(group) for group in groups.values()]
    return sorted(rings, key=lambda ring: (-len(ring), ring[0]))
''',
         'Rings are connected components, built incrementally: union-find over customers. For each device remember the first customer seen with it and union later ones with that customer; that links everyone on the device without comparing all pairs. Path compression and union by size keep it near O(n).'),
        ('''from collections import defaultdict


class UnionFind:
    def __init__(self):
        self.parent: dict[str, str] = {}
        self.size: dict[str, int] = {}

    def add(self, x: str) -> None:
        if x not in self.parent:
            self.parent[x] = x
            self.size[x] = 1

    def find(self, x: str) -> str:
        root = x
        while self.parent[root] != root:
            root = self.parent[root]
        while x != root:                      # path compression, no recursion
            nxt = self.parent[x]
            self.parent[x] = root
            x = nxt
        return root

    def union(self, a: str, b: str) -> None:
        a, b = self.find(a), self.find(b)
        if a == b:
            return
        if self.size[a] < self.size[b]:
            a, b = b, a
        self.parent[b] = a
        self.size[a] += self.size[b]


def parse(line: str):
    """'customer:device[:card]' -> (customer, device, card or None)."""
    fields = [f.strip() for f in line.split(":")]
    customer, device = fields[0], fields[1]
    card = fields[2] if len(fields) > 2 else None
    return customer, device, card


def group_customers(transactions: list[str]) -> list[list[str]]:
    uf = UnionFind()
    first_user = {}   # ("device", id) or ("card", id) -> first customer seen with it
    for line in transactions:
        customer, device, card = parse(line)
        uf.add(customer)
        for key in (("device", device), ("card", card)):   # separate namespaces
            if key[1] is None:
                continue
            if key in first_user:
                uf.union(customer, first_user[key])
            else:
                first_user[key] = customer
    groups = defaultdict(list)
    for customer in uf.parent:
        groups[uf.find(customer)].append(customer)
    return [sorted(group) for group in groups.values()]


def fraud_rings(transactions: list[str]) -> list[list[str]]:
    return sorted(group_customers(transactions), key=lambda ring: (-len(ring), ring[0]))


def largest_ring(transactions: list[str]) -> int:
    return max((len(ring) for ring in group_customers(transactions)), default=0)
''',
         "Cards link customers exactly like devices, so the same loop handles both, keyed as ('device', id) and ('card', id) so equal strings across the two don't collide. Parsing moves into parse(), and grouping into group_customers(), which fraud_rings() and largest_ring() now share."),
        (None,
         'Risk is computed per ring after grouping, so group_customers() is reused unchanged and zero-risk customers are filtered only when averaging: they still link others. Keep the last risk per customer in a dict (later writes overwrite), skip rings left empty, and sort highest first.'),
    ],
    'stripe-deploy-windows': [
        ('''import sys

WEEK = 10_080   # minutes; 0 is Monday 00:00, intervals are half-open [start, end)


def merge(intervals: list[tuple[int, int]]) -> list[list[int]]:
    """Sorted union; overlapping or touching intervals become one."""
    merged = []
    for start, end in sorted(intervals):
        if start >= end:
            continue
        if merged and start <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])
    return merged


def subtract(allowed: list[list[int]], freeze: list[list[int]]) -> list[list[int]]:
    """allowed minus freeze; both merged and sorted. Two pointers, O(a + f)."""
    result, j = [], 0
    for start, end in allowed:
        while j < len(freeze) and freeze[j][1] <= start:
            j += 1
        k = j
        while k < len(freeze) and freeze[k][0] < end:
            if freeze[k][0] > start:
                result.append([start, freeze[k][0]])
            start = max(start, freeze[k][1])
            k += 1
        if start < end:
            result.append([start, end])
    return result


def deployable(rows: list[tuple[int, int, str]]) -> list[list[int]]:
    allowed = merge([(s, e) for s, e, kind in rows if kind == "allowed"])
    freeze = merge([(s, e) for s, e, kind in rows if kind == "freeze"])
    return subtract(allowed, freeze)            # pieces come out sorted and never touch


def part1(lines: list[str]) -> list[list[int]]:
    fields = (line.split(",") for line in lines)
    return deployable([(int(start), int(end), kind.strip()) for start, end, kind in fields])


def main() -> None:
    lines = [line.strip() for line in sys.stdin.read().splitlines() if line.strip()]
    if not lines:
        return
    mode, rows = lines[0], lines[1:]
    windows = part1(rows)
    for start, end in windows:
        print(start, end)


if __name__ == "__main__":
    main()
''',
         'Classic interval arithmetic: merge each type (sort, join overlapping or touching intervals), then subtract freeze from allowed with two pointers. Each allowed interval is cut at every freeze that overlaps it. Half-open intervals make the boundaries simple: [540, 570) and [570, 585) touch without overlapping.'),
        (None,
         "The part 1 pipeline stays as deployable(); part 2 only changes what goes in and what comes out. In: to_utc() converts each local interval and splits one that crosses the week boundary. Out: trim to the earliest start, then enforce the minimum length and k. Keep the length when converting, so a full-week interval doesn't collapse to [x, x)."),
    ],
    'stripe-rule-parser': [
        ('''def apply_rules(rules: list[str], transactions: list[dict]) -> list[str]:
    parsed = []
    for rule in rules:                              # parse once, not once per transaction
        action, _if, field = rule.split()
        parsed.append((action.lower(), field))
    return [next((action for action, field in parsed if txn.get(field) is True), "accept")
            for txn in transactions]
''',
         "Each rule is three words, so split() is enough for now. Parse every rule once up front, then for each transaction take the first rule that holds with next(..., 'accept'). 'is True' rejects 1 and 'true', as the prompt requires."),
        ('''import operator
import re

TOKEN = re.compile(r"""\\s*(?:
    (?P<string>"[^"]*")
  | (?P<number>-?\\d+(?:\\.\\d+)?)
  | (?P<op>>=|<=|!=|=|>|<)
  | (?P<word>[A-Za-z_]\\w*)
)""", re.VERBOSE)

ORDER = {">": operator.gt, ">=": operator.ge, "<": operator.lt, "<=": operator.le}
MISSING = object()


def tokenize(text: str) -> list[tuple[str, object]]:
    tokens, pos, text = [], 0, text.strip()
    while pos < len(text):
        m = TOKEN.match(text, pos)
        pos = m.end()
        if m["string"] is not None:
            tokens.append(("literal", m["string"][1:-1]))       # quotes off; spaces, AND, OR kept
        elif m["number"] is not None:
            n = m["number"]
            tokens.append(("literal", float(n) if "." in n else int(n)))
        elif m["op"]:
            tokens.append(("op", m["op"]))
        elif m["word"].upper() in ("AND", "OR"):
            tokens.append((m["word"].upper(), None))
        else:
            tokens.append(("field", m["word"]))
    return tokens


class Parser:
    """expr := term (OR term)*    term := factor (AND factor)*
    factor := operand op operand | field"""

    def __init__(self, tokens):
        self.tokens, self.i = tokens, 0

    def peek(self):
        return self.tokens[self.i][0] if self.i < len(self.tokens) else None

    def take(self):
        self.i += 1
        return self.tokens[self.i - 1]

    def expr(self):
        node = self.term()
        while self.peek() == "OR":
            self.take()
            node = ("or", node, self.term())
        return node

    def term(self):
        node = self.factor()
        while self.peek() == "AND":                 # AND binds tighter than OR
            self.take()
            node = ("and", node, self.factor())
        return node

    def factor(self):
        left = self.take()
        if self.peek() == "op":
            op = self.take()[1]
            return ("cmp", left, op, self.take())
        return ("flag", left[1])


def kind(value) -> str:
    if isinstance(value, bool):                     # bool is an int subclass: check it first
        return "bool"
    if isinstance(value, (int, float)):
        return "number"
    return "string" if isinstance(value, str) else "other"


def holds(node, txn: dict) -> bool:
    tag = node[0]
    if tag == "and":
        return holds(node[1], txn) and holds(node[2], txn)
    if tag == "or":
        return holds(node[1], txn) or holds(node[2], txn)
    if tag == "flag":
        return txn.get(node[1]) is True
    _, left, op, right = node
    a, b = (txn.get(v, MISSING) if k == "field" else v for k, v in (left, right))
    if a is MISSING or b is MISSING:
        return False                                # a missing field fails every comparison
    if op in ("=", "!="):
        equal = kind(a) == kind(b) and a == b
        return equal if op == "=" else not equal
    return kind(a) == kind(b) == "number" and ORDER[op](a, b)


def apply_rules(rules: list[str], transactions: list[dict]) -> list[str]:
    parsed = []
    for rule in rules:                              # parse once, not once per transaction
        action, _if, condition = rule.split(None, 2)
        parsed.append((action.lower(), Parser(tokenize(condition)).expr()))
    return [next((action for action, cond in parsed if holds(cond, txn)), "accept")
            for txn in transactions]
''',
         "Comparisons, quoted strings with spaces and AND/OR (any case) make splitting on spaces unsafe, so tokenize with one regex (strings first, so 'Black and Decker' stays one token) and write a small recursive-descent parser: expr handles OR, term handles AND, which is what makes AND bind tighter. The parser builds a tuple tree; holds() evaluates it, with kind() keeping types apart (bool before number, since bool is an int)."),
        (None,
         "With a grammar in place, parentheses are one more token type and one more case in factor(): '(' expr ')'. Because strings are matched before parens in the tokenizer, a parenthesis inside a string literal stays part of the string. Nothing else changes, which is the payoff for building a real parser in part 2."),
    ],
    'stripe-async-events': [
        ('''from dataclasses import dataclass


@dataclass
class Payment:
    payment_id: str
    merchant_id: str
    last_event_at: int
    state: str = "created"
    authorized: int = 0
    captured: int = 0

    def row(self) -> str:
        return (f"{self.payment_id},{self.merchant_id},{self.state},"
                f"{self.authorized},{self.captured},{self.last_event_at}")


class EventProcessor:
    def __init__(self) -> None:
        self.seen: set[str] = set()                 # every event_id received so far
        self.payments: dict[str, Payment] = {}      # insertion order = creation order

    def process(self, line: str) -> None:
        event_id, time, event_type, payment_id, action, merchant_id, amount = line.split(",")
        if event_id in self.seen:                   # a repeated event is skipped
            return
        self.seen.add(event_id)
        if action == "create":
            self.payments[payment_id] = Payment(payment_id, merchant_id, int(time))
            return
        payment = self.payments[payment_id]         # part 1: events arrive in a valid order
        if action == "authorize":
            payment.authorized += int(amount)
            payment.state = "authorized"
        elif action == "capture":
            payment.captured += int(amount)
            done = payment.captured == payment.authorized
            payment.state = "successful" if done else "partially_captured"
        payment.last_event_at = int(time)


def process_events(events: list[str]) -> list[str]:
    processor = EventProcessor()
    for line in events:
        processor.process(line)
    return [payment.row() for payment in processor.payments.values()]
''',
         'A Payment dataclass with a row() method, payments in a dict (insertion order is creation order), and a seen set for idempotency: a repeated event_id is skipped before anything else. Events arrive in a valid order here, so apply each one directly.'),
        ('''from dataclasses import dataclass

# Which events each state accepts (None: the payment doesn't exist yet).
VALID = {
    None: {"create"},
    "created": {"authorize"},
    "authorized": {"authorize", "capture"},
    "partially_captured": {"capture"},
    "successful": set(),
}


@dataclass
class Payment:
    payment_id: str
    merchant_id: str
    last_event_at: int
    state: str = "created"
    authorized: int = 0
    captured: int = 0

    def row(self) -> str:
        return (f"{self.payment_id},{self.merchant_id},{self.state},"
                f"{self.authorized},{self.captured},{self.last_event_at}")


class EventProcessor:
    def __init__(self) -> None:
        self.seen: set[str] = set()                 # every event_id received so far
        self.payments: dict[str, Payment] = {}      # insertion order = creation order

    def process(self, line: str) -> None:
        event_id, time, event_type, payment_id, action, merchant_id, amount = line.split(",")
        if event_id in self.seen:                   # the first row with this id used it up
            return
        self.seen.add(event_id)

        payment = self.payments.get(payment_id)
        if action not in VALID[payment.state if payment else None]:
            return                                  # out of order: ignore it entirely

        if action == "create":
            self.payments[payment_id] = Payment(payment_id, merchant_id, int(time))
            return
        if action == "authorize":
            payment.authorized += int(amount)
            payment.state = "authorized"
        else:
            payment.captured += int(amount)
            done = payment.captured == payment.authorized
            payment.state = "successful" if done else "partially_captured"
        payment.last_event_at = int(time)


def process_events(events: list[str]) -> list[str]:
    processor = EventProcessor()
    for line in events:
        processor.process(line)
    return [payment.row() for payment in processor.payments.values()]
''',
         "Out-of-order events need a state machine. Write the prompt's table as a dict from state to allowed actions (None for 'doesn't exist yet') and check it before applying anything; an invalid event changes nothing but still uses up its event_id."),
        ('''from dataclasses import dataclass

# Which events each state accepts (None: the payment doesn't exist yet).
VALID = {
    None: {"create"},
    "created": {"authorize"},
    "authorized": {"authorize", "capture"},
    "partially_captured": {"capture"},
    "successful": {"refund"},
    "refunded": set(),
}


@dataclass
class Payment:
    payment_id: str
    merchant_id: str
    last_event_at: int
    state: str = "created"
    authorized: int = 0
    captured: int = 0

    def row(self) -> str:
        return (f"{self.payment_id},{self.merchant_id},{self.state},"
                f"{self.authorized},{self.captured},{self.last_event_at}")


class EventProcessor:
    def __init__(self) -> None:
        self.seen: set[str] = set()                 # every event_id received so far
        self.payments: dict[str, Payment] = {}      # insertion order = creation order

    def process(self, line: str) -> None:
        event_id, time, event_type, payment_id, action, merchant_id, amount = line.split(",")
        if event_id in self.seen:                   # the first row with this id used it up
            return
        self.seen.add(event_id)

        if event_type == "refund":
            action = "refund"
        elif event_type != "payment":
            return

        payment = self.payments.get(payment_id)
        if action not in VALID[payment.state if payment else None]:
            return                                  # out of order: ignore it entirely

        if action == "create":
            self.payments[payment_id] = Payment(payment_id, merchant_id, int(time))
            return
        if action == "authorize":
            payment.authorized += int(amount)
            payment.state = "authorized"
        elif action == "capture":
            payment.captured += int(amount)
            done = payment.captured == payment.authorized
            payment.state = "successful" if done else "partially_captured"
        else:
            payment.state = "refunded"
        payment.last_event_at = int(time)


def process_events(events: list[str]) -> list[str]:
    processor = EventProcessor()
    for line in events:
        processor.process(line)
    return [payment.row() for payment in processor.payments.values()]
''',
         "Refunds are a new row in the table (successful accepts refund, refunded accepts nothing) and one more branch: a refund event is treated as action 'refund' and only changes the state and last_event_at."),
        (None,
         'A blocked-merchant set, filled by merchant_update events with a score of 80 or more and never emptied. The only rule it adds is an extra guard after the state check: an authorize for a blocked merchant is ignored. Captures and refunds still go through.'),
    ],
    'stripe-usage-billing': [
        ('''from collections import defaultdict


def calculate_monthly_charges(subscriptions: list[str], changes: list[str],
                              pricing: list[str], usage: list[str]) -> list[list[str]]:
    totals = defaultdict(int)
    for row in subscriptions:
        user, _sub, cost = row.split(",")
        totals[user] += int(cost)
    return [[user, str(totals[user])] for user in sorted(totals)]
''',
         'Group by user and sum. Sorting the user ids at the end gives deterministic output.'),
        ('''from collections import defaultdict

DAYS = 30   # every billing cycle; totals are kept multiplied by 30 so they stay whole


def subscription_totals(subscriptions: list[str], changes: list[str]) -> dict[str, int]:
    """Each user's subscription charge times 30 (exact: no rounding yet)."""
    totals = defaultdict(int)
    active = {}                                     # subscription id -> (user, cost, start day)
    for row in subscriptions:
        user, sub, cost = row.split(",")
        totals[user] += 0
        active[sub] = (user, int(cost), 1)
    parsed = []
    for row in changes:
        user, old, new, cost, day = row.split(",")
        parsed.append((int(day), user, old, new, int(cost)))
    parsed.sort(key=lambda change: change[0])       # a chain's days strictly increase
    for day, user, old, new, cost in parsed:
        totals[user] += 0
        if old != "-":                              # "-" adds a subscription without replacing one
            _, old_cost, start = active.pop(old)
            totals[user] += old_cost * (day - start)
        active[new] = (user, cost, day)
    for user, cost, start in active.values():       # still active at the end of day 30
        totals[user] += cost * (DAYS + 1 - start)
    return totals


def calculate_monthly_charges(subscriptions: list[str], changes: list[str],
                              pricing: list[str], usage: list[str]) -> list[list[str]]:
    totals = subscription_totals(subscriptions, changes)
    return [[user, str(totals[user] // DAYS)] for user in sorted(totals)]   # floor once, at the end
''',
         'Proration needs exact fractions, so keep every total multiplied by 30 (cost x days is an integer) and floor once at the end with // 30. Track active subscriptions as id -> (user, cost, start day); sort changes by day so a chain is followed in order, close the old one at the change day and open the new one. Whatever is still active runs to day 31.'),
        ('''from collections import defaultdict

DAYS = 30   # every billing cycle; totals are kept multiplied by 30 so they stay whole


def subscription_totals(subscriptions: list[str], changes: list[str]) -> dict[str, int]:
    """Each user's subscription charge times 30 (exact: no rounding yet)."""
    totals = defaultdict(int)
    active = {}                                     # subscription id -> (user, cost, start day)
    for row in subscriptions:
        user, sub, cost = row.split(",")
        totals[user] += 0
        active[sub] = (user, int(cost), 1)
    parsed = []
    for row in changes:
        user, old, new, cost, day = row.split(",")
        parsed.append((int(day), user, old, new, int(cost)))
    parsed.sort(key=lambda change: change[0])       # a chain's days strictly increase
    for day, user, old, new, cost in parsed:
        totals[user] += 0
        if old != "-":                              # "-" adds a subscription without replacing one
            _, old_cost, start = active.pop(old)
            totals[user] += old_cost * (day - start)
        active[new] = (user, cost, day)
    for user, cost, start in active.values():       # still active at the end of day 30
        totals[user] += cost * (DAYS + 1 - start)
    return totals


def calculate_monthly_charges(subscriptions: list[str], changes: list[str],
                              pricing: list[str], usage: list[str]) -> list[list[str]]:
    totals = subscription_totals(subscriptions, changes)
    quantities = defaultdict(int)                   # (user, product) -> total quantity
    for row in usage:
        user, product, quantity = row.split(",")
        totals[user] += 0                           # a user with only zero usage still gets a row
        quantities[user, product] += int(quantity)
    prices = {}
    for row in pricing:
        product, price = row.split(",")
        prices[product] = int(price)
    for (user, product), quantity in quantities.items():
        totals[user] += DAYS * quantity * prices[product]   # totals are kept times 30
    return [[user, str(totals[user] // DAYS)] for user in sorted(totals)]
''',
         "Additions are a change with old id '-': skip the close step. Usage is summed per (user, product) first, then priced; it's added to the same times-30 totals so the single floor still applies. totals[user] += 0 makes sure every mentioned user gets a row."),
        ('''from collections import defaultdict

DAYS = 30   # every billing cycle; totals are kept multiplied by 30 so they stay whole


def subscription_totals(subscriptions: list[str], changes: list[str]) -> dict[str, int]:
    """Each user's subscription charge times 30 (exact: no rounding yet)."""
    totals = defaultdict(int)
    active = {}                                     # subscription id -> (user, cost, start day)
    for row in subscriptions:
        user, sub, cost = row.split(",")
        totals[user] += 0
        active[sub] = (user, int(cost), 1)
    parsed = []
    for row in changes:
        user, old, new, cost, day = row.split(",")
        parsed.append((int(day), user, old, new, int(cost)))
    parsed.sort(key=lambda change: change[0])       # a chain's days strictly increase
    for day, user, old, new, cost in parsed:
        totals[user] += 0
        if old != "-":                              # "-" adds a subscription without replacing one
            _, old_cost, start = active.pop(old)
            totals[user] += old_cost * (day - start)
        active[new] = (user, cost, day)
    for user, cost, start in active.values():       # still active at the end of day 30
        totals[user] += cost * (DAYS + 1 - start)
    return totals


def tier_ladders(pricing: list[str]) -> dict[str, list[tuple[float, int]]]:
    """Product -> [(upper bound, unit price)] sorted by bound; the unlimited tier is last."""
    ladders = defaultdict(list)
    for row in pricing:
        fields = row.split(",")
        product, price = fields[0], int(fields[-1])
        bound = float("inf") if len(fields) == 2 or fields[1] == "INF" else int(fields[1])
        ladders[product].append((bound, price))
    for ladder in ladders.values():
        ladder.sort()
    return ladders


def usage_charge(quantity: int, ladder: list[tuple[float, int]]) -> int:
    """Each unit at the price of its own tier (marginal pricing)."""
    charge, below = 0, 0                            # `below`: units already priced
    for bound, price in ladder:
        if quantity <= below:
            break
        units = min(quantity, bound) - below
        charge += int(units) * price
        below = bound
    return charge


def calculate_monthly_charges(subscriptions: list[str], changes: list[str],
                              pricing: list[str], usage: list[str]) -> list[list[str]]:
    totals = subscription_totals(subscriptions, changes)
    quantities = defaultdict(int)                   # (user, product) -> total quantity
    for row in usage:
        user, product, quantity = row.split(",")
        totals[user] += 0
        quantities[user, product] += int(quantity)
    ladders = tier_ladders(pricing)
    for (user, product), quantity in quantities.items():
        totals[user] += DAYS * usage_charge(quantity, ladders[product])
    return [[user, str(totals[user] // DAYS)] for user in sorted(totals)]
''',
         "Tiered pricing replaces the flat price lookup. tier_ladders() sorts each product's (bound, price) rows with INF last; usage_charge() walks the ladder, pricing min(quantity, bound) - below units at each tier. Summing usage per (user, product) before charging, already done in part 3, is what keeps the ladder from restarting."),
        (None,
         "Part 5 asks for nothing new: it's the combined invoice, which the pieces already produce. Use it as a review: changes sorted by day, exact times-30 totals, usage summed then laddered, one floor per user, every user listed and sorted."),
    ],
    'stripe-bikemap': [
        ('''import math
import time


class BikemapError(Exception):
    pass


class ApiError(BikemapError):
    def __init__(self, status: int, message: str | None = None):
        super().__init__(f"{status}: {message}" if message else str(status))
        self.status, self.message = status, message


class TransportError(BikemapError):
    pass


def haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * 6_371_000 * math.asin(math.sqrt(a))


# ---- part 1
def load_ride(ride: dict) -> tuple[str, list[tuple[float, float]]]:
    feature = next(f for f in ride["features"] if f["geometry"]["type"] == "LineString")
    points = [(pos[1], pos[0]) for pos in feature["geometry"]["coordinates"]]   # [lon, lat(, ele)]
    return feature["properties"]["name"], points


def summary(ride: dict) -> str:
    name, points = load_ride(ride)
    lats, lons = [p[0] for p in points], [p[1] for p in points]
    fmt = lambda lat, lon: f"{lat:.6f},{lon:.6f}"
    return "\\n".join([
        f"name: {name}",
        f"points: {len(points)}",
        f"start: {fmt(*points[0])}",
        f"end: {fmt(*points[-1])}",
        f"bbox: {fmt(min(lats), min(lons))},{fmt(max(lats), max(lons))}",
    ])
''',
         "GeoJSON stores [lon, lat], so swap the order when loading and keep (lat, lon) everywhere else. Find the LineString feature rather than assuming it's first. Format with :.6f and build the bounding box from min and max of each axis."),
        ('''import math
import time


class BikemapError(Exception):
    pass


class ApiError(BikemapError):
    def __init__(self, status: int, message: str | None = None):
        super().__init__(f"{status}: {message}" if message else str(status))
        self.status, self.message = status, message


class TransportError(BikemapError):
    pass


def haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * 6_371_000 * math.asin(math.sqrt(a))


# ---- part 1
def load_ride(ride: dict) -> tuple[str, list[tuple[float, float]]]:
    feature = next(f for f in ride["features"] if f["geometry"]["type"] == "LineString")
    points = [(pos[1], pos[0]) for pos in feature["geometry"]["coordinates"]]   # [lon, lat(, ele)]
    return feature["properties"]["name"], points


def summary(ride: dict) -> str:
    name, points = load_ride(ride)
    lats, lons = [p[0] for p in points], [p[1] for p in points]
    fmt = lambda lat, lon: f"{lat:.6f},{lon:.6f}"
    return "\\n".join([
        f"name: {name}",
        f"points: {len(points)}",
        f"start: {fmt(*points[0])}",
        f"end: {fmt(*points[-1])}",
        f"bbox: {fmt(min(lats), min(lons))},{fmt(max(lats), max(lons))}",
    ])


# ---- part 2
def render_ride(client, ride: dict, api_key: str, *, width: int = 640, height: int = 480) -> tuple[str, bytes]:
    _, points = load_ride(ride)
    body = {"width": width, "height": height,
            "paths": [{"points": [[lat, lon] for lat, lon in points]}]}
    try:
        response = client.post("/v1/render", json=body, headers={"X-Api-Key": api_key}, timeout=5)
    except (ConnectionError, TimeoutError) as exc:
        raise TransportError(str(exc)) from exc
    if response.status_code != 200:
        try:
            message = response.json()["error"]["message"]
        except Exception:                       # not JSON, or not the error shape
            message = None
        raise ApiError(response.status_code, message)
    return response.headers["X-Render-Id"], response.content
''',
         'One request, three outcomes: 200 returns the render id and raw bytes, another status raises ApiError with the message if the body has one, and no response raises TransportError. Parse the error body defensively: it may not be JSON.'),
        ('''import math
import time


class BikemapError(Exception):
    pass


class ApiError(BikemapError):
    def __init__(self, status: int, message: str | None = None):
        super().__init__(f"{status}: {message}" if message else str(status))
        self.status, self.message = status, message


class TransportError(BikemapError):
    pass


def haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * 6_371_000 * math.asin(math.sqrt(a))


# ---- part 1
def load_ride(ride: dict) -> tuple[str, list[tuple[float, float]]]:
    feature = next(f for f in ride["features"] if f["geometry"]["type"] == "LineString")
    points = [(pos[1], pos[0]) for pos in feature["geometry"]["coordinates"]]   # [lon, lat(, ele)]
    return feature["properties"]["name"], points


def summary(ride: dict) -> str:
    name, points = load_ride(ride)
    lats, lons = [p[0] for p in points], [p[1] for p in points]
    fmt = lambda lat, lon: f"{lat:.6f},{lon:.6f}"
    return "\\n".join([
        f"name: {name}",
        f"points: {len(points)}",
        f"start: {fmt(*points[0])}",
        f"end: {fmt(*points[-1])}",
        f"bbox: {fmt(min(lats), min(lons))},{fmt(max(lats), max(lons))}",
    ])


# ---- parts 2 and 3
RETRYABLE = {500, 502, 503, 504}
ATTEMPTS = 3


def call(client, method: str, path: str, api_key: str, **kwargs):
    """One API call with up to 3 attempts on 5xx or no response; never retries 4xx."""
    for attempt in range(1, ATTEMPTS + 1):
        try:
            response = getattr(client, method)(path, headers={"X-Api-Key": api_key}, timeout=5, **kwargs)
        except (ConnectionError, TimeoutError) as exc:
            if attempt == ATTEMPTS:
                raise TransportError(str(exc)) from exc
        else:
            if response.status_code == 200:
                return response
            if response.status_code not in RETRYABLE or attempt == ATTEMPTS:
                try:
                    message = response.json()["error"]["message"]
                except Exception:
                    message = None
                raise ApiError(response.status_code, message)
        time.sleep(0.05)                            # short backoff before the next attempt


def render_ride(client, ride: dict, api_key: str, *, width: int = 640, height: int = 480,
                annotate: bool = False) -> tuple[str, bytes]:
    _, points = load_ride(ride)
    positions = [[lat, lon] for lat, lon in points]
    path = {"points": positions}
    body = {"width": width, "height": height, "paths": [path]}
    if annotate:
        path["colors"] = ["#e4572e", "#2e86ab"]     # segment k gets colors[k % 2]
        body["markers"] = [{"at": positions[0], "kind": "start"}, {"at": positions[-1], "kind": "end"}]
    response = call(client, "post", "/v1/render", api_key, json=body)
    return response.headers["X-Render-Id"], response.content
''',
         'Retries apply to every call from now on, so move the request into call(client, method, path, ...): up to 3 attempts on 5xx or no response, a short sleep between, never on 4xx, raising as before when attempts run out. render_ride() then only builds the body; annotate adds a two-colour list (the API cycles it) and start and end markers.'),
        (None,
         "Pagination reuses call() with method 'get', following next_page_token until None. usable() validates each record (bool is an int subclass, so exclude it explicitly). For each point, min() over (distance, id, landmark) tuples gives nearest-then-lowest-id in one go."),
    ],
}
