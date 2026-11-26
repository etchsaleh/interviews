"""A few core drills and quiz items: the model the other drill modules follow."""

DRILLS = [
    {
        "id": "group-by-key",
        "section": "Dicts",
        "ref": "6-dictionaries",
        "title": "Group records by a field",
        "prompt": """
Group `records` by their `"team"` value. Return a dict of team → list of names, keeping
input order within each team.

`group_names([{"name": "Ada", "team": "core"}, {"name": "Bo", "team": "web"}, {"name": "Cy", "team": "core"}])`
→ `{"core": ["Ada", "Cy"], "web": ["Bo"]}`
""",
        "entry": "group_names",
        "starter": "def group_names(records: list[dict]) -> dict[str, list[str]]:\n    pass\n",
        "solution": """from collections import defaultdict


def group_names(records: list[dict]) -> dict[str, list[str]]:
    groups = defaultdict(list)
    for r in records:
        groups[r["team"]].append(r["name"])
    return dict(groups)
""",
        "tests": [
            {"args": [[{"name": "Ada", "team": "core"}, {"name": "Bo", "team": "web"}, {"name": "Cy", "team": "core"}]],
             "expected": {"core": ["Ada", "Cy"], "web": ["Bo"]}},
            {"args": [[]], "expected": {}, "label": "no records"},
            {"args": [[{"name": "Ada", "team": "x"}, {"name": "Ada", "team": "x"}]], "expected": {"x": ["Ada", "Ada"]},
             "label": "duplicates kept"},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "sort-two-keys",
        "section": "Sorting",
        "ref": "4-lists",
        "title": "Sort by two keys, opposite directions",
        "prompt": """
Sort `orders` by `"date"` ascending (ISO strings), then by `"amount"` **descending**. Return
the order ids.

`[{"id": 1, "date": "2026-03-02", "amount": 5}, {"id": 2, "date": "2026-03-01", "amount": 1}, {"id": 3, "date": "2026-03-01", "amount": 9}]`
→ `[3, 2, 1]`
""",
        "entry": "order_ids",
        "starter": "def order_ids(orders: list[dict]) -> list[int]:\n    pass\n",
        "solution": """def order_ids(orders: list[dict]) -> list[int]:
    ranked = sorted(orders, key=lambda o: (o["date"], -o["amount"]))
    return [o["id"] for o in ranked]
""",
        "tests": [
            {"args": [[{"id": 1, "date": "2026-03-02", "amount": 5}, {"id": 2, "date": "2026-03-01", "amount": 1},
                       {"id": 3, "date": "2026-03-01", "amount": 9}]], "expected": [3, 2, 1]},
            {"args": [[]], "expected": []},
            {"args": [[{"id": 1, "date": "2026-01-01", "amount": 2}, {"id": 2, "date": "2026-01-01", "amount": 2}]],
             "expected": [1, 2], "label": "full ties keep input order (sort is stable)"},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "fix-mutable-default",
        "section": "Fix the bug",
        "ref": "23-idioms-checklist",
        "title": "Tags leak between calls",
        "prompt": """
`add_tag(tag)` should return a **new** list containing just `tag`, and `add_tag(tag, tags)`
should return `tags` plus `tag`. Calling it twice without `tags` returns `['a', 'b']` instead
of `['b']`. Fix it.
""",
        "entry": "run_calls",
        "starter": """def add_tag(tag, tags=[]):
    tags.append(tag)
    return tags


def run_calls(calls):
    return [add_tag(*c) for c in calls]
""",
        "solution": """def add_tag(tag, tags=None):
    tags = [] if tags is None else tags
    tags.append(tag)
    return tags


def run_calls(calls):
    return [add_tag(*c) for c in calls]
""",
        "tests": [
            {"args": [[["a"], ["b"]]], "expected": [["a"], ["b"]], "label": "two calls without a list"},
            {"args": [[["a", ["x"]]]], "expected": [["x", "a"]], "label": "an explicit list"},
            {"args": [[["a"], ["b", ["y"]], ["c"]]], "expected": [["a"], ["y", "b"], ["c"]]},
        ],
        "target_s": 60,
        "kind": "fix",
    },
]

QUIZ = [
    {
        "id": "q-late-binding",
        "topic": "Functions & closures",
        "code": "fns = [lambda: i for i in range(3)]\nprint([f() for f in fns])",
        "output": "[2, 2, 2]",
        "distractors": ["[0, 1, 2]", "[0, 0, 0]", "NameError: name 'i' is not defined"],
        "explain": "Closures look up `i` when called, not when defined; by then the loop has finished with "
                   "`i == 2`. Bind it now with a default: `lambda i=i: i`.",
    },
]
