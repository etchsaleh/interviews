"""The 80/20 pattern map: a small set of reusable templates that solve most interview problems.

Each pattern: how to spot it, one template to memorise, an anchor problem to learn it on, transfer
problems (in this app) that prove it carries over, and well-known problems the same template
solves. `check` runs against `template` in the tests, so every template is known to work.

SPOT is the "which pattern is this?" drill: a problem stated in one or two sentences, the
pattern it needs, and `also` for patterns that are a fair answer too (never used as distractors).
"""

TIERS = {
    1: "Tier 1: learn these first (most rounds use one of them)",
    2: "Tier 2: common, learn next",
    3: "Tier 3: less frequent, but one template each",
}

PATTERNS = [
    # ------------------------------------------------------------------ tier 1
    {
        "id": "hashmap",
        "name": "Hash map: look up, count, group",
        "tier": 1,
        "signals": [
            "\"find a pair / partner / complement\" in one pass",
            "count occurrences, find duplicates, first unique",
            "group things that share a key (anagrams, same domain)",
            "you'd write a nested loop to search: a dict turns the inner loop into O(1)",
        ],
        "template": '''from collections import Counter, defaultdict


def two_sum(nums, target):
    seen = {}                            # value -> index
    for i, x in enumerate(nums):
        if target - x in seen:           # the partner came earlier
            return [seen[target - x], i]
        seen[x] = i
    return []


def group_by(items, key):
    groups = defaultdict(list)
    for item in items:
        groups[key(item)].append(item)
    return list(groups.values())


def most_common(items, k):
    return [x for x, _ in Counter(items).most_common(k)]
''',
        "check": '''
assert two_sum([2, 7, 11, 15], 9) == [0, 1]
assert two_sum([1, 2], 7) == []
assert len(group_by(["eat", "tea", "tan", "ate"], lambda w: "".join(sorted(w)))) == 2
assert most_common("aabbbc", 2) == ["b", "a"]
''',
        "complexity": "O(n) time, O(n) space.",
        "gotcha": "Check for the partner **before** inserting the current element, or `x + x == target` matches itself.",
        "anchor": "two-sum",
        "transfer": ["group-anagrams", "top-k-frequent", "valid-anagram"],
        "solves": ["1 Two Sum", "49 Group Anagrams", "242 Valid Anagram", "217 Contains Duplicate",
                   "128 Longest Consecutive Sequence", "387 First Unique Character", "205 Isomorphic Strings",
                   "290 Word Pattern", "350 Intersection of Two Arrays II"],
    },
    {
        "id": "window",
        "name": "Sliding window (variable size)",
        "tier": 1,
        "signals": [
            "**contiguous** subarray or substring",
            "\"longest / shortest / count\" with a condition (at most k distinct, at most k changes, sum >= x)",
            "the condition breaks as the window grows and recovers as it shrinks",
        ],
        "template": '''from collections import Counter


def longest_window(items, k):
    """Longest stretch with at most k distinct values. Swap the 'invalid' test for your condition."""
    counts = Counter()
    left = best = 0
    for right, x in enumerate(items):
        counts[x] += 1                       # 1. grow: take items[right]
        while len(counts) > k:               # 2. shrink while the window is invalid
            counts[items[left]] -= 1
            if counts[items[left]] == 0:
                del counts[items[left]]
            left += 1
        best = max(best, right - left + 1)   # 3. the window is valid: record it
    return best
''',
        "check": '''
assert longest_window("eceba", 2) == 3
assert longest_window("aa", 1) == 2
assert longest_window("", 1) == 0
assert longest_window("abcabcbb", 3) == 8
''',
        "complexity": "O(n): each index enters and leaves the window once.",
        "gotcha": "For **shortest** windows, record the answer inside the shrink loop instead (while valid: record, then shrink). Negative numbers break sum-based windows: use prefix sums.",
        "anchor": "longest-substring",
        "transfer": ["g-healthy-stretch", "rate-limiter", "g-message-gate"],
        "solves": ["3 Longest Substring Without Repeating Characters", "340 Longest Substring with At Most K Distinct",
                   "424 Longest Repeating Character Replacement", "1004 Max Consecutive Ones III",
                   "76 Minimum Window Substring", "209 Minimum Size Subarray Sum", "567 Permutation in String",
                   "438 Find All Anagrams in a String", "904 Fruit Into Baskets", "1493 Longest Subarray of 1's After Deleting One"],
    },
    {
        "id": "two-pointers",
        "name": "Two pointers (from both ends, on sorted data)",
        "tier": 1,
        "signals": [
            "the input is **sorted**, or sorting it doesn't lose anything",
            "pairs or triples with a target sum, closest sum",
            "palindromes, reversing, partitioning in place with O(1) extra space",
        ],
        "template": '''def pair_with_sum(sorted_nums, target):
    left, right = 0, len(sorted_nums) - 1
    while left < right:
        total = sorted_nums[left] + sorted_nums[right]
        if total == target:
            return left, right
        if total < target:
            left += 1        # need a bigger sum
        else:
            right -= 1       # need a smaller sum
    return None


def three_sum(nums):
    nums, out = sorted(nums), []
    for i, x in enumerate(nums):
        if i and x == nums[i - 1]:
            continue                       # skip duplicate anchors
        left, right = i + 1, len(nums) - 1
        while left < right:
            total = x + nums[left] + nums[right]
            if total < 0:
                left += 1
            elif total > 0:
                right -= 1
            else:
                out.append([x, nums[left], nums[right]])
                left += 1
                while left < right and nums[left] == nums[left - 1]:
                    left += 1              # skip duplicate partners
    return out
''',
        "check": '''
assert pair_with_sum([1, 2, 4, 7, 11], 11) == (2, 3)
assert pair_with_sum([1, 2], 9) is None
assert three_sum([-1, 0, 1, 2, -1, -4]) == [[-1, -1, 2], [-1, 0, 1]]
assert three_sum([0, 0, 0, 0]) == [[0, 0, 0]]
''',
        "complexity": "O(n) per scan after an O(n log n) sort; 3Sum is O(n²).",
        "gotcha": "Each move must provably discard only impossible answers: say why moving `left` is safe.",
        "anchor": "three-sum",
        "transfer": ["valid-palindrome", "trapping-rain-water"],
        "solves": ["15 3Sum", "167 Two Sum II", "11 Container With Most Water", "42 Trapping Rain Water",
                   "125 Valid Palindrome", "16 3Sum Closest", "26 Remove Duplicates from Sorted Array",
                   "283 Move Zeroes", "75 Sort Colors", "977 Squares of a Sorted Array"],
    },
    {
        "id": "binary-search",
        "name": "Binary search (on an index or on the answer)",
        "tier": 1,
        "signals": [
            "sorted input and O(log n) wanted",
            "\"minimum X such that ... is possible\" / \"maximum X such that ...\": **search the answer**",
            "a yes/no check that flips once (false, false, ..., true, true)",
        ],
        "template": '''def first_true(lo, hi, ok):
    """Smallest x in [lo, hi] with ok(x), where ok flips from False to True once.
    Returns hi if no x below hi is ok, so pick hi as 'always ok' or as the 'not found' value."""
    while lo < hi:
        mid = (lo + hi) // 2
        if ok(mid):
            hi = mid          # mid works: the answer is mid or smaller
        else:
            lo = mid + 1      # mid fails: the answer is bigger
    return lo


def min_capacity(weights, days):
    """Search the answer: the smallest ship capacity that moves everything in `days` days."""
    def fits(cap):
        used, load = 1, 0
        for w in weights:
            if load + w > cap:
                used, load = used + 1, 0
            load += w
        return used <= days
    return first_true(max(weights), sum(weights), fits)
''',
        "check": '''
assert first_true(0, 10, lambda x: x * x >= 30) == 6
assert first_true(0, 5, lambda x: False) == 5
assert min_capacity([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 5) == 15
assert min_capacity([3, 2, 2, 4, 1, 4], 3) == 6
''',
        "complexity": "O(log range) checks; with an O(n) check, O(n log range).",
        "gotcha": "Write `ok` first and test it on two values by hand; then the loop is mechanical. For plain sorted lists use `bisect_left` / `bisect_right`.",
        "anchor": "binary-search",
        "transfer": ["search-rotated-array", "g-split-workload", "g-snapshot-array"],
        "solves": ["704 Binary Search", "33 Search in Rotated Sorted Array", "153 Find Minimum in Rotated Sorted Array",
                   "34 Find First and Last Position", "35 Search Insert Position", "74 Search a 2D Matrix",
                   "875 Koko Eating Bananas", "1011 Capacity To Ship Packages", "410 Split Array Largest Sum",
                   "981 Time Based Key-Value Store", "1146 Snapshot Array"],
    },
    {
        "id": "graph-dfs",
        "name": "Graph DFS: adjacency list, visited set",
        "tier": 1,
        "signals": [
            "the input is **pairs or relations**: A converts to B, X inherits from Y, a and b worked together",
            "\"can A reach B?\", \"everything connected to A\", \"how many groups?\"",
            "a value **along the path** (multiply exchange rates, add up depths)",
            "\"detect a cycle\" in dependencies or references",
        ],
        "template": '''from collections import defaultdict


def build_graph(edges, directed=False):
    graph = defaultdict(list)
    for a, b in edges:
        graph[a].append(b)
        if not directed:
            graph[b].append(a)
    return graph


def reachable(graph, start):
    """Every node reachable from start. Iterative: no recursion limit."""
    seen = {start}
    stack = [start]
    while stack:
        node = stack.pop()
        for nxt in graph.get(node, ()):
            if nxt not in seen:              # the visited set stops cycles looping forever
                seen.add(nxt)
                stack.append(nxt)
    return seen


def path_value(graph, start, goal):
    """graph: node -> [(next, weight)]. Product of the weights along a path (exchange rates)."""
    seen = {start}
    stack = [(start, 1.0)]                   # carry the value so far with each node
    while stack:
        node, value = stack.pop()
        if node == goal:
            return value
        for nxt, weight in graph.get(node, ()):
            if nxt not in seen:
                seen.add(nxt)
                stack.append((nxt, value * weight))
    return None


def has_cycle(graph):
    """Directed graph: a cycle means meeting a node that is still on the current path."""
    state = {}                               # node -> "on path" or "done"

    def visit(node):
        state[node] = "on path"
        for nxt in graph.get(node, ()):
            if state.get(nxt) == "on path":
                return True
            if nxt not in state and visit(nxt):
                return True
        state[node] = "done"
        return False

    return any(visit(node) for node in list(graph) if node not in state)
''',
        "check": '''
g = build_graph([("a", "b"), ("b", "c"), ("d", "e")])
assert reachable(g, "a") == {"a", "b", "c"} and reachable(g, "e") == {"d", "e"}
assert reachable(g, "z") == {"z"}
rates = defaultdict(list)
for a, b, r in [("USD", "EUR", 0.9), ("EUR", "GBP", 0.85)]:
    rates[a].append((b, r))
    rates[b].append((a, 1 / r))
assert abs(path_value(rates, "USD", "GBP") - 0.765) < 1e-9
assert abs(path_value(rates, "GBP", "USD") - 1 / 0.765) < 1e-9
assert path_value(rates, "USD", "JPY") is None and path_value(rates, "USD", "USD") == 1.0
assert has_cycle({"a": ["b"], "b": ["c"], "c": ["a"]})
assert not has_cycle({"a": ["b", "c"], "b": ["c"], "c": []})
assert not has_cycle(build_graph([("x", "y")], directed=True))
''',
        "complexity": "O(V + E).",
        "gotcha": "Mark a node as seen when you **push** it, not when you pop it, or it gets pushed many times. For an undirected graph, add both directions; for rates, add the reverse edge as `1 / rate`. Recursive DFS hits Python's limit around 1,000 deep: use the stack version for big inputs.",
        "anchor": "team-groups",
        "transfer": ["stripe-currency-converter", "g-template-expand", "stripe-rbac"],
        "solves": ["547 Number of Provinces", "323 Number of Connected Components", "399 Evaluate Division",
                   "133 Clone Graph", "841 Keys and Rooms", "1971 Find if Path Exists in Graph",
                   "785 Is Graph Bipartite?", "690 Employee Importance", "207 Course Schedule (cycle check)",
                   "802 Find Eventual Safe States"],
    },
    {
        "id": "grid",
        "name": "Grid BFS / DFS (flood fill)",
        "tier": 1,
        "signals": [
            "a 2-D grid of cells: islands, regions, rooms, oranges, water flow",
            "\"connected\" means up/down/left/right neighbours",
            "count regions, measure them, or spread from many sources at once (multi-source BFS)",
        ],
        "template": '''from collections import deque


def flood(grid, r, c, seen):
    """BFS over 4-connected '1' cells starting at (r, c); returns the region's size."""
    rows, cols = len(grid), len(grid[0])
    queue = deque([(r, c)])
    seen.add((r, c))
    size = 0
    while queue:
        r, c = queue.popleft()
        size += 1
        for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == "1" and (nr, nc) not in seen:
                seen.add((nr, nc))          # mark when queued, not when popped
                queue.append((nr, nc))
    return size


def count_regions(grid):
    seen = set()
    return sum(1 for r, row in enumerate(grid) for c, cell in enumerate(row)
               if cell == "1" and (r, c) not in seen and flood(grid, r, c, seen))
''',
        "check": '''
assert count_regions(["110", "010", "001"]) == 2
assert count_regions(["000"]) == 0
assert flood(["111", "101"], 0, 0, set()) == 5
''',
        "complexity": "O(rows × cols): every cell is queued at most once.",
        "gotcha": "Use BFS with a deque (recursive DFS hits Python's recursion limit around 1,000 cells deep). Multi-source: put every source in the queue before the loop.",
        "anchor": "number-of-islands",
        "transfer": ["word-search", "g-islands-online", "g-ski-routes"],
        "solves": ["200 Number of Islands", "695 Max Area of Island", "733 Flood Fill", "994 Rotting Oranges",
                   "130 Surrounded Regions", "417 Pacific Atlantic Water Flow", "542 01 Matrix",
                   "1091 Shortest Path in Binary Matrix", "286 Walls and Gates", "463 Island Perimeter"],
    },
    {
        "id": "graph-bfs",
        "name": "BFS: fewest steps, level by level",
        "tier": 1,
        "signals": [
            "\"fewest steps / moves / hops / transformations\"",
            "every move costs the same",
            "states you can generate on the fly (words one letter apart, lock combinations)",
            "a tree processed **level by level** (for each level, pop exactly `len(queue)` nodes)",
        ],
        "template": '''from collections import deque


def shortest_path(neighbours, start, goal):
    """Fewest moves from start to goal; neighbours(node) yields next states. -1 if unreachable."""
    dist = {start: 0}
    queue = deque([start])
    while queue:
        node = queue.popleft()
        if node == goal:
            return dist[node]
        for nxt in neighbours(node):
            if nxt not in dist:              # first visit is the shortest
                dist[nxt] = dist[node] + 1
                queue.append(nxt)
    return -1
''',
        "check": '''
graph = {"a": ["b", "c"], "b": ["d"], "c": ["d"], "d": ["e"], "e": []}
assert shortest_path(lambda n: graph[n], "a", "e") == 3
assert shortest_path(lambda n: graph[n], "e", "a") == -1
assert shortest_path(lambda n: [n + 1, n * 2], 2, 9) == 3
''',
        "complexity": "O(V + E).",
        "gotcha": "BFS gives shortest paths only when all moves cost the same; with weights, use Dijkstra. Generate neighbours lazily when the graph is implicit.",
        "anchor": "fewest-hops",
        "transfer": ["g-word-ladder", "level-order-traversal", "right-side-view"],
        "solves": ["127 Word Ladder", "752 Open the Lock", "433 Minimum Genetic Mutation", "909 Snakes and Ladders",
                   "1091 Shortest Path in Binary Matrix", "133 Clone Graph", "841 Keys and Rooms",
                   "815 Bus Routes", "102 Binary Tree Level Order Traversal", "199 Binary Tree Right Side View",
                   "103 Zigzag Level Order", "111 Minimum Depth of Binary Tree"],
    },
    {
        "id": "topo",
        "name": "Topological sort (Kahn's algorithm)",
        "tier": 1,
        "signals": [
            "\"X must happen before Y\": prerequisites, build order, dependencies",
            "\"is it possible?\" = is there a cycle?",
            "fewest rounds / terms = number of levels; earliest finish = longest path in that order",
        ],
        "template": '''from collections import deque


def topo_order(n, edges):
    """Kahn's algorithm. edges are (before, after). Returns [] if there's a cycle."""
    after = [[] for _ in range(n)]
    indegree = [0] * n
    for a, b in edges:
        after[a].append(b)
        indegree[b] += 1
    queue = deque(i for i in range(n) if indegree[i] == 0)
    order = []
    while queue:
        node = queue.popleft()
        order.append(node)
        for nxt in after[node]:
            indegree[nxt] -= 1
            if indegree[nxt] == 0:           # all its prerequisites are done
                queue.append(nxt)
    return order if len(order) == n else []
''',
        "check": '''
assert topo_order(4, [(0, 1), (0, 2), (1, 3), (2, 3)]) in ([0, 1, 2, 3], [0, 2, 1, 3])
assert topo_order(2, [(0, 1), (1, 0)]) == []
assert topo_order(3, []) == [0, 1, 2]
''',
        "complexity": "O(V + E).",
        "gotcha": "Get the edge direction right (LeetCode's `[a, b]` means b comes first). `[[]] * n` shares one list: use a comprehension.",
        "anchor": "build-order",
        "transfer": ["g-course-plan", "g-alien-order"],
        "solves": ["207 Course Schedule", "210 Course Schedule II", "269 Alien Dictionary", "1136 Parallel Courses",
                   "2050 Parallel Courses III", "802 Find Eventual Safe States", "444 Sequence Reconstruction",
                   "1203 Sort Items by Groups Respecting Dependencies"],
    },
    {
        "id": "union-find",
        "name": "Union-find (disjoint sets)",
        "tier": 1,
        "signals": [
            "\"are these connected?\" / \"how many groups?\" while connections are **added**",
            "friends over time, merging accounts, redundant edges",
            "removals known in advance: replay them backwards as additions",
        ],
        "template": '''class DSU:
    def __init__(self, n):
        self.parent = list(range(n))
        self.size = [1] * n
        self.groups = n

    def find(self, x):
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]   # path halving
            x = self.parent[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False                     # already connected (a cycle edge)
        if self.size[ra] < self.size[rb]:
            ra, rb = rb, ra
        self.parent[rb] = ra                 # attach the smaller tree
        self.size[ra] += self.size[rb]
        self.groups -= 1
        return True
''',
        "check": '''
d = DSU(5)
assert d.union(0, 1) and d.union(3, 4) and not d.union(1, 0)
assert d.groups == 3 and d.find(0) == d.find(1) and d.find(2) != d.find(3)
assert d.union(1, 4) and d.groups == 2 and d.size[d.find(3)] == 4
''',
        "complexity": "Almost O(1) per operation (inverse Ackermann).",
        "gotcha": "Iterative `find` (no recursion limit). Union-find can't split groups: for deletions, go offline and reverse time.",
        "anchor": "team-groups",
        "transfer": ["g-friend-groups", "g-islands-online", "g-range-overwrite"],
        "solves": ["547 Number of Provinces", "323 Number of Connected Components", "684 Redundant Connection",
                   "1101 Earliest Moment When Everyone Become Friends", "305 Number of Islands II", "721 Accounts Merge",
                   "990 Satisfiability of Equality Equations", "261 Graph Valid Tree", "1584 Min Cost to Connect All Points (Kruskal)"],
    },
    {
        "id": "tree-dfs",
        "name": "Tree DFS (pass down, return up)",
        "tier": 1,
        "signals": [
            "any binary-tree question that isn't \"level by level\"",
            "an answer for a node combines its children's answers (height, diameter, path sum, LCA)",
            "a constraint flows from the root (BST bounds, path so far)",
        ],
        "template": '''def is_bst(node, low=float("-inf"), high=float("inf")):
    """Pass constraints DOWN through the arguments."""
    if node is None:
        return True
    if not low < node.val < high:
        return False
    return is_bst(node.left, low, node.val) and is_bst(node.right, node.val, high)


def diameter(root):
    """Return answers UP; track a global best on the side."""
    best = 0

    def height(node):
        nonlocal best
        if node is None:
            return 0
        left, right = height(node.left), height(node.right)
        best = max(best, left + right)       # the longest path through this node
        return 1 + max(left, right)

    height(root)
    return best
''',
        "check": '''
class N:
    def __init__(self, val, left=None, right=None):
        self.val, self.left, self.right = val, left, right

assert is_bst(N(2, N(1), N(3))) and not is_bst(N(5, N(1), N(4, N(3), N(6))))
assert diameter(N(1, N(2, N(4), N(5)), N(3))) == 3
assert diameter(None) == 0
''',
        "complexity": "O(n) time, O(height) stack.",
        "gotcha": "Decide first: what does the function return for one node, and what does it need from its children? Checking only `left.val < node.val` is the classic BST bug.",
        "anchor": "validate-bst",
        "transfer": ["lowest-common-ancestor", "kth-smallest-bst", "g-org-chart"],
        "solves": ["98 Validate BST", "104 Maximum Depth", "236 Lowest Common Ancestor", "543 Diameter of Binary Tree",
                   "124 Binary Tree Maximum Path Sum", "112 Path Sum", "226 Invert Binary Tree", "110 Balanced Binary Tree",
                   "572 Subtree of Another Tree", "230 Kth Smallest in a BST", "105 Construct Tree from Preorder and Inorder"],
    },
    {
        "id": "heap",
        "name": "Heap: top k, merge k, next event",
        "tier": 1,
        "signals": [
            "\"k largest / smallest / closest / most frequent\"",
            "repeatedly take the smallest next thing (merge k sorted, schedule, simulate events)",
            "a running median: two heaps",
        ],
        "template": '''import heapq


def k_largest(nums, k):
    heap = []                        # min-heap holding the k largest so far
    for x in nums:
        heapq.heappush(heap, x)
        if len(heap) > k:
            heapq.heappop(heap)      # drop the smallest of them
    return sorted(heap, reverse=True)


def merge_sorted(lists):
    heap = [(lst[0], i, 0) for i, lst in enumerate(lists) if lst]   # (value, list, index)
    heapq.heapify(heap)
    out = []
    while heap:
        value, i, j = heapq.heappop(heap)
        out.append(value)
        if j + 1 < len(lists[i]):
            heapq.heappush(heap, (lists[i][j + 1], i, j + 1))
    return out
''',
        "check": '''
assert k_largest([3, 2, 1, 5, 6, 4], 2) == [6, 5]
assert merge_sorted([[1, 4, 5], [1, 3, 4], [2, 6], []]) == [1, 1, 2, 3, 4, 4, 5, 6]
''',
        "complexity": "O(n log k) for top k; O(N log k) to merge N items from k lists.",
        "gotcha": "`heapq` is a min-heap: push `-x` for a max-heap. Add a tie-breaker (index or counter) when items themselves can't be compared.",
        "anchor": "top-k-frequent",
        "transfer": ["ticket-queue", "g-stream-average", "g-meeting-rooms"],
        "solves": ["347 Top K Frequent Elements", "215 Kth Largest Element", "973 K Closest Points to Origin",
                   "23 Merge k Sorted Lists", "295 Find Median from Data Stream", "621 Task Scheduler",
                   "378 Kth Smallest Element in a Sorted Matrix", "1046 Last Stone Weight", "692 Top K Frequent Words"],
    },
    {
        "id": "intervals",
        "name": "Intervals: sort, then sweep",
        "tier": 1,
        "signals": [
            "start/end pairs: meetings, bookings, ranges",
            "merge overlaps, count overlaps at once (rooms), find gaps, insert one",
        ],
        "template": '''def merge(intervals):
    out = []
    for start, end in sorted(intervals):
        if out and start <= out[-1][1]:            # overlaps the last merged interval
            out[-1][1] = max(out[-1][1], end)
        else:
            out.append([start, end])
    return out


def max_overlap(intervals):
    """Rooms needed for half-open [start, end): +1 at a start, -1 at an end."""
    events = sorted([(s, 1) for s, _ in intervals] + [(e, -1) for _, e in intervals])
    best = current = 0
    for _, delta in events:                        # ends sort before starts at the same time
        current += delta
        best = max(best, current)
    return best
''',
        "check": '''
assert merge([[1, 3], [8, 10], [2, 6], [15, 18]]) == [[1, 6], [8, 10], [15, 18]]
assert merge([[1, 4], [4, 5]]) == [[1, 5]]
assert max_overlap([(0, 30), (5, 10), (15, 20)]) == 2
assert max_overlap([(1, 2), (2, 3)]) == 1
''',
        "complexity": "O(n log n) for the sort; the sweep is O(n).",
        "gotcha": "Ask whether touching intervals (`[1, 2]` and `[2, 3]`) overlap: it decides `<` vs `<=` and the event order on ties.",
        "anchor": "merge-intervals",
        "transfer": ["meeting-rooms-ii", "g-meeting-rooms", "g-range-overwrite"],
        "solves": ["56 Merge Intervals", "57 Insert Interval", "252 Meeting Rooms", "253 Meeting Rooms II",
                   "435 Non-overlapping Intervals", "452 Minimum Number of Arrows", "986 Interval List Intersections",
                   "1094 Car Pooling", "759 Employee Free Time"],
    },
    {
        "id": "parse-simulate",
        "name": "Parse, then simulate (practical rounds)",
        "tier": 1,
        "signals": [
            "the input is **text**: CSV rows, log lines, commands, one string of events",
            "rules applied in order over time (balances, states, schedules), often by timestamp",
            "a multi-part spec where each part adds a rule, and an exact output format",
        ],
        "template": '''from collections import defaultdict
from dataclasses import dataclass


@dataclass
class Event:
    time: int
    account: str
    kind: str
    amount: int                              # integer cents: never floats for money


def parse(lines):
    """One record per line: 'time,account,kind,amount'. Convert types once, here."""
    events = []
    for line in lines:
        line = line.strip()
        if not line:
            continue                         # skip blank lines
        time, account, kind, amount = (field.strip() for field in line.split(","))
        events.append(Event(int(time), account, kind, int(amount)))
    return events


def simulate(events):
    balances = defaultdict(int)
    rejected = []

    def deposit(e):
        balances[e.account] += e.amount
        return True

    def withdraw(e):
        if balances[e.account] < e.amount:
            return False                     # a rule: no overdrafts
        balances[e.account] -= e.amount
        return True

    handlers = {"deposit": deposit, "withdraw": withdraw}   # a new part = a new handler
    for e in sorted(events, key=lambda e: e.time):          # sorted() is stable: ties keep input order
        if not handlers[e.kind](e):
            rejected.append(e)
    return dict(balances), rejected


def report(balances):
    return [f"{account}: {cents // 100}.{cents % 100:02d}" for account, cents in sorted(balances.items())]
''',
        "check": '''
events = parse(["3,bob,withdraw,500", "1, bob, deposit, 1000", "", "2,amy,deposit,250", "4,amy,withdraw,300"])
balances, rejected = simulate(events)
assert balances == {"bob": 500, "amy": 250}
assert [e.time for e in rejected] == [4]
assert report(balances) == ["amy: 2.50", "bob: 5.00"]
''',
        "complexity": "O(n log n) for the sort; each event is O(1) with dicts.",
        "gotcha": "Read the whole spec and every example before coding, and write down each tie-break. Keep parsing, rules and output separate so a new part changes one function. Run the given example first.",
        "anchor": "stripe-transaction-fees",
        "transfer": ["stripe-split-tender", "stripe-async-events", "rw-inventory-reorder"],
        "solves": ["2043 Simple Bank System", "1472 Design Browser History", "68 Text Justification",
                   "588 Design In-Memory File System", "1797 Design Authentication Manager",
                   "635 Design Log Storage System", "722 Remove Comments", "468 Validate IP Address",
                   "937 Reorder Data in Log Files", "2034 Stock Price Fluctuation"],
    },
    # ------------------------------------------------------------------ tier 2
    {
        "id": "prefix-sum",
        "name": "Prefix sums (+ hash map)",
        "tier": 2,
        "signals": [
            "sum of a range, many times",
            "count subarrays with sum = k / divisible by k / equal 0s and 1s, **with negatives**",
            "products or sums \"except self\"",
        ],
        "template": '''from collections import Counter
from itertools import accumulate


def count_subarrays(nums, k):
    """Subarrays summing to k: sum(i..j) = prefix[j] - prefix[i]."""
    seen = Counter({0: 1})               # prefix sum -> how many times seen; 0 = empty prefix
    prefix = count = 0
    for x in nums:
        prefix += x
        count += seen[prefix - k]        # earlier prefixes that leave exactly k
        seen[prefix] += 1
    return count


def range_sum(nums):
    prefix = [0, *accumulate(nums)]
    return lambda i, j: prefix[j] - prefix[i]       # sum of nums[i:j] in O(1)
''',
        "check": '''
assert count_subarrays([1, 1, 1], 2) == 2
assert count_subarrays([1, -1, 0], 0) == 3
assert range_sum([2, 4, 6])(1, 3) == 10
''',
        "complexity": "O(n) time and space.",
        "gotcha": "Start the counter with `{0: 1}`; read before you write. A sliding window fails as soon as numbers can be negative.",
        "anchor": "subarray-sum-k",
        "transfer": ["product-except-self", "g-split-workload"],
        "solves": ["560 Subarray Sum Equals K", "238 Product of Array Except Self", "303 Range Sum Query",
                   "304 Range Sum Query 2D", "525 Contiguous Array", "974 Subarray Sums Divisible by K",
                   "523 Continuous Subarray Sum", "724 Find Pivot Index", "1248 Count Number of Nice Subarrays"],
    },
    {
        "id": "stack",
        "name": "Stack and monotonic stack",
        "tier": 2,
        "signals": [
            "matching brackets, nested structure, undo, parsing expressions",
            "\"next greater / smaller element\", \"days until warmer\", spans",
            "largest rectangle: each bar needs its nearest smaller neighbours",
        ],
        "template": '''def next_greater(nums):
    """Index of the next larger value for each index (-1 if none)."""
    answer = [-1] * len(nums)
    stack = []                       # indices still waiting; their values are decreasing
    for i, x in enumerate(nums):
        while stack and nums[stack[-1]] < x:
            answer[stack.pop()] = i  # x is the first larger value they've seen
        stack.append(i)
    return answer


def balanced(text):
    pairs = {")": "(", "]": "[", "}": "{"}
    stack = []
    for ch in text:
        if ch in "([{":
            stack.append(ch)
        elif ch in pairs and (not stack or stack.pop() != pairs[ch]):
            return False
    return not stack
''',
        "check": '''
assert next_greater([73, 74, 75, 71, 69, 72, 76, 73]) == [1, 2, 6, 5, 5, 6, -1, -1]
assert balanced("{[()]}") and not balanced("(]") and not balanced("((")
''',
        "complexity": "O(n): every index is pushed and popped once.",
        "gotcha": "Store **indices** on the stack (you need distances and positions), not values.",
        "anchor": "daily-temperatures",
        "transfer": ["valid-parentheses", "decode-string", "min-stack"],
        "solves": ["739 Daily Temperatures", "496 Next Greater Element I", "503 Next Greater Element II",
                   "84 Largest Rectangle in Histogram", "901 Online Stock Span", "20 Valid Parentheses",
                   "155 Min Stack", "394 Decode String", "150 Evaluate Reverse Polish Notation", "71 Simplify Path",
                   "402 Remove K Digits"],
    },
    {
        "id": "backtracking",
        "name": "Backtracking (choose, explore, un-choose)",
        "tier": 2,
        "signals": [
            "\"all\" / \"every\" combination, subset, permutation, arrangement",
            "small n (around 20 or fewer): exponential output is expected",
            "build a candidate step by step and abandon it early when it can't work",
        ],
        "template": '''def subsets(items):
    out, path = [], []

    def backtrack(start):
        out.append(path[:])              # record a COPY (path keeps changing)
        for i in range(start, len(items)):
            path.append(items[i])        # choose
            backtrack(i + 1)             # explore (i + 1: each item once; i: reuse allowed)
            path.pop()                   # un-choose

    backtrack(0)
    return out


def permutations(items):
    out, path, used = [], [], [False] * len(items)

    def backtrack():
        if len(path) == len(items):
            out.append(path[:])
            return
        for i, x in enumerate(items):
            if not used[i]:
                used[i] = True
                path.append(x)
                backtrack()
                path.pop()
                used[i] = False

    backtrack()
    return out
''',
        "check": '''
assert sorted(subsets([1, 2, 3])) == sorted([[], [1], [2], [3], [1, 2], [1, 3], [2, 3], [1, 2, 3]])
assert len(permutations([1, 2, 3])) == 6 and [3, 1, 2] in permutations([1, 2, 3])
''',
        "complexity": "Proportional to the output: O(2ⁿ · n) subsets, O(n! · n) permutations.",
        "gotcha": "Append `path[:]`, not `path`. Explain why memoising can't beat the output size.",
        "anchor": "subsets",
        "transfer": ["combination-sum", "word-search", "g-brace-expansion"],
        "solves": ["78 Subsets", "90 Subsets II", "46 Permutations", "47 Permutations II", "39 Combination Sum",
                   "40 Combination Sum II", "77 Combinations", "17 Letter Combinations of a Phone Number",
                   "22 Generate Parentheses", "79 Word Search", "51 N-Queens", "131 Palindrome Partitioning"],
    },
    {
        "id": "greedy",
        "name": "Greedy: sort, then take the best choice now",
        "tier": 2,
        "signals": [
            "\"maximum number of ...\" / \"fewest ... needed\" after choosing an order",
            "keep the most non-overlapping intervals, fewest arrows, fewest boats",
            "a choice you never need to undo (\"can I reach the end?\", \"take the longest match\")",
        ],
        "template": '''def max_non_overlapping(intervals):
    """Most intervals kept with no overlap: always keep the one that ENDS first."""
    count, last_end = 0, float("-inf")
    for start, end in sorted(intervals, key=lambda iv: iv[1]):
        if start >= last_end:                # touching ends don't overlap here
            count += 1
            last_end = end
    return count


def can_jump(steps):
    """Jump Game: steps[i] is the longest jump from i. Track only the farthest reachable index."""
    farthest = 0
    for i, step in enumerate(steps):
        if i > farthest:
            return False                     # i can't be reached
        farthest = max(farthest, i + step)
    return True


def min_boats(weights, limit):
    """At most two people per boat: pair the heaviest with the lightest when they fit."""
    weights = sorted(weights)
    left, right, boats = 0, len(weights) - 1, 0
    while left <= right:
        if weights[left] + weights[right] <= limit:
            left += 1                        # the lightest rides along
        right -= 1                           # the heaviest always leaves
        boats += 1
    return boats
''',
        "check": '''
assert max_non_overlapping([(1, 2), (2, 3), (3, 4), (1, 3)]) == 3
assert max_non_overlapping([]) == 0
assert can_jump([2, 3, 1, 1, 4]) and not can_jump([3, 2, 1, 0, 4]) and can_jump([0])
assert min_boats([3, 2, 2, 1], 3) == 3 and min_boats([1, 2], 3) == 1 and min_boats([3, 5, 3, 4], 5) == 4
''',
        "complexity": "Usually O(n log n) for the sort, then one O(n) pass.",
        "gotcha": "Greedy is only right when you can say why the choice never hurts (an **exchange argument**: any best answer can be changed to include it). Try a 3- or 4-item counterexample first; if greedy fails it, the problem is DP.",
        "anchor": "stripe-money-transfer",
        "transfer": ["gs-tokenize", "g-rental-fleet", "g-lr-swaps"],
        "solves": ["435 Non-overlapping Intervals", "452 Minimum Number of Arrows to Burst Balloons", "55 Jump Game",
                   "45 Jump Game II", "881 Boats to Save People", "134 Gas Station", "763 Partition Labels",
                   "406 Queue Reconstruction by Height", "1029 Two City Scheduling", "621 Task Scheduler"],
    },
    {
        "id": "dp-1d",
        "name": "1-D dynamic programming",
        "tier": 2,
        "signals": [
            "\"how many ways\", \"minimum cost\", \"maximum value\", \"is it possible\" over a sequence",
            "the answer at position i depends on a few earlier positions",
            "take-or-skip choices at each index (robbing houses, coins, word breaks)",
        ],
        "template": '''def min_coins(coins, amount):
    best = [0] + [float("inf")] * amount     # best[a]: fewest coins that make a
    for a in range(1, amount + 1):
        for c in coins:
            if c <= a:
                best[a] = min(best[a], best[a - c] + 1)
    return best[amount] if best[amount] != float("inf") else -1


def rob(houses):
    """Take-or-skip with O(1) space: no two adjacent houses."""
    take = skip = 0
    for x in houses:
        take, skip = skip + x, max(take, skip)
    return max(take, skip)
''',
        "check": '''
assert min_coins([1, 2, 5], 11) == 3 and min_coins([2], 3) == -1 and min_coins([1], 0) == 0
assert rob([2, 7, 9, 3, 1]) == 12 and rob([]) == 0
''',
        "complexity": "O(n × choices) time; often O(1) space by keeping the last few values.",
        "gotcha": "Say the state in words first: \"best[a] = fewest coins that make a\". Then the base case, then the transition.",
        "anchor": "climbing-stairs",
        "transfer": ["coin-change", "max-subarray", "g-query-segmentation"],
        "solves": ["70 Climbing Stairs", "198 House Robber", "213 House Robber II", "322 Coin Change",
                   "518 Coin Change II", "53 Maximum Subarray", "139 Word Break", "91 Decode Ways",
                   "152 Maximum Product Subarray", "746 Min Cost Climbing Stairs", "55 Jump Game"],
    },
    {
        "id": "dp-2d",
        "name": "2-D dynamic programming and knapsack",
        "tier": 2,
        "signals": [
            "two strings (common subsequence, edit distance) or a grid (paths)",
            "pick items under a capacity, each at most once (0/1 knapsack), possibly two capacities",
        ],
        "template": '''def lcs(a, b):
    prev = [0] * (len(b) + 1)                # prev[j]: LCS of the previous prefix of a and b[:j]
    for ch in a:
        cur = [0]
        for j, other in enumerate(b, 1):
            cur.append(prev[j - 1] + 1 if ch == other else max(prev[j], cur[j - 1]))
        prev = cur
    return prev[-1]


def knapsack(items, capacity):
    """0/1 knapsack: items are (weight, value), each used at most once."""
    best = [0] * (capacity + 1)
    for weight, value in items:
        for c in range(capacity, weight - 1, -1):   # downwards = each item once
            best[c] = max(best[c], best[c - weight] + value)
    return best[capacity]
''',
        "check": '''
assert lcs("abcde", "ace") == 3 and lcs("abc", "def") == 0
assert knapsack([(1, 1), (3, 4), (4, 5), (5, 7)], 7) == 9
''',
        "complexity": "O(n × m) time; one or two rows of space.",
        "gotcha": "Iterate capacity **downwards** for 0/1 items (upwards reuses items). `[[0] * m] * n` aliases rows.",
        "anchor": "longest-common-subsequence",
        "transfer": ["partition-equal-subset", "g-two-budget-jobs", "g-ski-routes"],
        "solves": ["1143 Longest Common Subsequence", "72 Edit Distance", "62 Unique Paths", "64 Minimum Path Sum",
                   "416 Partition Equal Subset Sum", "494 Target Sum", "474 Ones and Zeroes", "221 Maximal Square",
                   "516 Longest Palindromic Subsequence", "329 Longest Increasing Path in a Matrix"],
    },
    {
        "id": "design",
        "name": "O(1) design: dict + list / deque / OrderedDict",
        "tier": 2,
        "signals": [
            "\"design a class\" whose operations must all be O(1) (or O(log n))",
            "caches, rate limiters, random pickers, versioned stores",
            "pair a dict (find by key) with an ordered structure (order, recency, random index)",
        ],
        "template": '''import random
from collections import OrderedDict


class LRUCache:
    def __init__(self, capacity):
        self.capacity, self.data = capacity, OrderedDict()

    def get(self, key):
        if key not in self.data:
            return -1
        self.data.move_to_end(key)           # most recently used at the end
        return self.data[key]

    def put(self, key, value):
        self.data[key] = value
        self.data.move_to_end(key)
        if len(self.data) > self.capacity:
            self.data.popitem(last=False)    # evict the least recently used


class RandomSet:
    def __init__(self):
        self.items, self.index = [], {}      # list for random picks, dict for positions

    def add(self, x):
        if x not in self.index:
            self.index[x] = len(self.items)
            self.items.append(x)

    def remove(self, x):
        i = self.index.pop(x)
        last = self.items.pop()
        if i < len(self.items):              # move the last item into the hole
            self.items[i] = last
            self.index[last] = i

    def pick(self):
        return random.choice(self.items)
''',
        "check": '''
c = LRUCache(2)
c.put(1, 1); c.put(2, 2); assert c.get(1) == 1
c.put(3, 3); assert c.get(2) == -1 and c.get(3) == 3
s = RandomSet()
for x in "abc":
    s.add(x)
s.remove("a"); s.remove("c")
assert s.items == ["b"] and s.index == {"b": 0} and s.pick() == "b"
''',
        "complexity": "O(1) per operation.",
        "gotcha": "Write down each operation's cost before coding; the structure falls out of the slowest one.",
        "anchor": "lru-cache",
        "transfer": ["g-random-pool", "underground-system", "g-snapshot-array", "ttl-cache"],
        "solves": ["146 LRU Cache", "380 Insert Delete GetRandom O(1)", "1396 Design Underground System",
                   "155 Min Stack", "359 Logger Rate Limiter", "362 Design Hit Counter", "981 Time Based Key-Value Store",
                   "1146 Snapshot Array", "460 LFU Cache"],
    },
    # ------------------------------------------------------------------ tier 3
    {
        "id": "dijkstra",
        "name": "Dijkstra (weighted shortest path)",
        "tier": 3,
        "signals": [
            "shortest / cheapest / fastest path where edges have **different non-negative** costs",
            "\"minimum effort\" paths in a grid (cost = max step along the path)",
        ],
        "template": '''import heapq


def dijkstra(graph, source):
    """graph: node -> [(neighbour, weight)], weights >= 0. Shortest distance to every reachable node."""
    dist = {source: 0}
    heap = [(0, source)]
    while heap:
        d, node = heapq.heappop(heap)
        if d > dist[node]:
            continue                         # stale entry: a shorter path was found already
        for nxt, w in graph.get(node, ()):
            if d + w < dist.get(nxt, float("inf")):
                dist[nxt] = d + w
                heapq.heappush(heap, (d + w, nxt))
    return dist
''',
        "check": '''
g = {1: [(2, 1), (3, 4)], 2: [(3, 2), (4, 7)], 3: [(4, 1)]}
assert dijkstra(g, 1) == {1: 0, 2: 1, 3: 3, 4: 4}
assert dijkstra({}, "x") == {"x": 0}
''',
        "complexity": "O(E log V).",
        "gotcha": "Skip stale heap entries. Negative weights break it (Bellman-Ford). \"At most k stops\" needs the stop count in the state.",
        "anchor": "broadcast-time",
        "transfer": ["g-word-ladder"],
        "solves": ["743 Network Delay Time", "1631 Path With Minimum Effort", "1514 Path with Maximum Probability",
                   "778 Swim in Rising Water", "1976 Number of Ways to Arrive at Destination", "787 Cheapest Flights Within K Stops (with stops in the state)"],
    },
    {
        "id": "linked-list",
        "name": "Linked-list pointers (dummy node, fast/slow)",
        "tier": 3,
        "signals": [
            "anything on a singly linked list: reverse, merge, remove, find the middle or a cycle",
            "O(1) extra memory required",
        ],
        "template": '''def reverse(head):
    prev = None
    while head:
        nxt = head.next          # save, then re-point, then advance
        head.next = prev
        prev, head = head, nxt
    return prev


def middle(head):
    slow = fast = head
    while fast and fast.next:    # fast moves 2, slow moves 1
        slow, fast = slow.next, fast.next.next
    return slow


def merge(a, b, node_type):
    dummy = tail = node_type(0)  # a dummy head removes the "empty list" special case
    while a and b:
        if a.val <= b.val:
            tail.next, a = a, a.next
        else:
            tail.next, b = b, b.next
        tail = tail.next
    tail.next = a or b
    return dummy.next
''',
        "check": '''
class L:
    def __init__(self, val, next=None):
        self.val, self.next = val, next

def build(vals):
    head = None
    for v in reversed(vals):
        head = L(v, head)
    return head

def vals(node):
    out = []
    while node:
        out.append(node.val); node = node.next
    return out

assert vals(reverse(build([1, 2, 3]))) == [3, 2, 1] and reverse(None) is None
assert middle(build([1, 2, 3, 4, 5])).val == 3 and middle(build([1, 2, 3, 4])).val == 3
assert vals(merge(build([1, 3, 5]), build([2, 4]), L)) == [1, 2, 3, 4, 5]
''',
        "complexity": "O(n) time, O(1) space.",
        "gotcha": "Draw three boxes and move the arrows by hand before coding; that's exactly what a Google-Doc round expects.",
        "anchor": "reverse-linked-list",
        "transfer": ["merge-two-sorted-lists", "linked-list-cycle", "remove-nth-from-end"],
        "solves": ["206 Reverse Linked List", "21 Merge Two Sorted Lists", "141 Linked List Cycle", "142 Linked List Cycle II",
                   "19 Remove Nth Node From End", "876 Middle of the Linked List", "143 Reorder List",
                   "234 Palindrome Linked List", "2 Add Two Numbers", "160 Intersection of Two Linked Lists"],
    },
    {
        "id": "trie",
        "name": "Trie (prefix tree)",
        "tier": 3,
        "signals": [
            "many lookups by **prefix**: autocomplete, \"starts with\", word games",
            "searching many words at once on a board",
        ],
        "template": '''class Trie:
    def __init__(self):
        self.root = {}

    def insert(self, word):
        node = self.root
        for ch in word:
            node = node.setdefault(ch, {})
        node["$"] = True                     # end-of-word marker

    def _walk(self, prefix):
        node = self.root
        for ch in prefix:
            if ch not in node:
                return None
            node = node[ch]
        return node

    def contains(self, word):
        node = self._walk(word)
        return node is not None and "$" in node

    def starts_with(self, prefix):
        return self._walk(prefix) is not None
''',
        "check": '''
t = Trie()
for w in ("apple", "app", "bat"):
    t.insert(w)
assert t.contains("app") and not t.contains("ap") and t.starts_with("ap") and not t.starts_with("c")
''',
        "complexity": "O(length of the word) per operation.",
        "gotcha": "Nested dicts are the fastest trie to write in an interview; mention a node class only if asked.",
        "anchor": "implement-trie",
        "transfer": ["search-suggestions"],
        "solves": ["208 Implement Trie", "211 Design Add and Search Words", "212 Word Search II",
                   "1268 Search Suggestions System", "648 Replace Words", "14 Longest Common Prefix", "720 Longest Word in Dictionary"],
    },
    {
        "id": "lis",
        "name": "Longest increasing subsequence (patience sorting)",
        "tier": 3,
        "signals": [
            "longest chain where each item must be bigger than the last (in order)",
            "nesting in two dimensions (envelopes, boxes, dolls): sort one, LIS on the other",
        ],
        "template": '''from bisect import bisect_left


def lis_length(nums):
    tails = []                   # tails[k]: smallest tail of an increasing run of length k + 1
    for x in nums:
        i = bisect_left(tails, x)
        if i == len(tails):
            tails.append(x)      # extends the longest run
        else:
            tails[i] = x         # a better (smaller) tail for length i + 1
    return len(tails)


def max_nesting(boxes):
    """Sort width ascending, height DESCENDING on ties, then LIS on heights."""
    boxes = sorted(boxes, key=lambda b: (b[0], -b[1]))
    return lis_length([h for _, h in boxes])
''',
        "check": '''
assert lis_length([10, 9, 2, 5, 3, 7, 101, 18]) == 4 and lis_length([7, 7, 7]) == 1
assert max_nesting([[5, 4], [6, 4], [6, 7], [2, 3]]) == 3
''',
        "complexity": "O(n log n).",
        "gotcha": "`bisect_left` for strictly increasing, `bisect_right` for non-decreasing. `tails` is not the subsequence itself.",
        "anchor": "longest-increasing-subsequence",
        "transfer": ["g-nesting-boxes"],
        "solves": ["300 Longest Increasing Subsequence", "354 Russian Doll Envelopes", "673 Number of LIS",
                   "646 Maximum Length of Pair Chain", "1964 Longest Valid Obstacle Course"],
    },
]

