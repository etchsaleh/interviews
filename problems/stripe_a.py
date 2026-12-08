"""Stripe online assessment style: a command processor read from stdin, built up over parts.

HackerRank format: you write the whole program. `main()` reads commands from standard input
and prints one line per command. Tests feed stdin to `main()` and compare what it prints.
"""
import textwrap

from problems.multipart import T

RUN = '''
import contextlib as _contextlib
import io as _io
import sys as _sys

def _run(text):
    """Feed `text` to main() on stdin; return the printed lines."""
    out, old = _io.StringIO(), _sys.stdin
    _sys.stdin = _io.StringIO(textwrap_dedent(text))
    try:
        with _contextlib.redirect_stdout(out):
            main()
    finally:
        _sys.stdin = old
    return out.getvalue().splitlines()

def textwrap_dedent(text):
    import textwrap
    return textwrap.dedent(text).strip("\\n") + "\\n"
'''


def TR(part, code, expected, **extra):
    """A test that defines `_run(stdin_text) -> printed lines` before its own code."""
    return T(part, RUN + textwrap.dedent(code), expected, **extra)


ROUTER_SOLUTION = '''import math
import sys
from dataclasses import dataclass

EARTH_RADIUS_KM = 6371


@dataclass
class Region:
    name: str
    lat: int
    lon: int
    capacity: int
    healthy: bool = True
    load: int = 0


def haversine(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle distance in km between two points given in degrees."""
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    d_phi, d_lambda = math.radians(lat2 - lat1), math.radians(lon2 - lon1)
    a = math.sin(d_phi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(d_lambda / 2) ** 2
    a = min(1.0, a)  # rounding can push a just above 1 for antipodal points: sqrt(1 - a) would fail
    return 2 * EARTH_RADIUS_KM * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def round_half_up(x: float) -> int:
    return math.floor(x + 0.5)  # Python's round() rounds halves to even


def valid_point(lat: int, lon: int) -> bool:
    return -90 <= lat <= 90 and -180 <= lon <= 180


class Router:
    def __init__(self) -> None:
        self.regions: dict[str, Region] = {}

    def register(self, name: str, lat: str, lon: str, capacity: str) -> str:
        lat, lon, capacity = int(lat), int(lon), int(capacity)
        if name in self.regions or not valid_point(lat, lon) or capacity <= 0:
            return "ERROR"
        self.regions[name] = Region(name, lat, lon, capacity)
        return "OK"

    def set_healthz(self, name: str, state: str) -> str:
        state = state.lower()
        if name not in self.regions or state not in ("true", "false"):
            return "ERROR"
        self.regions[name].healthy = state == "true"
        return "OK"

    def distance(self, lat1: str, lon1: str, lat2: str, lon2: str) -> str:
        return str(round_half_up(haversine(int(lat1), int(lon1), int(lat2), int(lon2))))

    def route(self, lat: str, lon: str) -> str:
        lat, lon = int(lat), int(lon)
        if not valid_point(lat, lon):
            return "ERROR"
        candidates = sorted(
            (round_half_up(haversine(lat, lon, r.lat, r.lon)), r.name)
            for r in self.regions.values() if r.healthy
        )
        names = [name for _, name in candidates]
        for dist, name in candidates:
            region = self.regions[name]
            if region.load < region.capacity:
                region.load += 1
                return " ".join([name, str(dist), *names])
        return " ".join(["NONE", "0", *names])

    def execute(self, line: str) -> str:
        command, *args = line.split()
        handlers = {
            "REGISTER": (self.register, 4),
            "SET_HEALTHZ": (self.set_healthz, 2),
            "DISTANCE": (self.distance, 4),
            "ROUTE": (self.route, 2),
        }
        if command not in handlers or len(args) != handlers[command][1]:
            return "ERROR"
        handler, _ = handlers[command]
        try:
            return handler(*args)
        except ValueError:  # a number that isn't an integer
            return "ERROR"


def main() -> None:
    router = Router()
    out = [router.execute(line) for line in sys.stdin.read().splitlines() if line.strip()]
    if out:
        sys.stdout.write("\\n".join(out) + "\\n")


if __name__ == "__main__":
    main()
'''

