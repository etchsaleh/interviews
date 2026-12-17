"""Bloomberg questions from the late-2025 and 2026 reports: strings, trees, design and counting.

As in the other Bloomberg files, a rule a report leaves open is fixed in the statement, and the
statement says so. Where a report's notes are wrong or loose (the friend-request rule, the Todo
List's complexity claim), the editorial gives the correct version. Parts that go beyond what a
report describes are marked as the app's own follow-ups.
"""
import textwrap

from problems.multipart import T

CATEGORY = "Bloomberg"
EDITORIALS = {}
DISCUSSION_ANSWERS = {}


def _with(prefix, code):
    return textwrap.dedent(prefix).strip() + "\n\n\n" + textwrap.dedent(code).strip()


# ============================================================ todo list
TODO_SOLUTION = '''class TodoList:
    def __init__(self, check_todo):
        self.check_todo = check_todo     # the source of truth for done-state
        self.entries = {}                # id -> text; a dict keeps insertion order
        self.next_id = 1

    def add(self, entry: str) -> int:
        todo_id = self.next_id
        self.next_id += 1                # never reset, so a deleted id is never issued again
        self.entries[todo_id] = entry
        return todo_id

    def delete(self, todo_id: int) -> bool:
        return self.entries.pop(todo_id, None) is not None

    def get_all(self) -> list:
        return list(self.entries.values())

    def get_todo(self) -> list:
        return [text for todo_id, text in self.entries.items() if not self.check_todo(todo_id)]
'''

TODO = {
    "id": "bb-todo-list",
    "title": "Todo List (OOP Design)",
    "difficulty": "Easy",
    "category": CATEGORY,
    "stage": "Onsite",
    "tags": ["design", "class design", "hash map"],
    "entry": "TodoList",
    "mode": "script",
    "target_minutes": 20,
    "timeout": 30,
    "description": """
*Reported once from Bloomberg onsite coding, last in January 2026: a coding-flavoured design
round, graded on the layout of the class as much as on correctness. The report gives
`check_todo(id)` as an external helper; here it is passed to the constructor so the tests can
control it. The report leaves the id scheme open; the statement fixes it (ids start at 1).*

Build a small todo list. Whether an entry is **done** is not stored in your class: an external
helper `check_todo(todo_id) -> bool` returns True when that entry has been marked done
somewhere else, and it is the only source of truth. Your class owns adding, deleting and
listing, nothing else.

```python
class TodoList:
    def __init__(self, check_todo): ...
```

- Ids are integers starting at **1** and increasing by one per `add`. An id is **never reused**,
  even after its entry is deleted.
- Listings are in **insertion order**.
- Up to 200,000 entries; every operation except the two listings must be O(1).
""",
    "parts": [
        {
            "title": "Add, delete, list everything",
            "description": """
```python
def add(self, entry: str) -> int: ...          # returns the new id
def delete(self, todo_id: int) -> bool: ...    # False if there's no such (live) id
def get_all(self) -> list[str]: ...            # every live entry, done or not
```

```python
todos = TodoList(check_todo)
todos.add("buy milk")      # 1
todos.add("call bank")     # 2
todos.add("file taxes")    # 3
todos.delete(1)            # True
todos.delete(1)            # False: already gone
todos.add("book flights")  # 4, not 1
todos.get_all()            # ["call bank", "file taxes", "book flights"]
```

The same text can be added twice; each `add` is its own entry with its own id.
""",
        },
        {
            "title": "Pending entries",
            "description": """
```python
def get_todo(self) -> list[str]: ...           # live entries that are not done, in insertion order
```

```python
done = set()
todos = TodoList(lambda todo_id: todo_id in done)
todos.add("buy milk"); todos.add("call bank"); todos.add("file taxes")
done.add(2)
todos.get_todo()           # ["buy milk", "file taxes"]
done.discard(2)            # marked not done again, somewhere else
todos.get_todo()           # ["buy milk", "call bank", "file taxes"]
```

Done-state can change at any time between calls, so every `get_todo` must ask `check_todo`
afresh.
""",
        },
    ],
    "discussion": [
        "The report says get_todo should be O(n) in its *output* size. Is that achievable with this API? What would you need to make it so?",
        "Why does the id counter never reset, and what breaks if delete frees an id for reuse?",
        "Without an insertion-ordered dict (say, in C++), what structure gives O(1) add and delete and ordered iteration?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- A Python `dict` keeps insertion order (guaranteed since 3.7): it is Java's `LinkedHashMap`,
  with O(1) insert and delete.
- `d.pop(key, None)` removes and returns the value, or `None` when the key is missing: no
  `containsKey` first.
- A function is a value: store `check_todo` on `self` and call it as `self.check_todo(i)`;
  no `Predicate<Integer>` interface needed.
""",
    "starter": '''class TodoList:
    def __init__(self, check_todo):
        pass

    def add(self, entry: str) -> int:
        pass

    def delete(self, todo_id: int) -> bool:
        pass

    def get_all(self) -> list:
        pass

    def get_todo(self) -> list:
        pass
''',
    "solution": TODO_SOLUTION,
    "tests": [
        T(1, '''
            todos = TodoList(lambda todo_id: False)
            ids = [todos.add("buy milk"), todos.add("call bank"), todos.add("file taxes")]
            result = [ids, todos.delete(1), todos.delete(1), todos.add("book flights"), todos.get_all()]
        ''', [[1, 2, 3], True, False, 4, ["call bank", "file taxes", "book flights"]], label="example"),
        T(1, '''
            todos = TodoList(lambda todo_id: False)
            a, b = todos.add("same"), todos.add("same")
            result = [a, b, todos.delete(7), todos.delete(0), todos.delete(a), todos.get_all(), todos.delete(b), todos.get_all(), todos.add("x")]
        ''', [1, 2, False, False, True, ["same"], True, [], 3], label="duplicates; unknown ids; ids not reused after the list empties"),
        T(1, '''
            todos = TodoList(lambda todo_id: False)
            for i in range(200_000):
                todos.add(f"task {i}")
            for i in range(1, 200_001, 2):
                todos.delete(i)
            everything = todos.get_all()
            result = [len(everything), everything[:3], everything[-1], todos.add("new")]
        ''', [100_000, ["task 1", "task 3", "task 5"], "task 199999", 200_001],
          label="200,000 adds, 100,000 deletes", time_limit_ms=2000),
        T(2, '''
            done = set()
            todos = TodoList(lambda todo_id: todo_id in done)
            todos.add("buy milk"); todos.add("call bank"); todos.add("file taxes")
            done.add(2)
            first = todos.get_todo()
            done.discard(2)
            result = [first, todos.get_todo(), todos.get_all()]
        ''', [["buy milk", "file taxes"], ["buy milk", "call bank", "file taxes"], ["buy milk", "call bank", "file taxes"]],
          label="example: done-state changes between calls"),
        T(2, '''
            done = {1, 2, 3}
            todos = TodoList(lambda todo_id: todo_id in done)
            for text in "abcde":
                todos.add(text)
            todos.delete(4)
            before = todos.get_todo()
            done.clear()
            result = [before, todos.get_todo(), todos.get_all()]
        ''', [["e"], ["a", "b", "c", "e"], ["a", "b", "c", "e"]], label="deleted entries never listed; all done, then none"),
        T(2, '''
            done = set(range(1, 200_001, 3))
            todos = TodoList(lambda todo_id: todo_id in done)
            for i in range(200_000):
                todos.add(f"t{i}")
            for i in range(2, 200_001, 3):
                todos.delete(i)
            pending = todos.get_todo()
            result = [len(pending), pending[:2], len(todos.get_all())]
        ''', [66_666, ["t2", "t5"], 133_333], label="200,000 entries", time_limit_ms=2000),
    ],
}

EDITORIALS["bb-todo-list"] = [
    """
**What this part adds:** the container: ids, insertion order and O(1) add and delete.

**How to spot it:** "O(1) add and delete by id" plus "iterate in insertion order" is the
LinkedHashMap shape. In Python that's just a `dict`, which keeps insertion order.

**Brute force:** a list of `(id, text)` pairs. `add` is O(1), but `delete` has to find the id:
O(n) per delete, O(n^2) for the 100,000 deletes in the last test.

**Idea:** a dict from id to text, plus a counter for the next id.

**Walkthrough** (the example):

```text
add "buy milk"      next_id 1 -> 2   entries {1: buy milk}
add "call bank"     next_id 2 -> 3   entries {1: .., 2: call bank}
add "file taxes"    next_id 3 -> 4   entries {1: .., 2: .., 3: file taxes}
delete 1            True             entries {2: .., 3: ..}
delete 1            False            (pop with a default finds nothing)
add "book flights"  next_id 4 -> 5   id 4: the counter never goes back
get_all             [call bank, file taxes, book flights]
```

**Steps:**

1. `__init__`: keep `check_todo`, an empty dict and `next_id = 1`.
2. `add`: store under `next_id`, increment, return the old value.
3. `delete`: `self.entries.pop(todo_id, None) is not None`.
4. `get_all`: `list(self.entries.values())`.

**Complexity:** O(1) add and delete, O(n) for `get_all`, O(n) space.

**Pitfalls:**

- Using `len(self.entries) + 1` as the next id: after a delete it hands out a live id again.
- `delete` returning True for an unknown id, or raising `KeyError` (`del d[k]` on a missing key).
- Returning the dict's view (`self.entries.values()`) instead of a list: the caller sees later
  changes, and a test comparing to a list fails.
""",
    """
**What this part adds:** the pending view, computed from the external source of truth.

**Idea:** filter the live entries by `not check_todo(id)` at the moment of the call. Nothing
about done-state is stored, so nothing can go stale.

**Walkthrough** (the example): entries `{1: buy milk, 2: call bank, 3: file taxes}`, done
`{2}`. The filter asks about 1 (not done, keep), 2 (done, skip), 3 (keep): `[buy milk, file
taxes]`. After 2 is un-done, the next call asks again and keeps all three.

**Complexity:** O(n) per `get_todo` with one `check_todo` call per live entry.

**Pitfalls:**

- Caching done-state in the class (a `done` flag set the first time you ask): the second call
  in the example then returns the wrong list. The report's notes single this out: completion is
  fetched on demand.
- Keeping a separate "pending" list updated on `add`: it can't see changes made elsewhere.

**The report's complexity claim:** it says `get_todo` should be O(n) in its *output* size.
With only `check_todo(id)`, that isn't possible: you must ask about every live entry to find
the pending ones, so it is O(live entries), as the report's own notes later concede ("O(n)
worst case"). Output-sensitive pending lists need the done-state to push changes to you (a
callback when an entry is marked done), so you can keep a pending index. That's the discussion
to have, not code to write.

**Follow-ups:**

- An `update(id, text)` method: one dict assignment; the order doesn't change, because
  assigning to an existing key keeps its position.
- Many callers at once: one lock around each method, since `add` reads and bumps the counter.
- Paging (`get_all(offset, limit)`): with a dict you still walk from the start; an ordered
  structure with an index (or ids as a cursor: "everything after id 1234") avoids that.
""",
]

DISCUSSION_ANSWERS["bb-todo-list"] = [
    """Not with `check_todo(id)` alone. To know which entries are pending you have to ask about
each live one, so `get_todo` is O(live entries) however few are pending. The report's own
notes end up there too ("O(n) worst case").

Making it output-sensitive needs the done-state to come to you instead. For example, the
external system calls `on_done(id)` and `on_undone(id)`, and the class keeps a pending dict
alongside the main one. Then `get_todo` returns that dict's values, and every update is O(1).
The cost is a second copy of the state, which can drift if a notification is lost. That is the
staleness the interviewer warns about, now on purpose and with a reason.""",
    """Ids are handed to callers, who keep them. If `delete(5)` freed 5 for the next `add`, a
caller still holding the old 5 would delete or check the wrong entry: their `delete(5)` now
removes somebody else's new todo. The external `check_todo(5)` is worse: the done-state stored
elsewhere for the old entry now answers for the new one, so a fresh todo can show up as
already done.

A counter that only goes up makes every id unique for the life of the list. In Python the
integer never overflows; in Java a `long` counter is enough for any realistic lifetime.""",
    """A hash map from id to a node of a **doubly linked list**. The list holds the entries in
insertion order, and the map finds a node in O(1).

- `add`: append a node at the tail and put it in the map.
- `delete`: look the node up, unlink it using its `prev` and `next` pointers (O(1) because the
  list is doubly linked), then erase it from the map.
- Iteration walks the list from the head.

That is exactly how Java's `LinkedHashMap` (and Python's `dict`, which uses a compact
insertion-ordered layout) behave. In C++, `std::list` plus `std::unordered_map<int,
std::list<Entry>::iterator>` is the usual pair. Sentinel head and tail nodes remove the
empty-list special cases.""",
]
TODO["editorial"] = EDITORIALS["bb-todo-list"]
TODO["discussion_answers"] = DISCUSSION_ANSWERS["bb-todo-list"]


# ============================================================ atoi
ATOI_SOLUTION = '''INT_MAX = 2**31 - 1
INT_MIN = -2**31


def my_atoi(s: str) -> int:
    i, n = 0, len(s)
    while i < n and s[i] == " ":                # 1. leading spaces
        i += 1
    sign = 1
    if i < n and s[i] in "+-":                  # 2. one optional sign
        sign = -1 if s[i] == "-" else 1
        i += 1
    limit = INT_MAX if sign == 1 else -INT_MIN  # 2147483647 or 2147483648
    value = 0
    while i < n and "0" <= s[i] <= "9":         # 3. the digit run
        value = value * 10 + (ord(s[i]) - ord("0"))
        if value >= limit:                      # stop early: the rest can only be bigger
            return INT_MAX if sign == 1 else INT_MIN
        i += 1
    return sign * value
'''

ATOI_ORACLE = '''
import re as _re


def oracle(s):
    m = _re.match(r" *([+-]?)([0-9]+)", s)
    if not m:
        return 0
    v = int(m.group(2)) * (-1 if m.group(1) == "-" else 1)
    return max(-2**31, min(2**31 - 1, v))
'''

ATOI = {
    "id": "bb-atoi",
    "title": "String to Integer (atoi)",
    "difficulty": "Medium",
    "category": CATEGORY,
    "stage": "Phone screen",
    "tags": ["strings", "parsing"],
    "entry": "my_atoi",
    "mode": "script",
    "target_minutes": 20,
    "timeout": 30,
    "description": """
