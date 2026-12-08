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


def detect_incidents(logs: list[str]) -> list[str]:
    windows: dict[str, MerchantWindow] = defaultdict(MerchantWindow)
    active: dict[str, set[int]] = defaultdict(set)       # merchant -> codes with an open alert
    events = []
    for line in logs:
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
    "title": "Incident Monitor",
    "difficulty": "Medium",
    "category": "Stripe",
    "tags": ["sliding window", "hash map", "deque", "sorting", "state machine", "parsing"],
    "entry": "detect_incidents",
    "mode": "script",
    "target_minutes": 60,
    "timeout": 30,
    "description": """
*The Stripe online assessment "Incident Monitor", from the reported statement.*

At Stripe we monitor millions of transactions hourly. Analyse a list of transaction logs,
detect error spikes, and emit alert events when an incident is likely in progress.

```python
def detect_incidents(logs: list[str]) -> list[str]: ...
```

**Input:** each log is `timestamp,merchant_id,status_code,count`:

- `timestamp`: an integer number of seconds.
- `status_code`: `200` (a **successful** transaction), `4xx` such as 400, 404, 429 (client
  errors) or `5xx` such as 500, 503 (server errors). Every code except 200 is an error.
- `count`: how many times that outcome was seen for that merchant in that second.

The input is always valid, **sorted by timestamp**, and has no duplicate
`(timestamp, merchant_id, status_code)` entries.

**Sliding window:** evaluate every log as it arrives, over a **30-second window**: for a log
at time `T`, the logs with timestamps in `[T - 29, T]`, inclusive on both ends.

**Alerts** belong to a `(merchant_id, status_code)` pair, so a merchant can have several active
alerts, one per error code. **De-duplication:** while an alert is active (not resolved), don't
trigger it again, even if its conditions still hold.

**Output:** every alert event, as `timestamp,event_type,merchant_id,status_code`, where
`event_type` is `TRIGGER` (conditions first met for the pair) or `RESOLVE` (a triggered alert's
conditions no longer met). Sort by `(timestamp, merchant_id, status_code, event_type)`, all
ascending, so `RESOLVE` comes before `TRIGGER`.

```python
detect_incidents(["10,merchant1,500,2", "10,merchant2,500,1", "15,merchant1,500,2",
            "20,merchant1,500,1", "20,merchant2,500,4"])
# ["20,TRIGGER,merchant1,500", "20,TRIGGER,merchant2,500"]
```

**Part 1:** trigger an alert when a merchant has **at least 5 failures with the same error
code** in the window. (Check every error code that merchant has in the window.)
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
2. **impact:** those failures are **more than 1%** of the merchant's successful volume (the
   total `count` of its `200` logs) in the same window. With no successes, any failures are
   more than 1%.

```python
detect_incidents(["10,merchant1,200,600", "12,merchant1,500,6",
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
detect_incidents(["10,merchant1,500,6", "16,merchant2,500,6",
            "45,merchant1,200,1", "45,merchant2,200,1"])
# ["10,TRIGGER,merchant1,500", "16,TRIGGER,merchant2,500", "45,RESOLVE,merchant1,500"]
```

At 45, merchant1's window `[16, 45]` has no 500s left, so it resolves. merchant2's window
still holds its six 500s from time 16 (against one success), so its alert stays active.

Process logs one at a time in input order. If one log triggers an alert and a later log at the
same timestamp (another status code) resolves it, emit both; the sort puts `RESOLVE` first.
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
  `(timestamp, merchant, code, kind)` gives the required order. Convert the code with `int`.
- Don't iterate over a set while removing from it: loop over `sorted(s)` or `list(s)`.
""",
    "starter": '''def detect_incidents(logs: list[str]) -> list[str]:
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
            result = detect_incidents(["10,merchant1,500,2", "10,merchant2,500,1", "15,merchant1,500,2",
                                 "20,merchant1,500,1", "20,merchant2,500,4"])
        """, ["20,TRIGGER,merchant1,500", "20,TRIGGER,merchant2,500"], label="example from the statement"),
        T(1, """
            result = detect_incidents([f"{t},m,500,1" for t in range(1, 9)])
        """, ["5,TRIGGER,m,500"], label="no duplicate trigger while the alert is active"),
        T(1, """
            result = detect_incidents(["0,m,500,4", "0,n,500,4", "29,m,500,1", "30,n,500,1"])
        """, ["29,TRIGGER,m,500"], label="window edge: [T-29, T] includes T-29, not T-30"),
        T(1, """
            result = detect_incidents(["1,m,500,3", "2,m,503,3", "3,m,200,1", "4,m,404,4"])
        """, [], label="different error codes don't add up; 200s aren't failures"),
        T(1, """
            result = detect_incidents(["6,c,429,9", "7,b,503,5", "7,a,503,5", "7,a,500,5", "7,b,404,5"])
        """, ["6,TRIGGER,c,429", "7,TRIGGER,a,500", "7,TRIGGER,a,503", "7,TRIGGER,b,404", "7,TRIGGER,b,503"],
           label="sorted by timestamp, merchant, then code"),
        T(1, """
            # 100 merchants in turn, each logging 10 error codes a second for 100 seconds
            codes = (400, 401, 403, 404, 409, 429, 500, 502, 503, 504)
            logs = [f"{i // 10},m{i // 1000},{codes[i % 10]},1" for i in range(100_000)]
            out = detect_incidents(logs)
            result = [len(out), out[:2], out[-1]]
        """, [1000, ["4,TRIGGER,m0,400", "4,TRIGGER,m0,401"], "9904,TRIGGER,m99,504"], label="100,000 logs", time_limit_ms=4000),
        T(2, """
            result = detect_incidents(["10,merchant1,200,600", "12,merchant1,500,6",
                                 "15,merchant2,200,599", "16,merchant2,500,6"])
        """, ["16,TRIGGER,merchant2,500"], label="example from the statement: exactly 1% isn't enough"),
        T(2, """
            result = detect_incidents(["0,m,200,1000", "30,m,500,5",
                                 "40,n,200,1000", "50,n,500,10", "55,n,500,1"])
        """, ["30,TRIGGER,m,500", "55,TRIGGER,n,500"],
           label="successes outside the window don't count; 10 per 1000 is 1%, 11 is more"),
        T(2, """
            result = detect_incidents(["1,m,200,499", "2,m,500,5", "3,n,200,500", "4,n,500,5"])
        """, ["2,TRIGGER,m,500"], label="5 failures vs 499 and 500 successes"),
        T(3, """
            result = detect_incidents(["10,merchant1,500,6", "16,merchant2,500,6",
                                 "45,merchant1,200,1", "45,merchant2,200,1"])
        """, ["10,TRIGGER,merchant1,500", "16,TRIGGER,merchant2,500", "45,RESOLVE,merchant1,500"],
           label="example from the statement"),
        T(3, """
            result = detect_incidents(["0,m,500,5", "40,m,500,5",
                                 "50,n,500,5", "81,n,200,1", "82,n,500,5"])
        """, ["0,TRIGGER,m,500", "50,TRIGGER,n,500", "81,RESOLVE,n,500", "82,TRIGGER,n,500"],
           label="still breached by newer failures: no resolve; resolve, then trigger again"),
        T(3, """
            result = detect_incidents(["0,k,500,5", "1,k,200,1000", "5,p,500,5", "5,p,200,1000",
                                 "6,q,500,5", "6,q,503,5", "7,q,200,600"])
        """, ["0,TRIGGER,k,500", "1,RESOLVE,k,500", "5,RESOLVE,p,500", "5,TRIGGER,p,500",
              "6,TRIGGER,q,500", "6,TRIGGER,q,503", "7,RESOLVE,q,500", "7,RESOLVE,q,503"],
           label="a 200 resolves alerts; RESOLVE sorts before TRIGGER at the same time"),
        T(3, "import random\n" + ALERTS_BRUTE + textwrap.dedent('''
            rng = random.Random(3)
            ok = True
            for _ in range(300):
                t, logs, seen = 0, [], set()
                for _ in range(rng.randint(1, 25)):
                    t += rng.choice([0, 0, 1, 5, 12, 31])
                    code, merchant = rng.choice([200, 200, 500, 503]), rng.choice("ab")
                    if (t, merchant, code) in seen:      # no duplicate (timestamp, merchant, code)
                        continue
                    seen.add((t, merchant, code))
                    logs.append(f"{t},{merchant},{code},{rng.randint(1, 4) if code != 200 else rng.randint(1, 600)}")
                ok = ok and detect_incidents(logs) == _brute(logs)
            result = ok
        '''), True, label="randomized against recomputing every window from scratch"),
        T(3, """
            logs = [f"{t},m{t % 50},{(200, 500, 503)[t % 3]},{(t * 7) % 5 + 1}" for t in range(100_000)]
            out = detect_incidents(logs)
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
import sys

CARD_LENGTH = 16


def resolve_overlaps(ranges: list[tuple[int, int, str]]) -> list[list]:
    """Sorted, disjoint [start, end, brand] pieces. Where ranges overlap, the one later in the
    input wins. Uncovered stretches are left out; the caller fills them."""
    tagged = sorted((start, end, order, brand) for order, (start, end, brand) in enumerate(ranges))
    pieces = []                                   # [start, end, order, brand]
    active = []                                   # max-heap by input order: (-order, end, brand)
    i, x = 0, tagged[0][0] if tagged else 0
    while i < len(tagged) or active:
        while i < len(tagged) and tagged[i][0] <= x:
            start, end, order, brand = tagged[i]
            heapq.heappush(active, (-order, end, brand))
            i += 1
        while active and active[0][1] < x:        # lazy deletion of ended ranges
            heapq.heappop(active)
        if not active:                            # a gap: jump to the next start
            if i == len(tagged):
                break
            x = tagged[i][0]
            continue
        neg_order, end, brand = active[0]
        if i < len(tagged):
            end = min(end, tagged[i][0] - 1)      # a newer range may start inside this one
        if pieces and pieces[-1][2] == -neg_order and pieces[-1][1] + 1 == x:
            pieces[-1][1] = end                   # same range, split by one that lost
        else:
            pieces.append([x, end, -neg_order, brand])
        x = end + 1
    return [[start, end, brand] for start, end, _, brand in pieces]


def fill_ranges(bin_prefix: str, ranges: list[tuple[int, int, str]]) -> list[str]:
    digits = CARD_LENGTH - len(bin_prefix)        # 10 for a 6-digit BIN, 8 for an 8-digit one
    pieces = resolve_overlaps(ranges)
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
'''

