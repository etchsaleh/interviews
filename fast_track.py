"""The fast track: a plan sized to the time you have.

The page lets the user pick the days left and the minutes per day, then picks the
highest-yield problems that fit, orders them from fundamentals to interview-length rounds,
and packs them into days (static/track.js). This file holds the ranking; the rest of the
app (the 4-week plan, every other problem and page) is unchanged.
"""

# Phases, in the order they're practised.
PHASES = {
    1: "Fundamentals",
    2: "Core patterns",
    3: "Interview-length rounds",
    4: "Real-world rounds",
}

# Highest yield first: (problem id, phase, focus). Short plans take a prefix of this list.
PRIORITY = [
    ("two-sum", 1, "hashing"),
    ("number-of-islands", 2, "graphs: BFS on a grid"),
    ("lru-cache", 2, "caching"),
    ("merge-intervals", 1, "intervals"),
    ("top-k-frequent", 1, "counting and heaps"),
    ("longest-substring", 1, "sliding window"),
    ("build-order", 2, "topological sort"),
    ("g-snapshot-array", 3, "design a data structure"),
    ("g-word-ladder", 3, "BFS with follow-ups"),
    ("group-anagrams", 1, "hashing"),
    ("binary-search", 1, "binary search"),
    ("rw-log-triage", 4, "parsing and aggregation"),
    ("g-meeting-rooms", 3, "intervals and heaps"),
    ("g-query-segmentation", 3, "dynamic programming"),
    ("broadcast-time", 2, "shortest paths"),
    ("g-org-chart", 3, "trees"),
    ("product-except-self", 1, "arrays"),
    ("team-groups", 2, "union-find"),
    ("rate-limiter", 2, "queues and windows"),
    ("g-split-workload", 3, "binary search on the answer"),
    ("rw-reconcile", 4, "matching rules at scale"),
    ("g-timestamped-store", 3, "design with history"),
    ("valid-parentheses", 1, "stacks"),
    ("g-alien-order", 3, "topological sort"),
    ("g-islands-online", 3, "union-find"),
    ("g-ski-routes", 3, "memoized DP"),
    ("max-subarray", 1, "Kadane"),
    ("fewest-hops", 2, "BFS"),
    ("ttl-cache", 2, "caching with expiry"),
    ("ticket-queue", 2, "priority queues"),
    ("g-stream-average", 3, "streams and heaps"),
    ("g-range-overwrite", 3, "interval updates"),
    ("rw-json-normalize", 4, "nested data"),
    ("rw-clinic-scheduler", 4, "scheduling"),
    ("mp-durable-cache", 4, "multi-part round"),
    ("rw-sales-report", 4, "reporting"),
]

# The 90-minute mock for the last day, and a 45-minute fallback when the days are short.
MOCK = "ml-inmemory-db"
SHORT_MOCK = "g-word-ladder"

# Drill sections worth the daily minutes when time is short.
DRILL_SECTIONS = ["Built-ins & comprehensions", "Strings", "Lists & tuples", "Dicts", "collections",
                  "Sorting", "heapq & bisect", "Fix the bug"]
DRILLS_PER_DAY = 10  # the default; the page scales it with the minutes per day

DAYS_CHOICES = [3, 5, 7, 10, 14, 21, 30]
MINUTES_CHOICES = [45, 75, 120]

READING = [
    ("1-choosing-a-data-structure", "§1 Choosing a data structure", True),
    ("gotchas-that-bite-java-developers", "§24 Gotchas for Java developers", True),
    ("8-collections-the-upgraded-containers", "§8 collections", True),
    ("9-heapq-always-get-the-smallest-next", "§9 heapq", False),
    ("10-bisect-searching-sorted-lists", "§10 bisect", False),
    ("11-itertools-loops-you-dont-have-to-write", "§11 itertools", False),
    ("12-functools-and-operator", "§12 functools", False),
    ("26-interview-pattern-snippets", "§26 Interview patterns", True),
]


def problem_ids():
    return [pid for pid, _, _ in PRIORITY] + [MOCK]
