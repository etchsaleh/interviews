"""Multi-level progressive rounds: one system, extended over 4 levels in about 90 minutes.

This is the format of the industry coding frameworks many applied-AI and product companies
use: a single class grows level by level, each level adds requirements, and earlier levels
must keep passing. Tests are snippets (mode "script") that store their answer in `result`.
"""
from problems.multipart import T

DAY = 86_400_000  # one day in milliseconds


# ============================================================ in-memory database
DB_SOLUTION = '''from bisect import bisect_right

Entry = tuple[str, int | None]  # (value, expires_at or None for "never")


class InMemoryDB:
    """A key -> field -> value store with TTLs and point-in-time backups."""

    def __init__(self) -> None:
        self._records: dict[str, dict[str, Entry]] = {}
        self._backup_times: list[int] = []
        self._backups: list[dict[str, dict[str, Entry]]] = []  # entries hold *remaining* ttl

    @staticmethod
    def _alive(expires_at: int | None, timestamp: int) -> bool:
        return expires_at is None or timestamp < expires_at

    # ------------------------------------------------------------- level 1
    def set(self, timestamp: int, key: str, field: str, value: str) -> None:
        self._records.setdefault(key, {})[field] = (value, None)

    def get(self, timestamp: int, key: str, field: str) -> str | None:
        entry = self._records.get(key, {}).get(field)
        if entry is None or not self._alive(entry[1], timestamp):
            return None
        return entry[0]

    def delete(self, timestamp: int, key: str, field: str) -> bool:
        if self.get(timestamp, key, field) is None:
            return False
        record = self._records[key]
        del record[field]
        if not record:
            del self._records[key]
        return True

    # ------------------------------------------------------------- level 2
    def scan(self, timestamp: int, key: str) -> list[str]:
        return self.scan_by_prefix(timestamp, key, "")

    def scan_by_prefix(self, timestamp: int, key: str, prefix: str) -> list[str]:
        record = self._records.get(key, {})
        matches = sorted(
            (field, value)
            for field, (value, expires_at) in record.items()
            if field.startswith(prefix) and self._alive(expires_at, timestamp)
        )
        return [f"{field}({value})" for field, value in matches]

    # ------------------------------------------------------------- level 3
    def set_with_ttl(self, timestamp: int, key: str, field: str, value: str, ttl: int) -> None:
        self._records.setdefault(key, {})[field] = (value, timestamp + ttl)

    # ------------------------------------------------------------- level 4
    def backup(self, timestamp: int) -> int:
        snapshot = {}
        for key, record in self._records.items():
            live = {
                field: (value, None if expires_at is None else expires_at - timestamp)
                for field, (value, expires_at) in record.items()
                if self._alive(expires_at, timestamp)
            }
            if live:
                snapshot[key] = live
        self._backup_times.append(timestamp)
        self._backups.append(snapshot)
        return len(snapshot)

    def restore(self, timestamp: int, timestamp_to_restore: int) -> bool:
        i = bisect_right(self._backup_times, timestamp_to_restore)
        if i == 0:
            return False
        self._records = {
            key: {
                field: (value, None if remaining is None else timestamp + remaining)
                for field, (value, remaining) in record.items()
            }
            for key, record in self._backups[i - 1].items()
        }
        return True
'''

