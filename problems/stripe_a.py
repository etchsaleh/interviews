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

    def route(self, lat: float, lon: float) -> str:
        if not valid_point(lat, lon):
            return "ERROR"
        scored = sorted((haversine_km(lat, lon, dc.lat, dc.lon), dc.name)
                        for dc in self.datacenters.values() if dc.healthy)
        candidates = ",".join(name for _, name in scored)
        for dist, name in scored:
            datacenter = self.datacenters[name]
            if datacenter.load < datacenter.capacity:
                datacenter.load += 1
                return f"{name} {dist} {candidates}"
        return f"None {candidates}".rstrip()

    def execute(self, parts: list[str]) -> str:
        command = parts[0]
        try:
            if command == "REGISTER":
                return self.register(parts[1], float(parts[2]), float(parts[3]), int(parts[4]))
            if command == "SET_HEALTHY":
                return self.set_healthy(parts[1], parts[2].lower() == "true")
            if command == "DISTANCE":
                return self.distance(*(float(p) for p in parts[1:5]))
            if command == "ROUTE":
                return self.route(float(parts[1]), float(parts[2]))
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
'''

ROUTER = {
    "id": "stripe-region-router",
    "title": "Request Routing System",
    "difficulty": "Medium",
    "category": "Stripe",
    "tags": ["stdin/stdout", "parsing", "validation", "haversine", "sorting", "simulation"],
    "entry": "main",
    "mode": "script",
    "target_minutes": 60,
    "timeout": 30,
    "description": """
*A frequently reported Stripe online assessment (HackerRank, 60 minutes, input and output
written from scratch). Code quality is reviewed too, not just the tests.*

Build the control plane of a globally distributed request router. Read **commands from
standard input**, one per line, and print **exactly one line per command**. On any validation
failure print `ERROR` and leave the state unchanged.

A **datacenter** has a unique `name`, `lat`, `lon`, a `capacity` (positive integer), `healthy`
(starts true) and `load` (requests routed to it, starts 0). Latitude must be in `[-90, 90]` and
longitude in `[-180, 180]`, inclusive; coordinates are numbers (`37.5` is fine), capacity an
integer.

| Command | Arguments | Output on success |
|---|---|---|
| `REGISTER` | `<name> <lat> <lon> <capacity>` | `OK` |
| `SET_HEALTHY` | `<name> <true\\|false>` | `OK` |
| `DISTANCE` | `<lat1> <lon1> <lat2> <lon2>` | `<integer km>` |
| `ROUTE` | `<lat> <lon>` | `<chosen\\|None> [distance] <candidate,list>` |

An unknown command, a missing argument or a value that isn't a number prints `ERROR`. Blank
lines are skipped.

**Part 1: `REGISTER` and `SET_HEALTHY`.** `REGISTER` creates a datacenter: `ERROR` if a
coordinate is out of range, capacity `<= 0` or the name exists. `SET_HEALTHY` sets an existing
datacenter's health (`true`, case-insensitive; anything else means false); `ERROR` for an
unknown name. Changing health **does not** change load.

```text
REGISTER us-west 38 -122 100      OK
REGISTER us-east 41 -74 150       OK
REGISTER us-west 50 -100 50       ERROR      duplicate name
REGISTER invalid-node 91 0 100    ERROR      latitude out of range
REGISTER invalid-cap 0 0 0        ERROR      capacity <= 0
SET_HEALTHY us-east false         OK
SET_HEALTHY fake-node true        ERROR      unknown name
```

Write `main()`, which reads all of `sys.stdin` and prints the results. Keep the
`if __name__ == "__main__": main()` line, like on HackerRank. The tests call `main()` with
their own input.
""",
    "parts": [
        {
            "title": "Register and health",
            "description": """
Up to 50,000 commands.
""",
        },
        {
            "title": "Haversine distance",
            "description": """
```text
DISTANCE <lat1> <lon1> <lat2> <lon2>
```

Print the great-circle distance in km, **rounded to the nearest integer with `round()`**, with
Earth radius `R = 6371`. `ERROR` if a coordinate is out of range.

```text
φ, λ = latitude, longitude in radians
a = sin²(Δφ / 2) + cos φ1 · cos φ2 · sin²(Δλ / 2)
c = 2 · atan2(√a, √(1 − a));   d = R · c
```

```text
DISTANCE 38 -122 41 -74           4080
DISTANCE 0 0 10 10                1569       (1568.52 km: round, don't truncate)
DISTANCE 0 0 0 0                  0
DISTANCE 91 0 0 0                 ERROR
```
""",
        },
        {
            "title": "Proximity routing",
            "description": """
```text
ROUTE <lat> <lon>
```

Route one request from `(lat, lon)` (`ERROR` if out of range):

1. Keep the **healthy** datacenters; sort them by distance (the rounded km from part 2), ties
   by **name**.
2. Pick the **first one with `load < capacity`** and add 1 to its load.
3. Print `<name> <distance> <candidates>`, or `None <candidates>` if every healthy datacenter
   is full (no distance). `candidates` is the sorted healthy names joined by commas, no spaces,
   full ones included. With no healthy datacenters at all, the line is just `None`.

```text
REGISTER node-A 0 0 1          OK
REGISTER node-B 0 0 1          OK
REGISTER node-C 10 10 100      OK
SET_HEALTHY node-C false       OK
ROUTE 0 0                      node-A 0 node-A,node-B
ROUTE 0 0                      node-B 0 node-A,node-B
ROUTE 0 0                      None node-A,node-B
```

node-C is unhealthy, so it isn't a candidate. A and B tie at 0 km, so A goes first by name.
After two requests both are full.
""",
        },
    ],
    "discussion": [
        "Requests finish: add `RELEASE <name>` that lowers its load. What should happen to load when a datacenter is marked unhealthy, and why does this spec keep it?",
        "100,000 datacenters and a ROUTE per millisecond: sorting every datacenter per request is too slow. What would you precompute (a spatial grid, geohash buckets, a k-d tree), and how does health interact with it?",
        "Sorting by the rounded distance makes 1112.4 km and 1111.6 km a tie. Would you sort by the exact distance instead? How would you settle it in an OA where you can't ask?",
        "Code quality is graded: how would you structure the program so part 3 is an addition, not a rewrite?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `BufferedReader` → `sys.stdin.read().splitlines()`; collect outputs and write them once.
- `Double.parseDouble` → `float(text)`; `Integer.parseInt` → `int(text)`. Both raise
  `ValueError` on bad text (`int("5.5")` too): catch it and print `ERROR`. A missing argument
  is an `IndexError` on `parts[i]`.
- `round(1568.52)` is `1569`; `int(1568.52)` truncates to `1568`. (`round` sends exact halves to
  the even neighbour: `round(2.5) == 2`.)
- `math.sqrt` of a tiny negative number raises `ValueError`: clamp `a = min(1.0, a)`.
- Sort by distance then name with tuples: `sorted((dist, name) for ...)`.
- `",".join(names)` joins with commas; `HashMap` → `dict`, with `.get(name)` returning `None`.
""",
    "starter": '''import sys


def main() -> None:
    for line in sys.stdin.read().splitlines():
        parts = line.split()
        # REGISTER <name> <lat> <lon> <capacity>  -> OK / ERROR
        # SET_HEALTHY <name> <true|false>         -> OK / ERROR


if __name__ == "__main__":
    main()
''',
    "solution": ROUTER_SOLUTION,
    "editorial": [
        """
**Idea:** a `Router` owning a dict from name to a `Datacenter` record, one method per command,
and one dispatcher that parses arguments and turns `ValueError` / `IndexError` into `ERROR`.
Every handler validates fully before it changes anything.

**Steps:** read all lines; skip blanks; `parts = line.split()`. In the dispatcher, parse
`float(parts[2])`, `int(parts[4])` and so on inside one `try`. `register` checks the ranges,
capacity and that the name is new, then stores a record (`healthy=True`, `load=0`).
`set_healthy` looks the name up with `.get` and sets the flag only.

**Complexity:** O(1) per command.

**Pitfalls:** storing before validating; `bool("false")` is `True` (compare the text);
crashing on a missing argument; resetting load when health changes; `int()` for coordinates
(`37.5` is valid).
""",
        """
**Idea:** implement the formula exactly as given, in radians, and `round()` the result.

**Steps:** `math.radians` on the latitudes and on the differences; `a = ...`;
`round(6371 * 2 * atan2(sqrt(a), sqrt(1 - a)))`. Validate all four coordinates first.

**Complexity:** O(1).

**Pitfalls:** `int(d)` truncates (4079.7 → 4079); degrees passed to `sin`/`cos`; for two
exactly opposite points, rounding can make `a` slightly above 1 and `sqrt(1 - a)` raises
`ValueError`, which the dispatcher's `except` turns into a wrong `ERROR` (the statement's own
reference has this bug): clamp with `min(1.0, a)`.
""",
        """
**Idea:** per request, score every healthy datacenter, sort by `(distance, name)`, and walk the
list to the first with spare capacity. The candidate list is the whole sorted list.

**Steps:** validate; `scored = sorted((haversine_km(...), dc.name) for dc in ... if dc.healthy)`;
`candidates = ",".join(...)`; first with `load < capacity`: `load += 1`, return
`f"{name} {dist} {candidates}"`; otherwise `f"None {candidates}"`.

**Complexity:** O(N log N) per request for N healthy datacenters (the output lists all of
them, so it's at least O(N) anyway).

**Pitfalls:** dropping full datacenters from the candidates (only unhealthy ones go); printing
a distance with `None`; spaces after the commas; forgetting to increment the load; routing to
an unhealthy datacenter; a trailing space after `None` when nobody is healthy (strip it).
""",
    ],
    "tests": [
        TR(1, """
            result = _run('''
                REGISTER us-west 38 -122 100
                REGISTER us-east 41 -74 150
                REGISTER us-west 50 -100 50
                REGISTER invalid-node 91 0 100
                REGISTER invalid-cap 0 0 0
                SET_HEALTHY us-east false
                SET_HEALTHY fake-node true
            ''')
        """, ["OK", "OK", "ERROR", "ERROR", "ERROR", "OK", "ERROR"], label="example from the statement"),
        TR(1, """
            result = _run('''
                REGISTER a 90 180 1
                REGISTER b -90 -180 1
                REGISTER c 90.5 0 1
                REGISTER d 0 -180.01 1
                REGISTER e 0 0 -5
                REGISTER f 37.7749 -122.4194 3
                SET_HEALTHY c false
                SET_HEALTHY a TRUE
                REGISTER c 0 0 1
            ''')
        """, ["OK", "OK", "ERROR", "ERROR", "ERROR", "OK", "ERROR", "OK", "OK"],
           label="range edges, decimal coordinates; a failed REGISTER registers nothing"),
        TR(1, """
            result = _run('''
                REGISTER a 1 2
                REGISTER a x 2 3
                REGISTER a 1 2 3.5
                FOO a

                SET_HEALTHY
                SET_HEALTHY a
                REGISTER   a   1   2   3
                SET_HEALTHY a false
            ''')
        """, ["ERROR", "ERROR", "ERROR", "ERROR", "ERROR", "ERROR", "OK", "OK"],
           label="missing arguments, bad numbers, unknown commands print ERROR; blank lines skipped"),
        TR(1, """
            lines = [f"REGISTER r{i} {i % 181 - 90} {i % 361 - 180} {i % 7}" for i in range(50_000)]
            out = _run("\\n".join(lines))
            result = [len(out), out.count("OK"), out[:3]]
        """, [50000, 42857, ["ERROR", "OK", "OK"]], label="50,000 registrations", time_limit_ms=4000),
        TR(2, """
            result = _run('''
                DISTANCE 38 -122 41 -74
                DISTANCE 0 0 10 10
                DISTANCE 0 0 0 0
                DISTANCE 91 0 0 0
            ''')
        """, ["4080", "1569", "0", "ERROR"], label="examples from the statement"),
        TR(2, """
            result = _run('''
                DISTANCE 0 0 0 1
                DISTANCE 0 0 0 180
                DISTANCE 90 0 -90 0
                DISTANCE 12 -175 -12 5
                DISTANCE 37.6213 -122.379 40.6413 -73.7781
                DISTANCE 0 181 0 0
                DISTANCE 0 0 0
                DISTANCE a 0 0 0
            ''')
        """, ["111", "20015", "20015", "20015", "4152", "ERROR", "ERROR", "ERROR"], label="known distances; an exactly antipodal pair; invalid input"),
        TR(2, """
            import math
            import random
            rng = random.Random(7)
            def ref(a, b, c, d):
                p1, p2 = math.radians(a), math.radians(c)
                x = math.sin(math.radians(c - a) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(d - b) / 2) ** 2
                return round(2 * 6371 * math.atan2(math.sqrt(min(1.0, x)), math.sqrt(1 - min(1.0, x))))
            pts = [(round(rng.uniform(-90, 90), 3), round(rng.uniform(-180, 180), 3),
                    round(rng.uniform(-90, 90), 3), round(rng.uniform(-180, 180), 3)) for _ in range(300)]
            out = _run("\\n".join("DISTANCE %s %s %s %s" % p for p in pts))
            result = out == [str(ref(*p)) for p in pts]
        """, True, label="300 random pairs against the formula"),
        TR(3, """
            result = _run('''
                REGISTER node-A 0 0 1
                REGISTER node-B 0 0 1
                REGISTER node-C 10 10 100
                SET_HEALTHY node-C false
                ROUTE 0 0
                ROUTE 0 0
                ROUTE 0 0
            ''')
        """, ["OK", "OK", "OK", "OK", "node-A 0 node-A,node-B", "node-B 0 node-A,node-B", "None node-A,node-B"],
           label="example from the statement"),
        TR(3, """
            result = [line.rstrip() for line in _run('''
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
                ROUTE 0
            ''')]
        """, ["None", "OK", "OK", "OK", "near 1112 near,mid,far", "mid 4448 near,mid,far", "far 10008 near,mid,far", "far 10008 near,mid,far", "None near,mid,far", "ERROR", "ERROR"], label="nearest with room wins; full ones stay candidates; nobody healthy; invalid"),
        TR(3, """
            result = _run('''
                REGISTER b 0 10 5
                REGISTER a 0 -10 5
                REGISTER c 10 0 5
                ROUTE 0 0
                SET_HEALTHY a false
                ROUTE 0 0
                SET_HEALTHY a true
                SET_HEALTHY b false
                ROUTE 0 0
                REGISTER bad 0 0 0
                ROUTE 0 0
            ''')
        """, ["OK", "OK", "OK", "a 1112 a,b,c", "OK", "b 1112 b,c", "OK", "OK", "a 1112 a,c", "ERROR", "a 1112 a,c"], label="equal distances tie by name; health toggles; failed REGISTER isn't routable"),
        TR(3, """
            result = _run('''
                REGISTER x 0 1 1
                REGISTER y 0 2 5
                ROUTE 0 0
                SET_HEALTHY x false
                SET_HEALTHY x true
                ROUTE 0 0
            ''')
        """, ["OK", "OK", "x 111 x,y", "OK", "OK", "y 222 x,y"], label="load survives a health change: x stays full"),
        TR(3, """
            lines = [f"REGISTER r{i:04d} {i % 181 - 90} {(i * 7) % 361 - 180} 3" for i in range(1000)]
            lines += [f"ROUTE {(i * 13) % 181 - 90} {(i * 29) % 361 - 180}" for i in range(1000)]
            out = _run("\\n".join(lines))
            routes = out[1000:]
            chosen = [line.split()[0] for line in routes]
            result = [len(routes), len(set(chosen)), max(chosen.count(c) for c in set(chosen)),
                      all(len(line.split()[-1].split(",")) == 1000 for line in routes)]
        """, [1000, 535, 3, True], label="1,000 datacenters, 1,000 requests (one exactly antipodal)", time_limit_ms=8000),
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

userB's two sessions are added up first: 45,000 input and 22,000 output tokens. Subtract the
included tokens: 5,000 input and 2,000 output over.

```text
fee                                     $15.00
input   45,000 - 40,000 = 5,000  -> 50 blocks * $0.03 = $1.50
output  22,000 - 20,000 = 2,000  -> 20 blocks * $0.04 = $0.80
total                                   $17.30
```

userA is pay-as-you-go as in part 1: 1 input block + 1 output block = $0.07.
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
DEPLOY_SOLUTION = '''import sys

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


