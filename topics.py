"""Topics for filtering the problem list, each tied to its templates on the 80/20 pattern map.

A problem's topics come from its tags (TAGS below), from being an anchor or transfer problem
of a pattern (that pattern's topic), plus the corrections in ADD and REMOVE. Each topic has a
"which template?" guide: a signal in the problem statement, and the pattern it points to.
"""
from core_patterns import PATTERN_BY_ID, PATTERNS

# id, name, group, the patterns that live here (their cards), tags that put a problem here,
# and the guide: (what you notice in the problem, the pattern it points to).
TOPICS = [
    {"id": "hashing", "name": "Hash maps and counting", "group": "Algorithms", "patterns": ["hashmap"],
     "tags": ["hash map", "hash maps", "hashing", "counting", "counter", "dict", "defaultdict", "set", "sets"],
     "guide": [("find a partner, a duplicate or a first unique item in one pass", "hashmap"),
               ("count things, or group them by a key", "hashmap"),
               ("count subarrays with a given sum", "prefix-sum")]},
    {"id": "two-pointers", "name": "Two pointers", "group": "Algorithms", "patterns": ["two-pointers"],
     "tags": ["two pointers", "fast and slow pointers"],
     "guide": [("sorted input, and pairs or triples with a target", "two-pointers"),
               ("palindromes, or rearranging in place with O(1) space", "two-pointers"),
               ("a contiguous run that satisfies a rule", "window"),
               ("the middle or a cycle of a linked list", "linked-list")]},
    {"id": "sliding-window", "name": "Sliding window", "group": "Algorithms", "patterns": ["window"],
     "tags": ["sliding window"],
     "guide": [("longest or shortest contiguous run that satisfies a rule", "window"),
               ("the rule is a sum and numbers can be negative", "prefix-sum")]},
    {"id": "binary-search", "name": "Binary search", "group": "Algorithms", "patterns": ["binary-search"],
     "tags": ["binary search", "binary search on the answer"],
     "guide": [("sorted data and O(log n) wanted", "binary-search"),
               ("\"the minimum X such that it's possible\"", "binary-search"),
               ("the longest increasing chain, in O(n log n)", "lis")]},
    {"id": "prefix-sums", "name": "Prefix sums", "group": "Algorithms", "patterns": ["prefix-sum"],
     "tags": ["prefix sum", "prefix sums", "prefix arrays", "prefix max"],
     "guide": [("many range sums on a fixed array", "prefix-sum"),
               ("count subarrays with sum k, including negatives", "prefix-sum"),
               ("\"product of all the others\"", "prefix-sum")]},
    {"id": "stack", "name": "Stack", "group": "Algorithms", "patterns": ["stack"],
     "tags": ["stack", "monotonic stack"],
     "guide": [("brackets, nesting, undo", "stack"),
               ("next greater or smaller element, days until warmer", "stack"),
               ("a stack that also reports its minimum", "design")]},
    {"id": "linked-lists", "name": "Linked lists", "group": "Algorithms", "patterns": ["linked-list"],
     "tags": ["linked list"],
     "guide": [("reverse, merge, remove a node, find the middle or a cycle", "linked-list")]},
    {"id": "trees", "name": "Trees", "group": "Algorithms", "patterns": ["tree-dfs"],
     "tags": ["trees", "tree", "binary tree", "bst", "lowest common ancestor", "in-order traversal"],
     "guide": [("a node's answer combines its children's (height, LCA, valid BST)", "tree-dfs"),
               ("level by level, or what's visible from one side", "graph-bfs"),
               ("only parent links are given: walk up, or build child lists", "graph-dfs")]},
    {"id": "graphs", "name": "Graphs", "group": "Algorithms",
     "patterns": ["graph-dfs", "grid", "graph-bfs", "topo", "union-find", "dijkstra"],
     "tags": ["graphs", "graph", "bfs", "dfs", "grid", "grids", "topological sort", "topological order",
              "union-find", "union find", "connected components", "dijkstra", "weighted graph",
              "shortest path", "shortest paths"],
     "guide": [("pairs or relations: can A reach B, a value along the path, groups, a cycle", "graph-dfs"),
               ("a 2-D grid of cells: islands, regions, spreading", "grid"),
               ("fewest steps, every step costs the same", "graph-bfs"),
               ("\"X must come before Y\": order, or is it even possible?", "topo"),
               ("connections arrive over time: how many groups now?", "union-find"),
               ("edges with different non-negative costs", "dijkstra")]},
    {"id": "heaps", "name": "Heaps", "group": "Algorithms", "patterns": ["heap"],
     "tags": ["heap", "heaps", "heapq"],
     "guide": [("k largest, closest or most frequent", "heap"),
               ("repeatedly take the next earliest event or task", "heap"),
               ("how many overlap at once (rooms)", "intervals")]},
    {"id": "intervals", "name": "Intervals", "group": "Algorithms", "patterns": ["intervals"],
     "tags": ["intervals", "merge intervals", "sweep line"],
     "guide": [("merge, insert, or find the gaps", "intervals"),
               ("how many overlap at the same moment", "intervals"),
               ("keep the most non-overlapping, or the fewest arrows", "greedy")]},
    {"id": "backtracking", "name": "Backtracking", "group": "Algorithms", "patterns": ["backtracking"],
     "tags": ["backtracking"],
     "guide": [("list every combination, subset or permutation (small n)", "backtracking"),
               ("a path through a grid that spells a word", "backtracking"),
               ("count or optimise instead of listing everything", "dp-1d")]},
    {"id": "dp", "name": "Dynamic programming", "group": "Algorithms", "patterns": ["dp-1d", "dp-2d", "lis"],
     "tags": ["dynamic programming", "2-d dp", "lis", "knapsack", "0/1 knapsack", "kadane", "subset sum"],
     "guide": [("ways, minimum cost or maximum value along one sequence", "dp-1d"),
               ("two strings, a grid, or items under a capacity", "dp-2d"),
               ("the longest increasing chain, or nesting", "lis"),
               ("a choice that is provably safe to make now", "greedy")]},
    {"id": "greedy", "name": "Greedy", "group": "Algorithms", "patterns": ["greedy"],
     "tags": ["greedy"],
     "guide": [("keep the most, or use the fewest, after sorting", "greedy"),
               ("greedy fails on a small example: use DP", "dp-1d"),
               ("\"the minimum X that works\", with a greedy check", "binary-search")]},
    {"id": "tries", "name": "Tries", "group": "Algorithms", "patterns": ["trie"],
     "tags": ["trie"],
     "guide": [("many lookups by prefix, autocomplete", "trie"),
               ("prefix lookups on sorted words only", "binary-search")]},
    {"id": "design", "name": "Class design", "group": "Algorithms", "patterns": ["design"],
     "tags": ["design", "class design", "oop design", "ordereddict", "lru", "ttl", "caching"],
     "guide": [("a class whose operations must all be O(1)", "design"),
               ("the min or max while items come and go", "heap"),
               ("lookups by time or version", "binary-search")]},
    {"id": "parsing", "name": "Parsing and simulation", "group": "Practical", "patterns": ["parse-simulate"],
     "tags": ["parsing", "simulation", "csv", "json", "stdin/stdout", "state machine", "tokenizer",
              "recursive descent", "data cleaning", "event replay"],
     "guide": [("text, CSV or log lines; rules applied over time; exact output", "parse-simulate"),
               ("nested expressions or brackets", "stack"),
               ("totals and counts per key", "hashmap")]},
    {"id": "http", "name": "HTTP and APIs", "group": "Practical", "patterns": [],
     "tags": ["http", "get", "post", "rest api", "requests", "pagination", "retries"],
     "guide": []},
]
BY_ID = {t["id"]: t for t in TOPICS}