CARDS_BRUTE = '''
def _brute(bin_prefix, ranges, width=60):
    digits = 16 - len(bin_prefix)
    owner = {}
    for order, (s, e, b) in enumerate(ranges):
        for p in range(s, e + 1):
            owner[p] = (order, b)
    runs = []
    for p in range(width):
        key = owner.get(p)
        if key is None:
            if runs:
                runs[-1][1] = p               # gap: the range before it grows
            continue
        if runs and runs[-1][2] == key:
            runs[-1][1] = p
        else:
            runs.append([p, p, key])
    runs[0][0] = 0
    runs[-1][1] = 10 ** digits - 1
    return [f"{bin_prefix}{s:0{digits}d},{bin_prefix}{e:0{digits}d},{k[1]}" for s, e, k in runs]
'''

CARDS = {
    "id": "stripe-card-ranges",
    "title": "Card Range Obfuscation",
    "difficulty": "Medium",
    "category": "Stripe",
    "tags": ["intervals", "sorting", "greedy", "parsing", "sweep line", "heap"],
    "entry": "main",
    "mode": "script",
    "target_minutes": 60,
    "timeout": 30,
    "description": """
*Reported from a Stripe online assessment (HackerRank): read standard input, print to standard
output. Part 1 is the reported question; parts 2 and 3 are follow-ups other candidates report.*

Card numbers are 8–19 digits; the first 6 are the **BIN** (bank identification number). Consider
only **16-digit** card numbers: a 6-digit BIN, then a 10-digit **offset** from `0000000000` to
`9999999999`. BIN `424242` covers `4242420000000000` to `4242429999999999`.

Stripe's card metadata API returns card-number ranges for a BIN, each with a card brand (`VISA`,
`MASTERCARD`, ...). The ranges can leave **gaps** at the start, in the middle or at the end.
Fill them so the ranges cover the BIN's whole range:

1. Sort the ranges by start.
2. The output covers every 16-digit card number of the BIN, with no gaps between ranges.
3. Fill gaps by **extending neighbouring ranges**, keeping their brands: the first range
   extends back to offset `0`, the last extends to the maximum offset, and a gap in the
   middle goes to the range **before** it. Ranges that already touch are unchanged.
4. Print full 16-digit card numbers (keep the offset's leading zeros). Starts and ends are
   inclusive.

**Input:**

```text
BIN
N
start,end,brand        (N lines; start and end are 10-digit offsets)
```

**Output:** one line `start,end,brand` per range, sorted by start.

```text
777777
2
1000000000,3999999999,VISA
4000000000,5999999999,MASTERCARD
```

prints

```text
7777770000000000,7777773999999999,VISA
7777774000000000,7777779999999999,MASTERCARD
```

(VISA extends back over `0000000000–0999999999`; MASTERCARD forward over `6000000000–9999999999`.)
""",
    "parts": [
        {
            "title": "Fill the gaps",
            "description": """
`1 ≤ N ≤ 100,000`. Ranges don't overlap, but may arrive in **any order**.

```text
123456
3
5000000000,6000000000,AMEX
1000000000,2000000000,VISA
3000000000,4000000000,MASTERCARD
```

prints

```text
1234560000000000,1234562999999999,VISA
1234563000000000,1234564999999999,MASTERCARD
1234565000000000,1234569999999999,AMEX
```
""",
        },
        {
            "title": "8-digit BINs",
            "description": """
*Reported follow-up.* The BIN may have **6 or 8 digits**. Card numbers stay 16 digits, so the
offsets have `16 - len(BIN)` digits: an 8-digit BIN has 8-digit offsets, up to `99999999`.

```text
42424242
1
00000500,00000999,AMEX
```

prints `4242424200000000,4242424299999999,AMEX`.
""",
        },
        {
            "title": "Overlapping ranges",
            "description": """
*Reported follow-up.* Ranges may now **overlap**. Where they do, the range that comes **later in
the input** wins, and the earlier one keeps only what it alone covers, which can split it in
two. Then fill the gaps exactly as before. Still up to 100,000 ranges.

```text
424242
2
0000000000,0000000999,VISA
0000000300,0000000399,MASTERCARD
```

prints

```text
4242420000000000,4242420000000299,VISA
4242420000000300,4242420000000399,MASTERCARD
4242420000000400,4242429999999999,VISA
```
""",
        },
    ],
    "discussion": [
        "The statement doesn't say whether a middle gap goes to the range on the left or the right. How do you decide, and how do you say so in an interview?",
        "Why would a gap in this mapping help card-testing fraud? What does extending a neighbour's brand hide, and what could go wrong with it?",
        "Some reported versions fill gaps with an 'unknown' brand instead. What changes in your code?",
        "The table serves millions of 'which brand is card number X?' lookups. How would you answer one in O(log n)?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- Python ints never overflow: offsets up to 9,999,999,999 need no `long`.
- `int("0000000500")` is `500`; to print it back with its zeros, `f"{500:010d}"` (or
  `f"{x:0{width}d}"` with a variable width). Keep the BIN a **string** and concatenate.
- `sorted(ranges)` on `(start, end, brand)` tuples sorts by start.
- Pairs of neighbours: `for prev, cur in zip(pieces, pieces[1:]):`. Use lists (not tuples) for
  pieces you need to modify.
- `PriorityQueue` → `heapq` (a min-heap): push `(-order, ...)` for "latest first". No `remove`:
  pop stale entries when they reach the top.
""",
    "starter": '''import sys


def main() -> None:
    lines = sys.stdin.read().splitlines()
    # line 0: BIN; line 1: N; then N lines "start,end,brand" (10-digit offsets)
    # print one "start,end,brand" line per range, full 16-digit card numbers


if __name__ == "__main__":
    main()
''',
    "solution": CARDS_SOLUTION,
    "editorial": [
        """
**Idea:** sort by start, then fix the boundaries in one pass: the first range starts at 0;
whenever `prev.end + 1 < cur.start`, set `prev.end = cur.start - 1`; the last range ends at
`10**10 - 1`. Only the N boundaries matter, never the 10^10 card numbers.

**Steps:** read the BIN as a string and N as an int; parse N lines into `[start, end, brand]`
lists (`int()` drops leading zeros). Sort. Extend as above. Print
`f"{bin}{start:010d},{bin}{end:010d},{brand}"`.

**Complexity:** O(N log N) for the sort, O(N) for the pass.

**Pitfalls:** printing `int` offsets without zero padding (`4242420500` is not 16 digits);
`int(bin) * 10**10 + offset` is fine in Python, but losing a BIN's leading zero isn't, so
concatenate strings; extending when ranges already touch (`prev.end + 1 == cur.start`);
forgetting the leading or trailing gap; parsing from fixed line positions when the input has
trailing blank lines.
""",
        """
**Idea:** the offset width is `16 - len(BIN)`; use it for the maximum offset
(`10**width - 1`) and the zero padding.

**Steps:** `digits = 16 - len(bin_prefix)`; `f"{x:0{digits}d}"` pads to a variable width.

**Complexity:** unchanged.

**Pitfalls:** a hard-coded `9999999999` or `:010d` (every 8-digit test fails).
""",
        """
**Idea:** "later wins" means each card number belongs to the **latest** range covering it.
Resolve overlaps first into disjoint pieces, then run part 1's gap filling on the pieces.
Sweep left to right between boundaries with a max-heap of the covering ranges by input order:
the top owns the stretch until it ends or a new range starts.

**Steps:** tag each range with its input index; sort by start. At point `x`: push ranges with
`start <= x`; pop tops that ended before `x`; if the heap is empty, jump to the next start;
else the piece runs to `min(top.end, next_start - 1)`. If the previous piece came from the same
range and touches, extend it instead (a losing range ending inside the winner splits it
otherwise). Then fill the gaps.

**Complexity:** O(N log N): at most 2N pieces, each with heap operations.

**Pitfalls:** clipping each range to start after the previous one (`start = max(start,
prev_end + 1)`) makes the **earlier-starting** range win, not the later one; painting ranges
one at a time over a list is O(N²) and times out at 100,000.
""",
    ],
    "tests": [
        TR(1, """
            result = _run('''
                777777
                2
                1000000000,3999999999,VISA
                4000000000,5999999999,MASTERCARD
            ''')
        """, ["7777770000000000,7777773999999999,VISA", "7777774000000000,7777779999999999,MASTERCARD"],
           label="example 1: gaps at the start and end"),
        TR(1, """
            result = _run('''
                123456
                3
                5000000000,6000000000,AMEX
                1000000000,2000000000,VISA
                3000000000,4000000000,MASTERCARD
            ''')
        """, ["1234560000000000,1234562999999999,VISA", "1234563000000000,1234564999999999,MASTERCARD",
              "1234565000000000,1234569999999999,AMEX"], label="example 2: unsorted; middle gaps go to the range before"),
        TR(1, """
            result = _run('''
                424242
                1
                4000000000,4000000001,JCB
            ''')
        """, ["4242420000000000,4242429999999999,JCB"], label="one range covers everything"),
        TR(1, """
            result = _run('''
                555555
                3
                0000000000,0999999999,VISA
                1000000000,1000000000,AMEX
                1000000001,9999999999,VISA
            ''')
        """, ["5555550000000000,5555550999999999,VISA", "5555551000000000,5555551000000000,AMEX",
              "5555551000000001,5555559999999999,VISA"],
           label="already contiguous: unchanged; same-brand ranges stay separate"),
        TR(1, """
            result = _run('''
                400000
                2
                0000000007,0000000009,MASTERCARD
                0000000002,0000000002,VISA
            ''')
        """, ["4000000000000000,4000000000000006,VISA", "4000000000000007,4000009999999999,MASTERCARD"],
           label="keep the offsets' leading zeros"),
        TR(1, """
            result = _run('''

                  777777
                1
                 0000000005 , 0000000006 , VISA

            ''')
        """, ["7777770000000000,7777779999999999,VISA"], label="blank lines and spaces around fields"),
        TR(1, """
            import random
            n = 100_000
            rows = [f"{20 * i + 5:010d},{20 * i + 14:010d},B{i % 4}" for i in range(n)]
            random.Random(1).shuffle(rows)
            out = _run("424242\\n%d\\n%s" % (n, "\\n".join(rows)))
            result = [len(out), out[:2], out[-1]]
        """, [100000, ["4242420000000000,4242420000000024,B0", "4242420000000025,4242420000000044,B1"], "4242420001999985,4242429999999999,B3"], label="100,000 shuffled ranges", time_limit_ms=4000),
        TR(2, """
            result = _run('''
                42424242
                1
                00000500,00000999,AMEX
            ''')
        """, ["4242424200000000,4242424299999999,AMEX"], label="example: 8-digit BIN, 8-digit offsets"),
        TR(2, """
            result = _run('''
                51234567
                3
                50000000,50000000,MC
                00000000,09999999,VISA
                60000000,69999999,AMEX
            ''')
        """, ["5123456700000000,5123456749999999,VISA", "5123456750000000,5123456759999999,MC",
              "5123456760000000,5123456799999999,AMEX"], label="8-digit BIN: the maximum offset is 99999999"),
        TR(3, """
            result = _run('''
                424242
                2
                0000000000,0000000999,VISA
                0000000300,0000000399,MASTERCARD
            ''')
        """, ["4242420000000000,4242420000000299,VISA", "4242420000000300,4242420000000399,MASTERCARD",
              "4242420000000400,4242429999999999,VISA"], label="example: a later range nested inside splits it"),
        TR(3, """
            result = _run('''
                424242
                2
                0000000100,0000000599,VISA
                0000000400,0000000799,MC
            ''')
        """, ["4242420000000000,4242420000000399,VISA", "4242420000000400,4242429999999999,MC"],
           label="partial overlap: the later range takes it"),
        TR(3, """
            result = _run('''
                424242
                4
                0000000003,0000000005,MC
                0000000000,0000000009,VISA
                0000000000,0000000009,AMEX
                0000000500,0000000600,JCB
            ''')
        """, ["4242420000000000,4242420000000499,AMEX", "4242420000000500,4242429999999999,JCB"],
           label="covered ranges disappear; duplicates: the last one wins"),
        TR(3, """
            result = _run('''
                424242
                4
                0000000000,0000000009,A
                0000000002,0000000003,B
                0000000005,0000000009,C
                0000000000,0000000006,D
            ''')
        """, ["4242420000000000,4242420000000006,D", "4242420000000007,4242429999999999,C"],
           label="input order decides, not start"),
        TR(3, CARDS_BRUTE + '''
import random
rng = random.Random(11)
ok = True
for _ in range(400):
    ranges = []
    for _ in range(rng.randint(1, 7)):
        s = rng.randint(0, 45)
        ranges.append((s, s + rng.randint(0, 12), rng.choice("VMA")))
    stdin = "42424242\\n%d\\n%s" % (len(ranges), "\\n".join("%08d,%08d,%s" % r for r in ranges))
    ok = ok and _run(stdin) == _brute("42424242", ranges)
result = ok
''', True, label="randomized against painting every card number"),
        TR(3, """
            import random
            rng = random.Random(2)
            n = 100_000
            rows = []
            for i in range(n):
                s = rng.randint(0, 10**9)
                rows.append(f"{s:010d},{s + rng.randint(0, 10**5):010d},B{i % 5}")
            out = _run("424242\\n%d\\n%s" % (n, "\\n".join(rows)))
            result = [len(out), out[0], out[-1]]
        """, [38771, "4242420000000000,4242420000015452,B3", "4242421000060579,4242429999999999,B0"], label="100,000 overlapping ranges", time_limit_ms=6000),
    ],
}

PROBLEMS.append(CARDS)


# ============================================================ chat billing (payg / fixed / switching)
BILLING_SOLUTION = '''import math
from collections import Counter, defaultdict
from fractions import Fraction

BLOCK = 100                                  # tokens per billed block; partial blocks are free
INPUT_CENTS, OUTPUT_CENTS = 3, 4             # $0.03 / $0.04 per full block
FIXED_FEE_CENTS = 1500                       # $15.00 a month
FIXED_INPUT, FIXED_OUTPUT = 40_000, 20_000   # tokens included in the fixed plan


def calculate_monthly_billing(sessions: list[str]) -> list[str]:
    usage = defaultdict(lambda: [0, 0, 0])   # (user, plan) -> [input, output, sessions]
    sessions_per_user = Counter()
    for record in sessions:
        user, input_tokens, output_tokens, plan = (field.strip() for field in record.split(","))
        totals = usage[user, plan]
        totals[0] += int(input_tokens)
        totals[1] += int(output_tokens)
        totals[2] += 1
        sessions_per_user[user] += 1

    spend = defaultdict(Fraction)            # user -> cents, exact (proration makes fractions)
    for (user, plan), (input_tokens, output_tokens, count) in usage.items():
        if plan == "fixed":
            share = Fraction(count, sessions_per_user[user])     # prorate by sessions
            spend[user] += FIXED_FEE_CENTS * share
            input_tokens = max(0, input_tokens - FIXED_INPUT * share)
            output_tokens = max(0, output_tokens - FIXED_OUTPUT * share)
        # blocks per plan: a plan's tokens are summed before counting full blocks
        spend[user] += (input_tokens // BLOCK) * INPUT_CENTS + (output_tokens // BLOCK) * OUTPUT_CENTS

    lines = []
    for user in sorted(sessions_per_user):
        cents = math.floor(spend[user] + Fraction(1, 2))         # nearest cent, halves up
        lines.append(f"{user}: ${cents // 100}.{cents % 100:02d}")
    return lines
'''

BILLING = {
    "id": "stripe-chat-billing",
    "title": "Chat Billing Calculation",
    "difficulty": "Medium",
    "category": "Stripe",
    "tags": ["hash map", "parsing", "money", "integer arithmetic", "sorting"],
    "entry": "calculate_monthly_billing",
    "mode": "script",
    "target_minutes": 45,
    "timeout": 30,
    "description": """
*A Stripe online assessment question, from the reported statement.*

You're building billing for a chat-based AI platform that charges users by token usage. Each
chat session produces a record `user_id,input_tokens,output_tokens,plan`. You get the records
for **one month**; a user can appear many times (many sessions).

```python
def calculate_monthly_billing(sessions: list[str]) -> list[str]: ...
```

Return each user's total spend for the month as `"user_id: $xx.xx"`, ordered alphabetically by
`user_id`.

**Part 1: pay as you go** (plan `payg`):

- Input tokens cost **$0.03 per 100 tokens**; output tokens **$0.04 per 100 tokens**.
- Billing is in **blocks of 100 tokens**, and a partial block isn't charged: 0–99 tokens →
  0 blocks, 100–199 → 1 block, 200–299 → 2 blocks.
- Token counts are non-negative integers.
- A user with no full blocks still appears, with `$0.00`.

```python
calculate_monthly_billing(["userA,100,120,payg", "userB,150,100,payg", "userB,100,130,payg"])
# ["userA: $0.07", "userB: $0.14"]
```

Count blocks on a user's **total** tokens for the plan (this is what part 3's "blocks per plan"
note and its example require).
""",
    "parts": [
        {
            "title": "Pay as you go",
            "description": """
Up to 100,000 sessions.
""",
        },
        {
            "title": "Fixed pricing",
            "description": """
Add the fixed monthly plan (plan `fixed`):

- A flat fee of **$15.00** a month.
- It includes **40,000 input tokens** and **20,000 output tokens**.
- Usage above the included tokens (overage) is charged at the pay-as-you-go rates, in full
  blocks of 100.

```python
calculate_monthly_billing(["userA,100,100,payg", "userB,20000,10000,fixed", "userB,25000,12000,fixed"])
# ["userA: $0.07", "userB: $17.30"]
```

userB: `15.00 + (5000 * 0.03 / 100) + (2000 * 0.04 / 100)`.
""",
        },
        {
            "title": "Plan switching",
            "description": """
Users can switch plans during the month. If they do, **prorate the fixed fee and the included
tokens by number of sessions**: with 2 `payg` sessions and 2 `fixed` sessions (4 in total), the
$15 fee and the fixed allowances are cut by 50%. Token blocks are calculated **per plan** and
costed separately.

```python
calculate_monthly_billing(["userA,100,100,payg", "userA,100,100,payg", "userA,20000,10000,fixed",
                           "userA,100,100,fixed", "userB,100,100,payg"])
# ["userA: $7.71", "userB: $0.07"]
```

userA: two payg sessions = $0.14; fee = `15 * (2/4)` = $7.50; allowances `40000 * (2/4)` =
20,000 and `20000 * (2/4)` = 10,000, so the overage is 100 + 100 tokens = $0.07. Total $7.71.

A prorated fee can include a fraction of a cent (`15 * 1/7`). Keep amounts exact and round
each user's **total** to the nearest cent at the end.
""",
        },
    ],
    "discussion": [
        "Why compute in integer cents (or Fraction / Decimal) rather than floats? Show a float total that prints wrong.",
        "Proration by sessions is easy to game (open many short payg sessions). What would you prorate by instead, and what data would you need?",
        "Prices change mid-month. How would you model rates so old sessions are billed at old prices?",
        "This runs nightly for millions of users. How do you make it re-runnable without double billing (idempotency)?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- Money: work in integer **cents** (`3` and `4` per block, `1500` fee). `0.1 + 0.2 != 0.3`.
- `Fraction(2, 4)` is an exact `1/2`; `Fraction // 100` floors to an `int`; `max(0, fraction)`
  works. `BigDecimal` → `decimal.Decimal` if you prefer.
- `round(2.675, 2)` is `2.67` (binary floats) and `round(0.5)` is `0` (halves to even): don't
  use `round` for money. `math.floor(x + Fraction(1, 2))` rounds halves up.
- Format cents: `f"{cents // 100}.{cents % 100:02d}"`, or `f"{cents / 100:.2f}"` once it's an int.
- Group by two keys: `defaultdict` with a tuple key `usage[user, plan]`; `Counter` for counts.
""",
    "starter": '''def calculate_monthly_billing(sessions: list[str]) -> list[str]:
    pass
''',
    "solution": BILLING_SOLUTION,
    "editorial": [
        """
**Idea:** sum each user's input and output tokens, then price full blocks in cents:
`(tokens // 100) * 3 + (tokens // 100) * 4`. Format the cents as dollars at the end.

**Steps:** split each record into four fields; `int()` the token counts; add them into
`totals[user]`. For each user in `sorted(...)`: `cents = (inp // 100) * 3 + (out // 100) * 4`;
`f"{user}: ${cents // 100}.{cents % 100:02d}"`.

**Complexity:** O(n + u log u) for n sessions and u users.

**Pitfalls:** floats (`0.03 * 3` is `0.09` here but sums drift); `tokens / 100` instead of
`// 100` (partial blocks charged); dropping users with `$0.00`; formatting `$0.7` instead of
`$0.07`; ordering by first appearance instead of alphabetically.
""",
        """
**Idea:** keep usage per `(user, plan)`. For `fixed`, add the $15 fee, subtract the included
tokens (never below zero), and price the rest as pay-as-you-go blocks.

**Steps:** `usage[user, plan] = [input, output]`. For fixed: `1500` cents plus
`max(0, inp - 40000) // 100 * 3 + max(0, out - 20000) // 100 * 4`.

**Complexity:** unchanged.

**Pitfalls:** subtracting the allowance per session instead of from the month's total;
letting a negative overage reduce the bill; charging the fee per session; applying the
allowance to input and output together.
""",
        """
**Idea:** a user's fixed share is `fixed_sessions / all_sessions`. Multiply the fee and both
allowances by it; everything else is part 2, done separately for each plan.

**Steps:** also count sessions per `(user, plan)` and per user. For fixed:
`share = Fraction(k, n)`, fee `1500 * share`, overage `max(0, inp - 40000 * share)`. Sum the
user's cents exactly, then round once: `math.floor(total + Fraction(1, 2))`.

**Complexity:** O(n + u log u).

**Pitfalls:** blocks on all of the user's tokens together (part 3 says per plan: 50 payg +
50 fixed-overage tokens is 0 blocks, not 1); integer division in the share (`2 // 4 == 0`);
rounding the fee before adding (rounding errors add up); float allowances like
`13333.333...` compared with `>=`.
""",
    ],
    "tests": [
        T(1, """
            result = calculate_monthly_billing(["userA,100,120,payg", "userB,150,100,payg", "userB,100,130,payg"])
        """, ["userA: $0.07", "userB: $0.14"], label="example from the statement"),
        T(1, """
            result = calculate_monthly_billing(["zed,99,99,payg", "amy,0,0,payg"])
        """, ["amy: $0.00", "zed: $0.00"], label="no full blocks: still listed, $0.00"),
        T(1, """
            result = calculate_monthly_billing(["a,199,250,payg", "b,1000000,500000,payg"])
        """, ["a: $0.11", "b: $500.00"], label="partial blocks free; large totals"),
        T(1, """
            result = calculate_monthly_billing(["user2,100,0,payg", "user10,0,100,payg", "user1,300,0,payg"])
        """, ["user1: $0.09", "user10: $0.04", "user2: $0.03"], label="alphabetical (string) order"),
        T(1, """
            result = calculate_monthly_billing(["a,150,50,payg", "a,150,50,payg"])
        """, ["a: $0.13"], label="blocks on the month's total: 300 input, 100 output tokens"),
        T(1, """
            sessions = [f"user{i % 1000:04d},{(i * 37) % 900},{(i * 91) % 700},payg" for i in range(100_000)]
            out = calculate_monthly_billing(sessions)
            result = [len(out), out[:2], out[-1]]
        """, [1000, ["user0000: $11.88", "user0001: $16.63"], "user0999: $38.13"], label="100,000 sessions, 1,000 users", time_limit_ms=4000),
        T(2, """
            result = calculate_monthly_billing(["userA,100,100,payg", "userB,20000,10000,fixed", "userB,25000,12000,fixed"])
        """, ["userA: $0.07", "userB: $17.30"], label="example from the statement"),
        T(2, """
            result = calculate_monthly_billing(["a,0,0,fixed", "b,40000,20000,fixed", "c,40099,20099,fixed"])
        """, ["a: $15.00", "b: $15.00", "c: $15.00"], label="within the allowance; partial overage blocks free"),
        T(2, """
            result = calculate_monthly_billing(["a,1000,25000,fixed", "a,100,0,fixed"])
        """, ["a: $17.00"], label="unused input allowance doesn't offset output overage"),
        T(2, """
            result = calculate_monthly_billing(["p,20000,0,fixed", "p,20000,0,fixed", "p,100,0,fixed"])
        """, ["p: $15.03"], label="allowance applies to the month's total, not per session"),
        T(3, """
            result = calculate_monthly_billing(["userA,100,100,payg", "userA,100,100,payg", "userA,20000,10000,fixed",
                                                "userA,100,100,fixed", "userB,100,100,payg"])
        """, ["userA: $7.71", "userB: $0.07"], label="example from the statement"),
        T(3, """
            result = calculate_monthly_billing(["u,20000,10000,fixed", "u,100,100,payg", "u,100,100,payg"])
        """, ["u: $8.44"], label="a third of the sessions on fixed"),
        T(3, """
            result = calculate_monthly_billing(["u,0,0,fixed"] + ["u,0,0,payg"] * 6)
        """, ["u: $2.14"], label="fee 15 * 1/7 = $2.142857...: round at the end"),
        T(3, """
            result = calculate_monthly_billing(["a,50,0,payg", "a,20050,0,fixed"])
        """, ["a: $7.50"], label="blocks per plan: 50 payg + 50 overage tokens is 0 blocks"),
        T(3, """
            sessions = [f"user{i % 997:04d},{(i * 7919) % 30000},{(i * 104729) % 15000},{'fixed' if i % 3 else 'payg'}"
                        for i in range(100_000)]
            out = calculate_monthly_billing(sessions)
            result = [len(out), out[:2], out[-1]]
        """, [997, ["user0000: $785.02", "user0001: $797.99"], "user0996: $789.31"], label="100,000 mixed sessions", time_limit_ms=4000),
    ],
}