def to_utc(start: int, end: int, offset: int) -> list[tuple[int, int]]:
    """Local [start, end) -> UTC pieces inside the week; a wrapping interval is split in two."""
    length = end - start
    if length <= 0:
        return []
    utc_start = (start - offset) % WEEK         # UTC = local - offset, then modulo the week
    if utc_start + length <= WEEK:
        return [(utc_start, utc_start + length)]
    return [(utc_start, WEEK), (0, utc_start + length - WEEK)]


def part1(lines: list[str]) -> list[list[int]]:
    fields = (line.split(",") for line in lines)
    return deployable([(int(start), int(end), kind.strip()) for start, end, kind in fields])


def part2(lines: list[str]) -> list[list[int]]:
    now, lead, min_len, k = (int(f) for f in lines[0].split(","))
    fields = (line.split(",") for line in lines[1:])
    rows = [(s, e, kind.strip())
            for start, end, kind, offset in fields
            for s, e in to_utc(int(start), int(end), int(offset))]
    earliest = now + lead
    windows = []
    for start, end in deployable(rows):
        start = max(start, earliest)            # trim a window that overlaps the earliest start
        if start < end and end - start >= min_len and len(windows) < k:
            windows.append([start, end])
    return windows


def main() -> None:
    lines = [line.strip() for line in sys.stdin.read().splitlines() if line.strip()]
    if not lines:
        return
    mode, rows = lines[0], lines[1:]
    windows = part1(rows) if mode == "part1" else part2(rows)
    for start, end in windows:
        print(start, end)


if __name__ == "__main__":
    main()
'''

DEPLOY_BRUTE = '''
def _brute(text):
    """Check every minute of the week; returns the lines main() should print."""
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    if lines[0] == "part1":
        now, lead, m, k = 0, 0, 0, 10 ** 9
        rows = [l.split(",") + ["0"] for l in lines[1:]]
    else:
        now, lead, m, k = (int(f) for f in lines[1].split(","))
        rows = [l.split(",") for l in lines[2:]]
    rows = [(int(s), int(e), kind, int(o)) for s, e, kind, o in rows]
    def ok(t):
        hits = {kind for s, e, kind, o in rows if s <= (t + o) % 10080 < e}
        return "allowed" in hits and "freeze" not in hits
    out, t = [], max(now + lead, 0)
    while t < 10080:
        if ok(t):
            run = t
            while t < 10080 and ok(t):
                t += 1
            if t - run >= m and len(out) < k:
                out.append(f"{run} {t}")
        else:
            t += 1
    return out
'''

DEPLOY = {
    "id": "stripe-deploy-windows",
    "title": "Weekly Deployment Window Scheduler",
    "difficulty": "Medium",
    "category": "Stripe",
    "tags": ["stdin/stdout", "intervals", "merge intervals", "two pointers", "time zones", "parsing"],
    "entry": "main",
    "mode": "script",
    "target_minutes": 60,
    "timeout": 30,
    "description": """
*The reported Stripe online assessment statement (HackerRank, two parts), lightly formatted.
Points it leaves open are listed at the end of part 2, marked **(our reading)**.*

A week has `10080` minutes. A time is the minute index within the week: `0` is Monday 00:00,
`60` is Monday 01:00, and `10079` is Sunday 23:59. All intervals are **half-open**,
`[start, end)`.

There are two kinds of windows: `allowed` (deployment is allowed during it) and `freeze`
(deployment is forbidden during it). A deployable time must be inside **at least one
`allowed`** interval and inside **no `freeze`** interval:

```text
deployable windows = union of allowed intervals - union of freeze intervals
```

Merge adjacent deployable intervals, and sort the result by start time.

**Input (stdin):** the first line is the mode, `part1` or `part2`; the rest depends on it.
**Output (stdout):** one deployable interval per line, `start end`. If there is none, print
nothing.

**Part 1:** each following line is `start,end,type`, where `0 <= start <= end <= 10080`,
`type` is `allowed` or `freeze`, and the interval is `[start, end)`. If `start == end` the
interval is empty and can be ignored. Print all deployable intervals within the week.

```text
input:              output:
part1               540 570
540,600,allowed     585 600
570,585,freeze
```

Allowed `[540, 600)` minus freeze `[570, 585)` leaves `[540, 570)` and `[585, 600)`.
""",
    "parts": [
        {
            "title": "Allowed minus freeze",
            "description": """
Up to 100,000 lines, in any order.
""",
        },
        {
            "title": "Time zones, lead time, minimum length",
            "description": """
The second line is a configuration line, `utc_now,lead_time_minutes,min_continuous_minutes,k`:

- `utc_now`: the current UTC time, as a minute index within the week;
- `lead_time_minutes`: the earliest deployment start is `utc_now + lead_time_minutes`;
- `min_continuous_minutes`: the minimum continuous deployment duration;
- `k`: return at most the next `k` deployable windows.

Each following window line is `start,end,type,timezone_offset_minutes`, where `start` and
`end` are **local** minute indices within the week and the offset is the local time zone's
offset from UTC:

```text
UTC = local_time - timezone_offset_minutes
```

After converting, take modulo `10080`. If the converted interval crosses the week boundary,
split it into two intervals: for example, `[1380, 120)` becomes `[1380, 10080)` and `[0, 120)`.

The windows you print must also satisfy:

1. the start is not earlier than `utc_now + lead_time_minutes`;
2. the continuous length is at least `min_continuous_minutes`;
3. they are sorted by UTC start time;
4. there are at most `k` of them.

A deployable window that overlaps the earliest start time is trimmed: `[1000, 1100)` with
earliest start `1050` becomes `[1050, 1100)`.

```text
input:                      output:
part2                       1020 1030
1020,0,10,5                 1045 1080
540,600,allowed,-480
550,565,freeze,-480
```

The offset is `-480`, so `UTC = local + 480`: allowed becomes `[1020, 1080)` and freeze
`[1030, 1045)`. Subtracting leaves `[1020, 1030)` (length 10) and `[1045, 1080)` (length 35),
both at least 10 minutes long.

**Points the statement leaves open (our reading):**

- The two pieces of a split interval are separate windows, so each one must reach
  `min_continuous_minutes` on its own.
- The minimum length is checked **after** trimming at the earliest start.
- Convert an interval's start and keep its length: a whole-week interval `[0, 10080)` still
  covers the whole week after conversion. (Taking `% 10080` of both ends gives `[x, x)`, which
  is empty unless you treat `start == end` after conversion as a full wrap.)
- Times are not wrapped into next week: if `utc_now + lead_time_minutes` is `10080` or more,
  nothing qualifies. No test depends on this.
""",
        },
    ],
    "discussion": [
        "A window from Sunday 23:00 to Monday 01:00 UTC comes out as two pieces, and each must reach the minimum length on its own. When is that wrong, and how would you return it as one window?",
        "`utc_now + lead_time_minutes` can be past the end of the week, and windows earlier than `utc_now` come round again next week. How would you return truly 'the next k' windows?",
        "Real time zones have daylight saving. Why does a fixed offset per interval stop being enough?",
        "Thousands of services ask 'can I deploy now, and if not, when?' many times a minute. How would you serve that quickly?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- Read everything at once: `lines = sys.stdin.read().splitlines()`; skip blank lines and
  `.strip()` each one.
- Python's `%` is never negative for a positive divisor: `-60 % 10080 == 10020` (Java's `%`
  gives `-60`; use `Math.floorMod`).
- `print(start, end)` prints `540 570`: one space between arguments, a newline at the end.
- Intervals as `(start, end)` tuples sort with `sorted(...)`: by start, then end.
- Merge touching half-open intervals with `start <= last_end`.
- Write `merge` and `subtract` as separate small functions: part 2 reuses both unchanged.
""",
    "starter": '''import sys


def main() -> None:
    lines = [line.strip() for line in sys.stdin.read().splitlines() if line.strip()]
    if not lines:
        return
    mode, rows = lines[0], lines[1:]
    # part1: rows are "start,end,type"
    # part2: rows[0] is "utc_now,lead_time_minutes,min_continuous_minutes,k",
    #        the rest are "start,end,type,timezone_offset_minutes"
    # print one "start end" line per deployable window


if __name__ == "__main__":
    main()
''',
    "solution": DEPLOY_SOLUTION,
    "editorial": [],
    "tests": [
        TR(1, """
            result = _run('''
                part1
                540,600,allowed
                570,585,freeze
            ''')
        """, ["540 570", "585 600"], label="example from the statement"),
        TR(1, """
            result = _run('''
                part1
                100,200,allowed
                0,100,allowed
                150,180,allowed
            ''')
        """, ["0 200"], label="touching and nested allowed intervals merge"),
        TR(1, """
            result = _run('''
                part1
                100,200,allowed
                50,100,freeze
                200,300,freeze
                300,400,allowed
                250,450,freeze
                5000,6000,freeze
            ''')
        """, ["100 200"], label="freezes touching an edge, covering a window, outside everything"),
        TR(1, """
            result = _run('''
                part1
                0,1000,allowed
                100,200,freeze
                200,300,freeze
                250,400,freeze
                900,1000,freeze
            ''')
        """, ["0 100", "400 900"], label="overlapping and touching freezes"),
        TR(1, """
            result = _run('''
                part1
                10000,10080,allowed
                0,60,allowed
                30,60,freeze
                40,40,freeze
                70,70,allowed
            ''')
        """, ["0 30", "10000 10080"], label="ends at 10080; empty intervals are ignored"),
        TR(1, """
            result = [_run('''
                part1
                0,500,freeze
            '''), _run('''
                part1
                100,200,allowed
                50,250,freeze
            ''')]
        """, [[], []], label="nothing deployable: print nothing"),
        TR(1, """
            rows = ["part1"]
            for i in range(100_000):
                s = (i * 7919) % 10000
                rows.append(f"{s},{s + 20},allowed")
                if i % 50 == 0:
                    rows.append(f"{(i * 104729) % 10050},{(i * 104729) % 10050 + 3},freeze")
            out = _run("\\n".join(rows))
            result = [len(out), out[:2], out[-1]]
        """, [201, ["3 50", "53 100"], "10003 10019"], label="102,000 lines", time_limit_ms=4000),
        TR(1, "import random\n" + DEPLOY_BRUTE + textwrap.dedent('''
            rng = random.Random(3)
            ok = True
            for _ in range(40):
                rows = ["part1"]
                for _ in range(rng.randint(0, 6)):
                    s = rng.randint(0, 10080)
                    e = rng.randint(s, min(10080, s + rng.choice([0, 30, 500, 5000])))
                    rows.append(f"{s},{e},{rng.choice(['allowed', 'allowed', 'freeze'])}")
                text = "\\n".join(rows)
                ok = ok and _run(text) == _brute(text)
            result = ok
        '''), True, label="randomized against checking every minute"),
        TR(2, """
            result = _run('''
                part2
                1020,0,10,5
                540,600,allowed,-480
                550,565,freeze,-480
            ''')
        """, ["1020 1030", "1045 1080"], label="example from the statement"),
        TR(2, """
            result = _run('''
                part2
                0,0,1,10
                0,8820,allowed,-1380
            ''')
        """, ["0 120", "1380 10080"],
           label="the statement's split: UTC [1380, 10200) becomes [1380, 10080) and [0, 120)"),
        TR(2, """
            text = '''
                part2
                0,0,{},5
                0,180,allowed,120
            '''
            result = [_run(text.format(60)), _run(text.format(61))]
        """, [["0 60", "9960 10080"], ["9960 10080"]],
           label="UTC+2: Monday 00:00-03:00 is Sunday 22:00 to Monday 01:00 UTC; each piece checked alone"),
        TR(2, """
            text = '''
                part2
                1050,0,{},5
                1000,1100,allowed,0
            '''
            result = [_run(text.format(0)), _run(text.format(50)), _run(text.format(51))]
        """, [["1050 1100"], ["1050 1100"], []],
           label="the statement's trim; the minimum length counts after trimming, and exactly equal is fine"),
        TR(2, """
            result = _run('''
                part2
                550,50,1,5
                100,500,allowed,0
                550,600,allowed,0
                700,800,allowed,0
                900,960,allowed,0
            ''')
        """, ["700 800", "900 960"], label="lead time adds to utc_now; a window ending exactly at the earliest start is gone"),
        TR(2, """
            text = '''
                part2
                0,0,10,{}
                300,400,allowed,0
                100,200,allowed,0
                500,600,allowed,0
            '''
            result = [_run(text.format(2)), _run(text.format(0))]
        """, [["100 200", "300 400"], []], label="the first k by start time; k = 0 prints nothing"),
        TR(2, """
            result = _run('''
                part2
                0,0,1,5
                0,10080,allowed,0
                540,1020,freeze,-300
            ''')
        """, ["0 840", "1320 10080"], label="allowed and freeze in different time zones"),
        TR(2, """
            result = [_run('''
                part2
                0,0,1,5
                0,10080,allowed,0
                100,200,freeze,0
            '''), _run('''
                part2
                0,0,1,5
                0,10080,allowed,60
            ''')]
        """, [["0 100", "200 10080"], ["0 10080"]],
           label="a whole-week interval stays whole after conversion (our reading)"),
        TR(2, "import random\n" + DEPLOY_BRUTE + textwrap.dedent('''
            rng = random.Random(4)
            ok = True
            for _ in range(40):
                rows = ["part2", f"{rng.randint(0, 9500)},{rng.randint(0, 500)},{rng.choice([0, 1, 30, 120, 2000])},{rng.randint(0, 6)}"]
                for _ in range(rng.randint(0, 6)):
                    s = rng.randint(0, 10080)
                    e = rng.randint(s, min(10080, s + rng.choice([0, 60, 900, 10080])))
                    kind = rng.choice(["allowed", "allowed", "freeze"])
                    rows.append(f"{s},{e},{kind},{rng.choice([-1440, -480, -300, 0, 60, 330, 1440])}")
                text = "\\n".join(rows)
                ok = ok and _run(text) == _brute(text)
            result = ok
        '''), True, label="randomized against checking every minute"),
        TR(2, """
            rows = ["part2", "5000,30,45,100000"]
            for i in range(20_000):
                s = (i * 7919) % 10000
                rows.append(f"{s},{s + 60},{'freeze' if i % 200 == 0 else 'allowed'},{(i % 49 - 24) * 60}")
            out = _run("\\n".join(rows))
            result = [len(out), out[:2], out[-1]]
        """, [8, ['5060 5300', '5740 5980'], '9700 9760'], label="20,000 lines", time_limit_ms=4000),
    ],
}

PROBLEMS.append(DEPLOY)


# ============================================================ split tender payments
TENDER_SOLUTION = '''import bisect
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
        self.charges: dict[str, tuple[str, int]] = {}             # charge -> (customer, card total)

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
        self.charges[charge_id] = (customer, card_total)
        return ",".join([str(card_total)] + [f"{cid}:{amt}" for cid, amt in sorted(used.items())])

    def refund(self, charge_id: str, amount: int) -> str:
        customer, card_total = self.charges[charge_id]
        to_card = min(amount, card_total)
        store_credit = amount - to_card
        if store_credit:
            self.add_gift_card(customer, f"REFUND_{charge_id}", store_credit, NEVER)
        return f"{to_card},{store_credit}"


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
            _, _, charge_id, amount = fields
            out.append(tender.refund(charge_id, int(amount)))
    return out
