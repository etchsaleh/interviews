"""The 14-day fast track: the highest-yield path through the app, about 75 minutes a day.

The rest of the app (the 4-week plan, every other problem, drill and page) stays as it is;
this is an extra, shorter route through it.
"""

# Drill sections worth the daily minutes when time is short.
DRILL_SECTIONS = ["Built-ins & comprehensions", "Strings", "Lists & tuples", "Dicts", "collections",
                  "Sorting", "heapq & bisect", "Fix the bug"]
DRILLS_PER_DAY = 10

ROUTINE = [
    ("Drills", "15 min", "Ten from the fast-track queue: built-ins, strings, lists, dicts, collections, sorting, heaps, fix-the-bug."),
    ("One problem, timed", "40 min", "Today's problem below. Say the approach and its complexity before you code."),
    ("Review and redo", "20 min", "Fix every Pythonic note, read the editorial, then redo yesterday's slowest problem from a blank editor."),
    ("Quiz", "5 min, anytime", "Five questions on your phone."),
]

READING = [
    ("1-choosing-a-data-structure", "§1 Choosing a data structure"),
    ("8-collections-the-upgraded-containers", "§8 collections"),
    ("9-heapq-always-get-the-smallest-next", "§9 heapq"),
    ("10-bisect-searching-sorted-lists", "§10 bisect"),
    ("11-itertools-loops-you-dont-have-to-write", "§11 itertools"),
    ("12-functools-and-operator", "§12 functools"),
    ("gotchas-that-bite-java-developers", "§24 Gotchas for Java developers"),
    ("26-interview-pattern-snippets", "§26 Interview patterns"),
]

# (day label, focus, problem ids, note)
DAYS = [
    ("Day 1", "Hashing", ["two-sum", "group-anagrams"], "Read §1 and §24 gotchas first."),
    ("Day 2", "Counting and heaps", ["top-k-frequent"], "Read §8 and §9."),
    ("Day 3", "Sliding window and intervals", ["longest-substring", "merge-intervals"], ""),
    ("Day 4", "Arrays and binary search", ["product-except-self", "binary-search"], "Read §10."),
    ("Day 5", "Graphs: grid and topological order", ["number-of-islands", "build-order"], "Read §26 (BFS, topological sort)."),
    ("Day 6", "Graphs: shortest paths and union-find", ["broadcast-time", "team-groups"], ""),
    ("Day 7", "Caching and rate limiting", ["lru-cache", "rate-limiter"], "Redo the slowest problem of the week."),
    ("Day 8", "Design a data structure", ["g-snapshot-array"],
     "From today: Interview mode on (add Doc mode for Google-style loops)."),
    ("Day 9", "Shortest paths with follow-ups", ["g-word-ladder"], ""),
    ("Day 10", "Trees", ["g-org-chart"], ""),
    ("Day 11", "Dynamic programming", ["g-query-segmentation"], "Read §12 (lru_cache)."),
    ("Day 12", "Binary search on the answer, intervals", ["g-split-workload", "g-meeting-rooms"], "Two rounds today, or one plus a redo."),
    ("Day 13", "Real-world rounds", ["rw-log-triage", "rw-reconcile"], "Messy input and business rules."),
    ("Day 14", "Mock day", ["ml-inmemory-db"],
     "A 90-minute multi-level round in Interview mode. Do at least one mock interview with a person this week."),
]


def problem_ids():
    return [pid for _, _, ids, _ in DAYS for pid in ids]