DB = {
    "id": "ml-inmemory-db",
    "title": "In-Memory Database (4 levels)",
    "difficulty": "Hard",
    "category": "Multi-level",
    "tags": ["design", "hash maps", "TTL", "snapshots", "sorting"],
    "entry": "InMemoryDB",
    "mode": "script",
    "target_minutes": 90,
    "timeout": 25,
    "description": """
Build a small in-memory database, one level at a time. Each level adds methods (or rules) to
the same `InMemoryDB` class, and every earlier level must keep working.

The data model is **key → field → value**: a *record* is identified by a string `key` and
holds any number of string `field`s, each with a string `value`.

General rules for every level:

- Every method takes `timestamp: int` as its first argument. Timestamps are **strictly
  increasing** across all calls on one instance (no two calls share a timestamp).
- Keys, fields and values are strings. Comparisons are case-sensitive. The empty string is a
  valid value (it is not the same as "missing").
- A record **exists** while it has at least one visible field. Deleting (or, later, expiring)
  its last field makes it disappear.
- Inputs are well-formed (no `None` arguments, `ttl` is a positive integer), so you only
  need to handle the "not found" cases the levels describe.
""",
    "parts": [
        {
            "title": "Level 1: basic records",
            "description": """
```python
class InMemoryDB:
    def set(self, timestamp: int, key: str, field: str, value: str) -> None: ...
    def get(self, timestamp: int, key: str, field: str) -> str | None: ...
    def delete(self, timestamp: int, key: str, field: str) -> bool: ...
```

- `set` creates the record if needed and inserts or overwrites the field. Returns `None`.
- `get` returns the field's value, or `None` if the record or the field doesn't exist.
- `delete` removes the field and returns `True`; returns `False` (and changes nothing) if
  the record or field doesn't exist.

```python
db.set(1, "user1", "name", "ann")      # None
db.get(2, "user1", "name")             # "ann"
db.get(3, "user1", "age")              # None
db.delete(4, "user1", "name")          # True
db.delete(5, "user1", "name")          # False
```

The final test does 100,000 writes and 100,000 reads.
""",
        },
        {
            "title": "Level 2: scans",
            "description": """
```python
    def scan(self, timestamp: int, key: str) -> list[str]: ...
    def scan_by_prefix(self, timestamp: int, key: str, prefix: str) -> list[str]: ...
```

- `scan` returns every field of the record formatted as `"field(value)"`, sorted by
  **field name** (plain string order, so uppercase sorts before lowercase).
- `scan_by_prefix` returns only the fields whose name starts with `prefix` (case-sensitive;
  a field equal to the prefix matches, and the empty prefix matches everything), in the same
  format and order.
- A record that doesn't exist gives `[]`.

```python
db.set(1, "u", "name", "ann"); db.set(2, "u", "age", "30"); db.set(3, "u", "nick", "a")
db.scan(4, "u")                        # ["age(30)", "name(ann)", "nick(a)"]
db.scan_by_prefix(5, "u", "n")         # ["name(ann)", "nick(a)"]
db.scan_by_prefix(6, "u", "x")         # []
```

Sort by the field, not by the formatted string: `"user"` comes before `"user id"`, but
`"user id(...)"` sorts before `"user(...)"`. Scans should only touch the one record asked
for: the tests scan thousands of records and a 50,000-field record.
""",
        },
        {
            "title": "Level 3: time to live",
            "description": """
```python
    def set_with_ttl(self, timestamp: int, key: str, field: str, value: str, ttl: int) -> None: ...
```

- Like `set`, but the field expires: it is visible at timestamps `t` with
  `timestamp <= t < timestamp + ttl`, and **invisible from `timestamp + ttl` onward**
  (the boundary is exclusive: at exactly `timestamp + ttl` it is gone).
- An expired field behaves exactly as if it didn't exist, for **every** method: `get`
  returns `None`, `delete` returns `False`, scans skip it, and a record whose fields have all
  expired doesn't exist.
- A plain `set` on a field removes any TTL (the new value never expires). `set_with_ttl` on
  an existing field replaces both the value and the expiry.

```python
db.set_with_ttl(10, "k", "f", "v", 5)  # visible for t in 10..14
db.get(14, "k", "f")                   # "v"
db.get(15, "k", "f")                   # None
db.scan(16, "k")                       # []
```

The tests write 100,000 fields with TTLs. Don't sweep the whole database on every call.
""",
        },
        {
            "title": "Level 4: backup and restore",
            "description": """
```python
    def backup(self, timestamp: int) -> int: ...
    def restore(self, timestamp: int, timestamp_to_restore: int) -> bool: ...
```

- `backup` saves a snapshot of every field visible at `timestamp` and returns the number of
  records in it (records with at least one visible field). For each field with a TTL, the
  snapshot keeps the **remaining** lifetime: `expires_at - timestamp`.
- `restore` finds the **latest backup taken at or before `timestamp_to_restore`** (a backup
  taken exactly at that time counts) and replaces the whole database with it: fields written
  after the backup disappear, deleted ones come back. A field that had `r` ms left when the
  backup was taken now expires at `timestamp + r` (the restore time, not the original
  expiry). Returns `True`.
- If there is no backup at or before `timestamp_to_restore`, return `False` and change
  nothing.
- Restoring does not consume the backup: it can be restored again later, and writes made
  after a restore must not change the stored backup.

```python
db.set_with_ttl(10, "k", "f", "v", 100)  # expires at 110
db.backup(50)                            # 1   (f has 60 ms left)
db.set(60, "k", "g", "w")
db.restore(200, 50)                      # True: f now expires at 260, g is gone
db.get(259, "k", "f")                    # "v"
db.get(260, "k", "f")                    # None
db.restore(261, 40)                      # False (no backup at or before 40)
```
""",
        },
    ],
    "discussion": [
        "Scans sort the record on every call. If scans were far more frequent than writes, what structure would you keep per record, and what does it cost on writes and on expiry?",
        "Expired fields are never physically removed in a lazy design. How would you reclaim that memory without making every call O(n)?",
        "Each backup copies the whole database. How would you make backups cheap (copy-on-write, a write-ahead log plus periodic snapshots)? What does restore cost then?",
        "Timestamps are guaranteed strictly increasing. What breaks if two clients call with out-of-order timestamps, and how would you handle it?",
        "How would you make this safe for concurrent callers? Where would you put the lock, and which operations could share it?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- A dict of dicts: `records.setdefault(key, {})[field] = (value, expires_at)`; `dict.get(key, {})` avoids a `KeyError` on a missing record.
- `None` is a natural "never expires"; a small helper like `expires_at is None or t < expires_at` keeps the rule in one place.
- `sorted(pairs)` sorts tuples by their first element; `str.startswith(prefix)` filters; an f-string formats `f"{field}({value})"`.
- `bisect.bisect_right(times, t)` finds the last entry at or before `t` in a sorted list.
- A dict comprehension builds a fresh copy, so later writes can't leak into a saved snapshot.
""",
    "starter": '''class InMemoryDB:
    def __init__(self) -> None:
        pass

    def set(self, timestamp: int, key: str, field: str, value: str) -> None:
        pass

    def get(self, timestamp: int, key: str, field: str) -> str | None:
        pass

    def delete(self, timestamp: int, key: str, field: str) -> bool:
        pass
''',
    "solution": DB_SOLUTION,
    "editorial": [
        """
**Idea:** a dict of dicts, `records[key][field] = value`, gives O(1) for every operation.

**Steps:** `set` uses `self._records.setdefault(key, {})[field] = value`. `get` chains
`.get(key, {}).get(field)` so a missing record and a missing field both give `None`.
`delete` checks first, removes the field, and drops the record when it becomes empty, so an
empty record never lingers.

**Complexity:** O(1) per call.

**Pitfalls:** testing `if value:` instead of `is None` (the empty string is a real value);
a flat list of `(key, field, value)` tuples, which makes every lookup O(n) and times out on
the 100,000-operation test; `delete` returning `True` for a field that was never there.
""",
        """
**Idea:** a scan only needs the one record: filter its fields, sort them, then format.

**Steps:** `scan` is `scan_by_prefix` with `""`. Collect `(field, value)` pairs where
`field.startswith(prefix)`, `sorted(...)` them (tuples sort by field first), and build
`[f"{field}({value})" for field, value in pairs]`.

**Complexity:** O(f + m log m) for a record with f fields and m matches.

**Pitfalls:** sorting the formatted strings (`"user id(2)"` lands before `"user(1)"`);
a store keyed by `(key, field)`, which forces every scan to walk the whole database;
forgetting that `""` must match every field and a missing record gives `[]`.
""",
        """
**Idea:** store an expiry with each value and treat expired entries as absent everywhere
(lazy expiry), instead of deleting them on a timer.

**Steps:** keep `(value, expires_at)` with `None` meaning "never". One helper decides
visibility: `expires_at is None or timestamp < expires_at`. Use it in `get` (and so in
`delete`) and in the scan filter. `set` writes `None` for the expiry, `set_with_ttl` writes
`timestamp + ttl`.

**Complexity:** unchanged, O(1) for point operations.

**Pitfalls:** `<=` instead of `<` (a field is gone at exactly `timestamp + ttl`); forgetting
one read path, usually `delete` or the prefix scan; `set` keeping the old TTL; purging every
record on every call, which is O(n) per call.
""",
        """
**Idea:** a backup is a deep copy of the visible data with TTLs stored as *remaining* time;
restore picks the right backup by time and rebuilds absolute expiries from the restore time.

**Steps:** `backup` builds `{key: {field: (value, remaining)}}`, skipping expired fields and
empty records; append it with its time and return `len(snapshot)`. `restore` uses
`bisect_right(backup_times, timestamp_to_restore)`: index 0 means "none", return `False`.
Otherwise rebuild the records with comprehensions, setting `expires_at = timestamp + remaining`.

**Complexity:** O(n) per backup and restore.

**Pitfalls:** restoring the original absolute expiry; `bisect_left` (misses a backup taken
exactly at that time); sharing dicts between the store and the backup, so later writes
corrupt it; counting records whose fields all expired.
""",
    ],
    "tests": [
        # ---------------------------------------------------------------- level 1
        T(1, """
            db = InMemoryDB()
            db.set(1, "u1", "name", "ann")
            db.set(2, "u1", "city", "oslo")
            result = [db.get(3, "u1", "name"), db.get(4, "u1", "city"), db.get(5, "u1", "age"), db.get(6, "u2", "name")]
        """, ["ann", "oslo", None, None], label="set and get; missing field and missing record give None"),
        T(1, """
            db = InMemoryDB()
            db.set(1, "a", "x", "1")
            db.set(2, "b", "x", "2")
            db.set(3, "a", "x", "3")
            result = [db.get(4, "a", "x"), db.get(5, "b", "x")]
        """, ["3", "2"], label="overwrite a field; records are independent"),
        T(1, """
            db = InMemoryDB()
            db.set(1, "a", "x", "1")
            result = [db.delete(2, "a", "x"), db.delete(3, "a", "x"), db.get(4, "a", "x"),
                      db.delete(5, "zz", "x"), db.delete(6, "a", "y")]
        """, [True, False, None, False, False], label="delete returns True once, then False; missing record or field"),
        T(1, """
            db = InMemoryDB()
            result = [db.set(1, "a", "x", ""), db.get(2, "a", "x"), db.delete(3, "a", "x")]
        """, [None, "", True], label="the empty string is a real value, not missing"),
        T(1, """
            db = InMemoryDB()
            t = 0
            for i in range(100_000):
                t += 1
                db.set(t, f"user{i % 1000}", f"f{i // 1000}", str(i))
            hits = 0
            for i in range(100_000):
                t += 1
                hits += db.get(t, f"user{i % 1000}", f"f{i // 1000}") == str(i)
            result = hits
        """, 100_000, label="100,000 writes and reads: O(1) lookups", time_limit_ms=2000),
        # ---------------------------------------------------------------- level 2
        T(2, """
            db = InMemoryDB()
            db.set(1, "u", "zeta", "1")
            db.set(2, "u", "alpha", "2")
            db.set(3, "u", "mid", "3")
            db.set(4, "other", "beta", "9")
            result = db.scan(5, "u")
        """, ["alpha(2)", "mid(3)", "zeta(1)"], label="scan formats and sorts by field"),
        T(2, """
            db = InMemoryDB()
            db.set(1, "u", "a", "1")
            db.delete(2, "u", "a")
            result = [db.scan(3, "nobody"), db.scan(4, "u"), db.scan_by_prefix(5, "u", ""), db.scan_by_prefix(6, "zz", "a")]
        """, [[], [], [], []], label="missing record, and a record whose fields were all deleted"),
        T(2, """
            db = InMemoryDB()
            for t, (field, value) in enumerate([("name", "ann"), ("nick", "a"), ("nickname", "annie"), ("age", "30"), ("Name", "X")], 1):
                db.set(t, "u", field, value)
            result = [db.scan_by_prefix(10, "u", "nick"), db.scan_by_prefix(11, "u", "N"),
                      db.scan_by_prefix(12, "u", ""), db.scan_by_prefix(13, "u", "nicknames")]
        """, [["nick(a)", "nickname(annie)"], ["Name(X)"],
              ["Name(X)", "age(30)", "name(ann)", "nick(a)", "nickname(annie)"], []],
          label="prefix includes an exact match; case-sensitive; empty prefix matches all"),
        T(2, """
            db = InMemoryDB()
            db.set(1, "u", "user id", "2")
            db.set(2, "u", "user", "1")
            result = [db.scan(3, "u"), db.scan_by_prefix(4, "u", "user")]
        """, [["user(1)", "user id(2)"], ["user(1)", "user id(2)"]],
          label="sorted by field name, not by the formatted string"),
        T(2, """
            db = InMemoryDB()
            t = 0
            for r in range(2000):
                for j in range(25):
                    t += 1
                    db.set(t, f"rec{r}", f"f{j:02d}", str(j))
            total = 0
            for r in range(2000):
                t += 1
                total += len(db.scan(t, f"rec{r}"))
            result = [total, db.scan(t + 1, "rec7")[:2]]
        """, [50_000, ["f00(0)", "f01(1)"]], label="2,000 scans: touch only the record asked for", time_limit_ms=2000),
        T(2, """
            db = InMemoryDB()
            for i in range(50_000):
                db.set(i + 1, "big", f"{i:05d}", str(i))
            t = 50_000
            total = 0
            for k in range(0, 500, 10):
                t += 1
                total += len(db.scan_by_prefix(t, "big", f"{k:03d}"))
            last = db.scan_by_prefix(t + 1, "big", "4999")
            result = [total, len(last), last[-1]]
        """, [5000, 10, "49999(49999)"], label="scan_by_prefix on a 50,000-field record", time_limit_ms=2000),
        # ---------------------------------------------------------------- level 3
        T(3, """
            db = InMemoryDB()
            db.set_with_ttl(10, "k", "f", "v", 5)
            result = [db.get(11, "k", "f"), db.get(14, "k", "f"), db.get(15, "k", "f")]
        """, ["v", "v", None], label="expiry is exclusive: gone at exactly timestamp + ttl"),
        T(3, """
            db = InMemoryDB()
            db.set(1, "k", "a", "1")
            db.set_with_ttl(2, "k", "b", "2", 10)
            db.set_with_ttl(3, "k", "bb", "3", 100)
            result = [db.scan(5, "k"), db.scan(12, "k"), db.scan_by_prefix(13, "k", "b"),
                      db.delete(14, "k", "b"), db.get(15, "k", "b")]
        """, [["a(1)", "b(2)", "bb(3)"], ["a(1)", "bb(3)"], ["bb(3)"], False, None],
          label="expired fields are invisible to scans, prefix scans and delete"),
        T(3, """
            db = InMemoryDB()
            db.set_with_ttl(1, "k", "f", "v", 10)
            db.set(5, "k", "f", "w")
            first = db.get(100, "k", "f")
            db.set(101, "k", "g", "1")
            db.set_with_ttl(102, "k", "g", "2", 3)
            result = [first, db.get(104, "k", "g"), db.get(105, "k", "g")]
        """, ["w", "2", None], label="plain set clears a TTL; set_with_ttl adds one to a permanent field"),
        T(3, """
            db = InMemoryDB()
            db.set_with_ttl(1, "k", "f", "v", 10)
            db.set_with_ttl(8, "k", "f", "v2", 10)
            result = [db.get(12, "k", "f"), db.get(17, "k", "f"), db.get(18, "k", "f")]
        """, ["v2", "v2", None], label="re-setting with a TTL replaces the expiry"),
        T(3, """
            db = InMemoryDB()
            db.set_with_ttl(1, "k", "f", "v", 5)
            db.set_with_ttl(2, "k", "g", "v", 5)
            gone = [db.scan(7, "k"), db.scan_by_prefix(8, "k", ""), db.delete(9, "k", "g")]
            db.set(10, "k", "f", "new")
            result = gone + [db.scan(11, "k")]
        """, [[], [], False, ["f(new)"]], label="a record whose fields all expired doesn't exist; it can be written again"),
        T(3, """
            db = InMemoryDB()
            for i in range(100_000):
                db.set_with_ttl(i + 1, f"k{i % 100}", f"f{i}", "v", 200_000 if i % 3 == 0 else 1000)
            alive = 0
            for i in range(100_000):
                alive += db.get(100_001 + i, f"k{i % 100}", f"f{i}") is not None
            result = alive
        """, 33_334, label="100,000 TTL fields: expire lazily, don't sweep everything per call", time_limit_ms=2000),
        # ---------------------------------------------------------------- level 4
        T(4, """
            db = InMemoryDB()
            db.set(1, "a", "x", "1")
            db.set(2, "b", "x", "1")
            db.set_with_ttl(3, "c", "x", "1", 5)
            db.set(4, "d", "x", "1")
            db.delete(5, "d", "x")
            result = [db.backup(6), db.backup(8), InMemoryDB().backup(1)]
        """, [3, 2, 0], label="backup counts records that still have a visible field"),
        T(4, """
            db = InMemoryDB()
            db.set(1, "a", "x", "1")
            db.set(2, "a", "y", "2")
            db.backup(3)
            db.set(4, "a", "x", "changed")
            db.delete(5, "a", "y")
            db.set(6, "b", "z", "new")
            result = [db.restore(7, 3), db.scan(8, "a"), db.scan(9, "b")]
        """, [True, ["x(1)", "y(2)"], []], label="restore replaces the whole database"),
        T(4, """
            db = InMemoryDB()
            db.set(1, "k", "f", "v1"); db.backup(2)
            db.set(3, "k", "f", "v2"); db.backup(4)
            db.set(5, "k", "f", "v3"); db.backup(6)
            out = []
            for ts, target in [(7, 4), (9, 5), (11, 6), (13, 3)]:
                db.restore(ts, target)
                out.append(db.get(ts + 1, "k", "f"))
            result = out
        """, ["v2", "v2", "v3", "v1"], label="latest backup at or before timestamp_to_restore (inclusive)"),
        T(4, """
            db = InMemoryDB()
            db.set(1, "k", "f", "v")
            db.backup(5)
            db.set(6, "k", "f", "w")
            result = [db.restore(7, 4), db.get(8, "k", "f"), InMemoryDB().restore(1, 100)]
        """, [False, "w", False], label="no backup at or before the time: False, nothing changes"),
        T(4, """
            db = InMemoryDB()
            db.set_with_ttl(10, "k", "f", "v", 100)
            db.backup(50)
            db.set_with_ttl(51, "k", "g", "w", 10)
            result = [db.restore(200, 50), db.get(259, "k", "f"), db.get(260, "k", "f"), db.get(261, "k", "g")]
        """, [True, "v", None, None], label="remaining TTL is recomputed from the restore time"),
        T(4, """
            db = InMemoryDB()
            db.set_with_ttl(1, "k", "f", "v", 5)
            db.set(2, "k", "g", "w")
            count = db.backup(6)
            db.restore(7, 6)
            result = [count, db.scan(8, "k")]
        """, [1, ["g(w)"]], label="a field expiring exactly at backup time is not saved"),
        T(4, """
            db = InMemoryDB()
            db.set(1, "k", "f", "v")
            db.backup(2)
            db.restore(3, 2)
            db.set(4, "k", "f", "changed")
            db.set(5, "k", "extra", "x")
            db.restore(6, 2)
            result = db.scan(7, "k")
        """, ["f(v)"], label="restored data is a copy: later writes don't change the backup"),
    ],
}


# ================================================================ bank system
BANK_SOLUTION = '''from bisect import bisect_right
from collections import deque
from dataclasses import dataclass
from heapq import nsmallest
from itertools import count

DAY_MS = 86_400_000


@dataclass
class Payment:
    account: str
    amount: int
    due: int
    status: str = "pending"


class Bank:
    """Accounts, transfers, delayed payments, merges and balance history."""

    def __init__(self) -> None:
        self._balances: dict[str, int] = {}
        self._outgoing: dict[str, int] = {}
        self._history: dict[str, tuple[list[int], list[int | None]]] = {}
        self._payments: dict[str, Payment] = {}
        self._owned: dict[str, list[str]] = {}
        self._pending: deque[Payment] = deque()  # creation order == due order
        self._ids = count(1)

    def _record(self, timestamp: int, account: str) -> None:
        times, balances = self._history.setdefault(account, ([], []))
        balance = self._balances.get(account)  # None once the account is gone
        if times and times[-1] == timestamp:
            balances[-1] = balance
        else:
            times.append(timestamp)
            balances.append(balance)

    def _process_payments(self, timestamp: int) -> None:
        while self._pending and self._pending[0].due <= timestamp:
            payment = self._pending.popleft()
            if self._balances[payment.account] >= payment.amount:
                self._balances[payment.account] -= payment.amount
                self._outgoing[payment.account] += payment.amount
                payment.status = "executed"
                self._record(payment.due, payment.account)
            else:
                payment.status = "skipped"

    # ------------------------------------------------------------- level 1
    def create_account(self, timestamp: int, account_id: str) -> bool:
        self._process_payments(timestamp)
        if account_id in self._balances:
            return False
        self._balances[account_id] = 0
        self._outgoing[account_id] = 0
        self._owned[account_id] = []
        self._record(timestamp, account_id)
        return True

    def deposit(self, timestamp: int, account_id: str, amount: int) -> int | None:
        self._process_payments(timestamp)
        if account_id not in self._balances:
            return None
        self._balances[account_id] += amount
        self._record(timestamp, account_id)
        return self._balances[account_id]

    def transfer(self, timestamp: int, source: str, target: str, amount: int) -> int | None:
        self._process_payments(timestamp)
        if (source == target or source not in self._balances or target not in self._balances
                or self._balances[source] < amount):
            return None
        self._balances[source] -= amount
        self._balances[target] += amount
        self._outgoing[source] += amount
        self._record(timestamp, source)
        self._record(timestamp, target)
        return self._balances[source]

    # ------------------------------------------------------------- level 2
    def top_spenders(self, timestamp: int, n: int) -> list[str]:
        self._process_payments(timestamp)
        top = nsmallest(n, self._outgoing.items(), key=lambda item: (-item[1], item[0]))
        return [f"{account}({total})" for account, total in top]

    # ------------------------------------------------------------- level 3
    def pay(self, timestamp: int, account_id: str, amount: int) -> str | None:
        self._process_payments(timestamp)
        if account_id not in self._balances:
            return None
        payment_id = f"payment{next(self._ids)}"
        payment = Payment(account_id, amount, timestamp + DAY_MS)
        self._payments[payment_id] = payment
        self._owned[account_id].append(payment_id)
        self._pending.append(payment)
        return payment_id

    def get_payment_status(self, timestamp: int, account_id: str, payment_id: str) -> str | None:
        self._process_payments(timestamp)
        payment = self._payments.get(payment_id)
        if account_id not in self._balances or payment is None or payment.account != account_id:
            return None
        return payment.status

    # ------------------------------------------------------------- level 4
    def merge_accounts(self, timestamp: int, account_a: str, account_b: str) -> int | None:
        self._process_payments(timestamp)
        if account_a == account_b or account_a not in self._balances or account_b not in self._balances:
            return None
        self._balances[account_a] += self._balances.pop(account_b)
        self._outgoing[account_a] += self._outgoing.pop(account_b)
        for payment_id in self._owned.pop(account_b):
            self._payments[payment_id].account = account_a
            self._owned[account_a].append(payment_id)
        self._record(timestamp, account_a)
        self._record(timestamp, account_b)
        return self._balances[account_a]

    def get_balance(self, timestamp: int, account_id: str, time_at: int) -> int | None:
        self._process_payments(timestamp)
        times, balances = self._history.get(account_id, ([], []))
        i = bisect_right(times, time_at)
        return balances[i - 1] if i else None
'''

BANK = {
    "id": "ml-bank-system",
    "title": "Banking System (4 levels)",
    "difficulty": "Hard",
    "category": "Multi-level",
    "tags": ["design", "simulation", "heaps", "event ordering", "history"],
    "entry": "Bank",
    "mode": "script",
    "target_minutes": 90,
    "timeout": 25,
    "description": """
Build a simple banking system, one level at a time. Each level adds methods (or rules) to the
same `Bank` class, and every earlier level must keep working.

General rules for every level:

- Every method takes `timestamp: int` (milliseconds) as its first argument. Timestamps are
  **strictly increasing** across all calls on one instance.
- Account ids are case-sensitive strings. Amounts are positive integers.
- Invalid requests (unknown accounts and the other cases each level lists) return `None`
  (or `False` where stated) and **change nothing**.
""",
    "parts": [
        {
            "title": "Level 1: accounts and transfers",
            "description": """
```python
class Bank:
    def create_account(self, timestamp: int, account_id: str) -> bool: ...
    def deposit(self, timestamp: int, account_id: str, amount: int) -> int | None: ...
    def transfer(self, timestamp: int, source: str, target: str, amount: int) -> int | None: ...
```

- `create_account` opens an account with balance 0 and returns `True`; `False` if an
  account with that id already exists.
- `deposit` adds to the balance and returns the **new balance**; `None` if the account
  doesn't exist.
- `transfer` moves money and returns the **source's new balance**. Returns `None` if either
  account doesn't exist, if `source == target`, or if the source's balance is less than
  `amount` (moving the whole balance is fine).

```python
bank.create_account(1, "a")            # True
bank.create_account(2, "a")            # False
bank.create_account(3, "b")            # True
bank.deposit(4, "a", 100)              # 100
bank.transfer(5, "a", "b", 30)         # 70
bank.transfer(6, "a", "b", 71)         # None (insufficient funds)
bank.deposit(7, "zz", 5)               # None
```
""",
        },
        {
            "title": "Level 2: top spenders",
            "description": """
```python
    def top_spenders(self, timestamp: int, n: int) -> list[str]: ...
```

- An account's **outgoing total** is the sum of its successful outgoing transfers (and, from
  Level 3, its executed payments). Deposits, incoming money and failed operations don't count.
- Return the `n` accounts with the largest outgoing totals as `"account(total)"`, sorted
  by total descending, **ties by account id ascending**. Accounts with a total of 0 are
  included. If there are fewer than `n` accounts, return all of them.

```python
# after the Level 1 example above
bank.top_spenders(8, 5)                # ["a(30)", "b(0)"]
```

The tests call `top_spenders` a thousand times over a few hundred accounts.
""",
        },
        {
            "title": "Level 3: scheduled payments",
            "description": """
```python
    def pay(self, timestamp: int, account_id: str, amount: int) -> str | None: ...
    def get_payment_status(self, timestamp: int, account_id: str, payment_id: str) -> str | None: ...
```

- `pay` schedules a payment of `amount` from the account, due at `timestamp + 86400000`
  (one day later). It returns an id `"payment1"`, `"payment2"`, ... numbered **globally**
  across all accounts, in the order of successful `pay` calls. Returns `None` (and uses no
  number) if the account doesn't exist. The balance is not checked when scheduling.
- A payment runs at exactly its due time. If the account's balance then is at least
  `amount`, it is debited, the amount counts toward the outgoing total, and the status
  becomes `"executed"`; otherwise nothing changes and the status becomes `"skipped"` (it is
  never retried).
- Since calls only arrive at some timestamps, at the start of **every** call (any method) first
  run all payments due at or before that call's timestamp, in creation order, and only then
  do the call's own work. A payment due exactly at the call's timestamp runs first.
- `get_payment_status` returns `"pending"`, `"executed"` or `"skipped"`; `None` if the
  account doesn't exist, the payment doesn't exist, or the payment belongs to another account.

```python
bank.create_account(1, "a"); bank.deposit(2, "a", 50)
bank.pay(3, "a", 100)                         # "payment1"
bank.get_payment_status(4, "a", "payment1")   # "pending"
bank.deposit(3 + 86400000, "a", 60)           # 110 (payment1 ran first and was skipped)
bank.get_payment_status(3 + 86400001, "a", "payment1")   # "skipped"
```
""",
        },
        {
            "title": "Level 4: merges and balance history",
            "description": """
```python
    def merge_accounts(self, timestamp: int, account_a: str, account_b: str) -> int | None: ...
    def get_balance(self, timestamp: int, account_id: str, time_at: int) -> int | None: ...
```

- `merge_accounts` folds `account_b` into `account_a` and returns `a`'s new balance:
  `b`'s balance and outgoing total are added to `a`'s, and all of `b`'s payments (pending
  or finished) now belong to `a`. Pending ones are charged to `a` when due, and
  `get_payment_status` must be asked with `a`. Then `b` no longer exists (it drops out of
  `top_spenders`, and its id may be created again later as a brand-new account). Returns
  `None` if `account_a == account_b` or either account doesn't exist.