PROBLEMS.append(BILLING)


# ============================================================ deployment window scheduler
DEPLOY_SOLUTION = '''WEEK = 10_080   # minutes; 0 is Monday 00:00, intervals are half-open [start, end)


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
    return merge(subtract(allowed, freeze))     # merge joins touching output pieces


def part1(lines: list[str]) -> list[list[int]]:
    fields = (line.split(",") for line in lines)
    return deployable([(int(start), int(end), kind.strip()) for start, end, kind in fields])


def part2(lines: list[str]) -> list[list[int]]:
    now, lead, min_len, k = (int(f) for f in lines[0].split(","))
    utc = [(int(start) - int(offset), int(end) - int(offset), kind.strip())     # UTC = local - offset
           for start, end, kind, offset in (line.split(",") for line in lines[1:])]
    rows = [(start + week * WEEK, end + week * WEEK, kind)                      # unroll the week:
            for start, end, kind in utc for week in range(-1, 4)]               # last .. 3 ahead
    cutoff = now + lead
    horizon = cutoff + WEEK                     # look one week ahead of the cutoff
    windows = []
    for start, end in deployable(rows):
        start, end = max(start, cutoff), min(end, horizon)
        while start + min_len <= end and len(windows) < k:
            windows.append([start, start + min_len])
            start += min_len
    return windows


def deployment_windows(part: str, input_csv: list[str]) -> list[list[int]]:
    lines = [line for line in input_csv if line.strip()]
    return part1(lines) if part == "part1" else part2(lines)
'''