*Reported once from a Bloomberg phone screen, last in January 2026, as the warm-up; overflow
handling and naming the edge cases before coding are what's graded. This is LeetCode 8. The
report says "skip leading whitespace"; the statement fixes that to space characters only, as
LeetCode does.*

```python
def my_atoi(s: str) -> int: ...
```

Read an integer from the start of `s`:

1. Skip leading **space characters** (`" "` only).
2. Read one optional sign, `+` or `-`.
3. Read the run of digits `0`-`9` that follows; stop at the first non-digit. Anything after
   it is ignored.
4. If no digit was read, return 0. Otherwise apply the sign, and **clamp** the result to the
   signed 32-bit range: below `-2**31` returns `-2**31`, above `2**31 - 1` returns `2**31 - 1`.

`s` has up to 10,000 characters: letters, digits, spaces, `+`, `-` and `.`.

```python
my_atoi("42")                # 42
my_atoi("   -42")            # -42
my_atoi("4193 with words")   # 4193
my_atoi("words and 987")     # 0: the first non-space isn't a sign or digit
my_atoi("-91283472332")      # -2147483648: clamped
my_atoi("+1")                # 1
my_atoi("00000-42a1234")     # 0: the digits are 00000, then "-" stops them
```

Don't call `int()` on the digits: the interviewer wants the accumulation and the overflow
check written out, as you'd need them in a language whose integers overflow.
""",
    "parts": [
        {
            "title": "Parse and clamp",
            "description": """
Implement `my_atoi` as described above.

Name your edge cases before coding: an empty string, only spaces, a sign with no digits, two
signs, a space between the sign and the digits, leading zeros, a digit run that overflows
partway, and exactly `2**31 - 1` and `-2**31`.
""",
        },
    ],
    "discussion": [
        "Write the overflow check you'd use in Java, where the accumulator is an int. Why is INT_MIN the awkward side?",
        "Walk through '--1', '1 23', '+-2' and '   ' with your code. What does each return and why?",
        "How would you extend this to decimals like '-12.5e3'? Which new states does the parser need?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- Python ints never overflow, so the 32-bit limits are yours to enforce: compare against
  `2**31 - 1` and `-2**31` yourself.
- `str.isdigit()` is True for characters like `"²"` too; `"0" <= ch <= "9"` is the exact test.
- `ord(ch) - ord("0")` is Java's `ch - '0'`.
- Index with `while i < n` rather than `for ch in s`: you leave the loop at the first
  non-digit and keep the position.
""",
    "starter": '''def my_atoi(s: str) -> int:
    pass
''',
    "solution": ATOI_SOLUTION,
    "tests": [
        T(1, 'result = [my_atoi(s) for s in ["42", "   -42", "4193 with words", "words and 987", "-91283472332", "+1", "00000-42a1234"]]',
          [42, -42, 4193, 0, -2147483648, 1, 0], label="examples"),
        T(1, 'result = [my_atoi(s) for s in ["", "     ", "+", "-", "+-12", "--1", "- 1", "1 23", " +0 12", "3.99", ".5"]]',
          [0, 0, 0, 0, 0, 0, 0, 1, 0, 3, 0], label="empty; spaces only; lone signs; two signs; space after sign; stops at space or dot"),
        T(1, 'result = [my_atoi(s) for s in ["2147483647", "2147483648", "-2147483648", "-2147483649", "2147483646", "-2147483647"]]',
          [2147483647, 2147483647, -2147483648, -2147483648, 2147483646, -2147483647], label="the 32-bit boundaries"),
        T(1, 'result = [my_atoi(s) for s in ["  0000000000012345678", "-000000000000000000000001", "9223372036854775808", "-" + "9" * 9_000, "1" + "0" * 9_000 + "x"]]',
          [12345678, -1, 2147483647, -2147483648, 2147483647], label="leading zeros; 64-bit overflow; 9,000-digit runs"),
        T(1, _with(ATOI_ORACLE, """
            import random
            rng = random.Random(8)
            wrong = []
            for _ in range(3000):
                s = "".join(rng.choice("  +-0123456789a.") for _ in range(rng.randint(0, 14)))
                if my_atoi(s) != oracle(s):
                    wrong.append(s)
            result = wrong[:5]
        """), [], label="3,000 random strings against a reference"),
    ],
}

EDITORIALS["bb-atoi"] = [
    """
**How to spot it:** a "parse a number by hand" question is a small state machine: skip
spaces, read a sign, read digits, stop. The graded detail is overflow, so plan where the bound
check goes before writing the loop.

**Brute force:** in Python, slice out the digit run and call `int()`, then clamp. It is correct
(the tests' reference does exactly that) but skips the part the interviewer is asking about,
and on a 9,000-digit run it builds a huge integer for nothing.

**Idea:** one pass with an index. Accumulate `value = value * 10 + digit`, and compare
against the limit for this sign after each digit: `2**31 - 1` for positive numbers,
`2**31` for negative ones (their magnitude can be one bigger). As soon as `value` reaches the
limit, every later digit only makes it bigger, so the clamped answer is already known.

**Walkthrough** `"   -91283472332"`:

```text
skip 3 spaces                      i = 3
sign "-"                           sign -1, limit 2147483648
digits 9,1,2,8,3,4,7,2,3 -> value 912834723  (below the limit)
next digit 3 -> value 9128347233  >= limit: return -2147483648
```

**Steps:**

1. Advance `i` past spaces.
2. If `s[i]` is `+` or `-`, record the sign and advance once.
3. While `s[i]` is a digit: accumulate, and return the clamped bound when `value >= limit`.
4. Return `sign * value` (0 if no digit was read).

**Complexity:** O(n) time, O(1) space.

**Pitfalls:**

- Accepting a second sign (`"+-12"` must be 0) or spaces after the sign (`"- 1"` is 0).
- `strip()`: it removes tabs and newlines too, and the trailing side doesn't matter anyway.
- Using one limit for both signs: `-2147483648` is representable, `2147483648` is not.
- `isdigit()`: accepts superscripts, which `ord(ch) - 48` then turns into nonsense.

**Follow-ups:**

- The Java version, where the check must happen *before* the multiplication (discussion).
- Decimals and exponents: a bigger state machine (discussion).
- Reporting where parsing stopped (like C's `strtol` end pointer): return `(value, i)`.
""",
]

DISCUSSION_ANSWERS["bb-atoi"] = [
    """With an `int` accumulator, check before multiplying, because the multiply is what
overflows:

```java
int sign = 1, acc = 0;
// ... after the sign:
while (i < n && Character.isDigit(s.charAt(i))) {   // or c >= '0' && c <= '9'
    int d = s.charAt(i) - '0';
    if (acc > Integer.MAX_VALUE / 10 ||
        (acc == Integer.MAX_VALUE / 10 && d > Integer.MAX_VALUE % 10)) {
        return sign == 1 ? Integer.MAX_VALUE : Integer.MIN_VALUE;
    }
    acc = acc * 10 + d;
    i++;
}
return sign * acc;
```

`MAX_VALUE / 10` is 214748364 and `MAX_VALUE % 10` is 7. INT_MIN is awkward because its
magnitude, 2147483648, doesn't fit in a positive `int`. The check above clamps any magnitude
of 2147483648 or more. For a negative sign that clamped value (INT_MIN) happens to be the right
answer, so `"-2147483648"` comes out right without ever building +2147483648. The alternative
is to accumulate negatively (`acc = acc * 10 - d`, check against `MIN_VALUE`), which some
library implementations do.""",
    """- `"--1"`: one sign is read (`-`), then the next character is `-`, not a digit, so no
  digit is read: 0.
- `"1 23"`: the digit run is `1`, and the space ends it: 1. Embedded spaces are not skipped.
- `"+-2"`: sign `+`, then `-` is not a digit: 0.
- `"   "`: spaces are skipped, the string ends, nothing was read: 0.

Saying these out loud before coding is what the report means by "enumerating ambiguities".
Each is a rule you'd confirm with the interviewer: should `"--1"` be an error instead of 0? For
LeetCode's version, and for the C function this imitates, the answer is "stop and return what
you have", which is 0 here.""",
    """Add states after the integer digits: an optional `.` followed by fraction digits, then
an optional `e` or `E` with its own optional sign and digits. Each state says which characters
may come next and where to stop:

```text
START -> SIGN -> INT_DIGITS -> DOT -> FRAC_DIGITS -> EXP -> EXP_SIGN -> EXP_DIGITS
```

Questions to settle: is `".5"` valid (a fraction with no integer digits), and `"5."`? Does
`"1e"` parse as 1 (stop before the bare `e`) or fail? What happens on overflow (infinity, or
clamp)? Accumulating a float digit by digit loses precision. Real parsers keep the digits and
the exponent and convert once at the end (correctly rounded conversion is a hard problem of its
own), so in an interview, describe the states and hand the final conversion to the library.""",
]
ATOI["editorial"] = EDITORIALS["bb-atoi"]
ATOI["discussion_answers"] = DISCUSSION_ANSWERS["bb-atoi"]


