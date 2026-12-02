"""Google L4 style rounds (set A): data-structure design and streams.

Each problem is one 45-minute round: a core problem, then the follow-ups an interviewer adds
(scale it, stream it, add an operation). Tests are snippets (mode "script") that store their
answer in `result`; later parts keep the earlier parts' tests.
"""
from problems.multipart import T


# ============================================================ snapshot array
SNAPSHOT_SOLUTION = '''from bisect import bisect_right


class SettingsStore:
    """A fixed-length array of integer settings with cheap, numbered snapshots."""

    def __init__(self, length: int) -> None:
        if length < 0:
            raise ValueError("length must be non-negative")
        self._length = length
        self._history: dict[int, tuple[list[int], list[int]]] = {}  # index -> (snap ids, values)
        self._changed: list[set[int]] = [set()]  # _changed[s]: indices set while version s was open

    def _check_index(self, index: int) -> None:
        if not 0 <= index < self._length:
            raise IndexError(f"index {index} out of range")

    def _check_snap(self, snap_id: int) -> None:
        if not 0 <= snap_id < len(self._changed) - 1:
            raise ValueError(f"snapshot {snap_id} does not exist")

    def set(self, index: int, value: int) -> None:
        self._check_index(index)
        version = len(self._changed) - 1
        ids, values = self._history.setdefault(index, ([], []))
        if ids and ids[-1] == version:      # several sets before one snap: keep the last
            values[-1] = value
        else:
            ids.append(version)
            values.append(value)
        self._changed[-1].add(index)

    def snap(self) -> int:
        self._changed.append(set())
        return len(self._changed) - 2

    def get(self, index: int, snap_id: int) -> int:
        self._check_index(index)
        self._check_snap(snap_id)
        ids, values = self._history.get(index, ((), ()))
        pos = bisect_right(ids, snap_id)
        return values[pos - 1] if pos else 0

    def diff(self, snap_a: int, snap_b: int) -> list[int]:
        self._check_snap(snap_a)
        self._check_snap(snap_b)
        lo, hi = sorted((snap_a, snap_b))
        candidates = set().union(*self._changed[lo + 1:hi + 1])
        return sorted(i for i in candidates if self.get(i, lo) != self.get(i, hi))
'''