- `get_balance` returns the balance `account_id` had at time `time_at` (with
  `time_at <= timestamp`), **after** every operation at `time_at`. A payment changes the
  balance at its due time, even if no call happened then. Returns `None` if the account
  didn't exist at `time_at`: before it was created, or at or after the moment it was merged
  away (until it is created again).

```python
bank.create_account(1, "a"); bank.create_account(2, "b")
bank.deposit(3, "b", 70)
bank.merge_accounts(4, "a", "b")       # 70
bank.get_balance(5, "b", 3)            # 70
bank.get_balance(6, "b", 4)            # None (merged away at 4)
bank.get_balance(7, "a", 3)            # 0
bank.get_balance(8, "a", 0)            # None (not created yet)
```

The tests ask for 50,000 historical balances of an account with 50,000 changes.
""",
        },
    ],
    "discussion": [
        "Balances are plain integers here. What changes when amounts are money in several currencies, and why must you avoid floats?",
        "top_spenders scans every account. If it were called on every request with millions of accounts, what would you maintain incrementally (a sorted structure, a bounded heap), and what does an update cost?",
        "Payments run lazily when the next call arrives. How would a real system schedule them, and how do you make sure a payment runs exactly once after a crash?",
        "The balance history grows forever. How would you bound it (snapshots plus a transaction log, retention windows) and still answer get_balance?",
        "Two transfers on the same accounts arrive concurrently. How do you avoid lost updates and deadlocks?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `heapq.nsmallest(n, items, key=lambda kv: (-kv[1], kv[0]))` gives "largest total, then smallest id" without sorting everything.
- `collections.deque` with `popleft()` is a FIFO queue; `itertools.count(1)` hands out 1, 2, 3, ...
- A `@dataclass` with a mutable `status` field keeps a payment's state in one object you can reach from a dict and a queue.
- `bisect.bisect_right(times, t)` finds the last change at or before `t` in a sorted list of times.
- `dict.pop(key)` removes and returns in one step, handy when folding one account into another.
""",
    "starter": '''class Bank:
    def __init__(self) -> None:
        pass

    def create_account(self, timestamp: int, account_id: str) -> bool:
        pass

    def deposit(self, timestamp: int, account_id: str, amount: int) -> int | None:
        pass

    def transfer(self, timestamp: int, source: str, target: str, amount: int) -> int | None:
        pass
''',
    "solution": BANK_SOLUTION,
    "editorial": [
        """
**Idea:** a dict from account id to balance; validate everything before changing anything.

**Steps:** `create_account` checks `in` and stores 0. `deposit` returns `None` for an
unknown id, else adds and returns the new balance. `transfer` rejects `source == target`,
unknown ids and `balance < amount` in one guard, then debits, credits and returns the
source's balance.

**Complexity:** O(1) per call.

**Pitfalls:** debiting before checking the target exists (money vanishes); `<=` instead of
`<` in the funds check, which rejects moving the whole balance; allowing a self-transfer;
returning the target's balance; keeping accounts in a list and scanning it.
""",
        """
**Idea:** keep a running outgoing total per account, updated on every successful transfer,
and rank only when asked.

**Steps:** maintain `outgoing[account]`, created at 0 with the account. `top_spenders` uses
`heapq.nsmallest(n, outgoing.items(), key=lambda kv: (-kv[1], kv[0]))` (or a full `sorted`
with the same key) and formats each as `f"{account}({total})"`.

**Complexity:** O(A log n) per call for A accounts.

**Pitfalls:** recomputing totals from a transaction log on every call; counting failed
transfers or incoming money; sorting ids descending along with totals (`reverse=True` on the
tuple flips both); leaving out accounts with a total of 0.
""",
        """
**Idea:** this is an event simulation: pending payments wait in a queue, and every call first
drains the payments that have come due.

**Steps:** `pay` builds a payment record with `due = timestamp + 86_400_000`, numbers it
from a global `itertools.count(1)`, and appends it to a `deque`. Because every payment waits
the same time, creation order is due order, so a helper pops from the left while
`queue[0].due <= timestamp`. Execute (debit, add to outgoing) or mark skipped. Call that helper
first in **every** public method.

**Complexity:** amortized O(1) per payment.

**Pitfalls:** processing after the call's own work; scanning all payments per call;
consuming an id on a failed `pay`; returning another account's payment status.
""",
        """
**Idea:** merging is bookkeeping across every structure you own; history is an append-only
list of `(time, balance)` per account id, queried with binary search.

**Steps:** record `(timestamp, balance)` whenever a balance changes, with `None` meaning "no
account". Merge: add `b`'s balance and outgoing to `a`, reassign `b`'s payments, remove `b`,
record both. Record executed payments at their **due** time. `get_balance`:
`i = bisect_right(times, time_at)`, return `balances[i - 1]` or `None`.

**Complexity:** O(log h) per query.

**Pitfalls:** forgetting to move pending payments; leaving `b` in `top_spenders`; recording
a payment at processing time; scanning history linearly.
""",
    ],
    "tests": [
        # ---------------------------------------------------------------- level 1
        T(1, """
            bank = Bank()
            result = [bank.create_account(1, "a"), bank.create_account(2, "a"), bank.create_account(3, "A"),
                      bank.deposit(4, "a", 100), bank.deposit(5, "a", 25), bank.deposit(6, "zz", 5)]
        """, [True, False, True, 100, 125, None], label="create, duplicate id, case-sensitive ids, deposits"),
        T(1, """
            bank = Bank()
            bank.create_account(1, "a")
            bank.create_account(2, "b")
            bank.deposit(3, "a", 100)
            result = [bank.transfer(4, "a", "b", 30), bank.deposit(5, "b", 1), bank.deposit(6, "a", 1)]
        """, [70, 31, 71], label="transfer returns the source's new balance; target is credited"),
        T(1, """
            bank = Bank()
            bank.create_account(1, "a")
            bank.create_account(2, "b")
            bank.deposit(3, "a", 50)
            result = [bank.transfer(4, "a", "zz", 10), bank.transfer(5, "zz", "a", 10), bank.transfer(6, "a", "a", 10),
                      bank.transfer(7, "a", "b", 51), bank.deposit(8, "a", 1), bank.deposit(9, "b", 1)]
        """, [None, None, None, None, 51, 1], label="invalid transfers return None and change nothing"),
        T(1, """
            bank = Bank()
            bank.create_account(1, "a")
            bank.create_account(2, "b")
            bank.deposit(3, "a", 40)
            result = [bank.transfer(4, "a", "b", 40), bank.transfer(5, "a", "b", 1)]
        """, [0, None], label="transferring the whole balance is allowed"),
        T(1, """
            bank = Bank()
            for i in range(1000):
                bank.create_account(i + 1, f"a{i}")
            t = 1000
            for i in range(100_000):
                t += 1
                bank.deposit(t, f"a{i % 1000}", 10)
            for i in range(50_000):
                t += 1
                bank.transfer(t, f"a{i % 1000}", f"a{(i + 1) % 1000}", 7)
            result = [bank.deposit(t + 1, "a0", 1), bank.deposit(t + 2, "a999", 1)]
        """, [1001, 1001], label="150,000 operations over 1,000 accounts", time_limit_ms=2000),
        # ---------------------------------------------------------------- level 2
        T(2, """
            bank = Bank()
            for t, acc in enumerate(["a", "b", "c"], 1):
                bank.create_account(t, acc)
                bank.deposit(t + 10, acc, 100)
            bank.transfer(20, "a", "b", 10)
            bank.transfer(21, "c", "a", 50)
            bank.transfer(22, "a", "c", 15)
            result = [bank.top_spenders(30, 2), bank.top_spenders(31, 3)]
        """, [["c(50)", "a(25)"], ["c(50)", "a(25)", "b(0)"]], label="ranked by outgoing total, formatted acc(total)"),
        T(2, """
            bank = Bank()
            for t, acc in enumerate(["d", "b", "c", "a"], 1):
                bank.create_account(t, acc)
                bank.deposit(t + 10, acc, 100)
            bank.transfer(20, "d", "a", 5)
            bank.transfer(21, "b", "a", 5)
            result = [bank.top_spenders(30, 3), bank.top_spenders(31, 10)]
        """, [["b(5)", "d(5)", "a(0)"], ["b(5)", "d(5)", "a(0)", "c(0)"]],
          label="ties by account id ascending; n larger than the number of accounts"),
        T(2, """
            bank = Bank()
            bank.create_account(1, "a")
            bank.create_account(2, "b")
            bank.deposit(3, "a", 10)
            bank.deposit(4, "b", 1000)
            bank.transfer(5, "a", "b", 11)
            bank.transfer(6, "a", "a", 5)
            bank.transfer(7, "a", "zz", 5)
            bank.transfer(8, "a", "b", 4)
            result = bank.top_spenders(9, 2)
        """, ["a(4)", "b(0)"], label="deposits, incoming money and failed transfers don't count"),
        T(2, """
            result = Bank().top_spenders(1, 3)
        """, [], label="no accounts"),
        T(2, """
            bank = Bank()
            for i in range(500):
                bank.create_account(i + 1, f"acc{i:03d}")
            t = 500
            for i in range(500):
                t += 1
                bank.deposit(t, f"acc{i:03d}", 1_000_000)
            for i in range(20_000):
                t += 1
                bank.transfer(t, f"acc{i % 500:03d}", f"acc{(i * 7 + 1) % 500:03d}", i % 500 + 1)
                if i % 20 == 0:
                    bank.top_spenders(t, 3)
            result = bank.top_spenders(t + 1, 3)
        """, ["acc499(20000)", "acc498(19960)", "acc497(19920)"],
          label="1,000 top_spenders calls among 20,000 transfers: keep running totals", time_limit_ms=2000),
        # ---------------------------------------------------------------- level 3
        T(3, """
            bank = Bank()
            bank.create_account(1, "a")
            bank.create_account(2, "b")
            result = [bank.pay(3, "a", 5), bank.pay(4, "zz", 5), bank.pay(5, "b", 5), bank.pay(6, "a", 5)]
        """, ["payment1", None, "payment2", "payment3"], label="ids are global; a failed pay uses no number"),
        T(3, """
            DAY = 86_400_000
            bank = Bank()
            bank.create_account(1, "a")
            bank.deposit(2, "a", 500)
            pid = bank.pay(10, "a", 200)
            result = [pid, bank.get_payment_status(10 + DAY - 1, "a", pid), bank.deposit(10 + DAY, "a", 1),
                      bank.get_payment_status(10 + DAY + 1, "a", pid)]
        """, ["payment1", "pending", 301, "executed"], label="a payment runs at exactly timestamp + one day"),
        T(3, """
            DAY = 86_400_000
            bank = Bank()
            bank.create_account(1, "a")
            bank.deposit(2, "a", 50)
            pid = bank.pay(3, "a", 100)
            result = [bank.deposit(3 + DAY, "a", 60), bank.get_payment_status(4 + DAY, "a", pid)]
        """, [110, "skipped"], label="due payments run before the call at the same timestamp"),
        T(3, """
            DAY = 86_400_000
            bank = Bank()
            bank.create_account(1, "a")
            bank.deposit(2, "a", 10)
            pid = bank.pay(3, "a", 100)
            result = [bank.deposit(3 + DAY + 1, "a", 1000), bank.get_payment_status(3 + DAY + 2, "a", pid),
                      bank.deposit(3 + 3 * DAY, "a", 1)]
        """, [1010, "skipped", 1011], label="insufficient funds: skipped, never retried"),
        T(3, """
            DAY = 86_400_000
            bank = Bank()
            bank.create_account(1, "a")
            bank.deposit(2, "a", 100)
            p1 = bank.pay(3, "a", 70)
            p2 = bank.pay(4, "a", 50)
            result = [bank.deposit(4 + DAY + 5, "a", 1), bank.get_payment_status(4 + DAY + 6, "a", p1),
                      bank.get_payment_status(4 + DAY + 7, "a", p2)]
        """, [31, "executed", "skipped"], label="several due payments run in creation order"),
        T(3, """
            DAY = 86_400_000
            bank = Bank()
            bank.create_account(1, "a")
            bank.create_account(2, "b")
            bank.deposit(3, "a", 100)
            bank.deposit(4, "b", 100)
            bank.transfer(5, "b", "a", 30)
            bank.pay(6, "a", 50)
            bank.pay(7, "b", 1000)
            result = [bank.top_spenders(8, 2), bank.top_spenders(6 + DAY, 2), bank.top_spenders(8 + DAY, 2)]
        """, [["b(30)", "a(0)"], ["a(50)", "b(30)"], ["a(50)", "b(30)"]],
          label="executed payments count as outgoing; skipped ones don't"),
        T(3, """
            bank = Bank()
            bank.create_account(1, "a")
            bank.create_account(2, "b")
            bank.deposit(3, "a", 10)
            pid = bank.pay(4, "a", 5)
            result = [bank.get_payment_status(5, "b", pid), bank.get_payment_status(6, "a", "payment9"),
                      bank.get_payment_status(7, "zz", pid), bank.get_payment_status(8, "a", pid)]
        """, [None, None, None, "pending"], label="status: wrong account, unknown id, unknown account"),
        T(3, """
            from collections import Counter
            DAY = 86_400_000
            bank = Bank()
            bank.create_account(1, "a")
            bank.deposit(2, "a", 30_000)
            ids = [bank.pay(3 + i, "a", 1) for i in range(50_000)]
            statuses = Counter(bank.get_payment_status(3 + DAY + i, "a", pid) for i, pid in enumerate(ids))
            result = [statuses["executed"], statuses["skipped"], bank.deposit(3 + 2 * DAY, "a", 1)]
        """, [30_000, 20_000, 1], label="50,000 payments: a queue, not a scan per call", time_limit_ms=2000),
        # ---------------------------------------------------------------- level 4
        T(4, """
            bank = Bank()
            bank.create_account(1, "a")
            bank.create_account(2, "b")
            bank.create_account(3, "c")
            bank.deposit(4, "a", 100)
            bank.deposit(5, "b", 50)
            bank.transfer(6, "b", "a", 20)
            bank.transfer(7, "a", "c", 5)
            result = [bank.merge_accounts(8, "a", "b"), bank.deposit(9, "b", 1),
                      bank.top_spenders(10, 5), bank.transfer(11, "a", "b", 1)]
        """, [145, None, ["a(25)", "c(0)"], None], label="merge adds balance and outgoing; b is gone"),
        T(4, """
            bank = Bank()
            bank.create_account(1, "a")
            bank.deposit(2, "a", 100)
            result = [bank.merge_accounts(3, "a", "a"), bank.merge_accounts(4, "a", "zz"),
                      bank.merge_accounts(5, "zz", "a"), bank.deposit(6, "a", 1)]
        """, [None, None, None, 101], label="merging an account with itself or an unknown one returns None"),
        T(4, """
            DAY = 86_400_000
            bank = Bank()
            bank.create_account(1, "a")
            bank.create_account(2, "b")
            bank.deposit(3, "a", 10)
            bank.deposit(4, "b", 100)
            pid = bank.pay(5, "b", 80)
            result = [bank.merge_accounts(6, "a", "b"), bank.get_payment_status(7, "b", pid),
                      bank.get_payment_status(8, "a", pid), bank.deposit(5 + DAY, "a", 1),
                      bank.get_payment_status(6 + DAY, "a", pid), bank.top_spenders(7 + DAY, 1)]
        """, [110, None, "pending", 31, "executed", ["a(80)"]], label="b's pending payments move to a"),
        T(4, """
            bank = Bank()
            bank.create_account(10, "a")
            bank.deposit(20, "a", 100)
            bank.create_account(25, "b")
            bank.transfer(30, "a", "b", 40)
            result = [bank.get_balance(40, "a", 5), bank.get_balance(41, "a", 10), bank.get_balance(42, "a", 19),
                      bank.get_balance(43, "a", 20), bank.get_balance(44, "a", 29), bank.get_balance(45, "a", 30),
                      bank.get_balance(46, "b", 30), bank.get_balance(47, "b", 24), bank.get_balance(48, "zz", 30)]
        """, [None, 0, 0, 100, 100, 60, 40, None, None], label="balance history: before creation, at and between changes"),
        T(4, """
            bank = Bank()
            bank.create_account(1, "a")
            bank.create_account(2, "b")
            bank.deposit(3, "b", 70)
            out = [bank.merge_accounts(4, "a", "b"), bank.get_balance(5, "b", 3), bank.get_balance(6, "b", 4),
                   bank.get_balance(7, "b", 6), bank.get_balance(8, "a", 4), bank.get_balance(9, "a", 3)]
            out += [bank.create_account(10, "b"), bank.get_balance(11, "b", 10), bank.get_balance(12, "b", 7)]
            result = out
        """, [70, 70, None, None, 70, 0, True, 0, None], label="a merged account reports None after the merge; its id can be reused"),
        T(4, """
            DAY = 86_400_000
            bank = Bank()
            bank.create_account(1, "a")
            bank.deposit(2, "a", 100)
            bank.pay(10, "a", 30)
            result = [bank.get_balance(10 + DAY + 1000, "a", 10 + DAY - 1), bank.get_balance(10 + DAY + 1001, "a", 10 + DAY),
                      bank.get_balance(10 + DAY + 1002, "a", 10 + DAY + 500)]
        """, [100, 70, 70], label="a payment changes the balance at its due time, even if no call happened then"),
        T(4, """
            bank = Bank()
            bank.create_account(1, "a")
            for i in range(50_000):
                bank.deposit(2 + i, "a", 2)
            total = sum(bank.get_balance(100_000 + q, "a", 2 + q) for q in range(50_000))
            result = [total, bank.get_balance(200_000, "a", 1), bank.get_balance(200_001, "a", 0)]
        """, [2_500_050_000, 0, None], label="50,000 history queries: binary search, not a scan", time_limit_ms=2000),
    ],
}


PROBLEMS = [DB, BANK]