# ============================================================ vertical order
VERTICAL_SOLUTION = '''from collections import defaultdict, deque


def vertical_order(root) -> list:
    if root is None:
        return []
    columns = defaultdict(list)
    low = high = 0
    queue = deque([(root, 0)])
    while queue:                                  # BFS: top-to-bottom, then left-to-right
        node, col = queue.popleft()
        columns[col].append(node.val)
        low, high = min(low, col), max(high, col)
        if node.left:
            queue.append((node.left, col - 1))
        if node.right:
            queue.append((node.right, col + 1))
    return [columns[c] for c in range(low, high + 1)]


def vertical_traversal(root) -> list:
    if root is None:
        return []
    columns = defaultdict(list)
    low = high = 0
    queue = deque([(root, 0, 0)])
    while queue:
        node, row, col = queue.popleft()
        columns[col].append((row, node.val))
        low, high = min(low, col), max(high, col)
        if node.left:
            queue.append((node.left, row + 1, col - 1))
        if node.right:
            queue.append((node.right, row + 1, col + 1))
    return [[val for _, val in sorted(columns[c])] for c in range(low, high + 1)]
'''

VERTICAL_ORACLE = '''
def positions(values):
    """(column, row, bfs index, value) for every node of a level-order list."""
    out, queue = [], [(build_tree(values), 0, 0)]
    for node, row, col in queue:
        if node:
            out.append((col, row, len(out), node.val))
            queue += [(node.left, row + 1, col - 1), (node.right, row + 1, col + 1)]
    return out


def by_bfs(values):
    pos = positions(values)
    return [[p[3] for p in sorted(p for p in pos if p[0] == c)] for c in sorted({p[0] for p in pos})]


def by_value(values):
    pos = positions(values)
    return [[p[3] for p in sorted((p for p in pos if p[0] == c), key=lambda p: (p[1], p[3]))]
            for c in sorted({p[0] for p in pos})]


def random_tree(rng, n):
    values = [rng.randint(0, 9)]
    for _ in range(n):
        values.append(None if rng.random() < 0.3 else rng.randint(0, 9))
    return values
'''