DEPLOY_BRUTE = '''
def _brute(lines):
    now, lead, m, k = (int(f) for f in lines[0].split(","))
    rows = [(int(s), int(e), kind, int(o)) for s, e, kind, o in (l.split(",") for l in lines[1:])]
    def ok(t):
        hits = {kind for s, e, kind, o in rows if s <= (t + o) % 10080 < e}
        return "allowed" in hits and "freeze" not in hits
    cutoff = now + lead
    out, t = [], cutoff
    while t < cutoff + 10080 and len(out) < k:
        if ok(t):
            run = t
            while t < cutoff + 10080 and ok(t):
                t += 1
            while run + m <= t and len(out) < k:
                out.append([run, run + m]); run += m
        else:
            t += 1
    return out
'''

DEPLOY = {
    "id": "stripe-deploy-windows",
    "title": "Deployment Window Scheduler",
    "difficulty": "Hard",
    "category": "Stripe",
    "tags": ["intervals", "merge intervals", "two pointers", "time zones", "circular", "parsing"],
    "entry": "deployment_windows",
    "mode": "script",
    "target_minutes": 75,
    "timeout": 30,
    "description": """
*Reported from a Stripe online assessment (one HackerRank problem, two parts, around 11 tests).
Built from a description of the question, not its verbatim statement: rules it leaves open are
pinned below and marked **(our convention)**.*

Find when deployments are allowed over a **recurring week**. Time is minutes in the week: `0` is
Monday 00:00 and `10079` is Sunday 23:59 (`10080` minutes a week). Every interval is
**half-open**, `[start, end)`.

```python
def deployment_windows(part: str, input_csv: list[str]) -> list[list[int]]: ...
```

`part` is `"part1"` or `"part2"`, and some OA sessions run both parts' tests from the start, so
route on it from your first line.

**Part 1:** each row is `start,end,type` with `type` `allowed` or `freeze`. A minute is
**deployable** if it lies in at least one `allowed` interval and in no `freeze` interval. Return
every continuous deployable interval as `[start, end]`, sorted by start. Merge overlapping or
touching intervals (allowed, freeze and output alike). Part 1 intervals lie within
`[0, 10080]`; don't wrap across the week **(our convention)**.

```python
deployment_windows("part1", ["540,600,allowed", "570,585,freeze"])
# [[540, 570], [585, 600]]
```
""",
    "parts": [
        {
            "title": "Allowed minus freeze",
            "description": """
Up to 100,000 rows, in any order.
""",
        },
        {
            "title": "Time zones, cutoff, fixed-length windows",
            "description": """
The first row is now `utc_now,lead_time_minutes,min_continuous_minutes,k`. Each later row is
`start,end,type,timezone_offset_minutes`, with `start` and `end` **local** minutes in
`[0, 10080]` and the offset between `-1440` and `1440`.

1. **Convert to UTC:** `utc = local - timezone_offset_minutes`. This can push an endpoint
   below `0` or past `10080`.
2. **The week recurs**, so a converted interval continues into the neighbouring week:
   keep it continuous across the week boundary (don't take `% 10080` of each endpoint).
3. **Cutoff:** nothing may start before `cutoff = utc_now + lead_time_minutes`; clip windows
   that start earlier. Search the week from the cutoff, `[cutoff, cutoff + 10080)`
   **(our convention)**.
4. **Fixed-length windows:** cut each continuous deployable interval, from its (clipped)
   start, into consecutive windows of exactly `min_continuous_minutes`, dropping a shorter
   remainder. A stretch exactly `min_continuous_minutes` long counts. Return the first `k`
   windows by start time.
5. **Coordinates (our convention):** UTC minutes from **this** week's Monday 00:00 UTC, so a
   window next week has values of `10080` or more.

```python
deployment_windows("part2", ["9000,0,60,3", "0,180,allowed,120"])
# [[9960, 10020], [10020, 10080], [10080, 10140]]
```

Local Monday 00:00–03:00 at UTC+2 is UTC Sunday 22:00 to Monday 01:00: the minutes
`[9960, 10140)`, one continuous stretch across the week boundary.
""",
        },
    ],
    "discussion": [
        "A minority variant truncates windows at 10080 and requires a clipped window to be strictly longer than min_continuous_minutes. Which lines of your code change?",
        "Your statement says to return windows in 'the requested coordinate system'. What would you ask the interviewer, and how would you convert (start % 10080)?",
        "Why expand to several weeks rather than splitting every interval at the week boundary? What breaks if you take % 10080 of each endpoint first?",
        "Real time zones have daylight saving. Why does a fixed offset per interval stop being enough?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- Python's `%` is always non-negative for a positive divisor: `-60 % 10080 == 10020` (Java's
  `%` gives `-60`; use `Math.floorMod`).
- Intervals as `[start, end]` lists sort with `sorted(...)`: by start, then end.
- Merge touching half-open intervals with `start <= last_end` (`<`, if touching ones should stay apart).
- `(int(f) for f in line.split(","))` unpacks numeric fields; `line.split(",")` then `.strip()`.
- Write `merge`, `subtract` and `intersect` as separate small functions: you'll reuse them.
""",
    "starter": '''def deployment_windows(part: str, input_csv: list[str]) -> list[list[int]]:
    if part == "part1":
        pass
    else:
        pass
''',
    "solution": DEPLOY_SOLUTION,
    "editorial": [
        """
**Idea:** merge the allowed intervals, merge the freeze intervals, subtract, then merge the
result once more so touching pieces join.

**Steps:** `merge`: sort, and extend the last interval while `start <= last_end`. `subtract`:
for each allowed interval, walk the freezes that overlap it with a pointer: the part before a
freeze is output, then `start = max(start, freeze_end)`; whatever remains is output.

**Complexity:** O(n log n) for the sorts; the subtraction is linear.

**Pitfalls:** treating `[100, 200)` and `[200, 300)` as a gap (they touch); dropping an allowed
interval after its first freeze instead of continuing; a freeze that covers several allowed
intervals (the pointer must not skip past it); empty pieces when a freeze starts exactly at
`start`.
""",
        """
**Idea:** convert to UTC, then **unroll** the recurring week: add each interval in several
week-shifted copies (`± 10080`) so wraps become ordinary overlaps. Run part 1's merge and
subtract on the unrolled timeline, clip to `[cutoff, cutoff + 10080)`, and cut each piece into
`min_continuous`-long windows until you have `k`.

**Steps:** for each row, `s, e = start - offset, end - offset`; add `(s + w * 10080, e + w *
10080)` for `w` in -1..3 (enough for any cutoff within two weeks). `deployable(...)`. For each
piece: `start = max(start, cutoff)`, `end = min(end, horizon)`; `while start + m <= end`: emit
`[start, start + m]`, `start += m`.

**Complexity:** O(n log n) on 5n rows.

**Pitfalls:** the offset sign (`UTC = local - offset`: UTC+2 subtracts 120); `% 10080` on each
endpoint (splits a wrapping interval and can make `start > end`); one week of copies is not
enough when the cutoff is next week; an allowed interval in one zone and a freeze in another
(convert both before subtracting); `start + m < end` (drops a window that exactly fits).
""",
    ],
    "tests": [
        T(1, """
            result = deployment_windows("part1", ["540,600,allowed", "570,585,freeze"])
        """, [[540, 570], [585, 600]], label="example: a freeze splits an allowed interval"),
        T(1, """
            result = deployment_windows("part1", ["100,200,allowed", "0,100,allowed", "150,180,allowed"])
        """, [[0, 200]], label="touching and nested allowed intervals merge"),
        T(1, """
            result = deployment_windows("part1", ["100,200,allowed", "50,100,freeze", "200,300,freeze",
                                                  "300,400,allowed", "250,450,freeze", "5000,6000,freeze"])
        """, [[100, 200]], label="freezes touching an edge, covering a window, outside everything"),
        T(1, """
            result = deployment_windows("part1", ["0,1000,allowed", "100,200,freeze", "200,300,freeze",
                                                  "250,400,freeze", "900,1000,freeze"])
        """, [[0, 100], [400, 900]], label="overlapping and touching freezes"),
        T(1, """
            result = deployment_windows("part1", ["10000,10080,allowed", "0,60,allowed", "30,60,freeze", "40,40,freeze"])
        """, [[0, 30], [10000, 10080]], label="ends at 10080; no wrap in part 1"),
        T(1, """
            rows = []
            for i in range(100_000):
                s = (i * 7919) % 10000
                rows.append(f"{s},{s + 20},allowed")
                if i % 50 == 0:
                    rows.append(f"{(i * 104729) % 10050},{(i * 104729) % 10050 + 3},freeze")
            out = deployment_windows("part1", rows)
            result = [len(out), out[:2], out[-1]]
        """, [201, [[3, 50], [53, 100]], [10003, 10019]], label="102,000 rows", time_limit_ms=4000),
        T(2, """
            result = deployment_windows("part2", ["0,0,30,10", "540,600,allowed,0", "570,585,freeze,0"])
        """, [[540, 570]], label="offset 0: part 1's pieces; [585, 600) is shorter than 30"),
        T(2, """
            result = deployment_windows("part2", ["0,0,60,5", "540,660,allowed,120"])
        """, [[420, 480], [480, 540]], label="positive offset: UTC+2 is 120 minutes earlier in UTC"),
        T(2, """
            result = deployment_windows("part2", ["9000,0,60,3", "0,180,allowed,120"])
        """, [[9960, 10020], [10020, 10080], [10080, 10140]],
           label="example: continuous across the week boundary; next week is >= 10080"),
        T(2, """
            result = deployment_windows("part2", ["0,0,60,5", "10000,10080,allowed,-120"])
        """, [[40, 100]], label="negative offset: local Sunday night is UTC Monday early"),
        T(2, """
            result = deployment_windows("part2", ["500,50,60,5", "540,700,allowed,0"])
        """, [[550, 610], [610, 670]], label="cutoff clips the window's start"),
        T(2, """
            result = deployment_windows("part2", ["10000,200,120,2", "0,600,allowed,0"])
        """, [[10200, 10320], [10320, 10440]], label="cutoff in next week"),
        T(2, """
            result = deployment_windows("part2", ["0,0,840,2", "0,10080,allowed,0", "540,1020,freeze,-300"])
        """, [[0, 840], [1320, 2160]], label="freeze in another time zone; always-allowed week"),
        T(2, """
            result = [deployment_windows("part2", ["0,0,60,3", "100,160,allowed,0", "200,259,allowed,0", "300,600,allowed,0"]),
                      deployment_windows("part2", ["0,0,60,0", "100,160,allowed,0"])]
        """, [[[100, 160], [300, 360], [360, 420]], []], label="exactly min length counts; shorter dropped; k limit; k = 0"),
        T(2, "import random\n" + DEPLOY_BRUTE + textwrap.dedent('''
            rng = random.Random(4)
            ok = True
            for _ in range(40):
                lines = [f"{rng.randint(0, 10079)},{rng.randint(0, 400)},{rng.randint(1, 200)},{rng.randint(0, 12)}"]
                for _ in range(rng.randint(1, 6)):
                    s = rng.randint(0, 10000)
                    e = rng.randint(s + 1, min(10080, s + 3000))
                    kind = rng.choice(["allowed", "allowed", "freeze"])
                    lines.append(f"{s},{e},{kind},{rng.choice([-1440, -300, 0, 60, 330, 1440])}")
                ok = ok and deployment_windows("part2", lines) == _brute(lines)
            result = ok
        '''), True, label="randomized against checking every minute"),
        T(2, """
            rows = ["5000,30,45,100000"]
            for i in range(20_000):
                s = (i * 7919) % 10000
                rows.append(f"{s},{s + 60},{'freeze' if i % 200 == 0 else 'allowed'},{(i % 49 - 24) * 60}")
            out = deployment_windows("part2", rows)
            result = [len(out), out[:2], out[-1]]
        """, [74, [[5060, 5105], [5105, 5150]], [14585, 14630]], label="20,000 rows (100,000 after unrolling)", time_limit_ms=4000),
    ],
}

PROBLEMS.append(DEPLOY)