'''

TENDER = {
    "id": "stripe-split-tender",
    "title": "Split Tender Payments",
    "difficulty": "Medium",
    "category": "Stripe",
    "tags": ["simulation", "hash map", "sorting", "money", "parsing", "binary search"],
    "entry": "process_events",
    "mode": "script",
    "target_minutes": 60,
    "timeout": 30,
    "description": """
*Reported from a Stripe online assessment (four cumulative parts).*

Stripe Terminal merchants let a customer pay one purchase with several payment methods, e.g.
$40 from a gift card and $60 from a credit card. Process a chronological stream of events:
each charge takes from the customer's **gift cards first**, and the rest goes to the credit card.

```python
def process_events(events: list[str], surcharge_rates: list[str]) -> list[str]: ...
```

Events, one per line:

```text
timestamp,ADD_GIFTCARD,customer_id,card_id,amount,valid_before
timestamp,CHARGE,charge_id,customer_id,amount,zip_code
timestamp,REFUND,charge_id,refund_amount
```

Return **one string per event**. A `CHARGE` returns `CC_CHARGE_AMOUNT,GIFT_CARD_ID:AMOUNT_USED,...`,
or just the credit-card amount if no gift card was debited. Other events return `""` unless a
part says otherwise. Amounts are non-negative integers in cents.

Guarantees: events are well-formed and chronological; `charge_id` and `card_id` values are
unique; every `REFUND` names an earlier `CHARGE`, at most once; ZIP codes are 5-digit strings.

**Part 1:** `ADD_GIFTCARD` adds to the customer's gift-card balance (each customer has at most
one card in this part). A `CHARGE` uses the gift card first: if it covers the amount, the credit
card pays 0; otherwise the whole gift-card balance is used and the rest goes to the credit card.
`surcharge_rates` is empty until part 3.

```python
process_events(["1,ADD_GIFTCARD,cust1,gc1,5000,10", "2,ADD_GIFTCARD,cust2,gc2,2000,15",
                "3,CHARGE,chg1,cust2,3000,10000", "4,CHARGE,chg2,cust1,3000,10000"], [])
# ["", "", "1000,gc2:2000", "0,gc1:3000"]
```
""",
    "parts": [
        {
            "title": "Basic split",
            "description": """
Up to 100,000 events.
""",
        },
        {
            "title": "Several cards, expiration",
            "description": """
Each card has its own balance, and a customer can hold several. A card is valid at time `T`
only if **`T < valid_before`**; from then on it's expired and its balance is gone for good.

- Use valid cards in order of **earliest expiration**, emptying each before the next; ties by
  the smaller `card_id`. Cards with **no expiration** go after all expiring ones (an
  `ADD_GIFTCARD` with an empty `valid_before` field is one; **our convention**).
- In the output, list the debited cards **sorted by `card_id`** (plain string order), not in
  the order they were used.

```python
process_events(["1,ADD_GIFTCARD,cust1,gc1,5000,10", "2,ADD_GIFTCARD,cust1,gc2,4000,5",
                "3,CHARGE,chg1,cust1,6000,10000", "11,CHARGE,chg2,cust1,1000,10000"], [])
# ["", "", "0,gc1:2000,gc2:4000", "1000"]        gc2 (expires at 5) is used first
```
""",
        },
        {
            "title": "ZIP surcharges",
            "description": """
`surcharge_rates` holds non-overlapping, inclusive ZIP ranges `start_zip-end_zip:rate`, e.g.
`90000-99999:0.05` for 5%. After the split, look up the charge's ZIP (rate 0 if it's in no
range) and surcharge **only the credit-card portion**: `CC = portion + portion × rate`. Gift
cards are never surcharged. The result is always a whole number of cents.

```python
process_events(["1,ADD_GIFTCARD,cust1,gc1,5000,10", "2,CHARGE,chg1,cust1,15000,90210"],
               ["80000-89999:0.02", "90000-99999:0.05"])
# ["", "10500,gc1:5000"]        (15000 - 5000) * 1.05
```
""",
        },
        {
            "title": "Refunds",
            "description": """
`refund_amount` is the total returned, surcharge included; it never exceeds what was paid.

- Refund to the **credit card first**, up to what that charge actually put on it (surcharge
  included).
- The rest becomes store credit: a new gift card `REFUND_{charge_id}` for the same customer,
  with **no expiration**, usable by later charges like any other non-expiring card.
- A `REFUND` returns `CC_REFUND,GC_REFUND`.

```python
process_events(["1,ADD_GIFTCARD,cust1,gc1,5000,10", "2,CHARGE,chg1,cust1,15000,90210",
                "3,REFUND,chg1,12000"], ["90000-99999:0.05"])
# ["", "10500,gc1:5000", "10500,1500"]
```
""",
        },
    ],
    "discussion": [
        "Uppercase IDs sort before lowercase ones (`REFUND_chg_1` < `gc_2`). Would you sort case-insensitively in production? Why does the OA's plain sort matter here?",
        "A refund goes to the card first, then store credit. When would a merchant want the opposite, and how would you make the policy configurable?",
        "Floats for `0.05` and `10000 * 1.05`: what can go wrong, and why are `Fraction` / `Decimal` / integer basis points safer?",
        "Millions of customers with thousands of cards each: how would you avoid re-sorting a customer's cards on every charge?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `Fraction("0.05")` is exactly 1/20; `10000 * (1 + Fraction("0.05"))` is exactly `10500`.
  With floats, `10000 * 1.05` is `10500.000000000002`, and `int()` of a value just below a
  whole number truncates wrongly.
- Sort by several keys: `sorted(cards, key=lambda c: (c.valid_before, c.card_id))`;
  `float("inf")` sorts after every int, handy for "never expires".
- Plain string sort is by code point: `"REFUND_x" < "gc_1"` because `"R" < "g"`.
- `bisect.bisect_right(starts, z) - 1` finds the range that could contain `z`.
- `_, _, customer, card_id, amount, *rest = fields` unpacks a line with an optional tail.
""",
    "starter": '''def process_events(events: list[str], surcharge_rates: list[str]) -> list[str]:
    pass
''',
    "solution": TENDER_SOLUTION,
    "editorial": [
        """
**Idea:** a dict from customer to gift-card balance. A charge takes `min(balance, amount)`
from the card and the rest goes to the credit card.

**Steps:** split each event on commas and dispatch on the second field. `ADD_GIFTCARD`: record
the card and its balance; return `""`. `CHARGE`: `used = min(balance, amount)`; output
`f"{amount - used},{card}:{used}"`, or just `f"{amount}"` if `used` is 0.

**Complexity:** O(1) per event.

**Pitfalls:** printing `gc1:0` for an empty card; forgetting the `""` for non-charge events
(one output per event); using another customer's card.
""",
        """
**Idea:** a list of cards per customer. On a charge, drop expired cards (`now >=
valid_before`), sort the rest by `(valid_before, card_id)` with "never" as infinity, and drain
them in that order. Print the debits sorted by `card_id`.

**Steps:** `valid = [c for c in cards if now < c.valid_before]`; loop over
`sorted(valid, key=...)` taking `min(c.balance, remaining)`; record `used[card_id]`; output
`[cc] + [f"{cid}:{amt}" for cid, amt in sorted(used.items())]`.

**Complexity:** O(c log c) per charge for c cards of that customer.

**Pitfalls:** `<=` instead of `<` (a card at exactly `valid_before` is expired); printing in
use order; letting an expired balance come back; case-insensitive sorting (the OA uses plain
string order).
""",
        """
**Idea:** split first, then surcharge only what's left for the credit card.

**Steps:** parse each range into `(low, high, Fraction(rate))`; for a charge, find the range
containing the ZIP (a scan, or `bisect` on sorted starts); `cc = int(portion * (1 + rate))`.

**Complexity:** O(log m) per lookup with `bisect` for m ranges.

**Pitfalls:** surcharging the whole amount; comparing ZIPs as numbers vs strings (both work
for 5-digit strings, but be consistent); float rates giving `10499` after `int()`;
exclusive range ends (they're inclusive).
""",
        """
**Idea:** remember each charge's customer and its credit-card total (with surcharge). A refund
sends `min(refund, card_total)` to the card and the rest to a new non-expiring card.

**Steps:** `charges[charge_id] = (customer, cc)` in `charge`. `refund`: `to_card = min(amount,
cc)`, `store = amount - to_card`; add `GiftCard(f"REFUND_{charge_id}", store, inf)`; return
`f"{to_card},{store}"`.

**Complexity:** O(1) per refund.

**Pitfalls:** capping at the pre-surcharge portion; giving the store credit an expiration;
using the refund card before expiring cards (it goes last, being non-expiring); printing it
in use order rather than sorted (`REFUND_chg_1` sorts before `gc_2`).
""",
    ],
    "tests": [
        T(1, """
            result = process_events(["1,ADD_GIFTCARD,cust1,gc1,5000,10", "2,ADD_GIFTCARD,cust2,gc2,2000,15",
                                     "3,CHARGE,chg1,cust2,3000,10000", "4,CHARGE,chg2,cust1,3000,10000"], [])
        """, ["", "", "1000,gc2:2000", "0,gc1:3000"], label="example from the statement"),
        T(1, """
            result = process_events(["1,CHARGE,c1,alice,2500,10000", "2,ADD_GIFTCARD,bob,gb,900,100",
                                     "3,CHARGE,c2,alice,100,10000", "4,CHARGE,c3,bob,900,10000",
                                     "5,CHARGE,c4,bob,50,10000"], [])
        """, ["2500", "", "100", "0,gb:900", "50"],
           label="no card: credit card only; exact cover; an emptied card isn't printed"),
        T(1, """
            result = process_events(["1,ADD_GIFTCARD,u,g,3000,50", "2,CHARGE,a,u,1000,10000",
                                     "3,CHARGE,b,u,1500,10000", "4,CHARGE,c,u,1000,10000"], [])
        """, ["", "0,g:1000", "0,g:1500", "500,g:500"], label="one card drained over several charges"),
        T(1, """
            events = [f"{i},ADD_GIFTCARD,cust{i},gc{i},{(i * 9973) % 2_000_000},{10**9}" for i in range(500)]
            events += [f"{500 + i},CHARGE,ch{i},cust{(i * 7) % 500},{(i * 53) % 1500},10000" for i in range(99_500)]
            out = process_events(events, [])
            result = [len(out), out[500], out[501], out[-1], sum(o.startswith("0,") for o in out)]
        """, [100000, "0", "0,gc7:53", "0,gc493:947", 94996], label="100,000 events", time_limit_ms=6000),
        T(2, """
            result = process_events(["1,ADD_GIFTCARD,cust1,gc1,5000,10", "2,ADD_GIFTCARD,cust1,gc2,4000,5",
                                     "3,CHARGE,chg1,cust1,6000,10000", "11,CHARGE,chg2,cust1,1000,10000"], [])
        """, ["", "", "0,gc1:2000,gc2:4000", "1000"], label="example from the statement"),
        T(2, """
            result = process_events(["1,ADD_GIFTCARD,u,soon,500,10", "2,ADD_GIFTCARD,u,later,500,20",
                                     "10,CHARGE,a,u,700,10000", "20,CHARGE,b,u,100,10000"], [])
        """, ["", "", "200,later:500", "100"],
           label="at exactly valid_before a card is expired, and its balance is lost"),
        T(2, """
            result = process_events(["1,ADD_GIFTCARD,u,zeta,100,9", "2,ADD_GIFTCARD,u,Beta,100,9",
                                     "3,ADD_GIFTCARD,u,alpha,100,9", "4,CHARGE,a,u,150,10000"], [])
        """, ["", "", "", "0,Beta:100,alpha:50"],
           label="same expiry: smaller card_id first ('B' < 'a'); output sorted by card_id"),
        T(2, """
            result = process_events(["1,ADD_GIFTCARD,u,forever,1000,", "2,ADD_GIFTCARD,u,yearly,300,500",
                                     "3,ADD_GIFTCARD,u,daily,200,40", "4,CHARGE,a,u,600,10000"], [])
        """, ["", "", "", "0,daily:200,forever:100,yearly:300"],
           label="no expiration (empty valid_before, our convention) is used last"),
        T(3, """
            result = process_events(["1,ADD_GIFTCARD,cust1,gc1,5000,10", "2,CHARGE,chg1,cust1,15000,90210"],
                                    ["80000-89999:0.02", "90000-99999:0.05"])
        """, ["", "10500,gc1:5000"], label="example from the statement"),
        T(3, """
            result = process_events(["1,CHARGE,a,u,10000,80000", "2,CHARGE,b,u,10000,89999",
                                     "3,CHARGE,c,u,10000,90000", "4,CHARGE,d,u,10000,79999",
                                     "5,ADD_GIFTCARD,u,g,20000,99", "6,CHARGE,e,u,20000,99999"],
                                    ["90000-99999:0.05", "80000-89999:0.02"])
        """, ["10200", "10200", "10500", "10000", "", "0,g:20000"],
           label="inclusive range ends; no range: rate 0; fully gift-card paid: no surcharge"),
        T(3, """
            result = process_events(["1,CHARGE,a,u,100,01234", "2,CHARGE,b,u,10000,00500"],
                                    ["00000-00999:0.1", "01000-01999:0.15"])
        """, ["115", "11000"], label="ZIPs with leading zeros; 100 * 1.15 is 114.99999999999999 as a float"),
        T(4, """
            result = process_events(["1,ADD_GIFTCARD,cust1,gc1,5000,10", "2,CHARGE,chg1,cust1,15000,90210",
                                     "3,REFUND,chg1,12000"], ["90000-99999:0.05"])
        """, ["", "10500,gc1:5000", "10500,1500"], label="example from the statement"),
        T(4, """
            result = process_events(["1,ADD_GIFTCARD,cust_1,gc_1,10000,10", "2,CHARGE,chg_1,cust_1,20000,15000",
                                     "3,REFUND,chg_1,21000", "15,CHARGE,chg_2,cust_1,5000,15000",
                                     "16,ADD_GIFTCARD,cust_1,gc_2,3000,20", "17,CHARGE,chg_3,cust_1,9000,15000"],
                                    ["10000-20000:0.10"])
        """, ["", "11000,gc_1:10000", "11000,10000", "0,REFUND_chg_1:5000", "",
              "1100,REFUND_chg_1:5000,gc_2:3000"], label="example: the refund card is reused, after expiring cards"),
        T(4, """
            result = process_events(["1,CHARGE,a,u,4000,10000", "2,REFUND,a,4000", "3,CHARGE,b,u,100,10000",
                                     "4,CHARGE,c,v,4000,10000", "5,REFUND,c,1000"], [])
        """, ["4000", "4000,0", "100", "4000", "1000,0"],
           label="refund entirely to the card: no store credit to use later"),
        T(4, """
            result = process_events(["1,ADD_GIFTCARD,u,g,1000,100", "2,CHARGE,a,u,800,10000", "3,REFUND,a,800",
                                     "4,ADD_GIFTCARD,w,x,5,100", "5,CHARGE,b,w,5,10000", "6,REFUND,b,5",
                                     "7,CHARGE,c,u,1000,10000"], [])
        """, ["", "0,g:800", "0,800", "", "0,x:5", "0,5", "0,REFUND_a:800,g:200"],
           label="a gift-card-only charge refunds entirely as store credit"),
    ],
}

PROBLEMS.append(TENDER)


# ============================================================ financial account ledger
LEDGER_SOLUTION = '''import heapq
from collections import defaultdict

