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