SNAPSHOT = {
    "id": "g-snapshot-array",
    "title": "Versioned Settings Store",
    "difficulty": "Medium",
    "category": "Google L4",
    "tags": ["design", "binary search", "versioning", "hash map"],
    "entry": "SettingsStore",
    "mode": "script",
    "target_minutes": 45,
    "timeout": 25,
    "description": """
A device fleet is configured by a fixed-length array of integer settings (slot `i` might be
"screen brightness", slot `j` "sync interval"). Operators edit slots one at a time and, before
each rollout, freeze the current state as a numbered **snapshot** so a device can later ask
"what was slot 7 in rollout 12?".

Build `SettingsStore(length)`. Every slot starts at `0`.

- `set(index, value)` writes a slot in the current (unfrozen) state.
- `snap()` freezes the current state and returns its snapshot id: `0` for the first call,
  then `1`, `2`, ... Edits after a snap do not change that snapshot.
- `get(index, snap_id)` returns the slot's value in that snapshot.

```python
s = SettingsStore(3)
s.set(0, 5)
s.snap()       # -> 0
s.set(0, 6)
s.set(2, 1)
s.snap()       # -> 1
s.get(0, 0)    # -> 5
s.get(0, 1)    # -> 6
s.get(1, 1)    # -> 0
```

Invalid input: an index outside `0 <= index < length` raises `IndexError`; a `snap_id` that
has not been returned by `snap()` yet raises `ValueError`.
""",
    "parts": [
        {
            "title": "Get it working",
            "description": """
```python
class SettingsStore:
    def __init__(self, length: int) -> None: ...
    def set(self, index: int, value: int) -> None: ...
    def snap(self) -> int: ...
    def get(self, index: int, snap_id: int) -> int: ...
```

Any correct approach is fine for now: `length` and the number of calls are at most 1,000.
Several `set` calls to one slot between two snaps: the last one wins.
""",
        },
        {
            "title": "Memory proportional to edits",
            "description": """
The real fleet has `length` up to 100,000 slots and up to 100,000 calls of each kind, and most
rollouts touch a handful of slots. Copying the whole array on every `snap()` needs
`length x snaps` memory, which is far too much.

Change the internals so that memory is **O(number of `set` calls + number of snaps)**, `snap()`
is O(1), and `get` is O(log h) where h is the number of edits to that slot. The interface does
not change.
""",
        },
        {
            "title": "Diff two snapshots",
            "description": """
Before a rollout, the release tool shows what changed:

```python
def diff(self, snap_a: int, snap_b: int) -> list[int]: ...
```

Return the **sorted** list of indices whose values differ between the two snapshots. Order
of the arguments doesn't matter, and `diff(s, s) == []`. A slot that was edited but ended up
with the same value (5, then 7, then back to 5) is **not** a difference. Unknown snapshot ids
raise `ValueError`.

It must be fast when few slots changed: the cost may depend on the number of edits made
between the two snapshots, but **not** on `length`.

```python
s = SettingsStore(4)
s.snap()           # 0
s.set(3, 9); s.set(1, 2); s.set(1, 0)
s.snap()           # 1
s.diff(1, 0)       # -> [3]   (slot 1 went back to 0)
```
""",
        },
    ],
    "discussion": [
        "Where does memory go if one slot is edited a million times between snaps, and how did you bound it?",
        "Snapshots older than 30 days can be dropped. How would you garbage-collect history without breaking newer snapshots?",
        "A diff between snapshot 0 and the latest one touches almost every slot. When is a full scan better than the per-snapshot change sets?",
        "How would you test this by hand in the interview, and which property would you check with a randomized test against the copy-everything version?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `bisect.bisect_right(ids, x)` returns how many items of a sorted list are `<= x`; step back one
  to get the last version at or before `x`.
- `d.setdefault(key, ([], []))` creates a per-key structure on first use.
- `set().union(*list_of_sets)` merges many sets in one call (and is fine with zero sets).
- `sorted(...)` on a generator gives the final list directly.
""",
    "starter": '''class SettingsStore:
    def __init__(self, length: int) -> None:
        pass

    def set(self, index: int, value: int) -> None:
        pass

    def snap(self) -> int:
        pass

    def get(self, index: int, snap_id: int) -> int:
        pass
''',
    "solution": SNAPSHOT_SOLUTION,
    "editorial": [
        """
**Idea:** the simplest correct design copies the array at each snap: `snaps.append(current[:])`.
It is a fine first answer for 1,000 slots, and easy to test.

**Steps:** keep `current = [0] * length` and a list of frozen copies. `set` writes `current`,
`snap` appends a copy and returns its position, `get` reads `snaps[snap_id][index]`. Validate
the index (`IndexError`) and the snapshot id (`ValueError`) first.

**Complexity:** O(1) `set` and `get`, O(length) per `snap`; O(length x snaps) space.

**Pitfalls:** returning the id after appending (off by one); storing `current` itself instead
of a copy, so later edits leak into old snapshots; letting negative indices wrap around the way
Python lists do.
""",
        """
**Idea:** store history per slot, not per snapshot. Each slot keeps a list of
`(version, value)` pairs, appended in increasing version order; `snap()` just bumps a counter.

**Steps:** the open version is the number of snaps taken so far. `set` appends `(version,
value)`, or overwrites the last pair if it has the same version. `get(index, s)` binary-searches
the slot's versions with `bisect_right(versions, s)` and returns the value before that position,
or `0` if there is none.

**Complexity:** O(1) amortized `set` and `snap`, O(log h) `get`; O(sets + snaps) space.

**Pitfalls:** `bisect_left` (misses an edit made in exactly version `s`); appending a pair on
every `set` (memory grows with repeated writes); a linear scan of the history, which is
O(h) per `get`.
""",
        """
**Idea:** the values at snapshots `a < b` can only differ at slots edited in versions
`a + 1 .. b`. Record the set of slots touched in each version, union the ones in that range,
then compare each candidate with two `get` calls.

**Steps:** keep `changed[v]` as a set, add to it in `set`, append a new empty set in `snap`.
In `diff`, order the ids, take `set().union(*changed[a + 1:b + 1])`, keep the candidates whose
values differ, and return them sorted.

**Complexity:** O(c log c + c log h) for c candidate slots; independent of `length`.

**Pitfalls:** an off-by-one in the version range (version `a` is already inside snapshot `a`);
reporting slots that were changed and changed back; scanning every slot, which is O(length)
per diff.
""",
    ],
    "tests": [
        T(1, """
            s = SettingsStore(3)
            s.set(0, 5)
            first = s.snap()
            s.set(0, 6)
            s.set(2, 1)
            second = s.snap()
            result = [first, second, s.get(0, 0), s.get(0, 1), s.get(1, 1), s.get(2, 0), s.get(2, 1)]
        """, [0, 1, 5, 6, 0, 0, 1], label="example from the statement"),
        T(1, """
            s = SettingsStore(2)
            s.set(1, 4)
            s.set(1, 8)
            s.set(1, 3)
            s.snap()
            s.set(1, 100)
            result = [s.get(1, 0), s.get(0, 0)]
        """, [3, 0], label="last write before a snap wins; later writes don't leak in"),
        T(1, """
            s = SettingsStore(2)
            ids = [s.snap(), s.snap(), s.snap()]
            s.set(0, 7)
            ids.append(s.snap())
            result = ids + [s.get(0, 2), s.get(0, 3)]
        """, [0, 1, 2, 3, 0, 7], label="snaps with no edits in between"),
        T(1, """
            s = SettingsStore(1)
            s.set(0, -3)
            s.snap()
            s.set(0, 0)
            s.snap()
            result = [s.get(0, 0), s.get(0, 1)]
        """, [-3, 0], label="single slot, negative and zero values"),
        T(1, """
            s = SettingsStore(3)
            s.snap()
            errors = []
            for call in (lambda: s.set(3, 1), lambda: s.set(-1, 1), lambda: s.get(5, 0),
                         lambda: s.get(0, 1), lambda: s.get(0, -1)):
                try:
                    call()
                    errors.append(None)
                except (IndexError, ValueError) as exc:
                    errors.append(type(exc).__name__)
            result = errors
        """, ["IndexError", "IndexError", "IndexError", "ValueError", "ValueError"],
          label="bad index, unknown or negative snapshot id"),
        T(1, """
            s = SettingsStore(5)
            try:
                s.get(0, 0)
                result = "no error"
            except ValueError:
                result = "ValueError"
        """, "ValueError", label="get before any snap"),
        T(2, """
            s = SettingsStore(4)
            for v in range(1, 6):
                s.set(2, v * 10)
                s.snap()
            s.set(2, 999)
            result = [s.get(2, i) for i in range(5)] + [s.get(3, 4)]
        """, [10, 20, 30, 40, 50, 0], label="one slot edited in every version"),
        T(2, """
            s = SettingsStore(3)
            s.snap()
            s.snap()
            s.set(1, 5)
            s.snap()
            s.snap()
            s.set(1, 6)
            s.snap()
            result = [s.get(1, i) for i in range(5)]
        """, [0, 0, 5, 5, 6], label="lookups between sparse edits"),
        T(2, """
            import random
            rng = random.Random(6)
            mismatches = 0
            for _ in range(200):
                length = rng.randint(1, 6)
                s, current, copies = SettingsStore(length), [0] * length, []
                for _ in range(20):
                    if rng.random() < 0.6:
                        i, v = rng.randrange(length), rng.randint(-3, 3)
                        s.set(i, v)
                        current[i] = v
                    else:
                        mismatches += s.snap() != len(copies)
                        copies.append(current[:])
                mismatches += sum(s.get(i, sid) != snap[i] for sid, snap in enumerate(copies) for i in range(length))
            result = mismatches
        """, 0, label="randomized against copying the array on every snap"),
        T(2, """
            import tracemalloc
            tracemalloc.start()
            s = SettingsStore(1_000_000)
            for i in range(50):
                for _ in range(100):
                    s.set(i, i)
                s.snap()
            _, peak = tracemalloc.get_traced_memory()
            tracemalloc.stop()
            result = [peak < 5_000_000, s.get(49, 49), s.get(999_999, 0)]
        """, [True, 49, 0], label="1,000,000 slots, 50 snaps: under 5 MB"),
        T(2, """
            s = SettingsStore(100_000)
            for i in range(30_000):
                s.set(0, i)
                s.set(i, i + 1)
                s.snap()
            result = [sum(s.get(0, sid) for sid in range(30_000)), s.get(29_999, 29_999), s.get(29_999, 29_998),
                      s.get(5, 5), s.get(99_999, 29_999)]
        """, [449_985_001, 30_000, 0, 6, 0],
          label="100,000 slots, 30,000 snaps, 30,000 gets on one long history", time_limit_ms=2000),
        T(3, """
            s = SettingsStore(4)
            s.snap()
            s.set(3, 9)
            s.set(1, 2)
            s.set(1, 0)
            s.snap()
            result = [s.diff(1, 0), s.diff(0, 1), s.diff(1, 1)]
        """, [[3], [3], []], label="example: order-free, changed-then-reverted slot"),
        T(3, """
            s = SettingsStore(6)
            s.set(4, 1)
            s.snap()            # 0
            s.set(0, 5)
            s.snap()            # 1
            s.set(0, 0)
            s.set(5, 2)
            s.snap()            # 2
            s.set(2, 3)
            s.snap()            # 3
            result = [s.diff(0, 1), s.diff(0, 2), s.diff(1, 2), s.diff(0, 3), s.diff(3, 1)]
        """, [[0], [5], [0, 5], [2, 5], [0, 2, 5]], label="edits spread over several versions"),
        T(3, """
            s = SettingsStore(3)
            s.set(1, 7)
            s.snap()
            s.set(1, 8)
            s.set(1, 7)
            s.snap()
            s.set(2, 1)
            s.set(0, 4)
            result = [s.diff(0, 1)]
            s.snap()
            result.append(s.diff(1, 2))
        """, [[], [0, 2]], label="edits in the open version only count after a snap; sorted output"),
        T(3, """
            s = SettingsStore(2)
            s.snap()
            out = []
            for a, b in ((0, 1), (-1, 0), (2, 0)):
                try:
                    s.diff(a, b)
                    out.append(None)
                except ValueError:
                    out.append("ValueError")
            result = out
        """, ["ValueError", "ValueError", "ValueError"], label="unknown snapshot ids"),
        T(3, """
            s = SettingsStore(200_000)
            for i in range(5_000):
                s.set((i * 7919) % 200_000, i + 1)
                s.set(17, i % 3)
                s.snap()
            sizes = [len(s.diff(i, i + 1)) for i in range(4_999)]
            result = [sum(sizes), s.diff(0, 3), len(s.diff(0, 4_999))]
        """, [9_998, [7919, 15838, 23757], 5_000],
          label="200,000 slots, 5,000 diffs of adjacent snapshots", time_limit_ms=2000),
    ],
}


# ============================================================ timestamped store
FLAG_SOLUTION = '''from bisect import bisect_left, bisect_right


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

    def history(self, key: str, t1: int, t2: int) -> list[str]:
        if t1 > t2:
            raise ValueError("t1 must be <= t2")
        times = self._times.get(key, [])
        lo, hi = bisect_left(times, t1), bisect_right(times, t2)
        return [v for v in self._values.get(key, [])[lo:hi] if v is not None]
'''

FLAGS = {
    "id": "g-timestamped-store",
    "title": "Feature Flags as of a Time",
    "difficulty": "Medium",
    "category": "Google L4",
    "tags": ["design", "binary search", "hash map", "time series"],
    "entry": "FlagStore",
    "mode": "script",
    "target_minutes": 45,
    "timeout": 25,
    "description": """
A config service stores feature-flag values. Each write carries the timestamp at which it took
effect, and incident tooling asks "what was `checkout.new_flow` at 10:42:07?". Writes come from
many regional replicas, so **timestamps for a key can arrive out of order**: a write for time
50 may arrive after a write for time 80. Most arrive in order, a few are stragglers.

Build `FlagStore()`:

- `set(key, value, timestamp)` records that `key` had `value` from `timestamp` on.
- `get(key, timestamp)` returns the value of the latest write at or before `timestamp`, or
  `""` if there is none.

```python
f = FlagStore()
f.set("dark_mode", "on", 10)
f.set("dark_mode", "off", 30)
f.set("dark_mode", "beta", 20)     # a straggler
f.get("dark_mode", 25)   # -> "beta"
f.get("dark_mode", 30)   # -> "off"
f.get("dark_mode", 9)    # -> ""
f.get("other", 100)      # -> ""
```

Rules: timestamps are integers `>= 0` (a negative one raises `ValueError`); values are
non-empty strings (`""` raises `ValueError`). Two writes to the same key at the same timestamp:
the one called **later** wins. Up to 200,000 calls in total; one key can have 100,000 writes.
""",
    "parts": [
        {
            "title": "Set and get",
            "description": """
```python
class FlagStore:
    def __init__(self) -> None: ...
    def set(self, key: str, value: str, timestamp: int) -> None: ...
    def get(self, key: str, timestamp: int) -> str: ...
```

`get` must be O(log h) for a key with h writes, and `set` must stay fast when writes arrive in
order (the common case). Re-sorting the key's history on every write or scanning it on every
read is too slow at the stated sizes.
""",
        },
        {
            "title": "Deletes",
            "description": """
Flags get retired. Add:

```python
def delete(self, key: str, timestamp: int) -> None: ...
```

A delete is a **tombstone**: from `timestamp` on, `get` returns `""` until the next write after
it. Reads before the delete still see the old values, so you can't just drop the history.
A delete and a `set` at the same timestamp follow the same rule: the later call wins.
Deleting a key that was never set is allowed (it changes nothing visible). Negative timestamps
raise `ValueError`.

```python
f.set("k", "a", 5); f.delete("k", 10); f.set("k", "b", 20)
f.get("k", 7)    # -> "a"
f.get("k", 10)   # -> ""
f.get("k", 25)   # -> "b"
```
""",
        },
        {
            "title": "History in a range",
            "description": """
For an incident timeline, add:

```python
def history(self, key: str, t1: int, t2: int) -> list[str]: ...
```

Return the values written to `key` at timestamps in `[t1, t2]` (both inclusive), in timestamp
order, one per timestamp (the one that won). Tombstones are not values: skip them. An unknown
key gives `[]`; `t1 > t2` raises `ValueError`. It must cost O(log h + size of the answer range).

```python
f.set("k", "a", 5); f.set("k", "c", 15); f.set("k", "b", 10); f.delete("k", 12)
f.history("k", 5, 15)   # -> ["a", "b", "c"]
f.history("k", 6, 14)   # -> ["b"]
```
""",
        },
    ],
    "discussion": [
        "Replicas' clocks disagree by a few hundred milliseconds. What does that do to 'the later call wins', and what would you use instead of wall-clock time?",
        "Inserting a straggler in the middle of a Python list is O(h). When does that start to hurt, and what structure would you switch to?",
        "History for a hot key grows forever. How would you compact it, and which reads would you still be able to answer?",
        "The store must survive a restart. What would you write to disk on each call, and how would you rebuild the sorted per-key lists at startup?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `bisect_right(times, t)` counts the timestamps `<= t`; `bisect_left(times, t)` counts those `< t`.
- `list.insert(pos, x)` puts a straggler in place; appending is the common, O(1) case.
- `d.setdefault(key, [])` creates the per-key list on first write.
- `value or ""` maps a `None` marker to the empty string.
""",
    "starter": '''class FlagStore:
    def __init__(self) -> None:
        pass

    def set(self, key: str, value: str, timestamp: int) -> None:
        pass

    def get(self, key: str, timestamp: int) -> str:
        pass
''',
    "solution": FLAG_SOLUTION,
    "editorial": [
        """
**Idea:** per key, keep the write timestamps sorted, with the values in a parallel list. A read
is then a binary search for the last timestamp `<= t`.

**Steps:** `set` finds the position with `bisect_left`; if that timestamp already exists,
overwrite the value (the later call wins), otherwise `insert` both. In-order writes land at the
end, which is O(1). `get` uses `bisect_right(times, t)`: position 0 means nothing yet, return
`""`; otherwise return the value just before it.

**Complexity:** O(log h) `get`; O(log h) to find the spot in `set`, plus a list shift for a
straggler. O(total writes) space.

**Pitfalls:** assuming in-order arrival and just appending; `bisect_left` in `get` (misses a
write exactly at `t`); keeping two entries for one timestamp; a linear scan per read.
""",
        """
**Idea:** a delete is just another write whose value is a marker meaning "absent". Store
`None` at that timestamp and translate it to `""` on reads.

**Steps:** share one private `_write(key, value, timestamp)` between `set` and `delete` so
both follow the same ordering and same-timestamp rule. `get` finds the latest entry as before
and returns `value or ""`.

**Complexity:** unchanged: O(log h) per read and write lookup.

**Pitfalls:** removing older entries on delete, which breaks reads before the delete; deleting
the whole key; forgetting that a later `set` revives the key; letting `set("k", "", t)` through,
which would look like a delete.
""",
        """
**Idea:** the timestamps are sorted, so `[t1, t2]` is one contiguous slice: two binary searches
find its ends.

**Steps:** validate `t1 <= t2`; `lo = bisect_left(times, t1)`, `hi = bisect_right(times, t2)`;
return the slice of values with the tombstones filtered out.

**Complexity:** O(log h + r) for r entries in the range.

**Pitfalls:** mixing up the two bisects, which drops an endpoint; returning tombstones as `""`
or `None`; scanning the whole history; an unknown key raising `KeyError` instead of giving `[]`.
""",
    ],
    "tests": [
        T(1, """
            f = FlagStore()
            f.set("dark_mode", "on", 10)
            f.set("dark_mode", "off", 30)
            f.set("dark_mode", "beta", 20)
            result = [f.get("dark_mode", t) for t in (9, 10, 19, 20, 25, 30, 1000)] + [f.get("other", 100)]
        """, ["", "on", "on", "beta", "beta", "off", "off", ""], label="example, straggler, exact timestamps"),
        T(1, """
            f = FlagStore()
            f.set("a", "x", 5)
            f.set("b", "y", 5)
            f.set("a", "z", 5)
            result = [f.get("a", 5), f.get("b", 5), f.get("a", 4)]
        """, ["z", "y", ""], label="same timestamp twice: later call wins; keys are independent"),
        T(1, """
            f = FlagStore()
            for t in (50, 40, 30, 20, 10, 0):
                f.set("k", f"v{t}", t)
            result = [f.get("k", t) for t in (0, 5, 15, 35, 49, 50, 51)]
        """, ["v0", "v0", "v10", "v30", "v40", "v50", "v50"], label="fully reversed arrival, timestamp 0"),
        T(1, """
            f = FlagStore()
            result = [f.get("missing", 0), f.get("", 10)]
        """, ["", ""], label="empty store"),
        T(1, """
            f = FlagStore()
            out = []
            for call in (lambda: f.set("k", "", 1), lambda: f.set("k", "v", -1)):
                try:
                    call()
                    out.append(None)
                except ValueError:
                    out.append("ValueError")
            result = out + [f.get("k", 1)]
        """, ["ValueError", "ValueError", ""], label="empty value and negative timestamp are rejected"),
        T(1, """
            import random
            rng = random.Random(7)
            f = FlagStore()
            for key in range(10):
                times = list(range(0, 40_000, 2))
                for start in range(0, len(times), 50):        # in order, with local stragglers
                    block = times[start:start + 50]
                    rng.shuffle(block)
                    for t in block:
                        f.set(f"flag{key}", str(t), t)
            hits = 0
            for _ in range(100_000):
                key, t = rng.randrange(10), rng.randrange(-1, 40_000)
                value = f.get(f"flag{key}", t)
                hits += value == str(t - t % 2) if t >= 0 else value == ""
            result = hits
        """, 100_000, label="200,000 near-ordered writes, 100,000 reads", time_limit_ms=2000),
        T(2, """
            f = FlagStore()
            f.set("k", "a", 5)
            f.delete("k", 10)
            f.set("k", "b", 20)
            result = [f.get("k", t) for t in (4, 5, 7, 10, 19, 20, 25)]
        """, ["", "a", "a", "", "", "b", "b"], label="example: tombstone, then revived"),
        T(2, """
            f = FlagStore()
            f.set("k", "a", 10)
            f.delete("k", 10)
            f.delete("j", 3)
            f.set("j", "x", 3)
            result = [f.get("k", 10), f.get("j", 3)]
        """, ["", "x"], label="delete and set at the same timestamp: later call wins"),
        T(2, """
            f = FlagStore()
            f.set("k", "new", 30)
            f.delete("k", 20)
            f.set("k", "old", 10)
            result = [f.get("k", 15), f.get("k", 25), f.get("k", 35)]
        """, ["old", "", "new"], label="out-of-order tombstone"),
        T(2, """
            f = FlagStore()
            f.delete("ghost", 5)
            try:
                f.delete("k", -2)
                err = None
            except ValueError:
                err = "ValueError"
            result = [f.get("ghost", 5), f.get("ghost", 100), err]
        """, ["", "", "ValueError"], label="delete of a never-set key; negative timestamp"),
        T(2, """
            f = FlagStore()
            f.set("k", "a", 1)
            f.delete("k", 2)
            f.delete("k", 3)
            f.set("k", "b", 4)
            f.delete("k", 4)
            result = [f.get("k", t) for t in range(1, 6)]
        """, ["a", "", "", "", ""], label="repeated deletes; set replaced by a delete"),
        T(3, """
            f = FlagStore()
            f.set("k", "a", 5)
            f.set("k", "c", 15)
            f.set("k", "b", 10)
            f.delete("k", 12)
            result = [f.history("k", 5, 15), f.history("k", 6, 14), f.history("k", 0, 100)]
        """, [["a", "b", "c"], ["b"], ["a", "b", "c"]], label="example: inclusive range, tombstones skipped"),
        T(3, """
            f = FlagStore()
            f.set("k", "x", 7)
            f.set("k", "y", 7)
            f.set("k", "x", 8)
            result = [f.history("k", 7, 7), f.history("k", 7, 8), f.history("k", 9, 20), f.history("nope", 0, 9)]
        """, [["y"], ["y", "x"], [], []], label="one value per timestamp, repeats kept, empty ranges"),
        T(3, """
            f = FlagStore()
            for t, v in ((40, "d"), (10, "a"), (30, "c"), (20, "b")):
                f.set("k", v, t)
            f.delete("k", 20)
            f.set("k", "B", 20)
            f.delete("k", 30)
            result = [f.history("k", 10, 40), f.history("k", 0, 10), f.history("k", 40, 99)]
        """, [["a", "B", "d"], ["a"], ["d"]], label="stragglers, a tombstone overwritten by a set, endpoints"),
        T(3, """
            f = FlagStore()
            f.set("k", "a", 1)
            try:
                f.history("k", 5, 4)
                result = "no error"
            except ValueError:
                result = "ValueError"
        """, "ValueError", label="t1 > t2"),
        T(3, """
            f = FlagStore()
            for t in range(100_000):
                f.set("hot", str(t), t)
                if t % 10 == 9:
                    f.delete("hot", t)
            total = sum(len(f.history("hot", t, t + 20)) for t in range(0, 100_000, 3))
            result = [total, f.history("hot", 99_985, 99_999)[-3:], f.get("hot", 99_999)]
        """, [629_940, ["99996", "99997", "99998"], ""],
          label="100,000 writes, 33,334 narrow range queries", time_limit_ms=2000),
    ],
}


# ============================================================ stream average
STREAM_SOLUTION = '''import heapq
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
    """Average of the last n values, ignoring the drop_high largest and drop_low smallest."""

    def __init__(self, n: int, drop_high: int = 0, drop_low: int = 0) -> None:
        if n < 1 or drop_high < 0 or drop_low < 0 or drop_high + drop_low >= n:
            raise ValueError("need n >= 1 and 0 <= drop_high + drop_low < n")
        self._n, self._k, self._j = n, drop_high, drop_low
        self._window: deque[Item] = deque()
        self._low, self._mid, self._high = _Bucket(), _Bucket(), _Bucket()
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
        elif self._low and item < self._low.max():
            self._put(self._low, item)
        else:
            self._put(self._mid, item)
        if len(self._window) > self._n:
            oldest = self._window.popleft()
            self._home.pop(oldest[1]).discard(oldest)
        self._rebalance()

    def _rebalance(self) -> None:
        size = len(self._window)
        want_high = min(self._k, size)
        want_low = min(self._j, size - want_high)
        while len(self._high) > want_high:
            self._move(self._high, self._mid, self._high.min())
        while len(self._low) > want_low:
            self._move(self._low, self._mid, self._low.max())
        while len(self._high) < want_high:
            source = self._mid if self._mid else self._low
            self._move(source, self._high, source.max())
        while len(self._low) < want_low:
            self._move(self._mid, self._low, self._mid.min())

    def average(self) -> float:
        if not self._mid:
            raise ValueError("no values left after trimming")
        return self._mid.total / len(self._mid)
'''

STREAM = {
    "id": "g-stream-average",
    "title": "Latency Dashboard Moving Average",
    "difficulty": "Hard",
    "category": "Google L4",
    "tags": ["heap", "sliding window", "streaming", "design"],
    "entry": "MetricWindow",
    "mode": "script",
    "target_minutes": 45,
    "timeout": 25,
    "description": """
A latency dashboard receives one measurement (an integer, in microseconds) per request and
shows a smoothed number: the average of the **last `n` measurements**. Before `n` values have
arrived, the window is simply everything seen so far.

Build `MetricWindow(n)` with `add(value)` and `average()`.

```python
w = MetricWindow(3)
w.add(10); w.average()   # -> 10.0
w.add(20); w.average()   # -> 15.0
w.add(30); w.add(70)
w.average()              # -> 40.0   (20, 30, 70)
```

Rules: `n >= 1`, otherwise the constructor raises `ValueError`. `average()` with no values
raises `ValueError`. Values may be negative or repeated. Return a `float`.
Streams have up to 200,000 values and `n` is up to 100,000.
""",
    "parts": [
        {
            "title": "Moving average",
            "description": """
```python
class MetricWindow:
    def __init__(self, n: int) -> None: ...
    def add(self, value: int) -> None: ...
    def average(self) -> float: ...
```

Both operations must be O(1) (amortized): summing the window on every call is O(n) and too
slow for the stated sizes.
""",
        },
        {
            "title": "Ignore the k largest",
            "description": """
One slow request (a GC pause, a cold cache) wrecks the average. Product asks for an average
that **ignores the `k` largest values in the window**:

```python
def __init__(self, n: int, drop_high: int = 0) -> None: ...
```

- `0 <= drop_high < n`, otherwise `ValueError`.
- `average()` sorts the window in your head, drops its `drop_high` largest values (duplicates
  count separately: dropping 1 of `[5, 9, 9]` leaves `[5, 9]`), and averages the rest. If the
  window has `drop_high` values or fewer, nothing is left: raise `ValueError`.
- **Required bound: O(log n) amortized per `add` and `average`.** With `n = 100,000` and
  `drop_high` in the tens of thousands, sorting the window on each call, or summing a slice of a
  sorted copy, is too slow.

```python
w = MetricWindow(4, drop_high=1)
for v in (10, 500, 20, 30):
    w.add(v)
w.average()   # -> 20.0    (500 ignored)
w.add(40)     # window 500, 20, 30, 40
w.average()   # -> 30.0
```
""",
        },
        {
            "title": "Trim both ends",
            "description": """
The interviewer pushes: a broken probe that reports `0` drags the average down just as badly.
Support a **trimmed mean**:

```python
def __init__(self, n: int, drop_high: int = 0, drop_low: int = 0) -> None: ...
```

Drop the `drop_high` largest **and** the `drop_low` smallest values of the window, then average
the rest. Validation: both are `>= 0` and `drop_high + drop_low < n`, otherwise `ValueError`.
If the window has `drop_high + drop_low` values or fewer, `average()` raises `ValueError`.
Keep every operation O(log n) amortized.

```python
w = MetricWindow(5, drop_high=1, drop_low=1)
for v in (0, 100, 30, 10, 20):
    w.add(v)
w.average()   # -> 20.0    (0 and 100 ignored)
```
""",
        },
    ],
    "discussion": [
        "Why do equal values need an identity (an arrival id) once you delete specific window entries from a heap?",
        "Lazy deletion leaves stale entries in the heaps. What bounds the memory, and what would you do if it didn't?",
        "The dashboard aggregates 10,000 hosts. Can trimmed means be merged across hosts? What would you ship instead (histograms, t-digest), and what accuracy do you lose?",
        "How would you test this: which small hand-made windows hit the boundary cases, and what would you compare against in a randomized test?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `heapq` is a **min-heap only**. For a max-heap push negated keys, `(-value, -id)`, and negate
  back when you read.
- Python's heaps can't delete an arbitrary entry: mark it dead (a set or dict of live ids) and
  pop dead entries when they reach the top (lazy deletion).
- `collections.deque` gives O(1) `append` and `popleft` for the window itself.
- Keep integer sums and divide once in `average()`: the result is exact and repeatable.
""",
    "starter": '''class MetricWindow:
    def __init__(self, n: int) -> None:
        pass

    def add(self, value: int) -> None:
        pass

    def average(self) -> float:
        pass
''',
    "solution": STREAM_SOLUTION,
    "editorial": [
        """
**Idea:** keep the window in a `deque` and its sum in a running total. A new value adds to the
sum; the value that falls out of the window subtracts from it.

**Steps:** validate `n` in the constructor. `add` appends and adds to the total; if the deque
is longer than `n`, `popleft` and subtract. `average` raises `ValueError` on an empty window,
else returns `total / len(window)`.

**Complexity:** O(1) per call, O(n) space.

**Pitfalls:** `sum(window)` on every call (O(n)); dividing by `n` before the window is full;
integer division with `//`; forgetting to subtract the evicted value.
""",
        """
**Idea:** two buckets: `high` holds the `k` largest, `rest` holds the others with a running
sum, so the answer is `rest_sum / len(rest)`. Expiry deletes a specific entry: use heaps with
**lazy deletion**, and tag each value with an arrival id so duplicates stay distinct.

**Steps:** a new item goes to `high` if it beats `high`'s minimum, else to `rest`. Evict the
oldest item from whichever bucket holds it (record that in a dict). Then rebalance: move
`high`'s min down while it is too big, move `rest`'s max up while `high` is too small.

**Complexity:** O(log n) amortized per call, O(n) space (rebuild a heap when it is mostly stale).

**Pitfalls:** comparing bare values (ties pick the wrong entry); forgetting the sum when items
move; deleting from a heap with `list.remove`, which is O(n).
""",
        """
**Idea:** three buckets ordered by `(value, id)`: `low` (the `drop_low` smallest), `mid`,
`high` (the `drop_high` largest). Only `mid` needs a sum. Give each bucket both a min-heap and
a max-heap over the same live set, and they become interchangeable.

**Steps:** insert into `high` if above its min, into `low` if below its max, else into `mid`.
Evict the oldest. Targets: `high = min(k, size)`, `low = min(j, size - high)`. Shrink oversized
buckets into `mid`, then fill `high` from the max of `mid` (or `low` when `mid` is empty) and
`low` from the min of `mid`. Each call moves O(1) items.

**Complexity:** O(log n) amortized per call, O(n) space.

**Pitfalls:** windows smaller than `k + j`; filling `low` before `high` gets its share; a
rebalance order that breaks `max(low) <= min(mid) <= min(high)`.
""",
    ],
    "tests": [
        T(1, """
            w = MetricWindow(3)
            out = []
            for v in (10, 20, 30, 70):
                w.add(v)
                out.append(w.average())
            result = out
        """, [10.0, 15.0, 20.0, 40.0], label="example: partial then full window"),
        T(1, """
            w = MetricWindow(1)
            out = []
            for v in (5, -3, 8):
                w.add(v)
                out.append(w.average())
            result = out
        """, [5.0, -3.0, 8.0], label="window of one, negative value"),
        T(1, """
            w = MetricWindow(4)
            for v in (7, 7, 7, 7, 7, 1):
                w.add(v)
            result = [w.average(), type(w.average()).__name__]
        """, [5.5, "float"], label="duplicates; returns a float"),
        T(1, """
            out = []
            try:
                MetricWindow(3).average()
            except ValueError:
                out.append("empty")
            for n in (0, -2):
                try:
                    MetricWindow(n)
                except ValueError:
                    out.append(n)
            result = out
        """, ["empty", 0, -2], label="empty window and n < 1"),
        T(1, """
            w = MetricWindow(2)
            for v in range(1, 11):
                w.add(v)
            result = w.average()
        """, 9.5, label="many evictions"),
        T(1, """
            w = MetricWindow(100_000)
            total = 0.0
            for i in range(150_000):
                w.add(i % 1000)
                total += w.average()
            result = round(total, 3)
        """, 74_292_731.592, label="n = 100,000, 150,000 adds and averages", time_limit_ms=2000),
        T(2, """
            w = MetricWindow(4, drop_high=1)
            for v in (10, 500, 20, 30):
                w.add(v)
            first = w.average()
            w.add(40)
            result = [first, w.average()]
        """, [20.0, 30.0], label="example"),
        T(2, """
            w = MetricWindow(3, drop_high=1)
            for v in (5, 9, 9):
                w.add(v)
            result = w.average()
        """, 7.0, label="ties: only one of two equal maxima is dropped"),
        T(2, """
            w = MetricWindow(5, drop_high=2)
            out = []
            for v in (4, 8, 1, 6):
                w.add(v)
                try:
                    out.append(w.average())
                except ValueError:
                    out.append(None)
            result = out
        """, [None, None, 1.0, 2.5], label="window too small to drop k values"),
        T(2, """
            w = MetricWindow(3, drop_high=1)
            for v in (100, 1, 2, 3):
                w.add(v)
            first = w.average()
            for v in (50, 60):
                w.add(v)
            result = [first, w.average()]
        """, [1.5, 26.5], label="the dropped maximum leaves the window"),
        T(2, """
            out = []
            for n, k in ((3, 3), (3, -1), (1, 1)):
                try:
                    MetricWindow(n, drop_high=k)
                    out.append(None)
                except ValueError:
                    out.append("ValueError")
            result = out + [MetricWindow(1, drop_high=0) is not None]
        """, ["ValueError", "ValueError", "ValueError", True], label="drop_high must be in [0, n)"),
        T(2, """
            import random
            from collections import deque
            rng = random.Random(3)
            mismatches = 0
            for _ in range(300):
                n = rng.randint(1, 8)
                k = rng.randint(0, n - 1)
                w, window = MetricWindow(n, drop_high=k), deque(maxlen=n)
                for _ in range(25):
                    v = rng.randint(-5, 5)
                    w.add(v)
                    window.append(v)
                    kept = sorted(window)[:max(0, len(window) - k)]
                    try:
                        got = w.average()
                    except ValueError:
                        got = None
                    mismatches += got != (sum(kept) / len(kept) if kept else None)
            result = mismatches
        """, 0, label="randomized small windows against sorting"),
        T(2, """
            import random
            rng = random.Random(5)
            w = MetricWindow(60_000, drop_high=25_000)
            total = 0.0
            for i in range(80_000):
                w.add(rng.randrange(1_000_000))
                if i >= 25_000:
                    total += w.average()
            result = round(total, 1)
        """, 12_405_205_606.6, label="n = 60,000, drop 25,000, 80,000 adds and averages",
          time_limit_ms=2000),
        T(3, """
            w = MetricWindow(5, drop_high=1, drop_low=1)
            for v in (0, 100, 30, 10, 20):
                w.add(v)
            result = w.average()
        """, 20.0, label="example"),
        T(3, """
            w = MetricWindow(4, drop_high=1, drop_low=2)
            out = []
            for v in (3, 3, 3, 9, 1):
                w.add(v)
                try:
                    out.append(w.average())
                except ValueError:
                    out.append(None)
            result = out
        """, [None, None, None, 3.0, 3.0], label="ties at both ends; small windows"),
        T(3, """
            w = MetricWindow(4, drop_low=3)
            for v in (8, 6, 4, 2, 1):
                w.add(v)
            result = w.average()
        """, 6.0, label="only drop_low"),
        T(3, """
            out = []
            for n, k, j in ((4, 2, 2), (4, 0, -1), (5, 3, 1)):
                try:
                    MetricWindow(n, drop_high=k, drop_low=j)
                    out.append("ok")
                except ValueError:
                    out.append("ValueError")
            result = out
        """, ["ValueError", "ValueError", "ok"], label="drop_high + drop_low < n"),
        T(3, """
            import random
            from collections import deque
            rng = random.Random(11)
            mismatches = 0
            for _ in range(300):
                n = rng.randint(1, 9)
                k = rng.randint(0, n - 1)
                j = rng.randint(0, n - 1 - k)
                w, window = MetricWindow(n, drop_high=k, drop_low=j), deque(maxlen=n)
                for _ in range(25):
                    v = rng.randint(-4, 4)
                    w.add(v)
                    window.append(v)
                    kept = sorted(window)[j:max(j, len(window) - k)]
                    try:
                        got = w.average()
                    except ValueError:
                        got = None
                    mismatches += got != (sum(kept) / len(kept) if kept else None)
            result = mismatches
        """, 0, label="randomized small windows against sorting"),
        T(3, """
            import random
            rng = random.Random(9)
            w = MetricWindow(60_000, drop_high=20_000, drop_low=20_000)
            total = 0.0
            for i in range(80_000):
                w.add(rng.randrange(1_000_000))
                if i >= 40_000:
                    total += w.average()
            result = round(total, 1)
        """, 20_080_338_067.3, label="n = 60,000, trim 20,000 each side, 80,000 adds",
          time_limit_ms=2000),
    ],
}


# ============================================================ range overwrite
PAINT_SOLUTION = '''from bisect import bisect_right


def _check_range(n: int, left: int, right: int) -> None:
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


class Canvas:
    """Runs of equal values: run r covers [starts[r], starts[r + 1])."""

    def __init__(self, n: int) -> None:
        if n < 0:
            raise ValueError("n must be non-negative")
        self._n = n
        self._starts = [0]
        self._values = [0]

    def _split(self, pos: int) -> int:
        """Make a run start at pos and return its index."""
        r = bisect_right(self._starts, pos) - 1
        if self._starts[r] != pos:
            r += 1
            self._starts.insert(r, pos)
            self._values.insert(r, self._values[r - 1])
        return r

    def paint(self, left: int, right: int, value: int) -> None:
        _check_range(self._n, left, right)
        lo = self._split(left)
        hi = self._split(right + 1) if right + 1 < self._n else len(self._starts)
        self._starts[lo:hi] = [left]
        self._values[lo:hi] = [value]

    def color(self, i: int) -> int:
        if not 0 <= i < self._n:
            raise IndexError(f"index {i} out of range")
        return self._values[bisect_right(self._starts, i) - 1]
'''

PAINT = {
    "id": "g-range-overwrite",
    "title": "Ad Slot Timeline Overwrites",
    "difficulty": "Hard",
    "category": "Google L4",
    "tags": ["union-find", "intervals", "binary search", "offline queries"],
    "entry": "paint",
    "mode": "script",
    "target_minutes": 45,
    "timeout": 25,
    "description": """
A video player's ad timeline has `n` one-second slots, numbered `0 .. n - 1`, each holding a
campaign id (`0` means "no ad"). The scheduler receives a list of bookings
`(left, right, campaign)`, each covering the slots `left .. right` **inclusive**. Bookings are
applied in order and a later booking **overwrites** earlier ones where they overlap.

Return the final timeline as a list of `n` campaign ids.

```python
paint(6, [(0, 3, 7), (2, 5, 9), (1, 1, 4)])
# step 1: 7 7 7 7 0 0
# step 2: 7 7 9 9 9 9
# step 3: 7 4 9 9 9 9
# -> [7, 4, 9, 9, 9, 9]
```

Rules: every booking must satisfy `0 <= left <= right < n`; otherwise raise `ValueError`
(check all of them before painting anything). `n >= 0` (`n < 0` raises `ValueError`).
Campaign ids are integers and may be `0`.
""",
    "parts": [
        {
            "title": "Apply the bookings",
            "description": """
```python
def paint(n: int, queries: list[tuple[int, int, int]]) -> list[int]: ...
```

For now `n` and the number of bookings are at most 1,000: any correct approach is fine.
""",
        },
        {
            "title": "Scale up",
            "description": """
A full day of live streams: `n` and the number of bookings are both up to 200,000, and many
bookings cover most of the timeline. Writing every slot of every booking is O(n * q), about
4 * 10^10 writes. Make `paint` close to **O((n + q) * alpha(n))** (or O((n + q) log n)): each
slot should be written a constant number of times. The signature doesn't change.
""",
        },
        {
            "title": "Online bookings and lookups",
            "description": """
Now bookings arrive live and the player asks for a slot's campaign between bookings, so you
can't process the list backwards. The timeline is also longer: `n` is up to 10^9
(milliseconds), so you can't allocate an array of size `n`.

```python
class Canvas:
    def __init__(self, n: int) -> None: ...        # all slots 0; n < 0 raises ValueError
    def paint(self, left: int, right: int, value: int) -> None: ...   # bad range: ValueError
    def color(self, i: int) -> int: ...            # i outside [0, n): IndexError
```

Up to 200,000 calls in total. Each call must be O(log m) to find its place, where m is the
number of maximal runs of equal values, plus work proportional to the runs a paint removes.

```python
c = Canvas(10**9)
c.paint(100, 199, 5)
c.color(150)   # -> 5
c.paint(150, 10**9 - 1, 6)
c.color(149), c.color(150), c.color(10**9 - 1)   # -> (5, 6, 6)
```
""",
        },
    ],
    "discussion": [
        "Why does processing the bookings in reverse make each slot be written once? What does the union-find 'next unpainted slot' pointer buy you over a boolean array?",
        "Compare the offline union-find answer with an ordered interval map. Which would you ship if bookings could also be cancelled?",
        "The interval map stores runs in Python lists, so inserting a run shifts memory. When does that matter, and what would you use instead (a balanced tree, a segment tree with lazy assignment)?",
        "Which small hand-checked cases would you run first (nested, touching, identical, single-slot bookings), and what randomized check would catch the rest?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `reversed(queries)` walks the list backwards without copying it.
- Union-find with path compression is easiest **iteratively**: a recursive `find` hits the
  default recursion limit (1,000) on a long chain. If you do recurse, `sys.setrecursionlimit`
  is the fallback, but an iterative loop is safer.
- `bisect.bisect_right(starts, i) - 1` finds the run containing `i` in a sorted list of run starts.
- Slice assignment `starts[lo:hi] = [left]` replaces many runs with one in a single call.
""",
    "starter": '''def paint(n: int, queries: list[tuple[int, int, int]]) -> list[int]:
    pass
''',
    "solution": PAINT_SOLUTION,
    "editorial": [
        """
**Idea:** simulate. Start from `[0] * n` and write each booking's range in order; later
bookings overwrite earlier ones automatically.

**Steps:** validate every booking first (`0 <= left <= right < n`) so a bad one raises before
anything changes. Then for each booking assign the slice:
`timeline[left:right + 1] = [value] * (right - left + 1)`.

**Complexity:** O(n + sum of booking lengths), up to O(n * q) time; O(n) space.

**Pitfalls:** treating `right` as exclusive; validating while painting (half-applied
input); accepting a negative `left`, which Python slicing silently wraps.
""",
        """
**Idea:** the **last** booking covering a slot decides it. Walk the bookings backwards and
paint only slots nobody has painted yet. A union-find array `next_free[i]` (the first unpainted
slot at or after `i`) lets you jump over painted stretches.

**Steps:** `next_free = list(range(n + 1))`, where `n` is a sentinel. For each booking in
reverse: `i = find(left)`; while `i <= right`: write the value, set `next_free[i] = i + 1`,
and `i = find(i + 1)`. Write `find` iteratively with path compression.

**Complexity:** O((n + q) alpha(n)) time, O(n) space.

**Pitfalls:** a recursive `find` (recursion limit); forgetting the sentinel at `n`; going
forwards, which still rewrites slots many times.
""",
        """
**Idea:** keep the timeline as **runs**: a sorted list of run starts and a parallel list of
values. A paint splits the runs at `left` and `right + 1`, then replaces everything in between
with one run.

**Steps:** `_split(pos)` finds the run containing `pos` with `bisect_right(starts, pos) - 1`;
if it doesn't start at `pos`, insert a new start there with the same value. Paint: split at
`left`, split at `right + 1` (unless it is `n`), then `starts[lo:hi] = [left]` and the same
for values. `color(i)` is one bisect.

**Complexity:** O(log m) per lookup; a paint adds at most 2 runs, so removals are O(1) amortized
(plus Python's list shifting).

**Pitfalls:** splitting at `right + 1` before `left` (indices shift); an array of size `n`.
""",
    ],
    "tests": [
        T(1, 'result = paint(6, [(0, 3, 7), (2, 5, 9), (1, 1, 4)])', [7, 4, 9, 9, 9, 9], label="example"),
        T(1, 'result = [paint(0, []), paint(3, []), paint(1, [(0, 0, 5)])]', [[], [0, 0, 0], [5]],
          label="empty timeline, no bookings, one slot"),
        T(1, 'result = paint(5, [(1, 3, 2), (1, 3, 8), (0, 4, 0), (4, 4, 6)])', [0, 0, 0, 0, 6],
          label="identical ranges, overwrite back to 0"),
        T(1, 'result = paint(7, [(0, 6, 1), (2, 4, 2), (3, 3, 3), (0, 0, 4), (6, 6, 5)])', [4, 1, 2, 3, 2, 1, 5],
          label="nested bookings and both edges"),
        T(1, 'result = paint(4, [(0, 1, 3), (2, 3, 3), (1, 2, -1)])', [3, -1, -1, 3],
          label="touching ranges, negative id"),
        T(1, """
            out = []
            for n, queries in ((5, [(0, 2, 1), (3, 5, 1)]), (5, [(-1, 2, 1)]), (5, [(3, 2, 1)]), (-1, [])):
                try:
                    paint(n, queries)
                    out.append(None)
                except ValueError:
                    out.append("ValueError")
            result = out
        """, ["ValueError", "ValueError", "ValueError", "ValueError"],
          label="right past the end, negative left, left > right, n < 0"),
        T(2, """
            import random
            rng = random.Random(1)
            mismatches = 0
            for _ in range(300):
                n = rng.randint(1, 12)
                queries = []
                for _ in range(rng.randint(0, 8)):
                    a, b = sorted((rng.randrange(n), rng.randrange(n)))
                    queries.append((a, b, rng.randint(0, 3)))
                expected = [0] * n
                for left, right, value in queries:
                    for i in range(left, right + 1):
                        expected[i] = value
                mismatches += paint(n, queries) != expected
            result = mismatches
        """, 0, label="randomized small cases against the simulation"),
        T(2, 'result = paint(1, [(0, 0, v) for v in range(5)]) + paint(3, [(0, 2, 4)] * 3)', [4, 4, 4, 4],
          label="one slot booked many times; repeated identical bookings"),
        T(2, """
            n = 200_000
            out = paint(n, [(0, 0, 5), (n - 1, n - 1, 6), (0, n - 1, 1)])
            result = [out[0], out[-1], sum(out)]
        """, [1, 1, 200_000], label="a 200,000-long chain of painted slots: find must not recurse",
          time_limit_ms=2000),
        T(2, """
            n = 200_000
            queries = [(i % 1000, n - 1 - i % 1000, i) for i in range(200_000)]
            out = paint(n, queries)
            result = [out[0], out[999], out[1000], out[n // 2], out[-1], sum(out) % 1_000_003]
        """, [199_000, 199_999, 199_999, 199_999, 199_000, 681_006],
          label="n = 200,000 with 200,000 long bookings", time_limit_ms=2000),
        T(2, """
            n = 200_000
            queries = [(0, n - 1, 1)] + [(i, i, 2) for i in range(0, n, 2)]
            out = paint(n, queries)
            result = [sum(out), out[:4]]
        """, [300_000, [2, 1, 2, 1]], label="many single-slot bookings on top of a full one", time_limit_ms=2000),
        T(3, """
            c = Canvas(10**9)
            c.paint(100, 199, 5)
            a = c.color(150)
            c.paint(150, 10**9 - 1, 6)
            result = [a, c.color(149), c.color(150), c.color(10**9 - 1), c.color(0), c.color(99)]
        """, [5, 5, 6, 6, 0, 0], label="example on a 10^9 timeline"),
        T(3, """
            c = Canvas(8)
            c.paint(2, 5, 1)
            c.paint(3, 3, 2)
            c.paint(0, 7, 3)
            c.paint(7, 7, 4)
            c.paint(0, 0, 5)
            result = [c.color(i) for i in range(8)]
        """, [5, 3, 3, 3, 3, 3, 3, 4], label="covering paint erases inner runs; edges"),
        T(3, """
            c = Canvas(5)
            c.paint(1, 3, 9)
            c.paint(2, 2, 9)
            c.paint(1, 3, 0)
            c.paint(4, 4, 7)
            result = [c.color(i) for i in range(5)]
        """, [0, 0, 0, 0, 7], label="same value repainted, paint back to 0"),
        T(3, """
            c = Canvas(1)
            c.paint(0, 0, 3)
            out = [c.color(0)]
            for call in (lambda: c.paint(0, 1, 1), lambda: c.paint(1, 0, 1), lambda: c.color(1),
                         lambda: c.color(-1), lambda: Canvas(-1)):
                try:
                    call()
                    out.append(None)
                except (ValueError, IndexError) as exc:
                    out.append(type(exc).__name__)
            result = out + [c.color(0)]
        """, [3, "ValueError", "ValueError", "IndexError", "IndexError", "ValueError", 3],
          label="single slot; bad ranges and indices"),
        T(3, """
            import random
            rng = random.Random(2)
            mismatches = 0
            for _ in range(200):
                n = rng.randint(1, 15)
                c, expected = Canvas(n), [0] * n
                for _ in range(12):
                    a, b = sorted((rng.randrange(n), rng.randrange(n)))
                    v = rng.randint(0, 3)
                    c.paint(a, b, v)
                    expected[a:b + 1] = [v] * (b - a + 1)
                    mismatches += [c.color(i) for i in range(n)] != expected
            result = mismatches
        """, 0, label="randomized paints and lookups against an array"),
        T(3, """
            import random
            rng = random.Random(8)
            n = 10**9
            c = Canvas(n)
            checksum = 0
            for i in range(100_000):
                a = rng.randrange(n)
                b = min(n - 1, a + rng.randrange(n // 50))
                c.paint(a, b, i)
                checksum = (checksum * 31 + c.color(rng.randrange(n))) % 1_000_000_007
            result = checksum
        """, 71_743_321, label="10^9 slots, 100,000 paints with lookups in between", time_limit_ms=2000),
        T(3, """
            import random
            rng = random.Random(4)
            n = 10**9
            c = Canvas(n)
            c.paint(0, n - 1, 1)
            low = high = 0
            for i in range(100_000):
                a = n // 2 + rng.randrange(n // 2)
                c.paint(a, min(n - 1, a + rng.randrange(n // 4)), i + 2)
                low += c.color(rng.randrange(n // 2))
                high += c.color(n - 1) > 1
            result = [low, high]
        """, [100_000, 99_996], label="lookups far from recent paints: no scan of the booking log",
          time_limit_ms=2000),
    ],
}


PROBLEMS = [SNAPSHOT, FLAGS, STREAM, PAINT]
