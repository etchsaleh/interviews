"""Container drills: dicts, sets and the `collections` module."""

DRILLS = [
    # ------------------------------------------------------------------ Dicts
    {
        "id": "c-get-default",
        "section": "Dicts",
        "ref": "6-dictionaries",
        "title": "Look up with a default",
        "prompt": """
Map each HTTP status code in `codes` to its label from `labels`. Codes missing from `labels`
become `"unknown"`.

`status_labels(["200", "418"], {"200": "OK", "404": "Not Found"})` → `["OK", "unknown"]`
""",
        "entry": "status_labels",
        "starter": "def status_labels(codes: list[str], labels: dict[str, str]) -> list[str]:\n    pass\n",
        "solution": """def status_labels(codes: list[str], labels: dict[str, str]) -> list[str]:
    return [labels.get(c, "unknown") for c in codes]
""",
        "tests": [
            {"args": [["200", "418"], {"200": "OK", "404": "Not Found"}], "expected": ["OK", "unknown"]},
            {"args": [[], {"200": "OK"}], "expected": [], "label": "no codes"},
            {"args": [["500", "500"], {}], "expected": ["unknown", "unknown"], "label": "empty label table"},
            {"args": [["404", "200", "404"], {"200": "OK", "404": "Not Found"}],
             "expected": ["Not Found", "OK", "Not Found"]},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "c-setdefault-index",
        "section": "Dicts",
        "ref": "6-dictionaries",
        "title": "Build a tag index with setdefault",
        "prompt": """
Each post is `{"id": int, "tags": [str]}`. Return an inverted index tag → list of post ids, in
input order. Use `dict.setdefault` (no imports).

`tag_index([{"id": 1, "tags": ["py", "web"]}, {"id": 2, "tags": ["py"]}])` → `{"py": [1, 2], "web": [1]}`
""",
        "entry": "tag_index",
        "starter": "def tag_index(posts: list[dict]) -> dict[str, list[int]]:\n    pass\n",
        "solution": """def tag_index(posts: list[dict]) -> dict[str, list[int]]:
    index = {}
    for p in posts:
        for tag in p["tags"]:
            index.setdefault(tag, []).append(p["id"])
    return index
""",
        "tests": [
            {"args": [[{"id": 1, "tags": ["py", "web"]}, {"id": 2, "tags": ["py"]}]],
             "expected": {"py": [1, 2], "web": [1]}},
            {"args": [[]], "expected": {}, "label": "no posts"},
            {"args": [[{"id": 7, "tags": []}]], "expected": {}, "label": "a post with no tags"},
            {"args": [[{"id": 3, "tags": ["ops"]}, {"id": 1, "tags": ["ops", "db"]}]],
             "expected": {"ops": [3, 1], "db": [1]}, "label": "input order, not sorted"},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "c-merge-layers",
        "section": "Dicts",
        "ref": "6-dictionaries",
        "title": "Merge config layers",
        "prompt": """
Merge three config dicts into a **new** dict where later layers win: `defaults`, then `env`,
then `cli`. Don't mutate the inputs (use `|` or `{**a, **b}`).

`merge_config({"port": 80, "debug": False}, {"port": 8080}, {"debug": True})` → `{"port": 8080, "debug": True}`
""",
        "entry": "merge_config",
        "starter": "def merge_config(defaults: dict, env: dict, cli: dict) -> dict:\n    pass\n",
        "solution": """def merge_config(defaults: dict, env: dict, cli: dict) -> dict:
    return defaults | env | cli
""",
        "tests": [
            {"args": [{"port": 80, "debug": False}, {"port": 8080}, {"debug": True}],
             "expected": {"port": 8080, "debug": True}},
            {"args": [{}, {}, {}], "expected": {}, "label": "all empty"},
            {"args": [{"port": 80}, {"port": 81}, {"port": 82}], "expected": {"port": 82}, "label": "cli wins"},
            {"args": [{"host": "a"}, {}, {"log": "info"}], "expected": {"host": "a", "log": "info"},
             "label": "keys only in one layer survive"},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "c-invert-collisions",
        "section": "Dicts",
        "ref": "6-dictionaries",
        "title": "Invert a mapping with collisions",
        "prompt": """
Invert `roles` (user → role) into role → **sorted** list of users. Several users can share a
role, so values can't simply become keys.

`users_by_role({"bo": "admin", "ada": "admin", "cy": "dev"})` → `{"admin": ["ada", "bo"], "dev": ["cy"]}`
""",
        "entry": "users_by_role",
        "starter": "def users_by_role(roles: dict[str, str]) -> dict[str, list[str]]:\n    pass\n",
        "solution": """def users_by_role(roles: dict[str, str]) -> dict[str, list[str]]:
    inverted = {}
    for user, role in sorted(roles.items()):
        inverted.setdefault(role, []).append(user)
    return inverted
""",
        "tests": [
            {"args": [{"bo": "admin", "ada": "admin", "cy": "dev"}], "expected": {"admin": ["ada", "bo"], "dev": ["cy"]}},
            {"args": [{}], "expected": {}, "label": "empty mapping"},
            {"args": [{"x": "r1", "y": "r2"}], "expected": {"r1": ["x"], "r2": ["y"]}, "label": "no collisions"},
            {"args": [{"z": "ops", "m": "ops", "a": "ops"}], "expected": {"ops": ["a", "m", "z"]},
             "label": "everyone collides"},
        ],
        "target_s": 120,
        "kind": "write",
    },
    {
        "id": "c-nested-get",
        "section": "Dicts",
        "ref": "6-dictionaries",
        "title": "Safe nested lookup in JSON",
        "prompt": """
`payload` is parsed JSON like `{"user": {"address": {"city": "Oslo"}}}`. Return the city, or
`None` if `"user"`, `"address"` or `"city"` is missing. Chain `.get` calls; no try/except.

`user_city({"user": {"name": "Ada"}})` → `None`
""",
        "entry": "user_city",
        "starter": "def user_city(payload: dict) -> str | None:\n    pass\n",
        "solution": """def user_city(payload: dict) -> str | None:
    return payload.get("user", {}).get("address", {}).get("city")
""",
        "tests": [
            {"args": [{"user": {"address": {"city": "Oslo"}}}], "expected": "Oslo"},
            {"args": [{"user": {"name": "Ada"}}], "expected": None, "label": "no address"},
            {"args": [{}], "expected": None, "label": "no user"},
            {"args": [{"user": {"address": {"zip": "0150"}}}], "expected": None, "label": "no city"},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "c-count-with-get",
        "section": "Dicts",
        "ref": "6-dictionaries",
        "title": "Count with dict.get",
        "prompt": """
Each log line is `"METHOD PATH STATUS"`. Count lines per status code with a plain dict and
`d[k] = d.get(k, 0) + 1` (no imports).

`status_counts(["GET / 200", "POST /login 401", "GET /x 200"])` → `{"200": 2, "401": 1}`
""",
        "entry": "status_counts",
        "starter": "def status_counts(lines: list[str]) -> dict[str, int]:\n    pass\n",
        "solution": """def status_counts(lines: list[str]) -> dict[str, int]:
    counts = {}
    for line in lines:
        status = line.split()[-1]
        counts[status] = counts.get(status, 0) + 1
    return counts
""",
        "tests": [
            {"args": [["GET / 200", "POST /login 401", "GET /x 200"]], "expected": {"200": 2, "401": 1}},
            {"args": [[]], "expected": {}, "label": "no lines"},
            {"args": [["GET /a 500"]], "expected": {"500": 1}},
            {"args": [["GET /a 404", "GET /b 404", "GET /c 404"]], "expected": {"404": 3}},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "c-sort-items-by-value",
        "section": "Dicts",
        "ref": "6-dictionaries",
        "title": "Rank keys by value",
        "prompt": """
`scores` maps player → points. Return the players ranked by points **descending**, ties broken
by name ascending. Sort `scores.items()`.

`leaderboard({"bo": 5, "ada": 9, "cy": 5})` → `["ada", "bo", "cy"]`
""",
        "entry": "leaderboard",
        "starter": "def leaderboard(scores: dict[str, int]) -> list[str]:\n    pass\n",
        "solution": """def leaderboard(scores: dict[str, int]) -> list[str]:
    ranked = sorted(scores.items(), key=lambda kv: (-kv[1], kv[0]))
    return [name for name, _ in ranked]
""",
        "tests": [
            {"args": [{"bo": 5, "ada": 9, "cy": 5}], "expected": ["ada", "bo", "cy"]},
            {"args": [{}], "expected": [], "label": "no players"},
            {"args": [{"zed": 1, "amy": 1}], "expected": ["amy", "zed"], "label": "tie broken by name"},
            {"args": [{"a": -2, "b": 0}], "expected": ["b", "a"], "label": "negative points"},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "c-zip-dict",
        "section": "Dicts",
        "ref": "6-dictionaries",
        "title": "Rows to dicts with zip",
        "prompt": """
Turn CSV-style `rows` into dicts keyed by the `header` columns, using `dict(zip(...))`.

`to_records(["id", "name"], [["1", "Ada"], ["2", "Bo"]])` → `[{"id": "1", "name": "Ada"}, {"id": "2", "name": "Bo"}]`
""",
        "entry": "to_records",
        "starter": "def to_records(header: list[str], rows: list[list[str]]) -> list[dict[str, str]]:\n    pass\n",
        "solution": """def to_records(header: list[str], rows: list[list[str]]) -> list[dict[str, str]]:
    return [dict(zip(header, row)) for row in rows]
""",
        "tests": [
            {"args": [["id", "name"], [["1", "Ada"], ["2", "Bo"]]],
             "expected": [{"id": "1", "name": "Ada"}, {"id": "2", "name": "Bo"}]},
            {"args": [["id"], []], "expected": [], "label": "header only"},
            {"args": [["sku", "qty", "price"], [["A1", "3", "9.99"]]],
             "expected": [{"sku": "A1", "qty": "3", "price": "9.99"}]},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "c-filter-by-value",
        "section": "Dicts",
        "ref": "6-dictionaries",
        "title": "Filter a dict by value",
        "prompt": """
`stock` maps SKU → quantity. Return a new dict with only the SKUs that are in stock
(quantity > 0), using a dict comprehension.

`in_stock({"A1": 3, "B2": 0, "C3": 7})` → `{"A1": 3, "C3": 7}`
""",
        "entry": "in_stock",
        "starter": "def in_stock(stock: dict[str, int]) -> dict[str, int]:\n    pass\n",
        "solution": """def in_stock(stock: dict[str, int]) -> dict[str, int]:
    return {sku: qty for sku, qty in stock.items() if qty > 0}
""",
        "tests": [
            {"args": [{"A1": 3, "B2": 0, "C3": 7}], "expected": {"A1": 3, "C3": 7}},
            {"args": [{}], "expected": {}, "label": "empty"},
            {"args": [{"A1": 0, "B2": -1}], "expected": {}, "label": "nothing in stock (negative = oversold)"},
            {"args": [{"Z9": 1}], "expected": {"Z9": 1}},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "c-update-vs-merge",
        "section": "Dicts",
        "ref": "6-dictionaries",
        "title": "Snapshots: merge, don't update",
        "prompt": """
Apply each patch in `patches` to `base` in turn and return the list of config snapshots, one
after each patch. Each snapshot must be its own dict: `d.update(p)` mutates one dict in place
(every snapshot would be the same object), while `d | p` builds a new one.

`snapshots({"v": 1}, [{"v": 2}, {"x": 0}])` → `[{"v": 2}, {"v": 2, "x": 0}]`
""",
        "entry": "snapshots",
        "starter": "def snapshots(base: dict, patches: list[dict]) -> list[dict]:\n    pass\n",
        "solution": """def snapshots(base: dict, patches: list[dict]) -> list[dict]:
    history = []
    for patch in patches:
        base = base | patch
        history.append(base)
    return history
""",
        "tests": [
            {"args": [{"v": 1}, [{"v": 2}, {"x": 0}]], "expected": [{"v": 2}, {"v": 2, "x": 0}],
             "label": "earlier snapshots don't change"},
            {"args": [{"v": 1}, []], "expected": [], "label": "no patches"},
            {"args": [{}, [{"a": 1}, {"a": 2}, {"b": 3}]], "expected": [{"a": 1}, {"a": 2}, {"a": 2, "b": 3}]},
        ],
        "target_s": 120,
        "kind": "write",
    },
    {
        "id": "c-pop-default",
        "section": "Dicts",
        "ref": "6-dictionaries",
        "title": "Pop a parameter with a default",
        "prompt": """
Split query `params` into `(limit, rest)`: `limit` is `int(params["limit"])`, or `20` if absent,
and `rest` is a copy of the other params. Don't mutate the input; use `dict.pop` with a default.

`take_limit({"q": "py", "limit": "5"})` → `(5, {"q": "py"})`
""",
        "entry": "take_limit",
        "starter": "def take_limit(params: dict[str, str]) -> tuple[int, dict[str, str]]:\n    pass\n",
        "solution": """def take_limit(params: dict[str, str]) -> tuple[int, dict[str, str]]:
    rest = dict(params)
    limit = int(rest.pop("limit", 20))
    return limit, rest
""",
        "tests": [
            {"args": [{"q": "py", "limit": "5"}], "expected": [5, {"q": "py"}]},
            {"args": [{"q": "py"}], "expected": [20, {"q": "py"}], "label": "no limit: default 20"},
            {"args": [{}], "expected": [20, {}], "label": "no params"},
            {"args": [{"limit": "100"}], "expected": [100, {}]},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "c-common-keys",
        "section": "Dicts",
        "ref": "6-dictionaries",
        "title": "Keys present in both dicts",
        "prompt": """
Return the field names present in both `old` and `new` records, sorted. Key views support
set operators, so `a.keys() & b.keys()` works directly.

`shared_fields({"id": 1, "name": "Ada"}, {"id": 1, "email": "a@x.io"})` → `["id"]`
""",
        "entry": "shared_fields",
        "starter": "def shared_fields(old: dict, new: dict) -> list[str]:\n    pass\n",
        "solution": """def shared_fields(old: dict, new: dict) -> list[str]:
    return sorted(old.keys() & new.keys())
""",
        "tests": [
            {"args": [{"id": 1, "name": "Ada"}, {"id": 1, "email": "a@x.io"}], "expected": ["id"]},
            {"args": [{}, {"id": 1}], "expected": [], "label": "one empty"},
            {"args": [{"b": 1, "a": 2}, {"a": 0, "b": 0}], "expected": ["a", "b"],
             "label": "values don't matter"},
            {"args": [{"x": 1}, {"y": 1}], "expected": [], "label": "nothing shared"},
        ],
        "target_s": 60,
        "kind": "write",
    },
    # ------------------------------------------------------------------- Sets
    {
        "id": "c-dedupe-ids",
        "section": "Sets",
        "ref": "7-sets",
        "title": "Distinct user ids",
        "prompt": """
`hits` is a list of user ids from an access log, with repeats. Return the distinct ids, sorted.

`distinct_users([42, 7, 42, 9, 7])` → `[7, 9, 42]`
""",
        "entry": "distinct_users",
        "starter": "def distinct_users(hits: list[int]) -> list[int]:\n    pass\n",
        "solution": """def distinct_users(hits: list[int]) -> list[int]:
    return sorted(set(hits))
""",
        "tests": [
            {"args": [[42, 7, 42, 9, 7]], "expected": [7, 9, 42]},
            {"args": [[]], "expected": [], "label": "empty log"},
            {"args": [[5, 5, 5]], "expected": [5], "label": "all duplicates"},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "c-set-algebra",
        "section": "Sets",
        "ref": "7-sets",
        "title": "Signed up vs paid",
        "prompt": """
Given lists of user ids `signed_up` and `paid`, return a dict with sorted lists:
`"both"` (in both), `"either"` (in at least one) and `"trial_only"` (signed up, never paid).
Use `&`, `|` and `-`.

`funnel([1, 2, 3], [2, 4])` → `{"both": [2], "either": [1, 2, 3, 4], "trial_only": [1, 3]}`
""",
        "entry": "funnel",
        "starter": "def funnel(signed_up: list[int], paid: list[int]) -> dict[str, list[int]]:\n    pass\n",
        "solution": """def funnel(signed_up: list[int], paid: list[int]) -> dict[str, list[int]]:
    s, p = set(signed_up), set(paid)
    return {"both": sorted(s & p), "either": sorted(s | p), "trial_only": sorted(s - p)}
""",
        "tests": [
            {"args": [[1, 2, 3], [2, 4]], "expected": {"both": [2], "either": [1, 2, 3, 4], "trial_only": [1, 3]}},
            {"args": [[], []], "expected": {"both": [], "either": [], "trial_only": []}, "label": "no users"},
            {"args": [[1, 1, 2], [1, 2]], "expected": {"both": [1, 2], "either": [1, 2], "trial_only": []},
             "label": "duplicates, everyone paid"},
            {"args": [[], [5]], "expected": {"both": [], "either": [5], "trial_only": []},
             "label": "paid without signing up"},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "c-config-diff",
        "section": "Sets",
        "ref": "7-sets",
        "title": "Config diff with symmetric difference",
        "prompt": """
`old` and `new` are config files as lists of `"key=value"` lines. Return the lines that appear
in exactly one of them (added, removed or changed), sorted. Use `^`.

`config_diff(["a=1", "b=2"], ["a=1", "b=3"])` → `["b=2", "b=3"]`
""",
        "entry": "config_diff",
        "starter": "def config_diff(old: list[str], new: list[str]) -> list[str]:\n    pass\n",
        "solution": """def config_diff(old: list[str], new: list[str]) -> list[str]:
    return sorted(set(old) ^ set(new))
""",
        "tests": [
            {"args": [["a=1", "b=2"], ["a=1", "b=3"]], "expected": ["b=2", "b=3"]},
            {"args": [["a=1"], ["a=1"]], "expected": [], "label": "identical"},
            {"args": [[], ["x=1"]], "expected": ["x=1"], "label": "a line added"},
            {"args": [["b=2", "a=1"], ["a=1", "b=2"]], "expected": [], "label": "order doesn't matter"},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "c-subset-perms",
        "section": "Sets",
        "ref": "7-sets",
        "title": "Permission check with a subset",
        "prompt": """
Return whether the user holds **every** permission in `required`. Use a subset test (`<=` or
`issubset`).

`can_access(["read", "write"], ["read"])` → `True`
""",
        "entry": "can_access",
        "starter": "def can_access(granted: list[str], required: list[str]) -> bool:\n    pass\n",
        "solution": """def can_access(granted: list[str], required: list[str]) -> bool:
    return set(required) <= set(granted)
""",
        "tests": [
            {"args": [["read", "write"], ["read"]], "expected": True},
            {"args": [["read"], ["read", "admin"]], "expected": False, "label": "one missing"},
            {"args": [[], []], "expected": True, "label": "nothing required"},
            {"args": [[], ["read"]], "expected": False, "label": "no permissions"},
            {"args": [["write", "read"], ["read", "write"]], "expected": True, "label": "exactly equal"},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "c-set-comprehension",
        "section": "Sets",
        "ref": "7-sets",
        "title": "Distinct email domains",
        "prompt": """
Return the distinct domains (the part after `@`, lowercased) of `emails`, sorted. Use a set
comprehension.

`domains(["ada@X.io", "bo@x.io", "cy@corp.com"])` → `["corp.com", "x.io"]`
""",
        "entry": "domains",
        "starter": "def domains(emails: list[str]) -> list[str]:\n    pass\n",
        "solution": """def domains(emails: list[str]) -> list[str]:
    return sorted({e.split("@")[1].lower() for e in emails})
""",
        "tests": [
            {"args": [["ada@X.io", "bo@x.io", "cy@corp.com"]], "expected": ["corp.com", "x.io"]},
            {"args": [[]], "expected": [], "label": "no emails"},
            {"args": [["a@Mail.COM", "b@mail.com"]], "expected": ["mail.com"], "label": "case-only duplicates"},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "c-frozenset-pairs",
        "section": "Sets",
        "ref": "7-sets",
        "title": "Unordered pairs as dict keys",
        "prompt": """
Each message is `[sender, receiver]` (never the same person). Count messages per conversation,
where A→B and B→A are the same conversation: key a dict by `frozenset`. Return
`[[a, b], count]` entries with each pair sorted, the whole list sorted.

`conversations([["bo", "ada"], ["ada", "bo"], ["cy", "ada"]])` → `[[["ada", "bo"], 2], [["ada", "cy"], 1]]`
""",
        "entry": "conversations",
        "starter": "def conversations(messages: list[list[str]]) -> list:\n    pass\n",
        "solution": """def conversations(messages: list[list[str]]) -> list:
    counts = {}
    for msg in messages:
        pair = frozenset(msg)
        counts[pair] = counts.get(pair, 0) + 1
    return sorted([sorted(pair), n] for pair, n in counts.items())
""",
        "tests": [
            {"args": [[["bo", "ada"], ["ada", "bo"], ["cy", "ada"]]], "expected": [[["ada", "bo"], 2], [["ada", "cy"], 1]]},
            {"args": [[]], "expected": [], "label": "no messages"},
            {"args": [[["x", "y"], ["y", "x"], ["y", "x"]]], "expected": [[["x", "y"], 3]], "label": "both directions"},
        ],
        "target_s": 120,
        "kind": "write",
    },
    # ------------------------------------------------------------- collections
    {
        "id": "c-most-common-ties",
        "section": "collections",
        "ref": "8-collections-the-upgraded-containers",
        "title": "Top endpoints with most_common",
        "prompt": """
Return the `k` most requested paths as `[path, count]` pairs, most frequent first. Ties keep
the order in which paths were first seen (exactly what `Counter.most_common` does).

`top_paths(["/a", "/b", "/b", "/c", "/a"], 2)` → `[["/a", 2], ["/b", 2]]`
""",
        "entry": "top_paths",
        "starter": "def top_paths(paths: list[str], k: int) -> list:\n    pass\n",
        "solution": """from collections import Counter


def top_paths(paths: list[str], k: int) -> list:
    return Counter(paths).most_common(k)
""",
        "tests": [
            {"args": [["/a", "/b", "/b", "/c", "/a"], 2], "expected": [["/a", 2], ["/b", 2]],
             "label": "tie: first seen first"},
            {"args": [[], 3], "expected": [], "label": "no requests"},
            {"args": [["/x", "/y", "/y"], 5], "expected": [["/y", 2], ["/x", 1]], "label": "k larger than distinct"},
            {"args": [["/c", "/b", "/a"], 2], "expected": [["/c", 1], ["/b", 1]], "label": "all tied"},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "c-counter-arithmetic",
        "section": "collections",
        "ref": "8-collections-the-upgraded-containers",
        "title": "Inventory with Counter arithmetic",
        "prompt": """
`stock`, `restock` and `sold` map SKU → quantity. Return the stock after adding the restock and
removing what was sold, dropping SKUs at zero or below. `Counter`'s `+` and `-` do exactly that.

`after_day({"A": 5, "B": 2}, {"B": 1}, {"A": 5, "B": 1})` → `{"B": 2}`
""",
        "entry": "after_day",
        "starter": "def after_day(stock: dict[str, int], restock: dict[str, int], sold: dict[str, int]) -> dict[str, int]:\n"
                   "    pass\n",
        "solution": """from collections import Counter


def after_day(stock: dict[str, int], restock: dict[str, int], sold: dict[str, int]) -> dict[str, int]:
    return dict(Counter(stock) + Counter(restock) - Counter(sold))
""",
        "tests": [
            {"args": [{"A": 5, "B": 2}, {"B": 1}, {"A": 5, "B": 1}], "expected": {"B": 2}, "label": "A sells out"},
            {"args": [{}, {}, {}], "expected": {}},
            {"args": [{"A": 1}, {"C": 4}, {"A": 3}], "expected": {"C": 4}, "label": "oversold is dropped, not negative"},
            {"args": [{"A": 2}, {"A": 3}, {}], "expected": {"A": 5}},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "c-counter-words",
        "section": "collections",
        "ref": "8-collections-the-upgraded-containers",
        "title": "Word counts across lines",
        "prompt": """
Count words across all `lines`, case-insensitively, splitting on whitespace. Return a dict
word → count (build it with a `Counter`).

`word_counts(["the cat", "The dog"])` → `{"the": 2, "cat": 1, "dog": 1}`
""",
        "entry": "word_counts",
        "starter": "def word_counts(lines: list[str]) -> dict[str, int]:\n    pass\n",
        "solution": """from collections import Counter


def word_counts(lines: list[str]) -> dict[str, int]:
    return dict(Counter(w for line in lines for w in line.lower().split()))
""",
        "tests": [
            {"args": [["the cat", "The dog"]], "expected": {"the": 2, "cat": 1, "dog": 1}},
            {"args": [[]], "expected": {}, "label": "no lines"},
            {"args": [["  ", ""]], "expected": {}, "label": "blank lines"},
            {"args": [["a  b\ta", "B"]], "expected": {"a": 2, "b": 2}, "label": "mixed whitespace"},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "c-defaultdict-int",
        "section": "collections",
        "ref": "8-collections-the-upgraded-containers",
        "title": "Spend per customer with defaultdict(int)",
        "prompt": """
Each order is `{"customer": str, "amount": int}` (amount in cents). Return total spend per
customer, using `defaultdict(int)`.

`spend([{"customer": "ada", "amount": 500}, {"customer": "bo", "amount": 200}, {"customer": "ada", "amount": 150}])`
→ `{"ada": 650, "bo": 200}`
""",
        "entry": "spend",
        "starter": "def spend(orders: list[dict]) -> dict[str, int]:\n    pass\n",
        "solution": """from collections import defaultdict


def spend(orders: list[dict]) -> dict[str, int]:
    totals = defaultdict(int)
    for o in orders:
        totals[o["customer"]] += o["amount"]
    return dict(totals)
""",
        "tests": [
            {"args": [[{"customer": "ada", "amount": 500}, {"customer": "bo", "amount": 200},
                       {"customer": "ada", "amount": 150}]], "expected": {"ada": 650, "bo": 200}},
            {"args": [[]], "expected": {}, "label": "no orders"},
            {"args": [[{"customer": "cy", "amount": 300}, {"customer": "cy", "amount": -300}]],
             "expected": {"cy": 0}, "label": "a refund nets to zero (kept)"},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "c-defaultdict-set",
        "section": "collections",
        "ref": "8-collections-the-upgraded-containers",
        "title": "Distinct pages per user with defaultdict(set)",
        "prompt": """
`visits` is a list of `[user, page]` pairs. Return user → **sorted** list of the distinct pages
they visited, collecting with `defaultdict(set)`.

`pages_by_user([["ada", "/home"], ["ada", "/home"], ["ada", "/cart"], ["bo", "/home"]])`
→ `{"ada": ["/cart", "/home"], "bo": ["/home"]}`
""",
        "entry": "pages_by_user",
        "starter": "def pages_by_user(visits: list[list[str]]) -> dict[str, list[str]]:\n    pass\n",
        "solution": """from collections import defaultdict


def pages_by_user(visits: list[list[str]]) -> dict[str, list[str]]:
    pages = defaultdict(set)
    for user, page in visits:
        pages[user].add(page)
    return {user: sorted(p) for user, p in pages.items()}
""",
        "tests": [
            {"args": [[["ada", "/home"], ["ada", "/home"], ["ada", "/cart"], ["bo", "/home"]]],
             "expected": {"ada": ["/cart", "/home"], "bo": ["/home"]}},
            {"args": [[]], "expected": {}, "label": "no visits"},
            {"args": [[["cy", "/x"], ["cy", "/x"], ["cy", "/x"]]], "expected": {"cy": ["/x"]}, "label": "repeat visits"},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "c-nested-defaultdict",
        "section": "collections",
        "ref": "8-collections-the-upgraded-containers",
        "title": "Two-level counts with nested defaultdict",
        "prompt": """
Each event is `{"date": "YYYY-MM-DD", "status": str}`. Return date → status → count as plain
nested dicts. A `defaultdict(Counter)` (or `defaultdict(lambda: defaultdict(int))`) does the
nesting for you.

`daily_status([{"date": "2026-03-01", "status": "ok"}, {"date": "2026-03-01", "status": "ok"}, {"date": "2026-03-02", "status": "fail"}])`
→ `{"2026-03-01": {"ok": 2}, "2026-03-02": {"fail": 1}}`
""",
        "entry": "daily_status",
        "starter": "def daily_status(events: list[dict]) -> dict[str, dict[str, int]]:\n    pass\n",
        "solution": """from collections import Counter, defaultdict


def daily_status(events: list[dict]) -> dict[str, dict[str, int]]:
    by_day = defaultdict(Counter)
    for e in events:
        by_day[e["date"]][e["status"]] += 1
    return {day: dict(counts) for day, counts in by_day.items()}
""",
        "tests": [
            {"args": [[{"date": "2026-03-01", "status": "ok"}, {"date": "2026-03-01", "status": "ok"},
                       {"date": "2026-03-02", "status": "fail"}]],
             "expected": {"2026-03-01": {"ok": 2}, "2026-03-02": {"fail": 1}}},
            {"args": [[]], "expected": {}, "label": "no events"},
            {"args": [[{"date": "2026-01-01", "status": "ok"}, {"date": "2026-01-01", "status": "fail"}]],
             "expected": {"2026-01-01": {"ok": 1, "fail": 1}}, "label": "two statuses on one day"},
        ],
        "target_s": 120,
        "kind": "write",
    },
    {
        "id": "c-deque-window",
        "section": "collections",
        "ref": "8-collections-the-upgraded-containers",
        "title": "Moving average with deque(maxlen=n)",
        "prompt": """
For each reading, return the average of the last `n` readings so far (fewer at the start),
rounded to 2 decimals. A `deque(maxlen=n)` drops the oldest value for you.

`moving_avg([10, 20, 30, 40], 2)` → `[10.0, 15.0, 25.0, 35.0]`
""",
        "entry": "moving_avg",
        "starter": "def moving_avg(readings: list[float], n: int) -> list[float]:\n    pass\n",
        "solution": """from collections import deque


def moving_avg(readings: list[float], n: int) -> list[float]:
    window = deque(maxlen=n)
    averages = []
    for r in readings:
        window.append(r)
        averages.append(round(sum(window) / len(window), 2))
    return averages
""",
        "tests": [
            {"args": [[10, 20, 30, 40], 2], "expected": [10.0, 15.0, 25.0, 35.0]},
            {"args": [[], 3], "expected": [], "label": "no readings"},
            {"args": [[1, 2, 4], 1], "expected": [1.0, 2.0, 4.0], "label": "window of one"},
            {"args": [[1, 2], 5], "expected": [1.0, 1.5], "label": "window never fills"},
            {"args": [[1, 1, 2], 3], "expected": [1.0, 1.0, 1.33], "label": "rounding"},
        ],
        "target_s": 120,
        "kind": "write",
    },
    {
        "id": "c-deque-rotate",
        "section": "collections",
        "ref": "8-collections-the-upgraded-containers",
        "title": "On-call rotation with deque.rotate",
        "prompt": """
`rota` lists engineers, first one on call. After `k` handoffs (each moves the first person to
the back), return the new order. `k` can exceed the team size. Use `deque.rotate`
(negative rotates left).

`after_handoffs(["ada", "bo", "cy"], 1)` → `["bo", "cy", "ada"]`
""",
        "entry": "after_handoffs",
        "starter": "def after_handoffs(rota: list[str], k: int) -> list[str]:\n    pass\n",
        "solution": """from collections import deque


def after_handoffs(rota: list[str], k: int) -> list[str]:
    queue = deque(rota)
    queue.rotate(-k)
    return list(queue)
""",
        "tests": [
            {"args": [["ada", "bo", "cy"], 1], "expected": ["bo", "cy", "ada"]},
            {"args": [["ada", "bo", "cy"], 0], "expected": ["ada", "bo", "cy"], "label": "no handoffs"},
            {"args": [["ada", "bo", "cy"], 4], "expected": ["bo", "cy", "ada"], "label": "k wraps around"},
            {"args": [[], 2], "expected": [], "label": "empty rota"},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "c-ordereddict-lru",
        "section": "collections",
        "ref": "8-collections-the-upgraded-containers",
        "title": "One LRU put with OrderedDict",
        "prompt": """
`items` is a cache as `[key, value]` pairs from least to most recently used. Put `key = value`
(it becomes most recent, whether new or existing), evict the least recent entry if the cache
now exceeds `capacity`, and return the cache in the same pair format. Use `OrderedDict`
with `move_to_end` and `popitem(last=False)`.

`lru_put([["a", 1], ["b", 2]], "a", 9, 2)` → `[["b", 2], ["a", 9]]`
""",
        "entry": "lru_put",
        "starter": "def lru_put(items: list[list], key: str, value: int, capacity: int) -> list:\n    pass\n",
        "solution": """from collections import OrderedDict


def lru_put(items: list[list], key: str, value: int, capacity: int) -> list:
    cache = OrderedDict(items)
    cache[key] = value
    cache.move_to_end(key)
    if len(cache) > capacity:
        cache.popitem(last=False)
    return list(cache.items())
""",
        "tests": [
            {"args": [[["a", 1], ["b", 2]], "a", 9, 2], "expected": [["b", 2], ["a", 9]],
             "label": "existing key moves to the end, no eviction"},
            {"args": [[["a", 1], ["b", 2]], "c", 3, 2], "expected": [["b", 2], ["c", 3]], "label": "evicts the oldest"},
            {"args": [[], "a", 1, 1], "expected": [["a", 1]], "label": "empty cache"},
            {"args": [[["a", 1]], "b", 2, 3], "expected": [["a", 1], ["b", 2]], "label": "room to spare"},
        ],
        "target_s": 120,
        "kind": "write",
    },
    {
        "id": "c-namedtuple-replace",
        "section": "collections",
        "ref": "8-collections-the-upgraded-containers",
        "title": "namedtuple fields and _replace",
        "prompt": """
Define `Order = namedtuple("Order", "id sku qty")`. Build an `Order` from `row`
(`[id, sku, qty]`) and return a copy with `qty` increased by `extra`, using `_replace`
(namedtuples are immutable).

`add_qty([7, "A1", 2], 3)` → `Order(id=7, sku='A1', qty=5)` (graded as `[7, "A1", 5]`)
""",
        "entry": "add_qty",
        "starter": "def add_qty(row: list, extra: int) -> tuple:\n    pass\n",
        "solution": """from collections import namedtuple

Order = namedtuple("Order", "id sku qty")


def add_qty(row: list, extra: int) -> tuple:
    order = Order(*row)
    return order._replace(qty=order.qty + extra)
""",
        "tests": [
            {"args": [[7, "A1", 2], 3], "expected": [7, "A1", 5]},
            {"args": [[1, "B2", 0], 0], "expected": [1, "B2", 0], "label": "nothing added"},
            {"args": [[3, "C3", 5], -5], "expected": [3, "C3", 0], "label": "negative extra"},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "c-chainmap-config",
        "section": "collections",
        "ref": "8-collections-the-upgraded-containers",
        "title": "Layered lookups with ChainMap",
        "prompt": """
Resolve each key in `keys` by looking in `cli`, then `env`, then `defaults` (first hit wins;
`None` if nowhere). Return key → value. `ChainMap` searches the layers without copying them.

`resolve(["port", "host"], {"port": 9000}, {"port": 8080, "host": "db"}, {"port": 80})`
→ `{"port": 9000, "host": "db"}`
""",
        "entry": "resolve",
        "starter": "def resolve(keys: list[str], cli: dict, env: dict, defaults: dict) -> dict:\n    pass\n",
        "solution": """from collections import ChainMap


def resolve(keys: list[str], cli: dict, env: dict, defaults: dict) -> dict:
    config = ChainMap(cli, env, defaults)
    return {k: config.get(k) for k in keys}
""",
        "tests": [
            {"args": [["port", "host"], {"port": 9000}, {"port": 8080, "host": "db"}, {"port": 80}],
             "expected": {"port": 9000, "host": "db"}},
            {"args": [[], {"a": 1}, {}, {}], "expected": {}, "label": "no keys"},
            {"args": [["log"], {}, {}, {"log": "info"}], "expected": {"log": "info"}, "label": "falls through to defaults"},
            {"args": [["tls"], {}, {"port": 1}, {}], "expected": {"tls": None}, "label": "missing everywhere"},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "c-counter-elements",
        "section": "collections",
        "ref": "8-collections-the-upgraded-containers",
        "title": "Pick list with Counter.elements",
        "prompt": """
`order` maps SKU → quantity. Return the warehouse pick list: each SKU repeated quantity times,
sorted. `Counter.elements()` expands counts (and skips zero or negative ones).

`pick_list({"B2": 1, "A1": 2, "C3": 0})` → `["A1", "A1", "B2"]`
""",
        "entry": "pick_list",
        "starter": "def pick_list(order: dict[str, int]) -> list[str]:\n    pass\n",
        "solution": """from collections import Counter


def pick_list(order: dict[str, int]) -> list[str]:
    return sorted(Counter(order).elements())
""",
        "tests": [
            {"args": [{"B2": 1, "A1": 2, "C3": 0}], "expected": ["A1", "A1", "B2"], "label": "zero quantity skipped"},
            {"args": [{}], "expected": [], "label": "empty order"},
            {"args": [{"X": 3}], "expected": ["X", "X", "X"]},
            {"args": [{"Y": -1, "Z": 1}], "expected": ["Z"], "label": "negative quantity skipped"},
        ],
        "target_s": 60,
        "kind": "write",
    },
]
