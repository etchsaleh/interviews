"""Multi-level progressive rounds: one system, extended over 4 levels in about 90 minutes.

The format used by many applied-AI and product companies: a single class grows level by
level, each level adding requirements on top of the last. Tests are cumulative (later
levels must not break earlier ones) and run in script mode: each snippet sees the
solution's names plus `tmpdir`, and stores its answer in `result`.
"""
from problems.multipart import T


# ============================================================== cloud storage
FILES_SOLUTION = '''import heapq
from dataclasses import dataclass, field

ADMIN = "admin"


@dataclass
class User:
    capacity: int
    used: int = 0
    files: set[str] = field(default_factory=set)

    @property
    def remaining(self) -> int:
        return self.capacity - self.used


class CloudStorage:
    def __init__(self) -> None:
        self.sizes: dict[str, int] = {}               # name -> size, for every file
        self.owners: dict[str, str] = {}              # name -> owning user id ("admin" for level 1)
        self.users: dict[str, User] = {}              # regular users only; "admin" has no record
        self.backups: dict[str, dict[str, int]] = {}  # user id -> {name: size}

    # ---------------------------------------------------------------- level 1
    def add_file(self, name: str, size: int) -> bool:
        if name in self.sizes:
            return False
        self._store(ADMIN, name, size)
        return True

    def get_file_size(self, name: str) -> int | None:
        return self.sizes.get(name)

    def delete_file(self, name: str) -> int | None:
        if name not in self.sizes:
            return None
        size = self.sizes.pop(name)
        if user := self.users.get(self.owners.pop(name)):
            user.used -= size
            user.files.discard(name)
        return size

    def _store(self, owner: str, name: str, size: int) -> None:
        self.sizes[name] = size
        self.owners[name] = owner
        if user := self.users.get(owner):
            user.used += size
            user.files.add(name)

    # ---------------------------------------------------------------- level 2
    def get_n_largest(self, prefix: str, n: int) -> list[str]:
        matching = ((-size, name) for name, size in self.sizes.items() if name.startswith(prefix))
        return [f"{name}({-neg_size})" for neg_size, name in heapq.nsmallest(n, matching)]

    # ---------------------------------------------------------------- level 3
    def add_user(self, user_id: str, capacity: int) -> bool:
        if user_id == ADMIN or user_id in self.users:
            return False
        self.users[user_id] = User(capacity)
        return True

    def add_file_by(self, user_id: str, name: str, size: int) -> int | None:
        user = self.users.get(user_id)
        if user is None or name in self.sizes or size > user.remaining:
            return None
        self._store(user_id, name, size)
        return user.remaining

    def merge_user(self, user_id_1: str, user_id_2: str) -> int | None:
        if user_id_1 == user_id_2 or user_id_1 not in self.users or user_id_2 not in self.users:
            return None
        target, merged = self.users[user_id_1], self.users.pop(user_id_2)
        for name in merged.files:
            self.owners[name] = user_id_1
        target.files |= merged.files
        target.used += merged.used
        target.capacity += merged.capacity
        self.backups.pop(user_id_2, None)
        return target.remaining

    # ---------------------------------------------------------------- level 4
    def backup_user(self, user_id: str) -> int | None:
        user = self.users.get(user_id)
        if user is None:
            return None
        self.backups[user_id] = {name: self.sizes[name] for name in user.files}
        return len(self.backups[user_id])

    def restore_user(self, user_id: str) -> int | None:
        user = self.users.get(user_id)
        if user is None:
            return None
        for name in list(user.files):
            self.delete_file(name)
        restored = 0
        for name, size in self.backups.get(user_id, {}).items():
            if name not in self.sizes:  # skip names now owned by another user (or admin)
                self._store(user_id, name, size)
                restored += 1
        return restored
'''

