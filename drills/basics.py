"""Basics drills: built-ins & comprehensions, strings, lists & tuples, sorting."""

_BI = "2-built-in-functions-youll-use-constantly"
_STR = "3-strings"
_LIST = "4-lists"

DRILLS = [
    # ------------------------------------------------------------ Built-ins & comprehensions
    {
        "id": "b-any-all",
        "section": "Built-ins & comprehensions",
        "ref": _BI,
        "title": "Any admin? All active?",
        "prompt": """
Return `[has_admin, all_active]`: whether **any** user has `"role" == "admin"`, and whether
**all** users have `"active"` true. Use `any` / `all` with generators.

`audit([{"role": "admin", "active": True}, {"role": "dev", "active": False}])` → `[True, False]`
""",
        "entry": "audit",
        "starter": "def audit(users: list[dict]) -> list[bool]:\n    pass\n",
        "solution": """def audit(users: list[dict]) -> list[bool]:
    return [any(u["role"] == "admin" for u in users), all(u["active"] for u in users)]
""",
        "tests": [
            {"args": [[{"role": "admin", "active": True}, {"role": "dev", "active": False}]],
             "expected": [True, False]},
            {"args": [[{"role": "dev", "active": True}, {"role": "ops", "active": True}]], "expected": [False, True]},
            {"args": [[]], "expected": [False, True], "label": "empty: any() is False, all() is True"},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "b-sum-generator",
        "section": "Built-ins & comprehensions",
        "ref": _BI,
        "title": "Revenue of paid orders",
        "prompt": """
Return the total in cents of `qty * unit_cents` over orders whose `"status"` is `"paid"`.
Use `sum` over a generator expression.

`revenue([{"status": "paid", "qty": 2, "unit_cents": 500}, {"status": "refunded", "qty": 1, "unit_cents": 900}])` → `1000`
""",
        "entry": "revenue",
        "starter": "def revenue(orders: list[dict]) -> int:\n    pass\n",
        "solution": """def revenue(orders: list[dict]) -> int:
    return sum(o["qty"] * o["unit_cents"] for o in orders if o["status"] == "paid")
""",
        "tests": [
            {"args": [[{"status": "paid", "qty": 2, "unit_cents": 500},
                       {"status": "refunded", "qty": 1, "unit_cents": 900}]], "expected": 1000},
            {"args": [[{"status": "paid", "qty": 1, "unit_cents": 199},
                       {"status": "paid", "qty": 3, "unit_cents": 250}]], "expected": 949},
            {"args": [[]], "expected": 0, "label": "no orders"},
            {"args": [[{"status": "pending", "qty": 5, "unit_cents": 100}]], "expected": 0, "label": "nothing paid"},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "b-max-key-default",
        "section": "Built-ins & comprehensions",
        "ref": _BI,
        "title": "Most recent login",
        "prompt": """
Return the `"name"` of the user with the latest `"last_login"` (ISO timestamp strings), or
`None` if there are no users. On a tie, the first such user wins. Use `max` with `key=` and
`default=`.

`latest_login([{"name": "Ada", "last_login": "2026-05-01T09:00"}, {"name": "Bo", "last_login": "2026-05-03T08:00"}])` → `"Bo"`
""",
        "entry": "latest_login",
        "starter": "def latest_login(users: list[dict]) -> str | None:\n    pass\n",
        "solution": """def latest_login(users: list[dict]) -> str | None:
    latest = max(users, key=lambda u: u["last_login"], default=None)
    return None if latest is None else latest["name"]
""",
        "tests": [
            {"args": [[{"name": "Ada", "last_login": "2026-05-01T09:00"},
                       {"name": "Bo", "last_login": "2026-05-03T08:00"}]], "expected": "Bo"},
            {"args": [[]], "expected": None, "label": "no users"},
            {"args": [[{"name": "Ada", "last_login": "2026-05-03T08:00"},
                       {"name": "Bo", "last_login": "2026-05-03T08:00"}]], "expected": "Ada",
             "label": "tie: max keeps the first"},
            {"args": [[{"name": "Cy", "last_login": "2025-12-31T23:59"}]], "expected": "Cy"},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "b-zip-strict",
        "section": "Built-ins & comprehensions",
        "ref": _BI,
        "title": "CSV rows to dicts, no silent truncation",
        "prompt": """
Turn each row into a dict keyed by `header`. If **any** row has a different number of fields
than the header, return `None` instead. Use `zip(..., strict=True)` and catch its `ValueError`.

`to_records(["id", "name"], [["1", "Ada"], ["2", "Bo"]])` → `[{"id": "1", "name": "Ada"}, {"id": "2", "name": "Bo"}]`
""",
        "entry": "to_records",
        "starter": "def to_records(header: list[str], rows: list[list[str]]) -> list[dict] | None:\n    pass\n",
        "solution": """def to_records(header: list[str], rows: list[list[str]]) -> list[dict] | None:
    try:
        return [dict(zip(header, row, strict=True)) for row in rows]
    except ValueError:
        return None
""",
        "tests": [
            {"args": [["id", "name"], [["1", "Ada"], ["2", "Bo"]]],
             "expected": [{"id": "1", "name": "Ada"}, {"id": "2", "name": "Bo"}]},
            {"args": [["id", "name"], [["1", "Ada"], ["2"]]], "expected": None, "label": "a short row"},
            {"args": [["id", "name"], [["1", "Ada", "extra"]]], "expected": None, "label": "a long row"},
            {"args": [["id"], []], "expected": [], "label": "no rows"},
        ],
        "target_s": 120,
        "kind": "write",
    },
    {
        "id": "b-enumerate-start",
        "section": "Built-ins & comprehensions",
        "ref": _BI,
        "title": "Line numbers of errors",
        "prompt": """
Return the **1-based** line numbers of the lines that contain `"ERROR"`. Use
`enumerate(..., start=1)`.

`error_lines(["INFO up", "ERROR disk", "INFO ok", "ERROR net"])` → `[2, 4]`
""",
        "entry": "error_lines",
        "starter": "def error_lines(lines: list[str]) -> list[int]:\n    pass\n",
        "solution": """def error_lines(lines: list[str]) -> list[int]:
    return [n for n, line in enumerate(lines, start=1) if "ERROR" in line]
""",
        "tests": [
            {"args": [["INFO up", "ERROR disk", "INFO ok", "ERROR net"]], "expected": [2, 4]},
            {"args": [["ERROR first"]], "expected": [1], "label": "numbering starts at 1"},
            {"args": [[]], "expected": []},
            {"args": [["INFO a", "WARN b"]], "expected": []},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "b-dict-set-comprehension",
        "section": "Built-ins & comprehensions",
        "ref": _BI,
        "title": "Distinct skills per team",
        "prompt": """
`teams` maps a team name to a list of skills (mixed case, with repeats). Return a dict of team →
**sorted list of distinct lowercase skills**, in one dict comprehension with a set comprehension
inside.

`skills_by_team({"core": ["Python", "SQL", "python"]})` → `{"core": ["python", "sql"]}`
""",
        "entry": "skills_by_team",
        "starter": "def skills_by_team(teams: dict[str, list[str]]) -> dict[str, list[str]]:\n    pass\n",
        "solution": """def skills_by_team(teams: dict[str, list[str]]) -> dict[str, list[str]]:
    return {team: sorted({s.lower() for s in skills}) for team, skills in teams.items()}
""",
        "tests": [
            {"args": [{"core": ["Python", "SQL", "python"]}], "expected": {"core": ["python", "sql"]}},
            {"args": [{"web": ["JS", "css", "CSS", "Html"], "ops": ["k8s"]}],
             "expected": {"web": ["css", "html", "js"], "ops": ["k8s"]}},
            {"args": [{"new": []}], "expected": {"new": []}, "label": "a team with no skills"},
            {"args": [{}], "expected": {}},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "b-flatten",
        "section": "Built-ins & comprehensions",
        "ref": _BI,
        "title": "All SKUs across orders",
        "prompt": """
Each order has an `"items"` list of `{"sku": ...}` dicts. Return every SKU, in order, as one
flat list using a nested comprehension (two `for` clauses).

`all_skus([{"items": [{"sku": "A1"}, {"sku": "B2"}]}, {"items": [{"sku": "A1"}]}])` → `["A1", "B2", "A1"]`
""",
        "entry": "all_skus",
        "starter": "def all_skus(orders: list[dict]) -> list[str]:\n    pass\n",
        "solution": """def all_skus(orders: list[dict]) -> list[str]:
    return [item["sku"] for order in orders for item in order["items"]]
""",
        "tests": [
            {"args": [[{"items": [{"sku": "A1"}, {"sku": "B2"}]}, {"items": [{"sku": "A1"}]}]],
             "expected": ["A1", "B2", "A1"], "label": "duplicates kept"},
            {"args": [[{"items": []}, {"items": [{"sku": "C3"}]}]], "expected": ["C3"], "label": "an empty order"},
            {"args": [[]], "expected": []},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "b-comprehension-not-map-filter",
        "section": "Built-ins & comprehensions",
        "ref": _BI,
        "title": "Parse amounts, skip blanks",
        "prompt": """
`raw` holds amounts read from a form: digit strings, possibly padded with spaces, and some
blank (`""` or only spaces). Return the non-blank ones as ints. Write one list comprehension
rather than `list(map(int, filter(...)))`.

`parse_amounts([" 12", "", "7 ", "   "])` → `[12, 7]`
""",
        "entry": "parse_amounts",
        "starter": "def parse_amounts(raw: list[str]) -> list[int]:\n    pass\n",
        "solution": """def parse_amounts(raw: list[str]) -> list[int]:
    return [int(a) for a in raw if a.strip()]
""",
        "tests": [
            {"args": [[" 12", "", "7 ", "   "]], "expected": [12, 7]},
            {"args": [["0", "100"]], "expected": [0, 100], "label": "zero is kept"},
            {"args": [["", " "]], "expected": [], "label": "all blank"},
            {"args": [[]], "expected": []},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "b-divmod",
        "section": "Built-ins & comprehensions",
        "ref": _BI,
        "title": "Seconds to H:MM:SS",
        "prompt": """
Format a duration in whole seconds as `"H:MM:SS"` (hours not padded and may exceed 23; minutes
and seconds two digits). Use `divmod`.

`hms(3725)` → `"1:02:05"`
""",
        "entry": "hms",
        "starter": "def hms(seconds: int) -> str:\n    pass\n",
        "solution": """def hms(seconds: int) -> str:
    minutes, secs = divmod(seconds, 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours}:{minutes:02}:{secs:02}"
""",
        "tests": [
            {"args": [3725], "expected": "1:02:05"},
            {"args": [0], "expected": "0:00:00"},
            {"args": [59], "expected": "0:00:59"},
            {"args": [90000], "expected": "25:00:00", "label": "more than a day"},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "b-round-vs-int",
        "section": "Built-ins & comprehensions",
        "ref": _BI,
        "title": "Dollars to cents without losing a cent",
        "prompt": """
Convert float dollar amounts to integer cents. `int()` truncates (`int(0.29 * 100)` is `28`);
use `round()` instead.

`to_cents([0.29, 19.99])` → `[29, 1999]`
""",
        "entry": "to_cents",
        "starter": "def to_cents(amounts: list[float]) -> list[int]:\n    pass\n",
        "solution": """def to_cents(amounts: list[float]) -> list[int]:
    return [round(a * 100) for a in amounts]
""",
        "tests": [
            {"args": [[0.29, 19.99]], "expected": [29, 1999], "label": "0.29 * 100 is 28.999999999999996"},
            {"args": [[1.15, 2.0]], "expected": [115, 200]},
            {"args": [[-0.5, 0.0]], "expected": [-50, 0], "label": "negative and zero"},
            {"args": [[]], "expected": []},
        ],
        "target_s": 60,
        "kind": "write",
    },
    # ---------------------------------------------------------------------------- Strings
    {
        "id": "b-split-strip-join",
        "section": "Strings",
        "ref": _STR,
        "title": "Normalise a CSV line",
        "prompt": """
Split `line` on commas, strip whitespace around each field, and join the fields back with
`"|"`. Empty fields stay (as empty strings).

`normalize_line(" ada , 42,admin ")` → `"ada|42|admin"`
""",
        "entry": "normalize_line",
        "starter": "def normalize_line(line: str) -> str:\n    pass\n",
        "solution": """def normalize_line(line: str) -> str:
    return "|".join(field.strip() for field in line.split(","))
""",
        "tests": [
            {"args": [" ada , 42,admin "], "expected": "ada|42|admin"},
            {"args": ["a,,b"], "expected": "a||b", "label": "an empty field is kept"},
            {"args": ["solo"], "expected": "solo"},
            {"args": [""], "expected": ""},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "b-partition",
        "section": "Strings",
        "ref": _STR,
        "title": "Parse a key=value setting",
        "prompt": """
Split a config line at the **first** `"="` and return `[key, value]`, both stripped. The value
may itself contain `"="`. A line with no `"="` gives `[line stripped, ""]`. Use `str.partition`.

`parse_setting("timeout = 30")` → `["timeout", "30"]`
""",
        "entry": "parse_setting",
        "starter": "def parse_setting(line: str) -> list[str]:\n    pass\n",
        "solution": """def parse_setting(line: str) -> list[str]:
    key, _, value = line.partition("=")
    return [key.strip(), value.strip()]
""",
        "tests": [
            {"args": ["timeout = 30"], "expected": ["timeout", "30"]},
            {"args": ["db_url=postgres://h/db?ssl=true"], "expected": ["db_url", "postgres://h/db?ssl=true"],
             "label": "'=' inside the value"},
            {"args": [" debug "], "expected": ["debug", ""], "label": "no '='"},
            {"args": ["name ="], "expected": ["name", ""]},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "b-fstring-format",
        "section": "Strings",
        "ref": _STR,
        "title": "Format a report row",
        "prompt": """
Return one report row: `name` left-aligned in 10 characters, `"|"`, `qty` right-aligned in 5,
`"|"`, then `price` right-aligned in 12 with thousands separators and 2 decimals. Don't
truncate long names.

`report_row("Widget", 3, 1234.5)` → `"Widget    |    3|    1,234.50"`
""",
        "entry": "report_row",
        "starter": "def report_row(name: str, qty: int, price: float) -> str:\n    pass\n",
        "solution": """def report_row(name: str, qty: int, price: float) -> str:
    return f"{name:<10}|{qty:>5}|{price:>12,.2f}"
""",
        "tests": [
            {"args": ["Widget", 3, 1234.5], "expected": "Widget    |    3|    1,234.50"},
            {"args": ["Gear", 12000, 1234567.891], "expected": "Gear      |12000|1,234,567.89"},
            {"args": ["Extra-long-name", 1, 0.5], "expected": "Extra-long-name|    1|        0.50",
             "label": "a long name overflows the width"},
        ],
        "target_s": 120,
        "kind": "write",
    },
    {
        "id": "b-reverse-slice",
        "section": "Strings",
        "ref": _STR,
        "title": "Reverse-domain notation",
        "prompt": """
Turn a hostname into reverse-domain notation (like a Java package): reverse the order of the
dot-separated labels. Use a `[::-1]` slice.

`reverse_domain("api.example.com")` → `"com.example.api"`
""",
        "entry": "reverse_domain",
        "starter": "def reverse_domain(host: str) -> str:\n    pass\n",
        "solution": """def reverse_domain(host: str) -> str:
    return ".".join(host.split(".")[::-1])
""",
        "tests": [
            {"args": ["api.example.com"], "expected": "com.example.api"},
            {"args": ["a.b.c.d"], "expected": "d.c.b.a"},
            {"args": ["localhost"], "expected": "localhost", "label": "a single label"},
            {"args": ["mail.co.uk"], "expected": "uk.co.mail", "label": "labels, not characters"},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "b-startswith-tuple",
        "section": "Strings",
        "ref": _STR,
        "title": "Keep errors and warnings",
        "prompt": """
Return the log lines that **start with** `"ERROR"` or `"WARN"`, in order. Pass a tuple to
`str.startswith` instead of chaining `or`.

`problems(["INFO up", "WARN slow", "ERROR down"])` → `["WARN slow", "ERROR down"]`
""",
        "entry": "problems",
        "starter": "def problems(lines: list[str]) -> list[str]:\n    pass\n",
        "solution": """def problems(lines: list[str]) -> list[str]:
    return [line for line in lines if line.startswith(("ERROR", "WARN"))]
""",
        "tests": [
            {"args": [["INFO up", "WARN slow", "ERROR down"]], "expected": ["WARN slow", "ERROR down"]},
            {"args": [["INFO saw ERROR later", "WARNING disk"]], "expected": ["WARNING disk"],
             "label": "only the start counts"},
            {"args": [["error lowercase"]], "expected": [], "label": "case-sensitive"},
            {"args": [[]], "expected": []},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "b-casefold",
        "section": "Strings",
        "ref": _STR,
        "title": "Same username, any case",
        "prompt": """
Return whether two usernames are the same ignoring surrounding whitespace and case. Use
`casefold()`, which also handles cases `lower()` misses (`"Straße"` vs `"STRASSE"`).

`same_user(" Ada ", "ADA")` → `True`
""",
        "entry": "same_user",
        "starter": "def same_user(a: str, b: str) -> bool:\n    pass\n",
        "solution": """def same_user(a: str, b: str) -> bool:
    return a.strip().casefold() == b.strip().casefold()
""",
        "tests": [
            {"args": [" Ada ", "ADA"], "expected": True},
            {"args": ["Straße", "STRASSE"], "expected": True, "label": "ß casefolds to ss"},
            {"args": ["ada", "adam"], "expected": False},
            {"args": ["", "  "], "expected": True, "label": "both blank"},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "b-count",
        "section": "Strings",
        "ref": _STR,
        "title": "Count errors in a log blob",
        "prompt": """
Return how many times the exact substring `"ERROR"` appears in `log` (case-sensitive). Use
`str.count`.

`error_count("ERROR a\\nINFO b\\nERROR c")` → `2`
""",
        "entry": "error_count",
        "starter": "def error_count(log: str) -> int:\n    pass\n",
        "solution": """def error_count(log: str) -> int:
    return log.count("ERROR")
""",
        "tests": [
            {"args": ["ERROR a\nINFO b\nERROR c"], "expected": 2},
            {"args": ["ERRORERROR"], "expected": 2, "label": "back to back"},
            {"args": ["error Error"], "expected": 0, "label": "case-sensitive"},
            {"args": [""], "expected": 0},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "b-replace",
        "section": "Strings",
        "ref": _STR,
        "title": "Windows path to POSIX",
        "prompt": r"""
Convert a Windows path to forward slashes by replacing every backslash with `"/"`.

`to_posix("C:\\Users\\ada\\notes.txt")` → `"C:/Users/ada/notes.txt"`
""",
        "entry": "to_posix",
        "starter": "def to_posix(path: str) -> str:\n    pass\n",
        "solution": r"""def to_posix(path: str) -> str:
    return path.replace("\\", "/")
""",
        "tests": [
            {"args": ["C:\\Users\\ada\\notes.txt"], "expected": "C:/Users/ada/notes.txt"},
            {"args": ["\\\\server\\share"], "expected": "//server/share", "label": "a UNC path"},
            {"args": ["already/posix"], "expected": "already/posix", "label": "nothing to replace"},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "b-zfill",
        "section": "Strings",
        "ref": _STR,
        "title": "Restore leading zeros on ZIP codes",
        "prompt": """
A spreadsheet dropped the leading zeros from US ZIP codes. Left-pad each with zeros to 5
characters; longer values stay as they are. Use `str.zfill` (or `rjust(5, "0")`).

`fix_zips(["501", "2134", "90210"])` → `["00501", "02134", "90210"]`
""",
        "entry": "fix_zips",
        "starter": "def fix_zips(zips: list[str]) -> list[str]:\n    pass\n",
        "solution": """def fix_zips(zips: list[str]) -> list[str]:
    return [z.zfill(5) for z in zips]
""",
        "tests": [
            {"args": [["501", "2134", "90210"]], "expected": ["00501", "02134", "90210"]},
            {"args": [["123456"]], "expected": ["123456"], "label": "longer values are not truncated"},
            {"args": [["7"]], "expected": ["00007"]},
            {"args": [[]], "expected": []},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "b-splitlines",
        "section": "Strings",
        "ref": _STR,
        "title": "Non-blank lines of pasted text",
        "prompt": """
Return the non-blank lines of `text`, each stripped. The text may use `\\n` or `\\r\\n` line
endings and may end with a newline. Use `splitlines()`.

`clean_lines("a\\r\\n\\r\\n  b  \\n")` → `["a", "b"]`
""",
        "entry": "clean_lines",
        "starter": "def clean_lines(text: str) -> list[str]:\n    pass\n",
        "solution": """def clean_lines(text: str) -> list[str]:
    return [line.strip() for line in text.splitlines() if line.strip()]
""",
        "tests": [
            {"args": ["a\r\n\r\n  b  \n"], "expected": ["a", "b"], "label": "Windows line endings"},
            {"args": ["one\ntwo\nthree"], "expected": ["one", "two", "three"]},
            {"args": ["   \n\t\n"], "expected": [], "label": "only whitespace"},
            {"args": [""], "expected": []},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "b-removeprefix",
        "section": "Strings",
        "ref": _STR,
        "title": "Table name from an export file",
        "prompt": """
Export files are named like `"export_users.csv"`. Return the table name: drop a leading
`"export_"` and a trailing `".csv"` if present. Use `removeprefix` / `removesuffix`;
`lstrip`/`rstrip` remove *character sets*, not substrings.

`table_name("export_users.csv")` → `"users"`
""",
        "entry": "table_name",
        "starter": "def table_name(filename: str) -> str:\n    pass\n",
        "solution": """def table_name(filename: str) -> str:
    return filename.removeprefix("export_").removesuffix(".csv")
""",
        "tests": [
            {"args": ["export_users.csv"], "expected": "users"},
            {"args": ["export_states.csv"], "expected": "states", "label": "rstrip('.csv') would also eat the s"},
            {"args": ["orders.csv"], "expected": "orders", "label": "no prefix"},
            {"args": ["export_log.json"], "expected": "log.json", "label": "no suffix"},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "b-utf8-bytes",
        "section": "Strings",
        "ref": _STR,
        "title": "Fits in a byte-limited column",
        "prompt": """
A database column holds at most `max_bytes` bytes of UTF-8. Return whether `value` fits.
`len(value)` counts characters, not bytes: encode first.

`fits("café", 4)` → `False` (`é` takes 2 bytes)
""",
        "entry": "fits",
        "starter": "def fits(value: str, max_bytes: int) -> bool:\n    pass\n",
        "solution": """def fits(value: str, max_bytes: int) -> bool:
    return len(value.encode("utf-8")) <= max_bytes
""",
        "tests": [
            {"args": ["café", 4], "expected": False, "label": "4 characters, 5 bytes"},
            {"args": ["cafe", 4], "expected": True},
            {"args": ["日本", 6], "expected": True, "label": "3 bytes per character"},
            {"args": ["", 0], "expected": True},
        ],
        "target_s": 60,
        "kind": "write",
    },
    # ---------------------------------------------------------------------- Lists & tuples
    {
        "id": "b-star-unpack",
        "section": "Lists & tuples",
        "ref": _LIST,
        "title": "Level and message from a log line",
        "prompt": """
A log line is `date time LEVEL message words...` separated by single spaces. Return
`[level, message]` where the message is the remaining words joined by spaces (possibly `""`).
Use starred unpacking.

`parse_log("2026-01-02 12:00:01 ERROR disk full")` → `["ERROR", "disk full"]`
""",
        "entry": "parse_log",
        "starter": "def parse_log(line: str) -> list[str]:\n    pass\n",
        "solution": """def parse_log(line: str) -> list[str]:
    _date, _time, level, *words = line.split()
    return [level, " ".join(words)]
""",
        "tests": [
            {"args": ["2026-01-02 12:00:01 ERROR disk full"], "expected": ["ERROR", "disk full"]},
            {"args": ["2026-01-02 12:00:02 INFO started"], "expected": ["INFO", "started"]},
            {"args": ["2026-01-02 12:00:03 WARN"], "expected": ["WARN", ""], "label": "no message"},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "b-sliding-window",
        "section": "Lists & tuples",
        "ref": _LIST,
        "title": "Rolling k-day sales totals",
        "prompt": """
Return the sum of every run of `k` consecutive days in `sales` (a sliding window of slices).
If there are fewer than `k` days, return `[]`.

`rolling_sums([3, 1, 4, 1, 5], 3)` → `[8, 6, 10]`
""",
        "entry": "rolling_sums",
        "starter": "def rolling_sums(sales: list[int], k: int) -> list[int]:\n    pass\n",
        "solution": """def rolling_sums(sales: list[int], k: int) -> list[int]:
    return [sum(sales[i:i + k]) for i in range(len(sales) - k + 1)]
""",
        "tests": [
            {"args": [[3, 1, 4, 1, 5], 3], "expected": [8, 6, 10]},
            {"args": [[2, 7], 1], "expected": [2, 7], "label": "window of one"},
            {"args": [[1, 2, 3], 3], "expected": [6], "label": "window is the whole list"},
            {"args": [[1, 2], 3], "expected": [], "label": "fewer days than k"},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "b-chunks",
        "section": "Lists & tuples",
        "ref": _LIST,
        "title": "Batch ids for an API call",
        "prompt": """
An API accepts at most `n` ids per request. Split `ids` into consecutive batches of size `n`;
the last batch may be shorter. Use slicing with a `range` step.

`batches([1, 2, 3, 4, 5], 2)` → `[[1, 2], [3, 4], [5]]`
""",
        "entry": "batches",
        "starter": "def batches(ids: list[int], n: int) -> list[list[int]]:\n    pass\n",
        "solution": """def batches(ids: list[int], n: int) -> list[list[int]]:
    return [ids[i:i + n] for i in range(0, len(ids), n)]
""",
        "tests": [
            {"args": [[1, 2, 3, 4, 5], 2], "expected": [[1, 2], [3, 4], [5]]},
            {"args": [[1, 2, 3, 4], 2], "expected": [[1, 2], [3, 4]], "label": "divides evenly"},
            {"args": [[1, 2], 5], "expected": [[1, 2]], "label": "n larger than the list"},
            {"args": [[], 3], "expected": []},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "b-grid-no-alias",
        "section": "Lists & tuples",
        "ref": _LIST,
        "title": "Seat map without aliased rows",
        "prompt": """
Build a `rows` × `cols` grid of `0`s, then set each `[r, c]` in `taken` to `1`. Each row must
be its own list: `[[0] * cols] * rows` repeats **one** row object.

`seat_map(2, 3, [[0, 1]])` → `[[0, 1, 0], [0, 0, 0]]`
""",
        "entry": "seat_map",
        "starter": "def seat_map(rows: int, cols: int, taken: list[list[int]]) -> list[list[int]]:\n    pass\n",
        "solution": """def seat_map(rows: int, cols: int, taken: list[list[int]]) -> list[list[int]]:
    grid = [[0] * cols for _ in range(rows)]
    for r, c in taken:
        grid[r][c] = 1
    return grid
""",
        "tests": [
            {"args": [2, 3, [[0, 1]]], "expected": [[0, 1, 0], [0, 0, 0]], "label": "other rows unchanged"},
            {"args": [3, 2, [[2, 0], [0, 1]]], "expected": [[0, 1], [0, 0], [1, 0]]},
            {"args": [1, 1, []], "expected": [[0]]},
        ],
        "target_s": 120,
        "kind": "write",
    },
    {
        "id": "b-dedupe-ordered",
        "section": "Lists & tuples",
        "ref": _LIST,
        "title": "Unique emails, first-seen order",
        "prompt": """
Remove duplicate emails, keeping the first occurrence of each in its original position.
`set()` loses the order; `dict.fromkeys` keeps it.

`unique_emails(["b@x.io", "a@x.io", "b@x.io"])` → `["b@x.io", "a@x.io"]`
""",
        "entry": "unique_emails",
        "starter": "def unique_emails(emails: list[str]) -> list[str]:\n    pass\n",
        "solution": """def unique_emails(emails: list[str]) -> list[str]:
    return list(dict.fromkeys(emails))
""",
        "tests": [
            {"args": [["b@x.io", "a@x.io", "b@x.io"]], "expected": ["b@x.io", "a@x.io"]},
            {"args": [["c@x.io", "b@x.io", "a@x.io"]], "expected": ["c@x.io", "b@x.io", "a@x.io"],
             "label": "no duplicates: order untouched"},
            {"args": [["a@x.io", "a@x.io", "a@x.io"]], "expected": ["a@x.io"]},
            {"args": [[]], "expected": []},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "b-rotate",
        "section": "Lists & tuples",
        "ref": _LIST,
        "title": "On-call rotation after k shifts",
        "prompt": """
`team` is the on-call order. After `shifts` handovers, the person who was first moves to the
back each time. Return the new order (rotate left by `shifts`, which may exceed the team size).
An empty team stays empty.

`rotation(["ada", "bo", "cy", "di"], 1)` → `["bo", "cy", "di", "ada"]`
""",
        "entry": "rotation",
        "starter": "def rotation(team: list[str], shifts: int) -> list[str]:\n    pass\n",
        "solution": """def rotation(team: list[str], shifts: int) -> list[str]:
    if not team:
        return []
    k = shifts % len(team)
    return team[k:] + team[:k]
""",
        "tests": [
            {"args": [["ada", "bo", "cy", "di"], 1], "expected": ["bo", "cy", "di", "ada"]},
            {"args": [["ada", "bo", "cy"], 5], "expected": ["cy", "ada", "bo"], "label": "more shifts than people"},
            {"args": [["ada", "bo"], 0], "expected": ["ada", "bo"]},
            {"args": [[], 3], "expected": [], "label": "empty team (no division by zero)"},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "b-insert-pop",
        "section": "Lists & tuples",
        "ref": _LIST,
        "title": "Move a playlist track",
        "prompt": """
Move the track at index `src` so it ends up at index `dst` in the resulting list; the others
keep their relative order. Use `pop` and `insert`.

`move(["a", "b", "c", "d"], 3, 0)` → `["d", "a", "b", "c"]`
""",
        "entry": "move",
        "starter": "def move(tracks: list[str], src: int, dst: int) -> list[str]:\n    pass\n",
        "solution": """def move(tracks: list[str], src: int, dst: int) -> list[str]:
    tracks.insert(dst, tracks.pop(src))
    return tracks
""",
        "tests": [
            {"args": [["a", "b", "c", "d"], 3, 0], "expected": ["d", "a", "b", "c"]},
            {"args": [["a", "b", "c", "d"], 0, 2], "expected": ["b", "c", "a", "d"], "label": "moving forward"},
            {"args": [["a", "b"], 1, 1], "expected": ["a", "b"], "label": "same position"},
            {"args": [["a", "b", "c"], 0, 2], "expected": ["b", "c", "a"], "label": "to the end"},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "b-unpack-in-loop",
        "section": "Lists & tuples",
        "ref": _LIST,
        "title": "Emails of active users from rows",
        "prompt": """
Each row is `[id, name, email, active]`. Return the emails of active users, in order. Unpack
each row in the `for` clause (use `_` for fields you ignore) instead of indexing `row[2]`.

`active_emails([[1, "Ada", "ada@x.io", True], [2, "Bo", "bo@x.io", False]])` → `["ada@x.io"]`
""",
        "entry": "active_emails",
        "starter": "def active_emails(rows: list[list]) -> list[str]:\n    pass\n",
        "solution": """def active_emails(rows: list[list]) -> list[str]:
    return [email for _, _, email, active in rows if active]
""",
        "tests": [
            {"args": [[[1, "Ada", "ada@x.io", True], [2, "Bo", "bo@x.io", False]]], "expected": ["ada@x.io"]},
            {"args": [[[3, "Cy", "cy@x.io", True], [1, "Ada", "ada@x.io", True]]],
             "expected": ["cy@x.io", "ada@x.io"], "label": "input order kept"},
            {"args": [[[2, "Bo", "bo@x.io", False]]], "expected": []},
            {"args": [[]], "expected": []},
        ],
        "target_s": 60,
        "kind": "write",
    },
    # ----------------------------------------------------------------------------- Sorting
    {
        "id": "b-sort-by-key",
        "section": "Sorting",
        "ref": _LIST,
        "title": "Cheapest products first",
        "prompt": """
Return the product names ordered by `"price"` ascending. Equal prices keep their input order.

`cheapest_first([{"name": "pen", "price": 3}, {"name": "cup", "price": 1}])` → `["cup", "pen"]`
""",
        "entry": "cheapest_first",
        "starter": "def cheapest_first(products: list[dict]) -> list[str]:\n    pass\n",
        "solution": """def cheapest_first(products: list[dict]) -> list[str]:
    return [p["name"] for p in sorted(products, key=lambda p: p["price"])]
""",
        "tests": [
            {"args": [[{"name": "pen", "price": 3}, {"name": "cup", "price": 1}]], "expected": ["cup", "pen"]},
            {"args": [[{"name": "b", "price": 2}, {"name": "a", "price": 2}, {"name": "c", "price": 1}]],
             "expected": ["c", "b", "a"], "label": "ties keep input order, not alphabetical"},
            {"args": [[]], "expected": []},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "b-sort-reverse",
        "section": "Sorting",
        "ref": _LIST,
        "title": "Newest events first",
        "prompt": """
Return the event ids ordered by `"ts"` (ISO timestamp strings) **newest first**, using
`reverse=True`. Events with the same timestamp keep their input order.

`newest_first([{"id": 1, "ts": "2026-01-01T10:00"}, {"id": 2, "ts": "2026-01-02T09:00"}])` → `[2, 1]`
""",
        "entry": "newest_first",
        "starter": "def newest_first(events: list[dict]) -> list[int]:\n    pass\n",
        "solution": """def newest_first(events: list[dict]) -> list[int]:
    return [e["id"] for e in sorted(events, key=lambda e: e["ts"], reverse=True)]
""",
        "tests": [
            {"args": [[{"id": 1, "ts": "2026-01-01T10:00"}, {"id": 2, "ts": "2026-01-02T09:00"}]], "expected": [2, 1]},
            {"args": [[{"id": 1, "ts": "2026-01-01T10:00"}, {"id": 2, "ts": "2026-01-01T10:00"},
                       {"id": 3, "ts": "2026-01-03T00:00"}]], "expected": [3, 1, 2],
             "label": "reverse=True stays stable (not the same as reversing)"},
            {"args": [[]], "expected": []},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "b-sort-mixed-directions",
        "section": "Sorting",
        "ref": _LIST,
        "title": "Leaderboard: score down, name up",
        "prompt": """
Return the player names ordered by `"score"` **descending**, then by `"name"` ascending, with
one tuple key (negate the number).

`leaderboard([{"name": "bo", "score": 7}, {"name": "ada", "score": 7}, {"name": "cy", "score": 9}])` → `["cy", "ada", "bo"]`
""",
        "entry": "leaderboard",
        "starter": "def leaderboard(players: list[dict]) -> list[str]:\n    pass\n",
        "solution": """def leaderboard(players: list[dict]) -> list[str]:
    ranked = sorted(players, key=lambda p: (-p["score"], p["name"]))
    return [p["name"] for p in ranked]
""",
        "tests": [
            {"args": [[{"name": "bo", "score": 7}, {"name": "ada", "score": 7}, {"name": "cy", "score": 9}]],
             "expected": ["cy", "ada", "bo"]},
            {"args": [[{"name": "a", "score": 1}, {"name": "b", "score": 2}, {"name": "c", "score": 3}]],
             "expected": ["c", "b", "a"]},
            {"args": [[{"name": "zed", "score": 0}, {"name": "amy", "score": 0}]], "expected": ["amy", "zed"],
             "label": "all tied: by name"},
            {"args": [[]], "expected": []},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "b-sort-dict-by-value",
        "section": "Sorting",
        "ref": _LIST,
        "title": "Word counts, most frequent first",
        "prompt": """
`counts` maps word → count. Return `[word, count]` pairs ordered by count descending, then word
ascending. Sort `counts.items()`.

`by_frequency({"b": 2, "a": 2, "c": 5})` → `[["c", 5], ["a", 2], ["b", 2]]`
""",
        "entry": "by_frequency",
        "starter": "def by_frequency(counts: dict[str, int]) -> list[list]:\n    pass\n",
        "solution": """def by_frequency(counts: dict[str, int]) -> list[list]:
    return sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
""",
        "tests": [
            {"args": [{"b": 2, "a": 2, "c": 5}], "expected": [["c", 5], ["a", 2], ["b", 2]],
             "label": "ties by word"},
            {"args": [{"x": 1}], "expected": [["x", 1]]},
            {"args": [{"low": 1, "high": 10, "mid": 5}], "expected": [["high", 10], ["mid", 5], ["low", 1]]},
            {"args": [{}], "expected": []},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "b-sort-stable-two-pass",
        "section": "Sorting",
        "ref": _LIST,
        "title": "Two-pass sort on string keys",
        "prompt": """
Order tickets by `"date"` ascending, then by `"owner"` **descending** (both strings, so you
can't negate). Sort by the secondary key first, then by the primary key: the second sort is
stable, so it keeps the first sort's order within equal dates. Return the ids.

`ticket_order([{"id": 1, "date": "2026-02-01", "owner": "ada"}, {"id": 2, "date": "2026-02-01", "owner": "bo"}])` → `[2, 1]`
""",
        "entry": "ticket_order",
        "starter": "def ticket_order(tickets: list[dict]) -> list[int]:\n    pass\n",
        "solution": """def ticket_order(tickets: list[dict]) -> list[int]:
    ranked = sorted(tickets, key=lambda t: t["owner"], reverse=True)
    ranked.sort(key=lambda t: t["date"])
    return [t["id"] for t in ranked]
""",
        "tests": [
            {"args": [[{"id": 1, "date": "2026-02-01", "owner": "ada"},
                       {"id": 2, "date": "2026-02-01", "owner": "bo"}]], "expected": [2, 1]},
            {"args": [[{"id": 1, "date": "2026-02-03", "owner": "cy"}, {"id": 2, "date": "2026-02-01", "owner": "ada"},
                       {"id": 3, "date": "2026-02-01", "owner": "cy"}, {"id": 4, "date": "2026-02-02", "owner": "bo"}]],
             "expected": [3, 2, 4, 1]},
            {"args": [[{"id": 1, "date": "2026-02-01", "owner": "ada"},
                       {"id": 2, "date": "2026-02-01", "owner": "ada"}]], "expected": [1, 2],
             "label": "full ties keep input order"},
            {"args": [[]], "expected": []},
        ],
        "target_s": 120,
        "kind": "write",
    },
    {
        "id": "b-sort-casefold",
        "section": "Sorting",
        "ref": _LIST,
        "title": "Sort names ignoring case",
        "prompt": """
Sort names alphabetically **ignoring case**, keeping their original spelling. Plain `sorted`
puts every uppercase letter before every lowercase one. Pass `key=str.casefold`.

`sort_names(["bob", "Carol", "alice"])` → `["alice", "bob", "Carol"]`
""",
        "entry": "sort_names",
        "starter": "def sort_names(names: list[str]) -> list[str]:\n    pass\n",
        "solution": """def sort_names(names: list[str]) -> list[str]:
    return sorted(names, key=str.casefold)
""",
        "tests": [
            {"args": [["bob", "Carol", "alice"]], "expected": ["alice", "bob", "Carol"]},
            {"args": [["Zoe", "adam", "Ben"]], "expected": ["adam", "Ben", "Zoe"]},
            {"args": [["ada", "Ada"]], "expected": ["ada", "Ada"], "label": "same name in two cases: input order"},
            {"args": [[]], "expected": []},
        ],
        "target_s": 60,
        "kind": "write",
    },
]
