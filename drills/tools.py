"""Drills for the stdlib toolbox: heapq & bisect, itertools & functools, classes & dataclasses, generators."""

HEAP = ("heapq & bisect", "9-heapq-always-get-the-smallest-next")
ITER = ("itertools & functools", "11-itertools-loops-you-dont-have-to-write")
FUNC = ("itertools & functools", "12-functools-and-operator")
BISECT = ("heapq & bisect", "10-bisect-searching-sorted-lists")
CLS = ("Classes & dataclasses", "13-dataclasses-enum-and-type-hints")
GEN = ("Generators", "20-iterators-and-generators")


def _drill(sec, drill_id, title, prompt, entry, starter, solution, tests, target_s):
    return {"id": drill_id, "section": sec[0], "ref": sec[1], "title": title, "prompt": prompt, "entry": entry,
            "starter": starter, "solution": solution, "tests": tests, "target_s": target_s, "kind": "write"}


DRILLS = [
    # ------------------------------------------------------------------ heapq & bisect
    _drill(HEAP, "t-nlargest-key", "Top n products by revenue", """
Return the names of the `n` products with the highest `"revenue"`, highest first. Ties keep
input order. Don't sort the whole list.

`top_products([{"name": "mug", "revenue": 40}, {"name": "hat", "revenue": 90}, {"name": "pen", "revenue": 15}], 2)`
→ `["hat", "mug"]`
""", "top_products",
        "def top_products(products: list[dict], n: int) -> list[str]:\n    pass\n",
        """import heapq


def top_products(products: list[dict], n: int) -> list[str]:
    best = heapq.nlargest(n, products, key=lambda p: p["revenue"])
    return [p["name"] for p in best]
""", [
            {"args": [[{"name": "mug", "revenue": 40}, {"name": "hat", "revenue": 90},
                       {"name": "pen", "revenue": 15}], 2], "expected": ["hat", "mug"]},
            {"args": [[], 3], "expected": [], "label": "no products"},
            {"args": [[{"name": "a", "revenue": 5}], 3], "expected": ["a"], "label": "n larger than the list"},
            {"args": [[{"name": "a", "revenue": 5}, {"name": "b", "revenue": 9}, {"name": "c", "revenue": 9}], 2],
             "expected": ["b", "c"], "label": "ties keep input order"},
        ], 60),

    _drill(HEAP, "t-merge-sorted-logs", "Merge sorted log streams", """
`streams` is a list of log streams; each is a list of `{"ts": int, "msg": str}` already sorted
by `"ts"`. Return all messages in one timestamp-ordered list, lazily merged (no full re-sort).
On equal timestamps, the earlier stream comes first.

`merge_logs([[{"ts": 1, "msg": "a1"}, {"ts": 5, "msg": "a5"}], [{"ts": 3, "msg": "b3"}]])` → `["a1", "b3", "a5"]`
""", "merge_logs",
        "def merge_logs(streams: list[list[dict]]) -> list[str]:\n    pass\n",
        """import heapq


def merge_logs(streams: list[list[dict]]) -> list[str]:
    return [e["msg"] for e in heapq.merge(*streams, key=lambda e: e["ts"])]
""", [
            {"args": [[[{"ts": 1, "msg": "a1"}, {"ts": 5, "msg": "a5"}], [{"ts": 3, "msg": "b3"}]]],
             "expected": ["a1", "b3", "a5"]},
            {"args": [[]], "expected": [], "label": "no streams"},
            {"args": [[[], [{"ts": 2, "msg": "x"}], []]], "expected": ["x"], "label": "empty streams"},
            {"args": [[[{"ts": 4, "msg": "a"}], [{"ts": 4, "msg": "b"}], [{"ts": 1, "msg": "c"}]]],
             "expected": ["c", "a", "b"], "label": "equal timestamps: earlier stream first"},
        ], 60),

    _drill(HEAP, "t-k-fastest", "k fastest responses", """
Return the `k` smallest response times from `times_ms` (unsorted), smallest first. Use a heap,
not a full sort.

`fastest([120, 35, 80, 35, 300], 3)` → `[35, 35, 80]`
""", "fastest",
        "def fastest(times_ms: list[int], k: int) -> list[int]:\n    pass\n",
        """import heapq


def fastest(times_ms: list[int], k: int) -> list[int]:
    return heapq.nsmallest(k, times_ms)
""", [
            {"args": [[120, 35, 80, 35, 300], 3], "expected": [35, 35, 80], "label": "duplicates count twice"},
            {"args": [[], 2], "expected": []},
            {"args": [[9, 4], 5], "expected": [4, 9], "label": "k larger than the list"},
            {"args": [[7, 3, 5], 0], "expected": []},
        ], 60),

    _drill(HEAP, "t-running-top-k", "Running k-th best score", """
Scores arrive one at a time. After each score, report the current **k-th highest** score seen
so far (the cut-off for a top-k leaderboard), or `None` while fewer than `k` scores have arrived.
Keep a min-heap of size `k`.

`kth_best_stream([50, 80, 20, 90], 2)` → `[None, 50, 50, 80]`
""", "kth_best_stream",
        "def kth_best_stream(scores: list[int], k: int) -> list[int | None]:\n    pass\n",
        """import heapq


def kth_best_stream(scores: list[int], k: int) -> list[int | None]:
    heap, cutoffs = [], []
    for s in scores:
        if len(heap) < k:
            heapq.heappush(heap, s)
        else:
            heapq.heappushpop(heap, s)
        cutoffs.append(heap[0] if len(heap) == k else None)
    return cutoffs
""", [
            {"args": [[50, 80, 20, 90], 2], "expected": [None, 50, 50, 80]},
            {"args": [[], 3], "expected": []},
            {"args": [[5, 1, 9], 1], "expected": [5, 5, 9], "label": "k = 1 is the running max"},
            {"args": [[4, 4, 4, 7], 3], "expected": [None, None, 4, 4], "label": "duplicate scores"},
            {"args": [[1, 2], 3], "expected": [None, None], "label": "never reaches k"},
        ], 180),

    _drill(BISECT, "t-bisect-grade", "Bucket scores into grades", """
Grade each score: below 60 is `"F"`, 60–69 `"D"`, 70–79 `"C"`, 80–89 `"B"`, 90 and up `"A"`.
Use `bisect` on the breakpoints instead of an `if`/`elif` chain.

`grades([59, 60, 85, 100])` → `["F", "D", "B", "A"]`
""", "grades",
        "def grades(scores: list[int]) -> list[str]:\n    pass\n",
        """from bisect import bisect


def grades(scores: list[int]) -> list[str]:
    return ["FDCBA"[bisect([60, 70, 80, 90], s)] for s in scores]
""", [
            {"args": [[59, 60, 85, 100]], "expected": ["F", "D", "B", "A"]},
            {"args": [[]], "expected": []},
            {"args": [[69, 70, 79, 80, 89, 90]], "expected": ["D", "C", "C", "B", "B", "A"],
             "label": "a score on a breakpoint gets the higher grade"},
            {"args": [[0]], "expected": ["F"]},
        ], 60),

    _drill(BISECT, "t-bisect-count-below", "Count prices under a limit", """
`prices` is sorted ascending. Return how many are **strictly below** `limit`, in O(log n).

`count_below([5, 10, 10, 20], 10)` → `1`
""", "count_below",
        "def count_below(prices: list[int], limit: int) -> int:\n    pass\n",
        """from bisect import bisect_left


def count_below(prices: list[int], limit: int) -> int:
    return bisect_left(prices, limit)
""", [
            {"args": [[5, 10, 10, 20], 10], "expected": 1, "label": "equal values are not below"},
            {"args": [[], 10], "expected": 0},
            {"args": [[5, 10, 20], 100], "expected": 3},
            {"args": [[5, 10, 20], 1], "expected": 0},
        ], 60),

    # ------------------------------------------------------------- itertools & functools
    _drill(ITER, "t-groupby-per-day", "Daily totals from sorted events", """
`events` are sorted by `"ts"` (ISO strings like `"2026-03-01T09:15"`). Return a dict of
day (`"YYYY-MM-DD"`) → total `"amount"`, using `itertools.groupby`.

`daily_totals([{"ts": "2026-03-01T09:15", "amount": 5}, {"ts": "2026-03-01T17:00", "amount": 3}, {"ts": "2026-03-02T08:00", "amount": 4}])`
→ `{"2026-03-01": 8, "2026-03-02": 4}`
""", "daily_totals",
        "def daily_totals(events: list[dict]) -> dict[str, int]:\n    pass\n",
        """from itertools import groupby


def daily_totals(events: list[dict]) -> dict[str, int]:
    by_day = groupby(events, key=lambda e: e["ts"][:10])
    return {day: sum(e["amount"] for e in group) for day, group in by_day}
""", [
            {"args": [[{"ts": "2026-03-01T09:15", "amount": 5}, {"ts": "2026-03-01T17:00", "amount": 3},
                       {"ts": "2026-03-02T08:00", "amount": 4}]], "expected": {"2026-03-01": 8, "2026-03-02": 4}},
            {"args": [[]], "expected": {}},
            {"args": [[{"ts": "2026-01-31T23:59", "amount": 1}]], "expected": {"2026-01-31": 1}},
            {"args": [[{"ts": "2026-01-01T00:00", "amount": 2}, {"ts": "2026-01-02T00:00", "amount": 0},
                       {"ts": "2026-01-03T12:00", "amount": 7}]],
             "expected": {"2026-01-01": 2, "2026-01-02": 0, "2026-01-03": 7}, "label": "a zero-amount day still appears"},
        ], 120),

    _drill(ITER, "t-accumulate-balance", "Running account balance", """
Given an opening `balance` and a list of transaction `amounts` (negative = withdrawal), return
the balance after each transaction.

`balances(100, [20, -50, 5])` → `[120, 70, 75]`
""", "balances",
        "def balances(balance: int, amounts: list[int]) -> list[int]:\n    pass\n",
        """from itertools import accumulate


def balances(balance: int, amounts: list[int]) -> list[int]:
    return list(accumulate(amounts, initial=balance))[1:]
""", [
            {"args": [100, [20, -50, 5]], "expected": [120, 70, 75]},
            {"args": [100, []], "expected": [], "label": "no transactions"},
            {"args": [0, [-10, -10]], "expected": [-10, -20], "label": "can go negative"},
        ], 60),

    _drill(ITER, "t-pairwise-deltas", "Day-over-day change", """
`readings` are daily meter readings. Return the change from each day to the next.

`deltas([100, 104, 104, 110])` → `[4, 0, 6]`
""", "deltas",
        "def deltas(readings: list[int]) -> list[int]:\n    pass\n",
        """from itertools import pairwise


def deltas(readings: list[int]) -> list[int]:
    return [b - a for a, b in pairwise(readings)]
""", [
            {"args": [[100, 104, 104, 110]], "expected": [4, 0, 6]},
            {"args": [[]], "expected": []},
            {"args": [[7]], "expected": [], "label": "one reading has no change"},
            {"args": [[10, 3]], "expected": [-7]},
        ], 60),

    _drill(ITER, "t-chain-flatten", "All SKUs across orders", """
Each order has an `"items"` list of SKUs. Return every SKU from every order in one flat list,
in order, keeping duplicates.

`all_skus([{"id": 1, "items": ["A", "B"]}, {"id": 2, "items": []}, {"id": 3, "items": ["A"]}])` → `["A", "B", "A"]`
""", "all_skus",
        "def all_skus(orders: list[dict]) -> list[str]:\n    pass\n",
        """from itertools import chain


def all_skus(orders: list[dict]) -> list[str]:
    return list(chain.from_iterable(o["items"] for o in orders))
""", [
            {"args": [[{"id": 1, "items": ["A", "B"]}, {"id": 2, "items": []}, {"id": 3, "items": ["A"]}]],
             "expected": ["A", "B", "A"]},
            {"args": [[]], "expected": []},
            {"args": [[{"id": 1, "items": []}]], "expected": [], "label": "only empty orders"},
        ], 60),

    _drill(ITER, "t-islice-first-n", "First n data lines", """
Return the first `n` lines of `lines` that are not comments (start with `"#"`), stopping as
soon as you have them: filter lazily and slice the iterator.

`head(["# header", "a,1", "# note", "b,2", "c,3"], 2)` → `["a,1", "b,2"]`
""", "head",
        "def head(lines: list[str], n: int) -> list[str]:\n    pass\n",
        """from itertools import islice


def head(lines: list[str], n: int) -> list[str]:
    return list(islice((line for line in lines if not line.startswith("#")), n))
""", [
            {"args": [["# header", "a,1", "# note", "b,2", "c,3"], 2], "expected": ["a,1", "b,2"]},
            {"args": [[], 3], "expected": []},
            {"args": [["# only", "x"], 5], "expected": ["x"], "label": "fewer data lines than n"},
            {"args": [["a", "b"], 0], "expected": []},
        ], 60),

    _drill(ITER, "t-combinations-pairs", "Every pairing of reviewers", """
Return every unordered pair of `names` (each pair once, no one paired with themselves), in the
order `itertools` produces them.

`pairings(["ana", "bo", "cy"])` → `[["ana", "bo"], ["ana", "cy"], ["bo", "cy"]]`
""", "pairings",
        "def pairings(names: list[str]) -> list[tuple[str, str]]:\n    pass\n",
        """from itertools import combinations


def pairings(names: list[str]) -> list[tuple[str, str]]:
    return list(combinations(names, 2))
""", [
            {"args": [["ana", "bo", "cy"]], "expected": [["ana", "bo"], ["ana", "cy"], ["bo", "cy"]]},
            {"args": [["ana"]], "expected": [], "label": "one person, no pairs"},
            {"args": [[]], "expected": []},
            {"args": [["a", "b", "c", "d"]],
             "expected": [["a", "b"], ["a", "c"], ["a", "d"], ["b", "c"], ["b", "d"], ["c", "d"]]},
        ], 60),

    _drill(FUNC, "t-lru-cache-paths", "Count workflow paths", """
`graph` maps a step to the steps that can follow it (a DAG; steps with no entry are dead ends).
Return how many distinct paths lead from `start` to `"done"`. Memoise the recursion with
`functools.lru_cache` so shared sub-paths are counted once.

`count_paths({"a": ["b", "c"], "b": ["done"], "c": ["b", "done"]}, "a")` → `3`
""", "count_paths",
        "def count_paths(graph: dict[str, list[str]], start: str) -> int:\n    pass\n",
        """from functools import lru_cache


def count_paths(graph: dict[str, list[str]], start: str) -> int:
    @lru_cache(maxsize=None)
    def paths(step: str) -> int:
        if step == "done":
            return 1
        return sum(paths(nxt) for nxt in graph.get(step, []))

    return paths(start)
""", [
            {"args": [{"a": ["b", "c"], "b": ["done"], "c": ["b", "done"]}, "a"], "expected": 3},
            {"args": [{}, "done"], "expected": 1, "label": "already done"},
            {"args": [{"a": ["b"]}, "a"], "expected": 0, "label": "dead end"},
            {"args": [{f"s{i}": [f"s{i + 1}", f"t{i}"] for i in range(30)}
                      | {f"t{i}": [f"s{i + 1}"] for i in range(30)} | {"s30": ["done"]}, "s0"],
             "expected": 2 ** 30, "label": "30 diamonds: needs the cache to finish in time"},
        ], 120),

    _drill(FUNC, "t-reduce-merge-configs", "Layer config dicts", """
Merge a list of config dicts into one; later dicts override earlier keys. Do not modify the
inputs. This is a fold, so use `functools.reduce` with the dict `|` operator.

`merge_configs([{"debug": False, "port": 80}, {"port": 8080}, {"env": "dev"}])` → `{"debug": False, "port": 8080, "env": "dev"}`
""", "merge_configs",
        "def merge_configs(configs: list[dict]) -> dict:\n    pass\n",
        """from functools import reduce
from operator import or_


def merge_configs(configs: list[dict]) -> dict:
    return reduce(or_, configs, {})
""", [
            {"args": [[{"debug": False, "port": 80}, {"port": 8080}, {"env": "dev"}]],
             "expected": {"debug": False, "port": 8080, "env": "dev"}},
            {"args": [[]], "expected": {}, "label": "no configs"},
            {"args": [[{"a": 1}]], "expected": {"a": 1}},
            {"args": [[{"a": 1}, {"a": None}]], "expected": {"a": None}, "label": "an explicit None still overrides"},
        ], 60),

    # ------------------------------------------------------------- Classes & dataclasses
    _drill(CLS, "t-dataclass-defaults", "Order dataclass with defaults", """
Define a dataclass `Order` with `id: int`, `customer: str`, `items: list[str]` defaulting to a
new empty list, and `status: str` defaulting to `"new"`. `make_orders(rows)` builds an `Order`
from each row dict (some rows omit `items`/`status`) and returns them as dicts.

`make_orders([{"id": 1, "customer": "ana"}])` → `[{"id": 1, "customer": "ana", "items": [], "status": "new"}]`
""", "make_orders",
        """from dataclasses import dataclass, field


@dataclass
class Order:
    pass


def make_orders(rows: list[dict]) -> list[dict]:
    pass
""",
        """from dataclasses import asdict, dataclass, field


@dataclass
class Order:
    id: int
    customer: str
    items: list[str] = field(default_factory=list)
    status: str = "new"


def make_orders(rows: list[dict]) -> list[dict]:
    return [asdict(Order(**row)) for row in rows]
""", [
            {"args": [[{"id": 1, "customer": "ana"}]],
             "expected": [{"id": 1, "customer": "ana", "items": [], "status": "new"}]},
            {"args": [[]], "expected": []},
            {"args": [[{"id": 2, "customer": "bo", "items": ["A"], "status": "paid"}, {"id": 3, "customer": "cy"}]],
             "expected": [{"id": 2, "customer": "bo", "items": ["A"], "status": "paid"},
                          {"id": 3, "customer": "cy", "items": [], "status": "new"}],
             "label": "given values override defaults"},
        ], 120),

    _drill(CLS, "t-dataclass-order", "Sort versions with order=True", """
Define `@dataclass(order=True) class Version` with int fields `major`, `minor`, `patch` and a
`raw: str` field excluded from comparison. `sort_versions(versions)` parses strings like
`"1.10.2"` into `Version`s, sorts them and returns their `raw` strings.

`sort_versions(["1.10.0", "1.2.3", "0.9.9"])` → `["0.9.9", "1.2.3", "1.10.0"]`
""", "sort_versions",
        """from dataclasses import dataclass, field


@dataclass(order=True)
class Version:
    pass


def sort_versions(versions: list[str]) -> list[str]:
    pass
""",
        """from dataclasses import dataclass, field


@dataclass(order=True)
class Version:
    major: int
    minor: int
    patch: int
    raw: str = field(compare=False)


def sort_versions(versions: list[str]) -> list[str]:
    parsed = [Version(*map(int, v.split(".")), v) for v in versions]
    return [v.raw for v in sorted(parsed)]
""", [
            {"args": [["1.10.0", "1.2.3", "0.9.9"]], "expected": ["0.9.9", "1.2.3", "1.10.0"],
             "label": "numeric, not string, order"},
            {"args": [[]], "expected": []},
            {"args": [["2.0.0", "2.0.0", "1.0.10", "1.0.9"]], "expected": ["1.0.9", "1.0.10", "2.0.0", "2.0.0"],
             "label": "duplicates"},
        ], 120),

    _drill(CLS, "t-frozen-dataclass-key", "Frozen dataclass as a dict key", """
Define a frozen dataclass `Cell` with `row: int` and `col: int`. `heat(clicks)` takes `[row, col]`
click positions, counts clicks per `Cell` (cells are dict keys) and returns
`[row, col, count]` lists sorted by row then col.

`heat([[0, 1], [2, 2], [0, 1]])` → `[[0, 1, 2], [2, 2, 1]]`
""", "heat",
        """from dataclasses import dataclass


@dataclass(frozen=True)
class Cell:
    pass


def heat(clicks: list[list[int]]) -> list[list[int]]:
    pass
""",
        """from collections import Counter
from dataclasses import dataclass


@dataclass(frozen=True)
class Cell:
    row: int
    col: int


def heat(clicks: list[list[int]]) -> list[list[int]]:
    counts = Counter(Cell(r, c) for r, c in clicks)
    return sorted([cell.row, cell.col, n] for cell, n in counts.items())
""", [
            {"args": [[[0, 1], [2, 2], [0, 1]]], "expected": [[0, 1, 2], [2, 2, 1]]},
            {"args": [[]], "expected": []},
            {"args": [[[1, 0], [0, 1]]], "expected": [[0, 1, 1], [1, 0, 1]], "label": "(1, 0) and (0, 1) differ"},
        ], 120),

    _drill(CLS, "t-str-repr", "__str__ for users, __repr__ for devs", """
`Money` is a dataclass with `cents: int` and `currency: str`. Keep the generated `__repr__` and
add a `__str__` that shows e.g. `"12.50 USD"`. `show(items)` builds a `Money` from each
`[cents, currency]` and returns `[str(m), repr(m)]` for each.

`show([[1250, "USD"]])` → `[["12.50 USD", "Money(cents=1250, currency='USD')"]]`
""", "show",
        """from dataclasses import dataclass


@dataclass
class Money:
    cents: int
    currency: str


def show(items: list[list]) -> list[list[str]]:
    pass
""",
        """from dataclasses import dataclass


@dataclass
class Money:
    cents: int
    currency: str

    def __str__(self) -> str:
        return f"{self.cents / 100:.2f} {self.currency}"


def show(items: list[list]) -> list[list[str]]:
    money = [Money(cents, currency) for cents, currency in items]
    return [[str(m), repr(m)] for m in money]
""", [
            {"args": [[[1250, "USD"]]], "expected": [["12.50 USD", "Money(cents=1250, currency='USD')"]]},
            {"args": [[]], "expected": []},
            {"args": [[[5, "EUR"], [100000, "GBP"]]],
             "expected": [["0.05 EUR", "Money(cents=5, currency='EUR')"],
                          ["1000.00 GBP", "Money(cents=100000, currency='GBP')"]], "label": "pads cents to two digits"},
        ], 120),

    _drill(CLS, "t-enum-by-value", "Parse statuses into an Enum", """
Define `class Status(Enum)` with `ACTIVE = "active"`, `SUSPENDED = "suspended"`, `CLOSED = "closed"`.
`status_names(raw)` looks each raw string up **by value** (ignore case and surrounding spaces)
and returns the member names; unknown values become `"UNKNOWN"`.

`status_names(["active", " CLOSED ", "deleted"])` → `["ACTIVE", "CLOSED", "UNKNOWN"]`
""", "status_names",
        """from enum import Enum


class Status(Enum):
    pass


def status_names(raw: list[str]) -> list[str]:
    pass
""",
        """from enum import Enum


class Status(Enum):
    ACTIVE = "active"
    SUSPENDED = "suspended"
    CLOSED = "closed"


def status_names(raw: list[str]) -> list[str]:
    names = []
    for value in raw:
        try:
            names.append(Status(value.strip().lower()).name)
        except ValueError:
            names.append("UNKNOWN")
    return names
""", [
            {"args": [["active", " CLOSED ", "deleted"]], "expected": ["ACTIVE", "CLOSED", "UNKNOWN"]},
            {"args": [[]], "expected": []},
            {"args": [["Suspended", "ACTIVE"]], "expected": ["SUSPENDED", "ACTIVE"]},
            {"args": [["", "SUSPENDED"]], "expected": ["UNKNOWN", "SUSPENDED"],
             "label": "the member name is not a value"},
        ], 120),

    # ------------------------------------------------------------------------ Generators
    _drill(GEN, "t-gen-parse-records", "Generator that parses log lines", """
Write a generator `parse_rows(lines)` that yields `{"user": str, "ms": int}` for each
`"user,ms"` line, skipping blank lines and `#` comments. `load` (given) just collects it.

`load(["# user,ms", "ana,120", "", "bo,85"])` → `[{"user": "ana", "ms": 120}, {"user": "bo", "ms": 85}]`
""", "load",
        """from collections.abc import Iterator


def parse_rows(lines: list[str]) -> Iterator[dict]:
    pass


def load(lines: list[str]) -> list[dict]:
    return list(parse_rows(lines))
""",
        """from collections.abc import Iterator


def parse_rows(lines: list[str]) -> Iterator[dict]:
    for line in lines:
        line = line.strip()
        if line and not line.startswith("#"):
            user, ms = line.split(",")
            yield {"user": user, "ms": int(ms)}


def load(lines: list[str]) -> list[dict]:
    return list(parse_rows(lines))
""", [
            {"args": [["# user,ms", "ana,120", "", "bo,85"]],
             "expected": [{"user": "ana", "ms": 120}, {"user": "bo", "ms": 85}]},
            {"args": [[]], "expected": []},
            {"args": [["  ", "# only comments"]], "expected": [], "label": "whitespace-only lines are blank"},
            {"args": [["cy,7\n"]], "expected": [{"user": "cy", "ms": 7}], "label": "trailing newline"},
        ], 120),

    _drill(GEN, "t-genexpr-sum", "Paid revenue with a generator expression", """
Return the total `qty * price` over orders whose `"status"` is `"paid"`, without building an
intermediate list.

`paid_revenue([{"status": "paid", "qty": 2, "price": 5}, {"status": "refunded", "qty": 1, "price": 9}])` → `10`
""", "paid_revenue",
        "def paid_revenue(orders: list[dict]) -> int:\n    pass\n",
        """def paid_revenue(orders: list[dict]) -> int:
    return sum(o["qty"] * o["price"] for o in orders if o["status"] == "paid")
""", [
            {"args": [[{"status": "paid", "qty": 2, "price": 5}, {"status": "refunded", "qty": 1, "price": 9}]],
             "expected": 10},
            {"args": [[]], "expected": 0, "label": "no orders sums to 0"},
            {"args": [[{"status": "pending", "qty": 3, "price": 3}]], "expected": 0},
            {"args": [[{"status": "paid", "qty": 1, "price": 4}, {"status": "paid", "qty": 3, "price": 2}]],
             "expected": 10},
        ], 60),

    _drill(GEN, "t-yield-from-tree", "Walk a folder tree with yield from", """
A folder is `{"name": str, "children": [folders]}` (`"children"` may be missing). Write a
recursive generator `walk(folder)` that yields every name depth-first, parent before children,
using `yield from`. `all_names` (given) collects it.

`all_names({"name": "root", "children": [{"name": "a", "children": [{"name": "a1"}]}, {"name": "b"}]})`
→ `["root", "a", "a1", "b"]`
""", "all_names",
        """from collections.abc import Iterator


def walk(folder: dict) -> Iterator[str]:
    pass


def all_names(folder: dict) -> list[str]:
    return list(walk(folder))
""",
        """from collections.abc import Iterator


def walk(folder: dict) -> Iterator[str]:
    yield folder["name"]
    for child in folder.get("children", []):
        yield from walk(child)


def all_names(folder: dict) -> list[str]:
    return list(walk(folder))
""", [
            {"args": [{"name": "root", "children": [{"name": "a", "children": [{"name": "a1"}]}, {"name": "b"}]}],
             "expected": ["root", "a", "a1", "b"]},
            {"args": [{"name": "solo"}], "expected": ["solo"], "label": "no children key"},
            {"args": [{"name": "r", "children": []}], "expected": ["r"]},
            {"args": [{"name": "r", "children": [{"name": "x", "children": [{"name": "y", "children": [{"name": "z"}]}]}]}],
             "expected": ["r", "x", "y", "z"], "label": "deep nesting"},
        ], 120),

    _drill(GEN, "t-infinite-ids", "Endless invoice ids", """
Write an infinite generator `invoice_ids(start)` yielding `"INV-0001"`-style ids (zero-padded to
4 digits) from `start` upward. `next_ids(start, k)` returns the first `k` of them by slicing the
generator.

`next_ids(98, 3)` → `["INV-0098", "INV-0099", "INV-0100"]`
""", "next_ids",
        """from collections.abc import Iterator


def invoice_ids(start: int) -> Iterator[str]:
    pass


def next_ids(start: int, k: int) -> list[str]:
    pass
""",
        """from collections.abc import Iterator
from itertools import count, islice


def invoice_ids(start: int) -> Iterator[str]:
    for n in count(start):
        yield f"INV-{n:04d}"


def next_ids(start: int, k: int) -> list[str]:
    return list(islice(invoice_ids(start), k))
""", [
            {"args": [98, 3], "expected": ["INV-0098", "INV-0099", "INV-0100"]},
            {"args": [1, 0], "expected": [], "label": "k = 0"},
            {"args": [9999, 2], "expected": ["INV-9999", "INV-10000"], "label": "padding is a minimum width"},
        ], 120),

    _drill(GEN, "t-batch-generator", "Batch records for a bulk API", """
Write a generator `batches(items, size)` that yields lists of up to `size` items (the last batch
may be shorter). It must work on any iterable, not just lists. `chunked` (given) collects it.
(Python 3.12+ has `itertools.batched`; write it yourself here.)

`chunked([1, 2, 3, 4, 5], 2)` → `[[1, 2], [3, 4], [5]]`
""", "chunked",
        """from collections.abc import Iterable, Iterator


def batches(items: Iterable, size: int) -> Iterator[list]:
    pass


def chunked(items: list, size: int) -> list[list]:
    return list(batches(iter(items), size))
""",
        """from collections.abc import Iterable, Iterator
from itertools import islice


def batches(items: Iterable, size: int) -> Iterator[list]:
    it = iter(items)
    while batch := list(islice(it, size)):
        yield batch


def chunked(items: list, size: int) -> list[list]:
    return list(batches(iter(items), size))
""", [
            {"args": [[1, 2, 3, 4, 5], 2], "expected": [[1, 2], [3, 4], [5]]},
            {"args": [[], 3], "expected": [], "label": "no items, no batches"},
            {"args": [[1, 2, 3], 3], "expected": [[1, 2, 3]], "label": "exact fit, no empty batch at the end"},
            {"args": [["a", "b"], 5], "expected": [["a", "b"]]},
        ], 120),
]
