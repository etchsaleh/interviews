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
}