PATTERN_BY_ID = {p["id"]: p for p in PATTERNS}

# "Which pattern is this?" Each: problem in a sentence, the answer, acceptable alternatives.
SPOT = [
    ("Return the indices of two numbers in an unsorted array that add up to a target.", "hashmap", []),
    ("Group a list of words so that anagrams end up together.", "hashmap", []),
    ("Find the length of the longest run of consecutive integers in an unsorted array, in O(n).", "hashmap", []),
    ("Longest substring that contains at most two distinct characters.", "window", []),
    ("Smallest substring of s that contains every character of t.", "window", []),
    ("Longest run of 1s in a binary array if you may flip at most k zeros.", "window", []),
    ("Shortest contiguous subarray of positive numbers whose sum is at least target.", "window", ["prefix-sum", "binary-search"]),
    ("In a sorted array, find two numbers that add up to a target using O(1) extra space.", "two-pointers", ["binary-search"]),
    ("Pick two vertical lines that hold the most water between them.", "two-pointers", []),
    ("Find all unique triples that sum to zero.", "two-pointers", []),
    ("Is a string a palindrome if you ignore non-alphanumeric characters?", "two-pointers", []),
    ("is_bad(version) is false and then true from some version on. Find the first bad version.", "binary-search", []),
    ("Minimum eating speed so that all banana piles are finished within h hours.", "binary-search", []),
    ("Find the minimum of a sorted array that was rotated at an unknown pivot.", "binary-search", []),
    ("Split an array into k contiguous parts minimising the largest part's sum.", "binary-search", ["dp-2d"]),
    ("Count the islands of 1s in a 2-D grid.", "grid", ["union-find", "graph-dfs"]),
    ("Every minute, rotten oranges rot their fresh neighbours. How long until all are rotten?", "grid", ["graph-bfs"]),
    ("Which cells can drain water to both the Pacific (top/left) and Atlantic (bottom/right) edges?", "grid", []),
    ("Given exchange rates for some currency pairs, convert an amount between two currencies.", "graph-dfs", ["graph-bfs"]),
    ("Given equations like a / b = 2.0 and b / c = 3.0, answer queries like a / c.", "graph-dfs", ["graph-bfs", "union-find"]),
    ("Config values can reference other keys; report whether any key refers back to itself.", "graph-dfs", ["topo"]),
    ("Fewest one-letter changes to turn one word into another, each step a dictionary word.", "graph-bfs", []),
    ("Fewest turns of a 4-wheel combination lock to reach a target, avoiding dead-end combinations.", "graph-bfs", []),
    ("Given course prerequisites, can you finish every course?", "topo", ["graph-dfs"]),
    ("Given a list of words sorted in an alien alphabet, recover the alphabet's letter order.", "topo", []),
    ("Edges arrive one at a time. After each, how many connected components are there?", "union-find", []),
    ("Merge user accounts that share at least one email address.", "union-find", ["graph-dfs"]),
    ("Given n nodes and an edge list, is the graph a valid tree?", "union-find", ["graph-bfs", "graph-dfs"]),
    ("Return the diameter (longest path between any two nodes) of a binary tree.", "tree-dfs", []),
    ("Find the lowest common ancestor of two nodes in a binary tree.", "tree-dfs", []),
    ("Is a binary tree a valid binary search tree?", "tree-dfs", []),
    ("Return the value of the rightmost node at every depth of a binary tree.", "graph-bfs", ["tree-dfs"]),
    ("Return the k points closest to the origin.", "heap", []),
    ("Merge k sorted linked lists into one sorted list.", "heap", ["linked-list"]),
    ("Report the median of a stream of numbers after each new number.", "heap", []),
    ("Minimum number of meeting rooms so that no meetings overlap.", "intervals", ["heap"]),
    ("Insert a new interval into a sorted list of non-overlapping intervals, merging as needed.", "intervals", []),
    ("Can a person attend every meeting in a list?", "intervals", []),
    ("Process lines like '3,bob,withdraw,500' in time order and print each balance, rejecting overdrafts.", "parse-simulate", ["design"]),
    ("Read a CSV of transactions and print each merchant's total fees, formatted to two decimals.", "parse-simulate", ["hashmap"]),
    ("Count contiguous subarrays (numbers may be negative) whose sum is exactly k.", "prefix-sum", []),
    ("Return an array where each element is the product of all the others, without division.", "prefix-sum", []),
    ("Longest contiguous subarray with an equal number of 0s and 1s.", "prefix-sum", []),
    ("For each day, how many days until a warmer temperature?", "stack", []),
    ("Largest rectangle that fits under a histogram.", "stack", []),
    ("Decode a string like 3[a2[c]] into accaccacc.", "stack", []),
    ("Remove the fewest intervals so that the rest don't overlap.", "greedy", ["intervals"]),
    ("Each boat holds at most two people under a weight limit. Fewest boats for everyone?", "greedy", ["two-pointers"]),
    ("Each value is the longest jump from that index. Can you reach the last index?", "greedy", ["dp-1d"]),
    ("Generate every valid combination of n pairs of parentheses.", "backtracking", []),
    ("Return all permutations of a list of distinct numbers.", "backtracking", []),
    ("Place n queens on an n × n board so none attack each other: list every arrangement.", "backtracking", []),
    ("Maximum money from robbing houses in a row without robbing two adjacent ones.", "dp-1d", []),
    ("Can a string be split into a sequence of dictionary words?", "dp-1d", ["backtracking"]),
    ("Fewest coins that add up to an amount.", "dp-1d", ["graph-bfs"]),
    ("Number of ways to decode a digit string where 1 = A ... 26 = Z.", "dp-1d", []),
    ("Minimum insertions, deletions and replacements to turn one word into another.", "dp-2d", []),
    ("Can an array be split into two groups with equal sums?", "dp-2d", []),
    ("Number of paths from the top-left to the bottom-right of a grid moving only right or down.", "dp-2d", []),
    ("get and put in O(1), evicting the least recently used key when full.", "design", []),
    ("Insert, delete and get a uniformly random element, all in O(1) on average.", "design", []),
    ("Signals travel along weighted edges from node k. When has every node received it?", "dijkstra", []),
    ("Path from top-left to bottom-right of a height grid minimising the largest step up or down.", "dijkstra", ["binary-search", "union-find"]),
    ("Reverse a singly linked list in place.", "linked-list", []),
    ("Does a linked list contain a cycle? Use O(1) extra memory.", "linked-list", []),
    ("As each character is typed, suggest up to three products starting with what's typed so far.", "trie", ["binary-search"]),
    ("Maximum number of envelopes you can nest, each strictly larger in both dimensions.", "lis", []),
    ("Length of the longest strictly increasing subsequence, in O(n log n).", "lis", []),
]
SPOT = [{"prompt": p, "answer": a, "also": also} for p, a, also in SPOT]