ROUTER = {
    "id": "stripe-region-router",
    "title": "Datacenter Region Router",
    "difficulty": "Medium",
    "category": "Stripe",
    "tags": ["stdin/stdout", "parsing", "validation", "haversine", "sorting", "simulation"],
    "entry": "main",
    "mode": "script",
    "target_minutes": 60,
    "timeout": 30,
    "description": """
*Reported from a Stripe online assessment (HackerRank, 60 minutes, input and output written
from scratch).*

A payments platform routes each request to a nearby datacenter region. Write a program that
reads **commands from standard input**, one per line, and prints **one line of output per
command**.

```text
REGISTER <region> <latitude> <longitude> <capacity>
SET_HEALTHZ <region> <true|false>
```

Print `OK` if the command succeeds, `ERROR` if it breaks a rule:

- latitude in `[-90, 90]`, longitude in `[-180, 180]`, capacity `> 0` (all integers);
- `REGISTER`: the region must **not** be registered yet; `SET_HEALTHZ`: it **must** be;
- new regions start **healthy**;
- a malformed line (unknown command, wrong number of arguments, a non-integer number, a health
  state other than `true` / `false`) prints `ERROR` and changes nothing. Blank lines are skipped.

```text
stdin                               stdout
REGISTER us-east-1 38 120 100       OK
REGISTER us-west-2 50 112 30        OK
SET_HEALTHZ us-west-2 false         OK
REGISTER eu-east-1 -10 15 0         ERROR     (capacity must be > 0)
```

Write `main()`, which reads all of `sys.stdin` and prints the results. Keep the
`if __name__ == "__main__": main()` line, like on HackerRank. The tests call `main()` with
their own input.
""",
    "parts": [
        {
            "title": "Register and health",
            "description": """
`REGISTER` and `SET_HEALTHZ` as above. Up to 50,000 commands.
""",
        },
        {
            "title": "Haversine distance",
            "description": """
```text
DISTANCE <lat1> <lon1> <lat2> <lon2>
```

Print the great-circle distance in **kilometres**, rounded **half up** to an integer, using the
haversine formula with Earth radius `R = 6371`:

```text
φ = latitude in radians, λ = longitude in radians
a = sin²(Δφ / 2) + cos φ1 · cos φ2 · sin²(Δλ / 2)
d = 2R · atan2(√a, √(1 − a))
```

```text
DISTANCE 0 0 0 1        111
DISTANCE 0 0 0 180      20015
DISTANCE 51 0 49 2      264
```

`DISTANCE` doesn't validate ranges (the tests only use valid coordinates). Earlier commands
keep working.
""",
        },
        {
            "title": "Proximity routing",
            "description": """
```text
ROUTE <latitude> <longitude>
```

Route one request:

- **Candidates** are the **healthy** regions, ordered by distance from the request (the rounded
  distance from part 2), with ties broken **alphabetically** by region name.
- The request goes to the **first candidate whose load is below its capacity**. Its load goes up
  by 1. Every region starts with load 0.
- Print `<chosen region> <distance> <candidate 1> <candidate 2> ...`. If no candidate has room,
  print `NONE 0` followed by the candidates (just `NONE 0` if there are none).
- Coordinates out of range print `ERROR` (same rules as part 1), and nothing is routed.

```text
stdin                               stdout
REGISTER us-east-1 0 0 1            OK
REGISTER ap-south-1 0 0 1           OK
ROUTE 0 0                           ap-south-1 0 ap-south-1 us-east-1
SET_HEALTHZ us-east-1 false         OK
ROUTE 0 0                           NONE 0 ap-south-1
```

The second request finds `us-east-1` unhealthy (not a candidate) and `ap-south-1` full
(still a candidate, but it can't take the request).
""",
        },
    ],
    "discussion": [
        "Requests finish: add `RELEASE <region>` that lowers its load. What breaks if a region is re-registered while it has load?",
        "100,000 regions and a ROUTE per millisecond: sorting every region per request is too slow. What would you precompute (a spatial grid, geohash buckets, a k-d tree), and how does health interact with it?",
        "Ties on the rounded distance vs the exact distance: which would you choose, and how would you confirm the spec in an OA where you can't ask?",
        "How would you test this program before submitting, with no hidden tests visible? (Write the sample as a test, then edge cases per rule.)",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `Scanner` / `BufferedReader` → `sys.stdin.read().splitlines()` reads everything at once (fast on HackerRank).
- Build output in a list and `sys.stdout.write("\\n".join(out) + "\\n")` once; thousands of `print` calls are slower.
- `line.split()` splits on any whitespace and drops empties; `command, *args = line.split()` unpacks the rest.
- `Integer.parseInt` → `int(text)`, which raises `ValueError` on `"1.5"` or `"abc"`: catch it and print `ERROR`.
- **`Math.round` rounds halves up; Python's `round()` rounds halves to even** (`round(2.5) == 2`). Use `math.floor(x + 0.5)` for half up.
- `math.radians`, `math.sin`, `math.atan2` match `Math.toRadians`, `Math.sin`, `Math.atan2`.
- Sort by several keys with a tuple: `sorted((distance, name) for ...)`.
""",
    "starter": '''import sys


def main() -> None:
    for line in sys.stdin.read().splitlines():
        parts = line.split()
        # REGISTER <region> <lat> <lon> <capacity>  -> OK / ERROR
        # SET_HEALTHZ <region> <true|false>         -> OK / ERROR


if __name__ == "__main__":
    main()
''',
    "solution": ROUTER_SOLUTION,
    "editorial": [
        """
**Idea:** a dict from region name to a small record, plus one function per command. Parse,
validate, then mutate: never change state before every check has passed.

**Steps:** read all lines; skip blanks; `command, *args = line.split()`. Dispatch through a dict
of `command -> (handler, argument count)`; a wrong count or unknown command prints `ERROR`.
Wrap the integer parsing in `try/except ValueError`. `REGISTER` checks the ranges, capacity and
that the name is new, then stores a record with `healthy=True`. `SET_HEALTHZ` checks the region
exists and the state is `true`/`false`. Collect outputs and write them once.

**Complexity:** O(1) per command.

**Pitfalls:** registering before validating everything; `bool("false")` is `True` (compare the
text); crashing on a malformed line instead of printing `ERROR`; forgetting that a failed
`REGISTER` must not register anything; printing nothing for a blank line vs printing
something (skip it).
""",
        """
**Idea:** implement the formula exactly as given, in radians, and round half up.

**Steps:** convert each angle with `math.radians`; compute `a` and `d = 2R·atan2(√a, √(1−a))`
with `R = 6371`; print `math.floor(d + 0.5)`.

**Complexity:** O(1).

**Pitfalls:** for exactly antipodal points, floating-point rounding can push `a` slightly above
1, and `math.sqrt(1 - a)` then raises `ValueError` (clamp with `min(1.0, a)`; if your parser
catches `ValueError`, this silently prints `ERROR`); forgetting the radians conversion; `round()` (half to even) instead of half up;
using `Δλ` where the formula needs `Δφ`; `int(d)` (truncates).
""",
        """
**Idea:** for each request, compute the distance to every healthy region, sort by
`(distance, name)`, and take the first one with spare capacity. The candidate list is the whole
sorted list, full regions included.

**Steps:** validate the coordinates; build `(round_half_up(haversine(...)), name)` for every
healthy region; `sorted` handles both the distance order and the alphabetical tie-break. Walk
the sorted list for the first region with `load < capacity`; increment its load and print
`name dist candidates...`, else `NONE 0 candidates...`.

**Complexity:** O(R log R) per request for R regions. The output itself lists every healthy
region, so you can't do better than O(R) per request with this output format.

**Pitfalls:** dropping full regions from the candidate list (they stay; only unhealthy ones
go); routing to an unhealthy region; forgetting to increment the load; tie-breaking by
registration order; printing the distance of the nearest candidate instead of the chosen one.
""",
    ],
    "tests": [
        TR(1, """
            result = _run('''
                REGISTER us-east-1 38 120 100
                REGISTER us-west-2 50 112 30
                SET_HEALTHZ us-west-2 false
                REGISTER eu-east-1 -10 15 0
            ''')
        """, ["OK", "OK", "OK", "ERROR"], label="example from the statement"),
        TR(1, """
            result = _run('''
                REGISTER a 90 180 1
                REGISTER b -90 -180 1
                REGISTER c 91 0 1
                REGISTER d 0 -181 1
                REGISTER e 0 0 -5
                REGISTER a 1 1 1
                SET_HEALTHZ zz true
                SET_HEALTHZ c false
                SET_HEALTHZ a false
                SET_HEALTHZ a true
                REGISTER c 0 0 1
            ''')
        """, ["OK", "OK", "ERROR", "ERROR", "ERROR", "ERROR", "ERROR", "ERROR", "OK", "OK", "OK"],
           label="range edges, duplicates, unknown regions; a failed REGISTER registers nothing"),
        TR(1, """
            result = _run('''
                REGISTER a 1 2
                REGISTER a x 2 3
                REGISTER a 1.5 2 3
                FOO a
                SET_HEALTHZ

                REGISTER a 1 2 3 4
                REGISTER   a   1   2   3
                SET_HEALTHZ a maybe
                SET_HEALTHZ a FALSE
            ''')
        """, ["ERROR", "ERROR", "ERROR", "ERROR", "ERROR", "ERROR", "OK", "ERROR", "OK"],
           label="malformed lines print ERROR and change nothing; blank lines are skipped"),
        TR(1, """
            lines = [f"REGISTER r{i} {i % 181 - 90} {i % 361 - 180} {i % 7}" for i in range(50_000)]
            out = _run("\\n".join(lines))
            result = [len(out), out.count("OK"), out[:3]]
        """, [50000, 42857, ["ERROR", "OK", "OK"]], label="50,000 registrations", time_limit_ms=4000),
        TR(2, """
            result = _run('''
                DISTANCE 0 0 0 0
                DISTANCE 0 0 0 1
                DISTANCE 0 0 0 180
                DISTANCE 51 0 49 2
                DISTANCE 90 0 -90 0
                DISTANCE 40 -74 52 0
                DISTANCE 12 -175 -12 5
            ''')
        """, ["0", "111", "20015", "264", "20015", "5612", "20015"],
           label="known distances, rounded half up; an exactly antipodal pair"),
        TR(2, """
            result = _run('''
                REGISTER a 10 10 5
                DISTANCE 10 10 10 10
                DISTANCE 1 2
                DISTANCE a 1 2 3
                REGISTER a 10 10 5
            ''')
        """, ["OK", "0", "ERROR", "ERROR", "ERROR"], label="mixed with part 1; malformed DISTANCE"),
        TR(2, """
            import math
            import random
            rng = random.Random(7)
            def ref(a, b, c, d):
                p1, p2 = math.radians(a), math.radians(c)
                x = math.sin(math.radians(c - a) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(d - b) / 2) ** 2
                return math.floor(2 * 6371 * math.atan2(math.sqrt(x), math.sqrt(1 - x)) + 0.5)
            pts = [(rng.randint(-90, 90), rng.randint(-180, 180), rng.randint(-90, 90), rng.randint(-180, 180)) for _ in range(300)]
            out = _run("\\n".join("DISTANCE %d %d %d %d" % p for p in pts))
            result = out == [str(ref(*p)) for p in pts]
        """, True, label="300 random pairs against the formula"),
        TR(3, """
            result = _run('''
                REGISTER us-east-1 0 0 1
                REGISTER ap-south-1 0 0 1
                ROUTE 0 0
                SET_HEALTHZ us-east-1 false
                ROUTE 0 0
            ''')
        """, ["OK", "OK", "ap-south-1 0 ap-south-1 us-east-1", "OK", "NONE 0 ap-south-1"],
           label="example from the statement"),
        TR(3, """
            result = _run('''
                ROUTE 0 0
                REGISTER far 0 90 2
                REGISTER near 0 10 1
                REGISTER mid 0 40 1
                ROUTE 0 0
                ROUTE 0 0
                ROUTE 0 0
                ROUTE 0 0
                ROUTE 0 0
                ROUTE 91 0
                ROUTE 0 -181
            ''')
        """, ["NONE 0", "OK", "OK", "OK",
              "near 1112 near mid far", "mid 4448 near mid far", "far 10008 near mid far",
              "far 10008 near mid far", "NONE 0 near mid far", "ERROR", "ERROR"],
           label="nearest with room wins; full regions stay candidates; invalid points"),
        TR(3, """
            result = _run('''
                REGISTER b 0 10 5
                REGISTER a 0 -10 5
                REGISTER c 10 0 5
                ROUTE 0 0
                SET_HEALTHZ a false
                ROUTE 0 0
                SET_HEALTHZ a true
                SET_HEALTHZ b false
                ROUTE 0 0
                REGISTER bad 0 0 0
                ROUTE 0 0
            ''')
        """, ["OK", "OK", "OK", "a 1112 a b c", "OK", "b 1112 b c", "OK", "OK", "a 1112 a c",
              "ERROR", "a 1112 a c"],
           label="equal distances tie-break by name; health toggles; failed REGISTER isn't routable"),
        TR(3, """
            lines = [f"REGISTER r{i:04d} {i % 181 - 90} {(i * 7) % 361 - 180} 3" for i in range(1000)]
            lines += [f"ROUTE {(i * 13) % 181 - 90} {(i * 29) % 361 - 180}" for i in range(1000)]
            out = _run("\\n".join(lines))
            routes = out[1000:]
            chosen = [line.split()[0] for line in routes]
            result = [len(routes), len(set(chosen)), max(chosen.count(c) for c in set(chosen)),
                      all(len(line.split()) == 1002 for line in routes)]
        """, [1000, 535, 3, True], label="1,000 regions, 1,000 requests (one is exactly antipodal to a region)",
           time_limit_ms=8000),
    ],
}

PROBLEMS = [ROUTER]


# ============================================================ merchant error-rate alerts
ALERTS_SOLUTION = '''from collections import Counter, defaultdict, deque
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


def get_alerts(transactions: list[str]) -> list[str]:
    windows: dict[str, MerchantWindow] = defaultdict(MerchantWindow)
    active: dict[str, set[int]] = defaultdict(set)       # merchant -> codes with an open alert
    events = []
    for line in transactions:
        timestamp, merchant, code, count = (part.strip() for part in line.split(","))
        timestamp, code, count = int(timestamp), int(code), int(count)
        window = windows[merchant]
        window.add(timestamp, code, count)
        window.expire(timestamp)
        open_codes = active[merchant]
        for alert_code in sorted(open_codes):              # copy: the set changes in the loop
            if not window.breached(alert_code):
                open_codes.discard(alert_code)
                events.append((timestamp, merchant, alert_code, "RESOLVE"))
        for error_code in list(window.failures):
            if error_code not in open_codes and window.breached(error_code):
                open_codes.add(error_code)
                events.append((timestamp, merchant, error_code, "TRIGGER"))
    events.sort()  # (timestamp, merchant, code, event type), all ascending
    return [f"{t},{kind},{merchant},{code}" for t, merchant, code, kind in events]
'''

ALERTS_BRUTE = '''
def _brute(lines):
    logs = [(int(t), m, int(c), int(n)) for t, m, c, n in (l.split(",") for l in lines)]
    active, events = set(), []
    for i, (t, m, _, _) in enumerate(logs):
        window = [x for x in logs[:i + 1] if x[1] == m and x[0] >= t - 29]
        ok = sum(n for _, _, c, n in window if c == 200)
        def breached(code):
            bad = sum(n for _, _, c, n in window if c == code)
            return bad >= 5 and bad * 100 > ok
        for code in sorted(c for mm, c in active if mm == m):
            if not breached(code):
                active.discard((m, code)); events.append((t, m, code, "RESOLVE"))
        for code in sorted({c for _, _, c, _ in window if c != 200}):
            if (m, code) not in active and breached(code):
                active.add((m, code)); events.append((t, m, code, "TRIGGER"))
    return [f"{t},{k},{m},{c}" for t, m, c, k in sorted(events)]
'''

ALERTS = {
    "id": "stripe-merchant-alerts",
    "title": "Merchant Error Alerts",
    "difficulty": "Medium",
    "category": "Stripe",
    "tags": ["sliding window", "hash map", "deque", "sorting", "state machine", "parsing"],
    "entry": "get_alerts",
    "mode": "script",
    "target_minutes": 60,
    "timeout": 30,
    "description": """
*Reported from a Stripe online assessment.*

You get a list of transaction logs, in timestamp order, and return the list of alerts they
cause. Each log is a string `timestamp,merchant_id,status_code,count`: `count` transactions for
that merchant finished with that status code at that second. Status `200` is a success;
**every other code is an error**.

All checks use a **30-second sliding window**: for a log at time `T`, the window holds that
merchant's logs with timestamps in `[T - 29, T]`, up to and including the current log.

```python
def get_alerts(transactions: list[str]) -> list[str]: ...
```

Each alert is `timestamp,event_type,merchant_id,status_code`. Return them sorted by
`(timestamp, merchant_id, status_code, event_type)`, all ascending (status codes compare as
numbers). Alerts are per `(merchant_id, status_code)` pair, and an alert that's still **active**
never triggers again.

**Part 1:** trigger when a merchant has **at least 5 failures with the same error code** in
the window.

```python
get_alerts(["10,merchant1,500,2", "10,merchant2,500,1", "15,merchant1,500,2",
            "20,merchant1,500,1", "20,merchant2,500,4"])
# ["20,TRIGGER,merchant1,500", "20,TRIGGER,merchant2,500"]
```

On each log, check every error code that merchant has in the window.
""",
    "parts": [
        {
            "title": "Five failures in 30 seconds",
            "description": """
Up to 100,000 logs. Without resolution (part 3), a triggered alert stays active.
""",
        },
        {
            "title": "Relative to success volume",
            "description": """
An alert now triggers only if **both** hold in the window:

1. at least 5 failures with that error code (part 1), and
2. those failures are **more than 1%** of the merchant's successful volume (the total `count`
   of its `200` logs in the same window). With no successes, any failures count as more than 1%.

```python
get_alerts(["10,merchant1,200,600", "12,merchant1,500,6",
            "15,merchant2,200,599", "16,merchant2,500,6"])
# ["16,TRIGGER,merchant2,500"]        6 / 600 is exactly 1%, not more; 6 / 599 is more
```

Compare in integers (`failures * 100 > successes`) rather than with floats.
""",
        },
        {
            "title": "Resolving alerts",
            "description": """
An active alert **resolves** at time `T` when a log for **that merchant** (any status code)
arrives at `T` and the window ending at `T` no longer meets the trigger conditions. Emit
`T,RESOLVE,merchant_id,status_code`. An alert only resolves when a log for its merchant is
processed. Once resolved, it can trigger again.

```python
get_alerts(["10,merchant1,500,6", "16,merchant2,500,6",
            "45,merchant1,200,1", "45,merchant2,200,1"])
# ["10,TRIGGER,merchant1,500", "16,TRIGGER,merchant2,500", "45,RESOLVE,merchant1,500"]
```

At 45, merchant1's window `[16, 45]` has no 500s left, so it resolves. merchant2's window
still holds its six 500s from time 16 (against one success), so its alert stays active.

Logs are processed one at a time in input order. If one log triggers an alert and a later log
with the same timestamp resolves it, emit both; the required sort puts `RESOLVE` before
`TRIGGER` at the same timestamp.
""",
        },
    ],
    "discussion": [
        "The logs now arrive as a never-ending stream. What do you keep in memory per merchant, and how do you drop merchants that go quiet?",
        "Logs can arrive up to 5 seconds late (out of order). How does the window change, and when is it safe to emit an alert?",
        "Your alert fires on 5 failures out of 6 total transactions at 3 a.m. How would you make it less noisy (minimum volume, a longer window, hysteresis between trigger and resolve thresholds)?",
        "How would you shard this across machines if one process can't keep up?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `line.split(",")` and `int(...)`; `a, b, c, d = parts` unpacks the four fields.
- `HashMap<String, Deque<...>>` → `defaultdict(deque)`; `ArrayDeque.pollFirst()` → `deque.popleft()`.
- `Counter` returns 0 for missing keys, so `failures[code]` needs no check (but delete codes at 0 if you iterate over it).
- Sort by several keys at once: tuples compare element by element, so `events.sort()` on
  `(timestamp, merchant, code, kind)` gives the required order. Keep the code an `int` so `404 < 1000`.
- Don't iterate over a set while removing from it: loop over `sorted(s)` or `list(s)`.
""",
    "starter": '''def get_alerts(transactions: list[str]) -> list[str]:
    pass
''',
    "solution": ALERTS_SOLUTION,
    "editorial": [
        """
**Idea:** per merchant, keep its logs from the last 30 seconds in a deque plus a running
failure count per error code. Each new log: add it, drop logs older than `T - 29` from the
front, then trigger any code that reaches 5 failures and isn't already active.

**Steps:** parse each line into `(t, merchant, code, count)`. `windows[merchant]` holds a deque
and a `Counter`. Add the log, then pop from the front while `logs[0].t <= T - 30`, subtracting
from the counter. For each error code in the counter with `>= 5` failures that isn't in
`active[merchant]`, add it and record `(T, merchant, code, "TRIGGER")`. Sort the events at the
end and format them.

**Complexity:** O(n log n) overall (each log is added and expired once; sorting the events).

**Pitfalls:** summing **log lines** instead of their **counts**; an off-by-one at the window
edge (`[T-29, T]`: a log at exactly `T - 30` is out); triggering again while active; mixing
error codes; sorting status codes as strings.
""",
        """
**Idea:** also keep the merchant's success total for the window (the `count` of `200` logs),
added and expired with the same deque. The condition becomes
`failures >= 5 and failures * 100 > successes`.

**Steps:** in `add` and `expire`, update `successes` for code 200 and `failures[code]`
otherwise. Put the check in one `breached(code)` method so parts 2 and 3 share it.

**Complexity:** unchanged.

**Pitfalls:** `failures / successes > 0.01` (divides by zero with no successes, and floats are
fragile at exactly 1%); counting successes across all time instead of the window; counting all
error codes together against the 1%.
""",
        """
**Idea:** alerts become a small state machine per `(merchant, code)`: inactive → TRIGGER →
active → RESOLVE → inactive. On each log for a merchant, first re-check that merchant's
**active** alerts (resolve those that no longer breach), then check for new triggers.

**Steps:** `active[merchant]` is a set of codes. After updating the window: for each active
code (iterate over a sorted copy), if `not breached(code)`, remove it and record a RESOLVE.
Then the trigger loop from part 1. The final sort orders RESOLVE before TRIGGER at equal
`(timestamp, merchant, code)`.

**Complexity:** O(n · k) where k is the number of distinct error codes per merchant (small),
plus the final sort.

**Pitfalls:** resolving only the code of the incoming log (a `200` log can resolve a `500`
alert); resolving alerts of merchants that had no log at `T`; modifying a set while iterating
over it; forgetting that a resolved alert may trigger again.
""",
    ],
    "tests": [
        T(1, """
            result = get_alerts(["10,merchant1,500,2", "10,merchant2,500,1", "15,merchant1,500,2",
                                 "20,merchant1,500,1", "20,merchant2,500,4"])
        """, ["20,TRIGGER,merchant1,500", "20,TRIGGER,merchant2,500"], label="example from the statement"),
        T(1, """
            result = get_alerts([f"{t},m,500,1" for t in range(1, 9)])
        """, ["5,TRIGGER,m,500"], label="no duplicate trigger while the alert is active"),
        T(1, """
            result = get_alerts(["0,m,500,4", "0,n,500,4", "29,m,500,1", "30,n,500,1"])
        """, ["29,TRIGGER,m,500"], label="window edge: [T-29, T] includes T-29, not T-30"),
        T(1, """
            result = get_alerts(["1,m,500,3", "2,m,503,3", "3,m,200,1", "4,m,404,4"])
        """, [], label="different error codes don't add up; 200s aren't failures"),
        T(1, """
            result = get_alerts(["6,c,1000,9", "7,b,503,5", "7,a,503,5", "7,a,500,5", "7,b,404,5"])
        """, ["6,TRIGGER,c,1000", "7,TRIGGER,a,500", "7,TRIGGER,a,503", "7,TRIGGER,b,404", "7,TRIGGER,b,503"],
           label="sorted by timestamp, merchant, then code as a number"),
        T(1, """
            # 100 merchants in turn, each logging 10 times a second for 100 seconds
            logs = [f"{i // 10},m{i // 1000},{500 + (i // 1000) % 3},1" for i in range(100_000)]
            out = get_alerts(logs)
            result = [len(out), out[:2], out[-1]]
        """, [100, ["0,TRIGGER,m0,500", "100,TRIGGER,m1,501"], "9900,TRIGGER,m99,500"], label="100,000 logs", time_limit_ms=4000),
        T(2, """
            result = get_alerts(["10,merchant1,200,600", "12,merchant1,500,6",
                                 "15,merchant2,200,599", "16,merchant2,500,6"])
        """, ["16,TRIGGER,merchant2,500"], label="example from the statement: exactly 1% isn't enough"),
        T(2, """
            result = get_alerts(["0,m,200,1000", "30,m,500,5",
                                 "40,n,200,1000", "50,n,500,10", "55,n,500,1"])
        """, ["30,TRIGGER,m,500", "55,TRIGGER,n,500"],
           label="successes outside the window don't count; 10 per 1000 is 1%, 11 is more"),
        T(2, """
            result = get_alerts(["1,m,200,499", "2,m,500,5", "3,n,200,500", "4,n,500,5"])
        """, ["2,TRIGGER,m,500"], label="5 failures vs 499 and 500 successes"),
        T(3, """
            result = get_alerts(["10,merchant1,500,6", "16,merchant2,500,6",
                                 "45,merchant1,200,1", "45,merchant2,200,1"])
        """, ["10,TRIGGER,merchant1,500", "16,TRIGGER,merchant2,500", "45,RESOLVE,merchant1,500"],
           label="example from the statement"),
        T(3, """
            result = get_alerts(["0,m,500,5", "40,m,500,5",
                                 "50,n,500,5", "81,n,200,1", "82,n,500,5"])
        """, ["0,TRIGGER,m,500", "50,TRIGGER,n,500", "81,RESOLVE,n,500", "82,TRIGGER,n,500"],
           label="still breached by newer failures: no resolve; resolve, then trigger again"),
        T(3, """
            result = get_alerts(["0,k,500,5", "1,k,200,1000", "5,p,500,5", "5,p,200,1000",
                                 "6,q,500,5", "6,q,503,5", "7,q,200,600"])
        """, ["0,TRIGGER,k,500", "1,RESOLVE,k,500", "5,RESOLVE,p,500", "5,TRIGGER,p,500",
              "6,TRIGGER,q,500", "6,TRIGGER,q,503", "7,RESOLVE,q,500", "7,RESOLVE,q,503"],
           label="a 200 resolves alerts; RESOLVE sorts before TRIGGER at the same time"),
        T(3, "import random\n" + ALERTS_BRUTE + textwrap.dedent('''
            rng = random.Random(3)
            ok = True
            for _ in range(300):
                t, logs = 0, []
                for _ in range(rng.randint(1, 25)):
                    t += rng.choice([0, 0, 1, 5, 12, 31])
                    code = rng.choice([200, 200, 500, 503])
                    logs.append(f"{t},{rng.choice('ab')},{code},{rng.randint(1, 4) if code != 200 else rng.randint(1, 600)}")
                ok = ok and get_alerts(logs) == _brute(logs)
            result = ok
        '''), True, label="randomized against recomputing every window from scratch"),
        T(3, """
            logs = [f"{t},m{t % 50},{(200, 500, 503)[t % 3]},{(t * 7) % 5 + 1}" for t in range(100_000)]
            out = get_alerts(logs)
            result = [len(out), sum(e.split(",")[1] == "RESOLVE" for e in out), out[:2]]
        """, [26661, 13327, ["2,TRIGGER,m2,503", "7,TRIGGER,m7,500"]], label="100,000 logs with triggers and resolves", time_limit_ms=4000),
    ],
}