CUTOFF_HOUR = {"WIRE": 17, "ACH": 20}
ACH_DAILY_LIMIT = 5_000_000
ACH_WEEKLY_LIMIT = 10_000_000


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
        self.ach_by_day: dict[tuple[str, int], int] = defaultdict(int)
        self.ach_by_week: dict[tuple[str, int], int] = defaultdict(int)

    def init(self, account: str, balance: int) -> None:
        self.balances.setdefault(account, balance)          # only the first INIT counts

    def fund(self, day: int, hour: int, account: str, method: str, amount: int) -> None:
        if account not in self.balances:
            return
        effective = effective_day(method, day, hour)
        if method == "ACH":
            day_key, week_key = (account, effective), (account, (effective - 1) // 7)
            if (self.ach_by_day[day_key] + amount > ACH_DAILY_LIMIT
                    or self.ach_by_week[week_key] + amount > ACH_WEEKLY_LIMIT):
                return                                      # rejected: uses no limit
            self.ach_by_day[day_key] += amount
            self.ach_by_week[week_key] += amount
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
'''

LEDGER_BRUTE = '''
def _brute(commands):
    balances, funds, achs, out = {}, [], [], []
    weekend = lambda d: d % 7 in (6, 0)
    for c in commands:
        p = c.split()
        if p[0] == "INIT":
            balances.setdefault(p[1], int(p[-1]))
            continue
        d, _, h = p[1].partition(",")
        d, h = int(d), int(h or 0)
        if p[0] == "FUND":
            acct, method, amount = p[2], p[3], int(p[4])
            if acct not in balances:
                continue
            e = d
            if method != "STABLECOIN" and (weekend(e) or h >= {"WIRE": 17, "ACH": 20}[method]):
                e += 1
                while weekend(e):
                    e += 1
            s = e
            if method == "ACH":
                used_day = sum(a for ac, ed, a in achs if ac == acct and ed == e)
                used_week = sum(a for ac, ed, a in achs if ac == acct and (ed - 1) // 7 == (e - 1) // 7)
                if used_day + amount > 5_000_000 or used_week + amount > 10_000_000:
                    continue
                achs.append((acct, e, amount))
                s += 1
                while weekend(s):
                    s += 1
            funds.append((acct, s, amount))
        else:
            acct = p[2]
            out.append(str(balances[acct] + sum(a for ac, s, a in funds if ac == acct and s <= d))
                       if acct in balances else "FAILURE")
    return ",".join(out)
'''

LEDGER = {
    "id": "stripe-ledger",
    "title": "Financial Account Ledger",
    "difficulty": "Medium",
    "category": "Stripe",
    "tags": ["simulation", "heap", "hash map", "calendar rules", "parsing"],
    "entry": "process_ledger",
    "mode": "script",
    "target_minutes": 60,
    "timeout": 30,
    "description": """
*Reported from a Stripe online assessment (four cumulative parts, about an hour).*

Process funding requests for financial accounts and answer balance queries.

```python
def process_ledger(commands: list[str]) -> str: ...
```

Return the `BALANCE` results **in query order, joined by commas** (`""` if there are none).
Amounts are in minor units (cents).

```text
INIT <account_id> <starting_balance>
FUND <day> <account_id> <method> <amount>
BALANCE <day> <account_id>
```

Guarantees: 1–1000 well-formed commands; account ids have no spaces; every `INIT` comes before
the timestamped commands, and only an account's **first** `INIT` counts; starting balances are
non-negative and funding amounts positive.

**Part 1:** `INIT` creates an account whose starting balance is settled at once. `FUND` adds a
funding request (ignore it if the account doesn't exist). **WIRE** settles on the submission
day; **ACH** settles one day later. `BALANCE` returns the starting balance plus the funds from
**earlier** commands that have settled by that day, or `FAILURE` for an unknown account.
Commands are chronological, and same-day commands keep their input order. In this part every
day is a weekday and no ACH settlement crosses a weekend; day 1 is Monday.

```python
process_ledger(["INIT acct_1 10000", "FUND 1 acct_1 WIRE 5000", "FUND 1 acct_1 ACH 3000",
                "BALANCE 1 acct_1", "BALANCE 2 acct_1"])
# "15000,18000"
```

One report shows `INIT acct_1 USD 100` (with a currency) in an example; the reference here
accepts both forms by reading the balance from the last field.
""",
    "parts": [
        {
            "title": "Funding with settlement",
            "description": """
Up to 1,000 commands.
""",
        },
        {
            "title": "Business days",
            "description": """
Days 6 and 7 of each week are Saturday and Sunday: day `d` is a weekend day when
`d % 7 == 6` or `d % 7 == 0`.

- **WIRE** settles on its submission day, but a weekend submission settles the following Monday.
- **ACH** settles **one business day** after submission. A weekend submission counts as
  submitted the following Monday, then gets the one-business-day delay.
- New method **STABLECOIN** settles on its submission day, weekends included.

```python
process_ledger(["INIT acct_1 0", "FUND 5 acct_1 WIRE 5000", "BALANCE 5 acct_1",
                "FUND 6 acct_1 STABLECOIN 1000", "BALANCE 6 acct_1", "FUND 6 acct_1 ACH 2000",
                "BALANCE 8 acct_1", "BALANCE 9 acct_1"])
# "5000,6000,6000,8000"        the Saturday ACH counts as Monday (8) and settles Tuesday (9)
```
""",
        },
        {
            "title": "Cutoff times",
            "description": """
Timestamps can now be `day,hour` (hours 0–23), as in `FUND 1,16 acct_1 WIRE 5000`; a bare `day`
still works and means hour 0. Timestamps are strictly increasing.

- Cutoffs: **WIRE 17**, **ACH 20**. A weekday submission **before** the cutoff uses that day;
  **at or after** it, the next business day.
- Weekend WIRE and ACH submissions use the following Monday at any hour. STABLECOIN ignores
  cutoffs and weekends.
- Apply part 2's settlement rules to this **effective** day.
- Settlement is by calendar day: funds settling on day `d` are visible to later `BALANCE`
  commands on day `d` at any hour, but never to a command before the `FUND` itself.

```python
process_ledger(["INIT acct_1 0", "FUND 1,16 acct_1 WIRE 5000", "FUND 1,17 acct_1 WIRE 3000",
                "BALANCE 1,18 acct_1", "BALANCE 2,0 acct_1"])
# "5000,8000"
```
""",
        },
        {
            "title": "ACH limits",
            "description": """
ACH requests have per-account limits: **5,000,000 per effective business day** and
**10,000,000 per week** (days 1–7 are week 1, 8–14 week 2, ...). Count each request on its
**effective** submission day (after the cutoff and weekend adjustment).

Reject the **whole** request if either limit would be exceeded (reaching a limit exactly is
fine). A rejected request never settles and uses neither limit. WIRE and STABLECOIN have no
limits.

```python
process_ledger(["INIT acct_1 0", "FUND 1,10 acct_1 ACH 5000000", "FUND 1,11 acct_1 ACH 1000",
                "FUND 1,21 acct_1 ACH 4000000", "BALANCE 2,0 acct_1", "BALANCE 3,0 acct_1",
                "FUND 3,10 acct_1 ACH 2000000", "BALANCE 4,0 acct_1"])
# "5000000,9000000,9000000"
```

The 1,000 ACH is over day 1's limit; the 21:00 request counts on day 2; the day-3 request would
take week 1 to 11,000,000.
""",
        },
    ],
    "discussion": [
        "Real calendars have holidays. How would you change `next_business_day`, and where would the holiday list come from?",
        "Why keep pending funds in a heap keyed by settlement day instead of re-scanning every request on each BALANCE? When would the scan be fine?",
        "A rejected ACH request is silently dropped here. What should a real API return, and should a retry the next day go through automatically?",
        "Two FUND commands arrive at the same timestamp from different servers. What ordering guarantees do you need for the limits to be correct?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `"5,16".partition(",")` gives `("5", ",", "16")`; `"5".partition(",")` gives `("5", "", "")`,
  so `int(hour or 0)` handles both timestamp forms.
- `dict.setdefault(k, v)` sets only if `k` is missing: "first INIT wins" in one call.
- `PriorityQueue<long[]>` → `heapq` with tuples `(settle_day, seq, account, amount)`; the
  sequence number breaks ties so tuples never compare further.
- `defaultdict(int)` keyed by tuples `(account, day)` / `(account, week)` for the limits.
- Python's `%` is never negative for positive divisors, so `d % 7 in (6, 0)` is safe.
""",
    "starter": '''def process_ledger(commands: list[str]) -> str:
    pass
''',
    "solution": LEDGER_SOLUTION,
    "editorial": [
        """
**Idea:** keep each account's settled balance plus a list of pending funds with their
settlement day. A `BALANCE` on day `d` first settles everything due by `d`.

**Steps:** `INIT`: `balances.setdefault(acct, amount)`. `FUND`: skip unknown accounts; settle
day = `day` for WIRE, `day + 1` for ACH; push `(settle_day, seq, acct, amount)` on a heap.
`BALANCE`: pop while the top is due by `day`, crediting balances; append the balance or
`FAILURE`. Return `",".join(results)`.

**Complexity:** O(n log n).

**Pitfalls:** counting funds submitted after the query; a second `INIT` overwriting the first;
crediting funds for an unknown account; returning a list instead of one string.
""",
        """
**Idea:** two small helpers do all the calendar work: `is_weekend(d)` and
`next_business_day(d)` (the first business day strictly after `d`).

**Steps:** WIRE: `effective = d` on weekdays, `next_business_day(d)` on weekends; settle
on `effective`. ACH: same effective day, settle on `next_business_day(effective)`.
STABLECOIN: settle on `d`.

**Complexity:** O(1) per request (at most two weekend days to skip).

**Pitfalls:** ACH on Friday settling Saturday; a Saturday ACH settling Monday instead of
Tuesday; `d % 7 == 6 or d % 7 == 7` (never true: Sunday is `0`).
""",
        """
**Idea:** compute an **effective submission day** first: weekend or at/after the cutoff →
`next_business_day(day)`. Settlement uses part 2's rules on that day. Balances still compare
whole days.

**Steps:** parse `day,hour` with `partition`, hour 0 if missing. STABLECOIN skips the
adjustment. `BALANCE` ignores the hour (settlement is by day).

**Complexity:** unchanged.

**Pitfalls:** `hour > cutoff` (at the cutoff is already late); applying the cutoff on
weekends twice (Saturday 21:00 is still Monday, not Tuesday); comparing hours for
settlement visibility; breaking whole-day inputs from parts 1–2.
""",
        """
**Idea:** two counters per account: ACH accepted per effective day and per week
(`(effective - 1) // 7`). Check both before changing either.

**Steps:** in `fund` for ACH: if `day_total + amount > 5_000_000` or `week_total + amount >
10_000_000`, return without scheduling; otherwise add to both and schedule.

**Complexity:** O(1) per check.

**Pitfalls:** counting on the calendar day instead of the effective day; `>=` (reaching the
limit exactly is allowed); incrementing one counter before the other check fails; weeks as
`day // 7` (day 7, Sunday, would be week 1 instead of week 0).
""",
    ],
    "tests": [
        T(1, """
            result = process_ledger(["INIT acct_1 10000", "FUND 1 acct_1 WIRE 5000", "FUND 1 acct_1 ACH 3000",
                                     "BALANCE 1 acct_1", "BALANCE 2 acct_1"])
        """, "15000,18000", label="example from the statement"),
        T(1, """
            result = process_ledger(["INIT a 100", "INIT a 999", "INIT b USD 50", "FUND 1 ghost WIRE 5",
                                     "BALANCE 1 ghost", "BALANCE 1 a", "FUND 1 a WIRE 10", "BALANCE 1 a",
                                     "BALANCE 2 b"])
        """, "FAILURE,100,110,50",
           label="first INIT wins; unknown accounts; a query sees only earlier commands"),
        T(1, """
            result = process_ledger(["INIT a 0", "FUND 2 a ACH 7", "FUND 3 a ACH 11", "BALANCE 3 a",
                                     "BALANCE 4 a", "FUND 4 a WIRE 1"])
        """, "7,18", label="ACH settles the next day"),
        T(1, """
            result = process_ledger(["INIT a 5", "FUND 1 a WIRE 5"])
        """, "", label="no BALANCE: empty string"),
        T(2, """
            result = process_ledger(["INIT acct_1 0", "FUND 5 acct_1 WIRE 5000", "BALANCE 5 acct_1",
                                     "FUND 6 acct_1 STABLECOIN 1000", "BALANCE 6 acct_1", "FUND 6 acct_1 ACH 2000",
                                     "BALANCE 8 acct_1", "BALANCE 9 acct_1"])
        """, "5000,6000,6000,8000", label="example from the statement"),
        T(2, """
            result = process_ledger(["INIT a 0", "FUND 5 a ACH 1", "FUND 6 a WIRE 10", "FUND 7 a STABLECOIN 100",
                                     "FUND 7 a ACH 1000", "BALANCE 7 a", "BALANCE 8 a", "BALANCE 9 a",
                                     "FUND 13 a WIRE 10000", "BALANCE 14 a", "BALANCE 15 a"])
        """, "100,111,1111,1111,11111",
           label="Friday ACH -> Monday; weekend WIRE -> Monday; Sunday ACH -> Tuesday; week 2"),
        T(3, """
            result = process_ledger(["INIT acct_1 0", "FUND 1,16 acct_1 WIRE 5000", "FUND 1,17 acct_1 WIRE 3000",
                                     "BALANCE 1,18 acct_1", "BALANCE 2,0 acct_1"])
        """, "5000,8000", label="example from the statement"),
        T(3, """
            result = process_ledger(["INIT a 0", "FUND 5,19 a ACH 1", "FUND 5,20 a ACH 10", "FUND 5,22 a WIRE 100",
                                     "FUND 6,3 a WIRE 1000", "FUND 6,23 a STABLECOIN 10000", "BALANCE 6,23 a",
                                     "BALANCE 8,1 a", "BALANCE 9,0 a"])
        """, "10000,11101,11111",
           label="Friday before/at cutoff; weekend at any hour -> Monday; STABLECOIN ignores both"),
        T(3, """
            result = process_ledger(["INIT a 0", "BALANCE 2,8 a", "FUND 2,9 a WIRE 50", "BALANCE 2,10 a",
                                     "FUND 3 a ACH 5", "BALANCE 3,1 a", "BALANCE 4 a"])
        """, "0,50,50,55", label="same-day visibility; a bare day is hour 0"),
        T(4, """
            result = process_ledger(["INIT acct_1 0", "FUND 1,10 acct_1 ACH 5000000", "FUND 1,11 acct_1 ACH 1000",
                                     "FUND 1,21 acct_1 ACH 4000000", "BALANCE 2,0 acct_1", "BALANCE 3,0 acct_1",
                                     "FUND 3,10 acct_1 ACH 2000000", "BALANCE 4,0 acct_1"])
        """, "5000000,9000000,9000000", label="example from the statement"),
        T(4, """
            result = process_ledger(["INIT a 0", "INIT b 0",
                                     "FUND 1,1 a ACH 5000000", "FUND 2,1 a ACH 5000000", "FUND 3,1 a ACH 1",
                                     "FUND 3,2 b ACH 5000000", "FUND 3,3 a WIRE 7", "FUND 3,4 a STABLECOIN 9000000",
                                     "FUND 6,1 a ACH 3000000", "FUND 8,1 a ACH 2000000", "BALANCE 10,0 a",
                                     "BALANCE 10,0 b"])
        """, "24000007,5000000",
           label="exactly at the limits is fine; weekly limit; accounts separate; Saturday ACH counts on Monday"),
        T(4, """
            result = process_ledger(["INIT a 0", "FUND 1,1 a ACH 4000000", "FUND 1,2 a ACH 2000000",
                                     "FUND 1,3 a ACH 1000000", "FUND 1,4 a ACH 1", "BALANCE 2,5 a"])
        """, "5000000", label="a rejected request uses no limit"),
        T(4, "import random\n" + LEDGER_BRUTE + textwrap.dedent('''
            rng = random.Random(8)
            ok = True
            for _ in range(200):
                commands = ["INIT a 0", "INIT b 100"]
                day, hour = 1, 0
                for _ in range(rng.randint(1, 30)):
                    hour += rng.randint(1, 8)
                    if hour > 23:
                        day, hour = day + rng.randint(1, 3), rng.randint(0, 5)
                    ts = f"{day},{hour}" if rng.random() < 0.8 else str(day) if hour == 0 else f"{day},{hour}"
                    acct = rng.choice("abc")
                    if rng.random() < 0.6:
                        method = rng.choice(["ACH", "ACH", "WIRE", "STABLECOIN"])
                        commands.append(f"FUND {ts} {acct} {method} {rng.choice([1, 500, 1000000, 2500000, 5000000])}")
                    else:
                        commands.append(f"BALANCE {ts} {acct}")
                ok = ok and process_ledger(commands) == _brute(commands)
            result = ok
        '''), True, label="randomized against recomputing every balance from scratch"),
    ],
}

PROBLEMS.append(LEDGER)


# ============================================================ asynchronous event processing
EVENTS_SOLUTION = '''from dataclasses import dataclass

BLOCK_AT = 80   # a risk score at or above this blocks the merchant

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
        self.blocked: set[str] = set()              # merchants blocked for good

    def process(self, line: str) -> None:
        event_id, time, event_type, payment_id, action, merchant_id, amount = line.split(",")
        if event_id in self.seen:                   # the first row with this id used it up
            return
        self.seen.add(event_id)

        if event_type == "merchant_update":
            if int(amount) >= BLOCK_AT:
                self.blocked.add(merchant_id)
            return
        if event_type == "refund":
            action = "refund"
        elif event_type != "payment":
            return

        payment = self.payments.get(payment_id)
        if action not in VALID[payment.state if payment else None]:
            return                                  # out of order: ignore it entirely
        if action == "authorize" and payment.merchant_id in self.blocked:
            return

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
'''

EVENTS_BRUTE = '''
def _brute(events):
    """Replay every payment on its own from the first row of each event_id."""
    first, seen = [], set()
    for line in events:
        row = line.split(",")
        if row[0] not in seen:
            seen.add(row[0])
            first.append(row)
    blocked_from = {}                      # merchant -> index of the first blocking update
    for i, row in enumerate(first):
        if row[2] == "merchant_update" and int(row[6]) >= 80:
            blocked_from.setdefault(row[5], i)
    results = []
    for pid in dict.fromkeys(row[3] for row in first if row[2] in ("payment", "refund")):
        state = merchant = created_at = None
        auth = cap = last = 0
        for i, (eid, t, etype, p, action, m, amount) in enumerate(first):
            if p != pid or etype not in ("payment", "refund"):
                continue
            if etype == "refund":
                action = "refund"
            if action == "create" and state is None:
                state, merchant, last, created_at = "created", m, int(t), i
            elif action == "authorize" and state in ("created", "authorized"):
                if blocked_from.get(merchant, len(first)) < i:
                    continue
                state, auth, last = "authorized", auth + int(amount), int(t)
            elif action == "capture" and state in ("authorized", "partially_captured"):
                cap, last = cap + int(amount), int(t)
                state = "successful" if cap == auth else "partially_captured"
            elif action == "refund" and state == "successful":
                state, last = "refunded", int(t)
        if state is not None:
            results.append((created_at, f"{pid},{merchant},{state},{auth},{cap},{last}"))
    return [row for _, row in sorted(results)]
'''

EVENTS = {
    "id": "stripe-async-events",
    "title": "Asynchronous Event Processing",
    "difficulty": "Medium",
    "category": "Stripe",
    "tags": ["state machine", "hash map", "idempotency", "simulation", "parsing"],
    "entry": "process_events",
    "mode": "script",
    "target_minutes": 60,
    "timeout": 30,
    "description": """
*Reported from a Stripe online assessment (four cumulative parts). This version is about 99% the
same as the reported question; the part 2 note is kept word for word. The tests follow the
statement's table of state changes and the outputs it shows.*

Stripe handles a lot of work as **asynchronous events** (think API calls), which spreads load
over time and keeps the system reliable during traffic spikes. Build a small system that
receives these events and aggregates them into the current state of each payment.
**Events with the same `event_id` must not be processed again.**

```python
def process_events(events: list[str]) -> list[str]: ...
```

The events are in the order they were **received**. Each one is a CSV row of seven fields:

```text
event_id,event_time,event_type,payment_id,payment_event_type,merchant_id,amount
```

- `event_id`: unique id of the event; `event_time`: an integer.
- `event_type`: `payment`, `refund` or `merchant_update`.
- `payment_event_type`: `create`, `authorize` or `capture` (payment events only).
- `merchant_id` is only present on `create` events; `amount` only on `authorize` and
  `capture`. A missing value is written `-`.

**Output:** one row per payment, comma-separated, no header, in the order the payments were
**created** (the order their `create` event was first processed):

```text
payment_id,merchant_id,state,amount_authorized,amount_captured,last_event_at
```

Numeric columns are `0` until something accumulates (e.g. `payment_1,merchant_1,created,0,0,0`).
`last_event_at` is the `event_time` of the last event that changed the payment. The output
never contains `-`. (In every reported example, times increase in the order events are
received, so "latest received" and "largest time" agree; the tests keep to that.)

*In the OA the input came on stdin for custom testing (a line with `n`, then `n` event rows),
and you completed the function. Here the tests call `process_events` directly.*

Guarantees: rows are well-formed; amounts are positive integers; a payment only ever belongs
to one merchant; the amount captured never exceeds the amount authorized.

**Part 1: aggregating payment states.** Only `payment` events. A basic payment has two stages:
**authorization** (the buyer approves the amount; no money moves) and **capture** (the
merchant takes the money, possibly in several captures). There can be several `authorize`
and several `capture` events for one payment; amounts add up.

- `create` makes the payment, in state `created`.
- `authorize` adds to `amount_authorized`; the state becomes `authorized`.
- `capture` adds to `amount_captured`. The state becomes `successful` once
  `amount_captured == amount_authorized`, otherwise `partially_captured`.

The valid changes:

| Current state | Valid events |
|---|---|
| payment doesn't exist | `create` |
| `created` | `authorize` |
| `authorized` | `authorize`, `capture` |
| `partially_captured` | `capture` |
| `successful` | (none) |

In this part, events always arrive in a valid order.

```python
process_events([
    "evt_1,0,payment,payment_1,create,merchant_1,-",
    "evt_2,1,payment,payment_2,create,merchant_2,-",
    "evt_3,2,payment,payment_1,authorize,-,10",
    "evt_4,3,payment,payment_2,authorize,-,25",
    "evt_5,4,payment,payment_1,capture,-,10",
    "evt_6,5,payment,payment_2,capture,-,5",
])
# ["payment_1,merchant_1,successful,10,10,4",
#  "payment_2,merchant_2,partially_captured,25,5,5"]

process_events([
    "evt_1,0,payment,payment_1,create,merchant_1,-",
    "evt_2,1,payment,payment_2,create,merchant_2,-",
    "evt_3,2,payment,payment_1,authorize,-,10",
    "evt_4,3,payment,payment_1,authorize,-,10",
    "evt_5,4,payment,payment_2,authorize,-,15",
    "evt_6,5,payment,payment_1,capture,-,10",
    "evt_6,5,payment,payment_1,capture,-,10",
    "evt_7,6,payment,payment_2,capture,-,15",
])
# ["payment_1,merchant_1,partially_captured,20,10,5",
#  "payment_2,merchant_2,successful,15,15,6"]
```

In the second example `amount_captured` isn't updated twice: the repeated row has an
`event_id` that was already processed.
""",
    "parts": [
        {
            "title": "Aggregating payment states",
            "description": """
Up to 100,000 events.
""",
        },
        {
            "title": "Ignoring out-of-order events",
            "description": """
Events now arrive in any order. Only events that are valid for the payment's current state
(the table above) are processed; **invalid events are simply ignored**: they change nothing,
including `last_event_at`. For example, a `partially_captured` payment doesn't accept an
`authorize`.

The first row received with an `event_id` uses that id up **even when its change is
invalid**: a later row with the same id is still a repeat and is skipped.

```python
process_events([
    "evt_1,0,payment,payment_1,create,merchant_1,-",
    "evt_2,1,payment,payment_2,capture,-,20",
    "evt_3,2,payment,payment_1,capture,-,10",
    "evt_4,3,payment,payment_2,create,merchant_2,-",
    "evt_5,4,payment,payment_1,authorize,-,10",
    "evt_6,5,payment,payment_2,authorize,-,20",
    "evt_7,6,payment,payment_1,capture,-,10",
    "evt_8,7,payment,payment_1,authorize,-,5",
    "evt_9,8,payment,payment_2,capture,-,10",
    "evt_10,9,payment,payment_2,capture,-,10",
])
# ["payment_1,merchant_1,successful,10,10,6",
#  "payment_2,merchant_2,successful,20,20,9"]
```

Note: `evt_5` is ignored because a capture is not valid for a created payment. `evt_6` is
ignored because an authorize is not valid for a partially_captured payment.

*That note is the reported one, word for word, and its event numbers don't match the rows:
by the table and the output shown, the ignored rows are `evt_2` (a capture for a payment that
doesn't exist yet), `evt_3` (a capture on a `created` payment) and `evt_8` (an authorize on a
`successful` payment).*
""",
        },
        {
            "title": "Processing refunds",
            "description": """
Refunds arrive as their own event type, with only the `payment_id` filled in:

```text
evt_7,6,refund,payment_1,-,-,-
```

A refund is valid only for a `successful` payment, which becomes `refunded`; a `refunded`
payment accepts nothing. A refund changes **only** `state` and `last_event_at`; the amounts
stay as they were.

| Current state | Valid events |
|---|---|
| payment doesn't exist | `create` |
| `created` | `authorize` |
| `authorized` | `authorize`, `capture` |
| `partially_captured` | `capture` |
| `successful` | `refund` |
| `refunded` | (none) |

```python
process_events([
    "evt_1,0,payment,payment_1,create,merchant_1,-",
    "evt_2,1,payment,payment_2,create,merchant_2,-",
    "evt_3,2,payment,payment_1,authorize,-,10",
    "evt_4,3,payment,payment_2,authorize,-,20",
    "evt_5,4,payment,payment_1,capture,-,10",
    "evt_6,5,payment,payment_2,capture,-,20",
    "evt_7,6,refund,payment_1,-,-,-",
    "evt_8,7,refund,payment_2,-,-,-",
    "evt_9,8,refund,payment_1,-,-,-",
])
# ["payment_1,merchant_1,refunded,10,10,6",
#  "payment_2,merchant_2,refunded,20,20,7"]
```

`evt_9` is ignored: `payment_1` is already `refunded`.
""",
        },
        {
            "title": "Receiving merchant events",
            "description": """
Merchants now send **risk updates**, in the same column order. `event_type` is
`merchant_update`, `merchant_id` names the merchant, `amount` is its risk score (an integer
from 0 to 100), and `payment_id` and `payment_event_type` are `-`:

```text
evt_1,0,merchant_update,-,-,merchant_1,95
```

A merchant update with a score of **80 or more** blocks that merchant, immediately and for
the rest of the input (a later, lower score doesn't unblock it). For a blocked merchant:

- every `authorize` received after the block is **ignored**, whether the payment was created
  before or after the block; a `created` payment stays `created`;
- `create`, `capture` and `refund` events are still processed as usual, so payments
  authorized before the block can finish their lifecycle.

A merchant update never changes an existing payment's state, amounts or `last_event_at`.
Like every event, a repeated `event_id` is skipped.

```python
process_events([
    "evt_1,0,payment,payment_1,create,merchant_1,-",
    "evt_2,1,payment,payment_1,authorize,-,10",
    "evt_3,2,merchant_update,-,-,merchant_1,85",
    "evt_4,3,payment,payment_2,create,merchant_1,-",
    "evt_5,4,payment,payment_2,authorize,-,20",
    "evt_6,5,payment,payment_1,capture,-,10",
    "evt_7,6,merchant_update,-,-,merchant_1,10",
])
# ["payment_1,merchant_1,successful,10,10,5",
#  "payment_2,merchant_1,created,0,0,3"]
```
""",
        },
    ],
    "discussion": [
        "The set of seen `event_id`s grows forever. How would you bound it in production without processing a real duplicate twice?",
        "Part 2 drops events that arrive in the wrong order. When is dropping wrong, and what would you do instead?",
        "Product wants new states (`canceled`, `partially_refunded`). How would you structure the code so each one is a small, safe change?",
        "Millions of events a second across many workers: how would you partition the work, and how does `merchant_update`, which affects many payments, fit in?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `a, b, c, d, e, f, g = line.split(",")` unpacks the seven fields in one line, and raises
  if the count is wrong.
- A plain `dict` keeps insertion order (guaranteed since Python 3.7), so iterating over it
  lists payments in the order they were created: no extra list needed.
- A transition table as a dict of sets: `VALID[state]` is the set of events that state
  accepts, and `None` works as a key for "doesn't exist yet".
- `@dataclass` gives a small record class with a generated `__init__` and defaults.
- Convert `amount` with `int()` only where it's present: `int("-")` raises `ValueError`.
""",
    "starter": '''def process_events(events: list[str]) -> list[str]:
    pass
''',
    "solution": EVENTS_SOLUTION,
    "editorial": [],
    "tests": [
        T(1, """
            result = process_events(["evt_1,0,payment,payment_1,create,merchant_1,-",
                                     "evt_2,1,payment,payment_2,create,merchant_2,-",
                                     "evt_3,2,payment,payment_1,authorize,-,10",
                                     "evt_4,3,payment,payment_2,authorize,-,25",
                                     "evt_5,4,payment,payment_1,capture,-,10",
                                     "evt_6,5,payment,payment_2,capture,-,5"])
        """, ["payment_1,merchant_1,successful,10,10,4", "payment_2,merchant_2,partially_captured,25,5,5"],
           label="example 1 from the statement"),
        T(1, """
            result = process_events(["evt_1,0,payment,payment_1,create,merchant_1,-",
                                     "evt_2,1,payment,payment_2,create,merchant_2,-",
                                     "evt_3,2,payment,payment_1,authorize,-,10",
                                     "evt_4,3,payment,payment_1,authorize,-,10",
                                     "evt_5,4,payment,payment_2,authorize,-,15",
                                     "evt_6,5,payment,payment_1,capture,-,10",
                                     "evt_6,5,payment,payment_1,capture,-,10",
                                     "evt_7,6,payment,payment_2,capture,-,15"])
        """, ["payment_1,merchant_1,partially_captured,20,10,5", "payment_2,merchant_2,successful,15,15,6"],
           label="example 2: two authorizations add up; a repeated event_id is skipped"),
        T(1, """
            result = [process_events([]),
                      process_events(["a1,5,payment,pay_b,create,m_2,-",
                                      "a2,6,payment,pay_a,create,m_1,-",
                                      "a3,7,payment,pay_a,authorize,-,100",
                                      "a4,8,payment,pay_a,capture,-,30",
                                      "a5,9,payment,pay_a,capture,-,30",
                                      "a6,10,payment,pay_a,capture,-,40",
                                      "a7,11,payment,pay_c,create,m_1,-"])]
        """, [[], ["pay_b,m_2,created,0,0,5", "pay_a,m_1,successful,100,100,10", "pay_c,m_1,created,0,0,11"]],
           label="no events; creation order, not id order; a new payment shows 0,0; several captures"),
        T(1, """
            result = process_events(["e1,0,payment,p,create,m,-", "e2,1,payment,p,authorize,-,50",
                                     "e2,2,payment,p,authorize,-,70", "e3,3,payment,p,capture,-,20",
                                     "e3,4,payment,p,capture,-,30"])
        """, ["p,m,partially_captured,50,20,3"],
           label="a repeated event_id is skipped even when the rest of the row differs"),
        T(1, """
            events = []
            for i in range(20_000):
                t = 5 * i
                events += [f"c{i},{t},payment,pay_{i},create,m_{i % 7},-",
                           f"a{i},{t + 1},payment,pay_{i},authorize,-,100",
                           f"x{i},{t + 2},payment,pay_{i},capture,-,60",
                           f"y{i},{t + 3},payment,pay_{i},capture,-,40",
                           f"y{i},{t + 4},payment,pay_{i},capture,-,40"]
            out = process_events(events)
            result = [len(out), out[0], out[-1], sum(row.split(",")[2] == "successful" for row in out)]
        """, [20000, "pay_0,m_0,successful,100,100,3", "pay_19999,m_0,successful,100,100,99998", 20000],
           label="100,000 events", time_limit_ms=6000),
        T(2, """
            result = process_events(["evt_1,0,payment,payment_1,create,merchant_1,-",
                                     "evt_2,1,payment,payment_2,capture,-,20",
                                     "evt_3,2,payment,payment_1,capture,-,10",
                                     "evt_4,3,payment,payment_2,create,merchant_2,-",
                                     "evt_5,4,payment,payment_1,authorize,-,10",
                                     "evt_6,5,payment,payment_2,authorize,-,20",
                                     "evt_7,6,payment,payment_1,capture,-,10",
                                     "evt_8,7,payment,payment_1,authorize,-,5",
                                     "evt_9,8,payment,payment_2,capture,-,10",
                                     "evt_10,9,payment,payment_2,capture,-,10"])
        """, ["payment_1,merchant_1,successful,10,10,6", "payment_2,merchant_2,successful,20,20,9"],
           label="example 3 from the statement"),
        T(2, """
            result = process_events(["1,0,payment,p1,authorize,-,10", "2,1,payment,p1,create,m1,-",
                                     "3,2,payment,p1,create,m9,-", "4,3,payment,p1,capture,-,5",
                                     "5,4,payment,p1,authorize,-,10", "6,5,payment,p1,capture,-,4",
                                     "7,6,payment,p1,authorize,-,10", "8,7,payment,p1,capture,-,6",
                                     "9,8,payment,p1,capture,-,1", "10,9,payment,p1,authorize,-,1"])
        """, ["p1,m1,successful,10,10,7"],
           label="every invalid change is ignored (a second create too) and leaves last_event_at alone"),
        T(2, """
            result = process_events(["evt_1,0,payment,p,capture,-,10", "evt_1,1,payment,p,create,m,-",
                                     "evt_2,2,payment,q,create,m,-", "evt_3,3,payment,q,authorize,-,10",
                                     "evt_4,4,payment,q,capture,-,10", "evt_5,5,payment,q,authorize,-,99",
                                     "evt_5,6,payment,r,create,m,-"])
        """, ["q,m,successful,10,10,4"],
           label="an ignored row still uses up its event_id"),
        T(2, """
            result = process_events(["x1,0,payment,b,authorize,-,5", "x2,1,payment,a,create,m,-",
                                     "x3,2,payment,b,create,m,-", "x4,3,payment,b,authorize,-,5"])
        """, ["a,m,created,0,0,1", "b,m,authorized,5,0,3"],
           label="output order is the order of the create that was processed"),
        T(3, """
            result = process_events(["evt_1,0,payment,payment_1,create,merchant_1,-",
                                     "evt_2,1,payment,payment_2,create,merchant_2,-",
                                     "evt_3,2,payment,payment_1,authorize,-,10",
                                     "evt_4,3,payment,payment_2,authorize,-,20",
                                     "evt_5,4,payment,payment_1,capture,-,10",
                                     "evt_6,5,payment,payment_2,capture,-,20",
                                     "evt_7,6,refund,payment_1,-,-,-",
                                     "evt_8,7,refund,payment_2,-,-,-",
                                     "evt_9,8,refund,payment_1,-,-,-"])
        """, ["payment_1,merchant_1,refunded,10,10,6", "payment_2,merchant_2,refunded,20,20,7"],
           label="example 4 from the statement"),
        T(3, """
            result = process_events(["r1,0,payment,a,create,m,-", "r2,1,refund,a,-,-,-",
                                     "r3,2,payment,a,authorize,-,10", "r4,3,refund,a,-,-,-",
                                     "r5,4,payment,a,capture,-,5", "r6,5,refund,a,-,-,-",
                                     "r7,6,refund,zzz,-,-,-", "r8,7,payment,a,capture,-,5",
                                     "r6,8,refund,a,-,-,-", "r9,9,refund,a,-,-,-",
                                     "r10,10,payment,a,capture,-,1", "r11,11,payment,a,authorize,-,1"])
        """, ["a,m,refunded,10,10,9"],
           label="refund only from successful; a reused id is skipped; refunded accepts nothing; amounts stay"),
        T(4, """
            result = process_events(["evt_1,0,payment,payment_1,create,merchant_1,-",
                                     "evt_2,1,payment,payment_1,authorize,-,10",
                                     "evt_3,2,merchant_update,-,-,merchant_1,85",
                                     "evt_4,3,payment,payment_2,create,merchant_1,-",
                                     "evt_5,4,payment,payment_2,authorize,-,20",
                                     "evt_6,5,payment,payment_1,capture,-,10",
                                     "evt_7,6,merchant_update,-,-,merchant_1,10"])
        """, ["payment_1,merchant_1,successful,10,10,5", "payment_2,merchant_1,created,0,0,3"],
           label="example 5 from the statement"),
        T(4, """
            result = process_events(["u1,0,merchant_update,-,-,m_low,79", "u2,1,merchant_update,-,-,m_new,80",
                                     "u3,2,payment,a,create,m_low,-", "u4,3,payment,a,authorize,-,10",
                                     "u5,4,payment,b,create,m_new,-", "u6,5,payment,b,authorize,-,10",
                                     "u7,6,payment,c,create,m_other,-", "u8,7,payment,c,authorize,-,7"])
        """, ["a,m_low,authorized,10,0,3", "b,m_new,created,0,0,4", "c,m_other,authorized,7,0,7"],
           label="79 doesn't block, exactly 80 does; a block can come before any payment; others unaffected"),
        T(4, """
            result = process_events(["k1,0,payment,p,create,m,-", "k2,1,payment,p,authorize,-,100",
                                     "k3,2,payment,q,create,m,-", "k4,3,payment,q,authorize,-,50",
                                     "k5,4,payment,q,capture,-,20", "k6,5,merchant_update,-,-,m,100",
                                     "k7,6,payment,p,authorize,-,1", "k8,7,merchant_update,-,-,m,0",
                                     "k9,8,payment,p,authorize,-,1", "k10,9,payment,p,capture,-,100",
                                     "k11,10,refund,p,-,-,-", "k12,11,payment,q,capture,-,30"])
        """, ["p,m,refunded,100,100,10", "q,m,successful,50,50,11"],
           label="blocked: no more authorizations, but captures and refunds go on; a low score doesn't unblock"),
        T(4, """
            result = process_events(["d1,0,payment,p,create,m,-", "d2,1,merchant_update,-,-,m,30",
                                     "d2,2,merchant_update,-,-,m,95", "d3,3,payment,p,authorize,-,10",
                                     "d4,4,merchant_update,-,-,m,90"])
        """, ["p,m,authorized,10,0,3"],
           label="a repeated event_id can't block; an update never changes last_event_at"),
        T(4, "import random\n" + EVENTS_BRUTE + textwrap.dedent('''
            rng = random.Random(4)
            ok = True
            for _ in range(300):
                events = []
                for t in range(rng.randint(0, 40)):
                    eid, p, r = f"e{rng.randint(0, 30)}", f"p{rng.randint(0, 3)}", rng.random()
                    if r < 0.2:
                        events.append(f"{eid},{t},payment,{p},create,m{rng.randint(0, 2)},-")
                    elif r < 0.45:
                        events.append(f"{eid},{t},payment,{p},authorize,-,{rng.choice([10, 20])}")
                    elif r < 0.75:
                        events.append(f"{eid},{t},payment,{p},capture,-,5")
                    elif r < 0.88:
                        events.append(f"{eid},{t},refund,{p},-,-,-")
                    else:
                        score = rng.choice([0, 79, 80, 81, 100])
                        events.append(f"{eid},{t},merchant_update,-,-,m{rng.randint(0, 2)},{score}")
                ok = ok and process_events(events) == _brute(events)
            result = ok
        '''), True, label="randomized against replaying each payment on its own"),
    ],
}

PROBLEMS.append(EVENTS)


# ============================================================ subscription and usage billing
BILLING_USAGE_SOLUTION = '''from collections import defaultdict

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
'''

BILLING_USAGE_BRUTE = '''
def _brute(subscriptions, changes, pricing, usage):
    """Day by day for subscriptions, unit by unit for usage."""
    users = {r.split(",")[0] for r in subscriptions + changes + usage}
    active = {}
    for r in subscriptions:
        u, s, c = r.split(",")
        active[s] = (u, int(c))
    pending = [r.split(",") for r in changes]
    scaled = dict.fromkeys(users, 0)
    for day in range(1, 31):
        todo = [c for c in pending if int(c[4]) == day]
        while todo:
            for c in list(todo):
                u, old, new, cost, _ = c
                if old == "-" or old in active:
                    active.pop(old, None)
                    active[new] = (u, int(cost))
                    todo.remove(c)
        for u, c in active.values():
            scaled[u] += c
    tiers = {}
    for r in pricing:
        f = r.split(",")
        b = None if len(f) == 2 or f[1] == "INF" else int(f[1])
        tiers.setdefault(f[0], []).append((b, int(f[-1])))
    qty = {}
    for r in usage:
        u, p, q = r.split(",")
        qty[u, p] = qty.get((u, p), 0) + int(q)
    for (u, p), q in qty.items():
        for k in range(1, q + 1):
            fits = [(b, pr) for b, pr in tiers[p] if b is not None and k <= b]
            price = min(fits)[1] if fits else [pr for b, pr in tiers[p] if b is None][0]
            scaled[u] += 30 * price
    return [[u, str(scaled[u] // 30)] for u in sorted(users)]
'''

BILLING_USAGE = {
    "id": "stripe-usage-billing",
    "title": "Subscription and Usage-Based Billing Calculator",
    "difficulty": "Medium",
    "category": "Stripe",
    "tags": ["money", "proration", "tiered pricing", "hash map", "sorting", "parsing"],
    "entry": "calculate_monthly_charges",
    "mode": "script",
    "target_minutes": 60,
    "timeout": 30,
    "description": """
*Reported from a Stripe online assessment (cumulative parts). The sources show the billing
overview, the subscription format, the five-field change format and an example of chained
changes; the original requirements for parts 4 and 5 aren't available. Parts 4 and 5 here are
ours: they organize the existing rules for marginal-tier pricing and combined invoices, and
aren't text recovered from the interview. The usage and tier layouts, the number limits, the
marker for an addition and the function signature are also ours. About 90% the same as the
reported question.*

Stripe Billing lets companies bill customers for subscriptions, plan changes and usage: a
fixed monthly fee, an upgrade partway through the month, and usage charges for API calls or
storage, all consolidated into **one invoice per customer** at the end of the month. Build a
simplified version of that billing engine.

```python
def calculate_monthly_charges(subscriptions: list[str], changes: list[str],
                              pricing: list[str], usage: list[str]) -> list[list[str]]: ...
```

Every part uses this one function; inputs a part doesn't use yet are empty lists.

**General rules:**

- All inputs are well-formed and valid. Money is in USD cents (`1000` is $10.00).
- A billing cycle is exactly **30 days**, numbered 1 through 30.
- Subscription IDs are unique across all subscriptions; a user may have several at once.
- Charges are **floored to the cent only once**, right before charging: $10.66666 for
  `subscription_1` and $20.66666 for `subscription_2` is `floor(1066.666 + 2066.666) = 3133`.
- Return one `[user_id, total_as_string]` row per user, e.g. `["user_1", "3500"]`, **sorted by
  user ID** as plain strings; `[]` when there are no users.

Limits: at most 10⁴ records across the four lists; `0 ≤ monthly_cost ≤ 10⁹`;
`0 ≤ quantity ≤ 10⁶`; `0 ≤ unit_price ≤ 10⁶`; finite tier bounds between 1 and 10¹⁰.
Every total multiplied by 30 fits in a signed 64-bit integer.

**Part 1: monthly charges from subscriptions.** Each subscription is
`user_id,subscription_id,monthly_cost`. A user's charge is the sum of their subscriptions'
monthly costs.

```python
calculate_monthly_charges(["user_1,sub_a,1000", "user_1,sub_b,2500",
                           "user_2,sub_c,500", "user_2,sub_d,3000",
                           "user_2,sub_e,1500", "user_3,sub_f,2000"], [], [], [])
# [["user_1", "3500"], ["user_2", "5000"], ["user_3", "2000"]]
```
""",
    "parts": [
        {
            "title": "Monthly charges from subscriptions",
            "description": """
Up to 10⁴ subscriptions.
""",
        },
        {
            "title": "Mid-month subscription changes",
            "description": """
Customers upgrade, downgrade and change plans partway through a cycle, so charges are
**prorated** by the days each version was active. All initial subscriptions start on day 1.

Each change is `user_id,old_subscription_id,new_subscription_id,new_monthly_cost,change_day`.
On `change_day`, the old subscription ends (it's active up to, **not including**, that day)
and the new one starts that day. A later change may replace the new one in turn (a chain).

- `charge = monthly_cost × days_active / 30`
- replaced on day `t`: `days_active = t - start_day`
- still active at the end of the cycle: `days_active = 31 - start_day`

Changes may arrive **in any order**; along one chain the days strictly increase. Keep every
fraction exact and floor only each user's final total.

```python
calculate_monthly_charges(
    ["user_1,sub_a,1000", "user_1,sub_b,2500", "user_2,sub_c,500", "user_3,sub_d,2000"],
    ["user_1,sub_a,sub_a_plus,1500,11", "user_1,sub_a_plus,sub_a_pro,3000,21",
     "user_2,sub_c,sub_c_premium,1200,16"], [], [])
# [["user_1", "4333"], ["user_2", "850"], ["user_3", "2000"]]
```

```text
user_1: sub_a       1000 × 10/30    (days 1-10)
        sub_a_plus  1500 × 10/30    (days 11-20)
        sub_a_pro   3000 × 10/30    (days 21-30)
        sub_b       2500 × 30/30
        total 130000 / 30 = 4333.33 -> 4333
user_2: 500 × 15/30 + 1200 × 15/30 = 850
user_3: 2000
```

```python
calculate_monthly_charges(["u,s1,1000", "u,s2,2000"],
                          ["u,s2,s2_plus,3000,29", "u,s1,s1_plus,2000,29"], [], [])
# [["u", "3133"]]
```

The two subscriptions contribute `32000 / 30` and `62000 / 30`. Floor only their sum:
`floor(94000 / 30) = 3133`; flooring them separately gives `3132`.
""",
        },
        {
            "title": "Flat-rate usage billing",
            "description": """
**Additions:** an `old_subscription_id` of `-` adds a new subscription on `change_day`
without replacing anything (otherwise the old ID is active and belongs to the user). Every
new ID is globally fresh, and later changes may replace an added subscription.

**Usage:** each row of `usage` is `user_id,product_id,quantity`. Sum the quantities per
user and product first. In this part each product has one `pricing` row,
`product_id,unit_price`, and its charge is the summed quantity × `unit_price`. Usage
charges don't depend on subscription changes.

Every user mentioned in `subscriptions`, `changes` or `usage` gets a row, **even when the
total is 0**. A user may have usage and no subscriptions.

```python
calculate_monthly_charges(
    ["u1,s1,3000"], ["u4,-,s4,600,16", "u1,-,s_extra,900,21"], ["api,3", "storage,2"],
    ["u1,api,10", "u2,storage,5", "u1,api,5", "u3,api,0"])
# [["u1", "3345"], ["u2", "10"], ["u3", "0"], ["u4", "300"]]
```

```text
u1: s1 3000 + s_extra 900 × 10/30 (days 21-30) = 3300
    api: 10 + 5 = 15 units × 3 = 45      -> 3345
u2: storage 5 × 2                         -> 10
u3: api 0 units                           -> 0
u4: s4 600 × 15/30 (days 16-30)           -> 300
```
""",
        },
        {
            "title": "Marginal tiered usage pricing",
            "description": """
Each `pricing` row is now `product_id,upper_bound,unit_price`, so different ranges of a
product's usage have different unit prices.

- A product's rows may be unordered. Finite bounds are distinct **cumulative** quantities;
  exactly one row per product has the bound `INF` (no limit). A two-field row as in part 3
  also means `INF`.
- After sorting the finite bounds, the first tier prices units 1 through its bound, the
  next tier the units after that through its own bound, and so on; the unlimited tier
  prices the rest. Each unit is charged **at the price of its own tier**: crossing a
  boundary doesn't reprice earlier units.
- Sum a user's rows for a product **before** charging (don't restart the ladder per row).
  Each user-product pair uses the bounds separately: users don't share allowances.

```python
calculate_monthly_charges(["u1,s1,1000", "u1,s2,2000"], ["u1,s1,s1_plus,2000,15"],
                          ["api,3,100", "api,INF,50"], ["u1,api,2", "u1,api,5"])
# [["u1", "4033"]]
```

The changed subscription contributes `(14 × 1000 + 16 × 2000) / 30`; the other `2000`.
Usage is `7` units: `3 × 100 + 4 × 50 = 500`. Total: `floor(106000 / 30 + 500) = 4033`.

```python
calculate_monthly_charges([], [], ["storage,2", "api,2,100", "api,INF,40"],
                          ["u1,storage,10", "u1,api,3", "u2,api,1"])
# [["u1", "260"], ["u2", "100"]]
```

`storage` is flat: `10 × 2 = 20`. `api` charges 100 for units 1 and 2, then 40: `u1` pays
`2 × 100 + 1 × 40 = 240`, so `20 + 240 = 260`; `u2` pays `100`.
""",
        },
        {
            "title": "Combined monthly invoice",
            "description": """
Put it all together into one invoice per user. This is the final combined task, not a new
input mode:

1. Process each user's replacements in chronological order, even when the rows are
   unordered; a replacement may refer to an ID introduced by an earlier change.
2. Add the exact prorated contribution of every subscription version over its active days.
3. Sum usage per user and product, and add its marginal-tier charge.
4. Floor each user's combined total **once**, keep zero-total users, and sort by user ID.

```python
calculate_monthly_charges(
    ["b,s1,1000", "a,s2,700"],
    ["a,s2,s3,1000,16", "b,-,s4,100,30", "c,-,s5,0,5"],
    ["api,100,2", "api,INF,1", "storage,3"],
    ["a,api,150", "b,storage,0", "a,api,50"])
# [["a", "1150"], ["b", "1003"], ["c", "0"]]
```

```text
a: 700 × 15/30 + 1000 × 15/30 = 850
   api 200 units: 100 × 2 + 100 × 1 = 300  -> 1150
b: 1000 + 100 × 1/30 (day 30 only) = 1003.33
   storage 0 units                         -> 1003
c: s5 costs 0                              -> 0
```
""",
        },
    ],
    "discussion": [
        "Why keep each user's total multiplied by 30 instead of using floats? What changes when cycles have 28 to 31 days?",
        "In production, plan changes can be invalid: an unknown old ID, a change before the subscription started, a duplicate. How would you handle them?",
        "Stripe also offers volume pricing, where the tier the total reaches prices every unit. How would you support both pricing modes?",
        "Millions of usage events a day: how would you aggregate them without storing every row, and keep each invoice reproducible?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- Keep money exact by scaling: add `cost * days` (an `int`) and divide by 30 once at the end.
  `1000 * (10 / 30)` is a float, and summing floats can floor one cent short.
- `//` floors for non-negative numbers: `94000 // 30 == 3133`.
- `defaultdict(int)`: `totals[user] += 0` registers a user with a zero total.
- `fields = row.split(",")` then `fields[-1]` is the last field, whatever the row's length.
- `float("inf")` compares greater than every int, so `sorted` puts the unlimited tier last.
- Tuple keys: `quantities[user, product] += q` sums per pair.
- `sorted(totals)` sorts the keys as strings: `"user_10" < "user_2"`.
""",
    "starter": '''def calculate_monthly_charges(subscriptions: list[str], changes: list[str],
                              pricing: list[str], usage: list[str]) -> list[list[str]]:
    pass
''',
    "solution": BILLING_USAGE_SOLUTION,
    "editorial": [],
    "tests": [
        T(1, """
            result = calculate_monthly_charges(["user_1,sub_a,1000", "user_1,sub_b,2500", "user_2,sub_c,500",
                                                "user_2,sub_d,3000", "user_2,sub_e,1500", "user_3,sub_f,2000"],
                                               [], [], [])
        """, [["user_1", "3500"], ["user_2", "5000"], ["user_3", "2000"]], label="example from the statement"),
        T(1, """
            result = [calculate_monthly_charges(["user_2,x,0", "user_10,y,5", "user_1,z,1", "user_10,w,6"],
                                                [], [], []),
                      calculate_monthly_charges([], [], [], [])]
        """, [[["user_1", "1"], ["user_10", "11"], ["user_2", "0"]], []],
           label="sorted as strings ('user_10' < 'user_2'); a zero-cost user is kept; no users"),
        T(1, """
            out = calculate_monthly_charges([f"u{i % 100},s{i},{i}" for i in range(10_000)], [], [], [])
            result = [len(out), out[0], out[-1]]
        """, [100, ["u0", "495000"], ["u99", "504900"]], label="10,000 subscriptions", time_limit_ms=6000),
        T(2, """
            result = calculate_monthly_charges(
                ["user_1,sub_a,1000", "user_1,sub_b,2500", "user_2,sub_c,500", "user_3,sub_d,2000"],
                ["user_1,sub_a,sub_a_plus,1500,11", "user_1,sub_a_plus,sub_a_pro,3000,21",
                 "user_2,sub_c,sub_c_premium,1200,16"], [], [])
        """, [["user_1", "4333"], ["user_2", "850"], ["user_3", "2000"]], label="example: a chain of changes"),
        T(2, """
            result = calculate_monthly_charges(["u,s1,1000", "u,s2,2000"],
                                               ["u,s2,s2_plus,3000,29", "u,s1,s1_plus,2000,29"], [], [])
        """, [["u", "3133"]], label="example: floor once (flooring each subscription gives 3132)"),
        T(2, """
            result = calculate_monthly_charges(["w,p,900", "w,q,600", "v,a,1000"],
                                               ["v,b,c,3000,21", "w,q,q2,3000,30", "v,a,b,1500,11", "w,p,p2,300,1"],
                                               [], [])
        """, [["v", "1833"], ["w", "980"]],
           label="a chain listed backwards; a change on day 1 (old gets 0 days) and on day 30 (new gets 1)"),
        T(2, """
            result = calculate_monthly_charges(["u,a,223", "u,b,2690"], ["u,b,b0,0,23", "u,a,a0,0,11"], [], [])
        """, [["u", "2047"]],
           label="exact: 61410 / 30 is 2047, but summing floats cost * (days / 30) gives 2046.9999999999998"),
        T(2, """
            subs = [f"u{i % 250},s{i},{1000 + i}" for i in range(2000)]
            changes = []
            for i in range(2000):
                prev = f"s{i}"
                for k, day in enumerate((5, 12, 20, 27)):
                    changes.append(f"u{i % 250},{prev},s{i}_{k},{(i * 7 + k * 13) % 5000},{day}")
                    prev = f"s{i}_{k}"
            out = calculate_monthly_charges(subs, changes[::-1], [], [])
            result = [len(out), out[0], out[-1]]
        """, [250, ["u0", "14251"], ["u99", "19161"]], label="10,000 records, changes in reverse order",
           time_limit_ms=6000),
        T(3, """
            result = calculate_monthly_charges(
                ["u1,s1,3000"], ["u4,-,s4,600,16", "u1,-,s_extra,900,21"], ["api,3", "storage,2"],
                ["u1,api,10", "u2,storage,5", "u1,api,5", "u3,api,0"])
        """, [["u1", "3345"], ["u2", "10"], ["u3", "0"], ["u4", "300"]], label="example from the statement"),
        T(3, """
            result = [calculate_monthly_charges([], ["z,-,n1,3000,30", "y,-,n2,0,1"], ["api,7"], ["x,api,0"]),
                      calculate_monthly_charges(["u,a,100"], ["u,n,m,600,20", "u,-,n,300,10"], [], [])]
        """, [[["x", "0"], ["y", "0"], ["z", "100"]], [["u", "420"]]],
           label="users only in changes or usage, zero totals kept; an addition replaced later, rows unordered"),
        T(4, """
            result = [calculate_monthly_charges(["u1,s1,1000", "u1,s2,2000"], ["u1,s1,s1_plus,2000,15"],
                                                ["api,3,100", "api,INF,50"], ["u1,api,2", "u1,api,5"]),
                      calculate_monthly_charges([], [], ["storage,2", "api,2,100", "api,INF,40"],
                                                ["u1,storage,10", "u1,api,3", "u2,api,1"])]
        """, [[["u1", "4033"]], [["u1", "260"], ["u2", "100"]]], label="the two examples from the statement"),
        T(4, """
            result = calculate_monthly_charges([], [], ["api,INF,1", "api,10,5", "api,4,9"],
                                               ["u,api,4", "v,api,10", "w,api,11", "x,api,3", "x,api,3", "x,api,3"])
        """, [["u", "36"], ["v", "66"], ["w", "67"], ["x", "61"]],
           label="unordered tiers; exactly on a bound; rows summed before charging (not 3 x 27)"),
        T(4, """
            result = calculate_monthly_charges([], [], ["data,10000000000,0", "data,INF,1000000", "gpu,1000000"],
                                               ["big,data,1000000", "big,data,1000000", "big,data,1000000",
                                                "big,gpu,1000000"])
        """, [["big", "1000000000000"]], label="a free first tier never exhausted; large amounts"),
        T(4, """
            pricing = []
            for p in ("api", "storage", "egress"):
                pricing += [f"{p},{t * 1000},{200 - t}" for t in range(1, 200)] + [f"{p},INF,1"]
            usage = [f"u{i % 300},{('api', 'storage', 'egress')[i % 3]},{(i * 37) % 5000}" for i in range(9000)]
            out = calculate_monthly_charges([], [], pricing, usage)
            result = [len(out), out[0], out[-1], sum(int(total) for _, total in out)]
        """, [300, ["u0", "11962000"], ["u99", "11948140"], 3632838650],
           label="9,600 records, 200 tiers per product", time_limit_ms=6000),
        T(5, """
            result = calculate_monthly_charges(["b,s1,1000", "a,s2,700"],
                                               ["a,s2,s3,1000,16", "b,-,s4,100,30", "c,-,s5,0,5"],
                                               ["api,100,2", "api,INF,1", "storage,3"],
                                               ["a,api,150", "b,storage,0", "a,api,50"])
        """, [["a", "1150"], ["b", "1003"], ["c", "0"]], label="example from the statement"),
        T(5, """
            changes = [f"r,s{d - 1},s{d},{1000000000 - d},{d + 1}" for d in range(1, 30)]
            result = calculate_monthly_charges(["r,s0,1000000000"], changes[::-1], [], [])
        """, [["r", "999999985"]], label="a new version every day at 10^9 cents: (30 * 10^9 - 435) / 30"),
        T(5, "import random\n" + BILLING_USAGE_BRUTE + textwrap.dedent('''
            def gen(rng):
                subs, changes, n = [], [], 0
                for _ in range(rng.randint(0, 5)):
                    user, sid = f"u{rng.randint(0, 3)}", f"s{n}"
                    n += 1
                    subs.append(f"{user},{sid},{rng.randint(0, 5000)}")
                    day, current = 0, sid
                    while day < 30 and rng.random() < 0.5:
                        day = rng.randint(day + 1, 30)
                        changes.append(f"{user},{current},s{n},{rng.randint(0, 5000)},{day}")
                        current, n = f"s{n}", n + 1
                for _ in range(rng.randint(0, 2)):
                    user, day, sid = f"u{rng.randint(0, 4)}", rng.randint(1, 30), f"s{n}"
                    n += 1
                    changes.append(f"{user},-,{sid},{rng.randint(0, 5000)},{day}")
                    if day < 30 and rng.random() < 0.5:
                        changes.append(f"{user},{sid},s{n},{rng.randint(0, 5000)},{rng.randint(day + 1, 30)}")
                        n += 1
                rng.shuffle(changes)
                pricing = []
                for product in ("api", "storage"):
                    pricing += [f"{product},{b},{rng.randint(0, 100)}" for b in rng.sample(range(1, 15), rng.randint(0, 3))]
                    price = rng.randint(0, 100)
                    pricing.append(f"{product},{price}" if rng.random() < 0.5 else f"{product},INF,{price}")
                rng.shuffle(pricing)
                usage = [f"u{rng.randint(0, 5)},{rng.choice(['api', 'storage'])},{rng.randint(0, 12)}"
                         for _ in range(rng.randint(0, 6))]
                return subs, changes, pricing, usage

            rng = random.Random(7)
            ok = True
            for _ in range(300):
                case = gen(rng)
                ok = ok and calculate_monthly_charges(*case) == _brute(*case)
            result = ok
        '''), True, label="randomized against day-by-day and unit-by-unit billing"),
    ],
}

PROBLEMS.append(BILLING_USAGE)



# ============================================================ merchant payout reserve
RESERVE_SOLUTION = """import sys
from decimal import Decimal, ROUND_HALF_UP


def reserve(amount: Decimal, rate_percent: Decimal, cap: Decimal) -> Decimal:
    return min(amount * rate_percent / 100, cap)        # cap each source on its own


def cents(x: Decimal) -> str:
    return str(x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))   # round once, at the end


def main() -> None:
    lines = [line.split() for line in sys.stdin.read().splitlines() if line.strip()]
    if not lines:
        return
    if len(lines[0]) == 3:                              # part 1: "volume rate max_reserve"
        volume, rate, cap = map(Decimal, lines[0])
        print(cents(reserve(volume, rate, cap)))
        return
    n = int(lines[0][0])                                # part 2: sources, then policies
    sources = lines[1:1 + n]
    m = int(lines[1 + n][0])
    policies = {name: (Decimal(rate), Decimal(cap)) for name, rate, cap in lines[2 + n:2 + n + m]}
    default = policies["default"]
    total = sum((reserve(Decimal(amount), *policies.get(name, default)) for name, amount in sources),
                Decimal(0))
    print(cents(total))


if __name__ == "__main__":
    main()
"""

RESERVE_BRUTE = """
from fractions import Fraction as _F
import random as _random

def _brute(text):
    # Exact fractions; None when the total is within a millionth of a cent of a half cent.
    rows = [line.split() for line in text.splitlines() if line.strip()]
    def one(amount, rate, cap):
        return min(_F(amount) * _F(rate) / 100, _F(cap))
    if len(rows[0]) == 3:
        total = one(*rows[0])
    else:
        n = int(rows[0][0])
        pol = {r[0]: r[1:] for r in rows[n + 2:]}
        total = sum((one(a, *pol.get(s, pol["default"])) for s, a in rows[1:n + 1]), _F(0))
    c = total * 100
    if abs((c - int(c)) - _F(1, 2)) < _F(1, 10**6):
        return None
    q = int(c + _F(1, 2))
    return f"{q // 100}.{q % 100:02d}"

def _money(rng, hi):
    return str(rng.randint(0, hi)) if rng.random() < .5 else f"{rng.randint(0, hi * 100) / 100:.2f}"

def _rate(rng):
    return rng.choice(["0", "1", "2.5", "3", "5.0", "6", "7.25", "12.5", "100"])
"""

RESERVE = {
    "id": "stripe-payout-reserve",
    "title": "Merchant Payout Reserve Calculator",
    "difficulty": "Easy",
    "category": "Stripe",
    "stage": "Phone screen",
    "tags": ["parsing", "money", "decimal", "hash map"],
    "entry": "main",
    "mode": "script",
    "target_minutes": 30,
    "timeout": 30,
    "description": """
*A Stripe phone-screen question. The input comes on standard input; print the answer to
standard output.*

A merchant processes some amount of money each day. Stripe holds part of it back from the
merchant's payout as a **reserve**. Work out how much.

The merchant profile has a `current_processing_volume` and a numeric timestamp (not used in the
calculation). The policy has a `reserve_rate_percent` (`5.0` means 5%) and a `max_reserve`.
Apply the rate to the volume, then cap the result at `max_reserve`:

```text
reserve = min(volume * rate_percent / 100, max_reserve)
```

With a 5% rate and a $1,500 cap:

- volume $15,000 → reserve $750
- volume $35,000 → 5% would be $1,750, capped to $1,500

**Input:** one line with three numbers, `volume rate_percent max_reserve`.

**Output:** the reserve with exactly two decimal places.

```text
15000 5.0 1500
```

prints `750.00`.
""",
    "parts": [
        {
            "title": "One volume, one policy",
            "description": """
Amounts are non-negative and at most 10¹²; they and the rate may have decimals. The tests never
land exactly on half a cent, so any rounding to two decimals gives the same answer.

```text
35000 5 1500
```

prints `1500.00`.
""",
        },
        {
            "title": "Per-source policies",
            "description": """
The processing volume is now a **map**: each entry is the money that came from one source. The
policy is a map too, with a rate and a cap for each source:

| source | reserve rate | max reserve |
|---|---|---|
| subscriptions | 3% | $750 |
| advertising | 6% | $1,200 |
| charity | 0% | $0 |
| default | 5% | $1,000 |

Return the merchant's **total** reserve:

- Apply each source's own rate and cap **separately**, then sum.
- A source with no policy of its own (such as `sales`) uses the `default` policy.
- Policies for sources the merchant has no volume from are ignored.
- Round only the final total.

**Input:**

```text
n                         number of sources (0 or more; names are distinct)
source amount             n lines
m                         number of policies (names are distinct; default is always present)
source rate max_reserve   m lines
```

Names have no spaces; `n, m ≤ 100,000`; amounts are non-negative.

**Part 1's tests still run**, so your program must accept both inputs: a first line with three
numbers is a part 1 input, a first line with a single number is a part 2 input.

```text
2
subscriptions 10000
charity 2000
4
subscriptions 3 750
advertising 6 1200
charity 0 0
default 5 1000
```

prints `300.00`: subscriptions contribute $300 (3% of $10,000, under the $750 cap) and charity $0.
""",
        },
    ],
    "discussion": [
        "Where do floats go wrong with money, and what would you use instead in Python?",
        "A reserve comes out at exactly half a cent. How should it round, and who decides?",
        "A real reserve is released after some days (a rolling reserve). How would you extend this to hold each day's reserve and release it later?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `BigDecimal` → `decimal.Decimal`. Build it from the **string** (`Decimal("5.0")`), not from a
  float, and `x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)` rounds to cents.
- `String.format("%.2f", x)` → `f"{x:.2f}"`. `round(x, 2)` returns a number, and
  `print(round(750.0, 2))` prints `750.0`, not `750.00`.
- `map.getOrDefault(k, d)` → `policies.get(k, default)`.
- `line.split()` splits on any run of whitespace and ignores spaces at the ends.
- `min(a, b)` works on two `Decimal`s, or a `Decimal` and an `int`.
""",
    "starter": """import sys


def main() -> None:
    lines = sys.stdin.read().splitlines()
    # part 1: one line "volume rate_percent max_reserve"
    # print the reserve with two decimal places


if __name__ == "__main__":
    main()
""",
    "solution": RESERVE_SOLUTION,
    "tests": [
        TR(1, """
            result = _run('15000 5.0 1500')
        """, ["750.00"], label="example: under the cap"),
        TR(1, """
            result = [_run('35000 5 1500'), _run('30000 5 1500'), _run('29999.99 5 1500')]
        """, [["1500.00"], ["1500.00"], ["1500.00"]], label="capped; exactly at the cap; just under rounds to it"),
        TR(1, """
            result = [_run('0 5 1500'), _run('15000 5 0'), _run('15000 0 1500')]
        """, [["0.00"], ["0.00"], ["0.00"]], label="zero volume, zero cap, zero rate"),
        TR(1, """
            result = [_run('12345.67 2.5 1000'), _run('999.99 3.3 100'), _run('20 5 100'), _run('  7  10   50  ')]
        """, [["308.64"], ["33.00"], ["1.00"], ["0.70"]], label="cents and decimals; always two places; extra spaces"),
        TR(1, """
            result = [_run('1000000000000 100 1000000000000'), _run('987654321098.76 7.25 1000000000000')]
        """, [["1000000000000.00"], ["71604938279.66"]], label="amounts up to 10^12"),
        TR(1, RESERVE_BRUTE + textwrap.dedent("""
            rng = _random.Random(11)
            bad = []
            for _ in range(300):
                text = f"{_money(rng, 10**6)} {_rate(rng)} {_money(rng, 10**5)}"
                want = _brute(text)
                if want is not None and _run(text) != [want]:
                    bad.append(text)
            result = bad[:3]
        """), [], label="randomized against exact fractions"),
        TR(2, """
            result = _run('''
                2
                subscriptions 10000
                charity 2000
                4
                subscriptions 3 750
                advertising 6 1200
                charity 0 0
                default 5 1000
            ''')
        """, ["300.00"], label="example from the statement"),
        TR(2, """
            result = _run('''
                2
                sales 30000
                advertising 10000
                4
                subscriptions 3 750
                advertising 6 1200
                charity 0 0
                default 5 1000
            ''')
        """, ["1600.00"], label="a source without a policy uses default (capped at 1000)"),
        TR(2, """
            result = _run('''
                2
                subscriptions 30000
                advertising 30000
                4
                default 5 1000
                subscriptions 3 750
                advertising 6 1200
                charity 0 0
            ''')
        """, ["1950.00"], label="each source capped before summing; default listed first"),
        TR(2, """
            result = [_run('''
                0
                1
                default 5 1000
            '''), _run('''
                1
                charity 50000
                2
                charity 0 0
                default 5 1000
            ''')]
        """, [["0.00"], ["0.00"]], label="no sources; a 0% source contributes nothing"),
        TR(2, """
            result = _run('''
                3
                a 11.11
                b 11.11
                c 11.11
                1
                default 3 1000
            ''')
        """, ["1.00"], label="round the total once (rounding each source gives 0.99)"),
        TR(2, """
            import random
            rng = random.Random(7)
            n = 100_000
            src = [f"s{i} {rng.randint(0, 10**8) / 100:.2f}" for i in range(n)]
            pol = [f"s{i} {rng.choice(['1', '2.5', '4'])} {rng.randint(0, 5000)}" for i in range(0, n, 2)]
            pol.append("default 3 250")
            result = _run("\\n".join([str(n)] + src + [str(len(pol))] + pol))
        """, ["126036940.55"], label="100,000 sources, 50,001 policies", time_limit_ms=3000),
        TR(2, RESERVE_BRUTE + textwrap.dedent("""
            rng = _random.Random(5)
            names = ["subscriptions", "advertising", "charity", "sales", "donations", "refunds", "default"]
            bad = []
            for _ in range(300):
                if rng.random() < .2:
                    text = f"{_money(rng, 10**6)} {_rate(rng)} {_money(rng, 10**5)}"
                else:
                    src = rng.sample(names, rng.randint(0, len(names)))
                    pol = rng.sample([x for x in names if x != "default"], rng.randint(0, 6)) + ["default"]
                    rng.shuffle(pol)
                    text = "\\n".join([str(len(src))] + [f"{s} {_money(rng, 10**5)}" for s in src] + [str(len(pol))]
                                     + [f"{p} {_rate(rng)} {_money(rng, 5000)}" for p in pol])
                want = _brute(text)
                if want is not None and _run(text) != [want]:
                    bad.append(text)
            result = bad[:3]
        """), [], label="randomized against exact fractions (both input kinds)"),
    ],
}

PROBLEMS.append(RESERVE)

# Editorials live in one module so every part follows the same template.
from problems.stripe_editorials import DISCUSSION_ANSWERS as _ANSWERS  # noqa: E402
from problems.stripe_editorials import EDITORIALS as _EDITORIALS  # noqa: E402

for _problem in PROBLEMS:
    _problem["editorial"] = _EDITORIALS[_problem["id"]]
    _problem["discussion_answers"] = _ANSWERS[_problem["id"]]