# Why each template works (the mental model to rebuild it from) and the steps to apply it.
INTUITION = {
    "hashmap": {
        "intuition": "A nested loop asks \"have I already seen something that fits this one?\" by scanning everything before it. A dict remembers what you've seen, keyed by exactly what you'll look for later, so that question costs O(1). The skill is choosing the key: the partner (`target - x`), a normalised form (the sorted letters of a word), or the item itself when you're counting.",
        "recipe": ["Write the nested-loop brute force and name what the inner loop searches for.",
                   "Make that the dict key; decide what the value holds (an index, a count, a list).",
                   "One pass: look up first, then insert the current item.",
                   "Say it: O(n) time, O(n) space."],
    },
    "window": {
        "intuition": "Checking every substring is O(n²). But if adding `items[right]` makes the window invalid, every longer window starting at the same `left` is invalid too, so `left` can move on and never come back. Both ends only move forward, so each index enters and leaves once. This needs a rule that shrinking can't break: counts, distinct values, sums of non-negative numbers.",
        "recipe": ["Write the rule that makes a window invalid as one condition.",
                   "Pick the state that answers it in O(1): a Counter, a running sum.",
                   "Grow with `right`; shrink with `left` while invalid; record when valid.",
                   "Longest: record after shrinking. Shortest: record inside the shrink loop."],
    },
    "two-pointers": {
        "intuition": "On sorted data, the sum at `(left, right)` tells you which pointer is useless. If the sum is too small, `left` can't be in any answer: it's already paired with the largest value left. Each move discards a whole row or column of the n × n table of pairs, so one pass covers them all.",
        "recipe": ["Sort, if order doesn't matter (or the input is already sorted).",
                   "Start at both ends and compare with the target.",
                   "Move the pointer whose remaining pairs are all impossible, and say why.",
                   "Triples: fix one item, run the pair scan on the rest, skip duplicates."],
    },
    "binary-search": {
        "intuition": "Binary search needs a yes/no question whose answers run no, no, ..., yes, yes. Each check halves the range where the switch can be. \"Search the answer\" works because feasibility is monotonic: if capacity 15 ships everything in time, so does 16. You never need a formula for the answer, only a fast way to check a guess.",
        "recipe": ["Write `ok(x)` and check that it goes from false to true exactly once.",
                   "`lo` = the smallest possible answer, `hi` = a value that surely works.",
                   "Loop: `hi = mid` if `ok(mid)`, else `lo = mid + 1`.",
                   "Cost: log(range) checks × the cost of one check."],
    },
    "graph-dfs": {
        "intuition": "Many \"relationship\" problems are graphs once you write each pair as an edge: currency A converts to B, a role inherits from another, two people worked together. Build an adjacency list, then explore from a node with a stack and a `seen` set. The `seen` set is what stops cycles looping forever. Anything you collect along the way (a product of rates, a depth) travels with the node on the stack.",
        "recipe": ["Turn the input into edges. Directed or not? Is there a reverse edge (rate `1 / r`)?",
                   "Build `defaultdict(list)` from the edges.",
                   "Stack + `seen`; push `(node, value_so_far)` when you need a value along the path.",
                   "Groups: start a new search from every unseen node and count the starts. Cycles: a node met again while still on the current path."],
    },
    "grid": {
        "intuition": "A grid is a graph in disguise: each cell is a node, and its up, down, left and right neighbours are its edges. One flood fill from an unvisited cell marks everything reachable from it, which is one region. The `seen` set means each cell is processed once, so the whole grid costs O(rows × cols).",
        "recipe": ["Node = `(r, c)`; neighbours = the 4 directions that stay in bounds and match the rule.",
                   "Loop over every cell; start a flood from each unvisited cell that qualifies.",
                   "Mark cells when you queue them.",
                   "Spreading from many cells at once (rotting, nearest exit)? Queue all of them first, then BFS."],
    },
    "graph-bfs": {
        "intuition": "BFS explores in rings: everything 1 step away, then everything 2 steps away, and so on. So the first time you reach a node, you reached it in the fewest steps; no later path can be shorter. That holds only when every step costs the same. The graph doesn't need to exist up front: neighbours can be generated (change one letter, turn one wheel).",
        "recipe": ["Define a state and the moves from it. That's `neighbours`.",
                   "Queue the start at distance 0; record a state's distance the first time you see it.",
                   "Pop; stop at the goal; queue unseen neighbours at distance + 1.",
                   "Level by level: handle `len(queue)` items per round."],
    },
    "topo": {
        "intuition": "A task can run once all its prerequisites are done. Count each task's unmet prerequisites (its in-degree); everything at zero is ready now. Finishing a task lowers its dependants' counts and may make them ready. If tasks are left over at the end, they're waiting on each other: there's a cycle.",
        "recipe": ["Edges go before → after. Check the direction against an example.",
                   "Build the adjacency lists and in-degree counts.",
                   "Queue the zero in-degree nodes; pop one, add it to the order, lower its dependants' counts.",
                   "Order shorter than n means a cycle. Need the smallest ready item each time? Use a heap instead of the deque."],
    },
    "union-find": {
        "intuition": "Each group is a tree with a representative at its root. Two items are connected exactly when they have the same root. Merging two groups is one pointer change: hang one root under the other. Attaching the smaller tree and path halving keep the trees flat, so each operation is close to O(1).",
        "recipe": ["Number the items 0..n-1 (or use a dict for `parent`).",
                   "`union` each connection as it arrives; `False` means already connected (a cycle edge).",
                   "Number of groups = n minus the successful unions.",
                   "Deletions? Process offline in reverse, so they become additions."],
    },
    "tree-dfs": {
        "intuition": "Recursion on a tree is trust: assume the call already returns the right answer for each child, and only decide how to combine those answers at this node. Information flows two ways: constraints go down as arguments (bounds, the path so far), and results come up as return values (height, found or not).",
        "recipe": ["Say in words what the function returns for one subtree.",
                   "Base case: the answer for `None`.",
                   "Combine the children's answers at the node; pass constraints down as arguments.",
                   "An answer that isn't the return value (diameter, best path)? Keep it in a `nonlocal`."],
    },
    "heap": {
        "intuition": "A heap gives you the smallest item in O(log n) without keeping everything sorted. For the k largest, keep a min-heap of size k: its smallest item is the bar a new item has to beat. For merging and simulations, the heap holds the next candidate from each source, so you always process whatever comes next overall.",
        "recipe": ["What do you need repeatedly: the smallest, or the k best?",
                   "Top k: a min-heap capped at size k.",
                   "Next event: push `(time, tiebreak, item)`; pop, process, push what it causes.",
                   "Max-heap: push negatives. Add a tie-breaker when items can't be compared."],
    },
    "intervals": {
        "intuition": "Once intervals are sorted by start, each one can only overlap the interval merged just before it, so one pass is enough. To count how many overlap at once, turn each interval into two events, +1 at its start and -1 at its end; the running total is how many are open at that moment.",
        "recipe": ["Sort by start (merge, insert) or turn intervals into events (count overlaps).",
                   "Decide whether touching ends overlap.",
                   "Sweep once: compare with the last merged interval, or keep the running count.",
                   "Keep the most intervals, or remove the fewest? Sort by end instead (greedy)."],
    },
    "parse-simulate": {
        "intuition": "Practical rounds reward structure more than cleverness. Keep three steps apart: parse the text into typed records, apply the rules to state in the right order, then format the output. When the next part adds a rule, only one small function changes. Most lost points are details: integer cents, tie order, bad rows and the exact output format.",
        "recipe": ["Read the whole spec and every example; write down each rule and tie-break.",
                   "Parse into dataclasses or tuples; convert types once, at the edge.",
                   "State in dicts; one handler per event type; process in the required order (`sorted` is stable).",
                   "Format exactly as specified, and run the given example before anything else."],
    },
    "prefix-sum": {
        "intuition": "The sum of any range is the difference of two running totals: sum(i..j) = prefix[j] − prefix[i]. So \"a subarray ending here sums to k\" becomes \"some earlier prefix equals prefix − k\", which a counter of earlier prefixes answers in O(1). It works with negative numbers, where a sliding window breaks.",
        "recipe": ["Write the range sum as a difference of prefixes.",
                   "Rewrite the condition as \"an earlier prefix equals something about the current prefix\".",
                   "Counter of prefixes starting at `{0: 1}`; read before you add the current prefix.",
                   "Many range queries on a fixed array? Build the prefix list once."],
    },
    "stack": {
        "intuition": "A stack holds the items still waiting for an answer, newest on top. In a monotonic stack, a new item answers every waiting item it beats, because it's the first larger value they've met; the items it doesn't beat keep waiting. Each item is pushed and popped once, so the whole scan is O(n).",
        "recipe": ["What is each item waiting for (its closing bracket, the next larger value)?",
                   "Push indices; while the current item answers the top, pop and record.",
                   "Nesting (brackets, `3[a2[c]]`)? Push the current state when you go a level in; pop it on the way out.",
                   "Whatever is left on the stack at the end never got an answer."],
    },
    "backtracking": {
        "intuition": "Picture a tree of decisions: each level chooses the next item. Backtracking walks that tree depth first, building one candidate in `path`, and undoes the last choice on the way back so the same `path` can be reused. Pruning, abandoning a branch as soon as it can't work, is where the speed comes from.",
        "recipe": ["What is one choice, and when is a candidate complete?",
                   "Choose → recurse → un-choose; record `path[:]` when complete.",
                   "Avoid duplicates with a `start` index (combinations) or a `used` list (permutations).",
                   "Prune: stop a branch the moment it can't succeed."],
    },
    "greedy": {
        "intuition": "A greedy algorithm takes the choice that looks best right now and never revisits it. That is correct only when some best answer always includes that choice. For example, keeping the interval that ends first leaves the most room for everything after it. When you can't argue that, look for a small counterexample; if one exists, the problem needs DP.",
        "recipe": ["Find the order to process items in: by end time, by size, by deadline.",
                   "State the local rule and why it never makes the final answer worse.",
                   "Try a 3- or 4-item counterexample before coding.",
                   "Code it as a sort plus one pass: O(n log n)."],
    },
    "dp-1d": {
        "intuition": "DP is recursion that stops repeating itself. If the answer at position i depends only on answers at earlier positions, compute each of those once, in order, and reuse it. Everything hinges on the state, a sentence like \"best[a] = fewest coins that make a\". Once that's written down, the transition is usually \"try every possible last step\".",
        "recipe": ["Write the state in words: `dp[i]` = ...",
                   "What could the last step have been? That's the transition.",
                   "Base cases, then fill in an order where everything you read is already computed.",
                   "Stuck? Write the recursive brute force, add `@cache`, then turn it into a loop."],
    },
    "dp-2d": {
        "intuition": "With two inputs (two strings, items and a capacity, a grid) the state needs two indices: `dp[i][j]` is the answer for the first i of one and the first j of the other. Each cell is built from neighbours one step smaller: drop a character, skip an item, arrive from above or from the left.",
        "recipe": ["State: `dp[i][j]` = the answer for `a[:i]` and `b[:j]` (or items so far and capacity j).",
                   "Transition from `dp[i-1][j]`, `dp[i][j-1]` and `dp[i-1][j-1]`.",
                   "Row 0 and column 0 are the base cases.",
                   "Each row reads only the previous one: keep two rows. 0/1 knapsack: one row, capacity downwards."],
    },
    "design": {
        "intuition": "Each operation needs its own fast path, so you pair structures that are each fast at one thing: a dict finds by key, a list gives positions and random picks, an OrderedDict or deque keeps order. Every update must keep them in sync; the bug is almost always one structure changed without the other.",
        "recipe": ["List the operations and the cost each one must have.",
                   "For each operation, name the structure that does it in O(1).",
                   "Combine them, and write down what each operation changes in each structure.",
                   "Walk through a short sequence of calls by hand before coding."],
    },
    "dijkstra": {
        "intuition": "Dijkstra is BFS with weights. The heap always yields the closest node not yet settled. Since weights aren't negative, nothing found later can reach it more cheaply, so its distance is final. Entries pushed before a cheaper path was found are stale, and you skip them when they're popped.",
        "recipe": ["Identify the nodes, the weighted edges and the source.",
                   "`dist = {source: 0}` and a heap of `(distance, node)`.",
                   "Pop; skip stale entries; relax each edge and push when it improves.",
                   "Extra limits (stops, fuel) go into the state: `(cost, node, stops)`."],
    },
    "linked-list": {
        "intuition": "A linked list is only `next` pointers, so every operation is re-pointing them in the right order. Save `next` before you overwrite it, or the rest of the list is lost. A dummy head gives the first node a predecessor like every other node. Fast and slow pointers find the middle or a cycle because one gains a step on the other each move.",
        "recipe": ["Draw three nodes and their arrows before coding.",
                   "Save → re-point → advance, in that order.",
                   "Use a dummy head whenever the head can change.",
                   "Test the empty list, one node and two nodes."],
    },
    "trie": {
        "intuition": "A trie shares prefixes: each level is one letter, and every word starting with \"ap\" sits under the same path. Looking up a prefix costs its length, not the number of words, and everything below a node is exactly the set of words with that prefix.",
        "recipe": ["Nested dicts; `\"$\"` marks the end of a word.",
                   "Insert: walk and create. Search: walk, then check the end marker.",
                   "Prefix query: walk to the node, then collect the words below it.",
                   "Many words on a board? Walk the trie alongside the DFS, and stop when the letter isn't a child."],
    },
    "lis": {
        "intuition": "For each length, keep the smallest last value an increasing run of that length can have. A smaller last value is never worse: anything that extends a bigger one also extends it. These values stay sorted, so each new number finds its place by binary search: it either extends the longest run or lowers one of the values.",
        "recipe": ["\"Longest chain, in order, each bigger than the last\" means LIS.",
                   "Two dimensions: sort by the first ascending (ties: second descending), then LIS on the second.",
                   "`bisect_left` for strictly increasing, `bisect_right` for non-decreasing.",
                   "Need the sequence itself? Keep parent indices, or use the O(n²) DP."],
    },
}
for _p in PATTERNS:
    _p.update(INTUITION[_p["id"]])