PROBLEMS.append(ALERTS)


# ============================================================ fraud rings (shared device or card)
RINGS_SOLUTION = '''from collections import defaultdict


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
    """'customer:device[:card[:risk]]' -> (customer, device, card or None, risk or None)."""
    fields = [f.strip() for f in line.split(":")]
    customer, device = fields[0], fields[1]
    card = fields[2] if len(fields) > 2 else None
    risk = float(fields[3]) if len(fields) > 3 else None
    return customer, device, card, risk


def group_customers(transactions: list[str]) -> list[list[str]]:
    uf = UnionFind()
    first_user = {}   # ("device", id) or ("card", id) -> first customer seen with it
    for line in transactions:
        customer, device, card, _ = parse(line)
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


def ring_risks(transactions: list[str]) -> list[float]:
    risk = {}
    for line in transactions:
        customer, _, _, value = parse(line)
        risk[customer] = value                 # a customer's last entry wins
    scores = []
    for ring in group_customers(transactions):
        members = [risk[c] for c in ring if risk[c] != 0]   # removed after grouping
        if members:
            scores.append(round(sum(members) / len(members), 2))
    return sorted(scores, reverse=True)
'''

RINGS_BRUTE = '''
def _brute(lines):
    rows = [l.split(":") for l in lines]
    names = list(dict.fromkeys(r[0] for r in rows))
    keys, risk = {n: set() for n in names}, {}
    for r in rows:
        keys[r[0]] |= {("d", r[1]), ("c", r[2])}
        risk[r[0]] = float(r[3])
    rings = [{n} for n in names]
    merged = True
    while merged:
        merged = False
        for i in range(len(rings)):
            for j in range(i + 1, len(rings)):
                if set().union(*(keys[n] for n in rings[i])) & set().union(*(keys[n] for n in rings[j])):
                    rings[i] |= rings.pop(j)
                    merged = True
                    break
            if merged:
                break
    scores = []
    for ring in rings:
        live = [risk[n] for n in ring if risk[n] != 0]
        if live:
            scores.append(round(sum(live) / len(live), 2))
    return sorted(sorted(r) for r in rings), sorted(scores, reverse=True)
'''

