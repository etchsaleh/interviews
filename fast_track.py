"""The fast track: a plan sized to the time you have.

The page lets the user pick the days left and the minutes per day, then picks the
highest-yield problems that fit, orders them from fundamentals to interview-length rounds,
and packs them into days (static/track.js). This file holds the ranking; the rest of the
app (the 4-week plan, every other problem and page) is unchanged.
"""

# Two loop types. Algorithm loops (Google, Meta, most big tech) ask LeetCode-style rounds;
# practical loops (startups, product and forward-deployed roles) ask you to build something
# realistic: parse logs, reconcile data, add levels to a small system.
LOOPS = {"algorithm": "Algorithm loop", "practical": "Practical loop"}

# Highest yield first: (problem id, phase, focus). Short plans take a prefix of this list.
# Phases, in the order they're practised: 1 fundamentals, 2 core patterns, 3 and 4 the
# interview-length rounds (algorithm rounds first for an algorithm loop, practical first otherwise).
PRIORITY = [
    ("two-sum", 1, "hashing"),
    ("number-of-islands", 2, "graphs: BFS on a grid"),
    ("team-groups", 2, "union-find"),
    ("build-order", 2, "topological sort"),
    ("merge-intervals", 1, "intervals"),
    ("longest-substring", 1, "sliding window"),
    ("g-friend-groups", 3, "union-find over time, then unfriending"),
    ("g-islands-online", 3, "union-find"),
    ("g-course-plan", 3, "topological sort: terms and durations"),
    ("g-meeting-rooms", 3, "intervals and heaps"),
    ("g-healthy-stretch", 3, "sliding window: k changes, then a stream"),
    ("top-k-frequent", 1, "counting and heaps"),
    ("level-order-traversal", 2, "trees: BFS"),
    ("broadcast-time", 2, "shortest paths"),
    ("lru-cache", 2, "caching"),
    ("three-sum", 2, "two pointers"),
    ("g-word-ladder", 3, "BFS with follow-ups"),
    ("g-warehouse-robot", 3, "simulation with cycle detection"),
    ("g-alien-order", 3, "topological sort"),
    ("fewest-hops", 2, "BFS"),
    ("coin-change", 2, "dynamic programming"),
    ("subarray-sum-k", 2, "prefix sums + hash map"),
    ("reverse-linked-list", 1, "linked lists"),
    ("subsets", 2, "backtracking"),
    ("g-snapshot-array", 3, "design a data structure"),
    ("g-random-pool", 3, "O(1) design: list + dict, weighted picks"),
    ("g-message-gate", 3, "design: dedupe in a time window"),
    ("longest-increasing-subsequence", 2, "DP: LIS in O(n log n)"),
    ("partition-equal-subset", 2, "DP: 0/1 knapsack"),
    ("longest-common-subsequence", 2, "DP: 2-D over two strings"),
    ("g-nesting-boxes", 3, "DP: 2-D LIS (Russian dolls)"),
    ("g-two-budget-jobs", 3, "DP: knapsack with two budgets"),
    ("g-brace-expansion", 3, "backtracking: output-bound recursion"),
    ("validate-bst", 2, "trees: bounds DFS"),
    ("daily-temperatures", 2, "monotonic stack"),
    ("group-anagrams", 1, "hashing"),
    ("binary-search", 1, "binary search"),
    ("search-rotated-array", 2, "binary search"),
    ("lowest-common-ancestor", 2, "trees: post-order"),
    ("underground-system", 3, "design (Bloomberg)"),
    ("rw-log-triage", 4, "parsing and aggregation"),
    ("implement-trie", 2, "tries"),
    ("g-query-segmentation", 3, "dynamic programming"),
    ("min-stack", 2, "stack design"),
    ("merge-two-sorted-lists", 1, "linked lists"),
    ("g-org-chart", 3, "trees"),
    ("combination-sum", 2, "backtracking"),
    ("trapping-rain-water", 3, "two pointers (hard)"),
    ("product-except-self", 1, "arrays"),
    ("word-search", 2, "grid backtracking"),
    ("rate-limiter", 2, "queues and windows"),
    ("g-split-workload", 3, "binary search on the answer"),
    ("linked-list-cycle", 1, "fast and slow pointers"),
    ("decode-string", 2, "stack parsing"),
    ("rw-reconcile", 4, "matching rules at scale"),
    ("g-timestamped-store", 3, "design with history"),
    ("kth-smallest-bst", 2, "in-order traversal"),
    ("valid-parentheses", 1, "stacks"),
    ("search-suggestions", 2, "sorting and bisect"),
    ("right-side-view", 2, "trees: BFS"),
    ("remove-nth-from-end", 2, "linked lists: two pointers"),
    ("g-ski-routes", 3, "memoized DP"),
    ("add-two-numbers", 2, "linked lists: carry"),
    ("max-subarray", 1, "Kadane"),
    ("ttl-cache", 2, "caching with expiry"),
    ("ticket-queue", 2, "priority queues"),
    ("g-stream-average", 3, "streams and heaps"),
    ("g-range-overwrite", 3, "interval updates"),
    ("rw-json-normalize", 4, "nested data"),
    ("rw-clinic-scheduler", 4, "scheduling"),
    ("mp-durable-cache", 4, "multi-part round"),
    ("rw-sales-report", 4, "reporting"),
]