# Corrections where a tag misleads: Coin Change's "BFS" tag is an alternative solution, the tree
# problems' BFS/DFS tags belong under Trees, and the other removals are tags that describe a
# detail of the problem rather than the technique it's practice for.
REMOVE = {
    "graphs": {"coin-change", "validate-bst", "lowest-common-ancestor", "level-order-traversal",
               "right-side-view", "g-expr-flips", "g-org-chart", "g-warehouse-robot", "bb-vertical-order"},
    "greedy": {"stripe-factory-cost"},
    "design": {"g-template-expand", "cached-prices"},
    "parsing": {"add-two-numbers"},
    "hashing": {"implement-trie"},
}
ADD = {
    "intervals": {"merge-intervals"},
    "graphs": {"stripe-rbac"},
    "parsing": {"rw-sales-report", "round-robin"},
    "design": {"mp-ip-iterator"},
}

PATTERN_TOPIC = {pid: t["id"] for t in TOPICS for pid in t["patterns"]}


def problem_topics(problem):
    """Topic ids for a problem, in TOPICS order."""
    tags = {tag.lower() for tag in problem.get("tags", [])}
    found = {t["id"] for t in TOPICS if tags & set(t["tags"])}
    for p in PATTERNS:
        if problem["id"] in (p["anchor"], *p["transfer"]):
            found.add(PATTERN_TOPIC[p["id"]])
    for tid, ids in ADD.items():
        if problem["id"] in ids:
            found.add(tid)
    for tid, ids in REMOVE.items():
        if problem["id"] in ids:
            found.discard(tid)
    return [t["id"] for t in TOPICS if t["id"] in found]


def view(url_for_pattern):
    """Topics for templates: patterns and guide entries resolved to names and links."""
    out = []
    for t in TOPICS:
        out.append({
            "id": t["id"], "name": t["name"], "group": t["group"],
            "patterns": [{"id": pid, "name": PATTERN_BY_ID[pid]["name"], "href": url_for_pattern(pid)}
                         for pid in t["patterns"]],
            "guide": [{"when": when, "id": pid, "name": PATTERN_BY_ID[pid]["name"], "href": url_for_pattern(pid)}
                      for when, pid in t["guide"]],
        })
    return out
