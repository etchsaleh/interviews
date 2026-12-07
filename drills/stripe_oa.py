"""Stripe OA speed drills: split, zip, loops, and sorting nested JSON, the tools reported
Stripe online assessments lean on. Plus a few predict-the-output traps."""

_SORT = "sorting-real-records"
_SPLIT = "splitting-and-joining-the-workhorses-of-parsing"
_BI = "2-built-in-functions-youll-use-constantly"
_FT = "12-functools-and-operator"
S = "Stripe OA speed"
T = "Stripe OA traps"

DRILLS = [
    {
        "id": "oa-query-string",
        "section": S,
        "ref": _SPLIT,
        "title": "Parse a query string",
        "prompt": """
Parse `key=value` pairs joined by `&` into a dict. Values made only of digits become `int`;
everything else stays a string. Split each pair on the **first** `=` only (values may
contain `=`), and skip empty pairs.

`parse_query("id=ch_1&amount=1250&currency=usd")` → `{"id": "ch_1", "amount": 1250, "currency": "usd"}`
""",
        "entry": "parse_query",
        "starter": "def parse_query(query: str) -> dict:\n    pass\n",
        "solution": """def parse_query(query: str) -> dict:
    result = {}
    for pair in query.split("&"):
        if not pair:
            continue
        key, _, value = pair.partition("=")
        result[key] = int(value) if value.isdigit() else value
    return result
""",
        "tests": [
            {"args": ["id=ch_1&amount=1250&currency=usd"],
             "expected": {"id": "ch_1", "amount": 1250, "currency": "usd"}},
            {"args": ["note=a=b&n=7"], "expected": {"note": "a=b", "n": 7}, "label": "split on the first = only"},
            {"args": ["flag=&&x=1"], "expected": {"flag": "", "x": 1}, "label": "empty value; empty pair"},
            {"args": [""], "expected": {}, "label": "empty string"},
        ],
        "target_s": 120,
        "kind": "write",
    },
    {
        "id": "oa-split-maxsplit",
        "section": S,
        "ref": _SPLIT,
        "title": "Log line: fixed fields, then free text",
        "prompt": """
A log line is `timestamp method path message`, where the message may contain spaces. Return
`[method, path, message]`. One `split` with a `maxsplit` does it.

`parse_log("2026-01-02T10:00:00 POST /v1/charges card declined: insufficient funds")` → `["POST", "/v1/charges", "card declined: insufficient funds"]`
""",
        "entry": "parse_log",
        "starter": "def parse_log(line: str) -> list[str]:\n    pass\n",
        "solution": """def parse_log(line: str) -> list[str]:
    _, method, path, message = line.split(" ", 3)
    return [method, path, message]
""",
        "tests": [
            {"args": ["2026-01-02T10:00:00 POST /v1/charges card declined: insufficient funds"],
             "expected": ["POST", "/v1/charges", "card declined: insufficient funds"]},
            {"args": ["t GET /v1/refunds ok"], "expected": ["GET", "/v1/refunds", "ok"]},
            {"args": ["t DELETE /v1/x a  b   c"], "expected": ["DELETE", "/v1/x", "a  b   c"],
             "label": "the message keeps its own spacing"},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "oa-zip-gaps",
        "section": S,
        "ref": _BI,
        "title": "Gaps between consecutive timestamps",
        "prompt": """
Return the differences between each timestamp and the one before it. Pair the list with
itself shifted by one using `zip`, with no index arithmetic.

`gaps([10, 12, 20, 21])` → `[2, 8, 1]`
""",
        "entry": "gaps",
        "starter": "def gaps(timestamps: list[int]) -> list[int]:\n    pass\n",
        "solution": """def gaps(timestamps: list[int]) -> list[int]:
    return [b - a for a, b in zip(timestamps, timestamps[1:])]
""",
        "tests": [
            {"args": [[10, 12, 20, 21]], "expected": [2, 8, 1]},
            {"args": [[5, 5]], "expected": [0]},
            {"args": [[7]], "expected": [], "label": "one timestamp: no gaps"},
            {"args": [[]], "expected": []},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "oa-zip-columns",
        "section": S,
        "ref": _BI,
        "title": "Column totals from CSV lines",
        "prompt": """
Each line is comma-separated integers, all lines the same width. Return the total of each
column. Parse the rows, then `zip(*rows)` turns rows into columns.

`column_totals(["1,2,3", "4,5,6"])` → `[5, 7, 9]`
""",
        "entry": "column_totals",
        "starter": "def column_totals(lines: list[str]) -> list[int]:\n    pass\n",
        "solution": """def column_totals(lines: list[str]) -> list[int]:
    rows = [[int(x) for x in line.split(",")] for line in lines]
    return [sum(column) for column in zip(*rows)]
""",
        "tests": [
            {"args": [["1,2,3", "4,5,6"]], "expected": [5, 7, 9]},
            {"args": [["10, 20", " 1,2", "-5,0"]], "expected": [6, 22], "label": "int() ignores spaces"},
            {"args": [["7"]], "expected": [7]},
            {"args": [[]], "expected": [], "label": "no lines"},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "oa-zip-receipt",
        "section": S,
        "ref": _BI,
        "title": "Numbered receipt lines",
        "prompt": """
`items` and `cents` are parallel lists. Return lines like `"1. coffee $3.50"`, numbered from 1.
Loop with `enumerate(zip(...), start=1)`, and format the cents with integer maths (no floats):
`f"{c // 100}.{c % 100:02d}"`.

`receipt(["coffee", "gum"], [350, 5])` → `["1. coffee $3.50", "2. gum $0.05"]`
""",
        "entry": "receipt",
        "starter": "def receipt(items: list[str], cents: list[int]) -> list[str]:\n    pass\n",
        "solution": """def receipt(items: list[str], cents: list[int]) -> list[str]:
    return [f"{i}. {item} ${c // 100}.{c % 100:02d}"
            for i, (item, c) in enumerate(zip(items, cents), start=1)]
""",
        "tests": [
            {"args": [["coffee", "gum"], [350, 5]], "expected": ["1. coffee $3.50", "2. gum $0.05"]},
            {"args": [["tv"], [129900]], "expected": ["1. tv $1299.00"]},
            {"args": [["a", "b", "c"], [10, 100, 1]], "expected": ["1. a $0.10", "2. b $1.00", "3. c $0.01"]},
            {"args": [[], []], "expected": []},
        ],
        "target_s": 120,
        "kind": "write",
    },
    {
        "id": "oa-sort-nested-json",
        "section": S,
        "ref": _SORT,
        "title": "Sort charges by nested fields",
        "prompt": """
Each charge looks like
`{"id": "ch_1", "amount": {"value": 500, "currency": "usd"}, "customer": {"country": "US"}}`.
Return the ids ordered by customer country **ascending**, then amount value **descending**,
then id ascending. One `sorted` with a tuple key.

`charge_order([{"id": "a", "amount": {"value": 5}, "customer": {"country": "US"}}, {"id": "b", "amount": {"value": 9}, "customer": {"country": "US"}}, {"id": "c", "amount": {"value": 1}, "customer": {"country": "DE"}}])` → `["c", "b", "a"]`
""",
        "entry": "charge_order",
        "starter": "def charge_order(charges: list[dict]) -> list[str]:\n    pass\n",
        "solution": """def charge_order(charges: list[dict]) -> list[str]:
    ranked = sorted(charges, key=lambda c: (c["customer"]["country"], -c["amount"]["value"], c["id"]))
    return [c["id"] for c in ranked]
""",
        "tests": [
            {"args": [[{"id": "a", "amount": {"value": 5}, "customer": {"country": "US"}},
                       {"id": "b", "amount": {"value": 9}, "customer": {"country": "US"}},
                       {"id": "c", "amount": {"value": 1}, "customer": {"country": "DE"}}]],
             "expected": ["c", "b", "a"]},
            {"args": [[{"id": "z", "amount": {"value": 5, "currency": "usd"}, "customer": {"country": "FR"}},
                       {"id": "y", "amount": {"value": 5, "currency": "eur"}, "customer": {"country": "FR"}}]],
             "expected": ["y", "z"], "label": "full tie on country and amount: by id"},
            {"args": [[{"id": "p", "amount": {"value": 100}, "customer": {"country": "GB"}},
                       {"id": "q", "amount": {"value": 2000}, "customer": {"country": "GB"}},
                       {"id": "r", "amount": {"value": 30}, "customer": {"country": "AU"}}]],
             "expected": ["r", "q", "p"], "label": "amounts compared as numbers"},
            {"args": [[]], "expected": []},
        ],
        "target_s": 120,
        "kind": "write",
    },
    {
        "id": "oa-sort-missing-key",
        "section": S,
        "ref": _SORT,
        "title": "Optional nested field, missing last",
        "prompt": """
Some disputes have `"metadata": {"priority": n}`; others have no `"metadata"`, or metadata
without `"priority"`. Return the ids ordered by priority ascending, disputes **without** a
priority last, ties by id. Read the field with chained `.get`, and put `priority is None`
first in the key tuple (`False` sorts before `True`).

`dispute_order([{"id": "d1"}, {"id": "d2", "metadata": {"priority": 2}}, {"id": "d3", "metadata": {"priority": 1}}])` → `["d3", "d2", "d1"]`
""",
        "entry": "dispute_order",
        "starter": "def dispute_order(disputes: list[dict]) -> list[str]:\n    pass\n",
        "solution": """def dispute_order(disputes: list[dict]) -> list[str]:
    def key(d):
        priority = d.get("metadata", {}).get("priority")
        return (priority is None, priority or 0, d["id"])
    return [d["id"] for d in sorted(disputes, key=key)]
""",
        "tests": [
            {"args": [[{"id": "d1"}, {"id": "d2", "metadata": {"priority": 2}},
                       {"id": "d3", "metadata": {"priority": 1}}]], "expected": ["d3", "d2", "d1"]},
            {"args": [[{"id": "b", "metadata": {}}, {"id": "a"}, {"id": "c", "metadata": {"priority": 0}}]],
             "expected": ["c", "a", "b"], "label": "priority 0 is a priority; empty metadata is missing"},
            {"args": [[{"id": "x", "metadata": {"priority": 3}}, {"id": "w", "metadata": {"priority": 3}}]],
             "expected": ["w", "x"], "label": "ties by id"},
            {"args": [[]], "expected": []},
        ],
        "target_s": 120,
        "kind": "write",
    },
    {
        "id": "oa-sort-json-events",
        "section": S,
        "ref": _SORT,
        "title": "Webhook events from a JSON string",
        "prompt": """
`payload` is a JSON string: a list of events like
`{"id": "evt_1", "created": 1700000000, "data": {"object": {"amount": 500}}}`. Return the ids
of the events, **newest first** (`created` descending), ties by amount descending, then id
ascending. `json.loads` first.

`latest_events('[{"id": "e1", "created": 5, "data": {"object": {"amount": 1}}}, {"id": "e2", "created": 9, "data": {"object": {"amount": 1}}}]')` → `["e2", "e1"]`
""",
        "entry": "latest_events",
        "starter": "def latest_events(payload: str) -> list[str]:\n    pass\n",
        "solution": """import json


def latest_events(payload: str) -> list[str]:
    events = json.loads(payload)
    events.sort(key=lambda e: (-e["created"], -e["data"]["object"]["amount"], e["id"]))
    return [e["id"] for e in events]
""",
        "tests": [
            {"args": ['[{"id": "e1", "created": 5, "data": {"object": {"amount": 1}}}, '
                      '{"id": "e2", "created": 9, "data": {"object": {"amount": 1}}}]'], "expected": ["e2", "e1"]},
            {"args": ['[{"id": "a", "created": 3, "data": {"object": {"amount": 10}}}, '
                      '{"id": "b", "created": 3, "data": {"object": {"amount": 90}}}, '
                      '{"id": "c", "created": 3, "data": {"object": {"amount": 90}}}]'],
             "expected": ["b", "c", "a"], "label": "same time: amount down, then id up"},
            {"args": ["[]"], "expected": []},
        ],
        "target_s": 120,
        "kind": "write",
    },
    {
        "id": "oa-version-sort",
        "section": S,
        "ref": _SORT,
        "title": "Sort API versions numerically",
        "prompt": """
Sort version strings like `"1.10.0"` numerically, part by part: `"1.9.2"` comes before
`"1.10.0"`, and `"1.2"` before `"1.2.1"`. Key: a tuple of ints from `split(".")`.

`sort_versions(["1.10.0", "1.9.2", "1.2"])` → `["1.2", "1.9.2", "1.10.0"]`
""",
        "entry": "sort_versions",
        "starter": "def sort_versions(versions: list[str]) -> list[str]:\n    pass\n",
        "solution": """def sort_versions(versions: list[str]) -> list[str]:
    return sorted(versions, key=lambda v: tuple(int(part) for part in v.split(".")))
""",
        "tests": [
            {"args": [["1.10.0", "1.9.2", "1.2"]], "expected": ["1.2", "1.9.2", "1.10.0"]},
            {"args": [["1.2.1", "1.2"]], "expected": ["1.2", "1.2.1"], "label": "a prefix comes first"},
            {"args": [["10.0", "9.99", "10"]], "expected": ["9.99", "10", "10.0"]},
            {"args": [[]], "expected": []},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "oa-cmp-to-key",
        "section": S,
        "ref": _FT,
        "title": "A Java-style comparator",
        "prompt": """
Arrange non-negative integers so that, concatenated, they form the **largest** number; return
it as a string. No key function expresses this: `a` goes before `b` when `str(a) + str(b)` is
bigger than `str(b) + str(a)`. Write that as a comparator returning -1 / 0 / 1 (like Java's
`compare`) and pass it with `functools.cmp_to_key`. All zeros give `"0"`.

`largest_number([3, 30, 34, 5, 9])` → `"9534330"`
""",
        "entry": "largest_number",
        "starter": "def largest_number(nums: list[int]) -> str:\n    pass\n",
        "solution": """from functools import cmp_to_key


def largest_number(nums: list[int]) -> str:
    def compare(a, b):
        if a + b > b + a:
            return -1
        if a + b < b + a:
            return 1
        return 0
    joined = "".join(sorted(map(str, nums), key=cmp_to_key(compare)))
    return joined.lstrip("0") or "0"
""",
        "tests": [
            {"args": [[3, 30, 34, 5, 9]], "expected": "9534330"},
            {"args": [[10, 2]], "expected": "210"},
            {"args": [[0, 0]], "expected": "0", "label": "all zeros"},
            {"args": [[121, 12]], "expected": "12121"},
        ],
        "target_s": 180,
        "kind": "write",
    },
    {
        "id": "oa-group-totals",
        "section": S,
        "ref": _SORT,
        "title": "Totals per merchant, ranked",
        "prompt": """
Each line is `merchant,amount_cents,status`. Sum the amounts of `succeeded` lines per merchant
and return `"merchant:total"` strings, biggest total first, ties by merchant name. Merchants
with no successful lines don't appear.

`merchant_totals(["acme,500,succeeded", "bolt,900,failed", "bolt,300,succeeded", "acme,100,succeeded"])` → `["acme:600", "bolt:300"]`
""",
        "entry": "merchant_totals",
        "starter": "def merchant_totals(lines: list[str]) -> list[str]:\n    pass\n",
        "solution": """from collections import defaultdict


def merchant_totals(lines: list[str]) -> list[str]:
    totals = defaultdict(int)
    for line in lines:
        merchant, amount, status = line.split(",")
        if status == "succeeded":
            totals[merchant] += int(amount)
    ranked = sorted(totals.items(), key=lambda kv: (-kv[1], kv[0]))
    return [f"{merchant}:{total}" for merchant, total in ranked]
""",
        "tests": [
            {"args": [["acme,500,succeeded", "bolt,900,failed", "bolt,300,succeeded", "acme,100,succeeded"]],
             "expected": ["acme:600", "bolt:300"]},
            {"args": [["b,50,succeeded", "a,50,succeeded", "c,9,succeeded"]], "expected": ["a:50", "b:50", "c:9"],
             "label": "ties by name; 50 beats 9 as a number"},
            {"args": [["x,100,failed"]], "expected": [], "label": "no successes"},
            {"args": [[]], "expected": []},
        ],
        "target_s": 120,
        "kind": "write",
    },
    {
        "id": "oa-fix-string-amounts",
        "section": S,
        "ref": _SORT,
        "title": "Top amounts sorted as text",
        "prompt": """
Lines are `name,amount`. `top_amounts` should return the `k` largest amounts as **ints**,
largest first. It returns the wrong values. Fix it.

`top_amounts(["ada,900", "bo,1200", "cy,50"], 2)` → `[1200, 900]`
""",
        "entry": "top_amounts",
        "starter": """def top_amounts(lines: list[str], k: int) -> list[int]:
    amounts = [line.split(",")[1] for line in lines]
    amounts.sort(reverse=True)
    return amounts[:k]
""",
        "solution": """def top_amounts(lines: list[str], k: int) -> list[int]:
    amounts = [int(line.split(",")[1]) for line in lines]
    amounts.sort(reverse=True)
    return amounts[:k]
""",
        "tests": [
            {"args": [["ada,900", "bo,1200", "cy,50"], 2], "expected": [1200, 900],
             "label": "as text, '900' > '50' > '1200'"},
            {"args": [["a,5", "b,40", "c,300"], 3], "expected": [300, 40, 5]},
            {"args": [["a,7"], 5], "expected": [7], "label": "k larger than the list"},
        ],
        "target_s": 60,
        "kind": "fix",
    },
]

QUIZ = [
    {
        "id": "oa-q-sort-numeric-strings",
        "topic": T,
        "code": 'print(sorted(["10", "9", "100"]))',
        "output": "['10', '100', '9']",
        "distractors": ["['9', '10', '100']", "['100', '10', '9']", "['10', '9', '100']"],
        "explain": "Strings compare character by character, so `\"100\"` < `\"9\"`. Fields from "
                   "`split` are strings: convert with `int` before sorting or comparing, or sort "
                   "with `key=int`.",
    },
    {
        "id": "oa-q-sort-returns-none",
        "topic": T,
        "code": "x = [3, 1, 2]\ny = x.sort()\nprint(y, x)",
        "output": "None [1, 2, 3]",
        "distractors": ["[1, 2, 3] [1, 2, 3]", "[1, 2, 3] [3, 1, 2]", "None [3, 1, 2]"],
        "explain": "`list.sort()` sorts in place and returns `None`; `sorted(x)` returns a new list. "
                   "`return items.sort()` is a classic way to fail every test.",
    },
    {
        "id": "oa-q-split-maxsplit",
        "topic": T,
        "code": 'print("note=a=b".split("=", 1))',
        "output": "['note', 'a=b']",
        "distractors": ["['note', 'a', 'b']", "['note=a', 'b']", "['note', '=a=b']"],
        "explain": "The second argument is `maxsplit`: at most that many splits, from the left. "
                   "`rsplit(\"=\", 1)` splits from the right; `partition(\"=\")` always gives 3 parts.",
    },
    {
        "id": "oa-q-sorted-dict",
        "topic": T,
        "code": 'counts = {"b": 1, "a": 2}\nprint(sorted(counts))',
        "output": "['a', 'b']",
        "distractors": ["[('a', 2), ('b', 1)]", "[1, 2]", "['b', 'a']"],
        "explain": "Iterating a dict gives its keys, so `sorted(d)` is the sorted keys. Sort "
                   "`d.items()` to keep the values: `sorted(d.items(), key=lambda kv: -kv[1])`.",
    },
    {
        "id": "oa-q-reverse-stable",
        "topic": T,
        "code": 'rows = [("bo", 2), ("ada", 1), ("cy", 2)]\n'
                'print([n for n, _ in sorted(rows, key=lambda r: r[1], reverse=True)])',
        "output": "['bo', 'cy', 'ada']",
        "distractors": ["['cy', 'bo', 'ada']", "['ada', 'bo', 'cy']", "['ada', 'cy', 'bo']"],
        "explain": "`reverse=True` still keeps equal items in their original order (the sort "
                   "stays stable), so `bo` stays ahead of `cy`. Don't rely on input order for "
                   "ties a statement defines: add the tie-breaker to the key.",
    },
    {
        "id": "oa-q-max-first-tie",
        "topic": T,
        "code": 'print(max(["ab", "cd", "e"], key=len))',
        "output": "ab",
        "distractors": ["cd", "e", "['ab', 'cd']"],
        "explain": "On a tie, `max` and `min` return the **first** item with the best key. If the "
                   "statement says \"ties by name\", put the name in the key: "
                   "`min(xs, key=lambda s: (-len(s), s))`.",
    },
    {
        "id": "oa-q-zip-star",
        "topic": T,
        "code": 'print(list(zip(*[(1, "a"), (2, "b")])))',
        "output": "[(1, 2), ('a', 'b')]",
        "distractors": ["[(1, 'a'), (2, 'b')]", "[[1, 2], ['a', 'b']]", "[1, 'a', 2, 'b']"],
        "explain": "`zip(*rows)` passes each row as a separate argument, so it pairs the first "
                   "items, then the second items: rows become columns (a transpose). Unzip "
                   "pairs with `ids, names = zip(*pairs)`.",
    },
    {
        "id": "oa-q-sort-dicts",
        "topic": T,
        "code": 'rows = [{"amount": 5}, {"amount": 3}]\ntry:\n    print(sorted(rows))\n'
                'except TypeError as e:\n    print("TypeError:", e)',
        "output": "TypeError: '<' not supported between instances of 'dict' and 'dict'",
        "distractors": ["[{'amount': 3}, {'amount': 5}]", "[{'amount': 5}, {'amount': 3}]",
                        "TypeError: unhashable type: 'dict'"],
        "explain": "Dicts have no order, so JSON records always need a key: "
                   "`sorted(rows, key=lambda r: r[\"amount\"])`. Tuples and lists do compare, "
                   "item by item, which is what makes tuple keys work.",
    },
]