VERTICAL = {
    "id": "bb-vertical-order",
    "title": "Binary Tree Vertical Order Traversal",
    "difficulty": "Medium",
    "category": CATEGORY,
    "stage": "Onsite",
    "tags": ["binary tree", "bfs", "hash map"],
    "entry": "vertical_order",
    "mode": "script",
    "target_minutes": 30,
    "timeout": 30,
    "description": """
*Reported once from Bloomberg onsite coding, last in January 2026. Part 1 is LeetCode 314;
part 2 is the follow-up the report says interviewers ask for live, LeetCode 987, where the
tie-break changes.*

Give the root column 0; a left child is one column to the left (`col - 1`), a right child
one to the right (`col + 1`). Rows count down from the root at row 0. Return one list per
column, **leftmost column first**. Only the order **inside a column** differs between the
parts.

Trees are given in LeetCode's level order and built for you with `build_tree`; nodes have
`val`, `left` and `right`. Up to 100,000 nodes; an empty tree gives `[]`.
""",
    "parts": [
        {
            "title": "Breadth-first order",
            "description": """
```python
def vertical_order(root) -> list[list[int]]: ...
```

Inside a column, values go **top to bottom**; two nodes in the same column **and** the same
row keep their **left-to-right** order in a level-order (BFS) walk.

```text
        3
       / \\
      9   8
     / \\ / \\
    4  0 1  7
```

```python
vertical_order(build_tree([3, 9, 8, 4, 0, 1, 7]))   # [[4], [9], [3, 0, 1], [8], [7]]
```

`0` (the right child of 9) and `1` (the left child of 8) share column 0 and row 2; `0` is
met first in a level-order walk, so it comes first.
""",
        },
        {
            "title": "Ties by value",
            "description": """
```python
def vertical_traversal(root) -> list[list[int]]: ...
```

The same columns, but two nodes in the same column **and** row are ordered by **value**,
smallest first. Top to bottom still comes first.

```python
vertical_traversal(build_tree([1, 2, 3, 4, 6, 5, 7]))   # [[4], [2], [1, 5, 6], [3], [7]]
vertical_order(build_tree([1, 2, 3, 4, 6, 5, 7]))       # [[4], [2], [1, 6, 5], [3], [7]]
```

6 and 5 share column 0 and row 2: part 1 keeps them in BFS order (6, then 5), part 2 sorts
them.
""",
        },
    ],
    "discussion": [
        "Why does a DFS with a per-column list get part 1 wrong? Give the smallest tree where it fails, and say how DFS could still be made to work.",
        "Your columns live in a hash map. How do you output them left to right without sorting the keys, and what does a TreeMap cost instead?",
        "What is the time complexity of part 2, and can the sort be avoided?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `collections.deque` is the BFS queue (`ArrayDeque`): `append` and `popleft` are O(1). A
  list's `pop(0)` is O(n).
- `defaultdict(list)` creates the column list on first use: no `computeIfAbsent`.
- Tuples sort element by element, so sorting `(row, value)` pairs is the two-key comparator in
  one call.
- `range(low, high + 1)` walks the columns in order once you've tracked the smallest and
  largest.
""",
    "starter": '''def vertical_order(root) -> list:
    pass


def vertical_traversal(root) -> list:
    pass
''',
    "solution": VERTICAL_SOLUTION,
    "tests": [
        T(1, 'result = vertical_order(build_tree([3, 9, 8, 4, 0, 1, 7]))', [[4], [9], [3, 0, 1], [8], [7]], label="example"),
        T(1, 'result = [vertical_order(build_tree(v)) for v in [[], [1], [3, 9, 20, None, None, 15, 7], [1, 2, 3, 4, 6, 5, 7]]]',
          [[], [[1]], [[9], [3, 15], [20], [7]], [[4], [2], [1, 6, 5], [3], [7]]], label="empty; one node; LeetCode tree; a tie kept in BFS order"),
        T(1, 'result = vertical_order(build_tree([3, 9, 8, 4, 0, 1, 7, None, None, None, 2, 5]))',
          [[4], [9, 5], [3, 0, 1], [8, 2], [7]], label="a deeper node in a column comes after a shallower one"),
        T(1, 'result = [vertical_order(build_tree(v)) for v in [[1, 2, None, 3, None, None, 4, 5], [1, 2, 3, None, 4, None, None, None, 5]]]',
          [[[3, 5], [2, 4], [1]], [[2], [1, 4], [3, 5]]], label="zig-zag paths; a deep left-subtree node after a shallow right one"),
        T(1, 'result = vertical_order(build_tree([1, 2, 3, 4, 5, 6, 7, None, None, 9, 8, 0]))',
          [[4], [2, 9, 0], [1, 5, 6], [3, 8], [7]], label="9 and 0 share a column and row: BFS order"),
        T(1, _with(VERTICAL_ORACLE, """
            import random
            rng = random.Random(3)
            wrong = []
            for _ in range(500):
                values = random_tree(rng, rng.randint(0, 30))
                if vertical_order(build_tree(values)) != by_bfs(values):
                    wrong.append(values)
            result = wrong[:3]
        """), [], label="500 random trees"),
        T(1, '''
            root = build_tree(list(range(100_000)))
            cols = vertical_order(root)
            result = [len(cols), cols[0], [len(c) for c in cols[len(cols) // 2 - 1: len(cols) // 2 + 2]]]
        ''', [32, [65535], [8788, 11372, 8788]], label="100,000 nodes", time_limit_ms=2000),
        T(2, 'result = [vertical_traversal(build_tree(v)) for v in [[1, 2, 3, 4, 6, 5, 7], [3, 9, 20, None, None, 15, 7], [1, 2, 3, 4, 5, 6, 7]]]',
          [[[4], [2], [1, 5, 6], [3], [7]], [[9], [3, 15], [20], [7]], [[4], [2], [1, 5, 6], [3], [7]]], label="examples"),
        T(2, 'result = [vertical_traversal(build_tree(v)) for v in [[], [5], [3, 1, 4, 0, 2, 2]]]',
          [[], [[5]], [[0], [1], [3, 2, 2], [4]]], label="empty; one node; equal values in one cell"),
        T(2, 'result = vertical_traversal(build_tree([1, 2, 3, 4, 5, 6, 7, None, None, 9, 8, 0]))',
          [[4], [2, 0, 9], [1, 5, 6], [3, 8], [7]], label="row first, then value: 0 and 9 share column -1 and row 3"),
        T(2, _with(VERTICAL_ORACLE, """
            import random
            rng = random.Random(4)
            wrong = []
            for _ in range(500):
                values = random_tree(rng, rng.randint(0, 30))
                if vertical_traversal(build_tree(values)) != by_value(values):
                    wrong.append(values)
            result = wrong[:3]
        """), [], label="500 random trees"),
        T(2, '''
            cols = vertical_traversal(build_tree([v % 7 for v in range(100_000)]))
            result = [len(cols), cols[16][:6]]
        ''', [32, [0, 4, 5, 0, 3, 4]], label="100,000 nodes", time_limit_ms=3000),
    ],
}

EDITORIALS["bb-vertical-order"] = [
    """
**What this part adds:** the column grouping, with BFS order inside a column.

**How to spot it:** "group by a coordinate, keep top-to-bottom order" is a **BFS** with the
coordinate carried in the queue. BFS visits rows in order, and within a row left to right,
which is exactly the required order inside each column.

**Brute force:** compute every node's `(column, row, BFS index)` with any walk, then sort all
nodes by that triple and group by column. O(n log n): correct, just not needed.

**Idea:** BFS with `(node, col)` in the queue, appending each value to `columns[col]` as it's
dequeued. Track the smallest and largest column; columns are contiguous (a child is always one
step from its parent), so `range(low, high + 1)` lists them in order with no sort.

**Walkthrough** `[3, 9, 8, 4, 0, 1, 7]`:

```text
dequeue 3 (col 0)    columns {0: [3]}
dequeue 9 (col -1)   {-1: [9], 0: [3]}
dequeue 8 (col 1)    {.., 1: [8]}
dequeue 4 (col -2)   {-2: [4], ..}
dequeue 0 (col 0)    {0: [3, 0]}
dequeue 1 (col 0)    {0: [3, 0, 1]}
dequeue 7 (col 2)    {2: [7]}
low -2, high 2  ->   [[4], [9], [3, 0, 1], [8], [7]]
```

**Steps:**

1. Empty tree: return `[]`.
2. Queue `(root, 0)`; `low = high = 0`.
3. Pop, append the value to its column, update `low` and `high`, push children with
   `col - 1` and `col + 1`.
4. Return `[columns[c] for c in range(low, high + 1)]`.

**Complexity:** O(n) time and space.

**Pitfalls:**

- A recursive DFS: values in a column come out in DFS order, which can put a deeper node first
  (discussion).
- `list.pop(0)` as the queue: O(n) per pop, O(n^2) on the 100,000-node test.
- Sorting the column keys at the end: fine, but O(c log c) you don't need.
""",
    """
**What this part adds:** a different tie-break: same column and row sort by value.

**Idea:** carry the row as well, store `(row, value)` per column, and sort each column at the
end. Tuples sort by row first, then value, which is exactly the rule.

**Walkthrough** `[1, 2, 3, 4, 6, 5, 7]`: column 0 collects `(0, 1)`, `(2, 6)`, `(2, 5)` in BFS
order. Sorting gives `(0, 1)`, `(2, 5)`, `(2, 6)`: `[1, 5, 6]`, where part 1 gave `[1, 6, 5]`.

**Complexity:** O(n log n) in the worst case (one big column), O(n) space.

**Pitfalls:**

- Sorting a column by value alone: a deeper small value would jump above a shallower big one.
  The test where 0 and 9 share column -1 and row 3, below 2 in row 1, checks that the row
  still comes first.
- Re-using part 1's output and sorting each column by value: same mistake.

**Follow-ups:**

- Avoiding the sort: BFS already gives rows in order, so only each (column, row) group needs
  sorting. Groups are small in balanced trees, but the worst case is still a sort (discussion).
- Returning columns as a stream (a generator per column): you can't emit column `c` until the
  BFS finishes, because a later row can still add to it.
""",
]

DISCUSSION_ANSWERS["bb-vertical-order"] = [
    """A pre-order DFS appends a node's value as soon as it's visited, and it visits a whole left
subtree before the right one. A deep node on the left can then land in a column before a
shallower node on the right.

Smallest failing tree, `[1, 2, 3, None, 4, None, None, None, 5]`:

```text
    1
   / \\
  2   3
   \\
    4
     \\
      5
```

Columns: 1 is column 0, 2 is -1, 4 is 0, 5 is 1, and 3 is 1. Pre-order DFS visits 1, 2, 4,
5, 3, so column 1 becomes `[5, 3]`: 5 (row 3) ahead of 3 (row 1). BFS gives `[3, 5]`. It
takes five nodes: a node from the left subtree reaches column 1 only after three moves (left,
right, right).

To make DFS work, record `(row, order)` with each value, where `order` is the position within
the row from left to right, then sort each column by `(row, order)`. Pre-order DFS visits the
nodes of any one row left to right, so a per-row counter works.""",
    """Track the smallest and largest column while you go. Columns are contiguous: the root is
0, and each child is exactly one column from its parent, so every column between `low` and
`high` has at least one node. `range(low, high + 1)` then lists them in order, O(columns),
with no sort.

A `TreeMap<Integer, List<Integer>>` keeps the keys sorted for you: O(log c) per insert, so
O(n log c) overall, where `c` is the number of columns (at most n). It's simpler to write and
perfectly fine in an interview; say that it costs a log factor that the min/max trick avoids.
An array offset by `n` (column `c` at index `c + n`) also works, at O(n) extra space.""",
    """O(n log n) worst case: when every node sits in one column and one row group, sorting it
is the cost. In general it is the sum of `k log k` over the (column, row) groups of size `k`.

The BFS already emits rows in increasing order, so only nodes sharing both column and row
need sorting. You could keep, per column, the current row's values and sort just that group
when the row changes. That is the same worst case, but much less work on typical trees. A
counting sort works if values are small integers. In an interview, the tuple sort at the end
is the expected answer; mention the refinement only if asked.""",
]
VERTICAL["editorial"] = EDITORIALS["bb-vertical-order"]
VERTICAL["discussion_answers"] = DISCUSSION_ANSWERS["bb-vertical-order"]


# ============================================================ friend requests
FRIENDS_SOLUTION = '''from bisect import bisect_left, bisect_right
from collections import Counter


def num_friend_requests(ages: list) -> int:
    count = [0] * 121
    for age in ages:
        count[age] += 1
    total = 0
    for a in range(15, 121):                  # below 15 nobody qualifies, not even your own age
        if count[a]:
            for b in range(a // 2 + 8, a + 1):    # b > a / 2 + 7 and b <= a
                total += count[a] * (count[b] - (a == b))   # nobody requests themselves
    return total


def num_friend_requests_any(ages: list) -> int:
    ordered = sorted(ages)
    total = 0
    for a, people in Counter(ages).items():
        low = a // 2 + 8
        if low <= a:
            in_range = bisect_right(ordered, a) - bisect_left(ordered, low)
            total += people * (in_range - 1)      # each of them, minus themselves
    return total
'''

FRIENDS_BRUTE = '''
def brute(ages):
    total = 0
    for i, a in enumerate(ages):
        for j, b in enumerate(ages):
            if i != j and not (b <= 0.5 * a + 7 or b > a or (b > 100 and a < 100)):
                total += 1
    return total
'''

FRIENDS = {
    "id": "bb-friend-requests",
    "title": "Friends of Appropriate Ages",
    "difficulty": "Medium",
    "category": CATEGORY,
    "stage": "Onsite",
    "tags": ["counting", "prefix sum", "binary search"],
    "entry": "num_friend_requests",
    "mode": "script",
    "target_minutes": 25,
    "timeout": 30,
    "description": """
*Reported once from Bloomberg onsite coding, last in November 2025; the interviewer insisted on
the bucket solution over checking every pair. This is LeetCode 825. The report says the third
rule is implied by the first two "when ages are bounded by [1, 120]"; in fact rule 2 alone
implies it, for any ages (see the editorial). Part 2, ages without a bound, is the app's own
follow-up, built from the report's prefix-sum note.*

Person A sends a friend request to person B (a different person) **unless** any of these hold:

1. `age[B] <= 0.5 * age[A] + 7`
2. `age[B] > age[A]`
3. `age[B] > 100 and age[A] < 100`

Requests are one-way: if A requests B and B requests A, that's 2. Nobody requests themselves,
but two different people of the same age can request each other. Return the total number of
requests.
""",
    "parts": [
        {
            "title": "Ages 1 to 120",
            "description": """
```python
def num_friend_requests(ages: list[int]) -> int: ...
```

Every age is between 1 and 120. Up to 200,000 people.

```python
num_friend_requests([16, 16])                  # 2: each requests the other
num_friend_requests([16, 17, 18])              # 2: 17 -> 16 and 18 -> 17
num_friend_requests([20, 30, 100, 110, 120])   # 3: 110 -> 100, 120 -> 110, 120 -> 100
```
""",
        },
        {
            "title": "Ages without a bound",
            "description": """
```python
def num_friend_requests_any(ages: list[int]) -> int: ...
```

The same rules, but ages are any integers from 1 to 1,000,000,000, so a table indexed by
age is out. Up to 200,000 people.

```python
num_friend_requests_any([16, 17, 18])                  # 2
num_friend_requests_any([1000, 507, 508, 1000, 2000])  # 5
```

In the second example each 1000 requests the other 1000 and 508 (4 requests), and 508
requests 507 (1). 2000 needs someone aged 1008 to 2000 besides themselves; 507 needs someone
aged 261 to 507.
""",
        },
    ],
    "discussion": [
        "Show that rule 3 never changes the answer. Why is the report's reason (ages bounded by 120) not the real reason?",
        "Turn the bucket solution's inner loop into O(1) with a prefix sum. What is the final complexity?",
        "In part 2, could two pointers replace the binary searches? What would they walk over?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `[0] * 121` is `new int[121]`; indexing it by age is the bucket count.
- `a // 2` is integer division, and `b > 0.5 * a + 7` for whole numbers is exactly
  `b >= a // 2 + 8`: no floats needed.
- `bisect_left` and `bisect_right` from `bisect` count values in `[lo, hi]` of a sorted list:
  `bisect_right(s, hi) - bisect_left(s, lo)`.
- A `True` used in arithmetic is 1, so `count[b] - (a == b)` subtracts one only on the
  diagonal.
""",
    "starter": '''def num_friend_requests(ages: list) -> int:
    pass


def num_friend_requests_any(ages: list) -> int:
    pass
''',
    "solution": FRIENDS_SOLUTION,
    "tests": [
        T(1, 'result = [num_friend_requests(a) for a in [[16, 16], [16, 17, 18], [20, 30, 100, 110, 120]]]', [2, 2, 3],
          label="examples"),
        T(1, 'result = [num_friend_requests(a) for a in [[], [14, 14, 7, 1], [15, 15], [15, 16], [120, 120, 120], [101, 100]]]',
          [0, 0, 2, 0, 6, 1], label="nobody; under 15; the first age that can request; strict lower bound; same ages; rule 3"),
        T(1, _with(FRIENDS_BRUTE, """
            import random
            rng = random.Random(1)
            wrong = []
            for _ in range(400):
                ages = [rng.choice([rng.randint(1, 120), 14, 15, 16, 100, 101]) for _ in range(rng.randint(0, 25))]
                if num_friend_requests(ages) != brute(ages):
                    wrong.append(ages)
            result = wrong[:3]
        """), [], label="400 random groups against checking every pair"),
        T(1, '''
            import random
            rng = random.Random(5)
            result = [num_friend_requests([rng.randint(1, 120) for _ in range(200_000)]), num_friend_requests([60] * 200_000)]
        ''', [7940688386, 39999800000], label="200,000 people", time_limit_ms=3000),
        T(2, 'result = [num_friend_requests_any(a) for a in [[16, 16], [16, 17, 18], [20, 30, 100, 110, 120], [1000, 507, 508, 1000, 2000]]]',
          [2, 2, 3, 5], label="examples"),
        T(2, 'result = [num_friend_requests_any(a) for a in [[], [10**9, 10**9, 5 * 10**8 + 8, 5 * 10**8 + 7], [14, 15, 15, 16]]]',
          [0, 5, 2], label="nobody; the bounds at a billion; small ages"),
        T(2, _with(FRIENDS_BRUTE, """
            import random
            rng = random.Random(2)
            wrong = []
            for _ in range(400):
                ages = [rng.randint(1, 300) for _ in range(rng.randint(0, 25))]
                if num_friend_requests_any(ages) != brute(ages):
                    wrong.append(ages)
            result = wrong[:3]
        """), [], label="400 random groups against checking every pair"),
        T(2, '''
            import random
            rng = random.Random(6)
            result = [num_friend_requests_any([rng.randint(1, 10**9) for _ in range(200_000)]), num_friend_requests_any([60] * 200_000)]
        ''', [10011294774, 39999800000], label="200,000 people", time_limit_ms=3000),
    ],
}

EDITORIALS["bb-friend-requests"] = [
    """
**What this part adds:** the counting, with ages small enough to bucket.

**How to spot it:** the answer depends only on **ages**, not on who the people are, and ages
take 120 values. Whenever a pairwise count depends on a small-range value, count by value and
multiply.

**Brute force:** check every ordered pair: O(n^2), about 4 * 10^10 checks for 200,000 people.
It's the right way to confirm the rules (the tests use it on small groups), not the answer.

**Simplify the rules first.** Rule 3 (`B > 100 and A < 100`) means `B > 100 > A`, so `B > A`:
rule 2 already blocks every such pair. So A requests B exactly when `a / 2 + 7 < b <= a`. For
whole numbers that's `a // 2 + 8 <= b <= a`, which is empty when `a <= 14`.

**Idea:** `count[age]` = number of people with that age. For each pair of ages `(a, b)` in
range, there are `count[a] * count[b]` requests, except when `a == b`: then each of the
`count[a]` people requests the other `count[a] - 1`.

**Walkthrough** `[16, 17, 18]`:

```text
a = 16: b in [16, 16]: count 1 * (1 - 1) = 0
a = 17: b in [16, 17]: 16 gives 1 * 1 = 1; 17 gives 1 * 0 = 0
a = 18: b in [17, 18]: 17 gives 1; 18 gives 0
total 2
```

**Steps:**

1. Count ages into a 121-slot list.
2. For `a` in 15..120 with people, for `b` in `a // 2 + 8 .. a`, add
   `count[a] * (count[b] - (a == b))`.

**Complexity:** O(n + 120^2) time, O(120) space.

**Pitfalls:**

- `b >= 0.5 * a + 7` instead of `>`: the lower bound is strict ([15, 16] is 0).
- Forgetting to subtract the self-request on the diagonal ([16, 16] would give 4).
- Starting at age 1: harmless with `a // 2 + 8 <= b <= a`, but with a float bound written as
  `range(int(0.5 * a + 7) + 1, a + 1)` ages under 15 give an empty range only by luck; know why.
""",
    """
**What this part adds:** ages too large to bucket.

**Idea:** sort the ages. For each distinct age `a` (with `people` of that age), the people it
can request are those with ages in `[a // 2 + 8, a]`: two binary searches count them, and that
count includes the `a`-aged person themselves, so subtract one. Each of the `people` sends that
many.

**Walkthrough** `[1000, 507, 508, 1000, 2000]` sorted `[507, 508, 1000, 1000, 2000]`:

```text
a = 1000 (2 people): range [508, 1000] holds 508, 1000, 1000 -> 3 - 1 = 2 each -> 4
a = 507  (1):        range [261, 507]  holds 507             -> 0
a = 508  (1):        range [262, 508]  holds 507, 508        -> 1
a = 2000 (1):        range [1008, 2000] holds 2000           -> 0
total 5
```

**Complexity:** O(n log n) time, O(n) space.

**Pitfalls:**

- Running the binary searches once per person instead of once per distinct age: still
  O(n log n), just slower; grouping is free with a `Counter`.
- Forgetting the `- 1`: everyone would request themselves.

**Follow-ups:**

- Two pointers over the sorted list instead of binary search (discussion).
- Returning who requests whom: that output can be O(n^2) on its own, so the counting answer is
  the only one that scales.
""",
]

DISCUSSION_ANSWERS["bb-friend-requests"] = [
    """Rule 3 blocks a request when `age[B] > 100` and `age[A] < 100`. Then
`age[B] > 100 > age[A]`, so `age[B] > age[A]`, and rule 2 already blocks that request. Rule 3
can never be the only reason a request is blocked, so dropping it changes nothing.

The report's reason ("implied by the first two when ages are bounded by [1, 120]") gets the
conclusion right but the argument wrong: the bound plays no part, and rule 1 isn't needed
either. It's rule 2 on its own, for any ages. That matters in part 2, where ages go up to a
billion and the same simplification still holds.""",
    """With `prefix[x]` = number of people aged `x` or younger, the people aged in
`[lo, a]` number `prefix[a] - prefix[lo - 1]`. So the inner loop becomes one subtraction:

```python
prefix = [0] * 121
for age in range(1, 121):
    prefix[age] = prefix[age - 1] + count[age]
total = 0
for a in range(15, 121):
    if count[a]:
        lo = a // 2 + 8
        total += count[a] * (prefix[a] - prefix[lo - 1] - 1)
```

That is O(n + 120): O(n) to count, O(120) for the rest. With 120 ages the improvement over
O(120^2) = 14,400 steps is invisible in practice, which is why the report calls it optional.
It's the same idea part 2 uses with binary search, where the range of ages is too large for a
table.""",
    """Yes. Walk the distinct ages in increasing order with a pointer `lo` into the sorted list.
As `a` grows, the lower bound `a // 2 + 8` never decreases, so `lo` only moves right: advance it
while `sorted_ages[lo] < a // 2 + 8`. The upper end is "everyone up to and including age `a`",
which is the position just past the last `a`, and also only moves right.

The count for `a` is then `upper - lo - 1`, and each pointer crosses the list once. After the
O(n log n) sort, the walk is O(n), so the total is still O(n log n), dominated by the sort.
Binary search is easier to get right under pressure; two pointers is the answer to "can the
counting itself be linear?".""",
]
FRIENDS["editorial"] = EDITORIALS["bb-friend-requests"]
FRIENDS["discussion_answers"] = DISCUSSION_ANSWERS["bb-friend-requests"]


# ============================================================ grep
GREP_SOLUTION = '''import re
from dataclasses import dataclass


@dataclass(frozen=True)
class GrepFlags:
    case_insensitive: bool = False
    invert_match: bool = False
    line_numbers: bool = False
    regex: bool = False


def make_matcher(pattern: str, flags: GrepFlags):
    """Build the line test once; the loop never looks at the flags."""
    if flags.regex:
        compiled = re.compile(pattern, re.IGNORECASE if flags.case_insensitive else 0)

        def test(line):
            return compiled.search(line) is not None
    elif flags.case_insensitive:
        needle = pattern.lower()

        def test(line):
            return needle in line.lower()
    else:
        def test(line):
            return pattern in line
    if flags.invert_match:
        return lambda line: not test(line)
    return test


def make_formatter(flags: GrepFlags):
    if flags.line_numbers:
        return lambda number, line: f"{number}:{line}"
    return lambda number, line: line


def grep(lines, pattern: str, flags: GrepFlags = None) -> list:
    flags = flags or GrepFlags()
    matches, show = make_matcher(pattern, flags), make_formatter(flags)
    return [show(number, line) for number, line in enumerate(lines, 1) if matches(line)]
'''

GREP_LINES = 'LINES = ["Error: disk full", "warning: retry", "error code 7", "all good", "ERROR again"]'

GREP = {
    "id": "bb-grep",
    "title": "Simplified Grep",
    "difficulty": "Medium",
    "category": CATEGORY,
    "stage": "Onsite",
    "tags": ["parsing", "design", "strings"],
    "entry": "grep",
    "mode": "script",
    "target_minutes": 30,
    "timeout": 30,
    "description": """
*Reported once from Bloomberg onsite coding, last in November 2025. Graded on code shape: a
line source, a matcher and a formatter kept apart, and flags that can grow without breaking
callers. The report lists the clarifying questions to ask; the statement answers them, so the
tests can check one behaviour.*

```python
@dataclass(frozen=True)
class GrepFlags:                    # in the starter; add fields with defaults, never remove one
    case_insensitive: bool = False
    invert_match: bool = False
    line_numbers: bool = False
    regex: bool = False

def grep(lines, pattern: str, flags: GrepFlags = None) -> list[str]: ...
```

The answers to the clarifying questions:

- `lines` is an **iterator** of lines, each without its newline. It can be read only once and
  may be long: don't take its `len` or index it.
- Return the output lines as a list, in input order.
- Matching is **case-sensitive** unless a flag says otherwise. Text is ASCII.
- An **empty pattern** matches every line (as real grep does).
- `flags` omitted or `None` means all defaults.

Each part switches on one more flag; the earlier ones keep working, alone and together.
""",
    "parts": [
        {
            "title": "Substring match",
            "description": """
Return the lines that contain `pattern` as a substring.

```python
LINES = ["Error: disk full", "warning: retry", "error code 7", "all good", "ERROR again"]

grep(iter(LINES), "error")     # ["error code 7"]
grep(iter(LINES), "")          # all five lines
grep(iter(LINES), "r.t")       # []: "." is an ordinary character here
```
""",
        },
        {
            "title": "Ignore case, invert",
            "description": """
- `case_insensitive`: compare without regard to case.
- `invert_match`: return the lines that do **not** match.

```python
grep(iter(LINES), "error", GrepFlags(case_insensitive=True))
# ["Error: disk full", "error code 7", "ERROR again"]

grep(iter(LINES), "error", GrepFlags(invert_match=True))
# ["Error: disk full", "warning: retry", "all good", "ERROR again"]

grep(iter(LINES), "error", GrepFlags(case_insensitive=True, invert_match=True))
# ["warning: retry", "all good"]
```

Decide how the matcher is built once per call, not re-decided on every line.
""",
        },
        {
            "title": "Line numbers",
            "description": """
`line_numbers`: prefix each output line with its **1-based position in the input** and a
colon, `"<n>:<line>"`. Positions count every input line, including the ones not printed.

```python
grep(iter(LINES), "error", GrepFlags(case_insensitive=True, line_numbers=True))
# ["1:Error: disk full", "3:error code 7", "5:ERROR again"]

grep(iter(LINES), "error", GrepFlags(case_insensitive=True, invert_match=True, line_numbers=True))
# ["2:warning: retry", "4:all good"]
```
""",
        },
        {
            "title": "Regular expressions",
            "description": """
`regex`: `pattern` is a Python regular expression, and a line matches when the expression
matches **anywhere** in it (`re.search`). With `case_insensitive`, use `re.IGNORECASE`.
Patterns are valid expressions.

```python
grep(iter(LINES), r"r.t", GrepFlags(regex=True))              # ["warning: retry"]
grep(iter(LINES), r"^e\\w+", GrepFlags(regex=True, line_numbers=True))   # ["3:error code 7"]
grep(iter(LINES), r"^e\\w+", GrepFlags(regex=True, case_insensitive=True))
# ["Error: disk full", "error code 7", "ERROR again"]
```
""",
        },
    ],
    "discussion": [
        "Why is the line-number prefix a formatter concern and not a matcher concern? What goes wrong if the matcher sees the numbered line?",
        "Switching to regex: what changes in the API contract for callers?",
        "How would you grep many large files in parallel and still print results grouped by file, in order?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- A `@dataclass(frozen=True)` with defaults is the flags object: callers write
  `GrepFlags(invert_match=True)` and new fields don't break them, like a builder in Java.
- Functions are values: the matcher is a function you build once and call per line
  (Java's `Predicate<String>`); the formatter is a `BiFunction<Integer, String, String>`.
- `enumerate(lines, 1)` numbers lines from 1 as it reads them; it works on any iterator.
- `re.compile(p, re.IGNORECASE)` once, then `compiled.search(line)`: `Pattern.compile` and
  `matcher.find()`.
""",
    "starter": '''import re
from dataclasses import dataclass


@dataclass(frozen=True)
class GrepFlags:
    case_insensitive: bool = False
    invert_match: bool = False
    line_numbers: bool = False
    regex: bool = False


def grep(lines, pattern: str, flags: GrepFlags = None) -> list:
    pass
''',
    "solution": GREP_SOLUTION,
    "tests": [
        T(1, _with(GREP_LINES, 'result = [grep(iter(LINES), "error"), grep(iter(LINES), ""), grep(iter(LINES), "r.t")]'),
          [["error code 7"], ["Error: disk full", "warning: retry", "error code 7", "all good", "ERROR again"], []],
          label="examples (lines arrive as an iterator)"),
        T(1, _with(GREP_LINES, 'result = [grep(iter(LINES), "o", None), grep(iter([]), "x"), grep(iter(["aaa", "", "a"]), "aa"), grep(iter(["", "x"]), "")]'),
          [["Error: disk full", "error code 7", "all good"], [], ["aaa"], ["", "x"]],
          label="flags=None; no lines; overlapping text; empty lines"),
        T(1, '''
            def numbered(n):
                for i in range(n):
                    yield f"line {i}" + (" needle" if i % 1000 == 7 else "")
            found = grep(numbered(300_000), "needle")
            result = [len(found), found[0], found[-1]]
        ''', [300, "line 7 needle", "line 299007 needle"], label="300,000 lines from a generator", time_limit_ms=2000),
        T(2, _with(GREP_LINES, '''
            result = [
                grep(iter(LINES), "error", GrepFlags(case_insensitive=True)),
                grep(iter(LINES), "error", GrepFlags(invert_match=True)),
                grep(iter(LINES), "error", GrepFlags(case_insensitive=True, invert_match=True)),
            ]
        '''), [["Error: disk full", "error code 7", "ERROR again"],
               ["Error: disk full", "warning: retry", "all good", "ERROR again"],
               ["warning: retry", "all good"]], label="examples"),
        T(2, _with(GREP_LINES, '''
            result = [
                grep(iter(LINES), "ERROR", GrepFlags(case_insensitive=True)),
                grep(iter(LINES), "", GrepFlags(invert_match=True)),
                grep(iter(["MiXeD case"]), "mIxEd C", GrepFlags(case_insensitive=True)),
            ]
        '''), [["Error: disk full", "error code 7", "ERROR again"], [], ["MiXeD case"]],
          label="upper-case pattern; inverted empty pattern; mixed case"),
        T(3, _with(GREP_LINES, '''
            result = [
                grep(iter(LINES), "error", GrepFlags(case_insensitive=True, line_numbers=True)),
                grep(iter(LINES), "error", GrepFlags(case_insensitive=True, invert_match=True, line_numbers=True)),
            ]
        '''), [["1:Error: disk full", "3:error code 7", "5:ERROR again"], ["2:warning: retry", "4:all good"]], label="examples"),
        T(3, '''
            result = [
                grep(iter(["a", "b", "a"]), "a", GrepFlags(line_numbers=True)),
                grep(iter(["x"] * 12), "x", GrepFlags(line_numbers=True))[-1],
                grep(iter(["1:", "2"]), ":", GrepFlags(line_numbers=True)),
                grep(iter(["10 apples"]), "1:", GrepFlags(line_numbers=True)),
            ]
        ''', [["1:a", "3:a"], "12:x", ["1:1:"], []], label="gaps; two-digit numbers; colons in the text; the prefix is never matched"),
        T(4, _with(GREP_LINES, r'''
            result = [
                grep(iter(LINES), r"r.t", GrepFlags(regex=True)),
                grep(iter(LINES), r"^e\w+", GrepFlags(regex=True, line_numbers=True)),
                grep(iter(LINES), r"^e\w+", GrepFlags(regex=True, case_insensitive=True)),
            ]
        '''), [["warning: retry"], ["3:error code 7"], ["Error: disk full", "error code 7", "ERROR again"]], label="examples"),
        T(4, _with(GREP_LINES, r'''
            result = [
                grep(iter(LINES), r"\d$", GrepFlags(regex=True, invert_match=True, line_numbers=True)),
                grep(iter(LINES), r"(disk|good)", GrepFlags(regex=True)),
                grep(iter(LINES), r"r.t", GrepFlags()),
                grep(iter(["a.c", "abc"]), r"a.c", GrepFlags(regex=False)),
            ]
        '''), [["1:Error: disk full", "2:warning: retry", "4:all good", "5:ERROR again"],
               ["Error: disk full", "all good"], [], ["a.c"]],
          label="invert and number a regex; alternation; regex off means literal dots"),
        T(4, '''
            def numbered(n):
                for i in range(n):
                    yield f"id={i} status={'FAIL' if i % 997 == 0 else 'ok'}"
            found = grep(numbered(200_000), r"status=fail$", GrepFlags(regex=True, case_insensitive=True, line_numbers=True))
            result = [len(found), found[:2]]
        ''', [201, ["1:id=0 status=FAIL", "998:id=997 status=FAIL"]], label="200,000 lines", time_limit_ms=2000),
    ],
}

EDITORIALS["bb-grep"] = [
    """
**What this part adds:** the skeleton: a source, a matcher, a formatter.

**How to spot it:** "build a small tool that will grow" questions are graded on where each
future change will land. Name the three jobs before coding: *read lines* (the iterator you're
given), *decide whether a line matches* (a function from line to bool), *turn a kept line into
output* (a function from number and line to string). Each later flag then touches one of them.

**Brute force:** one loop with `if` checks on every flag inside it. It works, and it's the
shape the report calls wrong: every new flag adds another branch to the loop, and the loop
re-decides the same thing for every line.

**Idea:** `make_matcher(pattern, flags)` returns a function; `grep` walks the lines once and
keeps those the function accepts.

**Walkthrough** `grep(iter(LINES), "error")`:

```text
"Error: disk full"   "error" in it?  no (capital E)
"warning: retry"     no
"error code 7"       yes -> keep
"all good"           no
"ERROR again"        no
-> ["error code 7"]
```

**Steps:**

1. Default the flags: `flags = flags or GrepFlags()`.
2. Build the matcher once.
3. `[line for line in lines if matches(line)]`.

**Complexity:** O(total characters * pattern length) in the worst case for `in` (it's fast
in practice); O(1) extra space besides the output.

**Pitfalls:**

- `len(lines)` or `lines[i]`: the input is an iterator.
- `list(lines)` first: works, but reads the whole input into memory, which the report calls
  out.
- A mutable default (`flags=GrepFlags()` is fine here because it's frozen; with a mutable
  object it would be shared between calls).
""",
    """
**What this part adds:** two flags that change *what matches*, so both belong in the matcher.

**Idea:** decide once. For case-insensitive, lower-case the pattern once and compare against
`line.lower()`. For invert, wrap whatever test you built: `lambda line: not test(line)`. The
two combine with no extra code, because inversion wraps the case-insensitive test.

**Walkthrough** (both flags): the case-insensitive test accepts lines 1, 3 and 5; inverting
keeps 2 and 4.

**Complexity:** unchanged.

**Pitfalls:**

- Lower-casing the pattern inside the loop (the "common stumble" in the report): correct but
  repeated work, and a sign the decision isn't factored out.
- Inverting by computing the matches and then taking the rest: two passes, and impossible on a
  one-shot iterator.
""",
    """
**What this part adds:** a flag that changes *how output looks*, so it belongs in the
formatter.

**Idea:** `make_formatter(flags)` returns `lambda number, line: f"{number}:{line}"` or the
identity. Number the lines with `enumerate(lines, 1)` as they're read, before filtering, so
the number is the input position.

**Walkthrough** (case-insensitive, inverted, numbered): lines 2 and 4 pass the matcher; the
formatter turns them into `"2:warning: retry"` and `"4:all good"`.

**Pitfalls:**

- Numbering the output (1, 2, 3...) instead of the input positions.
- Prefixing first and matching the prefixed text: `"1:"` would match a pattern like `"1:"`
  in a line that doesn't contain it (the last test checks this).
""",
    """
**What this part adds:** a different kind of matcher behind the same interface.

**Idea:** one more branch in `make_matcher`: compile the expression once (with
`re.IGNORECASE` if asked) and test with `search`, which finds a match anywhere in the line, as
grep does. Inversion and numbering keep working untouched, which is the payoff of the
structure.

**Walkthrough** `r"^e\\w+"`, case-insensitive: lines 1, 3 and 5 start with an e or E followed
by word characters; 2 and 4 don't.

**Pitfalls:**

- `re.match`: anchored at the start of the line, so `r"r.t"` would miss `"warning: retry"`.
- `re.fullmatch`: the whole line must match.
- Compiling the expression per line: Python caches compiled patterns, but recompiling is
  still a lookup per line, and in Java it's real work.

**Follow-ups:**

- `whole_word`: a matcher concern; with regex, wrap the pattern in `\\b...\\b`; without, escape
  it (`re.escape`) and do the same.
- Context lines (`-A`, `-B`): a small buffer of the previous lines in the formatter's stage.
- Several files: discussion.
""",
]

DISCUSSION_ANSWERS["bb-grep"] = [
    """Line numbers change how a kept line is *shown*, not *whether* it's kept. If the matcher
saw `"3:error code 7"` instead of `"error code 7"`, a pattern like `"3:"` or `r"^\\d"` would
match lines that don't contain it, and `^` anchors would stop working on the real text. Keeping
the number out of the matcher means each piece can be tested alone: the matcher with plain
strings, the formatter with a number and a line.

It's also what lets the flags combine for free. Inversion wraps the matcher; numbering wraps
the output. Neither knows the other exists, so adding a third flag doesn't multiply the cases.""",
    """With substring matching, any string is a valid pattern and every character means itself.
With regex:

- **Special characters change meaning.** `"a.c"` now matches `"abc"`. Callers who passed
  user text must escape it (`re.escape`) or keep the literal mode.
- **Patterns can be invalid.** `"("` raises an error, so the contract must say when that is
  reported: at call time, before reading any line (compile first), not halfway through a file.
- **Cost changes.** Some patterns backtrack badly on some lines (catastrophic backtracking), so
  a pattern from an untrusted caller can be a denial of service. Mention time limits or a
  linear-time engine like RE2.
- **Semantics to fix:** `search` (anywhere) versus `match`/`fullmatch`; what `^` and `$` mean
  per line; whether `case_insensitive` maps to `re.IGNORECASE`.

Keeping `regex` as an opt-in flag means existing callers see no change.""",
    """Give each file its own task (a thread pool, since this is I/O-bound; processes if the
matching is heavy), and have each task produce `(file_index, results)`. Then either collect
everything and print in file order, or, to stream, keep a small buffer keyed by file index and
print file `i` as soon as files `0..i-1` are done.

```python
from concurrent.futures import ThreadPoolExecutor

def grep_files(paths, pattern, flags):
    def one(path):
        with open(path) as f:
            return grep((line.rstrip("\\n") for line in f), pattern, flags)
    with ThreadPoolExecutor(max_workers=8) as pool:
        for path, found in zip(paths, pool.map(one, paths)):   # map keeps input order
            for line in found:
                print(f"{path}:{line}")
```

`pool.map` returns results in input order while running the files concurrently. Bound the
memory by bounding how many files are in flight. In Python, the GIL limits pure-Python matching
to one core, so for CPU-heavy patterns use processes.""",
]
GREP["editorial"] = EDITORIALS["bb-grep"]
GREP["discussion_answers"] = DISCUSSION_ANSWERS["bb-grep"]


# ============================================================ anagram steps
ANAGRAM_SOLUTION = '''from collections import Counter


def min_steps(s: str, t: str) -> int:
    need = Counter(s)
    need.subtract(t)                    # positive: t is short of that letter
    return sum(d for d in need.values() if d > 0)


def min_steps_append(s: str, t: str) -> int:
    diff = Counter(s)
    diff.subtract(t)
    return sum(abs(d) for d in diff.values())
'''

ANAGRAM_BRUTE = '''
from itertools import combinations
from collections import Counter as _C


def brute(s, t):
    """Fewest positions of t to overwrite so the rest fits inside s's counts."""
    want = _C(s)
    for k in range(len(t) + 1):
        for chosen in combinations(range(len(t)), k):
            rest = _C(ch for i, ch in enumerate(t) if i not in chosen)
            if all(rest[ch] <= want[ch] for ch in rest):
                return k
'''

ANAGRAM = {
    "id": "bb-anagram-steps",
    "title": "Minimum Steps to Make Two Strings Anagrams",
    "difficulty": "Easy",
    "category": CATEGORY,
    "stage": "Phone screen",
    "tags": ["hash map", "counting", "strings"],
    "entry": "min_steps",
    "mode": "script",
    "target_minutes": 15,
    "timeout": 30,
    "description": """
*Reported once from a Bloomberg phone screen (no date), as the first of two questions; the
report gives no wording or follow-ups, so part 1 is its canonical form (LeetCode 1347). Part 2
is the app's own follow-up (LeetCode 2186), the variant interviewers reach for when part 1 goes
quickly.*

Strings are lowercase English letters, up to 200,000 characters each. Two strings are
**anagrams** when every letter occurs the same number of times in both.
""",
    "parts": [
        {
            "title": "Replace characters",
            "description": """
```python
def min_steps(s: str, t: str) -> int: ...
```

`s` and `t` have the **same length**. One step replaces one character of `t` with any letter.
Return the fewest steps that make `t` an anagram of `s`.

```python
min_steps("bab", "aba")              # 1: replace one a in t with b
min_steps("leetcode", "practice")    # 5
min_steps("anagram", "mangaar")      # 0: already anagrams
```
""",
        },
        {
            "title": "Append to either string",
            "description": """
```python
def min_steps_append(s: str, t: str) -> int: ...
```

Now the lengths can differ, and one step **appends** one letter to **either** string. Return
the fewest steps that make them anagrams.

```python
min_steps_append("leetcode", "coats")   # 7
min_steps_append("night", "thing")      # 0
min_steps_append("", "abc")             # 3
```

For the first: append `"as"` to `"leetcode"` and `"leede"` to `"coats"`; both become 10
letters with the same counts.
""",
        },
    ],
    "discussion": [
        "Prove that part 1's answer is the total shortfall: why is it achievable, and why can't any sequence of replacements do better?",
        "Why do part 1 and part 2 give different answers on the same pair of equal-length strings, e.g. 'ab' and 'cd'?",
        "What would change for Unicode text instead of 26 lowercase letters?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `Counter(s)` counts letters in one call; `c.subtract(t)` decrements by another string's
  counts and keeps negative values (unlike `c - Counter(t)`, which drops them).
- `sum(d for d in c.values() if d > 0)` adds only the shortfalls; Java's
  `int[26]` loop does the same.
- `Counter(s) - Counter(t)` keeps only positive counts, so `sum((Counter(s) - Counter(t)).values())`
  is part 1 in one line.
""",
    "starter": '''def min_steps(s: str, t: str) -> int:
    pass


def min_steps_append(s: str, t: str) -> int:
    pass
''',
    "solution": ANAGRAM_SOLUTION,
    "tests": [
        T(1, 'result = [min_steps("bab", "aba"), min_steps("leetcode", "practice"), min_steps("anagram", "mangaar")]',
          [1, 5, 0], label="examples"),
        T(1, 'result = [min_steps("", ""), min_steps("abc", "abc"), min_steps("abc", "xyz"), min_steps("aaaa", "bbbb"), min_steps("aabb", "abab"), min_steps("aaab", "abbb")]',
          [0, 0, 3, 4, 0, 2], label="empty; identical; disjoint; one letter each; reordered; partial overlap"),
        T(1, _with(ANAGRAM_BRUTE, """
            import random
            rng = random.Random(4)
            wrong = []
            for _ in range(400):
                n = rng.randint(0, 7)
                s = "".join(rng.choice("abc") for _ in range(n))
                t = "".join(rng.choice("abcd") for _ in range(n))
                if min_steps(s, t) != brute(s, t):
                    wrong.append((s, t))
            result = wrong[:3]
        """), [], label="400 random pairs against trying every set of replaced positions"),
        T(1, '''
            import random
            rng = random.Random(9)
            s = "".join(rng.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(200_000))
            t = "".join(rng.choice("abcdefghij") for _ in range(200_000))
            result = [min_steps(s, t), min_steps(s, s[::-1])]
        ''', [122955, 0], label="200,000 characters", time_limit_ms=1500),
        T(2, 'result = [min_steps_append("leetcode", "coats"), min_steps_append("night", "thing"), min_steps_append("", "abc")]',
          [7, 0, 3], label="examples"),
        T(2, 'result = [min_steps_append("", ""), min_steps_append("ab", "cd"), min_steps_append("aab", "a"), min_steps_append("bab", "aba")]',
          [0, 4, 2, 2], label="empty; disjoint equal lengths; t shorter; part 1's first example"),
        T(2, '''
            import random
            rng = random.Random(10)
            s = "".join(rng.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(200_000))
            t = "".join(rng.choice("abcdefghij") for _ in range(150_000))
            result = min_steps_append(s, t)
        ''', 195302, label="200,000 and 150,000 characters", time_limit_ms=1500),
    ],
}

EDITORIALS["bb-anagram-steps"] = [
    """
**What this part adds:** the counting argument with replacements.

**How to spot it:** "anagram" means only letter **counts** matter, never positions. So
compare counts, not characters at the same index.

**Brute force:** try replacing every set of positions of `t`, smallest sets first, and check
whether what's left fits inside `s`'s counts. Exponential; the tests use it on tiny strings to
confirm the formula.

**Idea:** `d[c] = count_s[c] - count_t[c]`. A positive `d[c]` is a letter `t` is short of; a
negative one is a surplus. The lengths are equal, so total shortfall equals total surplus.
Each replacement can turn one surplus letter into one missing letter, fixing exactly one unit
of shortfall, and no replacement can fix more than one. The answer is the sum of the positive
differences.

**Walkthrough** `s = "leetcode"`, `t = "practice"`:

```text
letter   s  t   d
c        1  2  -1
d        1  0  +1
e        3  1  +2
l        1  0  +1
o        1  0  +1
t        1  1   0
p,r,a,i  0  1  -1 each
shortfall 1 + 2 + 1 + 1 = 5
```

**Steps:**

1. `need = Counter(s)`; `need.subtract(t)`.
2. Return the sum of the positive values.

**Complexity:** O(n) time, O(1) space (26 letters).

**Pitfalls:**

- Counting positions where `s[i] != t[i]`: `"ab"` and `"ba"` differ everywhere but are already
  anagrams.
- Summing all differences: they cancel to 0. Summing absolute values: double counts (each
  replacement fixes a shortfall and a surplus at once).
""",
    """
**What this part adds:** appending instead of replacing, and unequal lengths.

**Idea:** appending can only add letters. A letter `s` has more of must be appended to `t`,
and vice versa, one step per missing copy. Nothing is removed, so every difference in either
direction costs its full size: the answer is the sum of `|d[c]|`.

**Walkthrough** `"leetcode"`, `"coats"`:

```text
letter   s  t   d    |d|
l        1  0  +1    1
e        3  0  +3    3
t        1  1   0    0
c        1  1   0    0
o        1  1   0    0
d        1  0  +1    1
a        0  1  -1    1
s        0  1  -1    1
total                7
```

**Complexity:** O(n + m) time, O(1) space.

**Pitfalls:**

- Re-using part 1's formula: on equal-length strings, part 1 is exactly half of this answer
  (a replacement does the work of two appends), so `"bab"`, `"aba"` is 1 there and 2 here.

**Follow-ups:**

- Deleting characters from either string instead of appending (HackerRank's "Making
  Anagrams"): the same sum of absolute differences, by symmetry.
- Unicode: discussion.
""",
]

DISCUSSION_ANSWERS["bb-anagram-steps"] = [
    """Let `d[c] = count_s[c] - count_t[c]` and `D = sum of the positive d[c]`, the total
shortfall. Because the lengths are equal, the negative values add up to `-D`: total surplus
equals total shortfall.

**At least D:** one replacement changes one character of `t`, so it raises one letter's count
by one. A letter short by `d[c]` needs `d[c]` raises, so all shortfalls need at least `D`
replacements.

**D is enough:** while some letter is short, some other letter is in surplus (the totals
match). Replace one surplus occurrence with a short letter. That reduces both the shortfall and
the surplus by one, never creating a new shortfall. After `D` such steps, every `d[c]` is 0.

Both bounds meet, so the answer is `D`.""",
    """For `"ab"` and `"cd"`: part 1 replaces `c` with `a` and `d` with `b`, 2 steps. Part 2 can
only append. `t` needs an `a` and a `b` (2 steps), and `s` needs a `c` and a `d` (2 more): 4
steps. Nothing is ever removed, so the surplus letters stay and must be matched on the other
side.

In general, on equal lengths part 2 is exactly twice part 1. A replacement removes a surplus
copy and adds a missing one in a single step, while appending pays for both directions
separately: the shortfall of `t` and the shortfall of `s` (which is `t`'s surplus).""",
    """The algorithm doesn't change: a `Counter` (or `HashMap<Integer, Integer>` over code points)
instead of a 26-slot array, so space becomes O(distinct characters).

What needs deciding is what counts as "a character":

- **Code points vs user-perceived characters.** `"é"` can be one code point or `e` plus a
  combining accent. Normalise first (`unicodedata.normalize("NFC", s)`) or two equal-looking
  strings won't be anagrams.
- **Case.** Is `"A"` the same as `"a"`? `casefold()` is the Unicode-correct comparison.
- **In Java,** `String.length()` counts UTF-16 units, so iterate `s.codePoints()`, not
  `charAt`, or emoji split into two halves.""",
]
ANAGRAM["editorial"] = EDITORIALS["bb-anagram-steps"]
ANAGRAM["discussion_answers"] = DISCUSSION_ANSWERS["bb-anagram-steps"]


# ============================================================ wordle
WORDLE_SOLUTION = '''from collections import Counter


def feedback(guess: str, target: str) -> str:
    colors = ["-"] * len(guess)
    unmatched = Counter()                     # target letters not used by a green
    for i, (g, t) in enumerate(zip(guess, target)):
        if g == t:
            colors[i] = "G"
        else:
            unmatched[t] += 1
    for i, g in enumerate(guess):             # yellows left to right, while copies last
        if colors[i] != "G" and unmatched[g] > 0:
            colors[i] = "Y"
            unmatched[g] -= 1
    return "".join(colors)


def best_guess(words: list, possible: list) -> str:
    still_possible = set(possible)
    best = None
    for guess in words:
        buckets = Counter(feedback(guess, target) for target in possible)
        key = (max(buckets.values()), guess not in still_possible, guess)
        if best is None or key < best:
            best = key
    return best[2]


def solve(words: list, secret: str) -> list:
    possible, guesses = list(words), []
    while True:
        guess = best_guess(words, possible)
        guesses.append(guess)
        seen = feedback(guess, secret)
        if guess == secret:
            return guesses
        possible = [t for t in possible if feedback(guess, t) == seen]
'''

WORDLE_WORDS = '''WORDS = ["alert", "alter", "arise", "array", "caret", "cater", "crane", "crate", "erase",
         "later", "lemon", "melon", "radar", "react", "slate", "solve", "speed", "trace"]'''

WORDLE_ORACLE = '''
from collections import Counter as _C


def ref_feedback(guess, target):
    used, out = [False] * len(target), ["-"] * len(guess)
    for i, (g, t) in enumerate(zip(guess, target)):
        if g == t:
            out[i], used[i] = "G", True
    for i, g in enumerate(guess):
        if out[i] == "G":
            continue
        for j, t in enumerate(target):
            if not used[j] and t == g:
                used[j], out[i] = True, "Y"
                break
    return "".join(out)


def ref_best(words, possible):
    return min(words, key=lambda g: (max(_C(ref_feedback(g, t) for t in possible).values()), g not in possible, g))


def ref_solve(words, secret):
    possible, out = list(words), []
    while True:
        g = ref_best(words, possible)
        out.append(g)
        if g == secret:
            return out
        seen = ref_feedback(g, secret)
        possible = [t for t in possible if ref_feedback(g, t) == seen]


def random_words(rng, count, letters="abcdefghij", length=5):
    words = set()
    while len(words) < count:
        words.add("".join(rng.choice(letters) for _ in range(length)))
    return sorted(words)
'''

WORDLE = {
    "id": "bb-wordle",
    "title": "Wordle Feedback and a Minimax Solver",
    "difficulty": "Medium",
    "category": CATEGORY,
    "stage": "Phone screen",
    "tags": ["hash map", "counting", "simulation"],
    "entry": "feedback",
    "mode": "script",
    "target_minutes": 40,
    "timeout": 30,
    "description": """
*Reported from a Bloomberg phone screen (intern loop), last in October 2026: the feedback
function first, then a minimax solver built on it. The report describes the solver's idea but
not its tie-breaks or the word lists; parts 2 and 3 fix them so there is one right answer.*

Words are lowercase strings, all of the same length (5 in the tests). Colors are written as
one character per letter of the guess, in the same order: `G` green, `Y` yellow, `-` gray.
""",
    "parts": [
        {
            "title": "Color a guess",
            "description": """
```python
def feedback(guess: str, target: str) -> str: ...
```

- `G` where `guess[i] == target[i]`.
- Each target letter can color **at most one** guess letter. Greens claim their target
  letters first. Then, **left to right**, a non-green guess letter is `Y` if the target still
  has an unclaimed copy of it, and that copy is claimed.
- Everything else is `-`.

```python
feedback("lemon", "lover")   # "GY-Y-"
feedback("speed", "erase")   # "Y-YY-": erase has two e's, so both e's are yellow
feedback("array", "radar")   # "YYYG-": the last a is green, which leaves one a for the first
feedback("eerie", "there")   # "Y-Y-G": the final e is green; one e is left, for the first e
```
""",
        },
        {
            "title": "The minimax guess",
            "description": """
```python
def best_guess(words: list[str], possible: list[str]) -> str: ...
```

`words` is every word you may guess; `possible` is the targets still consistent with what
you've seen (a non-empty subset of `words`). A guess splits `possible` into **buckets** by the
feedback it would produce against each target. Return the guess whose **largest bucket is
smallest**. Ties: prefer a guess that is itself in `possible` (it might win outright), then
the alphabetically smallest.

```python
WORDS = ["alert", "alter", "arise", "array", "caret", "cater", "crane", "crate", "erase",
         "later", "lemon", "melon", "radar", "react", "slate", "solve", "speed", "trace"]

best_guess(WORDS, WORDS)                                # "react": largest bucket 2, tied with
                                                        # "slate"; "react" sorts first
best_guess(WORDS, ["alert", "alter", "later"])          # "alert": many words split all three;
                                                        # these three are possible, alert first
best_guess(WORDS, ["alert", "alter", "crane", "erase"]) # "caret": no possible word splits all
                                                        # four, caret does
```

Lists have up to 300 words of length 5.
""",
        },
        {
            "title": "Play to the end",
            "description": """
```python
def solve(words: list[str], secret: str) -> list[str]: ...
```

Start with every word possible. Each turn, guess `best_guess(words, possible)`, get its
feedback against `secret`, and keep only the targets that would have produced the same
feedback. Stop when the guess is the secret. Return the guesses in order (the last one is
`secret`). `secret` is in `words`.

```python
solve(WORDS, "later")   # ["react", "alter", "later"]
solve(WORDS, "radar")   # ["react", "radar"]
solve(WORDS, "react")   # ["react"]
```
""",
        },
    ],
    "discussion": [
        "Why does the solver always finish? Could it loop forever with these tie-break rules?",
        "What does one turn cost, and how would you make the first turn cheap when the word list is large?",
        "Minimax minimises the worst case. What would you optimise instead to minimise the average number of guesses?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- A `Counter` of target letters left after the greens is the "unclaimed copies" table
  (`Map<Character, Integer>`); a set would forget there are two e's.
- `Counter(feedback(g, t) for t in possible)` buckets the targets by pattern in one line;
  `max(buckets.values())` is the largest bucket.
- Tuples compare element by element, so `(largest, guess not in possible, guess)` is the whole
  tie-break as one key: `False` sorts before `True`.
- `min(words, key=...)` picks the best guess without writing the comparison loop.
""",
    "starter": '''def feedback(guess: str, target: str) -> str:
    pass


def best_guess(words: list, possible: list) -> str:
    pass


def solve(words: list, secret: str) -> list:
    pass
''',
    "solution": WORDLE_SOLUTION,
    "tests": [
        T(1, 'result = [feedback("lemon", "lover"), feedback("speed", "erase"), feedback("array", "radar"), feedback("eerie", "there")]',
          ["GY-Y-", "Y-YY-", "YYYG-", "Y-Y-G"], label="examples"),
        T(1, 'result = [feedback("hello", "hello"), feedback("abcde", "fghij"), feedback("aabbb", "bbaaa"), feedback("abbey", "kebab"), feedback("eeeee", "geese")]',
          ["GGGGG", "-----", "YYYY-", "YYGY-", "-GG-G"], label="all green; all gray; more copies guessed than present; mixed; greens use up every copy"),
        T(1, _with(WORDLE_ORACLE, """
            import random
            rng = random.Random(11)
            wrong = []
            for _ in range(3000):
                n = rng.randint(1, 6)
                g = "".join(rng.choice("abc") for _ in range(n))
                t = "".join(rng.choice("abc") for _ in range(n))
                if feedback(g, t) != ref_feedback(g, t):
                    wrong.append((g, t))
            result = wrong[:5]
        """), [], label="3,000 random pairs with repeated letters"),
        T(2, _with(WORDLE_WORDS, '''
            result = [best_guess(WORDS, WORDS), best_guess(WORDS, ["alert", "alter", "later"]),
                      best_guess(WORDS, ["alert", "alter", "crane", "erase"])]
        '''), ["react", "alert", "caret"], label="examples"),
        T(2, _with(WORDLE_WORDS, '''
            result = [best_guess(WORDS, ["melon"]), best_guess(WORDS, ["crate", "trace", "react", "caret", "cater"]),
                      best_guess(["zzzzz", "lemon", "melon"], ["lemon", "melon"])]
        '''), ["melon", "caret", "lemon"],
          label="one word left; a five-way tie broken alphabetically; a possible word beats an earlier useless one"),
        T(2, _with(WORDLE_ORACLE, """
            import random
            rng = random.Random(12)
            wrong = []
            for _ in range(40):
                words = random_words(rng, rng.randint(3, 40), letters="abcde", length=4)
                possible = rng.sample(words, rng.randint(1, len(words)))
                if best_guess(words, possible) != ref_best(words, possible):
                    wrong.append((words, possible))
            result = len(wrong)
        """), 0, label="40 random word lists"),
        T(2, _with(WORDLE_ORACLE, """
            import random
            words = random_words(random.Random(13), 300)
            result = best_guess(words, words)
        """), "abjhc", label="300 words", time_limit_ms=4000),
        T(3, _with(WORDLE_WORDS, 'result = [solve(WORDS, "later"), solve(WORDS, "radar"), solve(WORDS, "react")]'),
          [["react", "alter", "later"], ["react", "radar"], ["react"]], label="examples"),
        T(3, _with(WORDLE_WORDS, 'result = [solve(WORDS, w) for w in ["melon", "speed", "caret", "alert"]]'),
          [["react", "lemon", "melon"], ["react", "solve", "speed"], ["react", "caret"], ["react", "alert"]],
          label="more secrets"),
        T(3, _with(WORDLE_ORACLE, """
            import random
            rng = random.Random(14)
            words = random_words(rng, 60, letters="abcdef")
            wrong = [s for s in rng.sample(words, 6) if solve(words, s) != ref_solve(words, s)]
            result = wrong
        """), [], label="60 random words, 6 secrets", time_limit_ms=5000),
    ],
}

EDITORIALS["bb-wordle"] = [
    """
**What this part adds:** the coloring rule with repeated letters.

**How to spot it:** "each target letter can be used once" is a **counting** problem, not a
membership one. Whenever duplicates matter, a `set` is the wrong tool; a `Counter` of what's
left is the right one.

**Brute force:** for each non-green guess letter, scan the target for an unused, matching,
non-green position and mark it used: O(n^2) for word length n. Correct (the tests' reference
does this), and fine for 5 letters; the counter version is the clean one.

**Idea:** two passes. Pass 1 marks greens and counts the target letters **not** used by a
green. Pass 2 walks left to right; a non-green guess letter is yellow if its count is still
positive, and takes one copy.

**Walkthrough** `feedback("array", "radar")`:

```text
pass 1: i=3 a==a -> G; unmatched target letters: r, a, d, r -> {r: 2, a: 1, d: 1}
pass 2: a (0): a left 1 -> Y, a 0
        r (1): r left 2 -> Y, r 1
        r (2): r left 1 -> Y, r 0
        a (3): already G
        y (4): none -> -
-> "YYYG-"
```

**Steps:**

1. `colors = ["-"] * n`; `unmatched = Counter()`.
2. For each position: equal letters get `G`; otherwise count the target's letter.
3. For each non-green position, left to right: if `unmatched[g] > 0`, color `Y` and decrement.

**Complexity:** O(n) time, O(alphabet) space.

**Pitfalls:**

- One pass that colors yellow before later greens are known: in `"array"`/`"radar"`, the
  first `a` would take the copy the green `a` needs (and `"eeeee"`/`"geese"` would give yellows
  that greens have already used).
- `g in target` (a set test): marks every copy yellow, as in `"aabbb"`/`"bbaaa"`, whose last
  `b` must be gray.
""",
    """
**What this part adds:** the minimax choice over all guesses.

**Idea:** for every guess, bucket the possible targets by the feedback string
(`Counter(feedback(g, t) for t in possible)`), and score the guess by its largest bucket: the
number of targets left in the worst case. Take the smallest score, with the tie-breaks folded
into one key `(score, guess not in possible, guess)`.

**Walkthrough** `best_guess(WORDS, ["alert", "alter", "crane", "erase"])`. Each of the four
possible words leaves two of the others sharing a pattern:

```text
guess alert:  crane -> Y-YY-   erase -> Y-YY-    largest bucket 2
guess alter:  crane -> Y--YY   erase -> Y--YY    2
guess crane:  alert -> -YY-Y   alter -> -YY-Y    2
guess erase:  alert -> YYY--   alter -> YYY--    2
guess caret:  -YYYG, -YYGY, GYYY-, -YYY-         1: all different
```

No word can do better than 1, and `caret` is the alphabetically first word that reaches it,
so it wins although it can't be the answer.

**Complexity:** O(W * P * n) per call, for W words, P possible targets and length n: 300 * 300
* 5 here.

**Pitfalls:**

- Only considering guesses from `possible`: the third example shows a non-possible word can
  split strictly better.
- Scoring by the number of buckets instead of the largest: a different (also reasonable)
  heuristic, but not the one asked for.
- Breaking ties by list order instead of the stated rule.
""",
    """
**What this part adds:** the game loop.

**Idea:** keep `possible`; each turn take `best_guess`, compute the real feedback against the
secret, and filter `possible` to the targets that would have given the same feedback. The
secret always survives the filter (it gives the real feedback by definition).

**Walkthrough** `solve(WORDS, "later")`:

```text
turn 1  guess react (part 2's first example)   feedback vs later: YYY-Y
        targets giving YYY-Y against react: alter, later
turn 2  both alter and later split those two (largest bucket 1); both are possible;
        alter sorts first. Feedback vs later: YYGGG -> only later is left
turn 3  guess later: the secret
```

**Complexity:** O(turns * W * P * n).

**Pitfalls:**

- Filtering with `feedback(t, guess)` (arguments swapped): feedback isn't symmetric.
- Removing only the guessed word instead of filtering by pattern: the game never narrows.
- Comparing the feedback to all-G to stop: fine, but `guess == secret` says the same thing.

**Follow-ups:**

- Minimising the average number of guesses (discussion): score by expected bucket size or by
  entropy instead of the largest bucket.
- Hard mode (every guess must be possible): restrict `words` to `possible` each turn.
- Precomputing the feedback table once: W * P strings, reused every turn.
""",
]

DISCUSSION_ANSWERS["bb-wordle"] = [
    """While two or more targets are possible, guessing one of them, say `t1`, gives `GGGGG`
against `t1` and something else against any other `t2`. So that guess's largest bucket is at
most `P - 1`. The minimax guess is at least that good, so every non-winning turn shrinks
`possible` by at least one.

When exactly one target is left, every guess has largest bucket 1, and the tie-break prefers a
word in `possible`, which is the secret. So the solver finishes in at most `P` turns, and in
practice in a handful. Without the "prefer possible" rule, a non-possible word could tie at 1
and be guessed, wasting a turn (but still not looping, since the bucket of the secret is then
a single word).""",
    """One turn is `W * P` feedback calls of O(n) each: O(W * P * n). For the real game (about
13,000 allowed guesses, 2,300 answers) that's 30 million feedback calls, slow in Python.

The first turn is the same for every game, because `possible` always starts as the full list.
So compute it once and hard-code it (that's why real solvers always open with the same
word). Further speed-ups:

- **Precompute** the feedback for every (guess, target) pair once as small integers (base-3
  encoding of the colors). Then each turn is table lookups.
- **Prune guesses:** only consider guesses whose letters touch the remaining targets.
- **Cache by `possible`:** the same remaining set often recurs across games.""",
    """Minimax protects against the unluckiest outcome. For the average, score a guess by the
**expected** size of the bucket you land in. With buckets of sizes `b1..bk` over `P` targets,
the chance of landing in bucket `i` is `bi / P`, so the expected remaining count is
`sum(bi^2) / P`. Pick the guess minimising `sum(bi^2)`.

A popular alternative is **entropy**: maximise `-sum(p_i log p_i)` with `p_i = bi / P`, the
expected information gained. Both prefer many small, even buckets. The truly optimal strategy
for the average needs a search over future turns (a game tree), which is expensive. Greedy
entropy gets close and is what most solvers use.""",
]
WORDLE["editorial"] = EDITORIALS["bb-wordle"]
WORDLE["discussion_answers"] = DISCUSSION_ANSWERS["bb-wordle"]


PROBLEMS = [TODO, ATOI, VERTICAL, FRIENDS, GREP, ANAGRAM, WORDLE]
