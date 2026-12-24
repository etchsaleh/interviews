"""Per-part solutions for the Google L4 problems. See problems/steps/__init__.py."""

STEPS = {
    'g-snapshot-array': [
        ('''class SettingsStore:
    def __init__(self, length: int) -> None:
        if length < 0:
            raise ValueError("length must be non-negative")
        self._current = [0] * length
        self._snaps: list[list[int]] = []        # a full copy per snapshot

    def _check_index(self, index: int) -> None:
        if not 0 <= index < len(self._current):
            raise IndexError(f"index {index} out of range")

    def set(self, index: int, value: int) -> None:
        self._check_index(index)
        self._current[index] = value

    def snap(self) -> int:
        self._snaps.append(self._current.copy())   # O(length): fine for small arrays
        return len(self._snaps) - 1

    def get(self, index: int, snap_id: int) -> int:
        self._check_index(index)
        if not 0 <= snap_id < len(self._snaps):
            raise ValueError(f"snapshot {snap_id} does not exist")
        return self._snaps[snap_id][index]
''',
         'The direct version: keep the live array and copy it on every snap(). get() just indexes into the copy. Correct and simple, and it states the memory problem part 2 fixes: O(length) per snap.'),
        ('''from bisect import bisect_right


class SettingsStore:
    def __init__(self, length: int) -> None:
        if length < 0:
            raise ValueError("length must be non-negative")
        self._length = length
        self._history: dict[int, tuple[list[int], list[int]]] = {}  # index -> (snap ids, values)
        self._version = 0                    # the snapshot id the next snap() returns

    def _check_index(self, index: int) -> None:
        if not 0 <= index < self._length:
            raise IndexError(f"index {index} out of range")

    def _check_snap(self, snap_id: int) -> None:
        if not 0 <= snap_id < self._version:
            raise ValueError(f"snapshot {snap_id} does not exist")

    def set(self, index: int, value: int) -> None:
        self._check_index(index)
        ids, values = self._history.setdefault(index, ([], []))
        if ids and ids[-1] == self._version:  # several sets before one snap: keep the last
            values[-1] = value
        else:
            ids.append(self._version)
            values.append(value)

    def snap(self) -> int:
        self._version += 1
        return self._version - 1

    def get(self, index: int, snap_id: int) -> int:
        self._check_index(index)
        self._check_snap(snap_id)
        ids, values = self._history.get(index, ((), ()))
        pos = bisect_right(ids, snap_id)       # last edit made while version <= snap_id was open
        return values[pos - 1] if pos else 0
''',
         'Store changes, not states. Each slot keeps a list of (snap id, value) edits in increasing snap order, so get() is a bisect for the last edit at or before snap_id. snap() just bumps a counter. Several sets before one snap overwrite the last entry, so memory is O(sets + snaps).'),
        (None,
         "To avoid scanning all slots, remember which indices were set while each version was open (_changed[s]). Slots that differ between two snapshots must be in the union of those sets between them; compare each candidate with get() at both ends, which also drops slots that changed and came back. _changed's length now doubles as the version counter."),
    ],
    'g-timestamped-store': [
        ('''from bisect import bisect_left, bisect_right


class FlagStore:
    def __init__(self) -> None:
        self._times: dict[str, list[int]] = {}    # key -> sorted timestamps
        self._values: dict[str, list[str]] = {}   # key -> value at the same position

    def set(self, key: str, value: str, timestamp: int) -> None:
        if timestamp < 0:
            raise ValueError("timestamp must be non-negative")
        if not value:
            raise ValueError("value must be a non-empty string")
        times = self._times.setdefault(key, [])
        values = self._values.setdefault(key, [])
        pos = bisect_left(times, timestamp)       # == len(times) for in-order arrivals
        if pos < len(times) and times[pos] == timestamp:
            values[pos] = value                  # same moment: the later call wins
        else:
            times.insert(pos, timestamp)
            values.insert(pos, value)

    def get(self, key: str, timestamp: int) -> str:
        times = self._times.get(key, [])
        pos = bisect_right(times, timestamp)      # writes at or before timestamp
        return self._values[key][pos - 1] if pos else ""
''',
         'Per key, two parallel sorted lists: timestamps and values. Stragglers are rare, so bisect_left + insert is O(1) amortized for in-order writes; equal timestamps overwrite (later call wins). get() is bisect_right minus one: the last write at or before t.'),
        ('''from bisect import bisect_left, bisect_right


class FlagStore:
    """Feature-flag values per key, readable as of any point in time."""

    def __init__(self) -> None:
        self._times: dict[str, list[int]] = {}
        self._values: dict[str, list[str | None]] = {}   # None marks a delete (tombstone)

    def _write(self, key: str, value: str | None, timestamp: int) -> None:
        if timestamp < 0:
            raise ValueError("timestamp must be non-negative")
        times = self._times.setdefault(key, [])
        values = self._values.setdefault(key, [])
        pos = bisect_left(times, timestamp)       # == len(times) for in-order arrivals
        if pos < len(times) and times[pos] == timestamp:
            values[pos] = value                  # same moment: the later call wins
        else:
            times.insert(pos, timestamp)
            values.insert(pos, value)

    def set(self, key: str, value: str, timestamp: int) -> None:
        if not value:
            raise ValueError("value must be a non-empty string")
        self._write(key, value, timestamp)

    def delete(self, key: str, timestamp: int) -> None:
        self._write(key, None, timestamp)

    def get(self, key: str, timestamp: int) -> str:
        times = self._times.get(key, [])
        pos = bisect_right(times, timestamp)
        if not pos:
            return ""
        return self._values[key][pos - 1] or ""
''',
         "A delete is just a write of a tombstone (None), so set() and delete() share one _write() that does the validation and the sorted insert. get() maps a tombstone to ''. Keeping the tombstone in the history is what makes reads before the delete still work."),
        (None,
         'Two bisects give the slice of writes in [t1, t2]; drop tombstones from it. Because same-timestamp writes overwrite in place, each timestamp appears once, already the winner. O(log h + answer).'),
    ],
    'g-stream-average': [
        ('''from collections import deque


class MetricWindow:
    def __init__(self, n: int) -> None:
        if n < 1:
            raise ValueError("n must be >= 1")
        self._n = n
        self._window: deque[int] = deque()
        self._total = 0                           # running sum: O(1) per call

    def add(self, value: int) -> None:
        self._window.append(value)
        self._total += value
        if len(self._window) > self._n:
            self._total -= self._window.popleft()

    def average(self) -> float:
        if not self._window:
            raise ValueError("no values yet")
        return self._total / len(self._window)
''',
         'A deque holds the window and a running total makes average() O(1): add the new value, and when the window overflows subtract the one popped from the left.'),
        ('''import heapq
from collections import deque

Item = tuple[int, int]  # (value, arrival id): the id keeps equal values distinct


class _Bucket:
    """A multiset of items with O(log n) amortized add, min, max and lazy removal."""

    def __init__(self) -> None:
        self._mins: list[Item] = []          # min-heap
        self._maxes: list[Item] = []         # negated items: a max-heap
        self._live: dict[int, int] = {}      # id -> value of the items really in the bucket
        self.total = 0

    def __len__(self) -> int:
        return len(self._live)

    def add(self, item: Item) -> None:
        value, item_id = item
        heapq.heappush(self._mins, item)
        heapq.heappush(self._maxes, (-value, -item_id))
        self._live[item_id] = value
        self.total += value

    def discard(self, item: Item) -> None:
        del self._live[item[1]]
        self.total -= item[0]
        if len(self._mins) > 2 * len(self._live) + 32:   # mostly stale entries: rebuild
            self._mins = [(v, i) for i, v in self._live.items()]
            self._maxes = [(-v, -i) for i, v in self._live.items()]
            heapq.heapify(self._mins)
            heapq.heapify(self._maxes)

    def min(self) -> Item:
        while self._mins[0][1] not in self._live:
            heapq.heappop(self._mins)
        return self._mins[0]

    def max(self) -> Item:
        while -self._maxes[0][1] not in self._live:
            heapq.heappop(self._maxes)
        value, neg_id = self._maxes[0]
        return -value, -neg_id


class MetricWindow:
    """Average of the last n values, ignoring the drop_high largest."""

    def __init__(self, n: int, drop_high: int = 0) -> None:
        if n < 1 or not 0 <= drop_high < n:
            raise ValueError("need n >= 1 and 0 <= drop_high < n")
        self._n, self._k = n, drop_high
        self._window: deque[Item] = deque()
        self._rest, self._high = _Bucket(), _Bucket()   # _high: the k largest in the window
        self._home: dict[int, _Bucket] = {}
        self._next_id = 0

    def _put(self, bucket: _Bucket, item: Item) -> None:
        bucket.add(item)
        self._home[item[1]] = bucket

    def _move(self, source: _Bucket, target: _Bucket, item: Item) -> None:
        source.discard(item)
        self._put(target, item)

    def add(self, value: int) -> None:
        item = (value, self._next_id)
        self._next_id += 1
        self._window.append(item)
        if self._high and item > self._high.min():
            self._put(self._high, item)
        else:
            self._put(self._rest, item)
        if len(self._window) > self._n:
            oldest = self._window.popleft()
            self._home.pop(oldest[1]).discard(oldest)
        self._rebalance()

    def _rebalance(self) -> None:
        want_high = min(self._k, len(self._window))
        while len(self._high) > want_high:
            self._move(self._high, self._rest, self._high.min())
        while len(self._high) < want_high:
            self._move(self._rest, self._high, self._rest.max())

    def average(self) -> float:
        if not self._rest:
            raise ValueError("no values left after dropping")
        return self._rest.total / len(self._rest)
''',
         "Split the window into two multisets: _high holds the k largest, _rest the others, and the answer is _rest's total over its size. Each bucket needs min, max and removal of an arbitrary (expiring) item in O(log n): two heaps with lazy deletion, and an arrival id per item so duplicates stay distinct. After each add/expire, _rebalance() moves single items across the boundary until _high has exactly min(k, size) items."),
        (None,
         'Trimming the low end is the mirror image: a third bucket for the j smallest. The bucket class is unchanged; add() gains one comparison and _rebalance() fills _high first, then _low from what remains. The same O(log n) amortized bound holds.'),
    ],
    'g-range-overwrite': [
        ('''def paint(n: int, queries: list[tuple[int, int, int]]) -> list[int]:
    if n < 0:
        raise ValueError("n must be non-negative")
    for left, right, _ in queries:               # validate everything before painting
        if not 0 <= left <= right < n:
            raise ValueError(f"bad range [{left}, {right}] for length {n}")
    result = [0] * n
    for left, right, value in queries:
        for i in range(left, right + 1):
            result[i] = value
    return result
''',
         'Validate every booking first (the prompt says nothing is painted on bad input), then paint them in order, overwriting. O(n x q), which is fine for small inputs and is the reference answer for part 2.'),
        ('''def _check_range(n: int, left: int, right: int) -> None:
    if not 0 <= left <= right < n:
        raise ValueError(f"bad range [{left}, {right}] for length {n}")


def paint(n: int, queries: list[tuple[int, int, int]]) -> list[int]:
    if n < 0:
        raise ValueError("n must be non-negative")
    for left, right, _ in queries:
        _check_range(n, left, right)
    result = [0] * n
    next_free = list(range(n + 1))   # next_free[i] leads to the first unpainted index >= i

    def find(i: int) -> int:
        root = i
        while next_free[root] != root:
            root = next_free[root]
        while next_free[i] != root:          # path compression
            next_free[i], i = root, next_free[i]
        return root

    for left, right, value in reversed(queries):     # the last query wins, so paint it first
        i = find(left)
        while i <= right:
            result[i] = value
            next_free[i] = i + 1
            i = find(i + 1)
    return result
''',
         "Reverse the order: process the last booking first, so each slot is final the first time it's written and never needs writing again. To skip painted slots quickly, keep a union-find 'next unpainted index' pointer with path compression. Each slot is painted once: near O(n + q)."),
        (None,
         "Online with n up to 10^9: no array and no reverse trick. Store runs of equal values as two parallel lists (starts, values). A paint splits runs at left and right + 1 (bisect), then replaces everything between with one run. Removing runs is paid for by the paints that created them, so it's amortized cheap; color() is one bisect."),
    ],
    'g-word-ladder': [
        ('''from collections import defaultdict, deque


def min_steps(start: str, target: str, codes: list[str]) -> int:
    nodes = _graph_nodes(start, target, codes)
    if nodes is None:
        return -1
    return _distances(start, nodes).get(target, -1)


def _graph_nodes(start: str, target: str, codes: list[str]) -> set[str] | None:
    """The codes a ladder may use (plus the start), or None when no ladder can exist."""
    if len(start) != len(target):
        return None
    nodes = {code for code in codes if len(code) == len(start)}
    if start != target and target not in nodes:
        return None
    return nodes | {start}


def _patterns(word: str) -> list[str]:
    return [f"{word[:i]}*{word[i + 1:]}" for i in range(len(word))]


def _buckets(nodes: set[str]) -> dict[str, list[str]]:
    buckets = defaultdict(list)
    for word in nodes:
        for p in _patterns(word):
            buckets[p].append(word)
    return buckets


def _distances(source: str, nodes: set[str]) -> dict[str, int]:
    """BFS over wildcard buckets; each bucket is expanded once, then dropped."""
    buckets = _buckets(nodes)
    dist = {source: 0}
    queue = deque([source])
    while queue:
        word = queue.popleft()
        for p in _patterns(word):
            for nxt in buckets.pop(p, ()):
                if nxt not in dist:
                    dist[nxt] = dist[word] + 1
                    queue.append(nxt)
    return dist
''',
         "Shortest number of single-character changes is BFS over an implicit graph. Comparing every pair of codes is O(n^2 L), so bucket codes by wildcard pattern ('B*T' holds BAT and BOT): neighbours are the other codes in the word's L buckets. Popping a bucket after expanding it means each bucket is scanned once. _graph_nodes() handles the edge cases up front."),
        ('''from collections import defaultdict, deque


def min_steps(start: str, target: str, codes: list[str]) -> int:
    nodes = _graph_nodes(start, target, codes)
    if nodes is None:
        return -1
    return _distances(start, nodes).get(target, -1)


def shortest_path(start: str, target: str, codes: list[str]) -> list[str]:
    nodes = _graph_nodes(start, target, codes)
    if nodes is None:
        return []
    to_target = _distances(target, nodes)
    if start not in to_target:
        return []
    buckets = _buckets(nodes)
    path = [start]
    while path[-1] != target:
        word = path[-1]
        closer = to_target[word] - 1
        path.append(min(nxt for p in _patterns(word) for nxt in buckets[p]
                        if to_target.get(nxt) == closer))
    return path


def _graph_nodes(start: str, target: str, codes: list[str]) -> set[str] | None:
    """The codes a ladder may use (plus the start), or None when no ladder can exist."""
    if len(start) != len(target):
        return None
    nodes = {code for code in codes if len(code) == len(start)}
    if start != target and target not in nodes:
        return None
    return nodes | {start}


def _patterns(word: str) -> list[str]:
    return [f"{word[:i]}*{word[i + 1:]}" for i in range(len(word))]


def _buckets(nodes: set[str]) -> dict[str, list[str]]:
    buckets = defaultdict(list)
    for word in nodes:
        for p in _patterns(word):
            buckets[p].append(word)
    return buckets


def _distances(source: str, nodes: set[str]) -> dict[str, int]:
    """BFS over wildcard buckets; each bucket is expanded once, then dropped."""
    buckets = _buckets(nodes)
    dist = {source: 0}
    queue = deque([source])
    while queue:
        word = queue.popleft()
        for p in _patterns(word):
            for nxt in buckets.pop(p, ()):
                if nxt not in dist:
                    dist[nxt] = dist[word] + 1
                    queue.append(nxt)
    return dist
''',
         'To build the lexicographically smallest shortest path, BFS from the target instead: then from any word you know which neighbours are exactly one step closer, and greedily taking the smallest such neighbour at each step gives the smallest list. The BFS helper is reused as is, just with a different source.'),
        (None,
         'Counting paths is DP over BFS layers: ways[w] = sum of ways of neighbours one layer closer to the start. Summing neighbour by neighbour can be slow, so aggregate through the wildcard patterns: two codes one change apart share exactly one pattern, so per-pattern sums count each predecessor once.'),
    ],
    'g-org-chart': [
        ('''from collections import defaultdict, deque


def lowest_common_manager(pairs: list[tuple[str, str | None]], a: str, b: str) -> str | None:
    parent, depth = _tree(pairs)
    if a not in depth or b not in depth:
        return None
    while depth[a] > depth[b]:
        a = parent[a]
    while depth[b] > depth[a]:
        b = parent[b]
    while a != b:
        a, b = parent[a], parent[b]
    return a


def _tree(pairs: list[tuple[str, str | None]]) -> tuple[dict, dict]:
    """parent and depth of every employee, found with an iterative BFS from the root."""
    parent = dict(pairs)
    reports = defaultdict(list)
    for employee, manager in pairs:
        reports[manager].append(employee)
    depth = {}
    queue = deque((root, 0) for root in reports[None])
    while queue:
        name, d = queue.popleft()
        depth[name] = d
        queue.extend((child, d + 1) for child in reports[name])
    return parent, depth
''',
         'Build parent and depth maps with an iterative BFS from the root (a 100,000-deep chain would overflow recursion). Then the classic LCA walk: lift the deeper one to the same depth, then step both up until they meet.'),
        ('''from collections import defaultdict, deque


def lowest_common_manager(pairs: list[tuple[str, str | None]], a: str, b: str) -> str | None:
    parent, depth = _tree(pairs)
    if a not in depth or b not in depth:
        return None
    while depth[a] > depth[b]:
        a = parent[a]
    while depth[b] > depth[a]:
        b = parent[b]
    while a != b:
        a, b = parent[a], parent[b]
    return a


def reporting_distance(pairs: list[tuple[str, str | None]], a: str, b: str) -> int:
    common = lowest_common_manager(pairs, a, b)
    if common is None:
        return -1
    _, depth = _tree(pairs)
    return depth[a] + depth[b] - 2 * depth[common]


def _tree(pairs: list[tuple[str, str | None]]) -> tuple[dict, dict]:
    """parent and depth of every employee, found with an iterative BFS from the root."""
    parent = dict(pairs)
    reports = defaultdict(list)
    for employee, manager in pairs:
        reports[manager].append(employee)
    depth = {}
    queue = deque((root, 0) for root in reports[None])
    while queue:
        name, d = queue.popleft()
        depth[name] = d
        queue.extend((child, d + 1) for child in reports[name])
    return parent, depth
''',
         'Distance between two nodes in a tree is depth[a] + depth[b] - 2 x depth[lca], so this is one line on top of part 1.'),
        (None,
         'Many queries on a deep tree make the O(depth) walk too slow, so precompute binary lifting: up[k][v] is the 2^k-th ancestor, built in O(n log n). Lifting to equal depth uses the bits of the depth difference; then jump both from the largest power down while their ancestors differ. O(log n) per query, and distance reuses the same formula.'),
    ],
    'g-alien-order': [
        ('''import heapq


def letter_order(words: list[str]) -> str:
    graph = _constraints(words)
    if graph is None:
        return ""
    indegree = dict.fromkeys(graph, 0)
    for after in graph.values():
        for letter in after:
            indegree[letter] += 1
    ready = [letter for letter, d in indegree.items() if d == 0]
    heapq.heapify(ready)                          # smallest free letter first: deterministic
    order = []
    while ready:
        letter = heapq.heappop(ready)
        order.append(letter)
        for nxt in graph[letter]:
            indegree[nxt] -= 1
            if indegree[nxt] == 0:
                heapq.heappush(ready, nxt)
    return "".join(order) if len(order) == len(graph) else ""   # leftovers mean a cycle


def _constraints(words: list[str]) -> dict[str, set[str]] | None:
    """letter -> letters that must come after it, or None if the catalogue is not sorted."""
    graph = {letter: set() for word in words for letter in word}
    for first, second in zip(words, words[1:]):
        for x, y in zip(first, second):
            if x != y:
                graph[x].add(y)
                break
        else:
            if len(first) > len(second):          # a word before its own prefix
                return None
    return graph
''',
         "Each adjacent pair of names gives at most one constraint: the first differing letters. A name followed by its own proper prefix is impossible. Then topological sort with Kahn's algorithm; a heap picks the smallest available letter so the output is deterministic, and unprocessed letters mean a cycle."),
        ('''import heapq


def letter_order(words: list[str]) -> str:
    order, _ = _topological_order(words)
    return "".join(order)


def is_unique_order(words: list[str]) -> bool:
    return _topological_order(words)[1]


def _constraints(words: list[str]) -> dict[str, set[str]] | None:
    """letter -> letters that must come after it, or None if the catalogue is not sorted."""
    graph = {letter: set() for word in words for letter in word}
    for first, second in zip(words, words[1:]):
        for x, y in zip(first, second):
            if x != y:
                graph[x].add(y)
                break
        else:
            if len(first) > len(second):          # a word before its own prefix
                return None
    return graph


def _topological_order(words: list[str]) -> tuple[list[str], bool]:
    """Kahn's algorithm, smallest free letter first. ([], False) when no order exists."""
    graph = _constraints(words)
    if graph is None:
        return [], False
    indegree = dict.fromkeys(graph, 0)
    for after in graph.values():
        for letter in after:
            indegree[letter] += 1
    ready = [letter for letter, d in indegree.items() if d == 0]
    heapq.heapify(ready)
    order, unique = [], True
    while ready:
        unique = unique and len(ready) == 1
        letter = heapq.heappop(ready)
        order.append(letter)
        for nxt in graph[letter]:
            indegree[nxt] -= 1
            if indegree[nxt] == 0:
                heapq.heappush(ready, nxt)
    if len(order) < len(graph):                   # a cycle
        return [], False
    return order, unique
''',
         "The order is unique exactly when Kahn's algorithm never has a choice: the ready set has size 1 at every step. So the sort moves into _topological_order() returning (order, unique), and both public functions read from it."),
        (None,
         'A letter can come first in some ordering exactly when nothing must come before it: indegree 0 in the constraint graph, as long as the catalogue is valid at all. Reuse _topological_order() for validity, then collect the letters no edge points to.'),
    ],
    'g-islands-online': [
        ('''Cell = tuple[int, int]


class _DisjointSets:
    """Union-find over cells with path halving and union by size."""

    def __init__(self) -> None:
        self.parent: dict[Cell, Cell] = {}
        self.size: dict[Cell, int] = {}

    def add(self, cell: Cell) -> None:
        self.parent[cell] = cell
        self.size[cell] = 1

    def find(self, cell: Cell) -> Cell:
        parent = self.parent
        while parent[cell] != cell:
            parent[cell] = parent[parent[cell]]
            cell = parent[cell]
        return cell

    def union(self, a: Cell, b: Cell) -> Cell | None:
        """Merge the sets of a and b; return the new root, or None if they were already joined."""
        a, b = self.find(a), self.find(b)
        if a == b:
            return None
        if self.size[a] < self.size[b]:
            a, b = b, a
        self.parent[b] = a
        self.size[a] += self.size.pop(b)
        return a


def islands_after_each(rows: int, cols: int, positions: list[Cell]) -> list[int]:
    land = _DisjointSets()
    count, out = 0, []
    for r, c in positions:
        cell = (r, c)
        if 0 <= r < rows and 0 <= c < cols and cell not in land.parent:
            count += _add_land(land, cell)
        out.append(count)
    return out


def _neighbours(cell: Cell) -> list[Cell]:
    r, c = cell
    return [(r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)]


def _add_land(land: _DisjointSets, cell: Cell) -> int:
    """Add one land cell; return the change in the number of islands."""
    land.add(cell)
    merges = sum(1 for nb in _neighbours(cell) if nb in land.parent and land.union(cell, nb))
    return 1 - merges
''',
         "Counting islands after each addition is union-find: a new land cell is +1 island, and each successful union with a land neighbour is -1. Store parents in a dict keyed by cell, so 'is land' is a membership test. Path halving and union by size keep it near O(1) per report."),
        ('''Cell = tuple[int, int]


class _DisjointSets:
    """Union-find over cells with path halving and union by size."""

    def __init__(self) -> None:
        self.parent: dict[Cell, Cell] = {}
        self.size: dict[Cell, int] = {}

    def add(self, cell: Cell) -> None:
        self.parent[cell] = cell
        self.size[cell] = 1

    def find(self, cell: Cell) -> Cell:
        parent = self.parent
        while parent[cell] != cell:
            parent[cell] = parent[parent[cell]]
            cell = parent[cell]
        return cell

    def union(self, a: Cell, b: Cell) -> Cell | None:
        """Merge the sets of a and b; return the new root, or None if they were already joined."""
        a, b = self.find(a), self.find(b)
        if a == b:
            return None
        if self.size[a] < self.size[b]:
            a, b = b, a
        self.parent[b] = a
        self.size[a] += self.size.pop(b)
        return a


def islands_after_each(rows: int, cols: int, positions: list[Cell]) -> list[int]:
    return [count for count, _ in _grow(rows, cols, positions)]


def islands_and_largest(rows: int, cols: int, positions: list[Cell]) -> list[tuple[int, int]]:
    return list(_grow(rows, cols, positions))


def _neighbours(cell: Cell) -> list[Cell]:
    r, c = cell
    return [(r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)]


def _add_land(land: _DisjointSets, cell: Cell) -> int:
    """Add one land cell; return the change in the number of islands."""
    land.add(cell)
    merges = sum(1 for nb in _neighbours(cell) if nb in land.parent and land.union(cell, nb))
    return 1 - merges


def _grow(rows: int, cols: int, positions: list[Cell]):
    land = _DisjointSets()
    count = largest = 0
    for r, c in positions:
        cell = (r, c)
        if 0 <= r < rows and 0 <= c < cols and cell not in land.parent:
            count += _add_land(land, cell)
            largest = max(largest, land.size[land.find(cell)])
        yield count, largest
''',
         "Union by size already tracks each set's size, and islands only grow, so the largest island is a running max of the new cell's set size. The loop moves into a _grow() generator that both public functions consume."),
        (None,
         "Union-find can't split, but a sink only affects one island. Delete that island's entries, flood-fill what's left of it from each remaining cell to find the pieces, and re-add each piece as its own set. Adds stay near O(1); a sink is O(size of its island), which is small on the tests' maps."),
    ],
    'g-query-segmentation': [
        ('''def _vocabulary(words: list[str]) -> tuple[set[str], list[int]]:
    vocab = {word for word in words if word}
    return vocab, sorted({len(word) for word in vocab})


def can_segment(query: str, words: list[str]) -> bool:
    vocab, lengths = _vocabulary(words)
    n = len(query)
    ok = [False] * (n + 1)          # ok[i]: query[i:] splits into dictionary words
    ok[n] = True
    for i in range(n - 1, -1, -1):
        ok[i] = any(ok[i + size] and query[i:i + size] in vocab for size in lengths if i + size <= n)
    return ok[0]
''',
         'DP over suffixes: ok[i] is whether query[i:] splits into words. Only try piece lengths that exist in the vocabulary (at most 20 distinct), so each position costs O(20) set lookups. A set makes duplicates and lookups free; drop the empty word.'),
        ('''def _vocabulary(words: list[str]) -> tuple[set[str], list[int]]:
    vocab = {word for word in words if word}
    return vocab, sorted({len(word) for word in vocab})


def can_segment(query: str, words: list[str]) -> bool:
    vocab, lengths = _vocabulary(words)
    n = len(query)
    ok = [False] * (n + 1)          # ok[i]: query[i:] splits into dictionary words
    ok[n] = True
    for i in range(n - 1, -1, -1):
        ok[i] = any(ok[i + size] and query[i:i + size] in vocab for size in lengths if i + size <= n)
    return ok[0]


def fewest_words(query: str, words: list[str]) -> list[str] | None:
    vocab, lengths = _vocabulary(words)
    n = len(query)
    best = [None] * (n + 1)         # best[i]: (words needed for query[i:], first word)
    best[n] = (0, "")
    for i in range(n - 1, -1, -1):
        best[i] = min(((best[i + size][0] + 1, query[i:i + size]) for size in lengths
                       if i + size <= n and best[i + size] is not None and query[i:i + size] in vocab),
                      default=None)
    if best[0] is None:
        return None
    split, i = [], 0
    while i < n:
        word = best[i][1]
        split.append(word)
        i += len(word)
    return split
''',
         "Same DP shape, but each suffix stores (words needed, first word) and min() over the candidates picks fewest words, then the smallest first word. Because it's a suffix DP, choosing the smallest first word at each step yields the lexicographically smallest list. Rebuild the split by following first words from position 0."),
        (None,
         "Counting is the same recurrence with + instead of 'or': ways[i] is the sum of ways[i + size] over vocabulary pieces starting at i, taken modulo 10^9 + 7. Distinct cut positions are what's counted, so using a set for the vocabulary is exactly right."),
    ],
    'g-ski-routes': [
        ('''STEPS = ((-1, 0), (1, 0), (0, -1), (0, 1))


def _lower_neighbours(grid: list[list[int]], r: int, c: int):
    height = grid[r][c]
    for dr, dc in STEPS:
        nr, nc = r + dr, c + dc
        if 0 <= nr < len(grid) and 0 <= nc < len(grid[nr]) and grid[nr][nc] < height:
            yield nr, nc


def _runs(grid: list[list[int]]) -> dict:
    """Length of the longest run starting at each cell.

    Cells are processed lowest first, so every lower neighbour is already done: no recursion.
    """
    run = {}
    for _, r, c in sorted((h, r, c) for r, row in enumerate(grid) for c, h in enumerate(row)):
        run[r, c] = 1 + max((run[cell] for cell in _lower_neighbours(grid, r, c)), default=0)
    return run


def longest_run(grid: list[list[int]]) -> int:
    run = _runs(grid)
    return max(run.values(), default=0)
''',
         'Longest strictly decreasing path in a grid is DP on a DAG (edges go downhill, so no cycles). Process cells from lowest to highest: every lower neighbour is already solved, so run[cell] = 1 + the best lower neighbour, with no recursion depth to worry about on a 300 x 300 grid.'),
        ('''STEPS = ((-1, 0), (1, 0), (0, -1), (0, 1))


def _lower_neighbours(grid: list[list[int]], r: int, c: int):
    height = grid[r][c]
    for dr, dc in STEPS:
        nr, nc = r + dr, c + dc
        if 0 <= nr < len(grid) and 0 <= nc < len(grid[nr]) and grid[nr][nc] < height:
            yield nr, nc


def _runs(grid: list[list[int]]) -> dict:
    """Length of the longest run starting at each cell.

    Cells are processed lowest first, so every lower neighbour is already done: no recursion.
    """
    run = {}
    for _, r, c in sorted((h, r, c) for r, row in enumerate(grid) for c, h in enumerate(row)):
        run[r, c] = 1 + max((run[cell] for cell in _lower_neighbours(grid, r, c)), default=0)
    return run


def longest_run(grid: list[list[int]]) -> int:
    run = _runs(grid)
    return max(run.values(), default=0)


def best_run(grid: list[list[int]]) -> list[list[int]]:
    run = _runs(grid)
    if not run:
        return []
    cell = min(run, key=lambda p: (-run[p], p))
    path = [cell]
    while run[cell] > 1:
        cell = min(n for n in _lower_neighbours(grid, *cell) if run[n] == run[cell] - 1)
        path.append(cell)
    return [list(p) for p in path]
''',
         'With run[] known, a longest run can be rebuilt greedily: start at the smallest cell with the maximum length, then step to the smallest lower neighbour whose run is exactly one shorter. Each greedy choice keeps the path optimal and lexicographically smallest.'),
        (None,
         'Count alongside the length: ways[cell] sums ways over the lower neighbours that achieve the best length (1 for a cell with none). The answer sums ways over all cells whose run is the overall longest. _runs() returns both, so parts 1 and 2 just ignore the counts.'),
    ],
    'g-split-workload': [
        ('''from bisect import bisect_right
from itertools import accumulate, repeat


def _validate(jobs: list[int]) -> list[int]:
    if any(d < 0 for d in jobs):
        raise ValueError("durations must be non-negative")
    return [0, *accumulate(jobs)]


def _fits(prefix: list[int], capacities) -> bool:
    """Fill machines in order, each with as many whole jobs as its capacity allows."""
    done = 0
    for capacity in capacities:
        done = bisect_right(prefix, prefix[done] + capacity) - 1
        if done == len(prefix) - 1:
            return True
    return done == len(prefix) - 1


def _search(lo: int, hi: int, feasible) -> int:
    """Smallest value in [lo, hi] for which feasible() holds; hi must be feasible."""
    while lo < hi:
        mid = (lo + hi) // 2
        if feasible(mid):
            hi = mid
        else:
            lo = mid + 1
    return lo


def min_busiest(jobs: list[int], k: int) -> int:
    if k < 1:
        raise ValueError("need at least one machine")
    prefix = _validate(jobs)
    return _search(max(jobs, default=0), prefix[-1], lambda cap: _fits(prefix, repeat(cap, k)))
''',
         'Binary search on the answer: for a cap, a greedy fill (each machine takes as many jobs as fit) tells you whether k machines suffice, and feasibility is monotone in the cap. Prefix sums plus bisect make each greedy fill O(k log n). Bounds: the largest job to the total.'),
        ('''from bisect import bisect_right
from itertools import accumulate, repeat


def _validate(jobs: list[int]) -> list[int]:
    if any(d < 0 for d in jobs):
        raise ValueError("durations must be non-negative")
    return [0, *accumulate(jobs)]


def _fits(prefix: list[int], capacities) -> bool:
    """Fill machines in order, each with as many whole jobs as its capacity allows."""
    done = 0
    for capacity in capacities:
        done = bisect_right(prefix, prefix[done] + capacity) - 1
        if done == len(prefix) - 1:
            return True
    return done == len(prefix) - 1


def _search(lo: int, hi: int, feasible) -> int:
    """Smallest value in [lo, hi] for which feasible() holds; hi must be feasible."""
    while lo < hi:
        mid = (lo + hi) // 2
        if feasible(mid):
            hi = mid
        else:
            lo = mid + 1
    return lo


def min_busiest(jobs: list[int], k: int) -> int:
    if k < 1:
        raise ValueError("need at least one machine")
    prefix = _validate(jobs)
    return _search(max(jobs, default=0), prefix[-1], lambda cap: _fits(prefix, repeat(cap, k)))


def split_plan(jobs: list[int], k: int) -> list[int]:
    cap = min_busiest(jobs, k)
    sizes, load = [], cap + 1
    for d in jobs:
        if load + d > cap:
            sizes.append(0)
            load = 0
        sizes[-1] += 1
        load += d
    return sizes
''',
         'Knowing the optimal cap, the required split is exactly the greedy fill: start a new group only when the next job would exceed the cap. That gives the earliest groups as full as possible and never needs more than k groups.'),
        (None,
         "Different speeds just change each machine's capacity: with a time budget of h hours, machine i can take h x speeds[i] units. _fits() already takes a list of capacities, so the same binary search works with a different capacity generator."),
    ],
    'g-meeting-rooms': [
        ('''import heapq


def _validate(meetings: list[list[int]]) -> None:
    if any(start >= end for start, end in meetings):
        raise ValueError("every meeting needs start < end")


def min_rooms(meetings: list[list[int]]) -> int:
    _validate(meetings)
    ends = []                                   # end times of meetings holding a room
    for start, end in sorted(meetings):
        if ends and ends[0] <= start:
            heapq.heapreplace(ends, end)
        else:
            heapq.heappush(ends, end)
    return len(ends)
''',
         'Sort by start and keep a min-heap of end times of rooms in use. If the earliest-ending room is free by this start, reuse it (heapreplace); otherwise open a new room. The heap size at the end is the peak.'),
        ('''import heapq
from operator import itemgetter


def _validate(meetings: list[list[int]]) -> None:
    if any(start >= end for start, end in meetings):
        raise ValueError("every meeting needs start < end")


def min_rooms(meetings: list[list[int]]) -> int:
    _validate(meetings)
    ends = []                                   # end times of meetings holding a room
    for start, end in sorted(meetings):
        if ends and ends[0] <= start:
            heapq.heapreplace(ends, end)
        else:
            heapq.heappush(ends, end)
    return len(ends)


def busiest_room(n: int, meetings: list[list[int]]) -> int:
    if n < 1:
        raise ValueError("need at least one room")
    _validate(meetings)
    free = list(range(n))                       # free room ids; already a valid heap
    busy = []                                   # (free_at, room id)
    hosted = [0] * n
    for start, end in sorted(meetings, key=itemgetter(0)):   # stable: ties keep input order
        while busy and busy[0][0] <= start:
            heapq.heappush(free, heapq.heappop(busy)[1])
        if free:
            room = heapq.heappop(free)
            heapq.heappush(busy, (end, room))
        else:
            free_at, room = heapq.heappop(busy)
            heapq.heappush(busy, (free_at + end - start, room))
        hosted[room] += 1
    return hosted.index(max(hosted))
''',
         'Simulate with two heaps: free room ids (smallest id first) and busy rooms by (free_at, id). Before each meeting, release rooms that freed up by its start. With no free room, take the earliest-freeing one and delay the meeting by the wait. Sort by start only (stable), so equal starts keep input order.'),
        (None,
         'Free windows are the gaps in the union of the meetings: sweep in start order with a cursor marking how far the floor is covered, report a gap whenever a meeting starts after the cursor, and clip everything to [0, horizon).'),
    ],
    'g-random-pool': [
        ('''import random


class BackendPool:
    """A list for O(1) random picks plus a dict of positions for O(1) removal."""

    def __init__(self) -> None:
        self._servers: list[str] = []
        self._pos: dict[str, int] = {}

    def add(self, server: str) -> bool:
        if server in self._pos:
            return False
        self._pos[server] = len(self._servers)
        self._servers.append(server)
        return True

    def remove(self, server: str) -> bool:
        pos = self._pos.pop(server, None)
        if pos is None:
            return False
        last = self._servers.pop()
        if last != server:                       # move the last server into the hole
            self._servers[pos] = last
            self._pos[last] = pos
        return True

    def pick(self) -> str:
        if not self._servers:
            raise IndexError("no server to pick")
        return random.choice(self._servers)
''',
         'The classic O(1) trio: a list for uniform random.choice(), a dict from server to its position, and removal by moving the last element into the hole (then popping), so the list never has gaps.'),
        ('''import random


class BackendPool:
    """Healthy backends, picked at random in proportion to their weights.

    Servers live in a dense list (removal swaps the last one into the hole), a dict maps each
    server to its position, and a Fenwick tree over the weights finds the server that owns a
    random unit of weight in O(log n).
    """

    def __init__(self) -> None:
        self._servers: list[str] = []
        self._weights: list[int] = []
        self._pos: dict[str, int] = {}
        self._tree: list[int] = [0]  # 1-based Fenwick tree over _weights
        self._total = 0

    # ----------------------------------------------------------- Fenwick tree
    def _prefix(self, n: int) -> int:
        """Sum of the first n weights."""
        total = 0
        while n:
            total += self._tree[n]
            n &= n - 1
        return total

    def _update(self, index: int, delta: int) -> None:
        i = index + 1
        while i < len(self._tree):
            self._tree[i] += delta
            i += i & -i

    def _find(self, r: int) -> int:
        """Index of the server owning unit r of weight (0 <= r < total)."""
        n, i, step = len(self._tree) - 1, 0, 1 << (len(self._tree) - 1).bit_length()
        while step:
            nxt = i + step
            if nxt <= n and self._tree[nxt] <= r:
                i = nxt
                r -= self._tree[nxt]
            step >>= 1
        return i

    @staticmethod
    def _check_weight(weight: int) -> None:
        if not isinstance(weight, int) or isinstance(weight, bool) or weight < 1:
            raise ValueError(f"weight must be a positive integer, got {weight!r}")

    # ----------------------------------------------------------- public API
    def add(self, server: str, weight: int = 1) -> bool:
        self._check_weight(weight)
        if server in self._pos:
            return False
        self._pos[server] = len(self._servers)
        self._servers.append(server)
        self._weights.append(weight)
        i = len(self._tree)  # the new 1-based position: its node covers (i - lowbit(i), i]
        self._tree.append(weight + self._prefix(i - 1) - self._prefix(i - (i & -i)))
        self._total += weight
        return True

    def remove(self, server: str) -> bool:
        pos = self._pos.pop(server, None)
        if pos is None:
            return False
        self._total -= self._weights[pos]
        last = len(self._servers) - 1
        if pos != last:  # move the last server into the hole
            moved, weight = self._servers[last], self._weights[last]
            self._update(pos, weight - self._weights[pos])
            self._servers[pos], self._weights[pos] = moved, weight
            self._pos[moved] = pos
        self._servers.pop()
        self._weights.pop()
        self._tree.pop()  # only the last node covered the last position
        return True

    def set_weight(self, server: str, weight: int) -> bool:
        self._check_weight(weight)
        pos = self._pos.get(server)
        if pos is None:
            return False
        self._update(pos, weight - self._weights[pos])
        self._total += weight - self._weights[pos]
        self._weights[pos] = weight
        return True

    def pick(self) -> str:
        if self._total <= 0:
            raise IndexError("no server to pick")
        return self._servers[self._find(random.randrange(self._total))]
''',
         "Weighted picks need 'which server owns unit r of the total weight' with weights that change. A prefix-sum array is O(n) to update; a Fenwick tree gives O(log n) for both the update and the search (_find walks down by powers of two). The part 1 layout stays: removal still swaps the last server in, which is a weight update at that position plus popping the last tree node."),
        (None,
         'Excluding one server is a gap in the weight line: draw r from total minus its weight, and if r lands at or after its block, shift r past it. One prefix query finds where its block starts. Still one random draw and O(log n), with no retry loop.'),
    ],
    'g-message-gate': [
        ('''class MessageGate:
    def __init__(self, window: int = 10) -> None:
        if window < 1:
            raise ValueError("window must be at least 1")
        self.window = window
        self._last_print: dict[str, int] = {}     # message -> when it last printed
        self._last = None

    def should_print(self, timestamp: int, message: str) -> bool:
        if self._last is not None and timestamp < self._last:
            raise ValueError("timestamps must not decrease")
        self._last = timestamp
        printed = self._last_print.get(message)
        if printed is not None and timestamp < printed + self.window:
            return False                          # suppressed: doesn't extend the quiet period
        self._last_print[message] = timestamp
        return True
''',
         "A dict of last print time per message. Suppressed calls don't update it, so they don't extend the quiet period. Check the timestamps never go backwards."),
        ('''from collections import deque


class MessageGate:
    """Memory holds only prints from the last `window` seconds."""

    def __init__(self, window: int = 10) -> None:
        if window < 1:
            raise ValueError("window must be at least 1")
        self.window = window
        self._last_print: dict[str, int] = {}          # message -> when it last printed
        self._prints: deque[tuple[int, str]] = deque()  # every print in the window, oldest first
        self._last = None

    def _expire(self, now: int) -> None:
        while self._prints and self._prints[0][0] <= now - self.window:
            time, message = self._prints.popleft()
            if self._last_print.get(message) == time:   # not re-printed since: forget it
                del self._last_print[message]

    def should_print(self, timestamp: int, message: str) -> bool:
        if self._last is not None and timestamp < self._last:
            raise ValueError("timestamps must not decrease")
        self._last = timestamp
        self._expire(timestamp)
        if message in self._last_print:                # still inside its quiet period
            return False
        self._last_print[message] = timestamp
        self._prints.append((timestamp, message))
        return True

    def tracked(self) -> int:
        """How many messages are currently remembered."""
        return len(self._last_print)
''',
         "To forget old messages, keep a queue of prints in time order and pop from the front whatever is older than the window. Each print enters and leaves the queue once, so that's O(1) amortized. The dict entry is removed only if the expiring print is still that message's latest one."),
        (None,
         "A burst limit needs every recent print time per message, not just the last: the dict value becomes a deque of times. A message may print while it has fewer than burst times in the window. Expiry pops from the global queue and from that message's deque together, and drops the message once its deque is empty."),
    ],
    'g-nesting-boxes': [
        ('''def longest_nesting(boxes: list[list[int]]) -> int:
    for box in boxes:
        if len(box) != 2 or any(not isinstance(x, int) or x <= 0 for x in box):
            raise ValueError(f"bad box {box!r}")
    order = sorted(boxes)                         # a box can only contain boxes before it
    chain = [1] * len(order)                      # chain[i]: longest chain ending with box i
    for i, (w, d) in enumerate(order):
        for j in range(i):
            if order[j][0] < w and order[j][1] < d:
                chain[i] = max(chain[i], chain[j] + 1)
    return max(chain, default=0)
''',
         'Sort the boxes, then longest-chain DP: chain[i] is 1 + the best chain[j] over earlier boxes that fit strictly inside box i. O(n^2), which is fine for small inputs and the reference for part 2.'),
        ('''from bisect import bisect_left


def longest_nesting(boxes: list[list[int]]) -> int:
    """Length of the longest chain of boxes, each fitting strictly inside the next."""
    for box in boxes:
        if len(box) != 2 or any(not isinstance(x, int) or x <= 0 for x in box):
            raise ValueError(f"bad box {box!r}")
    # Width ascending, and for equal widths height DESCENDING, so two boxes of the same width
    # can never both be picked by the increasing-heights search below.
    order = sorted(boxes, key=lambda box: (box[0], -box[1]))
    tails: list[int] = []  # tails[k]: smallest last height of a chain of length k + 1
    for _, height in order:
        k = bisect_left(tails, height)
        if k == len(tails):
            tails.append(height)
        else:
            tails[k] = height
    return len(tails)
''',
         'After sorting by width, a chain is a strictly increasing sequence of depths, so this is longest increasing subsequence: patience sorting with bisect_left in O(n log n). The trick: sort equal widths by depth descending, so two boxes of the same width can never both appear in the increasing sequence.'),
        (None,
         'If crates can turn, a crate fits inside another exactly when its short side and long side are both strictly smaller. So normalise every crate to (short, long) and run the same algorithm.'),
    ],
    'g-two-budget-jobs': [
        ('''def _check(jobs: list, cpu: int, mem: int) -> None:
    if cpu < 0 or mem < 0 or any(x < 0 for job in jobs for x in job):
        raise ValueError("budgets and job sizes must be non-negative")


def max_jobs(jobs: list[tuple[int, int]], cpu: int, mem: int) -> int:
    """The most jobs that fit both budgets (each job at most once)."""
    _check(jobs, cpu, mem)
    best = [[0] * (mem + 1) for _ in range(cpu + 1)]   # best[c][m]: most jobs within c and m
    for need_cpu, need_mem in jobs:
        for c in range(cpu, need_cpu - 1, -1):          # downwards: each job used at most once
            for m in range(mem, need_mem - 1, -1):
                best[c][m] = max(best[c][m], best[c - need_cpu][m - need_mem] + 1)
    return best[cpu][mem]
''',
         '0/1 knapsack with two capacities: best[c][m] is the most jobs within c CPU and m memory. Iterating both budgets downwards means each job is counted at most once. 60 x 101 x 101 is about 600,000 updates.'),
        ('''def _check(jobs: list, cpu: int, mem: int) -> None:
    if cpu < 0 or mem < 0 or any(x < 0 for job in jobs for x in job):
        raise ValueError("budgets and job sizes must be non-negative")


def max_value(jobs: list[tuple[int, int, int]], cpu: int, mem: int) -> int:
    """The largest total value of jobs that fit both budgets."""
    _check(jobs, cpu, mem)
    best = [[0] * (mem + 1) for _ in range(cpu + 1)]   # best[c][m]: best value within c and m
    for need_cpu, need_mem, value in jobs:
        for c in range(cpu, need_cpu - 1, -1):          # downwards: each job used at most once
            for m in range(mem, need_mem - 1, -1):
                best[c][m] = max(best[c][m], best[c - need_cpu][m - need_mem] + value)
    return best[cpu][mem]


def max_jobs(jobs: list[tuple[int, int]], cpu: int, mem: int) -> int:
    """The most jobs that fit both budgets: every job is worth 1."""
    _check(jobs, cpu, mem)
    return max_value([(c, m, 1) for c, m in jobs], cpu, mem)
''',
         'Counting jobs is the special case where every job is worth 1, so generalise to values and have max_jobs() call max_value() with value 1. Only the + 1 changes to + value.'),
        (None,
         "To recover which jobs were chosen, the single in-place table isn't enough: keep one table per prefix of jobs (layers). Walk back from the last job: if adding job i changed the value at the current budgets, job i is in the plan; subtract its sizes and go on."),
    ],
    'g-brace-expansion': [
        ('''from itertools import product


def _groups(pattern: str) -> list[list[str]]:
    """Each literal character and each {a,b} group becomes a list of choices."""
    groups, pos = [], 0
    while pos < len(pattern):
        ch = pattern[pos]
        if ch == "{":
            end = pattern.find("}", pos)
            if end == -1:
                raise ValueError("unclosed '{'")
            body = pattern[pos + 1:end]
            if "{" in body:
                raise ValueError("nested groups are not supported yet")
            groups.append(body.split(","))       # "" is a valid (empty) alternative
            pos = end + 1
        elif ch in ",}":
            raise ValueError(f"unexpected {ch!r} at position {pos}")
        else:
            groups.append([ch])
            pos += 1
    return groups


def expand(pattern: str) -> list[str]:
    """Every distinct name the pattern describes, sorted."""
    return sorted({"".join(choice) for choice in product(*_groups(pattern))})
''',
         "Without nesting, a pattern is a sequence of choice lists: a literal is a list of one, a group is its comma-split body (an empty alternative is just ''). itertools.product gives the cartesian product; a set removes repeats and sorted() orders them. Stray '}' or ',' and unclosed groups raise."),
        ('''def _parse(pattern: str) -> list:
    """A sequence of parts: a literal character, or a list of alternatives (each a sequence)."""
    pos = 0

    def sequence() -> list:
        nonlocal pos
        parts = []
        while pos < len(pattern) and pattern[pos] not in ",}":
            if pattern[pos] == "{":
                pos += 1
                options = [sequence()]
                while pos < len(pattern) and pattern[pos] == ",":
                    pos += 1
                    options.append(sequence())
                if pos >= len(pattern) or pattern[pos] != "}":
                    raise ValueError("unclosed '{'")
                pos += 1
                parts.append(options)
            else:
                parts.append(pattern[pos])
                pos += 1
        return parts

    tree = sequence()
    if pos != len(pattern):
        raise ValueError(f"unexpected {pattern[pos]!r} at position {pos}")
    return tree


def _strings(parts: list) -> list[str]:
    results = [""]
    for part in parts:
        if isinstance(part, str):
            results = [r + part for r in results]
        else:
            options = [s for option in part for s in _strings(option)]
            results = [r + s for r in results for s in options]
    return results


def expand(pattern: str) -> list[str]:
    """Every distinct name the pattern describes, sorted."""
    return sorted(set(_strings(_parse(pattern))))
''',
         "Nesting needs a real parser. A recursive-descent sequence() reads literals until ',' or '}', and on '{' reads alternatives, each itself a sequence, until the matching '}'. That builds a tree, and _strings() expands it recursively: a literal appends to every result, a group appends each expansion of each alternative. A comma naturally belongs to the innermost open group."),
        (None,
         "Counting walks the same tree without building strings: a sequence's count is the product of its groups' counts, and a group's count is the sum over its alternatives. That's linear in the pattern, and Python ints handle 2^100. The parser is reused as is."),
    ],
    'g-friend-groups': [
        ('''class _Groups:
    """Union-find with path compression and union by size; `count` is the number of groups."""

    def __init__(self, n: int) -> None:
        self.parent = list(range(n))
        self.size = [1] * n
        self.count = n

    def find(self, x: int) -> int:
        root = x
        while self.parent[root] != root:
            root = self.parent[root]
        while self.parent[x] != root:  # path compression, iteratively (no recursion limit)
            self.parent[x], x = root, self.parent[x]
        return root

    def union(self, a: int, b: int) -> bool:
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        if self.size[ra] < self.size[rb]:
            ra, rb = rb, ra
        self.parent[rb] = ra
        self.size[ra] += self.size[rb]
        self.count -= 1
        return True


def _check(n: int, people) -> None:
    if n < 2:
        raise ValueError("need at least two people")
    for person in people:
        if not 0 <= person < n:
            raise ValueError(f"unknown person {person}")


def earliest_all_friends(n: int, logs: list[tuple[int, int, int]]) -> int:
    """The first timestamp at which everyone is in one friend group, or -1."""
    _check(n, (p for _, a, b in logs for p in (a, b)))
    groups = _Groups(n)
    for timestamp, a, b in sorted(logs, key=lambda log: log[0]):
        if groups.union(a, b) and groups.count == 1:
            return timestamp
    return -1
''',
         'Sort the logs by time and union people with union-find, tracking the number of groups. The first union that brings the count to 1 gives the answer. Path compression is iterative to avoid recursion limits.'),
        ('''class _Groups:
    """Union-find with path compression and union by size; `count` is the number of groups."""

    def __init__(self, n: int) -> None:
        self.parent = list(range(n))
        self.size = [1] * n
        self.count = n

    def find(self, x: int) -> int:
        root = x
        while self.parent[root] != root:
            root = self.parent[root]
        while self.parent[x] != root:  # path compression, iteratively (no recursion limit)
            self.parent[x], x = root, self.parent[x]
        return root

    def union(self, a: int, b: int) -> bool:
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        if self.size[ra] < self.size[rb]:
            ra, rb = rb, ra
        self.parent[rb] = ra
        self.size[ra] += self.size[rb]
        self.count -= 1
        return True


def _check(n: int, people) -> None:
    if n < 2:
        raise ValueError("need at least two people")
    for person in people:
        if not 0 <= person < n:
            raise ValueError(f"unknown person {person}")


def earliest_all_friends(n: int, logs: list[tuple[int, int, int]]) -> int:
    """The first timestamp at which everyone is in one friend group, or -1."""
    _check(n, (p for _, a, b in logs for p in (a, b)))
    groups = _Groups(n)
    for timestamp, a, b in sorted(logs, key=lambda log: log[0]):
        if groups.union(a, b) and groups.count == 1:
            return timestamp
    return -1


def connected_by(n: int, logs: list[tuple[int, int, int]],
                 queries: list[tuple[int, int, int]]) -> list[bool]:
    """For each (a, b, t): were a and b in the same group once every log with time <= t applied?"""
    _check(n, [p for _, a, b in logs for p in (a, b)] + [p for a, b, _ in queries for p in (a, b)])
    logs = sorted(logs, key=lambda log: log[0])
    order = sorted(range(len(queries)), key=lambda i: queries[i][2])
    groups = _Groups(n)
    answers = [False] * len(queries)
    applied = 0
    for i in order:
        a, b, t = queries[i]
        while applied < len(logs) and logs[applied][0] <= t:
            groups.union(logs[applied][1], logs[applied][2])
            applied += 1
        answers[i] = groups.find(a) == groups.find(b)
    return answers
''',
         "Offline queries: sort the queries by time and sweep through the sorted logs once, applying every log up to each query's time before answering it with two finds. Store answers by original index to return them in the order asked. O((logs + queries) log)."),
        (None,
         "Union-find can't remove edges, but it can add them. So play time backwards: start from the friendships that survive every unfriend, then re-add the unfriended pairs in reverse order, recording the group count before each re-add. Reversing that list gives the count after each unfriend."),
    ],
    'g-course-plan': [
        ('''from collections import deque


def _graph(n: int, prereqs: list[tuple[int, int]]) -> tuple[list[list[int]], list[int]]:
    """Adjacency lists (course -> courses that need it) and in-degrees."""
    if n < 0:
        raise ValueError("n must be non-negative")
    after = [[] for _ in range(n)]
    indegree = [0] * n
    for before, later in prereqs:
        if not (0 <= before < n and 0 <= later < n):
            raise ValueError(f"unknown course in {(before, later)}")
        after[before].append(later)
        indegree[later] += 1
    return after, indegree


def course_order(n: int, prereqs: list[tuple[int, int]]) -> list[int]:
    """Kahn's algorithm: repeatedly take a course with no unfinished prerequisites."""
    after, indegree = _graph(n, prereqs)
    queue = deque(c for c in range(n) if indegree[c] == 0)
    order = []
    while queue:
        course = queue.popleft()
        order.append(course)
        for later in after[course]:
            indegree[later] -= 1
            if indegree[later] == 0:
                queue.append(later)
    return order if len(order) == n else []      # leftovers sit on a cycle
''',
         "Topological sort with Kahn's algorithm: in-degrees, a queue of courses with none left, and decrement the courses that depend on each one taken. If not every course was taken, the rest are stuck on a cycle."),
        ('''def _graph(n: int, prereqs: list[tuple[int, int]]) -> tuple[list[list[int]], list[int]]:
    """Adjacency lists (course -> courses that need it) and in-degrees."""
    if n < 0:
        raise ValueError("n must be non-negative")
    after = [[] for _ in range(n)]
    indegree = [0] * n
    for before, later in prereqs:
        if not (0 <= before < n and 0 <= later < n):
            raise ValueError(f"unknown course in {(before, later)}")
        after[before].append(later)
        indegree[later] += 1
    return after, indegree


def _levels(after: list[list[int]], indegree: list[int]):
    """Kahn's algorithm one term at a time: yields each term's list of courses."""
    term = [c for c, d in enumerate(indegree) if d == 0]
    while term:
        yield term
        nxt = []
        for course in term:
            for later in after[course]:
                indegree[later] -= 1
                if indegree[later] == 0:
                    nxt.append(later)
        term = nxt


def course_order(n: int, prereqs: list[tuple[int, int]]) -> list[int]:
    """Some order taking every course after its prerequisites, or [] if impossible."""
    order = [c for term in _levels(*_graph(n, prereqs)) for c in term]
    return order if len(order) == n else []


def min_terms(n: int, prereqs: list[tuple[int, int]]) -> int:
    """Fewest terms to finish everything (unlimited courses per term), or -1."""
    terms = taken = 0
    for term in _levels(*_graph(n, prereqs)):
        terms += 1
        taken += len(term)
    return terms if taken == n else -1
''',
         "Fewest terms is the number of BFS levels in Kahn's algorithm: each term takes every course that's ready. Refactor the loop into a _levels() generator that yields one term at a time; course_order() flattens it and min_terms() counts it."),
        (None,
         "With durations it's the critical path: process in topological order and push each course's finish time to its dependants as their earliest start (max over prerequisites). The answer is the latest finish. Levels don't matter here, so this uses a plain Kahn queue again."),
    ],
    'g-healthy-stretch': [
        ('''def longest_stretch(checks: list[int]) -> int:
    """Longest run of 1s after changing at most one 0 to 1."""
    best, left, last_zero = 0, 0, -1           # window [left, i] holds at most one zero
    for i, check in enumerate(checks):
        if check not in (0, 1):
            raise ValueError("a check is 0 or 1")
        if check == 0:
            left = last_zero + 1                   # drop the previous zero from the window
            last_zero = i
        best = max(best, i - left + 1)
    return best
''',
         "Sliding window that may contain at most one zero. Remember the last zero's position; when a new zero arrives, the window must start just after the previous one. O(n), O(1) memory."),
        ('''from collections import deque


def longest_stretch(checks: list[int], k: int = 1) -> int:
    """Longest run of 1s after changing at most k zeros to 1."""
    if k < 0:
        raise ValueError("k must be non-negative")
    best, left = 0, 0
    zeros: deque[int] = deque()                    # positions of the zeros in the window
    for i, check in enumerate(checks):
        if check not in (0, 1):
            raise ValueError("a check is 0 or 1")
        if check == 0:
            zeros.append(i)
            if len(zeros) > k:                     # one zero too many: start just after the oldest
                left = zeros.popleft() + 1
        best = max(best, i - left + 1)
    return best
''',
         "Generalise 'the last zero' to 'the zeros in the window' with a deque of positions: when there are more than k, move the window start just past the oldest. O(n) time, O(k) memory."),
        (None,
         'The part 2 loop already keeps only O(k) state, so turn its loop body into a class: the deque, the window start, the position counter and the best so far. add() runs one iteration, and longest_stretch() becomes a loop feeding the tracker.'),
    ],
    'g-warehouse-robot': [
        ('''DIRECTIONS = [(-1, 0), (0, 1), (1, 0), (0, -1)]  # north, east, south, west as (row, col)


def _start(grid: list[str], commands: str) -> tuple[int, int, int]:
    if any(len(row) != len(grid[0]) for row in grid) or any(set(row) - set(".#R") for row in grid):
        raise ValueError("grid must be rectangular and use only . # R")
    if set(commands) - set("FLR"):
        raise ValueError("commands are F, L and R")
    robots = [(r, c) for r, row in enumerate(grid) for c, cell in enumerate(row) if cell == "R"]
    if len(robots) != 1:
        raise ValueError("the grid needs exactly one robot")
    return robots[0][0], robots[0][1], 0


def patrol(grid: list[str], commands: str) -> list[int]:
    """[row, col] of the robot after running `commands` once."""
    row, col, facing = _start(grid, commands)
    for command in commands:
        if command == "L":
            facing = (facing + 3) % 4
        elif command == "R":
            facing = (facing + 1) % 4
        else:
            dr, dc = DIRECTIONS[facing]
            r, c = row + dr, col + dc
            if 0 <= r < len(grid) and 0 <= c < len(grid[0]) and grid[r][c] != "#":
                row, col = r, c                   # blocked: stay put, keep facing
    return [row, col]
''',
         'Validate the grid and commands, find the robot, then simulate: a direction index into a (dr, dc) table, L and R rotate the index mod 4, F moves only onto floor inside the grid.'),
        ('''DIRECTIONS = [(-1, 0), (0, 1), (1, 0), (0, -1)]  # north, east, south, west as (row, col)


def _start(grid: list[str], commands: str, times: int) -> tuple[int, int, int]:
    if any(len(row) != len(grid[0]) for row in grid) or any(set(row) - set(".#R") for row in grid):
        raise ValueError("grid must be rectangular and use only . # R")
    if set(commands) - set("FLR"):
        raise ValueError("commands are F, L and R")
    if times < 0:
        raise ValueError("times must be non-negative")
    robots = [(r, c) for r, row in enumerate(grid) for c, cell in enumerate(row) if cell == "R"]
    if len(robots) != 1:
        raise ValueError("the grid needs exactly one robot")
    return robots[0][0], robots[0][1], 0


def _run_once(grid, commands, state):
    """Run the program once from `state` = (row, col, direction)."""
    row, col, facing = state
    for command in commands:
        if command == "L":
            facing = (facing + 3) % 4
        elif command == "R":
            facing = (facing + 1) % 4
        else:
            dr, dc = DIRECTIONS[facing]
            r, c = row + dr, col + dc
            if 0 <= r < len(grid) and 0 <= c < len(grid[0]) and grid[r][c] != "#":
                row, col = r, c
    return row, col, facing


def _simulate(grid, commands, times):
    """Final state, skipping whole cycles of repetitions."""
    state = _start(grid, commands, times)
    first_seen = {}  # state at the start of a repetition -> which repetition
    done = 0
    while done < times:
        if state in first_seen:  # from here the robot repeats a cycle of repetitions
            cycle = done - first_seen[state]
            for _ in range((times - done) % cycle):
                state = _run_once(grid, commands, state)
            break
        first_seen[state] = done
        state = _run_once(grid, commands, state)
        done += 1
    return state


def patrol(grid: list[str], commands: str, times: int = 1) -> list[int]:
    """[row, col] of the robot after running `commands` `times` times."""
    row, col, _ = _simulate(grid, commands, times)
    return [row, col]
''',
         "10^18 runs can't be simulated, but the robot's state at the start of a run (row, col, facing) has at most 60 x 60 x 4 values, so it must repeat. Record when each state was first seen; on a repeat, the remaining runs are cycle-periodic, so only (remaining % cycle) more runs are needed. One run of the program moves into _run_once()."),
        (None,
         'Coverage rides along: _run_once() records every cell it steps on in a set, seeded with the start. Once a cycle is found, the extra runs revisit cells already seen in the cycle, so the set is complete. patrol() and cells_visited() both read from _simulate().'),
    ],
    'g-lr-swaps': [
        ('''from collections import deque


def _check(start: str, end: str) -> None:
    if set(start) - set("LRX") or set(end) - set("LRX"):
        raise ValueError("strings use only L, R and X")


def can_transform(start: str, end: str) -> bool:
    """BFS over every reachable string: correct, but the state space can be huge."""
    _check(start, end)
    if len(start) != len(end):
        return False
    seen, queue = {start}, deque([start])
    while queue:
        s = queue.popleft()
        if s == end:
            return True
        for i in range(len(s) - 1):
            pair = s[i:i + 2]
            if pair in ("XL", "RX"):
                nxt = s[:i] + pair[::-1] + s[i + 2:]   # XL -> LX, RX -> XR
                if nxt not in seen:
                    seen.add(nxt)
                    queue.append(nxt)
    return False
''',
         'The working search first: BFS over strings, applying every possible XL -> LX and RX -> XR move. Correct, and fine for short strings, but the number of reachable strings grows exponentially.'),
        ('''def _check(start: str, end: str) -> None:
    if set(start) - set("LRX") or set(end) - set("LRX"):
        raise ValueError("strings use only L, R and X")


def can_transform(start: str, end: str) -> bool:
    """True if `start` becomes `end` by moves XL -> LX and RX -> XR."""
    _check(start, end)
    if len(start) != len(end):
        return False
    n, i, j = len(start), 0, 0
    while True:
        while i < n and start[i] == "X":
            i += 1
        while j < n and end[j] == "X":
            j += 1
        if i == n or j == n:
            return i == n and j == n          # both must run out of pieces together
        if start[i] != end[j]:
            return False                      # pieces never pass each other
        if start[i] == "L" and i < j:
            return False                      # an L only moves left
        if start[i] == "R" and i > j:
            return False                      # an R only moves right
        i += 1
        j += 1
''',
         "Invariants replace the search. Moves never let pieces pass each other, so the sequences of non-X letters must match. An L only moves left, so its position in start must be >= its position in end; an R the opposite. Two pointers skipping X's check this in O(n), and these conditions are also sufficient."),
        (None,
         'Every move shifts one piece by one slot, and pieces keep their order, so the number of moves is fixed: the sum of |i - j| over matching pieces. Reuse can_transform() for feasibility, then pair up the non-X positions.'),
    ],
    'g-oncall-timeline': [
        ('''from collections import Counter, defaultdict

def oncall_segments(rotations: list[tuple[str, int, int]]) -> list[list]:
    """Maximal [start, end, names] stretches where the set of people on call doesn't change."""
    changes = defaultdict(list)                  # time -> [(name, +1 or -1)]
    for name, start, end in rotations:
        if start >= end:
            raise ValueError(f"empty rotation for {name}")
        changes[start].append((name, 1))
        changes[end].append((name, -1))
    active = Counter()
    segments = []
    times = sorted(changes)
    for time, following in zip(times, times[1:]):
        for name, delta in changes[time]:
            active[name] += delta
            if active[name] == 0:
                del active[name]
        names = sorted(active)
        if not names:
            continue
        if segments and segments[-1][1] == time and segments[-1][2] == names:
            segments[-1][1] = following          # same people: extend the previous segment
        else:
            segments.append([time, following, names])
    return segments
''',
         'Sweep line over change points: at each time, apply who starts and who ends (a Counter handles overlapping rotations of the same person), then the set is constant until the next time. Skip empty stretches and merge a stretch into the previous one when the names match and they touch.'),
        ('''from collections import Counter, defaultdict

def oncall_segments(rotations: list[tuple[str, int, int]]) -> list[list]:
    """Maximal [start, end, names] stretches where the set of people on call doesn't change."""
    changes = defaultdict(list)                  # time -> [(name, +1 or -1)]
    for name, start, end in rotations:
        if start >= end:
            raise ValueError(f"empty rotation for {name}")
        changes[start].append((name, 1))
        changes[end].append((name, -1))
    active = Counter()
    segments = []
    times = sorted(changes)
    for time, following in zip(times, times[1:]):
        for name, delta in changes[time]:
            active[name] += delta
            if active[name] == 0:
                del active[name]
        names = sorted(active)
        if not names:
            continue
        if segments and segments[-1][1] == time and segments[-1][2] == names:
            segments[-1][1] = following          # same people: extend the previous segment
        else:
            segments.append([time, following, names])
    return segments


def exact_concurrency(meetings: list[list[int]], x: int) -> tuple[int, list[list[int]]]:
    """(most meetings at once, maximal ranges with exactly x meetings running)."""
    if x < 1:
        raise ValueError("x must be at least 1")
    delta = defaultdict(int)
    for start, end in meetings:
        if start >= end:
            raise ValueError("a meeting needs start < end")
        delta[start] += 1
        delta[end] -= 1                          # summed per time: ends and starts at t cancel
    running, peak, ranges = 0, 0, []
    times = sorted(delta)
    for time, following in zip(times, times[1:]):
        running += delta[time]
        peak = max(peak, running)
        if running == x:
            if ranges and ranges[-1][1] == time:
                ranges[-1][1] = following
            else:
                ranges.append([time, following])
    return peak, ranges
''',
         'Same sweep with a counter instead of names: +1 at starts and -1 at ends, summed per time so a meeting ending at t and one starting at t cancel out (no zero-width overlap). Track the peak and merge touching ranges where the count equals x.'),
        (None,
         "Daily repetition wraps around midnight, so work on one day's minutes: a difference array of 1441 entries, with a wrapping job split into [start, 1440) and [0, end - 1440). A job lasting a day or more is on all day: its own server. Each job is added once, so copies of one job never count twice."),
    ],
    'g-rental-fleet': [
        ('''import heapq


def _ordered(orders: list[tuple[str, int, int]]) -> list[tuple[int, int, int, str]]:
    for order_id, pickup, ret in orders:
        if pickup >= ret:
            raise ValueError(f"order {order_id} needs pickup < return")
    return sorted((pickup, ret, i, order_id) for i, (order_id, pickup, ret) in enumerate(orders))


def assign_cars(orders: list[tuple[str, int, int]]) -> list[list[str]]:
    """Each car's orders, using as few cars as possible."""
    cars: list[list[str]] = []
    busy: list[tuple[int, int]] = []             # (return time, car) for cars out on rental
    free: list[int] = []                         # ids of cars in the lot
    for pickup, ret, _, order_id in _ordered(orders):
        while busy and busy[0][0] <= pickup:     # returned at or before this pickup
            heapq.heappush(free, heapq.heappop(busy)[1])
        if free:
            car = heapq.heappop(free)            # the smallest free car id
        else:
            car = len(cars)
            cars.append([])
        cars[car].append(order_id)
        heapq.heappush(busy, (ret, car))
    return cars
''',
         'The min-rooms heap pattern, plus assignment: a heap of (return time, car) for cars out, and a heap of free car ids so the lowest-numbered car is reused. Before each pickup, move returned cars to the free heap. A new car is needed only when none are free, which also makes the count minimal.'),
        ('''import heapq


def _ordered(orders: list[tuple[str, int, int]]) -> list[tuple[int, int, int, str]]:
    for order_id, pickup, ret in orders:
        if pickup >= ret:
            raise ValueError(f"order {order_id} needs pickup < return")
    return sorted((pickup, ret, i, order_id) for i, (order_id, pickup, ret) in enumerate(orders))


def _allocate(orders, limit):
    """Cars (lists of order ids) and rejected ids; at most `limit` cars (None: no limit)."""
    cars: list[list[str]] = []
    busy: list[tuple[int, int]] = []             # (return time, car) for cars out on rental
    free: list[int] = []                         # ids of cars in the lot
    rejected = []
    for pickup, ret, _, order_id in _ordered(orders):
        while busy and busy[0][0] <= pickup:     # returned at or before this pickup
            heapq.heappush(free, heapq.heappop(busy)[1])
        if free:
            car = heapq.heappop(free)            # the smallest free car id
        elif limit is None or len(cars) < limit:
            car = len(cars)
            cars.append([])
        else:
            rejected.append(order_id)
            continue
        cars[car].append(order_id)
        heapq.heappush(busy, (ret, car))
    return cars, rejected


def assign_cars(orders: list[tuple[str, int, int]]) -> list[list[str]]:
    """Each car's orders, using as few cars as possible."""
    return _allocate(orders, None)[0]


def assign_with_cap(orders: list[tuple[str, int, int]], k: int) -> tuple[list[list[str]], list[str]]:
    """At most k cars: (each car's orders, ids of orders that found no car)."""
    if k < 0:
        raise ValueError("k must be non-negative")
    return _allocate(orders, k)
''',
         'A cap changes one branch: when no car is free and the fleet is at k, reject the order. Pull the loop into _allocate(orders, limit) with limit=None meaning no cap; both public functions call it.'),
        (None,
         'Waiting tasks are a different simulation: CPUs are interchangeable, so a heap of the times each CPU is next free is enough. Each task, in arrival order, takes the earliest free CPU and starts at max(arrival, free time). The last start plus run_time is the answer, since starts never decrease.'),
    ],
    'g-job-profit': [
        ('''from bisect import bisect_right


def _sorted_jobs(jobs):
    for start, end, profit in jobs:
        if start >= end or profit < 0:
            raise ValueError("each job needs start < end and profit >= 0")
    return sorted((end, start, profit, i) for i, (start, end, profit) in enumerate(jobs))


def max_profit(jobs: list[tuple[int, int, int]]) -> int:
    """Most profit from jobs that don't overlap; one may start when another ends."""
    order = _sorted_jobs(jobs)
    ends = [end for end, _, _, _ in order]
    best = [0] * (len(order) + 1)          # best[k]: most profit using the first k jobs by end
    for k, (end, start, profit, _) in enumerate(order, 1):
        fits = bisect_right(ends, start, 0, k - 1)   # jobs ending at or before this start
        best[k] = max(best[k - 1], best[fits] + profit)   # skip job k, or take it
    return best[-1]
''',
         'Weighted interval scheduling: sort by end time, then best[k] = max(skip job k, take it plus the best over jobs ending at or before its start). Ends are sorted, so bisect finds that compatible prefix in O(log n). O(n log n) overall.'),
        ('''from bisect import bisect_right


def _sorted_jobs(jobs):
    for start, end, profit in jobs:
        if start >= end or profit < 0:
            raise ValueError("each job needs start < end and profit >= 0")
    return sorted((end, start, profit, i) for i, (start, end, profit) in enumerate(jobs))


def max_profit(jobs: list[tuple[int, int, int]]) -> int:
    """Most profit from jobs that don't overlap; one may start when another ends."""
    return best_schedule(jobs)[0]


def best_schedule(jobs: list[tuple[int, int, int]]) -> tuple[int, list[int]]:
    """(best profit, indexes of one best set of jobs, sorted)."""
    order = _sorted_jobs(jobs)
    ends = [end for end, _, _, _ in order]
    best = [0] * (len(order) + 1)          # best[k]: most profit using the first k jobs by end
    for k, (end, start, profit, _) in enumerate(order, 1):
        fits = bisect_right(ends, start, 0, k - 1)   # jobs ending at or before this start
        best[k] = max(best[k - 1], best[fits] + profit)
    chosen, k = [], len(order)
    while k:                               # walk back through the choices
        end, start, profit, index = order[k - 1]
        fits = bisect_right(ends, start, 0, k - 1)
        if best[k] == best[k - 1]:
            k -= 1
        else:
            chosen.append(index)
            k = fits
    return best[-1], sorted(chosen)
''',
         "To return the jobs, keep the DP table and walk back: if best[k] equals best[k - 1], job k wasn't needed; otherwise take it and jump to its compatible prefix. max_profit() becomes a thin wrapper over best_schedule()."),
        (None,
         "A cap on the number of jobs adds a dimension: one DP row per number of jobs used, each built from the previous row with the same take-or-skip rule. Precompute every job's compatible prefix once. O(n x k) time with two rows of memory."),
    ],
    'g-unique-ranges': [
        ('''def _check_query(n, left, right):
    if not 0 <= left <= right < n:
        raise IndexError(f"bad range [{left}, {right}]")


class UniqueRanges:
    def __init__(self, values: list[int]):
        self.n = len(values)
        last = {}
        self.start = []                     # start[r]: smallest l with values[l..r] all different
        lowest = 0
        for r, value in enumerate(values):
            if value in last:
                lowest = max(lowest, last[value] + 1)
            last[value] = r
            self.start.append(lowest)

    def all_different(self, left: int, right: int) -> bool:
        """True if values[left..right] (inclusive) has no repeated value. O(1)."""
        _check_query(self.n, left, right)
        return self.start[right] <= left
''',
         "Sliding-window preprocessing: start[r] is where the longest duplicate-free window ending at r begins (the max over 'last occurrence + 1' so far). A range [l, r] is all different exactly when start[r] <= l, so each query is O(1)."),
        ('''from bisect import bisect_left


def _check_query(n, left, right):
    if not 0 <= left <= right < n:
        raise IndexError(f"bad range [{left}, {right}]")


class UniqueRanges:
    def __init__(self, values: list[int]):
        self.n = len(values)
        last = {}
        self.start = []                     # start[r]: smallest l with values[l..r] all different
        lowest = 0
        for r, value in enumerate(values):
            if value in last:
                lowest = max(lowest, last[value] + 1)
            last[value] = r
            self.start.append(lowest)
        # sparse table over the length of the longest run ending at each r
        run = [r - s + 1 for r, s in enumerate(self.start)]
        self.table = [run]
        width = 1
        while 2 * width <= self.n:
            prev = self.table[-1]
            self.table.append([max(prev[i], prev[i + width]) for i in range(self.n - 2 * width + 1)])
            width *= 2

    def all_different(self, left: int, right: int) -> bool:
        """True if values[left..right] (inclusive) has no repeated value. O(1)."""
        _check_query(self.n, left, right)
        return self.start[right] <= left

    def _range_max(self, lo, hi):
        level = (hi - lo + 1).bit_length() - 1
        row = self.table[level]
        return max(row[lo], row[hi - (1 << level) + 1])

    def longest_unique(self, left: int, right: int) -> int:
        """Length of the longest stretch inside values[left..right] with no repeated value."""
        _check_query(self.n, left, right)
        # start[] never decreases: find the first r whose run starts at or after left
        first = bisect_left(self.start, left, left, right + 1)
        best = first - left                 # runs ending before `first` are cut off at left
        if first <= right:
            best = max(best, self._range_max(first, right))
        return best
''',
         'start[] never decreases, so a bisect finds the first r in the range whose window starts at or after left. Windows ending before it are cut off at left (length r - left + 1, the best being first - left). Windows from it on lie inside the range, so take the max of their lengths with a sparse table: O(n log n) setup, O(1) range max.'),
        (None,
         'With updates, use a different reformulation: prev[i] is the last index before i with the same value, and a range is all different exactly when max(prev[left..right]) < left. A segment tree gives range max and point updates in O(log n). An update changes prev for at most three positions: the index itself and the next copies of the old and new values, found by bisect in sorted position lists.'),
    ],
    'g-template-expand': [
        ('''import re

REF = re.compile(r"%([A-Za-z0-9_]+)%")


def expand(template: str, values: dict[str, str]) -> str:
    """Replace each %NAME% with values[NAME] (values are used as they are)."""
    def lookup(match):
        name = match.group(1)
        if name not in values:
            raise KeyError(name)
        return values[name]
    return REF.sub(lookup, template)
''',
         're.sub with a function: it finds references left to right without overlaps, exactly as the prompt defines them, and the function looks each name up (KeyError if missing). Values are inserted as they are, not expanded again.'),
        ('''import re

REF = re.compile(r"%([A-Za-z0-9_]+)%")


def expand(template: str, values: dict[str, str]) -> str:
    """Replace each %NAME% with values[NAME] (values are used as they are)."""
    def lookup(match):
        name = match.group(1)
        if name not in values:
            raise KeyError(name)
        return values[name]
    return REF.sub(lookup, template)


def _resolve(root, values, done):
    """Fill done[root] with the fully expanded value of root, without recursion."""
    visiting = set()
    stack = [root]
    while stack:
        name = stack[-1]
        if name in done:
            stack.pop()
            continue
        if name not in values:
            raise KeyError(name)
        pending = [ref for ref in REF.findall(values[name]) if ref not in done]
        if not pending:
            done[name] = expand(values[name], done)
            visiting.discard(name)
            stack.pop()
            continue
        visiting.add(name)
        for ref in pending:
            if ref in visiting:
                raise ValueError(f"cycle through {ref}")
            stack.append(ref)


def expand_nested(template: str, values: dict[str, str]) -> str:
    """Like expand, but values may contain %NAME% references too."""
    done: dict[str, str] = {}
    for name in REF.findall(template):
        _resolve(name, values, done)
    return expand(template, done)
''',
         'Nested values are a dependency graph. Resolve each needed name once, bottom up, with an explicit stack instead of recursion (chains are 5,000 deep): a name is done when all its references are done, then expand() its value with the finished results. A reference back to a name still being visited is a cycle.'),
        (None,
         "The cache is the 'done' dict from part 2, kept between renders. define() checks for a cycle by searching from the new value's references for the name itself, keeps a reverse index (name -> names that use it), and invalidates the name and everything that depends on it, transitively. render() reuses _resolve() with the cache."),
    ],
    'g-url-router': [
        ('''import re

NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")


def _segments(path: str) -> list[str]:
    return [part for part in path.split("/") if part]


class _Node:
    def __init__(self):
        self.literal: dict[str, "_Node"] = {}
        self.param: "_Node | None" = None      # one child for any {placeholder}
        self.handler = None                    # set when a route ends here


class Router:
    def __init__(self):
        self.root = _Node()

    def add_route(self, pattern: str, handler: str) -> None:
        node, names = self.root, []
        for part in _segments(pattern):
            if part.startswith("{") and part.endswith("}"):
                name = part[1:-1]
                if not NAME.fullmatch(name) or name in names:
                    raise ValueError(f"bad placeholder {part}")
                names.append(name)
                node.param = node.param or _Node()   # same shape, any name: same node
                node = node.param
            elif "{" in part or "}" in part:
                raise ValueError(f"bad segment {part}")
            else:
                node = node.literal.setdefault(part, _Node())
        node.handler = handler

    def _find(self, node, parts, i):
        """Handler of the best route for parts[i:], or None. Literal first, then backtrack."""
        if i == len(parts):
            return node.handler
        part = parts[i]
        if part in node.literal:
            found = self._find(node.literal[part], parts, i + 1)
            if found is not None:
                return found
        if node.param is not None:
            return self._find(node.param, parts, i + 1)
        return None

    def get_handler(self, path: str) -> str | None:
        return self._find(self.root, _segments(path), 0)
''',
         "A trie of segments. Each node has literal children and one placeholder child (any name, so same-shape routes land on the same node and replace each other). Lookup tries the literal child first and backtracks to the placeholder if that branch can't finish the path."),
        ('''import re

NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")


def _segments(path: str) -> list[str]:
    return [part for part in path.split("/") if part]


class _Node:
    def __init__(self):
        self.literal: dict[str, "_Node"] = {}
        self.param: "_Node | None" = None
        self.handler = None                    # set when a route ends here
        self.names: list[str] = []             # placeholder names of that route, in order


class Router:
    def __init__(self):
        self.root = _Node()

    def add_route(self, pattern: str, handler: str) -> None:
        node, names = self.root, []
        for part in _segments(pattern):
            if part.startswith("{") and part.endswith("}"):
                name = part[1:-1]
                if not NAME.fullmatch(name) or name in names:
                    raise ValueError(f"bad placeholder {part}")
                names.append(name)
                node.param = node.param or _Node()
                node = node.param
            elif "{" in part or "}" in part:
                raise ValueError(f"bad segment {part}")
            else:
                node = node.literal.setdefault(part, _Node())
        node.handler, node.names = handler, names

    def _find(self, node, parts, i, captured):
        """(handler, names, captured values) of the best route, or None. Backtracks."""
        if i == len(parts):
            if node.handler is not None:
                return node.handler, node.names, captured
            return None
        part = parts[i]
        if part in node.literal:
            found = self._find(node.literal[part], parts, i + 1, captured)
            if found:
                return found
        if node.param is not None:
            found = self._find(node.param, parts, i + 1, captured + [part])
            if found:
                return found
        return None

    def get_handler(self, path: str) -> str | None:
        found = self._find(self.root, _segments(path), 0, [])
        return found[0] if found else None

    def match(self, path: str) -> tuple[str, dict[str, str]] | None:
        found = self._find(self.root, _segments(path), 0, [])
        if not found:
            return None
        handler, names, values = found
        return handler, dict(zip(names, values))
''',
         'To return parameters, each route stores its placeholder names where it ends, and the search carries the captured segment values along the placeholder branches. match() zips names with values; get_handler() keeps working on the same search.'),
        (None,
         "A catch-all is a third, lowest-priority option at a node: a handler that takes all the remaining segments (at least one). It's stored per node as (handler, names) and tried only after the literal and placeholder branches fail. '*' anywhere but at the end is rejected when adding."),
    ],
    'g-expr-flips': [
        ('''BINARY = {"AND": lambda a, b: a and b, "OR": lambda a, b: a or b, "XOR": lambda a, b: a != b}


def _children(node):
    if isinstance(node, bool):
        return ()
    op = node[0]
    if op == "NOT" and len(node) == 2:
        return (node[1],)
    if op in BINARY and len(node) == 3:
        return node[1], node[2]
    raise ValueError(f"bad node {node!r}")


def _postorder(tree):
    """Every node, children before parents, without recursion (trees can be very deep)."""
    order, stack = [], [tree]
    while stack:
        node = stack.pop()
        order.append(node)
        stack.extend(_children(node))
    return order[::-1]


def _values(tree):
    value = {}                                  # id(node) -> bool
    for node in _postorder(tree):
        if isinstance(node, bool):
            value[id(node)] = node
        elif node[0] == "NOT":
            value[id(node)] = not value[id(node[1])]
        else:
            value[id(node)] = BINARY[node[0]](value[id(node[1])], value[id(node[2])])
    return value


def evaluate(tree) -> bool:
    return _values(tree)[id(tree)]
''',
         "Trees can be 100,000 deep, so no recursion: build a post-order list with an explicit stack (children before parents), then evaluate in that order, storing each node's value by id(node). _children() validates the node shapes in one place."),
        ('''BINARY = {"AND": lambda a, b: a and b, "OR": lambda a, b: a or b, "XOR": lambda a, b: a != b}


def _children(node):
    if isinstance(node, bool):
        return ()
    op = node[0]
    if op == "NOT" and len(node) == 2:
        return (node[1],)
    if op in BINARY and len(node) == 3:
        return node[1], node[2]
    raise ValueError(f"bad node {node!r}")


def _postorder(tree):
    """Every node, children before parents, without recursion (trees can be very deep)."""
    order, stack = [], [tree]
    while stack:
        node = stack.pop()
        order.append(node)
        stack.extend(_children(node))
    return order[::-1]


def _values(tree):
    value = {}                                  # id(node) -> bool
    for node in _postorder(tree):
        if isinstance(node, bool):
            value[id(node)] = node
        elif node[0] == "NOT":
            value[id(node)] = not value[id(node[1])]
        else:
            value[id(node)] = BINARY[node[0]](value[id(node[1])], value[id(node[2])])
    return value


def evaluate(tree) -> bool:
    return _values(tree)[id(tree)]


def flip_results(tree) -> list[bool]:
    """For each leaf, left to right: the tree's value if only that leaf is flipped."""
    value = _values(tree)
    root = value[id(tree)]
    out = []
    stack = [(tree, True)]                      # (node, does a change here reach the root?)
    while stack:
        node, passes = stack.pop()
        if isinstance(node, bool):
            out.append(root != passes)          # flipped root if the change gets through
            continue
        op = node[0]
        if op == "NOT":
            stack.append((node[1], passes))
            continue
        left, right = node[1], node[2]
        if op == "AND":                         # a change passes if the other side is True
            through_left, through_right = value[id(right)], value[id(left)]
        elif op == "OR":                        # ... or False for OR
            through_left, through_right = not value[id(right)], not value[id(left)]
        else:
            through_left = through_right = True
        stack.append((right, passes and through_right))
        stack.append((left, passes and through_left))
    return out
''',
         "A leaf flip reaches the root only if every ancestor passes the change through: NOT and XOR always do, AND only if the sibling is True, OR only if the sibling is False. With all values from part 1, push a 'passes' flag down from the root in one pass; each leaf's answer is the root flipped if its flag is set. O(n)."),
        (None,
         'Fewest flips is a bottom-up DP: each node keeps (flips to make it False, flips to make it True). A leaf is (0, 1) or (1, 0); NOT swaps; AND is False if either side is False (min) and True only if both are (sum); OR is the mirror; XOR combines the matching pairs. Same post-order as part 1.'),
    ],
    'g-active-users': [
        ('''import heapq
from collections import defaultdict


def top_users(pairs: list[tuple[str, str]], k: int) -> list[str]:
    """The k users with the most distinct partners (ties: name, A to Z)."""
    if k < 0:
        raise ValueError("k must be non-negative")
    partners = defaultdict(set)
    for a, b in pairs:
        if a != b:                              # talking to yourself doesn't count
            partners[a].add(b)
            partners[b].add(a)
    return heapq.nsmallest(k, partners, key=lambda user: (-len(partners[user]), user))
''',
         'Activity is distinct partners, so a set per user, adding both directions and ignoring self-pairs. heapq.nsmallest with key (-activity, name) gives the top k in O(n log k).'),
        ('''import heapq
from collections import defaultdict


def top_users(pairs: list[tuple[str, str]], k: int) -> list[str]:
    """The k users with the most distinct partners (ties: name, A to Z)."""
    if k < 0:
        raise ValueError("k must be non-negative")
    partners = defaultdict(set)
    for a, b in pairs:
        if a != b:                              # talking to yourself doesn't count
            partners[a].add(b)
            partners[b].add(a)
    return heapq.nsmallest(k, partners, key=lambda user: (-len(partners[user]), user))


class ActivityTracker:
    def __init__(self):
        self.partners = defaultdict(set)
        self.best = None                        # first user to reach the highest count
        self.best_count = 0

    def register(self, a: str, b: str) -> None:
        if a == b or b in self.partners[a]:
            return                              # self-pair or a repeat: nothing changes
        self.partners[a].add(b)
        self.partners[b].add(a)
        for user in (a, b):
            if len(self.partners[user]) > self.best_count:
                self.best, self.best_count = user, len(self.partners[user])

    def most_active(self) -> str | None:
        return self.best
''',
         "O(1) most_active: counts only ever increase, so track the current leader and its count, and replace it only when someone goes strictly above, which is exactly 'first to reach the count wins ties'. Skip repeats before touching anything."),
        (None,
         "Arbitrary k on demand: the leader trick only covers k = 1, so reuse part 1's nsmallest over the live partner sets. O(n log k) per call, as asked."),
    ],
    'g-folder-sizes': [
        ('''def _entry(fs, name):
    if name not in fs:
        raise KeyError(name)
    entry = fs[name]
    if isinstance(entry, int) and entry < 0:
        raise ValueError(f"negative size for {name}")
    return entry


def total_size(fs: dict[str, int | list[str]], root: str) -> int:
    """Size of root: a file's own size, or everything inside a folder (a tree)."""
    total, stack = 0, [root]
    while stack:
        entry = _entry(fs, stack.pop())
        if isinstance(entry, int):
            total += entry
        else:
            stack.extend(entry)
    return total
''',
         'Iterative DFS with a stack (folders can be 100,000 deep): a file adds its size, a folder pushes its children. _entry() does the KeyError and negative-size checks in one place.'),
        ('''def _entry(fs, name):
    if name not in fs:
        raise KeyError(name)
    entry = fs[name]
    if isinstance(entry, int) and entry < 0:
        raise ValueError(f"negative size for {name}")
    return entry


def total_size(fs: dict[str, int | list[str]], root: str) -> int:
    """Size of root: a file's own size, or everything inside a folder (a tree)."""
    total, stack = 0, [root]
    while stack:
        entry = _entry(fs, stack.pop())
        if isinstance(entry, int):
            total += entry
        else:
            stack.extend(entry)
    return total


def linked_size(fs: dict[str, int | list[str]], root: str) -> int:
    """Like total_size, but entries may appear in several folders (hard links), even in
    cycles: count every reachable file once."""
    total, seen, stack = 0, {root}, [root]
    while stack:
        entry = _entry(fs, stack.pop())
        if isinstance(entry, int):
            total += entry
            continue
        for child in entry:
            if child not in seen:
                seen.add(child)
                stack.append(child)
    return total
''',
         'Hard links turn the tree into a graph with possible cycles, so add a seen set and push each entry at most once. That counts every reachable file once and terminates.'),
        (None,
         "Precompute every entry's size once: record parents and a DFS order, then add sizes from children to parents in reverse order. query() is a dict lookup. A size change walks the parent chain adding the difference, which is O(depth); a new file is added with size 0 and then grown the same way."),
    ],
    'g-bottleneck-path': [
        ('''import heapq

STEPS = ((1, 0), (-1, 0), (0, 1), (0, -1))


def _check(grid, *cells):
    for r, c in cells:
        if not (0 <= r < len(grid) and 0 <= c < len(grid[0])):
            raise IndexError(f"cell {(r, c)} is outside the grid")


def min_max_path(grid: list[list[int]], start: tuple[int, int], end: tuple[int, int]) -> int:
    """Smallest possible highest cell on a path from start to end (4 directions)."""
    _check(grid, start, end)
    rows, cols = len(grid), len(grid[0])
    best = {start: grid[start[0]][start[1]]}
    heap = [(best[start], start)]
    while heap:
        high, (r, c) = heapq.heappop(heap)
        if (r, c) == end:
            return high
        if high > best[(r, c)]:
            continue                            # a stale entry
        for dr, dc in STEPS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols:
                step = max(high, grid[nr][nc])
                if step < best.get((nr, nc), float("inf")):
                    best[(nr, nc)] = step
                    heapq.heappush(heap, (step, (nr, nc)))
    raise AssertionError("unreachable: every cell is open")
''',
         "Minimise the maximum along a path: Dijkstra where a path's cost is max(cost so far, next cell) instead of a sum. That cost never decreases along a path, which is what makes Dijkstra's greedy order valid. Stop when the end is popped."),
        ('''import heapq

STEPS = ((1, 0), (-1, 0), (0, 1), (0, -1))


def _check(grid, *cells):
    for r, c in cells:
        if not (0 <= r < len(grid) and 0 <= c < len(grid[0])):
            raise IndexError(f"cell {(r, c)} is outside the grid")


def min_max_path(grid: list[list[int]], start: tuple[int, int], end: tuple[int, int]) -> int:
    """Smallest possible highest cell on a path from start to end (4 directions)."""
    _check(grid, start, end)
    rows, cols = len(grid), len(grid[0])
    best = {start: grid[start[0]][start[1]]}
    heap = [(best[start], start)]
    while heap:
        high, (r, c) = heapq.heappop(heap)
        if (r, c) == end:
            return high
        if high > best[(r, c)]:
            continue                            # a stale entry
        for dr, dc in STEPS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols:
                step = max(high, grid[nr][nc])
                if step < best.get((nr, nc), float("inf")):
                    best[(nr, nc)] = step
                    heapq.heappush(heap, (step, (nr, nc)))
    raise AssertionError("unreachable: every cell is open")


def max_min_path(grid: list[list[int]], start: tuple[int, int], end: tuple[int, int]) -> int:
    """Largest possible lowest cell on a path; negative cells are walls; -1 if no path."""
    _check(grid, start, end)
    rows, cols = len(grid), len(grid[0])
    if grid[start[0]][start[1]] < 0 or grid[end[0]][end[1]] < 0:
        return -1
    best = {start: grid[start[0]][start[1]]}
    heap = [(-best[start], start)]
    while heap:
        negative_low, (r, c) = heapq.heappop(heap)
        low = -negative_low
        if (r, c) == end:
            return low
        if low < best[(r, c)]:
            continue
        for dr, dc in STEPS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] >= 0:
                step = min(low, grid[nr][nc])
                if step > best.get((nr, nc), -1):
                    best[(nr, nc)] = step
                    heapq.heappush(heap, (-step, (nr, nc)))
    return -1
''',
         "Maximise the minimum is the mirror image: a max-heap (negated values), min() instead of max(), and walls are simply never entered. If the end is never popped, there's no path."),
        (None,
         "Two steps: multi-source BFS from every cat computes each cell's Manhattan distance (walls are ignored for distance, so BFS over all cells gives exactly |dr| + |dc|). Then mark walls as -1 and reuse max_min_path() on the distance grid, unchanged."),
    ],
    'g-mahjong': [
        ('''from collections import Counter

def _melds_only(counts: list[int]) -> bool:
    """Can counts[1..9] (one suit) be split into triplets and runs of three?"""
    counts = counts[:]
    for value in range(1, 10):
        runs = counts[value] % 3                # 3 equal runs = 3 triplets, so use runs only for the rest
        if runs:
            if value > 7 or counts[value + 1] < runs or counts[value + 2] < runs:
                return False
            counts[value + 1] -= runs
            counts[value + 2] -= runs
    return True


def _suit_counts(tiles):
    counts = [0] * 10
    for tile in tiles:
        counts[tile] += 1
    return counts


def _validate_numbers(tiles, size):
    if len(tiles) != size or any(not isinstance(t, int) or not 1 <= t <= 9 for t in tiles):
        raise ValueError(f"need {size} tiles from 1 to 9")
    if max(Counter(tiles).values(), default=0) > 4:
        raise ValueError("at most 4 copies of a tile")


def is_winning(tiles: list[int]) -> bool:
    """14 tiles = 4 melds (three equal, or three in a row) + 1 pair."""
    _validate_numbers(tiles, 14)
    counts = _suit_counts(tiles)
    for pair in range(1, 10):
        if counts[pair] >= 2:
            counts[pair] -= 2
            if _melds_only(counts):
                return True
            counts[pair] += 2
    return False
''',
         'Try each possible pair, then check whether the remaining counts split into melds. That check is greedy from the lowest tile: counts[v] % 3 copies must start runs (three equal runs are the same tiles as three triplets), so subtract them from v + 1 and v + 2 or fail.'),
        ('''from collections import Counter

def _melds_only(counts: list[int]) -> bool:
    """Can counts[1..9] (one suit) be split into triplets and runs of three?"""
    counts = counts[:]
    for value in range(1, 10):
        runs = counts[value] % 3                # 3 equal runs = 3 triplets, so use runs only for the rest
        if runs:
            if value > 7 or counts[value + 1] < runs or counts[value + 2] < runs:
                return False
            counts[value + 1] -= runs
            counts[value + 2] -= runs
    return True


def _suit_counts(tiles):
    counts = [0] * 10
    for tile in tiles:
        counts[tile] += 1
    return counts


def _validate_numbers(tiles, size):
    if len(tiles) != size or any(not isinstance(t, int) or not 1 <= t <= 9 for t in tiles):
        raise ValueError(f"need {size} tiles from 1 to 9")
    if max(Counter(tiles).values(), default=0) > 4:
        raise ValueError("at most 4 copies of a tile")


def is_winning(tiles: list[int]) -> bool:
    """14 tiles = 4 melds (three equal, or three in a row) + 1 pair."""
    _validate_numbers(tiles, 14)
    counts = _suit_counts(tiles)
    for pair in range(1, 10):
        if counts[pair] >= 2:
            counts[pair] -= 2
            if _melds_only(counts):
                return True
            counts[pair] += 2
    return False


def winning_tiles(hand: list[int]) -> list[int]:
    """Tiles that would complete a 13-tile hand (without a fifth copy)."""
    _validate_numbers(hand, 13)
    return [tile for tile in range(1, 10) if hand.count(tile) < 4 and is_winning(hand + [tile])]
''',
         'With is_winning() available, waiting tiles are a brute force over the 9 candidates: add each one (unless you already hold 4) and test. Nine checks of a tiny hand is instant.'),
        (None,
         "Suits are independent, so run the part 1 meld check per suit on that suit's counts; honors can only form triplets, so each honor count must be a multiple of 3. Seven pairs is a separate check up front. The pair loop is the same as before, over string tiles."),
    ],
    'g-merge-orders': [
        ('''from collections import defaultdict, deque


def _graph(sequences):
    """Edges between neighbours in each sequence, and how many edges point at each item."""
    after = defaultdict(set)
    incoming = {}
    for seq in sequences:
        if len(set(seq)) != len(seq):
            raise ValueError("an item repeats inside one sequence")
        for item in seq:
            incoming.setdefault(item, 0)
        for a, b in zip(seq, seq[1:]):
            if b not in after[a]:
                after[a].add(b)
                incoming[b] += 1
    return after, incoming


def can_merge(a: list[int], b: list[int]) -> bool:
    """A merge exists exactly when the 'comes before' graph has no cycle (Kahn's algorithm)."""
    after, incoming = _graph([a, b])
    queue = deque(item for item, count in incoming.items() if count == 0)
    placed = 0
    while queue:
        item = queue.popleft()
        placed += 1
        for nxt in after[item]:
            incoming[nxt] -= 1
            if incoming[nxt] == 0:
                queue.append(nxt)
    return placed == len(incoming)              # leftovers sit on a cycle
''',
         "Each list says 'neighbour a comes before b', so build a graph from adjacent pairs (an edge is added once even if several lists repeat it). A merge exists exactly when that graph has no cycle: Kahn's algorithm places every item or gets stuck."),
        ('''import heapq
from collections import defaultdict


def _graph(sequences):
    """Edges between neighbours in each sequence, and how many edges point at each item."""
    after = defaultdict(set)
    incoming = {}
    for seq in sequences:
        if len(set(seq)) != len(seq):
            raise ValueError("an item repeats inside one sequence")
        for item in seq:
            incoming.setdefault(item, 0)
        for a, b in zip(seq, seq[1:]):
            if b not in after[a]:
                after[a].add(b)
                incoming[b] += 1
    return after, incoming


def merge_all(sequences: list[list[int]]) -> list[int] | None:
    """The smallest-first order of every item that keeps each sequence's order, or None."""
    after, incoming = _graph(sequences)
    ready = [item for item, count in incoming.items() if count == 0]
    heapq.heapify(ready)
    order = []
    while ready:
        item = heapq.heappop(ready)
        order.append(item)
        for nxt in after[item]:
            incoming[nxt] -= 1
            if incoming[nxt] == 0:
                heapq.heappush(ready, nxt)
    return order if len(order) == len(incoming) else None   # leftovers: a cycle


def can_merge(a: list[int], b: list[int]) -> bool:
    """Is there one order of all items that keeps both lists' orders?"""
    return merge_all([a, b]) is not None
''',
         "Producing the smallest merge is Kahn's algorithm with a min-heap of ready items. can_merge() now just checks that merge_all() didn't return None."),
        (None,
         "The order is unique when Kahn's algorithm never has a choice: exactly one ready item at every step (the LeetCode 444 idea). Stop as soon as two are ready, and also return None if a cycle leaves items unplaced."),
    ],
}
