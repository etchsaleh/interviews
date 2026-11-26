"""Drills on dates, regex, CSV/JSON, numbers and errors: the stdlib tools for real-world data."""

DRILLS = [
    # ------------------------------------------------------------------ Dates & times
    {
        "id": "d-strptime-reformat",
        "section": "Dates & times",
        "ref": "16-dates-and-times-datetime",
        "title": "Reformat a timestamp",
        "prompt": """
`stamp` is a day-first timestamp like `"01/03/2026 14:30"` (`dd/mm/yyyy HH:MM`). Parse it with
`strptime` and return it formatted as `"Sun 01 Mar 2026, 14:30"` with `strftime`.

`reformat("01/03/2026 14:30")` → `"Sun 01 Mar 2026, 14:30"`
""",
        "entry": "reformat",
        "starter": "def reformat(stamp: str) -> str:\n    pass\n",
        "solution": """from datetime import datetime


def reformat(stamp: str) -> str:
    return datetime.strptime(stamp, "%d/%m/%Y %H:%M").strftime("%a %d %b %Y, %H:%M")
""",
        "tests": [
            {"args": ["01/03/2026 14:30"], "expected": "Sun 01 Mar 2026, 14:30"},
            {"args": ["25/12/2026 09:05"], "expected": "Fri 25 Dec 2026, 09:05"},
            {"args": ["03/01/2026 00:00"], "expected": "Sat 03 Jan 2026, 00:00", "label": "day comes first"},
            {"args": ["29/02/2028 23:59"], "expected": "Tue 29 Feb 2028, 23:59", "label": "leap day"},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "d-iso-latest",
        "section": "Dates & times",
        "ref": "16-dates-and-times-datetime",
        "title": "Latest ISO timestamp, in UTC",
        "prompt": """
`stamps` is a non-empty list of ISO 8601 timestamps with UTC offsets. Parse them with
`datetime.fromisoformat`, find the latest **instant**, and return it as a UTC ISO string.

`latest_utc(["2026-03-01T10:00:00+04:00", "2026-03-01T07:30:00+00:00"])` → `"2026-03-01T07:30:00+00:00"`
""",
        "entry": "latest_utc",
        "starter": "def latest_utc(stamps: list[str]) -> str:\n    pass\n",
        "solution": """from datetime import datetime, timezone


def latest_utc(stamps: list[str]) -> str:
    return max(map(datetime.fromisoformat, stamps)).astimezone(timezone.utc).isoformat()
""",
        "tests": [
            {"args": [["2026-03-01T10:00:00+04:00", "2026-03-01T07:30:00+00:00"]],
             "expected": "2026-03-01T07:30:00+00:00"},
            {"args": [["2026-03-01T12:00:00+04:00", "2026-03-01T07:30:00+00:00"]],
             "expected": "2026-03-01T08:00:00+00:00", "label": "the later wall clock isn't always later"},
            {"args": [["2026-03-01T23:00:00-05:00"]], "expected": "2026-03-02T04:00:00+00:00",
             "label": "crosses midnight in UTC"},
            {"args": [["2026-01-01T00:00:00+00:00", "2025-12-31T19:00:01-05:00"]],
             "expected": "2026-01-01T00:00:01+00:00"},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "d-days-overdue",
        "section": "Dates & times",
        "ref": "16-dates-and-times-datetime",
        "title": "Days overdue",
        "prompt": """
Given ISO dates `due` and `today`, return how many whole days the invoice is overdue
(`0` if it isn't due yet or is due today). Subtracting two dates gives a `timedelta`.

`days_overdue("2026-02-20", "2026-03-01")` → `9`
""",
        "entry": "days_overdue",
        "starter": "def days_overdue(due: str, today: str) -> int:\n    pass\n",
        "solution": """from datetime import date


def days_overdue(due: str, today: str) -> int:
    return max(0, (date.fromisoformat(today) - date.fromisoformat(due)).days)
""",
        "tests": [
            {"args": ["2026-02-20", "2026-03-01"], "expected": 9},
            {"args": ["2026-03-01", "2026-03-01"], "expected": 0, "label": "due today"},
            {"args": ["2026-04-01", "2026-03-01"], "expected": 0, "label": "not due yet"},
            {"args": ["2025-12-31", "2026-03-01"], "expected": 60, "label": "across a year boundary"},
            {"args": ["2028-02-01", "2028-03-01"], "expected": 29, "label": "leap year"},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "d-due-weekday",
        "section": "Dates & times",
        "ref": "16-dates-and-times-datetime",
        "title": "Due date and its weekday",
        "prompt": """
An order placed on ISO date `placed` ships in `days` days. Return `[due_date_iso, weekday_name]`,
where the weekday is the full English name (`strftime("%A")`).

`due_date("2026-03-01", 30)` → `["2026-03-31", "Tuesday"]`
""",
        "entry": "due_date",
        "starter": "def due_date(placed: str, days: int) -> list[str]:\n    pass\n",
        "solution": """from datetime import date, timedelta


def due_date(placed: str, days: int) -> list[str]:
    due = date.fromisoformat(placed) + timedelta(days=days)
    return [due.isoformat(), due.strftime("%A")]
""",
        "tests": [
            {"args": ["2026-03-01", 30], "expected": ["2026-03-31", "Tuesday"]},
            {"args": ["2026-03-01", 0], "expected": ["2026-03-01", "Sunday"], "label": "zero days"},
            {"args": ["2026-12-25", 10], "expected": ["2027-01-04", "Monday"], "label": "into next year"},
            {"args": ["2028-02-28", 1], "expected": ["2028-02-29", "Tuesday"], "label": "leap day"},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "d-utc-to-zone",
        "section": "Dates & times",
        "ref": "16-dates-and-times-datetime",
        "title": "Show a UTC time in a local zone",
        "prompt": """
`utc_iso` is a UTC ISO timestamp and `zone` an IANA name like `"America/New_York"`. Convert with
`zoneinfo.ZoneInfo` and return the local time as `"YYYY-MM-DD HH:MM TZ"` (`%Z` gives the
abbreviation, which changes with daylight saving).

`local_time("2026-01-15T12:00:00+00:00", "America/New_York")` → `"2026-01-15 07:00 EST"`
""",
        "entry": "local_time",
        "starter": "def local_time(utc_iso: str, zone: str) -> str:\n    pass\n",
        "solution": """from datetime import datetime
from zoneinfo import ZoneInfo


def local_time(utc_iso: str, zone: str) -> str:
    local = datetime.fromisoformat(utc_iso).astimezone(ZoneInfo(zone))
    return local.strftime("%Y-%m-%d %H:%M %Z")
""",
        "tests": [
            {"args": ["2026-01-15T12:00:00+00:00", "America/New_York"], "expected": "2026-01-15 07:00 EST"},
            {"args": ["2026-07-15T12:00:00+00:00", "America/New_York"], "expected": "2026-07-15 08:00 EDT",
             "label": "summer: daylight saving"},
            {"args": ["2026-01-15T12:00:00+00:00", "Europe/London"], "expected": "2026-01-15 12:00 GMT"},
            {"args": ["2026-07-15T12:00:00+00:00", "Europe/London"], "expected": "2026-07-15 13:00 BST",
             "label": "London in summer is UTC+1"},
            {"args": ["2026-03-02T03:00:00+00:00", "America/New_York"], "expected": "2026-03-01 22:00 EST",
             "label": "previous local day"},
        ],
        "target_s": 120,
        "kind": "write",
    },
    {
        "id": "d-bucket-by-hour",
        "section": "Dates & times",
        "ref": "16-dates-and-times-datetime",
        "title": "Count events per hour",
        "prompt": """
`stamps` are ISO timestamps like `"2026-03-01T10:15:00"`. Count events per hour bucket and
return a dict of `"YYYY-MM-DD HH:00"` → count, with keys in ascending order.

`per_hour(["2026-03-01T10:15:00", "2026-03-01T10:59:59", "2026-03-01T11:00:00"])`
→ `{"2026-03-01 10:00": 2, "2026-03-01 11:00": 1}`
""",
        "entry": "per_hour",
        "starter": "def per_hour(stamps: list[str]) -> dict[str, int]:\n    pass\n",
        "solution": """from collections import Counter
from datetime import datetime


def per_hour(stamps: list[str]) -> dict[str, int]:
    counts = Counter(datetime.fromisoformat(s).strftime("%Y-%m-%d %H:00") for s in stamps)
    return dict(sorted(counts.items()))
""",
        "tests": [
            {"args": [["2026-03-01T10:15:00", "2026-03-01T10:59:59", "2026-03-01T11:00:00"]],
             "expected": {"2026-03-01 10:00": 2, "2026-03-01 11:00": 1}},
            {"args": [[]], "expected": {}, "label": "no events"},
            {"args": [["2026-03-02T09:00:00", "2026-03-01T09:30:00"]],
             "expected": {"2026-03-01 09:00": 1, "2026-03-02 09:00": 1},
             "label": "same hour on different days; keys sorted"},
            {"args": [["2026-03-01T23:59:59", "2026-03-01T23:00:00", "2026-03-01T23:30:00"]],
             "expected": {"2026-03-01 23:00": 3}},
        ],
        "target_s": 120,
        "kind": "write",
    },
    # ------------------------------------------------------------------ Regex
    {
        "id": "d-re-valid-skus",
        "section": "Regex",
        "ref": "17-regular-expressions-re",
        "title": "Validate SKUs",
        "prompt": """
A valid SKU is exactly three uppercase letters, a dash and four digits (`"ABC-1234"`). Return
the valid ones from `skus`, in input order. The **whole** string must match.

`valid_skus(["ABC-1234", "AB-1234", "ABC-12345", "xyz-0001"])` → `["ABC-1234"]`
""",
        "entry": "valid_skus",
        "starter": "def valid_skus(skus: list[str]) -> list[str]:\n    pass\n",
        "solution": """import re


def valid_skus(skus: list[str]) -> list[str]:
    return [s for s in skus if re.fullmatch(r"[A-Z]{3}-\\d{4}", s)]
""",
        "tests": [
            {"args": [["ABC-1234", "AB-1234", "ABC-12345", "xyz-0001"]], "expected": ["ABC-1234"]},
            {"args": [[]], "expected": []},
            {"args": [["ABC-1234 ", " ABC-1234", "ABC-1234\n"]], "expected": [],
             "label": "surrounding whitespace or a newline is invalid"},
            {"args": [["QRS-0000", "QRS-0000", "Q1S-0000"]], "expected": ["QRS-0000", "QRS-0000"],
             "label": "duplicates kept"},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "d-re-find-emails",
        "section": "Regex",
        "ref": "17-regular-expressions-re",
        "title": "Extract email addresses",
        "prompt": """
Return every email address in `text`, lowercased, in order of appearance. An address is
`local@domain` where local uses letters, digits and `._%+-`, and the domain is dot-separated
parts of letters, digits and `-` (a trailing full stop is not part of it).

`emails("Ping Ada@Example.com or bo.li+ops@corp.co.uk.")` → `["ada@example.com", "bo.li+ops@corp.co.uk"]`
""",
        "entry": "emails",
        "starter": "def emails(text: str) -> list[str]:\n    pass\n",
        "solution": """import re


def emails(text: str) -> list[str]:
    return [e.lower() for e in re.findall(r"[\\w.%+-]+@[\\w-]+(?:\\.[\\w-]+)+", text)]
""",
        "tests": [
            {"args": ["Ping Ada@Example.com or bo.li+ops@corp.co.uk."],
             "expected": ["ada@example.com", "bo.li+ops@corp.co.uk"]},
            {"args": ["no addresses here, just @mentions"], "expected": [], "label": "nothing to find"},
            {"args": ["cc: x@a.io, x@a.io; y@b-c.org"], "expected": ["x@a.io", "x@a.io", "y@b-c.org"],
             "label": "duplicates kept"},
            {"args": ["user@localhost is not a full address"], "expected": [], "label": "domain needs a dot"},
        ],
        "target_s": 120,
        "kind": "write",
    },
    {
        "id": "d-re-log-fields",
        "section": "Regex",
        "ref": "17-regular-expressions-re",
        "title": "Parse a log line with named groups",
        "prompt": """
Log lines look like `"2026-03-01 10:00:05 ERROR [permits] request failed"`. Return a dict
with keys `"level"`, `"area"` and `"message"` (use named groups and `groupdict()`), or `None`
if the line doesn't have that shape.

`parse_log("2026-03-01 10:00:05 ERROR [permits] request failed")`
→ `{"level": "ERROR", "area": "permits", "message": "request failed"}`
""",
        "entry": "parse_log",
        "starter": "def parse_log(line: str) -> dict[str, str] | None:\n    pass\n",
        "solution": """import re


def parse_log(line: str) -> dict[str, str] | None:
    m = re.fullmatch(r"\\S+ \\S+ (?P<level>[A-Z]+) \\[(?P<area>\\w+)\\] (?P<message>.*)", line)
    return m.groupdict() if m else None
""",
        "tests": [
            {"args": ["2026-03-01 10:00:05 ERROR [permits] request failed"],
             "expected": {"level": "ERROR", "area": "permits", "message": "request failed"}},
            {"args": ["2026-03-01 10:00:06 INFO [billing] paid [P-17] in full"],
             "expected": {"level": "INFO", "area": "billing", "message": "paid [P-17] in full"},
             "label": "brackets inside the message"},
            {"args": ["garbage line"], "expected": None, "label": "no match"},
            {"args": ["2026-03-01 10:00:05 warn [permits] lowercase level"], "expected": None},
        ],
        "target_s": 120,
        "kind": "write",
    },
    {
        "id": "d-re-sub-dates",
        "section": "Regex",
        "ref": "17-regular-expressions-re",
        "title": "Rewrite US dates as ISO",
        "prompt": """
Rewrite every US date `MM/DD/YYYY` in `text` as ISO `YYYY-MM-DD` with `re.sub` and
backreferences; leave everything else untouched.

`to_iso("Paid 03/01/2026, due 04/15/2026.")` → `"Paid 2026-03-01, due 2026-04-15."`
""",
        "entry": "to_iso",
        "starter": "def to_iso(text: str) -> str:\n    pass\n",
        "solution": """import re


def to_iso(text: str) -> str:
    return re.sub(r"\\b(\\d{2})/(\\d{2})/(\\d{4})\\b", r"\\3-\\1-\\2", text)
""",
        "tests": [
            {"args": ["Paid 03/01/2026, due 04/15/2026."], "expected": "Paid 2026-03-01, due 2026-04-15."},
            {"args": ["no dates"], "expected": "no dates"},
            {"args": ["ratio 3/1/2026 stays"], "expected": "ratio 3/1/2026 stays", "label": "needs two-digit parts"},
            {"args": ["12/31/2025"], "expected": "2025-12-31", "label": "the whole string"},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "d-re-split-tags",
        "section": "Regex",
        "ref": "17-regular-expressions-re",
        "title": "Split on several delimiters",
        "prompt": """
Users type tags separated by any mix of commas, semicolons, pipes and whitespace. Return the
tags in order, dropping empty pieces.

`split_tags("python, sql;  aws|docker")` → `["python", "sql", "aws", "docker"]`
""",
        "entry": "split_tags",
        "starter": "def split_tags(text: str) -> list[str]:\n    pass\n",
        "solution": """import re


def split_tags(text: str) -> list[str]:
    return [t for t in re.split(r"[,;|\\s]+", text) if t]
""",
        "tests": [
            {"args": ["python, sql;  aws|docker"], "expected": ["python", "sql", "aws", "docker"]},
            {"args": [""], "expected": [], "label": "empty input"},
            {"args": [" ,python,, ;"], "expected": ["python"], "label": "leading and trailing delimiters"},
            {"args": ["a\tb\nc"], "expected": ["a", "b", "c"], "label": "tabs and newlines"},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "d-re-compiled-slow",
        "section": "Regex",
        "ref": "17-regular-expressions-re",
        "title": "Slow requests with a compiled pattern",
        "prompt": """
Lines look like `"GET /api/users req=R-17 took 812ms"`. Compile the pattern once, then return
the request ids (`R-` plus digits) whose duration is **over** `threshold_ms`, in input order.
Lines that don't match are skipped.

`slow_requests(["GET /a req=R-1 took 812ms", "GET /b req=R-2 took 90ms"], 500)` → `["R-1"]`
""",
        "entry": "slow_requests",
        "starter": "def slow_requests(lines: list[str], threshold_ms: int) -> list[str]:\n    pass\n",
        "solution": """import re

REQUEST = re.compile(r"req=(?P<id>R-\\d+) took (?P<ms>\\d+)ms")


def slow_requests(lines: list[str], threshold_ms: int) -> list[str]:
    return [m["id"] for line in lines
            if (m := REQUEST.search(line)) and int(m["ms"]) > threshold_ms]
""",
        "tests": [
            {"args": [["GET /a req=R-1 took 812ms", "GET /b req=R-2 took 90ms"], 500], "expected": ["R-1"]},
            {"args": [[], 100], "expected": []},
            {"args": [["GET /a req=R-1 took 500ms", "POST /b req=R-22 took 501ms"], 500], "expected": ["R-22"],
             "label": "exactly the threshold is not slow"},
            {"args": [["healthcheck ok", "GET /c req=R-3 took 1200ms"], 1000], "expected": ["R-3"],
             "label": "non-matching lines skipped"},
            {"args": [["GET /a req=R-9 took 99ms"], 100], "expected": [], "label": "compare as ints, not strings"},
        ],
        "target_s": 120,
        "kind": "write",
    },
    # ------------------------------------------------------------------ Files, CSV & JSON
    {
        "id": "d-csv-sum-by-region",
        "section": "Files, CSV & JSON",
        "ref": "15-csv-and-json",
        "title": "Sum a CSV column by group",
        "prompt": """
`text` is CSV with a header row including `region` and `qty`. Read it with `csv.DictReader`
over `io.StringIO` and return a dict of region → total qty (ints), keys sorted.

`totals("region,sku,qty\\nEU,A1,3\\nUS,A1,2\\nEU,B2,4\\n")` → `{"EU": 7, "US": 2}`
""",
        "entry": "totals",
        "starter": "def totals(text: str) -> dict[str, int]:\n    pass\n",
        "solution": """import csv
import io
from collections import Counter


def totals(text: str) -> dict[str, int]:
    sums = Counter()
    for row in csv.DictReader(io.StringIO(text)):
        sums[row["region"]] += int(row["qty"])
    return dict(sorted(sums.items()))
""",
        "tests": [
            {"args": ["region,sku,qty\nEU,A1,3\nUS,A1,2\nEU,B2,4\n"], "expected": {"EU": 7, "US": 2}},
            {"args": ["region,sku,qty\n"], "expected": {}, "label": "header only"},
            {"args": ["qty,region,note\n5,APAC,\"big, urgent\"\n1,APAC,x\n"], "expected": {"APAC": 6},
             "label": "columns reordered and a quoted comma"},
            {"args": ["region,qty\nUS,0\nEU,1"], "expected": {"EU": 1, "US": 0}, "label": "zero qty, no final newline"},
        ],
        "target_s": 120,
        "kind": "write",
    },
    {
        "id": "d-csv-write-rows",
        "section": "Files, CSV & JSON",
        "ref": "15-csv-and-json",
        "title": "Write CSV text with quoting",
        "prompt": """
Return CSV text for `header` followed by `rows`, using `csv.writer` over `io.StringIO` with
`lineterminator="\\n"`. Let the module quote fields containing commas or quotes; don't join by hand.

`to_csv(["name", "note"], [["Ada", "hi, there"]])` → `'name,note\\nAda,"hi, there"\\n'`
""",
        "entry": "to_csv",
        "starter": "def to_csv(header: list[str], rows: list[list]) -> str:\n    pass\n",
        "solution": """import csv
import io


def to_csv(header: list[str], rows: list[list]) -> str:
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\\n")
    writer.writerow(header)
    writer.writerows(rows)
    return buf.getvalue()
""",
        "tests": [
            {"args": [["name", "note"], [["Ada", "hi, there"]]], "expected": 'name,note\nAda,"hi, there"\n'},
            {"args": [["id", "qty"], []], "expected": "id,qty\n", "label": "header only"},
            {"args": [["name", "quote"], [["Bo", 'say "hi"']]], "expected": 'name,quote\nBo,"say ""hi"""\n',
             "label": "embedded quotes are doubled"},
            {"args": [["id", "qty"], [[1, 2], [3, 4]]], "expected": "id,qty\n1,2\n3,4\n", "label": "numbers"},
        ],
        "target_s": 120,
        "kind": "write",
    },
    {
        "id": "d-json-nested-fields",
        "section": "Files, CSV & JSON",
        "ref": "15-csv-and-json",
        "title": "Pick nested fields from JSON",
        "prompt": """
`payload` is a JSON string like `{"data": {"users": [{"name": "Ada", "address": {"city": "Oslo"}}]}}`.
Return `[name, city]` pairs for each user, using `"unknown"` when the address or city is missing.

`cities('{"data": {"users": [{"name": "Ada", "address": {"city": "Oslo"}}, {"name": "Bo"}]}}')`
→ `[["Ada", "Oslo"], ["Bo", "unknown"]]`
""",
        "entry": "cities",
        "starter": "def cities(payload: str) -> list[list[str]]:\n    pass\n",
        "solution": """import json


def cities(payload: str) -> list[list[str]]:
    users = json.loads(payload)["data"]["users"]
    return [[u["name"], u.get("address", {}).get("city", "unknown")] for u in users]
""",
        "tests": [
            {"args": ['{"data": {"users": [{"name": "Ada", "address": {"city": "Oslo"}}, {"name": "Bo"}]}}'],
             "expected": [["Ada", "Oslo"], ["Bo", "unknown"]]},
            {"args": ['{"data": {"users": []}}'], "expected": [], "label": "no users"},
            {"args": ['{"data": {"users": [{"name": "Cy", "address": {"zip": "0150"}}]}}'],
             "expected": [["Cy", "unknown"]], "label": "address without a city"},
            {"args": ['{"meta": 1, "data": {"users": [{"address": {"city": "Rome"}, "name": "Di", "age": 30}]}}'],
             "expected": [["Di", "Rome"]], "label": "extra keys ignored"},
        ],
        "target_s": 120,
        "kind": "write",
    },
    {
        "id": "d-json-dumps-dates",
        "section": "Files, CSV & JSON",
        "ref": "15-csv-and-json",
        "title": "Serialize a record with a date",
        "prompt": """
Build `{"id": order_id, "shipped": date.fromisoformat(shipped), "items": items}` and return it
as JSON with keys sorted. `date` isn't JSON-serializable: pass `default=str`.

`order_json(7, "2026-03-01", ["A1"])` → `'{"id": 7, "items": ["A1"], "shipped": "2026-03-01"}'`
""",
        "entry": "order_json",
        "starter": "def order_json(order_id: int, shipped: str, items: list[str]) -> str:\n    pass\n",
        "solution": """import json
from datetime import date


def order_json(order_id: int, shipped: str, items: list[str]) -> str:
    record = {"id": order_id, "shipped": date.fromisoformat(shipped), "items": items}
    return json.dumps(record, sort_keys=True, default=str)
""",
        "tests": [
            {"args": [7, "2026-03-01", ["A1"]], "expected": '{"id": 7, "items": ["A1"], "shipped": "2026-03-01"}'},
            {"args": [1, "2026-12-31", []], "expected": '{"id": 1, "items": [], "shipped": "2026-12-31"}',
             "label": "no items"},
            {"args": [2, "2026-01-05", ["B", "A"]], "expected": '{"id": 2, "items": ["B", "A"], "shipped": "2026-01-05"}',
             "label": "sort_keys sorts keys, not list items"},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "d-path-parts",
        "section": "Files, CSV & JSON",
        "ref": "14-files-paths-and-directories",
        "title": "Split a path into its parts",
        "prompt": """
Use `pathlib.PurePosixPath` (no filesystem access) to describe `path`: return a dict with
`"name"`, `"stem"`, `"suffix"` and `"parent"` (as a string).

`describe("reports/2026/q1.final.csv")`
→ `{"name": "q1.final.csv", "stem": "q1.final", "suffix": ".csv", "parent": "reports/2026"}`
""",
        "entry": "describe",
        "starter": "def describe(path: str) -> dict[str, str]:\n    pass\n",
        "solution": """from pathlib import PurePosixPath


def describe(path: str) -> dict[str, str]:
    p = PurePosixPath(path)
    return {"name": p.name, "stem": p.stem, "suffix": p.suffix, "parent": str(p.parent)}
""",
        "tests": [
            {"args": ["reports/2026/q1.final.csv"],
             "expected": {"name": "q1.final.csv", "stem": "q1.final", "suffix": ".csv", "parent": "reports/2026"}},
            {"args": ["README"], "expected": {"name": "README", "stem": "README", "suffix": "", "parent": "."},
             "label": "no suffix, no directory"},
            {"args": ["/etc/app/.env"], "expected": {"name": ".env", "stem": ".env", "suffix": "", "parent": "/etc/app"},
             "label": "a dotfile has no suffix"},
            {"args": ["logs/app.log.gz"], "expected": {"name": "app.log.gz", "stem": "app.log", "suffix": ".gz",
                                                       "parent": "logs"}, "label": "only the last suffix"},
        ],
        "target_s": 60,
        "kind": "write",
    },
    # ------------------------------------------------------------------ Numbers & Decimal
    {
        "id": "d-decimal-invoice",
        "section": "Numbers & Decimal",
        "ref": "18-numbers-math-statistics-decimal-random",
        "title": "Invoice total with Decimal",
        "prompt": """
`prices` are money strings and `tax_rate` a string like `"0.2"`. Return the total including tax,
rounded **half up** to cents, as a string. Use `Decimal` built from the strings, never floats.

`invoice_total(["19.99", "5.01"], "0.2")` → `"30.00"`
""",
        "entry": "invoice_total",
        "starter": "def invoice_total(prices: list[str], tax_rate: str) -> str:\n    pass\n",
        "solution": """from decimal import ROUND_HALF_UP, Decimal


def invoice_total(prices: list[str], tax_rate: str) -> str:
    total = sum(map(Decimal, prices)) * (1 + Decimal(tax_rate))
    return str(total.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
""",
        "tests": [
            {"args": [["19.99", "5.01"], "0.2"], "expected": "30.00"},
            {"args": [[], "0.2"], "expected": "0.00", "label": "no items"},
            {"args": [["2.675"], "0"], "expected": "2.68", "label": "half rounds up (float would give 2.67)"},
            {"args": [["0.10", "0.10", "0.10"], "0"], "expected": "0.30", "label": "no float drift"},
            {"args": [["10.00"], "0.0825"], "expected": "10.83"},
        ],
        "target_s": 120,
        "kind": "write",
    },
    {
        "id": "d-split-bill-cents",
        "section": "Numbers & Decimal",
        "ref": "18-numbers-math-statistics-decimal-random",
        "title": "Split a bill in integer cents",
        "prompt": """
Split `total_cents` among `people` so the shares differ by at most one cent and add up exactly;
the first people pay the extra cents. Work in integer cents (`divmod`).

`split_bill(1000, 3)` → `[334, 333, 333]`
""",
        "entry": "split_bill",
        "starter": "def split_bill(total_cents: int, people: int) -> list[int]:\n    pass\n",
        "solution": """def split_bill(total_cents: int, people: int) -> list[int]:
    share, extra = divmod(total_cents, people)
    return [share + 1] * extra + [share] * (people - extra)
""",
        "tests": [
            {"args": [1000, 3], "expected": [334, 333, 333]},
            {"args": [900, 3], "expected": [300, 300, 300], "label": "divides evenly"},
            {"args": [2, 4], "expected": [1, 1, 0, 0], "label": "fewer cents than people"},
            {"args": [1001, 1], "expected": [1001]},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "d-ceil-packs",
        "section": "Numbers & Decimal",
        "ref": "18-numbers-math-statistics-decimal-random",
        "title": "Packs to order",
        "prompt": """
`order` maps SKU → units needed and `pack_size` maps SKU → units per pack. Return the total
number of packs to buy (round each SKU **up** with `math.ceil`).

`packs_needed({"A": 10, "B": 3}, {"A": 4, "B": 3})` → `4`
""",
        "entry": "packs_needed",
        "starter": "def packs_needed(order: dict[str, int], pack_size: dict[str, int]) -> int:\n    pass\n",
        "solution": """import math


def packs_needed(order: dict[str, int], pack_size: dict[str, int]) -> int:
    return sum(math.ceil(qty / pack_size[sku]) for sku, qty in order.items())
""",
        "tests": [
            {"args": [{"A": 10, "B": 3}, {"A": 4, "B": 3}], "expected": 4},
            {"args": [{}, {"A": 4}], "expected": 0, "label": "empty order"},
            {"args": [{"A": 0, "B": 1}, {"A": 6, "B": 6}], "expected": 1, "label": "zero units need no pack"},
            {"args": [{"A": 12}, {"A": 6}], "expected": 2, "label": "exact multiple"},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "d-latency-stats",
        "section": "Numbers & Decimal",
        "ref": "18-numbers-math-statistics-decimal-random",
        "title": "Mean and median latency",
        "prompt": """
Given a non-empty list of response times in ms, return `{"mean": ..., "median": ...}` using the
`statistics` module, each rounded to 1 decimal place.

`latency_stats([120, 80, 95, 400])` → `{"mean": 173.8, "median": 107.5}`
""",
        "entry": "latency_stats",
        "starter": "def latency_stats(times_ms: list[float]) -> dict[str, float]:\n    pass\n",
        "solution": """import statistics


def latency_stats(times_ms: list[float]) -> dict[str, float]:
    return {"mean": round(statistics.mean(times_ms), 1), "median": round(statistics.median(times_ms), 1)}
""",
        "tests": [
            {"args": [[120, 80, 95, 400]], "expected": {"mean": 173.8, "median": 107.5}},
            {"args": [[50]], "expected": {"mean": 50, "median": 50}, "label": "single value"},
            {"args": [[10, 20, 1000]], "expected": {"mean": 343.3, "median": 20}, "label": "outlier moves the mean"},
            {"args": [[1.25, 1.35]], "expected": {"mean": 1.3, "median": 1.3}},
        ],
        "target_s": 60,
        "kind": "write",
    },
    # ------------------------------------------------------------------ Errors & context managers
    {
        "id": "d-parse-ints-count-bad",
        "section": "Errors & context managers",
        "ref": "19-errors-and-context-managers",
        "title": "Parse ints, count the failures",
        "prompt": """
Parse each string in `values` with `int()` (it accepts surrounding whitespace). Return
`[parsed_ints, failure_count]`, catching only `ValueError`.

`parse_all(["12", " 7 ", "x", "3.5"])` → `[[12, 7], 2]`
""",
        "entry": "parse_all",
        "starter": "def parse_all(values: list[str]) -> list:\n    pass\n",
        "solution": """def parse_all(values: list[str]) -> list:
    parsed, failures = [], 0
    for v in values:
        try:
            parsed.append(int(v))
        except ValueError:
            failures += 1
    return [parsed, failures]
""",
        "tests": [
            {"args": [["12", " 7 ", "x", "3.5"]], "expected": [[12, 7], 2]},
            {"args": [[]], "expected": [[], 0]},
            {"args": [["", "-4", "+5", "1_000"]], "expected": [[-4, 5, 1000], 1],
             "label": "signs and underscores parse; empty string fails"},
            {"args": [["a", "b"]], "expected": [[], 2], "label": "all bad"},
        ],
        "target_s": 120,
        "kind": "write",
    },
    {
        "id": "d-custom-exception",
        "section": "Errors & context managers",
        "ref": "19-errors-and-context-managers",
        "title": "Raise and catch a custom exception",
        "prompt": """
Define `OutOfStock(Exception)` with message `"<sku>: wanted <n>, have <m>"`. `reserve` takes
`qty` of `sku` from `stock` (missing SKUs have 0) or raises `OutOfStock`. `process` reserves
each `[sku, qty]` order in turn and returns `"ok"` or the exception's message for each.

`process({"A": 5}, [["A", 3], ["A", 3]])` → `["ok", "A: wanted 3, have 2"]`
""",
        "entry": "process",
        "starter": """class OutOfStock(Exception):
    pass


def reserve(stock: dict[str, int], sku: str, qty: int) -> None:
    pass


def process(stock: dict[str, int], orders: list[list]) -> list[str]:
    pass
""",
        "solution": """class OutOfStock(Exception):
    def __init__(self, sku: str, wanted: int, have: int):
        super().__init__(f"{sku}: wanted {wanted}, have {have}")
        self.sku = sku


def reserve(stock: dict[str, int], sku: str, qty: int) -> None:
    have = stock.get(sku, 0)
    if qty > have:
        raise OutOfStock(sku, qty, have)
    stock[sku] = have - qty


def process(stock: dict[str, int], orders: list[list]) -> list[str]:
    results = []
    for sku, qty in orders:
        try:
            reserve(stock, sku, qty)
            results.append("ok")
        except OutOfStock as exc:
            results.append(str(exc))
    return results
""",
        "tests": [
            {"args": [{"A": 5}, [["A", 3], ["A", 3]]], "expected": ["ok", "A: wanted 3, have 2"]},
            {"args": [{"A": 5}, []], "expected": []},
            {"args": [{}, [["Z", 1]]], "expected": ["Z: wanted 1, have 0"], "label": "unknown SKU"},
            {"args": [{"A": 2, "B": 1}, [["A", 5], ["A", 2], ["B", 1], ["A", 1]]],
             "expected": ["A: wanted 5, have 2", "ok", "ok", "A: wanted 1, have 0"],
             "label": "a failed order doesn't change stock"},
        ],
        "target_s": 180,
        "kind": "write",
    },
    {
        "id": "d-suppress-port",
        "section": "Errors & context managers",
        "ref": "19-errors-and-context-managers",
        "title": "Config value with a fallback",
        "prompt": """
Return `int(config["port"])`, or `8080` if the key is missing or the value isn't a valid
integer. Use `contextlib.suppress` instead of a `try/except: pass`.

`read_port({"port": "9000"})` → `9000`
""",
        "entry": "read_port",
        "starter": "def read_port(config: dict) -> int:\n    pass\n",
        "solution": """from contextlib import suppress


def read_port(config: dict) -> int:
    with suppress(KeyError, ValueError):
        return int(config["port"])
    return 8080
""",
        "tests": [
            {"args": [{"port": "9000"}], "expected": 9000},
            {"args": [{}], "expected": 8080, "label": "missing key"},
            {"args": [{"port": "http"}], "expected": 8080, "label": "not a number"},
            {"args": [{"port": 443, "host": "x"}], "expected": 443, "label": "already an int"},
        ],
        "target_s": 60,
        "kind": "write",
    },
    {
        "id": "d-contextmanager-steps",
        "section": "Errors & context managers",
        "ref": "19-errors-and-context-managers",
        "title": "A context manager that logs steps",
        "prompt": """
Write `step(log, name)` with `@contextmanager`: it appends `"enter <name>"`, runs the block,
then appends `"exit <name>"` **even if the block raises**. `run_steps` runs each name in a
`with step(...)` block that raises `RuntimeError` for `fail_on`; on that error it appends
`"failed"` and stops. Return the log.

`run_steps(["load", "save"], "save")` → `["enter load", "exit load", "enter save", "exit save", "failed"]`
""",
        "entry": "run_steps",
        "starter": """from contextlib import contextmanager


@contextmanager
def step(log: list[str], name: str):
    pass


def run_steps(names: list[str], fail_on: str | None) -> list[str]:
    pass
""",
        "solution": """from contextlib import contextmanager


@contextmanager
def step(log: list[str], name: str):
    log.append(f"enter {name}")
    try:
        yield
    finally:
        log.append(f"exit {name}")


def run_steps(names: list[str], fail_on: str | None) -> list[str]:
    log = []
    try:
        for name in names:
            with step(log, name):
                if name == fail_on:
                    raise RuntimeError(name)
    except RuntimeError:
        log.append("failed")
    return log
""",
        "tests": [
            {"args": [["load", "save"], "save"],
             "expected": ["enter load", "exit load", "enter save", "exit save", "failed"]},
            {"args": [["load", "save"], None], "expected": ["enter load", "exit load", "enter save", "exit save"],
             "label": "no failure"},
            {"args": [["a", "b", "c"], "a"], "expected": ["enter a", "exit a", "failed"],
             "label": "stops after the failure"},
            {"args": [[], "a"], "expected": []},
        ],
        "target_s": 180,
        "kind": "write",
    },
]
