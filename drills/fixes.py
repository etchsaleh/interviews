"""Fix-the-bug drills: short, realistic code with one Python-specific trap a Java engineer would write."""

S = "Fix the bug"
REF = "23-idioms-checklist"

DRILLS = [
    {
        "id": "fx-late-binding",
        "section": S,
        "ref": REF,
        "title": "Every formatter prints the last currency",
        "prompt": """
`make_formatters(currencies)` builds one formatter per currency code; `format_all` formats
`[code, amount]` pairs with them. With two or more currencies, every amount comes out with the
**last** code: `format_all(["USD", "EUR"], [["USD", 5]])` gives `['5.00 EUR']` instead of
`['5.00 USD']`. Fix it.
""",
        "entry": "format_all",
        "starter": """def make_formatters(currencies):
    formatters = {}
    for code in currencies:
        formatters[code] = lambda amount: f"{amount:.2f} {code}"
    return formatters


def format_all(currencies, amounts):
    formatters = make_formatters(currencies)
    return [formatters[code](amount) for code, amount in amounts]
""",
        "solution": """def make_formatters(currencies):
    formatters = {}
    for code in currencies:
        formatters[code] = lambda amount, code=code: f"{amount:.2f} {code}"
    return formatters


def format_all(currencies, amounts):
    formatters = make_formatters(currencies)
    return [formatters[code](amount) for code, amount in amounts]
""",
        "tests": [
            {"args": [["USD", "EUR"], [["USD", 5], ["EUR", 2.5]]], "expected": ["5.00 USD", "2.50 EUR"]},
            {"args": [["GBP"], [["GBP", 1]]], "expected": ["1.00 GBP"], "label": "one currency hides the bug"},
            {"args": [["USD", "EUR", "JPY"], [["USD", 1], ["USD", 2]]], "expected": ["1.00 USD", "2.00 USD"]},
            {"args": [["USD"], []], "expected": []},
        ],
        "target_s": 60,
        "kind": "fix",
    },
    {
        "id": "fx-shared-rows",
        "section": S,
        "ref": "4-lists",
        "title": "Booking one seat books a whole column",
        "prompt": """
`seat_map(rows, cols, booked)` returns a `rows × cols` grid of 0s with a 1 at each booked
`[row, col]`. Booking `[0, 1]` in a 2×3 room marks seat 1 in **every** row:
`seat_map(2, 3, [[0, 1]])` gives `[[0, 1, 0], [0, 1, 0]]` instead of `[[0, 1, 0], [0, 0, 0]]`. Fix it.
""",
        "entry": "seat_map",
        "starter": """def seat_map(rows: int, cols: int, booked: list[list[int]]) -> list[list[int]]:
    grid = [[0] * cols] * rows
    for r, c in booked:
        grid[r][c] = 1
    return grid
""",
        "solution": """def seat_map(rows: int, cols: int, booked: list[list[int]]) -> list[list[int]]:
    grid = [[0] * cols for _ in range(rows)]
    for r, c in booked:
        grid[r][c] = 1
    return grid
""",
        "tests": [
            {"args": [2, 3, [[0, 1]]], "expected": [[0, 1, 0], [0, 0, 0]]},
            {"args": [1, 2, [[0, 0]]], "expected": [[1, 0]], "label": "a single row hides the bug"},
            {"args": [3, 2, []], "expected": [[0, 0], [0, 0], [0, 0]], "label": "nothing booked"},
            {"args": [3, 3, [[0, 0], [2, 2]]], "expected": [[1, 0, 0], [0, 0, 0], [0, 0, 1]]},
        ],
        "target_s": 60,
        "kind": "fix",
    },
    {
        "id": "fx-remove-while-iterating",
        "section": S,
        "ref": "4-lists",
        "title": "Some inactive users survive the cleanup",
        "prompt": """
`active_names(users)` should return the names of users whose `"active"` is true, in order.
When two inactive users are next to each other, the second one is kept:
`[{"name": "a", "active": False}, {"name": "b", "active": False}]` gives `['b']` instead of `[]`. Fix it.
""",
        "entry": "active_names",
        "starter": """def active_names(users: list[dict]) -> list[str]:
    for user in users:
        if not user["active"]:
            users.remove(user)
    return [user["name"] for user in users]
""",
        "solution": """def active_names(users: list[dict]) -> list[str]:
    return [user["name"] for user in users if user["active"]]
""",
        "tests": [
            {"args": [[{"name": "a", "active": False}, {"name": "b", "active": False}]], "expected": [],
             "label": "two inactive in a row"},
            {"args": [[{"name": "a", "active": True}, {"name": "b", "active": False}, {"name": "c", "active": True}]],
             "expected": ["a", "c"]},
            {"args": [[{"name": "a", "active": False}, {"name": "b", "active": False}, {"name": "c", "active": True},
                       {"name": "d", "active": False}]], "expected": ["c"]},
            {"args": [[]], "expected": []},
        ],
        "target_s": 60,
        "kind": "fix",
    },
    {
        "id": "fx-dict-mutate-iterating",
        "section": S,
        "ref": "6-dictionaries",
        "title": "Purging expired sessions crashes",
        "prompt": """
`purge_expired(sessions, now)` removes every session id whose expiry time is `<= now` from the
`sessions` dict and returns the remaining ids, sorted. It works when nothing has expired, but
raises `RuntimeError` as soon as one session has: `purge_expired({"s1": 5, "s2": 50}, 10)` should
be `['s2']`. Fix it.
""",
        "entry": "purge_expired",
        "starter": """def purge_expired(sessions: dict[str, int], now: int) -> list[str]:
    for sid, expires in sessions.items():
        if expires <= now:
            del sessions[sid]
    return sorted(sessions)
""",
        "solution": """def purge_expired(sessions: dict[str, int], now: int) -> list[str]:
    for sid, expires in list(sessions.items()):
        if expires <= now:
            del sessions[sid]
    return sorted(sessions)
""",
        "tests": [
            {"args": [{"s1": 5, "s2": 50}, 10], "expected": ["s2"]},
            {"args": [{"s1": 20, "s2": 50}, 10], "expected": ["s1", "s2"], "label": "nothing expired"},
            {"args": [{"s1": 1, "s2": 2}, 10], "expected": [], "label": "everything expired"},
            {"args": [{"s1": 10}, 10], "expected": [], "label": "expiring exactly now counts"},
        ],
        "target_s": 60,
        "kind": "fix",
    },
    {
        "id": "fx-is-equality",
        "section": S,
        "ref": REF,
        "title": "Known users get the guest role",
        "prompt": """
`role_for(users, first, last)` returns the `"role"` of the user whose `"name"` is
`"<first> <last>"`, or `"guest"` if there is none. It returns `"guest"` even for users who are
in the list: `role_for([{"name": "Ada Lovelace", "role": "admin"}], "Ada", "Lovelace")` should
be `'admin'`. Fix it.
""",
        "entry": "role_for",
        "starter": """def role_for(users: list[dict], first: str, last: str) -> str:
    full_name = f"{first} {last}"
    for user in users:
        if user["name"] is full_name:
            return user["role"]
    return "guest"
""",
        "solution": """def role_for(users: list[dict], first: str, last: str) -> str:
    full_name = f"{first} {last}"
    for user in users:
        if user["name"] == full_name:
            return user["role"]
    return "guest"
""",
        "tests": [
            {"args": [[{"name": "Ada Lovelace", "role": "admin"}], "Ada", "Lovelace"], "expected": "admin"},
            {"args": [[{"name": "Ada Lovelace", "role": "admin"}], "Bo", "Diddley"], "expected": "guest",
             "label": "unknown user"},
            {"args": [[{"name": "Bo Li", "role": "viewer"}, {"name": "Cy Ng", "role": "editor"}], "Cy", "Ng"],
             "expected": "editor"},
            {"args": [[], "Ada", "Lovelace"], "expected": "guest"},
        ],
        "target_s": 60,
        "kind": "fix",
    },
    {
        "id": "fx-int-division",
        "section": S,
        "ref": "18-numbers-math-statistics-decimal-random",
        "title": "Time buckets that don't bucket",
        "prompt": """
`bucket_counts(timestamps, width)` groups integer epoch seconds into `width`-second buckets
(a bucket starts at a multiple of `width`) and returns sorted `[bucket_start, count]` pairs.
Unaligned timestamps each get their own bucket: `bucket_counts([60, 75, 130], 60)` should be
`[[60, 2], [120, 1]]`. Fix it.
""",
        "entry": "bucket_counts",
        "starter": """from collections import Counter


def bucket_counts(timestamps: list[int], width: int) -> list[list[int]]:
    counts = Counter(ts / width * width for ts in timestamps)
    return [[start, n] for start, n in sorted(counts.items())]
""",
        "solution": """from collections import Counter


def bucket_counts(timestamps: list[int], width: int) -> list[list[int]]:
    counts = Counter(ts // width * width for ts in timestamps)
    return [[start, n] for start, n in sorted(counts.items())]
""",
        "tests": [
            {"args": [[60, 75, 130], 60], "expected": [[60, 2], [120, 1]]},
            {"args": [[0, 60, 60], 60], "expected": [[0, 1], [60, 2]], "label": "already aligned hides the bug"},
            {"args": [[], 60], "expected": []},
            {"args": [[1, 2, 3, 299, 300], 100], "expected": [[0, 3], [200, 1], [300, 1]]},
        ],
        "target_s": 60,
        "kind": "fix",
    },
    {
        "id": "fx-round-half-up",
        "section": S,
        "ref": "18-numbers-math-statistics-decimal-random",
        "title": "4.5 stars rounds down",
        "prompt": """
`star_ratings(reviews)` maps each product to its average review score rounded to a whole
star, with halves rounding **up** (4.5 → 5, 2.5 → 3). Some halves round down instead:
`star_ratings({"mug": [4, 5]})` gives `{'mug': 4}` instead of `{'mug': 5}`. Fix it.
""",
        "entry": "star_ratings",
        "starter": """def star_ratings(reviews: dict[str, list[int]]) -> dict[str, int]:
    ratings = {}
    for product, scores in reviews.items():
        avg = sum(scores) / len(scores)
        ratings[product] = round(avg)
    return ratings
""",
        "solution": """from decimal import ROUND_HALF_UP, Decimal


def star_ratings(reviews: dict[str, list[int]]) -> dict[str, int]:
    ratings = {}
    for product, scores in reviews.items():
        avg = Decimal(sum(scores)) / len(scores)
        ratings[product] = int(avg.quantize(Decimal("1"), rounding=ROUND_HALF_UP))
    return ratings
""",
        "tests": [
            {"args": [{"mug": [4, 5]}], "expected": {"mug": 5}, "label": "4.5 rounds up"},
            {"args": [{"pen": [3, 4], "cup": [5, 5]}], "expected": {"pen": 4, "cup": 5},
             "label": "3.5 happens to round up anyway"},
            {"args": [{"hat": [2, 3], "bag": [1, 2, 2]}], "expected": {"hat": 3, "bag": 2}},
            {"args": [{}], "expected": {}},
        ],
        "target_s": 120,
        "kind": "fix",
    },
    {
        "id": "fx-sort-returns-none",
        "section": S,
        "ref": "4-lists",
        "title": "Leaderboard crashes on real data",
        "prompt": """
`top_scorers(players, n)` returns the names of the `n` highest-scoring players, best first
(ties keep input order). It works for an empty list but raises `TypeError` otherwise:
`top_scorers([{"name": "a", "score": 3}, {"name": "b", "score": 9}], 1)` should be `['b']`. Fix it.
""",
        "entry": "top_scorers",
        "starter": """def top_scorers(players: list[dict], n: int) -> list[str]:
    if not players:
        return []
    ranked = players.sort(key=lambda p: p["score"], reverse=True)
    return [p["name"] for p in ranked[:n]]
""",
        "solution": """def top_scorers(players: list[dict], n: int) -> list[str]:
    if not players:
        return []
    ranked = sorted(players, key=lambda p: p["score"], reverse=True)
    return [p["name"] for p in ranked[:n]]
""",
        "tests": [
            {"args": [[{"name": "a", "score": 3}, {"name": "b", "score": 9}], 1], "expected": ["b"]},
            {"args": [[], 3], "expected": []},
            {"args": [[{"name": "a", "score": 5}, {"name": "b", "score": 7}, {"name": "c", "score": 5}], 3],
             "expected": ["b", "a", "c"], "label": "ties keep input order"},
            {"args": [[{"name": "a", "score": 1}], 5], "expected": ["a"], "label": "n larger than the list"},
        ],
        "target_s": 60,
        "kind": "fix",
    },
    {
        "id": "fx-generator-twice",
        "section": S,
        "ref": "20-iterators-and-generators",
        "title": "The biggest sale is always 0",
        "prompt": """
`sales_summary(lines)` takes CSV-ish lines `"<sku>,<amount>"` and returns
`{"total": sum of amounts, "max": largest amount}` (`max` is 0 for no lines). `max` always
comes out as 0: `sales_summary(["a,5", "b,7"])` should be `{'total': 12, 'max': 7}`. Fix it.
""",
        "entry": "sales_summary",
        "starter": """def sales_summary(lines: list[str]) -> dict[str, int]:
    amounts = (int(line.split(",")[1]) for line in lines)
    total = sum(amounts)
    return {"total": total, "max": max(amounts, default=0)}
""",
        "solution": """def sales_summary(lines: list[str]) -> dict[str, int]:
    amounts = [int(line.split(",")[1]) for line in lines]
    total = sum(amounts)
    return {"total": total, "max": max(amounts, default=0)}
""",
        "tests": [
            {"args": [["a,5", "b,7"]], "expected": {"total": 12, "max": 7}},
            {"args": [[]], "expected": {"total": 0, "max": 0}, "label": "no lines"},
            {"args": [["a,3"]], "expected": {"total": 3, "max": 3}},
            {"args": [["a,1", "b,9", "c,4"]], "expected": {"total": 14, "max": 9}},
        ],
        "target_s": 60,
        "kind": "fix",
    },
    {
        "id": "fx-defaultdict-lookup",
        "section": S,
        "ref": "8-collections-the-upgraded-containers",
        "title": "Checking for a SKU adds it",
        "prompt": """
`sku_report(orders, skus)` returns `{"missing": [skus from the list with no orders, in list
order], "distinct_ordered": number of distinct SKUs that were actually ordered}`.
`distinct_ordered` grows with every missing SKU checked: `sku_report([{"id": 1, "sku": "A"}], ["A", "B"])`
should be `{'missing': ['B'], 'distinct_ordered': 1}`. Fix it.
""",
        "entry": "sku_report",
        "starter": """from collections import defaultdict


def sku_report(orders: list[dict], skus: list[str]) -> dict:
    by_sku = defaultdict(list)
    for order in orders:
        by_sku[order["sku"]].append(order["id"])
    missing = [sku for sku in skus if not by_sku[sku]]
    return {"missing": missing, "distinct_ordered": len(by_sku)}
""",
        "solution": """from collections import defaultdict


def sku_report(orders: list[dict], skus: list[str]) -> dict:
    by_sku = defaultdict(list)
    for order in orders:
        by_sku[order["sku"]].append(order["id"])
    missing = [sku for sku in skus if sku not in by_sku]
    return {"missing": missing, "distinct_ordered": len(by_sku)}
""",
        "tests": [
            {"args": [[{"id": 1, "sku": "A"}], ["A", "B"]], "expected": {"missing": ["B"], "distinct_ordered": 1}},
            {"args": [[{"id": 1, "sku": "A"}, {"id": 2, "sku": "B"}], ["A"]],
             "expected": {"missing": [], "distinct_ordered": 2}, "label": "nothing missing hides the bug"},
            {"args": [[], ["X", "Y"]], "expected": {"missing": ["X", "Y"], "distinct_ordered": 0}},
            {"args": [[{"id": 1, "sku": "A"}, {"id": 2, "sku": "A"}], ["C", "A", "D"]],
             "expected": {"missing": ["C", "D"], "distinct_ordered": 1}},
        ],
        "target_s": 60,
        "kind": "fix",
    },
    {
        "id": "fx-str-immutable",
        "section": S,
        "ref": "3-strings",
        "title": "Phone numbers keep their punctuation",
        "prompt": """
`normalize_phone(raw)` strips spaces, dashes, dots and parentheses from a phone number and
returns just the digits (and a leading `+` if present). Formatted numbers come back unchanged:
`normalize_phone("(555) 123-4567")` should be `'5551234567'`. Fix it.
""",
        "entry": "normalize_phone",
        "starter": """def normalize_phone(raw: str) -> str:
    phone = raw.strip()
    for ch in "()- .":
        phone.replace(ch, "")
    return phone
""",
        "solution": """def normalize_phone(raw: str) -> str:
    phone = raw.strip()
    for ch in "()- .":
        phone = phone.replace(ch, "")
    return phone
""",
        "tests": [
            {"args": ["(555) 123-4567"], "expected": "5551234567"},
            {"args": ["5551234567"], "expected": "5551234567", "label": "already clean"},
            {"args": ["+44 20.7946.0958"], "expected": "+442079460958"},
            {"args": ["  555-0100 "], "expected": "5550100"},
        ],
        "target_s": 60,
        "kind": "fix",
    },
    {
        "id": "fx-shadow-builtin",
        "section": S,
        "ref": "2-built-in-functions-youll-use-constantly",
        "title": "Coupons crash the cart",
        "prompt": """
`cart_total(items, coupons)` returns the sum of `price * qty` over `items`, minus the sum of
each coupon's `"off"`, never below 0. Without coupons it works; with any coupon it raises
`TypeError: 'int' object is not callable`. `cart_total([{"price": 10, "qty": 2}], [{"off": 5}])`
should be `15`. Fix it.
""",
        "entry": "cart_total",
        "starter": """def cart_total(items: list[dict], coupons: list[dict]) -> int:
    sum = 0
    for item in items:
        sum += item["price"] * item["qty"]
    discount = sum(c["off"] for c in coupons) if coupons else 0
    return max(sum - discount, 0)
""",
        "solution": """def cart_total(items: list[dict], coupons: list[dict]) -> int:
    total = sum(item["price"] * item["qty"] for item in items)
    discount = sum(c["off"] for c in coupons)
    return max(total - discount, 0)
""",
        "tests": [
            {"args": [[{"price": 10, "qty": 2}], [{"off": 5}]], "expected": 15},
            {"args": [[{"price": 10, "qty": 2}, {"price": 3, "qty": 1}], []], "expected": 23, "label": "no coupons"},
            {"args": [[{"price": 4, "qty": 1}], [{"off": 3}, {"off": 3}]], "expected": 0, "label": "never below 0"},
            {"args": [[], []], "expected": 0},
        ],
        "target_s": 60,
        "kind": "fix",
    },
    {
        "id": "fx-broad-except",
        "section": S,
        "ref": "19-errors-and-context-managers",
        "title": "A bad plan bills as free",
        "prompt": """
`monthly_price(users, user_id)` returns the price of the user's plan from `PLAN_PRICES`;
an **unknown user** is a guest and pays 0. A user on a plan that isn't in `PLAN_PRICES` is a
data error and must raise `KeyError` (the billing run reports it as `"error"`). Instead it is
silently billed 0: `bill({"u1": {"plan": "gold"}}, ["u1"])` should be `['error']`. Fix it.
""",
        "entry": "bill",
        "starter": """PLAN_PRICES = {"free": 0, "pro": 12, "team": 30}


def monthly_price(users, user_id):
    try:
        plan = users[user_id]["plan"]
        return PLAN_PRICES[plan]
    except Exception:
        return 0  # unknown user: guest


def bill(users, user_ids):
    return [_price_or_error(users, uid) for uid in user_ids]


def _price_or_error(users, uid):
    try:
        return monthly_price(users, uid)
    except KeyError:
        return "error"
""",
        "solution": """PLAN_PRICES = {"free": 0, "pro": 12, "team": 30}


def monthly_price(users, user_id):
    try:
        plan = users[user_id]["plan"]
    except KeyError:
        return 0  # unknown user: guest
    return PLAN_PRICES[plan]


def bill(users, user_ids):
    return [_price_or_error(users, uid) for uid in user_ids]


def _price_or_error(users, uid):
    try:
        return monthly_price(users, uid)
    except KeyError:
        return "error"
""",
        "tests": [
            {"args": [{"u1": {"plan": "gold"}}, ["u1"]], "expected": ["error"], "label": "unknown plan"},
            {"args": [{"u1": {"plan": "pro"}, "u2": {"plan": "team"}}, ["u1", "u2", "u9"]], "expected": [12, 30, 0],
             "label": "unknown user is a guest"},
            {"args": [{"u1": {"plan": "free"}, "u2": {"plan": "Pro"}}, ["u2", "u1"]], "expected": ["error", 0]},
            {"args": [{}, []], "expected": []},
        ],
        "target_s": 120,
        "kind": "fix",
    },
    {
        "id": "fx-class-attr-list",
        "section": S,
        "ref": "13-dataclasses-enum-and-type-hints",
        "title": "Every cart has everyone's items",
        "prompt": """
`cart_contents(ops)` applies `[owner, sku]` operations, one `Cart` per owner, and returns
`{owner: [skus in order]}`. With two owners, each cart holds **all** the SKUs:
`cart_contents([["ann", "A"], ["bob", "B"]])` should be `{'ann': ['A'], 'bob': ['B']}`. Fix it.
""",
        "entry": "cart_contents",
        "starter": """class Cart:
    items = []

    def __init__(self, owner):
        self.owner = owner

    def add(self, sku):
        self.items.append(sku)


def cart_contents(ops):
    carts = {}
    for owner, sku in ops:
        carts.setdefault(owner, Cart(owner)).add(sku)
    return {owner: cart.items for owner, cart in carts.items()}
""",
        "solution": """class Cart:
    def __init__(self, owner):
        self.owner = owner
        self.items = []

    def add(self, sku):
        self.items.append(sku)


def cart_contents(ops):
    carts = {}
    for owner, sku in ops:
        carts.setdefault(owner, Cart(owner)).add(sku)
    return {owner: cart.items for owner, cart in carts.items()}
""",
        "tests": [
            {"args": [[["ann", "A"], ["bob", "B"]]], "expected": {"ann": ["A"], "bob": ["B"]}},
            {"args": [[["ann", "A"], ["ann", "C"]]], "expected": {"ann": ["A", "C"]}, "label": "one owner hides the bug"},
            {"args": [[]], "expected": {}},
            {"args": [[["ann", "A"], ["bob", "B"], ["ann", "C"]]], "expected": {"ann": ["A", "C"], "bob": ["B"]}},
        ],
        "target_s": 60,
        "kind": "fix",
    },
    {
        "id": "fx-eq-none",
        "section": S,
        "ref": REF,
        "title": "Zero refunds show as missing",
        "prompt": """
`refund_labels(refunds, order_ids)` labels each order: `"none"` if it has no entry in
`refunds`, otherwise `"<cents>c"`. A refund of 0 cents is labelled `"none"`:
`refund_labels({"o1": 0}, ["o1"])` should be `['0c']`. Fix it (don't change `Amount`).
""",
        "entry": "refund_labels",
        "starter": """class Amount:
    def __init__(self, cents):
        self.cents = cents

    def __eq__(self, other):  # non-Amounts count as zero
        return self.cents == getattr(other, "cents", 0)


def find_refund(refunds, order_id):
    return Amount(refunds[order_id]) if order_id in refunds else None


def refund_labels(refunds, order_ids):
    found = [find_refund(refunds, oid) for oid in order_ids]
    return ["none" if r == None else f"{r.cents}c" for r in found]
""",
        "solution": """class Amount:
    def __init__(self, cents):
        self.cents = cents

    def __eq__(self, other):  # non-Amounts count as zero
        return self.cents == getattr(other, "cents", 0)


def find_refund(refunds, order_id):
    return Amount(refunds[order_id]) if order_id in refunds else None


def refund_labels(refunds, order_ids):
    found = [find_refund(refunds, oid) for oid in order_ids]
    return ["none" if r is None else f"{r.cents}c" for r in found]
""",
        "tests": [
            {"args": [{"o1": 0}, ["o1"]], "expected": ["0c"], "label": "a zero refund"},
            {"args": [{"o1": 250}, ["o1", "o2"]], "expected": ["250c", "none"]},
            {"args": [{}, ["o1"]], "expected": ["none"]},
            {"args": [{"o1": 0, "o2": 99}, ["o2", "o1", "o3"]], "expected": ["99c", "0c", "none"]},
        ],
        "target_s": 60,
        "kind": "fix",
    },
    {
        "id": "fx-off-by-one-range",
        "section": S,
        "ref": "16-dates-and-times-datetime",
        "title": "The report skips its last day",
        "prompt": """
`report_days(start, end)` returns every ISO date from `start` to `end`, **both inclusive**
(empty if `end` is before `start`). The last day is always missing:
`report_days("2026-03-01", "2026-03-03")` should be `['2026-03-01', '2026-03-02', '2026-03-03']`. Fix it.
""",
        "entry": "report_days",
        "starter": """from datetime import date, timedelta


def report_days(start: str, end: str) -> list[str]:
    first = date.fromisoformat(start)
    days = (date.fromisoformat(end) - first).days
    return [(first + timedelta(days=d)).isoformat() for d in range(days)]
""",
        "solution": """from datetime import date, timedelta


def report_days(start: str, end: str) -> list[str]:
    first = date.fromisoformat(start)
    days = (date.fromisoformat(end) - first).days
    return [(first + timedelta(days=d)).isoformat() for d in range(days + 1)]
""",
        "tests": [
            {"args": ["2026-03-01", "2026-03-03"], "expected": ["2026-03-01", "2026-03-02", "2026-03-03"]},
            {"args": ["2026-03-01", "2026-03-01"], "expected": ["2026-03-01"], "label": "a single day"},
            {"args": ["2026-03-05", "2026-03-01"], "expected": [], "label": "end before start"},
            {"args": ["2026-02-27", "2026-03-01"], "expected": ["2026-02-27", "2026-02-28", "2026-03-01"],
             "label": "across a month end"},
        ],
        "target_s": 60,
        "kind": "fix",
    },
    {
        "id": "fx-json-int-keys",
        "section": S,
        "ref": "15-csv-and-json",
        "title": "Cached scores are all zero",
        "prompt": """
`cached_scores(scores, lookups)` writes `{user_id: score}` to a JSON cache, reads it back, and
returns the score for each integer user id in `lookups` (0 if absent). Every lookup returns 0:
`cached_scores([{"user_id": 7, "score": 42}], [7, 8])` should be `[42, 0]`. Fix it.
""",
        "entry": "cached_scores",
        "starter": """import json


def cached_scores(scores: list[dict], lookups: list[int]) -> list[int]:
    blob = json.dumps({s["user_id"]: s["score"] for s in scores})  # the cache file
    cache = json.loads(blob)
    return [cache.get(uid, 0) for uid in lookups]
""",
        "solution": """import json


def cached_scores(scores: list[dict], lookups: list[int]) -> list[int]:
    blob = json.dumps({s["user_id"]: s["score"] for s in scores})  # the cache file
    cache = {int(k): v for k, v in json.loads(blob).items()}
    return [cache.get(uid, 0) for uid in lookups]
""",
        "tests": [
            {"args": [[{"user_id": 7, "score": 42}], [7, 8]], "expected": [42, 0]},
            {"args": [[{"user_id": 1, "score": 5}], [2, 3]], "expected": [0, 0], "label": "only misses"},
            {"args": [[], [1]], "expected": [0]},
            {"args": [[{"user_id": 1, "score": 5}, {"user_id": 2, "score": 9}], [2, 1, 2]], "expected": [9, 5, 9]},
        ],
        "target_s": 60,
        "kind": "fix",
    },
    {
        "id": "fx-naive-aware",
        "section": S,
        "ref": "16-dates-and-times-datetime",
        "title": "Token expiry check raises TypeError",
        "prompt": """
`expired_ids(tokens, now_iso)` returns the ids of tokens whose `"exp"` (Unix epoch seconds)
is before `now_iso` (an ISO timestamp with a UTC offset). With any token it raises
`TypeError: can't compare offset-naive and offset-aware datetimes`:
`expired_ids([{"id": "t1", "exp": 0}], "2026-01-01T00:00:00+00:00")` should be `['t1']`. Fix it.
""",
        "entry": "expired_ids",
        "starter": """from datetime import datetime, timezone


def expired_ids(tokens: list[dict], now_iso: str) -> list[str]:
    now = datetime.fromisoformat(now_iso)
    return [t["id"] for t in tokens if datetime.fromtimestamp(t["exp"]) < now]
""",
        "solution": """from datetime import datetime, timezone


def expired_ids(tokens: list[dict], now_iso: str) -> list[str]:
    now = datetime.fromisoformat(now_iso)
    return [t["id"] for t in tokens if datetime.fromtimestamp(t["exp"], tz=timezone.utc) < now]
""",
        "tests": [
            {"args": [[{"id": "t1", "exp": 0}], "2026-01-01T00:00:00+00:00"], "expected": ["t1"]},
            {"args": [[], "2026-01-01T00:00:00+00:00"], "expected": []},
            {"args": [[{"id": "a", "exp": 1767225599}, {"id": "b", "exp": 1767225600}], "2026-01-01T00:00:00+00:00"],
             "expected": ["a"], "label": "one second before vs exactly now"},
            {"args": [[{"id": "a", "exp": 1767225600}], "2026-01-01T02:00:00+01:00"], "expected": ["a"],
             "label": "now given in another offset"},
        ],
        "target_s": 120,
        "kind": "fix",
    },
    {
        "id": "fx-float-money",
        "section": S,
        "ref": "18-numbers-math-statistics-decimal-random",
        "title": "Invoices lose a cent",
        "prompt": """
`total_cents(lines)` sums `price * qty` over order lines (prices are strings like `"19.99"`)
and returns the total in integer cents. Some totals are a cent short:
`total_cents([{"price": "19.99", "qty": 1}])` gives `1998` instead of `1999`. Fix it.
""",
        "entry": "total_cents",
        "starter": """def total_cents(lines: list[dict]) -> int:
    total = 0.0
    for line in lines:
        total += float(line["price"]) * line["qty"]
    return int(total * 100)
""",
        "solution": """from decimal import Decimal


def total_cents(lines: list[dict]) -> int:
    total = sum(Decimal(line["price"]) * line["qty"] for line in lines)
    return int(total * 100)
""",
        "tests": [
            {"args": [[{"price": "19.99", "qty": 1}]], "expected": 1999},
            {"args": [[{"price": "5.00", "qty": 2}]], "expected": 1000, "label": "whole amounts hide the bug"},
            {"args": [[{"price": "0.10", "qty": 3}, {"price": "4.35", "qty": 1}]], "expected": 465},
            {"args": [[]], "expected": 0},
        ],
        "target_s": 120,
        "kind": "fix",
    },
    {
        "id": "fx-zip-truncate",
        "section": S,
        "ref": "2-built-in-functions-youll-use-constantly",
        "title": "Mismatched columns import silently",
        "prompt": """
`load_prices(skus, prices)` pairs two CSV columns into `{sku: price}`. If the columns have
different lengths the import must be rejected with `"error: column lengths differ"`; instead
the extra values are silently dropped: `load_prices(["A", "B"], [1])` gives `{'A': 1}`. Fix it.
""",
        "entry": "load_prices",
        "starter": """def pair_columns(skus: list[str], prices: list[int]) -> dict[str, int]:
    return dict(zip(skus, prices))


def load_prices(skus: list[str], prices: list[int]):
    try:
        return pair_columns(skus, prices)
    except ValueError:
        return "error: column lengths differ"
""",
        "solution": """def pair_columns(skus: list[str], prices: list[int]) -> dict[str, int]:
    return dict(zip(skus, prices, strict=True))


def load_prices(skus: list[str], prices: list[int]):
    try:
        return pair_columns(skus, prices)
    except ValueError:
        return "error: column lengths differ"
""",
        "tests": [
            {"args": [["A", "B"], [1]], "expected": "error: column lengths differ", "label": "a price is missing"},
            {"args": [["A", "B"], [1, 2]], "expected": {"A": 1, "B": 2}},
            {"args": [["A"], [1, 2]], "expected": "error: column lengths differ", "label": "an extra price"},
            {"args": [[], []], "expected": {}},
        ],
        "target_s": 60,
        "kind": "fix",
    },
]