PRACTICAL_PRIORITY = [
    ("two-sum", 1, "hashing"),
    ("stripe-region-router", 3, "Stripe OA: Request Routing System (stdin commands)"),
    ("stripe-merchant-alerts", 3, "Stripe OA: Incident Monitor (sliding-window alerts)"),
    ("stripe-fraud-rings", 3, "Stripe OA: union-find fraud rings"),
    ("stripe-card-ranges", 3, "Stripe OA: BIN interval gap filling"),
    ("stripe-chat-billing", 3, "Stripe OA: token billing in cents"),
    ("stripe-deploy-windows", 3, "Stripe OA: interval merge/subtract on a recurring week"),
    ("stripe-split-tender", 3, "Stripe OA: split tender (gift cards, surcharges, refunds)"),
    ("stripe-ledger", 3, "Stripe OA: ledger settlement with business days and ACH limits"),
    ("stripe-async-events", 3, "Stripe OA: payment state machine with event deduplication"),
    ("stripe-usage-billing", 3, "Stripe OA: prorated subscriptions and tiered usage billing"),
    ("rw-log-triage", 3, "parsing and aggregation"),
    ("merge-intervals", 1, "intervals"),
    ("top-k-frequent", 1, "counting and heaps"),
    ("lru-cache", 2, "caching"),
    ("rw-reconcile", 3, "matching rules at scale"),
    ("mp-durable-cache", 3, "multi-part round"),
    ("number-of-islands", 2, "graphs: BFS on a grid"),
    ("rw-json-normalize", 3, "nested data"),
    ("longest-substring", 1, "sliding window"),
    ("ttl-cache", 2, "caching with expiry"),
    ("rate-limiter", 2, "queues and windows"),
    ("rw-clinic-scheduler", 3, "scheduling"),
    ("ml-inmemory-db", 3, "multi-level round"),
    ("build-order", 2, "topological sort"),
    ("g-snapshot-array", 4, "design a data structure"),
    ("rw-sales-report", 3, "reporting"),
    ("mp-file-dedup", 3, "multi-part round"),
    ("ticket-queue", 2, "priority queues"),
    ("rw-config-diff", 3, "diffing nested data"),
    ("group-anagrams", 1, "hashing"),
    ("g-timestamped-store", 4, "design with history"),
    ("g-random-pool", 4, "O(1) design: list + dict"),
    ("g-message-gate", 4, "design: dedupe in a time window"),
    ("g-meeting-rooms", 4, "intervals and heaps"),
    ("mp-ip-iterator", 3, "multi-part round"),
    ("leaderboard", 2, "classes"),
    ("underground-system", 2, "design with dicts"),
    ("valid-parentheses", 1, "stacks"),
    ("binary-search", 1, "binary search"),
    ("team-groups", 2, "union-find"),
    ("ml-job-queue", 3, "multi-level round"),
    ("g-word-ladder", 4, "BFS with follow-ups"),
    ("broadcast-time", 2, "shortest paths"),
    ("product-except-self", 1, "arrays"),
    ("cached-prices", 2, "caching"),
    ("mp-cluster-messages", 3, "multi-part round"),
    ("g-query-segmentation", 4, "dynamic programming"),
]

# Per loop: the ranking, the phase names, and the mock for the last day (90 minutes, with a
# shorter fallback when the days or the minutes are short).
TRACKS = {
    "algorithm": {"priority": PRIORITY, "mock": "ml-inmemory-db", "short_mock": "g-word-ladder",
                  "phases": {1: "Fundamentals", 2: "Core patterns", 3: "Algorithm rounds", 4: "Practical rounds"}},
    "practical": {"priority": PRACTICAL_PRIORITY, "mock": "ml-bank-system", "short_mock": "rw-inventory-reorder",
                  "phases": {1: "Fundamentals", 2: "Core patterns", 3: "Practical rounds", 4: "Algorithm rounds"}},
}
MOCK = TRACKS["algorithm"]["mock"]
SHORT_MOCK = TRACKS["algorithm"]["short_mock"]

# Drill sections worth the daily minutes when time is short.
DRILL_SECTIONS = ["Built-ins & comprehensions", "Strings", "Lists & tuples", "Dicts", "collections",
                  "Sorting", "heapq & bisect", "Fix the bug"]
DRILLS_PER_DAY = 8  # the default; the page scales it with the minutes per day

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


def problem_ids(loop="algorithm"):
    track = TRACKS[loop]
    return [pid for pid, _, _ in track["priority"]] + [track["mock"]]