FILES = {
    "id": "ml-cloud-storage",
    "title": "Cloud Storage (4 levels)",
    "difficulty": "Hard",
    "category": "Multi-level",
    "tags": ["design", "hash maps", "heaps", "simulation", "progressive"],
    "entry": "CloudStorage",
    "mode": "script",
    "target_minutes": 90,
    "timeout": 25,
    "description": """
You're building the storage layer of a small file-hosting service, one level at a time.
Each level adds methods to the same `CloudStorage` class; earlier levels must keep
working. Budget about 90 minutes for all four.

General rules:

- File names are case-sensitive strings and are matched exactly. A name is unique across
  the **whole** storage, whoever owns the file.
- Sizes are non-negative integers. A zero-byte file still exists.
- Methods are called one at a time; there are no timestamps in this system.
- Invalid operations never raise: they return `False` or `None` as each level states.
""",
    "parts": [
        {
            "title": "Level 1: files",
            "description": """
```python
def add_file(self, name: str, size: int) -> bool: ...
def get_file_size(self, name: str) -> int | None: ...
def delete_file(self, name: str) -> int | None: ...
```

- `add_file` stores a new file and returns `True`. If the name already exists it returns
  `False` and changes nothing (the old size is kept).
- `get_file_size` returns the size, or `None` if there is no such file.
- `delete_file` removes the file and returns its size, or `None` if there is no such file.

```python
s = CloudStorage()
s.add_file("docs/a.txt", 10)    # True
s.add_file("docs/a.txt", 99)    # False: the name is taken, the size stays 10
s.get_file_size("docs/a.txt")   # 10
s.get_file_size("nope")         # None
s.delete_file("docs/a.txt")     # 10
s.delete_file("docs/a.txt")     # None
```

The service holds hundreds of thousands of files; every call here should be O(1).
""",
        },
        {
            "title": "Level 2: largest files",
            "description": """
```python
def get_n_largest(self, prefix: str, n: int) -> list[str]: ...
```

- Consider the files whose name **starts with** `prefix` (a plain, case-sensitive string
  prefix; `""` matches every file).
- Return them formatted as `"name(size)"`, largest size first; equal sizes are ordered by
  name ascending (plain string comparison).
- Return at most `n` entries (fewer if fewer match). Return `[]` when nothing matches or
  `n <= 0`.

```python
s.add_file("a.txt", 10); s.add_file("b.txt", 20); s.add_file("dir/c", 20); s.add_file("dir/d", 5)
s.get_n_largest("", 3)      # ["b.txt(20)", "dir/c(20)", "a.txt(10)"]
s.get_n_largest("dir", 5)   # ["dir/c(20)", "dir/d(5)"]
s.get_n_largest("x", 5)     # []
```

The storage holds tens of thousands of files and a dashboard calls this often with narrow
prefixes.
""",
        },
        {
            "title": "Level 3: users and capacity",
            "description": """
```python
def add_user(self, user_id: str, capacity: int) -> bool: ...
def add_file_by(self, user_id: str, name: str, size: int) -> int | None: ...
def merge_user(self, user_id_1: str, user_id_2: str) -> int | None: ...
```

- Every file has an owner. Files added with level-1 `add_file` belong to the built-in user
  `"admin"`, which has unlimited capacity. `"admin"` can't be created, merged, or used with
  `add_file_by` (those calls return `False` / `None`).
- A user's **remaining capacity** is `capacity` minus the total size of the files it owns.
- `add_user` returns `True`, or `False` if the id already exists.
- `add_file_by` adds a file owned by `user_id` and returns the remaining capacity after
  adding it. It returns `None` (and changes nothing) if the user doesn't exist, the name is
  taken by anyone, or `size` is larger than the remaining capacity. Filling a user exactly
  to capacity is allowed (returns `0`).
- `delete_file` (level 1) works on any file and frees the space of its owner.
- `merge_user` moves every file of `user_id_2` to `user_id_1` and adds `user_id_2`'s
  capacity to `user_id_1`'s (so `user_id_1`'s remaining capacity grows by `user_id_2`'s
  remaining capacity). `user_id_2` is removed; its id can be added again later. Returns
  `user_id_1`'s new remaining capacity, or `None` if the ids are equal or either user
  doesn't exist.
- `get_n_largest` still covers every file, whoever owns it.

```python
s = CloudStorage()
s.add_user("ann", 100)               # True
s.add_file_by("ann", "a/1", 30)      # 70
s.add_file_by("ann", "a/2", 80)      # None: only 70 left
s.add_file_by("ann", "a/2", 70)      # 0
s.add_user("bob", 50)                # True
s.add_file_by("bob", "b/1", 20)      # 30
s.merge_user("ann", "bob")           # 30: capacity 150, used 120
s.add_file_by("bob", "x", 1)         # None: bob no longer exists
```
""",
        },
        {
            "title": "Level 4: backup and restore",
            "description": """
```python
def backup_user(self, user_id: str) -> int | None: ...
def restore_user(self, user_id: str) -> int | None: ...
```

- `backup_user` saves a snapshot of the names and sizes of the files the user owns right
  now, replacing any previous backup of that user, and returns the number of files in it
  (`0` is fine). Later changes to the user's files don't change the backup.
- `restore_user` deletes every file the user owns now, then re-creates each backed-up file
  with its **backed-up** size. A backed-up name that is now owned by someone else (another
  user or `"admin"`) is skipped. Returns the number of files restored. The backup is kept,
  so it can be restored again.
- Restoring a user that has no backup deletes all of its files and returns `0`.
- The user's capacity doesn't change. (Capacity never shrinks, so restored files always fit.)
- Both return `None` for an unknown user (or `"admin"`).
- `merge_user(user_id_1, user_id_2)` discards `user_id_2`'s backup. `user_id_1`'s backup is
  unchanged (it still describes `user_id_1`'s files from before the merge).

```python
s = CloudStorage()
s.add_user("ann", 100)
s.add_file_by("ann", "f1", 10); s.add_file_by("ann", "f2", 20)
s.backup_user("ann")              # 2
s.delete_file("f1"); s.add_file_by("ann", "f3", 30)
s.add_file("f1", 7)               # True: admin now owns "f1"
s.restore_user("ann")             # 1: "f2" comes back, "f3" is gone, "f1" is skipped
s.get_file_size("f1")             # 7 (still admin's)
```
""",
        },
    ],
    "discussion": [
        "`get_n_largest` scans every file. How would you make it fast when it's called thousands of times a second with narrow prefixes (sorted names plus `bisect`, a trie with per-node top-k)? What do adds and deletes cost then?",
        "`merge_user` is O(files of the merged user). When does that matter, and how could ownership be stored so a merge is O(1)?",
        "Backups are full copies. How would you store them incrementally (copy-on-write, a change log), and what would a restore cost?",
        "Two requests add the same name at the same moment from different threads. Where are the races in this class, and how would you fix them?",
        "How would you persist this so it survives a restart, and keep the in-memory indexes consistent with disk?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference) §6, §9, §13.

- `d.get(name)` returns `None` for a missing key; `d.pop(name, None)` removes and returns the value.
- `name.startswith(prefix)` is the prefix test (`prefix in name` is a substring test).
- `heapq.nsmallest(n, iterable)` keeps only `n` items. Tuples compare element by element, so `(-size, name)` sorts by size descending, then name ascending.
- `@dataclass class User: capacity: int; files: set[str] = field(default_factory=set)` is a small record; add a `@property` for derived values.
- A dict comprehension `{k: d[k] for k in keys}` makes an independent copy; `a |= b` merges sets.
- Watch truthiness: `0` is falsy, so `if size:` and `x or None` mishandle zero-byte files.
""",
    "starter": '''class CloudStorage:
    def __init__(self) -> None:
        pass

    def add_file(self, name: str, size: int) -> bool:
        pass

    def get_file_size(self, name: str) -> int | None:
        pass

    def delete_file(self, name: str) -> int | None:
        pass
''',
    "solution": FILES_SOLUTION,
    "editorial": [
        """
**Idea:** a dict from name to size gives O(1) add, lookup and delete. Keep it the single
source of truth for which names exist.

**Steps:** `add_file`: return `False` if `name in self.sizes`, otherwise store it and return
`True`. `get_file_size`: `self.sizes.get(name)`. `delete_file`: `self.sizes.pop(name, None)`.

**Complexity:** O(1) per call, so 100,000 adds, lookups and deletes take a fraction of a second.

**Pitfalls:** keeping files in a list and scanning it (O(n) per call, quadratic overall);
overwriting the size on a duplicate add; `return self.sizes.get(name) or None` or
`if size:`, which turn a zero-byte file into "missing".
""",
        """
**Idea:** filter first, then take the top `n`. Only matching files need ordering, and only
`n` of them need to come out.

**Steps:** generate `(-size, name)` for each name that `startswith(prefix)`, and call
`heapq.nsmallest(n, ...)`: tuples compare element by element, so that is largest size
first, ties by name ascending. Format with `f"{name}({size})"`. `nsmallest` already returns
`[]` for `n <= 0` or an empty input.

**Complexity:** O(N log n) per call for N files, instead of O(N log N) for sorting everything.

**Pitfalls:** sorting every file and then filtering (the 50,000-file test times out);
`prefix in name` instead of `startswith`; sorting by `(size, name)` with `reverse=True`,
which orders ties by name descending.
""",
        """
**Idea:** record an owner for every file and, per user, the capacity, bytes used and set of
names, so every check is O(1) and nothing is recomputed by scanning.

**Steps:** a `User` dataclass with `capacity`, `used`, `files` and a `remaining` property.
Level-1 files get owner `"admin"`, which has no `User` record. `add_file_by` checks that the
user exists, that the name is free everywhere, and `size <= remaining`. `delete_file`
subtracts from its owner's `used`. `merge_user` re-points each of the second user's files,
adds its `used` and `capacity` to the first user, and pops it.

**Complexity:** O(1) per add or delete; a merge is O(files moved).

**Pitfalls:** `size < remaining` (rejects filling to exactly 0); forgetting that level-1
`delete_file` must free the owner's space; letting `"admin"` be created or merged.
""",
        """
**Idea:** a backup is a frozen `{name: size}` copy of the user's files. A restore is "delete
everything I own, then add back whatever names are still free".

**Steps:** `backup_user` stores `{name: self.sizes[name] for name in user.files}`, a new
dict. `restore_user` deletes each owned file through the normal delete path (so `used`
stays right), then re-adds the backed-up files whose names aren't in `self.sizes`. No
backup behaves like an empty one: delete everything, return 0. `merge_user` drops the
merged user's backup.

**Pitfalls:** saving a reference to the live set, so the "backup" changes with the user;
restoring current sizes instead of backed-up ones; skipping names the user itself owns
(delete first, then check); leaving a merged user's backup behind, so a new user with the
same id inherits it.
""",
    ],
    "tests": [
        # ------------------------------------------------------------ level 1
        T(1, """
            s = CloudStorage()
            result = [s.add_file("a.txt", 10), s.add_file("b.txt", 20), s.add_file("a.txt", 99),
                      s.get_file_size("a.txt"), s.get_file_size("b.txt"), s.get_file_size("c.txt")]
        """, [True, True, False, 10, 20, None], label="add, duplicate add keeps the old size, get"),
        T(1, """
            s = CloudStorage()
            s.add_file("a", 5)
            result = [s.delete_file("a"), s.get_file_size("a"), s.delete_file("a"), s.add_file("a", 7), s.get_file_size("a")]
        """, [5, None, None, True, 7], label="delete returns the size; the name can be reused"),
        T(1, """
            s = CloudStorage()
            result = [s.delete_file("missing"), s.get_file_size("missing")]
        """, [None, None], label="deleting a missing file"),
        T(1, """
            s = CloudStorage()
            result = [s.add_file("empty", 0), s.get_file_size("empty"), s.add_file("empty", 3), s.delete_file("empty"),
                      s.get_file_size("empty")]
        """, [True, 0, False, 0, None], label="a zero-byte file exists"),
        T(1, """
            s = CloudStorage()
            result = [s.add_file("A.txt", 1), s.add_file("a.txt", 2), s.get_file_size("A.txt"), s.get_file_size("a.txt"),
                      s.get_file_size("a.txt ")]
        """, [True, True, 1, 2, None], label="names are exact and case-sensitive"),
        T(1, """
            s = CloudStorage()
            added = sum(s.add_file(f"f{i}", i) for i in range(100_000))
            dupes = sum(s.add_file(f"f{i}", 0) for i in range(0, 100_000, 2))
            total = sum(s.get_file_size(f"f{i}") for i in range(100_000))
            deleted = sum(s.delete_file(f"f{i}") for i in range(0, 100_000, 3))
            result = [added, dupes, total, deleted, s.get_file_size("f3"), s.get_file_size("f4")]
        """, [100_000, 0, 4_999_950_000, 1_666_683_333, None, 4],
          label="100,000 files: O(1) per call", time_limit_ms=2000),
        # ------------------------------------------------------------ level 2
        T(2, """
            s = CloudStorage()
            for name, size in [("a.txt", 10), ("b.txt", 20), ("dir/c", 20), ("dir/d", 5)]:
                s.add_file(name, size)
            result = [s.get_n_largest("", 3), s.get_n_largest("dir", 5)]
        """, [["b.txt(20)", "dir/c(20)", "a.txt(10)"], ["dir/c(20)", "dir/d(5)"]], label="example; size ties by name"),
        T(2, """
            s = CloudStorage()
            for name, size in [("dir/a", 3), ("dir/b", 9), ("directory.txt", 4), ("mydir/x", 100), ("Dir/z", 50)]:
                s.add_file(name, size)
            result = [s.get_n_largest("dir", 10), s.get_n_largest("dir/", 1)]
        """, [["dir/b(9)", "directory.txt(4)", "dir/a(3)"], ["dir/b(9)"]],
          label="a prefix, not a substring; case-sensitive; n larger than the matches"),
        T(2, """
            s = CloudStorage()
            r = [s.get_n_largest("", 5)]
            s.add_file("a", 1)
            r += [s.get_n_largest("zzz", 5), s.get_n_largest("a", 0), s.get_n_largest("a", -1)]
            result = r
        """, [[], [], [], []], label="empty storage, prefix matches nothing, n <= 0"),
        T(2, """
            s = CloudStorage()
            for name in ["b", "a", "c", "ab"]:
                s.add_file(name, 5)
            s.add_file("z", 0)
            result = [s.get_n_largest("", 3), s.get_n_largest("", 10)]
        """, [["a(5)", "ab(5)", "b(5)"], ["a(5)", "ab(5)", "b(5)", "c(5)", "z(0)"]], label="all sizes equal: name ascending"),
        T(2, """
            s = CloudStorage()
            s.add_file("x", 10); s.add_file("y", 20); s.add_file("a.txt", 1); s.add_file("a.txt.bak", 2)
            s.delete_file("y"); s.add_file("y", 1)
            result = [s.get_n_largest("", 5), s.get_n_largest("a.txt", 2)]
        """, [["x(10)", "a.txt.bak(2)", "a.txt(1)", "y(1)"], ["a.txt.bak(2)", "a.txt(1)"]],
          label="deleted and re-added files; a prefix equal to a whole name"),
        T(2, """
            s = CloudStorage()
            for i in range(50_000):
                s.add_file(f"user{i % 500}/doc{i}.txt", (i * 7919) % 10_007)
            answers = [s.get_n_largest(f"user{k}/", 2) for k in range(0, 500, 8)]
            result = [len(answers), answers[0], answers[-1], s.get_n_largest("user7/doc4", 1)]
        """, [63, ["user0/doc26000.txt(9982)", "user0/doc24500.txt(9791)"],
              ["user496/doc11996.txt(9880)", "user496/doc37996.txt(9855)"], ["user7/doc4007.txt(9243)"]],
          label="50,000 files, 63 narrow queries: filter before sorting", time_limit_ms=2000),
        # ------------------------------------------------------------ level 3
        T(3, """
            s = CloudStorage()
            result = [s.add_user("ann", 100), s.add_user("ann", 50), s.add_file_by("ann", "a/1", 30),
                      s.add_file_by("ann", "a/2", 80), s.add_file_by("ann", "a/2", 70), s.add_file_by("bob", "b/1", 1)]
        """, [True, False, 70, None, 0, None], label="capacity exactly reached; unknown user"),
        T(3, """
            s = CloudStorage()
            s.add_user("ann", 50); s.add_file("shared", 10)
            result = [s.add_file_by("ann", "shared", 1), s.add_file_by("ann", "a/1", 50), s.add_file("a/1", 5),
                      s.add_file_by("ann", "a/2", 1), s.delete_file("a/1"), s.add_file_by("ann", "a/2", 20),
                      s.get_file_size("a/1")]
        """, [None, 0, False, None, 50, 30, None], label="names are global; delete_file frees the owner's space"),
        T(3, """
            s = CloudStorage()
            s.add_user("ann", 40); s.add_file_by("ann", "a/1", 30)
            result = [s.add_user("admin", 10), s.add_file("big", 10**12), s.add_file_by("admin", "x", 1),
                      s.get_n_largest("", 5), s.add_file_by("ann", "z", 10), s.add_file_by("ann", "zero", 0)]
        """, [False, True, None, ["big(1000000000000)", "a/1(30)"], 0, 0], label="admin is unlimited and reserved"),
        T(3, """
            s = CloudStorage()
            s.add_user("a", 100); s.add_user("b", 50)
            s.add_file_by("a", "a1", 60); s.add_file_by("b", "b1", 20)
            r = [s.merge_user("a", "b")]
            r += [s.add_file_by("b", "x", 1), s.add_file_by("a", "big", 70), s.delete_file("b1"),
                  s.add_file_by("a", "y", 20), s.add_user("b", 5), s.add_file_by("b", "b2", 5)]
            result = r
        """, [70, None, 0, 20, 0, True, 0], label="merge moves files and capacity; the merged id is free again"),
        T(3, """
            s = CloudStorage()
            s.add_user("a", 100)
            result = [s.merge_user("a", "a"), s.merge_user("a", "ghost"), s.merge_user("ghost", "a"),
                      s.merge_user("admin", "a"), s.merge_user("a", "admin"), s.add_file_by("a", "f", 10)]
        """, [None, None, None, None, None, 90], label="invalid merges change nothing"),
        T(3, """
            s = CloudStorage()
            s.add_user("a", 10); s.add_user("b", 10); s.add_user("c", 10)
            s.add_file_by("b", "b1", 10); s.add_file_by("c", "c1", 4)
            r = [s.merge_user("b", "c"), s.merge_user("a", "b"), s.delete_file("c1"), s.add_file_by("a", "n", 20)]
            result = r
        """, [6, 16, 4, 0], label="chained merges"),
        # ------------------------------------------------------------ level 4
        T(4, """
            s = CloudStorage()
            s.add_user("a", 100)
            s.add_file_by("a", "f1", 10); s.add_file_by("a", "f2", 20)
            r = [s.backup_user("a")]
            s.delete_file("f1"); s.add_file_by("a", "f3", 30); s.add_file_by("a", "f2x", 1)
            r += [s.restore_user("a"), s.get_file_size("f1"), s.get_file_size("f3"), s.get_file_size("f2x"),
                  s.add_file_by("a", "g", 70)]
            result = r
        """, [2, 2, 10, None, None, 0], label="restore brings back the snapshot and frees the rest"),
        T(4, """
            s = CloudStorage()
            s.add_user("a", 100)
            s.add_file_by("a", "f1", 10); s.add_file_by("a", "f2", 20)
            result = [s.restore_user("a"), s.get_file_size("f1"), s.add_file_by("a", "h", 100),
                      s.restore_user("ghost"), s.backup_user("ghost"), s.backup_user("admin")]
        """, [0, None, 0, None, None, None], label="restore with no backup deletes everything; unknown users"),
        T(4, """
            s = CloudStorage()
            s.add_user("a", 100); s.add_user("b", 100)
            s.add_file_by("a", "f1", 10); s.add_file_by("a", "f2", 20); s.add_file_by("a", "f3", 30)
            r = [s.backup_user("a")]
            s.delete_file("f1"); s.delete_file("f2")
            s.add_file_by("b", "f1", 5); s.add_file("f2", 7)
            r += [s.restore_user("a"), s.get_file_size("f1"), s.get_file_size("f2"), s.get_file_size("f3"),
                  s.add_file_by("a", "big", 70)]
            result = r
        """, [3, 1, 5, 7, 30, 0], label="names now owned by others (user or admin) are skipped"),
        T(4, """
            s = CloudStorage()
            s.add_user("a", 100)
            s.add_file_by("a", "x", 1)
            r = [s.backup_user("a")]
            s.add_file_by("a", "y", 2)
            r += [s.backup_user("a")]
            s.delete_file("x"); s.delete_file("y")
            r += [s.restore_user("a"), s.restore_user("a"), s.get_n_largest("", 5)]
            s.add_user("e", 5)
            r += [s.backup_user("e"), s.add_file_by("e", "e1", 5), s.restore_user("e"), s.get_file_size("e1")]
            result = r
        """, [1, 2, 2, 2, ["y(2)", "x(1)"], 0, 0, 0, None],
          label="a new backup replaces the old one; restoring twice; an empty backup"),
        T(4, """
            s = CloudStorage()
            s.add_user("a", 100)
            s.add_file_by("a", "f1", 10)
            s.backup_user("a")
            s.delete_file("f1")
            result = [s.add_file_by("a", "f1", 50), s.restore_user("a"), s.get_file_size("f1"),
                      s.add_file_by("a", "rest", 91), s.add_file_by("a", "rest", 90)]
        """, [50, 1, 10, None, 0], label="restore uses the backed-up size, not the current one"),
        T(4, """
            s = CloudStorage()
            s.add_user("a", 100); s.add_user("b", 50)
            s.add_file_by("a", "fa", 10)
            r = [s.backup_user("a")]
            s.add_file_by("b", "fb", 20)
            r += [s.backup_user("b"), s.merge_user("a", "b"), s.restore_user("a"), s.get_file_size("fb"),
                  s.get_file_size("fa"), s.add_user("b", 1), s.restore_user("b"), s.add_file_by("a", "big", 140)]
            result = r
        """, [1, 1, 120, 1, None, 10, True, 0, 0],
          label="merge discards the merged user's backup and keeps capacity"),
    ],
}


# ================================================================== job queue
JOBS_SOLUTION = '''import heapq
import itertools
from collections import Counter, defaultdict
from dataclasses import dataclass

STATS = ("queued", "running", "done", "dead")
NO_LIMIT = float("inf")


@dataclass
class Job:
    job_id: str
    priority: int
    tenant: str
    state: str = "queued"  # queued | running | done | dead | cancelled
    seq: int = 0           # enqueue order; a retry gets a fresh one (the back of its priority)
    failures: int = 0
    started: int = 0


class JobQueue:
    def __init__(self, max_retries: int = 2, timeout_ms: int | None = None) -> None:
        self.max_retries = max_retries
        self.timeout_ms = timeout_ms
        self.jobs: dict[str, Job] = {}
        self.queues: defaultdict[str, list] = defaultdict(list)  # tenant -> heap of (-priority, seq, job_id)
        self.ready: list = []                # heap of (-priority, seq, job_id, tenant): heads of tenants with room
        self.listed: dict[str, tuple] = {}   # tenant -> its head that is currently in self.ready
        self.limits: dict[str, int] = {}
        self.running: Counter[str] = Counter()
        self.deadlines: list = []            # heap of (deadline, started, job_id)
        self.dead: list[str] = []
        self.counts: Counter[str] = Counter()
        self.seq = itertools.count()

    # ---------------------------------------------------------------- public API
    def submit(self, timestamp: int, job_id: str, priority: int, tenant: str = "default") -> bool:
        self._expire(timestamp)
        if job_id in self.jobs:
            return False
        job = self.jobs[job_id] = Job(job_id, priority, tenant)
        self.counts["queued"] += 1
        self._enqueue(job)
        return True

    def next_job(self, timestamp: int) -> str | None:
        self._expire(timestamp)
        while self.ready:
            neg_priority, seq, job_id, tenant = heapq.heappop(self.ready)
            if self.listed.get(tenant) != (neg_priority, seq, job_id):
                continue  # stale: the tenant's head changed or it ran out of room
            del self.listed[tenant]
            heapq.heappop(self.queues[tenant])  # the listed entry is always the tenant's head
            job = self.jobs[job_id]
            self._set_state(job, "running")
            job.started = timestamp
            self.running[tenant] += 1
            if self.timeout_ms is not None:
                heapq.heappush(self.deadlines, (timestamp + self.timeout_ms, timestamp, job_id))
            self._refresh(tenant)
            return job_id
        return None

    def cancel(self, timestamp: int, job_id: str) -> bool:
        self._expire(timestamp)
        job = self.jobs.get(job_id)
        if job is None or job.state != "queued":
            return False
        self._set_state(job, "cancelled")
        self._refresh(job.tenant)
        return True

    def complete(self, timestamp: int, job_id: str, ok: bool) -> bool:
        self._expire(timestamp)
        job = self.jobs.get(job_id)
        if job is None or job.state != "running":
            return False
        self._finish(job, ok)
        return True

    def get_dead_letters(self, timestamp: int) -> list[str]:
        self._expire(timestamp)
        return list(self.dead)

    def set_limit(self, timestamp: int, tenant: str, n: int) -> None:
        self._expire(timestamp)
        self.limits[tenant] = n
        self._refresh(tenant)

    def stats(self, timestamp: int) -> dict[str, int]:
        self._expire(timestamp)
        return {state: self.counts[state] for state in STATS}

    # ---------------------------------------------------------------- internals
    def _set_state(self, job: Job, state: str) -> None:
        self.counts[job.state] -= 1
        self.counts[state] += 1
        job.state = state

    def _enqueue(self, job: Job) -> None:
        job.seq = next(self.seq)
        heapq.heappush(self.queues[job.tenant], (-job.priority, job.seq, job.job_id))
        self._refresh(job.tenant)

    def _finish(self, job: Job, ok: bool) -> None:
        self.running[job.tenant] -= 1
        if ok:
            self._set_state(job, "done")
        else:
            job.failures += 1
            if job.failures <= self.max_retries:
                self._set_state(job, "queued")
                self._enqueue(job)
            else:
                self._set_state(job, "dead")
                self.dead.append(job.job_id)
        self._refresh(job.tenant)

    def _is_live(self, entry: tuple) -> bool:
        job = self.jobs[entry[2]]
        return job.state == "queued" and job.seq == entry[1]

    def _refresh(self, tenant: str) -> None:
        """Keep the tenant's live head in self.ready exactly when the tenant has room."""
        queue = self.queues[tenant]
        while queue and not self._is_live(queue[0]):
            heapq.heappop(queue)
        if queue and self.running[tenant] < self.limits.get(tenant, NO_LIMIT):
            if self.listed.get(tenant) != queue[0]:
                self.listed[tenant] = queue[0]
                heapq.heappush(self.ready, (*queue[0], tenant))
        else:
            self.listed.pop(tenant, None)

    def _expire(self, timestamp: int) -> None:
        """Fail every running job whose deadline has passed, earliest deadline first."""
        while self.deadlines and self.deadlines[0][0] <= timestamp:
            _, started, job_id = heapq.heappop(self.deadlines)
            job = self.jobs[job_id]
            if job.state == "running" and job.started == started:
                self._finish(job, ok=False)
'''

JOBS = {
    "id": "ml-job-queue",
    "title": "LLM Batch Job Queue (4 levels)",
    "difficulty": "Hard",
    "category": "Multi-level",
    "tags": ["design", "heaps", "lazy deletion", "scheduling", "progressive"],
    "entry": "JobQueue",
    "mode": "script",
    "target_minutes": 90,
    "timeout": 25,
    "description": """
You're building the scheduler behind an LLM batch API: customers submit prompts as jobs,
a pool of workers asks for the next job, runs it, and reports back. Each level adds
methods or rules to the same `JobQueue` class; earlier levels must keep working. Budget
about 90 minutes for all four.

General rules:

- Every method takes an integer `timestamp` (milliseconds) as its first argument.
  Timestamps are **strictly increasing** across all calls on one queue.
- Job ids are unique strings: an id that was ever submitted (whatever happened to it
  since) can't be submitted again.
- A larger `priority` number is more urgent. Priorities may be zero or negative.
- Invalid operations never raise: they return `False` or `None` as each level states.
""",
    "parts": [
        {
            "title": "Level 1: a priority queue",
            "description": """
```python
def submit(self, timestamp: int, job_id: str, priority: int) -> bool: ...
def next_job(self, timestamp: int) -> str | None: ...
def cancel(self, timestamp: int, job_id: str) -> bool: ...
```

- `submit` queues a job and returns `True`, or returns `False` if the id was ever used.
- `next_job` hands out the queued job with the **highest priority**; among equal
  priorities, the one submitted **earliest**. The job is now running (it leaves the queue)
  and its id is returned. Returns `None` if nothing is queued.
- `cancel` removes a **queued** job and returns `True`. It returns `False` for an unknown
  id or a job that isn't queued (already running, or already cancelled); a running job is
  not affected.

```python
q = JobQueue()
q.submit(1, "a", 1)     # True
q.submit(2, "b", 5)     # True
q.submit(3, "c", 5)     # True
q.submit(4, "b", 9)     # False: "b" already exists
q.next_job(5)           # "b" (priority 5, submitted before "c")
q.cancel(6, "c")        # True
q.cancel(7, "b")        # False: "b" is running
q.next_job(8)           # "a"
q.next_job(9)           # None
```

A batch can be 100,000 jobs, so `next_job` must not look at every queued job.
""",
        },
        {
            "title": "Level 2: completion, retries, dead letters",
            "description": """
```python
def __init__(self, max_retries: int = 2) -> None: ...
def complete(self, timestamp: int, job_id: str, ok: bool) -> bool: ...
def get_dead_letters(self, timestamp: int) -> list[str]: ...
```

- `complete` reports the result of a **running** job and returns `True`; for any other job
  (unknown, queued, finished, cancelled) it returns `False` and changes nothing.
- `ok=True`: the job is done.
- `ok=False`: the job's failure count goes up by one. If it has now failed at most
  `max_retries` times, it is queued again with its **original priority**, at the **back**
  of that priority: exactly as if it had been submitted at this timestamp. Otherwise it is
  dead. So a job runs at most `1 + max_retries` times.
- A re-queued job is an ordinary queued job: `cancel` works on it, and a cancelled job never
  becomes dead.
- `get_dead_letters` returns the dead job ids in the order they died, as a new list.

```python
q = JobQueue(max_retries=1)
q.submit(1, "a", 5); q.submit(2, "b", 5)
q.next_job(3)               # "a"
q.complete(4, "a", False)   # True: first failure, "a" goes behind "b"
q.next_job(5)               # "b"
q.next_job(6)               # "a"
q.complete(7, "a", False)   # True: second failure is more than max_retries, "a" is dead
q.complete(8, "a", True)    # False: "a" isn't running
q.get_dead_letters(9)       # ["a"]
```
""",
        },
        {
            "title": "Level 3: per-tenant concurrency limits",
            "description": """
```python
def submit(self, timestamp: int, job_id: str, priority: int, tenant: str = "default") -> bool: ...
def set_limit(self, timestamp: int, tenant: str, n: int) -> None: ...
```

- Every job belongs to a tenant (a customer). A tenant with no limit is unlimited.
- `set_limit` sets the maximum number of that tenant's jobs that may be **running** at
  once. `n` may be `0` (the tenant is paused), and may be lower than the number already
  running: running jobs keep running, but none start until the count is below the limit.
- `next_job` returns the best job by the level-1 order **among tenants below their limit**.
  Jobs of a tenant at its limit are skipped but **keep their place**: once the tenant has
  room again, they compete in the normal order (priority, then submit or re-queue time).
- A job stops counting toward its tenant's limit when it completes (either way). A retry is
  a queued job of the same tenant.

```python
q = JobQueue()
q.set_limit(1, "acme", 1)
q.submit(2, "a1", 9, "acme"); q.submit(3, "a2", 9, "acme"); q.submit(4, "z1", 1, "zeta")
q.next_job(5)               # "a1"
q.next_job(6)               # "z1": acme already has 1 running, so "a2" waits
q.next_job(7)               # None
q.complete(8, "a1", True)   # True
q.next_job(9)               # "a2"
```

One tenant may have 50,000 jobs waiting behind its limit; `next_job` must not walk past
them on every call.
""",
        },
        {
            "title": "Level 4: timeouts and stats",
            "description": """
```python
def __init__(self, max_retries: int = 2, timeout_ms: int | None = None) -> None: ...
def stats(self, timestamp: int) -> dict[str, int]: ...
```

- A job's run **starts** at the timestamp of the `next_job` call that returned it. If it is
  still running at `start + timeout_ms`, it **times out** (the boundary is inclusive).
- Timeouts are applied at the **start of every method call** (all of them, including
  `submit`, `cancel`, `stats` and `get_dead_letters`) whose timestamp is
  `>= start + timeout_ms`; then the call itself runs. So `complete` at exactly
  `start + timeout_ms` is too late and returns `False`, and `next_job` may hand out a job
  that timed out (and was re-queued) during that same call.
- A timeout is a failure: the same retry and dead-letter rules as `complete(..., False)`,
  and it frees the tenant's slot.
- When one call finds several timed-out jobs, they are processed in order of their deadline,
  earliest first. That decides their order when re-queued and in the dead letters.
- `timeout_ms=None` (the default) means jobs never time out.
- `stats` returns `{"queued": ..., "running": ..., "done": ..., "dead": ...}`, counting
  jobs by their current state. Cancelled jobs are not counted.

```python
q = JobQueue(max_retries=0, timeout_ms=100)
q.submit(0, "a", 1); q.submit(1, "b", 1)
q.next_job(10)                # "a", times out at 110
q.next_job(20)                # "b", times out at 120
q.complete(109, "a", True)    # True: just in time
q.complete(120, "b", True)    # False: "b" timed out at 120 and is dead
q.stats(121)                  # {"queued": 0, "running": 0, "done": 1, "dead": 1}
```
""",
        },
    ],
    "discussion": [
        "Workers crash without calling `complete`. Besides timeouts, how do real queues handle this (visibility timeouts, leases, heartbeats)?",
        "A `complete` can arrive from a worker whose attempt already timed out and was handed to another worker. How would you stop the stale result from counting (attempt ids, fencing tokens)?",
        "A low-priority job can wait forever. How would you add aging, or fairness between tenants beyond a hard limit?",
        "Failed calls to a rate-limited LLM API are retried immediately here. Where would you add exponential backoff with jitter, and how does that change `next_job`?",
        "How would you run this across several machines while keeping priority order and per-tenant limits correct?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference) §8, §9, §11, §13.

- `heapq` is a min-heap on a plain list: push `(-priority, seq, job_id)` so the most urgent, earliest job comes out first (tuples compare element by element).
- `itertools.count()` gives an increasing sequence number: `seq = next(self.seq)`.
- Lazy deletion: instead of removing an entry from the middle of a heap, mark the job and skip stale entries when they reach the top.
- `collections.Counter` defaults missing keys to 0: handy for running counts per tenant and job counts per state.
- `@dataclass class Job:` for the per-job record; `float("inf")` stands in for "no limit".
""",
    "starter": '''class JobQueue:
    def __init__(self) -> None:
        pass

    def submit(self, timestamp: int, job_id: str, priority: int) -> bool:
        pass

    def next_job(self, timestamp: int) -> str | None:
        pass

    def cancel(self, timestamp: int, job_id: str) -> bool:
        pass
''',
    "solution": JOBS_SOLUTION,
    "editorial": [
        """
**Idea:** a heap ordered by `(-priority, seq)`, where `seq` is an increasing counter, yields
"highest priority, then earliest" in O(log n).

**Steps:** keep `jobs[job_id]` with a state (`queued`, `running`, `cancelled`). `submit`
pushes `(-priority, seq, job_id)`. `cancel` only flips the state (lazy deletion).
`next_job` pops until the top entry's job is still queued, marks it running and returns it.

**Complexity:** O(log n) amortized per call: each entry is pushed once and popped once.

**Pitfalls:** `max()` over a list or re-sorting on every `next_job` (the 60,000-job test
times out); `list.remove` on cancel (O(n)); pushing `priority` instead of `-priority` into
a min-heap; letting a cancelled id be submitted again.
""",
        """
**Idea:** a retry is a fresh enqueue with the same priority and a new `seq`, which puts it
behind everything already waiting at that priority, with no special ordering code.

**Steps:** `complete` returns `False` unless the job is running. On success mark it done.
On failure increment `failures`; if `failures <= max_retries`, push it again with a new
`seq`, otherwise mark it dead and append its id to `self.dead`. `get_dead_letters` returns
`list(self.dead)`.

**Pitfalls:** re-pushing with the original `seq`, so the retry jumps to the front;
an off-by-one on retries (a job runs `1 + max_retries` times, not `max_retries`); accepting
`complete` for a queued job; returning the internal list, which callers can then mutate.
""",
        """
**Idea:** one heap per tenant, plus a global heap holding the current head of each tenant
that has room. `next_job` pops the global heap, so blocked tenants cost nothing and their
jobs never move.

**Steps:** keep a running `Counter` per tenant. After anything that touches a tenant
(submit, cancel, start, finish, `set_limit`), refresh it: drop stale entries from the top of
its heap; if it's below its limit, make sure its head is listed in the global heap,
otherwise unlist it. When popping the global heap, skip entries that aren't the tenant's
listed head.

**Complexity:** O(log n) amortized per call.

**Pitfalls:** popping blocked jobs and pushing them back (O(blocked) per call; the
50,000-blocked-job test times out); `running > limit` instead of `>=`; a retry that forgets
its tenant.
""",
        """
**Idea:** a min-heap of `(deadline, started, job_id)`. At the start of every method, pop each
entry with `deadline <= timestamp` and treat it as a failed `complete`, in heap order.

**Steps:** `next_job` records `job.started` and pushes `timestamp + timeout_ms`. An entry is
stale if its job is no longer running or `job.started` differs (it finished, or failed and
restarted). Send timeouts through the same failure path as `complete(..., False)`, so
retries, dead letters and tenant slots stay consistent. Keep a `Counter` of jobs per state
for `stats`.

**Complexity:** O(log n) per timeout; `stats` is O(1).

**Pitfalls:** `<` instead of `<=` (the boundary test); checking timeouts only in `next_job`
(a `submit` can arrive first and change the order); scanning every running job on every
call (the 50,000-job test); counting cancelled jobs.
""",
    ],
    "tests": [
        # ------------------------------------------------------------ level 1
        T(1, """
            q = JobQueue()
            r = [q.submit(1, "a", 1), q.submit(2, "b", 5), q.submit(3, "c", 5), q.submit(4, "d", 3)]
            r += [q.next_job(t) for t in range(5, 10)]
            result = r
        """, [True, True, True, True, "b", "c", "d", "a", None], label="priority first, then submit order"),
        T(1, """
            q = JobQueue()
            result = [q.submit(1, "x", 1), q.submit(2, "x", 9), q.next_job(3), q.submit(4, "x", 1), q.next_job(5)]
        """, [True, False, "x", False, None], label="ids are never reused"),
        T(1, """
            q = JobQueue()
            q.submit(1, "a", 3); q.submit(2, "b", 2); q.submit(3, "c", 1)
            result = [q.cancel(4, "b"), q.cancel(5, "b"), q.cancel(6, "nope"), q.next_job(7), q.cancel(8, "a"),
                      q.next_job(9), q.next_job(10), q.submit(11, "b", 1)]
        """, [True, False, False, "a", False, "c", None, False], label="cancel: queued only; running jobs are unaffected"),
        T(1, """
            q = JobQueue()
            q.submit(1, "low", -5); q.submit(2, "zero", 0)
            r = [q.next_job(3)]
            q.submit(4, "high", 7); q.submit(5, "neg", -1)
            r += [q.next_job(6), q.next_job(7), q.next_job(8), q.next_job(9)]
            result = r
        """, ["zero", "high", "neg", "low", None], label="late urgent jobs jump ahead; negative priorities"),
        T(1, """
            q = JobQueue()
            r = [q.next_job(1)]
            q.submit(2, "a", 5); q.submit(3, "b", 5); q.submit(4, "c", 5)
            r += [q.cancel(5, "a"), q.cancel(6, "c"), q.next_job(7), q.next_job(8)]
            result = r
        """, [None, True, True, "b", None], label="empty queue; cancelling the head and the tail"),
        T(1, """
            q = JobQueue()
            n = 60_000
            for i in range(n):
                q.submit(i, f"j{i}", (i * 7919) % 1000)
            order = [q.next_job(n + i) for i in range(n + 1)]
            expected = [f"j{i}" for i in sorted(range(n), key=lambda i: (-((i * 7919) % 1000), i))] + [None]
            result = [len(order), order[:3], order == expected]
        """, [60_001, ["j321", "j1321", "j2321"], True],
          label="60,000 jobs drained: O(log n) per next_job", time_limit_ms=2000),
        # ------------------------------------------------------------ level 2
        T(2, """
            q = JobQueue()
            q.submit(1, "a", 1); q.submit(2, "b", 1)
            result = [q.complete(3, "a", True), q.next_job(4), q.complete(5, "a", True), q.complete(6, "a", True),
                      q.complete(7, "zzz", False), q.get_dead_letters(8)]
        """, [False, "a", True, False, False, []], label="complete only works on running jobs"),
        T(2, """
            q = JobQueue()
            q.submit(1, "a", 5); q.submit(2, "b", 5); q.submit(3, "c", 1)
            r = [q.next_job(4), q.complete(5, "a", False), q.submit(6, "d", 5)]
            r += [q.next_job(t) for t in (7, 8, 9, 10, 11)]
            result = r
        """, ["a", True, True, "b", "a", "d", "c", None], label="a retry goes to the back of its priority"),
        T(2, """
            q = JobQueue()
            q.submit(1, "hi", 9); q.submit(2, "lo", 1)
            result = [q.next_job(3), q.complete(4, "hi", False), q.next_job(5), q.complete(6, "hi", True), q.next_job(7)]
        """, ["hi", True, "hi", True, "lo"], label="a retry keeps its priority"),
        T(2, """
            q = JobQueue()
            q.submit(1, "a", 1)
            runs, t = [], 2
            for _ in range(4):
                job = q.next_job(t)
                t += 1
                runs.append(job)
                if job:
                    q.complete(t, job, False)
                    t += 1
            result = [runs, q.get_dead_letters(t)]
        """, [["a", "a", "a", None], ["a"]], label="default max_retries=2: three runs, then dead"),
        T(2, """
            q = JobQueue(max_retries=0)
            for i, j in enumerate("xyz"):
                q.submit(i, j, 1)
            r = [q.next_job(10), q.next_job(11), q.next_job(12)]
            r += [q.complete(13, "y", False), q.complete(14, "z", True), q.complete(15, "x", False),
                  q.get_dead_letters(16), q.next_job(17)]
            result = r
        """, ["x", "y", "z", True, True, True, ["y", "x"], None], label="dead letters in order of death"),
        T(2, """
            q = JobQueue(max_retries=1)
            q.submit(1, "a", 1)
            result = [q.next_job(2), q.complete(3, "a", False), q.cancel(4, "a"), q.next_job(5),
                      q.get_dead_letters(6), q.complete(7, "a", False), q.cancel(8, "a")]
        """, ["a", True, True, None, [], False, False], label="a re-queued job can be cancelled"),
        T(2, """
            q = JobQueue(max_retries=1)
            q.submit(1, "a", 1)
            q.next_job(2); q.complete(3, "a", False); q.next_job(4); q.complete(5, "a", False)
            dead = q.get_dead_letters(6)
            dead.append("tampered")
            result = q.get_dead_letters(7)
        """, ["a"], label="get_dead_letters returns a new list"),
        # ------------------------------------------------------------ level 3
        T(3, """
            q = JobQueue()
            q.set_limit(1, "acme", 1)
            q.submit(2, "a1", 9, "acme"); q.submit(3, "a2", 9, "acme"); q.submit(4, "z1", 1, "zeta")
            result = [q.next_job(5), q.next_job(6), q.next_job(7), q.complete(8, "a1", True), q.next_job(9), q.next_job(10)]
        """, ["a1", "z1", None, True, "a2", None], label="example: a tenant at its limit is skipped"),
        T(3, """
            q = JobQueue()
            q.set_limit(0, "A", 1)
            q.submit(1, "a", 5, "A"); q.submit(2, "b", 5, "A"); q.submit(3, "c", 5, "B"); q.submit(4, "d", 5, "B")
            r = [q.next_job(5), q.next_job(6)]
            q.complete(7, "a", True); q.submit(8, "e", 5, "B")
            r += [q.next_job(t) for t in (9, 10, 11, 12)]
            result = r
        """, ["a", "c", "b", "d", "e", None], label="skipped jobs keep their place"),
        T(3, """
            q = JobQueue()
            q.submit(1, "a", 1, "A"); q.set_limit(2, "A", 0)
            r = [q.next_job(3)]
            q.set_limit(4, "A", 2)
            q.submit(5, "b", 1, "A"); q.submit(6, "c", 1, "A")
            r += [q.next_job(7), q.next_job(8), q.next_job(9), q.complete(10, "a", True), q.next_job(11)]
            result = r
        """, [None, "a", "b", None, True, "c"], label="limit 0 pauses a tenant; raising it resumes"),
        T(3, """
            q = JobQueue()
            for i, j in enumerate(["a1", "a2", "a3", "a4"]):
                q.submit(i, j, 5, "A")
            q.submit(4, "b1", 1, "B")
            r = [q.next_job(5), q.next_job(6), q.next_job(7)]
            q.set_limit(8, "A", 2)
            r += [q.next_job(9)]
            q.complete(10, "a1", True)
            r += [q.next_job(11)]
            q.complete(12, "a2", True)
            r += [q.next_job(13)]
            result = r
        """, ["a1", "a2", "a3", "b1", None, "a4"], label="lowering a limit below the running count"),
        T(3, """
            q = JobQueue()
            q.set_limit(0, "A", 1)
            q.submit(1, "a", 5, "A"); q.submit(2, "b", 1, "B")
            result = [q.next_job(3), q.complete(4, "a", False), q.next_job(5), q.next_job(6), q.next_job(7)]
        """, ["a", True, "a", "b", None], label="a failure frees the slot; the retry keeps its tenant"),
        T(3, """
            q = JobQueue()
            q.set_limit(0, "A", 1)
            q.submit(1, "a1", 9, "A"); q.submit(2, "a2", 8, "A"); q.submit(3, "d1", 1); q.submit(4, "d2", 1)
            result = [q.next_job(5), q.next_job(6), q.cancel(7, "a2"), q.next_job(8), q.complete(9, "a1", True),
                      q.next_job(10)]
        """, ["a1", "d1", True, "d2", True, None], label="cancelling a skipped job; the default tenant is unlimited"),
        T(3, """
            q = JobQueue()
            q.set_limit(0, "big", 1)
            t = 1
            for i in range(50_000):
                q.submit(t, f"b{i}", 10, "big")
                t += 1
            for i in range(50_000):
                q.submit(t, f"s{i}", i % 10, f"t{i % 1000}")
                t += 1
            first = q.next_job(t)
            got = []
            while (job := q.next_job(t + 1 + len(got))) is not None:
                got.append(job)
            result = [first, len(got), got[:2], got[-1]]
        """, ["b0", 50_000, ["s9", "s19"], "s49990"],
          label="50,000 jobs blocked behind a limit: don't walk past them", time_limit_ms=2000),
        # ------------------------------------------------------------ level 4
        T(4, """
            q = JobQueue(max_retries=0, timeout_ms=100)
            q.submit(0, "a", 1); q.submit(1, "b", 1)
            result = [q.next_job(10), q.next_job(20), q.complete(109, "a", True), q.complete(120, "b", True),
                      q.stats(121), q.get_dead_letters(122)]
        """, ["a", "b", True, False, {"queued": 0, "running": 0, "done": 1, "dead": 1}, ["b"]],
          label="example: the timeout boundary is inclusive"),
        T(4, """
            q = JobQueue(max_retries=1, timeout_ms=50)
            q.submit(0, "a", 1)
            result = [q.next_job(1), q.next_job(51), q.next_job(100), q.next_job(101), q.get_dead_letters(102)]
        """, ["a", "a", None, None, ["a"]], label="timeouts retry, then dead; re-handed out in the same call"),
        T(4, """
            q = JobQueue(timeout_ms=100)
            q.submit(0, "a", 5); q.submit(1, "b", 5); q.submit(2, "c", 5)
            r = [q.next_job(10), q.next_job(20), q.next_job(30)]
            q.submit(40, "d", 5)
            r += [q.next_job(t) for t in (500, 501, 502, 503, 504)]
            result = r
        """, ["a", "b", "c", "d", "a", "b", "c", None], label="several timeouts in one call: deadline order"),
        T(4, """
            q = JobQueue(max_retries=0, timeout_ms=100)
            for i, j in enumerate(["x", "y", "z", "w"]):
                q.submit(i, j, 9 - i)
            r = [q.next_job(10), q.next_job(20), q.next_job(30), q.complete(40, "z", True), q.stats(50)]
            r += [q.stats(1000), q.get_dead_letters(1001)]
            result = r
        """, ["x", "y", "z", True, {"queued": 1, "running": 2, "done": 1, "dead": 0},
              {"queued": 1, "running": 0, "done": 1, "dead": 2}, ["x", "y"]], label="stats before and after timeouts"),
        T(4, """
            q = JobQueue()
            for i in range(5):
                q.submit(i, f"j{i}", 1)
            q.cancel(5, "j4")
            result = [q.next_job(6), q.next_job(7), q.complete(8, "j0", True), q.stats(10**9)]
        """, ["j0", "j1", True, {"queued": 2, "running": 1, "done": 1, "dead": 0}],
          label="no timeout by default; cancelled jobs aren't counted"),
        T(4, """
            q = JobQueue(timeout_ms=100)
            q.set_limit(0, "A", 1)
            q.submit(1, "a", 5, "A"); q.submit(2, "b", 1, "A")
            result = [q.next_job(3), q.next_job(4), q.next_job(103), q.complete(104, "a", True), q.next_job(105)]
        """, ["a", None, "a", True, "b"], label="a timeout frees the tenant's slot"),
        T(4, """
            q = JobQueue(timeout_ms=10)
            q.submit(0, "a", 1)
            result = [q.next_job(1), q.submit(11, "b", 1), q.next_job(12), q.next_job(13)]
        """, ["a", True, "a", "b"], label="timeouts apply at the start of every call, including submit"),
        T(4, """
            q = JobQueue(timeout_ms=10**9)
            n = 50_000
            for i in range(n):
                q.submit(i, f"j{i}", 0)
            started = [q.next_job(n + i) for i in range(n)]
            for i in range(0, n, 2):
                q.complete(2 * n + i, f"j{i}", True)
            result = [started[0], started[-1], q.stats(3 * n), q.stats(10**9 + 2 * n)]
        """, ["j0", "j49999", {"queued": 0, "running": 25_000, "done": 25_000, "dead": 0},
              {"queued": 25_000, "running": 0, "done": 25_000, "dead": 0}],
          label="50,000 running jobs: don't scan them on every call", time_limit_ms=2000),
    ],
}


PROBLEMS = [FILES, JOBS]