RINGS = {
    "id": "stripe-fraud-rings",
    "title": "Fraud Rings",
    "difficulty": "Medium",
    "category": "Stripe",
    "tags": ["union find", "graph", "connected components", "hash map", "parsing", "sorting"],
    "entry": "fraud_rings",
    "mode": "script",
    "target_minutes": 45,
    "timeout": 30,
    "description": """
*Reported from a Stripe online assessment. Each part builds on the previous one.*

Find customers who are working together in a payment scam (a **fraud ring**). You get a
list of transactions `customer:device_id`. A customer can have several entries, with the
same or different devices.

Two customers are in the same ring if they used the same device. This is **transitive**: if B
shares a device with C, and B shares another device with D, then B, C and D are one ring.

```python
def fraud_rings(transactions: list[str]) -> list[list[str]]: ...
```

**Part 1:** return every ring (customers with no shared device are rings of one). Sort each
ring's names alphabetically; sort the rings by **size, largest first**, and ties by their
first name.

```python
fraud_rings(["A:d1", "B:d2", "C:d3", "D:d2", "B:d3"])
# [["B", "C", "D"], ["A"]]       B-C share d3, B-D share d2; nobody else uses d1
```
""",
    "parts": [
        {
            "title": "Rings by shared device",
            "description": """
Up to 100,000 transactions.
""",
        },
        {
            "title": "Largest ring, with credit cards",
            "description": """
Transactions now have a third field: `customer:device_id:credit_card_id`. A **shared card**
links customers exactly like a shared device (also transitively, and mixing the two:
A-B by device and B-C by card puts A, B and C in one ring). `fraud_rings` must handle both
formats. A device id and a card id that happen to be equal strings are **not** a link.

Add:

```python
def largest_ring(transactions: list[str]) -> int: ...   # 0 for no transactions

largest_ring(["A:d1:123", "B:d2:456", "C:d3:123", "D:d2:789", "E:d2:456"])
# 3       rings {A, C} (card 123) and {B, D, E} (device d2)
```
""",
        },
        {
            "title": "Risk per ring",
            "description": """
Transactions gain a fourth field: `customer:device_id:credit_card_id:risk_factor` (a
non-negative number). Add:

```python
def ring_risks(transactions: list[str]) -> list[float]: ...

ring_risks(["A:d1:123:90", "B:d2:456:50", "C:d3:123:0", "D:d2:789:100", "E:d2:456:30"])
# [90.0, 60.0]       {A, C}: C has risk 0, so (90) / 1;  {B, D, E}: (50 + 100 + 30) / 3
```

A ring's risk is the **average risk factor of its members**, but customers with risk
factor **0 are removed** from their ring first. Rings are formed before the removal, so a
removed customer can still be the link that joins others. A ring left with no members has
no risk and is left out. A customer's risk factor is the one on their **last** entry.
Round each average to 2 decimal places with `round(x, 2)`, and return the risks sorted
**highest first**.
""",
        },
    ],
    "discussion": [
        "Transactions keep arriving as a stream. How do you maintain rings incrementally, and why is union-find a good fit (and what can't it do)?",
        "A shared device in a coffee shop or a family card links unrelated people into one giant ring. How would you limit that (ignore keys with too many users, weight links)?",
        "Now customers can be removed (account closed). Why is deletion hard with union-find, and what would you do?",
        "The reported example put E on card 123 yet listed {A, C} and {B, D, E} as separate rings. Which rule would produce that, and how would you raise the discrepancy in an interview?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `line.split(":")` gives a list; `fields[2] if len(fields) > 2 else None` for optional fields.
- `Map<String, List<String>> m = new HashMap<>(); m.computeIfAbsent(k, ...)` → `defaultdict(list)`.
- Union-find needs no class library: two dicts (`parent`, `size`).
- Python's recursion limit is about 1,000: a recursive DFS or `find` on a 50,000-long chain
  raises `RecursionError`. Use a loop, or an explicit stack.
- Sort by several keys: `sorted(rings, key=lambda r: (-len(r), r[0]))`; `max(xs, default=0)`
  for an empty list.
- Tuple keys keep namespaces apart: `("device", "123") != ("card", "123")`.
""",
    "starter": '''def fraud_rings(transactions: list[str]) -> list[list[str]]:
    pass
''',
    "solution": RINGS_SOLUTION,
    "editorial": [
        """
**Idea:** customers are nodes; each device links all customers who used it. Rings are the
connected components. With union-find you never build the edges: remember the **first
customer** seen for each device, and union every later user of that device with them.

**Steps:** parse each line; `uf.add(customer)`; if the device is in `first_user`, union with
that customer, else record it. Then group customers by `find(customer)`, sort each group,
and sort groups by `(-len, first name)`.

**Complexity:** O(n α(n)) for the unions plus O(n log n) for sorting.

**Pitfalls:** linking only consecutive transactions; forgetting a customer with several
entries (add every customer, even one with no shared device); a recursive `find` or DFS on
a long chain (`RecursionError` in Python); returning sets (not JSON-like, unordered).
""",
        """
**Idea:** a card is just another key. Union through `("device", id)` and `("card", id)` keys
in the same loop; the tuple keeps a device `"123"` apart from a card `"123"`.

**Steps:** extend `parse` to return an optional card; loop over both keys. `largest_ring`
is `max(len(ring) for ring in groups, default=0)`.

**Complexity:** unchanged.

**Pitfalls:** grouping by device and by card separately and returning the larger of the two
answers (misses rings that mix both links); one dict for devices and cards together with
raw ids (false links).
""",
        """
**Idea:** group exactly as before, then score each ring: average the risk factors of the
members whose risk isn't 0.

**Steps:** a dict `risk[customer]` from each line (last entry wins). For each ring, the
non-zero risks; skip the ring if none; else `round(sum / count, 2)`. Sort descending.

**Complexity:** O(n log n).

**Pitfalls:** removing zero-risk customers before grouping (a removed customer can be the
only link between two halves of a ring); dividing by the ring's original size; dividing by
zero when every member is removed; sorting rings by size instead of by risk.
""",
    ],
    "tests": [
        T(1, """
            result = fraud_rings(["A:d1", "B:d2", "C:d3", "D:d2", "B:d3"])
        """, [["B", "C", "D"], ["A"]], label="example from the statement"),
        T(1, """
            result = fraud_rings(["A:d1", "A:d2", "B:d2", "X:d9", "X:d9"])
        """, [["A", "B"], ["X"]], label="customers with several entries"),
        T(1, """
            result = fraud_rings(["A:d1", "B:d2", "C:d3", "D:d4", "B:d1", "C:d4", "D:d2"])
        """, [["A", "B", "C", "D"]], label="links that only join up later (A-B, B-D, D-C)"),
        T(1, """
            result = fraud_rings(["Z:z", "Y:y", "M:m", "N:m", "K:k", "L:k"])
        """, [["K", "L"], ["M", "N"], ["Y"], ["Z"]], label="order: largest first, ties by first name"),
        T(1, """
            result = fraud_rings([])
        """, [], label="no transactions"),
        T(1, """
            logs = []
            for i in range(50_000):          # c0-c1 share d1, c1-c2 share d2, ...: one long chain
                logs += [f"c{i}:d{i}", f"c{i}:d{i + 1}"]
            rings = fraud_rings(logs)
            result = [len(rings), len(rings[0]), rings[0][:3]]
        """, [1, 50_000, ["c0", "c1", "c10"]], label="100,000 transactions in one 50,000-long chain", time_limit_ms=4000),
        T(2, """
            t = ["A:d1:123", "B:d2:456", "C:d3:123", "D:d2:789", "E:d2:456"]
            result = [largest_ring(t), fraud_rings(t)]
        """, [3, [["B", "D", "E"], ["A", "C"]]], label="example from the statement"),
        T(2, """
            result = largest_ring(["A:d1:123", "B:d2:456", "C:d3:123", "D:d2:789", "E:d2:123"])
        """, 5, label="the reported example: E's card 123 links {A, C} and {B, D, E} into one ring"),
        T(2, """
            t = ["A:d1:c1", "B:d2:c1", "C:d2:c2", "D:d3:c9"]
            result = [largest_ring(t), fraud_rings(t)]
        """, [3, [["A", "B", "C"], ["D"]]], label="mixed links: A-B by card, B-C by device"),
        T(2, """
            t = ["A:7:100", "B:100:8"]
            result = [largest_ring(t), fraud_rings(t)]
        """, [1, [["A"], ["B"]]], label="device '100' and card '100' are different things"),
        T(2, """
            result = largest_ring([])
        """, 0, label="no transactions"),
        T(2, """
            logs = [f"c{i}:d{i % 30_000}:k{(i * 7) % 45_000}" for i in range(100_000)]
            rings = fraud_rings(logs)
            result = [largest_ring(logs), len(rings), rings[-1]]
        """, [7, 15_000, ["c14999", "c29999", "c44999", "c59999", "c74999", "c89999"]], label="100,000 transactions", time_limit_ms=4000),
        T(3, """
            result = ring_risks(["A:d1:123:90", "B:d2:456:50", "C:d3:123:0", "D:d2:789:100", "E:d2:456:30"])
        """, [90.0, 60.0], label="example from the statement"),
        T(3, """
            result = ring_risks(["A:d1:c1:10", "B:d1:c2:0", "C:d2:c2:20"])
        """, [15.0], label="a removed customer still links the ring (removal is after grouping)"),
        T(3, """
            result = ring_risks(["A:d1:c1:0", "B:d1:c2:0", "C:d9:c9:40"])
        """, [40.0], label="a ring with only zero-risk members has no risk"),
        T(3, """
            result = ring_risks(["A:d1:c1:10", "B:d1:c2:10", "C:d1:c3:15", "D:d5:c5:2.5"])
        """, [11.67, 2.5], label="averages rounded to 2 places; decimal risk factors"),
        T(3, """
            result = ring_risks(["A:d1:c1:50", "B:d2:c2:20", "A:d3:c3:70"])
        """, [70.0, 20.0], label="a customer's last entry gives their risk factor"),
        T(3, "import random\n" + RINGS_BRUTE + textwrap.dedent('''
            rng = random.Random(5)
            ok = True
            for _ in range(300):
                n = rng.randint(1, 12)
                logs = [f"{rng.choice('ABCDEFGH')}:d{rng.randint(1, 8)}:{rng.randint(1, 8)}:{rng.choice([0, 0, 10, 25, 40, 99])}"
                        for _ in range(n)]
                rings, risks = _brute(logs)
                ok = ok and sorted(fraud_rings(logs)) == rings and ring_risks(logs) == risks
            result = ok
        '''), True, label="randomized against merging rings by brute force"),
        T(3, """
            logs = [f"c{i % 60_000}:d{i % 25_000}:k{(i * 13) % 40_000}:{i % 7}" for i in range(100_000)]
            risks = ring_risks(logs)
            result = [len(risks), risks[:3], risks[-1]]
        """, [5000, [3.8, 3.8, 3.8], 3.2], label="100,000 transactions", time_limit_ms=4000),
    ],
}

PROBLEMS.append(RINGS)


# ============================================================ card range obfuscation (BIN gaps)
CARDS_SOLUTION = '''import heapq

UNKNOWN = "unknown"
CARD_LENGTH = 16


def bin_range(bin_value: int) -> tuple[int, int]:
    """All 16-digit card numbers starting with the BIN, as a closed range."""
    span = 10 ** (CARD_LENGTH - len(str(bin_value)))   # never hard-code 10**10
    start = bin_value * span
    return start, start + span - 1


def fill_card_ranges(bin_value: int, intervals: list[tuple]) -> list[tuple]:
    lo, hi = bin_range(bin_value)
    clipped = []
    for order, (start, end, brand) in enumerate(intervals):
        start, end = max(start, lo), min(end, hi)
        if start <= end:                                   # wholly outside: dropped
            clipped.append((start, end, order, brand))
    clipped.sort()

    # Sweep left to right. Among the intervals covering the current point, the one that came
    # latest in the input wins: a max-heap on input order, with ended intervals removed lazily.
    pieces = []                                            # [start, end, order, brand]
    active = []                                            # (-order, end, brand)
    i, x = 0, lo
    while x <= hi:
        while i < len(clipped) and clipped[i][0] <= x:
            start, end, order, brand = clipped[i]
            heapq.heappush(active, (-order, end, brand))
            i += 1
        while active and active[0][1] < x:
            heapq.heappop(active)
        next_start = clipped[i][0] if i < len(clipped) else hi + 1
        if active:
            neg_order, end, brand = active[0]
            order, end = -neg_order, min(end, next_start - 1)
        else:
            order, end, brand = None, next_start - 1, UNKNOWN
        if pieces and order is not None and pieces[-1][2] == order:
            pieces[-1][1] = end                            # same interval, split by a loser
        else:
            pieces.append([x, end, order, brand])
        x = end + 1
    return [(start, end, brand) for start, end, _, brand in pieces]
'''

CARDS_BRUTE = '''
def _brute(bin_value, intervals, width=60):
    span = 10 ** (16 - len(str(bin_value)))
    lo, hi = bin_value * span, bin_value * span + span - 1
    owner = {}
    for order, (s, e, b) in enumerate(intervals):
        for p in range(max(s, lo), min(e, hi) + 1):
            owner[p] = (order, b)
    runs = []
    for p in range(lo, lo + width):
        key = owner.get(p)
        if runs and runs[-1][2] == key:
            runs[-1][1] = p
        else:
            runs.append([p, p, key])
    if runs[-1][2] is None:
        runs[-1][1] = hi
    else:
        runs.append([lo + width, hi, None])
    return [[s, e, k[1] if k else "unknown"] for s, e, k in runs]
'''

CARDS = {
    "id": "stripe-card-ranges",
    "title": "Card Range Obfuscation",
    "difficulty": "Medium",
    "category": "Stripe",
    "tags": ["intervals", "sorting", "sweep line", "heap", "off-by-one"],
    "entry": "fill_card_ranges",
    "mode": "script",
    "target_minutes": 60,
    "timeout": 30,
    "description": """
*Reported from Stripe online assessments (2024–2026): one problem in 4 parts, about 90 minutes,
graded on hidden tests.*

A **BIN** (bank identification number) is the start of a card number. A BIN's **range** is every
16-digit card number that starts with it: BIN `424242` covers `4242420000000000` to
`4242429999999999`, inclusive. Stripe's card metadata maps sub-ranges of a BIN to card brands,
but the mapping has gaps, and fraudsters can enumerate card numbers in an unmapped gap. Fill
every gap with the brand `"unknown"`.

```python
def fill_card_ranges(bin_value: int, intervals: list[tuple]) -> list[tuple]: ...
```

Each interval is `(start, end, brand)`: full card numbers, **closed** (`end` is included).
Return `(start, end, brand)` tuples (lists are fine too) that are sorted, don't overlap, and
cover the BIN's whole range exactly. Input intervals keep their brand.

**Part 1:** one 6-digit BIN; the intervals are sorted by `start`, don't overlap, and lie inside
the range. There may be none.

```python
fill_card_ranges(424242, [(4242420000000000, 4242421000000000, "VISA"),
                          (4242423000000000, 4242425000000000, "MASTERCARD")])
# [(4242420000000000, 4242421000000000, "VISA"),
#  (4242421000000001, 4242422999999999, "unknown"),
#  (4242423000000000, 4242425000000000, "MASTERCARD"),
#  (4242425000000001, 4242429999999999, "unknown")]
```

Intervals that touch (`end + 1 == next start`) have no gap between them. Two neighbouring
intervals with the same brand stay separate.
""",
    "parts": [
        {
            "title": "Fill the gaps",
            "description": """
Up to 100,000 intervals.
""",
        },
        {
            "title": "Unsorted input",
            "description": """
The intervals now arrive in **any order** (still not overlapping, still inside the range).
The output must still be sorted by `start`.
""",
        },
        {
            "title": "Any BIN length, out-of-range intervals",
            "description": """
1. The BIN can have **6 or 8 digits** (handle any length from 1 to 15). Card numbers stay
   16 digits, so BIN `42424242` covers `4242424200000000` to `4242424299999999`.
2. Intervals may run **past the BIN's range** on either side. Clip them to the range, and drop
   an interval that lies entirely outside it.

```python
fill_card_ranges(42424242, [(4242424100000000, 4242424200000099, "AMEX")])
# [(4242424200000000, 4242424200000099, "AMEX"),
#  (4242424200000100, 4242424299999999, "unknown")]
```
""",
        },
        {
            "title": "Overlapping intervals",
            "description": """
Intervals may now **overlap**. Where they do, the interval that comes **later in the input
list** wins (last writer wins), and the earlier one keeps only the parts it alone covers, which
can split it in two. Still up to 100,000 intervals, so comparing every pair is too slow.

```python
fill_card_ranges(424242, [(4242420000000000, 4242420000000999, "VISA"),
                          (4242420000000300, 4242420000000399, "MASTERCARD")])
# [(4242420000000000, 4242420000000299, "VISA"),
#  (4242420000000300, 4242420000000399, "MASTERCARD"),
#  (4242420000000400, 4242420000000999, "VISA"),
#  (4242420000001000, 4242429999999999, "unknown")]
```

The two VISA pieces come from one interval but aren't adjacent, so they stay separate.
""",
        },
    ],
    "discussion": [
        "Some versions of this question reject overlapping input instead of resolving it. How would you detect overlaps, and what would you return?",
        "A reported variant also merges contiguous intervals of the same brand. Where does that step go, and does it change any earlier test?",
        "The brand table changes daily and serves millions of lookups. How would you answer 'which brand is card number X?' quickly (bisect on the filled starts)?",
        "Why does leaving gaps in a BIN map help card-testing fraud, and what else would you rate-limit?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- Python ints never overflow, so `bin_value * 10 ** 10` is exact; no `long` needed.
- `len(str(bin_value))` gives the digit count. `10 ** k` is exponentiation (`^` is XOR).
- `sorted(intervals)` sorts tuples by `start`, then `end`, then brand.
- `PriorityQueue` → `heapq` (a min-heap): push `(-order, ...)` for "largest order first".
  There's no `remove`: leave stale entries and pop them when they reach the top.
- `enumerate(intervals)` gives each interval its input position, the "later wins" tie-break.
""",
    "starter": '''def fill_card_ranges(bin_value: int, intervals: list[tuple]) -> list[tuple]:
    pass
''',
    "solution": CARDS_SOLUTION,
    "editorial": [
        """
**Idea:** walk the sorted intervals with a `cursor`, the first card number not yet covered.
Before each interval, a gap `[cursor, start - 1]` becomes `"unknown"`; then the interval itself;
then `cursor = end + 1`. After the loop, `[cursor, bin_end]` is the last gap if it's non-empty.

**Steps:** `span = 10 ** (16 - 6)`; `lo = bin_value * span`; `hi = lo + span - 1`. Loop as
above. Empty input gives the single interval `(lo, hi, "unknown")` from the after-loop check.

**Complexity:** O(n) time, O(n) output.

**Pitfalls:** `cursor = end` instead of `end + 1` (adds an empty or one-card gap between
touching intervals); forgetting the gap after the last interval; `hi = lo + span` (one past the
range); treating `end` as exclusive.
""",
        """
**Idea:** sort first. With no overlaps, sorting by `start` puts the intervals in the order the
cursor walk needs.

**Steps:** `for start, end, brand in sorted(intervals):` and the same walk.

**Complexity:** O(n log n).

**Pitfalls:** sorting by brand or by end; sorting the output instead of the input (the gaps
are computed in the wrong order).
""",
        """
**Idea:** compute the span from the BIN's length, and clip before the walk:
`start = max(start, lo)`, `end = min(end, hi)`, and skip the interval if `start > end`.

**Steps:** `span = 10 ** (16 - len(str(bin_value)))`. Clip, skip, then part 2's walk.

**Complexity:** unchanged.

**Pitfalls:** a hard-coded `10 ** 10` (every 8-digit test fails); clipping only one side;
keeping an interval that is entirely outside (clipping makes `start > end`).
""",
        """
**Idea:** "later wins" means each point belongs to the **latest** interval covering it. Sweep
the card numbers left to right, jumping between boundaries. Keep the covering intervals in a
max-heap by input order; the top owns the current stretch until it ends or a new interval
starts.

**Steps:** sort the clipped intervals by start, each tagged with its input index. At point
`x`: push every interval with `start <= x`; pop tops that ended before `x` (lazy deletion);
the stretch ends at `min(top.end, next_start - 1)`, or at `next_start - 1` as `"unknown"` if the
heap is empty. If the stretch has the same owner as the previous piece, extend that piece
(a losing interval ending inside the winner splits it otherwise). Continue from `end + 1`.

**Complexity:** O(n log n): at most 2n + 1 stretches, each with heap operations.

**Pitfalls:** the article this question comes from posts a solution that clips each interval to
start after the previous one (`if s < cursor: s = cursor`): the **earlier-starting** interval
wins, not the later one, so it fails a later interval nested inside an earlier one. Painting
intervals one by one over a list is O(n²) and times out at 100,000.
""",
    ],
    "tests": [
        T(1, """
            result = [list(r) for r in fill_card_ranges(424242, [
                (4242420000000000, 4242421000000000, "VISA"),
                (4242423000000000, 4242425000000000, "MASTERCARD")])]
        """, [[4242420000000000, 4242421000000000, "VISA"],
              [4242421000000001, 4242422999999999, "unknown"],
              [4242423000000000, 4242425000000000, "MASTERCARD"],
              [4242425000000001, 4242429999999999, "unknown"]], label="example from the statement"),
        T(1, """
            result = [list(r) for r in fill_card_ranges(424242, [
                (4242420000000000, 4242424999999999, "VISA"),
                (4242425000000000, 4242425999999999, "VISA"),
                (4242426000000000, 4242429999999999, "AMEX")])]
        """, [[4242420000000000, 4242424999999999, "VISA"],
              [4242425000000000, 4242425999999999, "VISA"],
              [4242426000000000, 4242429999999999, "AMEX"]],
           label="touching intervals: no gap; same-brand neighbours stay separate"),
        T(1, """
            result = [list(r) for r in fill_card_ranges(424242, [])]
        """, [[4242420000000000, 4242429999999999, "unknown"]], label="no intervals"),
        T(1, """
            result = [list(r) for r in fill_card_ranges(424242, [
                (4242420000000000, 4242420000000000, "AMEX"),
                (4242420000000002, 4242420000000002, "VISA"),
                (4242429999999999, 4242429999999999, "JCB")])]
        """, [[4242420000000000, 4242420000000000, "AMEX"],
              [4242420000000001, 4242420000000001, "unknown"],
              [4242420000000002, 4242420000000002, "VISA"],
              [4242420000000003, 4242429999999998, "unknown"],
              [4242429999999999, 4242429999999999, "JCB"]], label="one-card intervals and gaps, at both ends"),
        T(1, """
            lo = 4242420000000000
            ivs = [(lo + 20 * i + 5, lo + 20 * i + 14, "VISA" if i % 2 else "MC") for i in range(100_000)]
            out = fill_card_ranges(424242, ivs)
            result = [len(out), [list(r) for r in out[:3]], list(out[-1])]
        """, [200001, [[4242420000000000, 4242420000000004, "unknown"], [4242420000000005, 4242420000000014, "MC"], [4242420000000015, 4242420000000024, "unknown"]], [4242420001999995, 4242429999999999, "unknown"]], label="100,000 intervals", time_limit_ms=4000),
        T(2, """
            result = [list(r) for r in fill_card_ranges(424242, [
                (4242423000000000, 4242425000000000, "MASTERCARD"),
                (4242420000000000, 4242421000000000, "VISA")])]
        """, [[4242420000000000, 4242421000000000, "VISA"],
              [4242421000000001, 4242422999999999, "unknown"],
              [4242423000000000, 4242425000000000, "MASTERCARD"],
              [4242425000000001, 4242429999999999, "unknown"]], label="the example, reversed"),
        T(2, """
            result = [list(r) for r in fill_card_ranges(424242, [
                (4242428000000000, 4242429999999999, "DISCOVER"),
                (4242420000000500, 4242420000000999, "VISA"),
                (4242421000000000, 4242421999999999, "AMEX")])]
        """, [[4242420000000000, 4242420000000499, "unknown"],
              [4242420000000500, 4242420000000999, "VISA"],
              [4242420000001000, 4242420999999999, "unknown"],
              [4242421000000000, 4242421999999999, "AMEX"],
              [4242422000000000, 4242427999999999, "unknown"],
              [4242428000000000, 4242429999999999, "DISCOVER"]], label="shuffled, gap at the start"),
        T(2, """
            import random
            lo = 4242420000000000
            ivs = [(lo + 20 * i + 5, lo + 20 * i + 14 + (i % 3) * 5, "B%d" % (i % 4)) for i in range(100_000)]
            random.Random(1).shuffle(ivs)
            out = fill_card_ranges(424242, ivs)
            result = [len(out), [list(r) for r in out[:3]], list(out[-1])]
        """, [166668, [[4242420000000000, 4242420000000004, "unknown"], [4242420000000005, 4242420000000014, "B0"], [4242420000000015, 4242420000000024, "unknown"]], [4242420001999995, 4242429999999999, "unknown"]], label="100,000 shuffled intervals", time_limit_ms=4000),
        T(3, """
            result = [list(r) for r in fill_card_ranges(42424242, [(4242424100000000, 4242424200000099, "AMEX")])]
        """, [[4242424200000000, 4242424200000099, "AMEX"],
              [4242424200000100, 4242424299999999, "unknown"]], label="example from the statement: 8-digit BIN, clipped start"),
        T(3, """
            result = [list(r) for r in fill_card_ranges(51234567, [
                (5123456750000000, 5123456750000000, "MC"),
                (5123456700000000, 5123456709999999, "VISA")])]
        """, [[5123456700000000, 5123456709999999, "VISA"],
              [5123456710000000, 5123456749999999, "unknown"],
              [5123456750000000, 5123456750000000, "MC"],
              [5123456750000001, 5123456799999999, "unknown"]], label="8-digit BIN: span is 10**8"),
        T(3, """
            result = [list(r) for r in fill_card_ranges(4242424, [])]
        """, [[4242424000000000, 4242424999999999, "unknown"]], label="7-digit BIN: derive the span from the length"),
        T(3, """
            result = [list(r) for r in fill_card_ranges(424242, [
                (4242410000000000, 4242419999999999, "VISA"),
                (4242429000000000, 4242439999999999, "AMEX"),
                (4242430000000000, 4242430000000005, "MC"),
                (4242300000000000, 4242420000000000, "JCB")])]
        """, [[4242420000000000, 4242420000000000, "JCB"],
              [4242420000000001, 4242428999999999, "unknown"],
              [4242429000000000, 4242429999999999, "AMEX"]],
           label="clipped on both sides; intervals entirely outside dropped"),
        T(4, """
            result = [list(r) for r in fill_card_ranges(424242, [
                (4242420000000000, 4242420000000999, "VISA"),
                (4242420000000300, 4242420000000399, "MASTERCARD")])]
        """, [[4242420000000000, 4242420000000299, "VISA"],
              [4242420000000300, 4242420000000399, "MASTERCARD"],
              [4242420000000400, 4242420000000999, "VISA"],
              [4242420000001000, 4242429999999999, "unknown"]], label="example from the statement: later interval nested inside"),
        T(4, """
            result = [list(r) for r in fill_card_ranges(424242, [
                (4242420000000000, 4242420000000599, "VISA"),
                (4242420000000400, 4242420000000799, "MC")])]
        """, [[4242420000000000, 4242420000000399, "VISA"],
              [4242420000000400, 4242420000000799, "MC"],
              [4242420000000800, 4242429999999999, "unknown"]], label="partial overlap: the later one takes the overlap"),
        T(4, """
            result = [list(r) for r in fill_card_ranges(424242, [
                (4242420000000003, 4242420000000005, "MC"),
                (4242420000000000, 4242420000000009, "VISA"),
                (4242420000000000, 4242420000000009, "AMEX")])]
        """, [[4242420000000000, 4242420000000009, "AMEX"],
              [4242420000000010, 4242429999999999, "unknown"]],
           label="earlier intervals completely covered disappear; duplicates: last one wins"),
        T(4, """
            result = [list(r) for r in fill_card_ranges(424242, [
                (4242420000000000, 4242420000000009, "A"),
                (4242420000000002, 4242420000000003, "B"),
                (4242420000000005, 4242420000000009, "C"),
                (4242420000000000, 4242420000000006, "D")])]
        """, [[4242420000000000, 4242420000000006, "D"],
              [4242420000000007, 4242420000000009, "C"],
              [4242420000000010, 4242429999999999, "unknown"]], label="input order decides, not start"),
        T(4, "import random\n" + CARDS_BRUTE + textwrap.dedent('''
            rng = random.Random(11)
            ok = True
            for _ in range(400):
                lo = 42424242 * 10 ** 8
                ivs = []
                for _ in range(rng.randint(0, 7)):
                    s = lo + rng.randint(-5, 45)
                    ivs.append((s, s + rng.randint(0, 12), rng.choice("VMA")))
                ok = ok and [list(r) for r in fill_card_ranges(42424242, ivs)] == _brute(42424242, ivs)
            result = ok
        '''), True, label="randomized against painting every card number"),
        T(4, """
            import random
            rng = random.Random(2)
            lo = 4242420000000000
            ivs = []
            for i in range(100_000):
                s = lo + rng.randint(0, 10**9)
                ivs.append((s, s + rng.randint(0, 10**5), "B%d" % (i % 5)))
            out = fill_card_ranges(424242, ivs)
            ok = all(a[1] + 1 == b[0] for a, b in zip(out, out[1:])) and out[0][0] == lo and out[-1][1] == lo + 10**10 - 1
            result = [len(out), ok, list(out[0]), list(out[-2])]
        """, [39450, True, [4242420000000000, 4242420000011265, "unknown"], [4242421000060579, 4242421000074679, "B0"]], label="100,000 overlapping intervals", time_limit_ms=6000),
    ],
}

PROBLEMS.append(CARDS)
