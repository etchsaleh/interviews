"""Bloomberg questions from 2026 reports: phone screens and onsite coding.

Each report says what was asked; where it leaves a rule open (the window boundary, what counts
as a duplicate), the statement fixes the rule and says so, as you'd settle it by asking. The
reported Merge Intervals, Validate BST, Decode String and Underground System are the app's
existing problems (same prompts); the Bloomberg page links them.
"""
import textwrap

from problems.multipart import T

CATEGORY = "Bloomberg"
EDITORIALS = {}
DISCUSSION_ANSWERS = {}

# ============================================================ add two numbers II
ATN_SOLUTION = '''def add_two_numbers(l1: ListNode | None, l2: ListNode | None) -> ListNode | None:
    a, b = [], []                        # the digits, so we can read them from the end
    while l1:
        a.append(l1.val)
        l1 = l1.next
    while l2:
        b.append(l2.val)
        l2 = l2.next
    head, carry = None, 0
    while a or b or carry:
        total = carry + (a.pop() if a else 0) + (b.pop() if b else 0)
        carry, digit = divmod(total, 10)
        head = ListNode(digit, head)     # prepend: the result comes out most significant first
    return head
'''

# Part 2 passes read-only lists: setting a node's val or next raises, so the inputs can't be
# reversed in place (even if they'd be reversed back afterwards).
READ_ONLY = '''
class ReadOnlyNode(ListNode):
    def __setattr__(self, name, value):
        if getattr(self, "_sealed", False):
            raise AttributeError("the input lists are read-only in this part: don't reverse or change them")
        super().__setattr__(name, value)


def read_only(values):
    nodes = [ReadOnlyNode(v) for v in values]
    for a, b in zip(nodes, nodes[1:]):
        a.next = b
    for node in nodes:
        node._sealed = True
    return nodes[0] if nodes else None
'''


def _ro(code):
    return READ_ONLY.strip() + "\n\n\n" + textwrap.dedent(code).strip()


ADD_TWO = {
    "id": "bb-add-two-numbers-ii",
    "title": "Add Two Numbers II",
    "difficulty": "Medium",
    "category": CATEGORY,
    "stage": "Phone screen",
    "tags": ["linked list", "stack", "math"],
    "entry": "add_two_numbers",
    "mode": "script",
    "target_minutes": 20,
    "timeout": 30,
    "description": """
*A Bloomberg team phone screen, reported in October 2026: LeetCode 445 unchanged, asked as one
of two problems in the slot (the other was Decode String). Expect the no-reversal follow-up.*

Two non-empty singly linked lists store non-negative integers with the **most significant
digit first**; each node holds one digit. Return their sum as a linked list in the same order.

- No leading zeros, except the number 0 itself.
- The lists can have different lengths.
- A final carry adds a new head node.

`ListNode` is predefined (`ListNode(val=0, next=None)`), as on LeetCode. In tests,
`build_list([7, 2, 4, 3])` makes a list and `to_list(node)` reads one back.

Two problems share the slot, so aim for about 20 minutes: a clean, bug-free version, then the
follow-up. Lists here can have up to 50,000 digits (LeetCode's limit is 100), so recursion
that follows the list overflows Python's default limit of 1,000 frames: use loops.
""",
    "parts": [
        {
            "title": "Add the numbers",
            "description": """
```python
def add_two_numbers(l1: ListNode | None, l2: ListNode | None) -> ListNode | None: ...
```

```text
7 -> 2 -> 4 -> 3  +  5 -> 6 -> 4  =>  7 -> 8 -> 0 -> 7        7243 + 564 = 7807
2 -> 4 -> 3       +  5 -> 6 -> 4  =>  8 -> 0 -> 7             243 + 564 = 807
0                 +  0            =>  0
```

Any approach is fine here, including reversing the lists first.
""",
        },
        {
            "title": "Without changing the inputs",
            "description": """
The follow-up: solve it **without reversing or otherwise modifying** the input lists. In this
part's tests the input nodes are read-only: assigning to a node's `val` or `next` raises
`AttributeError`, even if you'd put it back afterwards.

Then say the time and space complexity, and what extra space the no-reversal approach costs
compared with reversing in place.
""",
        },
    ],
    "discussion": [
        "Compare the two approaches: reversing the lists in place against two stacks. What does each cost in time and extra space, and when would you pick each?",
        "Describe the recursive approach that leaves the inputs untouched. What does it need to do first, and what's its risk in Python?",
        "In Python you could convert both lists to int, add and convert back. Is that a valid answer here, and what would you say if you used it?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- A Python `list` is the stack: `append` to push, `pop()` to take from the end. No
  `Deque<Integer>` needed.
- `carry, digit = divmod(total, 10)` replaces `/ 10` and `% 10` in one call.
- `ListNode(digit, head)` creates a node already pointing at the current head, so prepending
  is one line.
- `while a or b or carry:` runs until both stacks are empty **and** no carry is left; empty
  lists are falsy.
""",
    "starter": '''# Predefined (like LeetCode):
# class ListNode:
#     def __init__(self, val=0, next=None):
#         self.val = val
#         self.next = next

def add_two_numbers(l1: ListNode | None, l2: ListNode | None) -> ListNode | None:
    pass
''',
    "solution": ATN_SOLUTION,
    "tests": [
        T(1, "result = to_list(add_two_numbers(build_list([7, 2, 4, 3]), build_list([5, 6, 4])))",
          [7, 8, 0, 7], label="example 1"),
        T(1, "result = to_list(add_two_numbers(build_list([2, 4, 3]), build_list([5, 6, 4])))",
          [8, 0, 7], label="example 2"),
        T(1, "result = to_list(add_two_numbers(build_list([0]), build_list([0])))", [0], label="0 + 0"),
        T(1, "result = [to_list(add_two_numbers(build_list([9, 9, 9]), build_list([1]))), "
             "to_list(add_two_numbers(build_list([5]), build_list([5])))]",
          [[1, 0, 0, 0], [1, 0]], label="the final carry adds a new head"),
        T(1, "result = [to_list(add_two_numbers(build_list([1]), build_list([9, 9, 9, 9]))), "
             "to_list(add_two_numbers(build_list([3, 0, 0]), build_list([0])))]",
          [[1, 0, 0, 0, 0], [3, 0, 0]], label="different lengths; adding 0"),
        T(1, """
            out = to_list(add_two_numbers(build_list([9] * 50_000), build_list([1])))
            result = [len(out), out[:3], sum(out)]
        """, [50_001, [1, 0, 0], 1], label="50,000 digits, carry all the way", time_limit_ms=1500),
        T(2, _ro("""
            a, b = read_only([7, 2, 4, 3]), read_only([5, 6, 4])
            result = [to_list(add_two_numbers(a, b)), to_list(a), to_list(b)]
        """), [[7, 8, 0, 7], [7, 2, 4, 3], [5, 6, 4]], label="example 1, inputs unchanged"),
        T(2, _ro("""
            a, b = read_only([9, 9]), read_only([1])
            result = [to_list(add_two_numbers(a, b)), to_list(a), to_list(b)]
        """), [[1, 0, 0], [9, 9], [1]], label="final carry, inputs unchanged"),
        T(2, _ro("""
            a, b = read_only([0]), read_only([0])
            result = [to_list(add_two_numbers(a, b)), to_list(a), to_list(b)]
        """), [[0], [0], [0]], label="0 + 0"),
        T(2, _ro("""
            a, b = read_only([1, 2, 3, 4, 5, 6, 7, 8, 9]), read_only([9, 8, 7])
            result = [to_list(add_two_numbers(a, b)), to_list(a)]
        """), [[1, 2, 3, 4, 5, 7, 7, 7, 6], [1, 2, 3, 4, 5, 6, 7, 8, 9]], label="lengths 9 and 3"),
        T(2, _ro("""
            a, b = read_only([5] * 30_000), read_only([5] * 29_999)
            out = to_list(add_two_numbers(a, b))
            result = [len(out), out[:3], out[-3:]]
        """), [30_000, [6, 1, 1], [1, 1, 0]], label="30,000 digits, read-only", time_limit_ms=2000),
    ],
}

EDITORIALS["bb-add-two-numbers-ii"] = [
    """
**What this part adds:** add two numbers whose digits are stored most significant first.

**How to spot it:** a linked list holding digits plus "add": the carry loop from Add Two
Numbers (LeetCode 2). The twist is the order. Addition starts at the **last** digit, and a
singly linked list only walks forwards, so you need the digits from the end: a stack.

**Brute force:** reverse both lists, run the LeetCode 2 carry loop, reverse the result. O(m + n)
time and O(1) extra space, but it changes the inputs (part 2 forbids that). Converting to
`int` also works in Python; say so, then do it digit by digit (see the discussion).

**Idea:** push each list's digits onto its own stack. Pop both together (an empty stack gives
0), add with the carry, and **prepend** each new digit node to the result, so it comes out
most significant first with no final reversal. A carry left at the end is one more prepend.

**Walkthrough** 7243 + 564:

```text
stacks: a = [7, 2, 4, 3]   b = [5, 6, 4]
pop 3 + 4 + carry 0 = 7   -> head 7                 carry 0
pop 4 + 6 + 0      = 10  -> 0 -> 7                 carry 1
pop 2 + 5 + 1      = 8   -> 8 -> 0 -> 7            carry 0
pop 7 + 0 + 0      = 7   -> 7 -> 8 -> 0 -> 7       stacks empty, carry 0: done
```

**Steps:**

1. Walk each list into a Python list `a`, `b`.
2. `while a or b or carry:` take `a.pop() if a else 0` and the same for `b`.
3. `carry, digit = divmod(total, 10)`; `head = ListNode(digit, head)`.
4. Return `head`.

**Complexity:** O(m + n) time; O(m + n) extra space for the stacks (the output aside).

**Pitfalls:**

- Dropping the final carry (`99 + 1` must be `100`): the loop condition includes `carry`.
- Appending at the tail instead of prepending: the result comes out reversed.
- Misaligning lists of different lengths: the stacks line the ones digits up for you.
""",
    """
**What this part adds:** the inputs must not change, not even temporarily.

**Idea:** the stack solution from part 1 already qualifies: it only reads `val` and `next`
and builds new nodes for the answer. A reversal solution has to go (or copy the lists first,
which is the stack solution with extra steps).

**Complexity:** O(m + n) time. Extra space O(m + n) for the stacks, against O(1) for in-place
reversal: that's the price of leaving the inputs alone. Say both out loud; the interviewer is
checking that you know why the follow-up costs memory.

**Pitfalls:**

- Reversing, adding, then reversing the inputs back "to be safe": the inputs were still
  modified, which breaks other code reading them at the same time (and here, it raises).
- Recursion over 30,000 nodes: Python stops at about 1,000 frames by default.

**Follow-ups:** the recursive alignment approach (discussion); the inputs as streams that can
only be read once (the stacks are the buffer you'd need anyway); subtracting instead of adding
(borrow instead of carry, and decide how to show a negative result).
""",
]

DISCUSSION_ANSWERS["bb-add-two-numbers-ii"] = [
    """
**Reverse in place:** reverse both lists (O(m + n)), add least significant first like LeetCode
2, reverse the result. O(1) extra space, but it mutates the caller's lists. If the caller
needs them afterwards you'd reverse them back, and it's still wrong if anything else reads
them at the same time.

**Two stacks:** copy the digits into two Python lists, pop from the ends, prepend each result
node. O(m + n) extra space, inputs untouched, and no final reversal because prepending builds
the answer in the right order.

Pick reversal when memory is the constraint and you own the lists; pick stacks by default,
because not mutating your inputs is the safer contract. Both are O(m + n) time.
""",
    """
Recursion can't line the digits up by itself, because it walks both lists in step from the
front. So first measure both lengths and pad the shorter one with leading zeros (or advance
the longer one by the difference while copying its digits into the result). Then recurse down
both lists together; each call returns the carry it produced, and the caller adds that carry
to its own two digits on the way back up. A carry left at the top becomes the new head.

It leaves the inputs untouched, but the call stack is O(max(m, n)) deep. Python's default
recursion limit is about 1,000 frames, so a 30,000-digit list raises `RecursionError`. In Java
or C++ the stack is larger but still finite. Mention it as an option and say why you'd use
explicit stacks in Python.
""",
    """
It works in Python because integers have no size limit:

```python
def add_two_numbers(l1, l2):
    def value(node):
        n = 0
        while node:
            n, node = n * 10 + node.val, node.next
        return n
    head = None
    for ch in reversed(str(value(l1) + value(l2))):
        head = ListNode(int(ch), head)
    return head
```

Say why it's not what the interviewer wants: the question tests carry handling on a linked
list, and in Java the number overflows `long` after 19 digits. In Python it has limits too:
building the int is O(n^2) for very long inputs (each `n * 10 + d` copies a growing number),
and since Python 3.11 `str()` of an int with more than 4,300 digits raises `ValueError` by
default, so this version fails the 50,000-digit test. Offer it as a one-liner, then write the
digit-by-digit version.
""",
]
ADD_TWO["editorial"] = EDITORIALS["bb-add-two-numbers-ii"]
ADD_TWO["discussion_answers"] = DISCUSSION_ANSWERS["bb-add-two-numbers-ii"]

# ============================================================ duplicate records in a window
DUP_SOLUTION = '''from collections import deque

WINDOW = 60


def _parse(line: str) -> tuple[tuple[str, str], int]:
    _id, text, title, timestamp = (field.strip() for field in line.split(","))
    return (text, title), int(timestamp)


def find_duplicates(lines: list[str]) -> list[str]:
    last_seen = {}                       # (text, title) -> latest timestamp
    out = []
    for line in lines:
        key, t = _parse(line)
        if key in last_seen and t - last_seen[key] <= WINDOW:
            out.append(line)
        last_seen[key] = t
    return out


class DuplicateFilter:
    def __init__(self):
        self.last_seen = {}              # content -> latest timestamp, only inside the window
        self.order = deque()             # (timestamp, content) in arrival order

    def add(self, line: str) -> bool:
        key, t = _parse(line)
        while self.order and self.order[0][0] < t - WINDOW:
            old_t, old_key = self.order.popleft()
            if self.last_seen.get(old_key) == old_t:     # not seen again since: expired
                del self.last_seen[old_key]
        duplicate = key in self.last_seen
        self.last_seen[key] = t
        self.order.append((t, key))
        return duplicate

    def tracked(self) -> int:
        return len(self.last_seen)
'''

DUPLICATES = {
    "id": "bb-duplicate-records",
    "title": "Duplicate Records Within a Time Window",
    "difficulty": "Medium",
    "category": CATEGORY,
    "stage": "Phone screen",
    "tags": ["sliding window", "hash map", "deque", "streaming", "parsing"],
    "entry": "find_duplicates",
    "mode": "script",
    "target_minutes": 30,
    "timeout": 30,
    "description": """
*A Bloomberg senior phone screen, reported in July 2026. Candidates often call it "the LRU
question", but it's sliding-window duplicate detection: the LRU-like part is only evicting
expired entries. Spotting that late cost one candidate a lot of time.*

A stream of log records arrives, one line each: `id, text, title, timestamp` (fields separated
by commas, with optional spaces; no field contains a comma; the timestamp is an integer number
of seconds). Records arrive in **non-decreasing** timestamp order.

A record is a **duplicate** when an earlier record with the same content has a timestamp **no
more than 60 seconds** before it.

The report says to clarify two things before coding. This version fixes them as follows:

- **Same content** means the same `(text, title)` pair. The id never matters.
- **Output:** the original lines, unchanged, in input order.
- 60 seconds counts: a match exactly 60 seconds earlier is a duplicate; 61 seconds is not.
""",
    "parts": [
        {
            "title": "Find the duplicates",
            "description": """
```python
def find_duplicates(lines: list[str]) -> list[str]: ...
```

```python
find_duplicates([
    "id1, t1, t1, 2",
    "id2, t2, t2, 4",
    "id3, t1, t1, 50",
    "id4, t1, t1, 80",
])
# ["id3, t1, t1, 50", "id4, t1, t1, 80"]
```

`id3` repeats `id1`'s content 48 seconds later. `id4` repeats `id3`'s content 30 seconds
later: inside the window relative to `id3`, even though it's 78 seconds after `id1`. A
duplicate still counts as the latest occurrence of its content.
""",
        },
        {
            "title": "Bounded memory",
            "description": """
The explicit follow-up: memory must be bounded by the **window**, not by the stream. Once a
tracked content's latest record is more than 60 seconds older than the current record, it can
never match again, so remove it.

```python
class DuplicateFilter:
    def add(self, line: str) -> bool: ...   # True if this record is a duplicate
    def tracked(self) -> int: ...           # how many contents are tracked right now
```

`add` takes records in timestamp order. When `add` returns, the tracking structure holds
**exactly** the contents whose latest record is at most 60 seconds older than the record just
added (that includes the record just added). `tracked()` returns how many there are; it's
`0` before the first record.

```python
f = DuplicateFilter()
f.add("a, x, y, 0")     # False   tracked() == 1
f.add("b, z, y, 30")    # False   tracked() == 2
f.add("c, x, y, 60")    # True    tracked() == 2   (x, y) was seen at 0: exactly 60 s
f.add("d, q, y, 95")    # False   tracked() == 2   z (30) expired: 95 - 30 > 60
f.add("e, z, y, 100")   # False   tracked() == 3   z was dropped, so it's new again
```
""",
        },
    ],
    "discussion": [
        "Why is this not really an LRU cache problem, and what would go wrong if you built one with a fixed capacity?",
        "The records can arrive out of timestamp order, by up to a few seconds. What changes?",
        "The stream is far too large for one machine. How would you split the work so duplicates are still found?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `line.split(",")` and `field.strip()` parse a row; a generator expression unpacks straight
  into four names.
- A `tuple` like `(text, title)` is hashable, so it's a dict key directly (no `Objects.hash`).
- `collections.deque` gives O(1) `append` and `popleft` (Java's `ArrayDeque`).
- `d.get(key) == value` checks and reads in one step without a `KeyError`.
""",
    "starter": '''def find_duplicates(lines: list[str]) -> list[str]:
    pass


class DuplicateFilter:
    def __init__(self):
        pass

    def add(self, line: str) -> bool:
        pass

    def tracked(self) -> int:
        pass
''',
    "solution": DUP_SOLUTION,
    "tests": [
        T(1, """
            result = find_duplicates(["id1, t1, t1, 2", "id2, t2, t2, 4", "id3, t1, t1, 50", "id4, t1, t1, 80"])
        """, ["id3, t1, t1, 50", "id4, t1, t1, 80"], label="example"),
        T(1, """
            result = [find_duplicates([]), find_duplicates(["a, x, y, 5"]),
                      find_duplicates(["a, x, y, 0", "b, x, y, 60", "c, x, y, 121"])]
        """, [[], [], ["b, x, y, 60"]], label="empty; one record; exactly 60 s counts, 61 doesn't"),
        T(1, """
            result = find_duplicates(["a, x, y, 0", "b, x, z, 10", "c, w, y, 20", "d, x, y, 30", "e, x, z, 30"])
        """, ["d, x, y, 30", "e, x, z, 30"], label="content is the (text, title) pair"),
        T(1, """
            result = find_duplicates(["a,x,y,7", "b,  x ,y,   7", "a, x, y, 8"])
        """, ["b,  x ,y,   7", "a, x, y, 8"], label="spaces around fields; same second; ids don't matter"),
        T(1, """
            lines = [f"id{i}, text{i % 50}, title, {i}" for i in range(200_000)]
            out = find_duplicates(lines)
            result = [len(out), out[0], out[-1]]
        """, [199_950, "id50, text0, title, 50", "id199999, text49, title, 199999"],
          label="200,000 records", time_limit_ms=2000),
        T(2, """
            f = DuplicateFilter()
            result = [f.tracked()]
            for line in ["a, x, y, 0", "b, z, y, 30", "c, x, y, 60", "d, q, y, 95", "e, z, y, 100"]:
                result.append([f.add(line), f.tracked()])
        """, [0, [False, 1], [False, 2], [True, 2], [False, 2], [False, 3]], label="example"),
        T(2, """
            f = DuplicateFilter()
            lines = ["id1, t1, t1, 2", "id2, t2, t2, 4", "id3, t1, t1, 50", "id4, t1, t1, 80"]
            result = [[f.add(line) for line in lines], f.tracked()]
        """, [[False, False, True, True], 1], label="part 1 example; t2 has expired at 80"),
        T(2, """
            f = DuplicateFilter()
            result = [[f.add("a, x, y, 0"), f.add("b, x, y, 50"), f.add("c, x, y, 111")], f.tracked()]
        """, [[False, True, False], 1], label="a refreshed entry expires from its latest time"),
        T(2, """
            f = DuplicateFilter()
            result = [f.add("a, x, y, 5"), f.add("b, x, y, 5"), f.add("c, w, w, 66"), f.tracked(), f.add("d, x, y, 66")]
        """, [False, True, False, 1, False], label="same second twice, then both expire together"),
        T(2, """
            f = DuplicateFilter()
            for i in range(100_000):
                f.add(f"r{i}, msg{i}, t, {i}")
            result = [f.tracked(), f.add("x, msg99950, t, 100000"), f.add("y, msg10, t, 100000")]
        """, [61, True, False], label="100,000 unique records: memory stays at the window", time_limit_ms=2000),
        T(2, """
            f = DuplicateFilter()
            flags = [f.add(f"r{i}, msg{i % 7}, t, {i * 20}") for i in range(30_000)]
            result = [sum(flags), f.tracked()]
        """, [0, 4], label="each content returns every 140 s: never a duplicate", time_limit_ms=2000),
    ],
}

EDITORIALS["bb-duplicate-records"] = [
    """
**What this part adds:** report each record whose content appeared within the last 60 seconds.

**How to spot it:** "a stream, ordered by time, and 'within the last N seconds'": a sliding
window over time. "Has this content appeared recently?" is a hash-map lookup. The trap is
the name candidates give it ("the LRU question"): nothing here has a capacity or evicts by
recency of use; entries leave the window because of **time**.

**Brute force:** for each record, scan every earlier record for the same content within 60
seconds. O(n^2), and it keeps the whole stream in memory.

**Idea:** a dict from content to the **latest** timestamp it appeared. Since timestamps only
grow, the latest earlier occurrence is the closest one, so it's the only one worth checking:
the record is a duplicate when `t - last_seen[key] <= 60`. Then update `last_seen[key] = t`,
duplicate or not.

**Walkthrough** the example:

```text
id1 (t1,t1) at 2    last_seen {t1: 2}                 new
id2 (t2,t2) at 4    last_seen {t1: 2, t2: 4}          new
id3 (t1,t1) at 50   50 - 2 = 48 <= 60   duplicate     last_seen t1 = 50
id4 (t1,t1) at 80   80 - 50 = 30 <= 60  duplicate     (80 - 2 = 78 wouldn't be)
```

**Steps:**

1. Parse each line: split on `,`, strip each field, key = `(text, title)`, `t = int(...)`.
2. If the key is in `last_seen` and `t - last_seen[key] <= 60`, keep the line.
3. Set `last_seen[key] = t`.

**Complexity:** O(n) time. Memory grows with the number of distinct contents (part 2 fixes it).

**Pitfalls:**

- Keeping the **first** occurrence's time instead of the latest: `id4` would be missed.
- `< 60` instead of `<= 60`: the boundary the statement settles.
- Keying on the id, or on the text alone.
""",
    """
**What this part adds:** drop entries that can't match any more, so memory stays proportional
to the window.

**Idea:** keep a deque of `(timestamp, content)` in arrival order next to the dict. Before
handling a record at time `t`, pop from the left while the oldest entry is older than
`t - 60`. Popping an entry only deletes the content from the dict if the dict still holds
**that** timestamp; if the content was seen again later, the dict holds a newer time and the
old deque entry is stale, so skip it. The content's newer entry is further right and expires
later on its own.

**Walkthrough** the part's example:

```text
a (x,y) 0     deque [(0,xy)]                         dict {xy:0}              new
b (z,y) 30    deque [(0,xy),(30,zy)]                 dict {xy:0, zy:30}       new
c (x,y) 60    nothing older than 0                   xy in dict: duplicate    dict {xy:60, zy:30}
d (q,y) 95    pop (0,xy): dict has 60, stale, skip;  pop (30,zy): 30 < 35, delete zy
              dict {xy:60, qy:95}                    new, tracked 2
e (z,y) 100   nothing older than 40                  zy not in dict: new      tracked 3
```

**Complexity:** amortized O(1) per record: each record enters and leaves the deque once.
Memory is O(records in the last 60 seconds), not O(stream).

**Pitfalls:**

- Deleting from the dict whenever its deque entry expires, even when the content was seen
  again: that forgets a live entry and misses the next duplicate.
- Checking for a duplicate **before** evicting: an expired entry would still match. (With
  `<= 60` checks it's harmless; with a bare `key in dict` it's a bug.)
- Scanning the whole dict for expired entries on every record: correct, but O(n) per record.

**Follow-ups:** out-of-order records (discussion); a key that's a hash of the content to save
memory on long text; several windows at once (1 minute and 1 hour) sharing one parse.
""",
]

DISCUSSION_ANSWERS["bb-duplicate-records"] = [
    """
An LRU cache evicts by **capacity**: when it's full, the least recently used entry goes,
however recent it is. This problem evicts by **time**: an entry goes when it's more than 60
seconds old, however much room there is. The only overlap is the bookkeeping, an ordered
structure next to a dict, so that the oldest entry is found in O(1).

With a fixed-capacity LRU you'd get both errors: during a burst (more than capacity distinct
contents within 60 seconds) live entries get evicted and real duplicates are missed; during a
quiet period stale entries stay forever and old content is reported as a duplicate. Say this
early in the round: naming the pattern correctly is what the report says candidates lost time
on.
""",
    """
With bounded lateness, say up to `d` seconds, there are two common designs:

- **Buffer and reorder:** hold records in a min-heap by timestamp and release a record only
  once the newest timestamp seen is more than `d` past it. Released records are in order, so
  the part 2 code runs unchanged. The cost is `d` seconds of delay and a buffer of `d`
  seconds' records.
- **Keep a wider window:** keep entries for `60 + d` seconds and compare times directly
  (`abs(t - other) <= 60`), storing **all** timestamps per content in the window, not just
  the latest, because a late record can fall between two earlier ones. Expire by the newest
  time seen minus `60 + d`.

Also decide what "duplicate" means when the late record is the earlier one: is the record
that arrived first, but happened later, the duplicate? Ask; the in-order version never faces it.
""",
    """
Partition by **content**: hash `(text, title)` to choose the worker, so every record with the
same content goes to the same machine. Each worker then runs the part 2 code on its own slice,
and no duplicate can span two workers. Partitioning by time, or round robin, would split
matching records across machines and miss duplicates.

Each worker still needs its slice in timestamp order. If records come from several producers,
merge each worker's inputs by timestamp, or use the reorder buffer from the previous answer.
A popular content (a hot key) puts all its records on one machine, but deduplication per key
is O(1), so that's usually fine. Outputs from all workers are merged afterwards if the caller
needs one ordered stream.
""",
]
DUPLICATES["editorial"] = EDITORIALS["bb-duplicate-records"]
DUPLICATES["discussion_answers"] = DISCUSSION_ANSWERS["bb-duplicate-records"]

# ============================================================ longest palindromic substring
PAL_SOLUTION = '''def longest_palindrome(s: str) -> str:
    n = len(s)
    best_start, best_len = 0, 0
    for center in range(n):
        for left, right in ((center, center), (center, center + 1)):   # odd, then even length
            while left >= 0 and right < n and s[left] == s[right]:
                left -= 1
                right += 1
            length = right - left - 1           # the loop stopped one step past each end
            if length > best_len:               # strictly longer: ties keep the leftmost
                best_start, best_len = left + 1, length
    return s[best_start:best_start + best_len]
'''

PALINDROME = {
    "id": "bb-longest-palindrome",
    "title": "Longest Palindromic Substring",
    "difficulty": "Medium",
    "category": CATEGORY,
    "stage": "Phone screen",
    "tags": ["strings", "two pointers", "expand around center"],
    "entry": "longest_palindrome",
    "target_minutes": 20,
    "description": """
*LeetCode 5, reported from a Bloomberg phone screen where it was asked together with Validate
BST. Expand-around-center is the expected baseline; "can you do better?" points at Manacher's
O(n) algorithm, which is enough to describe.*

Return the longest substring of `s` (a contiguous run of characters) that reads the same
forwards and backwards. `1 <= len(s) <= 3,000`; `s` holds English letters and digits only,
and case matters (`"Aa"` is not a palindrome).

When several have the longest length, return the one that starts **first** (LeetCode accepts
any of them; here it's fixed so the tests can check one answer).

```
longest_palindrome("babad")   ->  "bab"     ("aba" is as long but starts later)
longest_palindrome("cbbd")    ->  "bb"
longest_palindrome("a")       ->  "a"
longest_palindrome("ac")      ->  "a"
```

Strings here can have up to 3,000 characters, so checking every substring is too slow.
""",
    "discussion": [
        "The interviewer asks \"can you do better than O(n^2)?\". What would you say about Manacher's algorithm?",
        "How would you solve it with dynamic programming, and why is expand-around-center usually the better choice in an interview?",
        "How do you test this function, and which inputs catch the usual bugs?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `s[i:j]` slices a substring (end excluded), like `substring(i, j)`; `s[::-1]` reverses one,
  but building and reversing every substring is the slow brute force.
- Keep the answer as a start and a length and slice once at the end, instead of slicing on
  every improvement.
- `for left, right in ((c, c), (c, c + 1)):` runs the odd and even cases with one loop body.
""",
    "starter": '''def longest_palindrome(s: str) -> str:
    pass
''',
    "solution": PAL_SOLUTION,
    "tests": [
        {"args": ["babad"], "expected": "bab", "label": "example: the leftmost of two"},
        {"args": ["cbbd"], "expected": "bb", "label": "even length"},
        {"args": ["a"], "expected": "a", "label": "one character"},
        {"args": ["ac"], "expected": "a", "label": "no repeat: the first character"},
        {"args": ["forgeeksskeegfor"], "expected": "geeksskeeg", "label": "even length in the middle"},
        {"args": ["abacdfgdcaba"], "expected": "aba", "label": "a reversed copy isn't a palindrome"},
        {"args": ["aaaa"], "expected": "aaaa", "label": "all the same"},
        {"args": ["abcbaxyzzyxq"], "expected": "xyzzyx", "label": "the longer one comes second"},
        {"args": ["racecar"], "expected": "racecar", "label": "the whole string"},
        {"gen": textwrap.dedent("""
            import random
            rng = random.Random(42)
            s = "".join(rng.choice("ab") for _ in range(3000))
            best = ""
            for c in range(len(s)):
                for l, r in ((c, c), (c, c + 1)):
                    while l >= 0 and r < len(s) and s[l] == s[r]:
                        l -= 1
                        r += 1
                    if r - l - 1 > len(best):
                        best = s[l + 1:r]
            args = [s]
            expected = best
        """).strip(), "label": "3,000 random characters", "time_limit_ms": 1000},
        {"gen": 'args = ["ab" * 1000 + "c" + "ba" * 1000]\nexpected = args[0]',
         "label": "2,001 characters, all one palindrome", "time_limit_ms": 1500},
    ],
}

EDITORIALS["bb-longest-palindrome"] = """
**How to spot it:** "longest palindromic **substring**" (contiguous). Every palindrome has a
center, and from the center outwards it's symmetric, so grow each center outwards: two
pointers moving apart.

**Brute force:** check every substring with `sub == sub[::-1]`: O(n^2) substrings, each O(n)
to check, O(n^3). Fine for 20 characters, hopeless for 3,000.

**Idea:** there are `2n - 1` centers: each character (odd lengths) and each gap between two
neighbours (even lengths). From each center move `left` down and `right` up while the
characters match. When the loop stops, the palindrome is `s[left + 1:right]`, of length
`right - left - 1`. Keep the longest; replacing it only when strictly longer keeps the
leftmost among equal lengths, because centers are visited left to right.

**Walkthrough** `babad`:

```text
center 0 'b'      odd: b                      even 'ba': no
center 1 'a'      odd: a -> bab (b == b) -> stop at the ends      best = bab (start 0)
center 2 'b'      odd: b -> aba -> stop (b != d)                  3, not longer: keep bab
center 3 'a'      odd: a -> stop (b != d)
center 4 'd'      odd: d                                           answer: bab
```

**Steps:**

1. `best_start, best_len = 0, 0`.
2. For each `center`, for `(left, right)` in `(center, center)` and `(center, center + 1)`:
   expand while in bounds and equal.
3. `length = right - left - 1`; if it's longer than `best_len`, store `left + 1` and `length`.
4. Return `s[best_start:best_start + best_len]`.

**Complexity:** O(n^2) time in the worst case (`"aaaa..."`), O(1) extra space. On typical
strings the expansions stop quickly, so it runs close to O(n).

**Pitfalls:**

- Forgetting the even centers: `cbbd` returns `c` instead of `bb`.
- Off by one when reading the result: after the loop `left` and `right` are one step
  **past** the palindrome.
- Comparing `s` with its reverse to find the longest common substring: `abacdfgdcaba` has
  `abacd` reversed as `dcaba`, which isn't a palindrome.

**Follow-ups:** Manacher's O(n) algorithm (discussion); count all palindromic substrings
(LeetCode 647, the same expansion, summing instead of keeping the best); the longest
palindromic **subsequence** (LeetCode 516, a 2-D DP).
"""

DISCUSSION_ANSWERS["bb-longest-palindrome"] = [
    """
Yes: Manacher's algorithm finds it in O(n). Describe the idea rather than code it:

- Insert a separator between characters (`#a#b#a#`) so every palindrome has odd length and
  one loop handles both cases.
- Keep `radius[i]` for each center and the palindrome reaching furthest right so far,
  `[center - r, center + r]`.
- For a new center `i` inside that palindrome, its mirror `2 * center - i` already has a
  radius, and by symmetry `i`'s radius is at least `min(radius[mirror], right - i)`. Start
  expanding from there instead of from zero.
- Every successful expansion moves the right edge forwards, which can only happen n times, so
  the total work is O(n).

In an interview, code expand-around-center, then explain this reuse of the mirror's radius
and the amortized argument. Few interviewers expect Manacher from memory.
""",
    """
`dp[i][j]` is true when `s[i..j]` is a palindrome: true when `s[i] == s[j]` and the inside
`s[i+1..j-1]` is a palindrome (or has length 0 or 1). Fill by increasing length and track the
longest true cell.

```python
def longest_palindrome(s):
    n, start, best = len(s), 0, 1
    dp = [[False] * n for _ in range(n)]
    for length in range(1, n + 1):
        for i in range(n - length + 1):
            j = i + length - 1
            dp[i][j] = s[i] == s[j] and (length <= 2 or dp[i + 1][j - 1])
            if dp[i][j] and length > best:
                start, best = i, length
    return s[start:start + best]
```

Same O(n^2) time, but O(n^2) memory (9 million cells for 3,000 characters) and more index
juggling. Expand-around-center has the same time with O(1) space and fewer places to get an
index wrong, which is why it's the expected answer.
""",
    """
Cover each way the code can go wrong:

- One character (`"a"`), two different (`"ac"`, should return the first), two equal (`"aa"`).
- Odd and even answers (`"babad"`, `"cbbd"`): catches a missing even center.
- The answer at the very start, the very end, and the whole string (`"racecar"`): catches
  off-by-one errors at the bounds.
- Two answers of equal length: checks the tie rule you agreed on.
- A trap for the reverse-and-compare idea: `"abacdfgdcaba"` should give `"aba"`.
- `"a" * 3000` for the worst-case running time.

Then compare against the O(n^3) brute force on a few thousand short random strings over
`"ab"`; small alphabets produce lots of palindromes and ties.
""",
]
PALINDROME["editorial"] = EDITORIALS["bb-longest-palindrome"]
PALINDROME["discussion_answers"] = DISCUSSION_ANSWERS["bb-longest-palindrome"]

# ============================================================ active users
ACTIVE_SOLUTION = '''import heapq
from collections import Counter, deque

WINDOW = 300


class ActiveUsers:
    """Part 1: events arrive in timestamp order."""

    def __init__(self):
        self.events = deque()            # (timestamp, user) in arrival order
        self.counts = Counter()          # user -> events still in the window

    def add(self, timestamp: int, user_id: str) -> None:
        self.events.append((timestamp, user_id))
        self.counts[user_id] += 1

    def get_active_users(self, current_timestamp: int) -> int:
        while self.events and self.events[0][0] < current_timestamp - WINDOW:
            _, user = self.events.popleft()
            self.counts[user] -= 1
            if self.counts[user] == 0:
                del self.counts[user]
        return len(self.counts)


class LateActiveUsers:
    """Part 2: events can arrive late, so expire the oldest timestamp first with a min-heap."""

    def __init__(self):
        self.heap = []                   # (timestamp, user), smallest timestamp on top
        self.counts = Counter()

    def add(self, timestamp: int, user_id: str) -> None:
        heapq.heappush(self.heap, (timestamp, user_id))
        self.counts[user_id] += 1

    def get_active_users(self, current_timestamp: int) -> int:
        while self.heap and self.heap[0][0] < current_timestamp - WINDOW:
            _, user = heapq.heappop(self.heap)
            self.counts[user] -= 1
            if self.counts[user] == 0:
                del self.counts[user]
        return len(self.counts)
'''

ACTIVE = {
    "id": "bb-active-users",
    "title": "Active Users in the Last Five Minutes",
    "difficulty": "Medium",
    "category": CATEGORY,
    "stage": "Phone screen",
    "tags": ["sliding window", "hash map", "deque", "heap", "design", "streaming"],
    "entry": "ActiveUsers",
    "mode": "script",
    "target_minutes": 30,
    "timeout": 30,
    "description": """
*A Bloomberg phone screen, reported in May 2026. The traps are the same user appearing many
times inside the window, the exact five-minute boundary, and whether timestamps arrive in
order.*

Build a request-log aggregator. Each event has an integer timestamp (seconds) and a user id.
A user is **active** at time `c` if they have at least one event with a timestamp from
`c - 300` to `c`, **both included**. The interviewer probes the `c - 300` edge; this version
includes it, so an event exactly five minutes old still counts.

`get_active_users` returns the number of **distinct** active users, not the number of events.

In both parts, the `current_timestamp` values passed to `get_active_users` never decrease,
and each one is at least every timestamp added before that call (no events from the future).
""",
    "parts": [
        {
            "title": "Events in order",
            "description": """
```python
class ActiveUsers:
    def add(self, timestamp: int, user_id: str) -> None: ...
    def get_active_users(self, current_timestamp: int) -> int: ...
```

Timestamps passed to `add` never decrease.

```python
a = ActiveUsers()
a.add(10, "alice")
a.add(20, "bob")
a.add(30, "alice")
a.get_active_users(300)    # 2    alice (10, 30) and bob (20); counted once each
a.get_active_users(310)    # 2    10 is exactly 300 s before 310: still included
a.get_active_users(311)    # 2    alice's event at 10 expired, but her event at 30 hasn't
a.get_active_users(321)    # 1    bob (20) expired
a.get_active_users(331)    # 0
```

`get_active_users` is called often, so it must not scan every event each time.
""",
        },
        {
            "title": "Late events",
            "description": """
```python
class LateActiveUsers:
    def add(self, timestamp: int, user_id: str) -> None: ...
    def get_active_users(self, current_timestamp: int) -> int: ...
```

Same rules, except events can now arrive **late**: `add` can receive a timestamp smaller than
ones already added, in any order. `get_active_users(c)` still counts the distinct users with at
least one event **added before the call** whose timestamp is from `c - 300` to `c`. A late
event whose timestamp is already below `c - 300` for the latest `c` can never count again
(query times never decrease), so it never makes its user active.

```python
a = LateActiveUsers()
a.add(100, "alice")
a.add(400, "bob")
a.add(50, "carol")         # arrives late
a.get_active_users(400)    # 2    alice (100) and bob; carol's event at 50 is outside 100..400
a.add(350, "dave")         # late, but inside the window
a.get_active_users(401)    # 2    bob and dave; alice (100) expired at 401
```

A first-in, first-out queue no longer works: the oldest event isn't always at the front.
""",
        },
    ],
    "discussion": [
        "Every user appears many times inside the window. Why does a per-user count work where a set of users doesn't?",
        "The events no longer fit on one machine. How would you shard them, and how do you combine the counts?",
        "`get_active_users` is called thousands of times a second. What can you cache or precompute, and what are the limits?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `collections.deque`: `append` and `popleft` are O(1) (`ArrayDeque`).
- `collections.Counter` is a dict whose missing keys read as 0; `del counts[user]` when it
  reaches 0 so `len(counts)` is the number of distinct users.
- Java's `TreeMap` has no direct equivalent in the standard library. A `heapq` min-heap of
  `(timestamp, user)` tuples gives the oldest event in O(log n), which is all expiry needs.
""",
    "starter": '''class ActiveUsers:
    def __init__(self):
        pass

    def add(self, timestamp: int, user_id: str) -> None:
        pass

    def get_active_users(self, current_timestamp: int) -> int:
        pass


class LateActiveUsers:
    def __init__(self):
        pass

    def add(self, timestamp: int, user_id: str) -> None:
        pass

    def get_active_users(self, current_timestamp: int) -> int:
        pass
''',
    "solution": ACTIVE_SOLUTION,
    "tests": [
        T(1, """
            a = ActiveUsers()
            a.add(10, "alice")
            a.add(20, "bob")
            a.add(30, "alice")
            result = [a.get_active_users(c) for c in (300, 310, 311, 321, 331)]
        """, [2, 2, 2, 1, 0], label="example"),
        T(1, """
            a = ActiveUsers()
            first = a.get_active_users(0)
            a.add(0, "u")
            result = [first, a.get_active_users(0), a.get_active_users(300), a.get_active_users(301)]
        """, [0, 1, 1, 0], label="empty; exactly 300 s is included, 301 isn't"),
        T(1, """
            a = ActiveUsers()
            for t in range(0, 100):
                a.add(t, "same")
            result = [a.get_active_users(100), a.get_active_users(399), a.get_active_users(400)]
        """, [1, 1, 0], label="one user, many events: counted once until the last expires"),
        T(1, """
            a = ActiveUsers()
            a.add(5, "a")
            a.add(5, "b")
            a.add(5, "a")
            out = [a.get_active_users(5)]
            a.add(400, "c")
            out.append(a.get_active_users(400))
            a.add(401, "a")
            out.append(a.get_active_users(700))
            result = out
        """, [2, 1, 2], label="same second; all expired; users come back"),
        T(1, """
            a = ActiveUsers()
            last = []
            for i in range(100_000):
                a.add(i, f"u{i % 500}")
                last.append(a.get_active_users(i))
            result = [last[0], last[299], last[499], last[-1]]
        """, [1, 300, 301, 301], label="100,000 events, a query after each", time_limit_ms=2000),
        T(2, """
            a = LateActiveUsers()
            a.add(100, "alice")
            a.add(400, "bob")
            a.add(50, "carol")
            out = [a.get_active_users(400)]
            a.add(350, "dave")
            out.append(a.get_active_users(401))
            result = out
        """, [2, 2], label="example"),
        T(2, """
            a = LateActiveUsers()
            a.add(500, "x")
            a.add(200, "y")
            a.add(199, "z")
            result = [a.get_active_users(500), a.get_active_users(501)]
        """, [2, 1], label="a late event exactly on the boundary"),
        T(2, """
            a = LateActiveUsers()
            a.add(300, "p")
            a.add(10, "p")
            a.add(250, "q")
            out = [a.get_active_users(310)]
            out.append(a.get_active_users(551))
            out.append(a.get_active_users(601))
            result = out
        """, [2, 1, 0], label="a user's late event expires before their newer one"),
        T(2, """
            a = ActiveUsers()
            for t, u in [(10, "a"), (20, "b"), (30, "a")]:
                a.add(t, u)
            result = [a.get_active_users(c) for c in (300, 311, 321)]
        """, [2, 2, 1], label="part 1 still works"),
        T(2, """
            import random
            rng = random.Random(7)
            a = LateActiveUsers()
            now, out = 0, []
            for i in range(60_000):
                now += rng.randint(0, 2)
                a.add(max(0, now - rng.randint(0, 400)), f"u{rng.randint(0, 999)}")
                if i % 10 == 0:
                    out.append(a.get_active_users(now))
            result = [len(out), out[-1] > 0, max(out) <= 1000]
        """, [6000, True, True], label="60,000 late events", time_limit_ms=3000),
    ],
}

EDITORIALS["bb-active-users"] = [
    """
**What this part adds:** count distinct users with an event in the last 300 seconds, events in order.

**How to spot it:** "in the last five minutes" over a stream in time order: a sliding window
of **events**, with a queue that expires from the front. "Distinct users" on top of it means
a per-user count, because one user can have many events in the window.

**Brute force:** store every event; on each query, scan them all and put the users with
`c - 300 <= t <= c` in a set. O(n) per query, and memory grows forever.

**Idea:** a deque of `(timestamp, user)` and a `Counter` of events per user still in the
window. `add` appends and increments. A query pops from the front while the oldest timestamp
is `< c - 300`, decrementing that user's count and deleting the user at 0. What remains in the
counter is exactly the active users, so the answer is `len(counts)`.

**Walkthrough** the example:

```text
add 10 alice, 20 bob, 30 alice     deque [10a, 20b, 30a]   counts {alice: 2, bob: 1}
query 300: expire t < 0            nothing                  2
query 310: expire t < 10           nothing (10 is kept)     2
query 311: expire t < 11           pop 10a, alice -> 1      2
query 321: expire t < 21           pop 20b, bob -> 0, del   1
query 331: expire t < 31           pop 30a, alice -> 0      0
```

**Steps:**

1. `__init__`: `self.events = deque()`, `self.counts = Counter()`.
2. `add`: append `(t, user)`, `counts[user] += 1`.
3. Query: while the front is `< c - 300`, pop it and decrement (delete at 0).
4. Return `len(counts)`.

**Complexity:** `add` O(1). A query is O(k) for the k events it expires: amortized O(1) per
event over the stream. Memory is O(events in the window).

**Pitfalls:**

- A set of users instead of counts: removing a user when **one** of their events expires,
  even though a newer one is still in the window (the `311` query above).
- `<= c - 300` instead of `< c - 300`: drops the event that is exactly five minutes old.
  Decide the boundary, then write the test for it.
- Returning the number of events (`len(deque)`) instead of distinct users.
""",
    """
**What this part adds:** late events, so the oldest event isn't necessarily at the front.

**Idea:** expiry needs "the smallest timestamp still held", so swap the deque for a
**min-heap** of `(timestamp, user)`. Everything else stays: push and count in `add`; in a
query, pop from the heap while its smallest timestamp is `< c - 300`. A late event that's
already too old is simply popped by the next query, so it never counts.

**Walkthrough** the example:

```text
add 100 alice, 400 bob, 50 carol    heap [50c, 100a, 400b]
query 400: expire t < 100           pop 50c (carol -> 0)          {alice, bob}  2
add 350 dave                        heap [100a, 400b, 350d]
query 401: expire t < 101           pop 100a (alice -> 0)         {bob, dave}   2
```

With the part 1 deque, the front would be `100a` at the first query: it stops there and never
reaches `50c` behind `400b`, so carol would be counted.

**Complexity:** `add` O(log n); queries amortized O(log n) per expired event. Memory O(events
not yet expired).

**Pitfalls:**

- Keeping the deque and sorting it on every query: O(n log n) per query.
- Rejecting late events in `add` by comparing with the latest timestamp seen: an event 50
  seconds late is still inside the window and must count.

**Follow-ups:** the boundary rule as a parameter (inclusive or exclusive) with tests for both;
Java's `TreeMap<Long, Map<String, Integer>>` bucketed by timestamp is the same idea as the
heap; sharding and caching (discussion).
""",
]

DISCUSSION_ANSWERS["bb-active-users"] = [
    """
A set records only **whether** a user is in the window, not **how many** of their events
are. When the oldest event expires you'd remove the user from the set, even if they have a
newer event that's still inside: in the example, alice's event at 10 expires at 311 but her
event at 30 keeps her active until 331. With a set you either remove her too early or have to
rescan the window to check.

A per-user count makes expiry exact and O(1): decrement when an event leaves, delete the user
at zero, and `len(counts)` is the distinct count. The alternative is a dict of each user's
**latest** timestamp plus lazy cleanup (like the duplicate-records problem), which also works
because only the newest event matters for "is this user active".
""",
    """
Shard by **user id** (hash it), so all of a user's events land on one shard. Then each shard
counts its own distinct active users, and the global answer is the **sum** of the shard
counts: no user can be counted on two shards.

Sharding by timestamp (or round robin) breaks that: the same user can appear on several
shards, and summing double counts. You'd have to ship the user sets to one place and union
them, which defeats the point. If an approximate answer is fine, a HyperLogLog sketch per
shard can be merged instead of exact sets.

Every shard must use the same `current_timestamp` for a query, and each shard needs its
events in order (or the heap from part 2) to expire correctly.
""",
    """
- **Lazy cleanup already helps:** queries only do work for events that expire, so frequent
  queries are cheap: each event is expired once, however many queries there are.
- **Cache by timestamp:** if many calls use the same `current_timestamp` (same second),
  return the cached answer. A different timestamp is a different window, so the cache is only
  valid until the next second or the next `add` inside the window.
- **Background cleanup:** a timer that expires events every second keeps queries O(1), at the
  cost of a thread and locking.
- **Per-second buckets:** keep one counter of users per second, so expiry removes a whole
  second at once; with heavy traffic that's far fewer heap or deque operations.

State the trade-off: every cache must be invalidated by new events and by time moving on.
""",
]
ACTIVE["editorial"] = EDITORIALS["bb-active-users"]
ACTIVE["discussion_answers"] = DISCUSSION_ANSWERS["bb-active-users"]

# ============================================================ find the tree root
ROOT_SOLUTION = '''def find_root(edges: list) -> str:
    nodes, children = set(), set()
    for parent, kids in edges:
        nodes.add(parent)
        nodes.update(kids)
        children.update(kids)
    (root,) = nodes - children           # a valid tree has exactly one
    return root


def find_roots(edges: list) -> list[str]:
    parent_of, kids_of, nodes = {}, {}, set()
    for parent, kids in edges:
        nodes.add(parent)
        for kid in kids:
            nodes.add(kid)
            if parent_of.setdefault(kid, parent) != parent:
                raise ValueError(f"{kid} has two parents: {parent_of[kid]} and {parent}")
            kids_of.setdefault(parent, set()).add(kid)
    roots = sorted(nodes - parent_of.keys())
    seen, stack = set(roots), list(roots)
    while stack:                         # every node must hang below some root
        for kid in kids_of.get(stack.pop(), ()):
            if kid not in seen:
                seen.add(kid)
                stack.append(kid)
    if len(seen) != len(nodes):
        raise ValueError("cycle: some nodes can't be reached from any root")
    return roots


class RootTracker:
    def __init__(self):
        self.children = set()
        self.candidates = set()          # seen as a parent, never as a child (so far)

    def add(self, node: str, children: list[str]) -> list[str]:
        if node not in self.children:
            self.candidates.add(node)
        for kid in children:
            self.children.add(kid)
            self.candidates.discard(kid)
        return sorted(self.candidates)
'''

ROOT = {
    "id": "bb-tree-root",
    "title": "Find the Tree Root from an Edge List",
    "difficulty": "Easy",
    "category": CATEGORY,
    "stage": "Phone screen / onsite",
    "tags": ["trees", "graph", "hash map", "sets"],
    "entry": "find_root",
    "mode": "script",
    "target_minutes": 25,
    "timeout": 30,
    "description": """
*Reported from Bloomberg in February 2026 (phone screen and onsite coding), as a warm-up: the
input may contain duplicates or noise, and a harder follow-up reuses the same edge format. The
report doesn't describe that follow-up (it calls it "bucketize by boundary"), so it isn't
included here; the three parts are the report's own follow-ups.*

A tree of log nodes is described by entries `[node, [children]]`. A node can appear in several
entries, an entry or a child can be repeated (noise), and a leaf may never appear as a parent.
Node names are strings.

```python
edges = [("A", ["B", "C"]), ("B", ["D"]), ("C", ["E", "F"])]
#        A
#      /   \\
#     B     C
#     |    / \\
#     D   E   F
```

The **root** is the node that never appears as anyone's child.

Keep it quick (this is the warm-up before a harder question), and keep the code modular.
""",
    "parts": [
        {
            "title": "Find the root",
            "description": """
```python
def find_root(edges: list) -> str: ...
```

The input describes exactly one tree (repeated entries aside), so exactly one node has no
parent.

```python
find_root([("A", ["B", "C"]), ("B", ["D"]), ("C", ["E", "F"])])   # "A"
find_root([("B", ["D"]), ("A", ["B"]), ("A", ["B"])])             # "A"   order and repeats don't matter
find_root([("solo", [])])                                         # "solo"
```
""",
        },
        {
            "title": "Forests and bad input",
            "description": """
```python
def find_roots(edges: list) -> list[str]: ...
```

Now the input may be a **forest**: return every root, sorted. And it may be broken; raise
`ValueError` when:

- a node has **two different parents** (the same parent listed twice is just a repeat), or
- some node can't be reached from any root (it's on a **cycle**, including a node that is its
  own child, or a cycle with no root at all).

An empty list has no nodes: return `[]`.

```python
find_roots([("A", ["B"]), ("X", ["Y"]), ("B", ["C"])])   # ["A", "X"]
find_roots([("A", ["B"]), ("C", ["B"])])                 # ValueError: B has two parents
find_roots([("A", ["B"]), ("B", ["A"])])                 # ValueError: no root, a cycle
find_roots([("R", ["S"]), ("P", ["Q"]), ("Q", ["P"])])   # ValueError: P and Q can't be reached from R
```
""",
        },
        {
            "title": "Streaming",
            "description": """
```python
class RootTracker:
    def add(self, node: str, children: list[str]) -> list[str]: ...
```

Entries now arrive one at a time. After each `add`, return the current root candidates,
sorted: the nodes seen **as a parent** so far that haven't appeared as anyone's child. No
validation in this part.

```python
t = RootTracker()
t.add("B", ["D"])         # ["B"]
t.add("A", ["B", "C"])    # ["A"]          B is now a child
t.add("X", [])            # ["A", "X"]
t.add("C", ["E", "F"])    # ["A", "X"]     C was already a child
```

Many entries arrive, so `add` must not rebuild everything from scratch each time.
""",
        },
    ],
    "discussion": [
        "Union-find also solves this. How, and when would it be worth the extra machinery?",
        "Your part 2 function raises `ValueError` for bad input. What other ways are there to report problems, and which would you pick for a log-processing service?",
        "The edge list is too big to fit in memory. How would you find the root?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- Set difference is an operator: `nodes - children`. `set.update(iterable)` adds many at once
  (`addAll`).
- `(root,) = some_set` unpacks a one-element set and raises if it has any other size: a cheap
  assertion.
- `d.setdefault(key, value)` inserts only if missing and returns what's stored, which makes
  "a second, different parent" a one-line check.
- `d.keys()` supports set operations too: `nodes - parent_of.keys()`.
""",
    "starter": '''def find_root(edges: list) -> str:
    pass


def find_roots(edges: list) -> list[str]:
    pass


class RootTracker:
    def __init__(self):
        pass

    def add(self, node: str, children: list[str]) -> list[str]:
        pass
''',
    "solution": ROOT_SOLUTION,
    "tests": [
        T(1, 'result = find_root([("A", ["B", "C"]), ("B", ["D"]), ("C", ["E", "F"])])', "A", label="example"),
        T(1, 'result = [find_root([("B", ["D"]), ("A", ["B"]), ("A", ["B"])]), find_root([("solo", [])])]',
          ["A", "solo"], label="order and repeats don't matter; a single node"),
        T(1, 'result = find_root([("C", ["E"]), ("A", ["B"]), ("A", ["C"]), ("B", ["D", "D"]), ("C", ["E", "F"])])',
          "A", label="a parent in several entries, a repeated child"),
        T(1, 'result = find_root([("leaf", []), ("top", ["mid"]), ("mid", ["leaf"])])',
          "top", label="a leaf listed with no children"),
        T(1, """
            import random
            edges = [(f"n{i}", [f"n{2 * i + 1}", f"n{2 * i + 2}"]) for i in range(50_000)]
            random.Random(3).shuffle(edges)
            result = find_root(edges + edges[:1000])
        """, "n0", label="100,001 nodes, shuffled, with repeats", time_limit_ms=1500),
        T(2, """
            result = [find_roots([("A", ["B"]), ("X", ["Y"]), ("B", ["C"])]), find_roots([]),
                      find_roots([("A", ["B", "C"]), ("B", ["D"]), ("C", ["E", "F"])])]
        """, [["A", "X"], [], ["A"]], label="example forest; empty; one tree"),
        T(2, """
            out = []
            for edges in ([("A", ["B"]), ("C", ["B"])], [("A", ["B"]), ("B", ["A"])],
                          [("R", ["S"]), ("P", ["Q"]), ("Q", ["P"])], [("A", ["A"])]):
                try:
                    out.append(find_roots(edges))
                except ValueError:
                    out.append("ValueError")
            result = out
        """, ["ValueError"] * 4, label="two parents; a cycle; a cycle beside a tree; a self-loop"),
        T(2, """
            result = [find_roots([("A", ["B"]), ("A", ["B"]), ("B", ["C"]), ("A", ["B"])]),
                      find_roots([("Z", []), ("M", ["N"]), ("A", [])])]
        """, [["A"], ["A", "M", "Z"]], label="the same parent repeated is fine; sorted roots"),
        T(2, """
            out = []
            for edges in ([("A", ["B"]), ("B", ["C"]), ("C", ["D"]), ("D", ["B"])],
                          [("A", ["B"]), ("B", ["C"]), ("D", ["C"])]):
                try:
                    out.append(find_roots(edges))
                except ValueError:
                    out.append("ValueError")
            result = out
        """, ["ValueError", "ValueError"], label="a loop back into the tree (B gets a second parent); two parents deep down"),
        T(2, """
            edges = [(f"n{i}", [f"n{i + 1}"]) for i in range(100_000)] + [(f"m{i}", []) for i in range(3)]
            result = find_roots(edges)
        """, ["m0", "m1", "m2", "n0"], label="a 100,001-node chain: no recursion", time_limit_ms=2000),
        T(3, """
            t = RootTracker()
            result = [t.add("B", ["D"]), t.add("A", ["B", "C"]), t.add("X", []), t.add("C", ["E", "F"])]
        """, [["B"], ["A"], ["A", "X"], ["A", "X"]], label="example"),
        T(3, """
            t = RootTracker()
            result = [t.add("A", []), t.add("A", []), t.add("B", ["A"]), t.add("C", ["B"]), t.add("B", [])]
        """, [["A"], ["A"], ["B"], ["C"], ["C"]], label="a root becomes a child; repeats"),
        T(3, """
            t = RootTracker()
            result = [t.add("A", ["B"]), t.add("B", ["A"])]
        """, [["A"], []], label="no validation: a cycle leaves no candidate"),
        T(3, """
            t = RootTracker()
            last = None
            for i in range(50_000 - 1, -1, -1):
                last = t.add(f"n{i}", [f"n{i + 1}"])
            first = RootTracker()
            for i in range(50_000):
                out = first.add(f"n{i}", [f"n{i + 1}"])
            result = [last, out]
        """, [["n0"], ["n0"]], label="50,000 adds in both orders", time_limit_ms=2000),
    ],
}

EDITORIALS["bb-tree-root"] = [
    """
**What this part adds:** find the one node that is never a child.

**How to spot it:** "root" = in-degree 0. You don't need to build the tree or traverse it:
collect who appears at all and who appears as a child, and take the difference.

**Brute force:** for each node, scan every entry to see whether it's anyone's child. O(n^2).

**Idea:** two sets. Add each parent and each child to `nodes`, and each child to `children`.
The root is the single element of `nodes - children`. Repeats are harmless: sets ignore them.

**Walkthrough** the example:

```text
(A, [B, C])   nodes {A, B, C}            children {B, C}
(B, [D])      nodes {A, B, C, D}         children {B, C, D}
(C, [E, F])   nodes {A, B, C, D, E, F}   children {B, C, D, E, F}
nodes - children = {A}
```

**Steps:**

1. `nodes, children = set(), set()`.
2. For each `(parent, kids)`: `nodes.add(parent)`, `nodes.update(kids)`, `children.update(kids)`.
3. `(root,) = nodes - children`; return it.

**Complexity:** O(n) time and space for n names in the input.

**Pitfalls:**

- Only adding parents to `nodes`: fine for the root, but it breaks as soon as you need the
  full node set (part 2).
- Returning `next(iter(...))` without checking the size: a forest or a cycle gives a wrong
  answer silently. Unpacking `(root,)` fails loudly.
""",
    """
**What this part adds:** several roots are allowed; two parents and cycles are errors.

**Idea:** record each child's parent with `setdefault`; a different parent for the same child
is the first error. The roots are the nodes with no parent. Every node has at most one parent
now, so the graph is a forest **exactly** when every node can be reached from some root; a
node that can't be reached is on a cycle (following its parents never ends at a root). So run
one DFS from all roots and compare the count reached with the number of nodes.

**Walkthrough** `[(R, [S]), (P, [Q]), (Q, [P])]`:

```text
parents: S -> R, Q -> P, P -> Q       roots = nodes without a parent = [R]
DFS from R reaches {R, S}             2 of 4 nodes: P and Q are a cycle -> ValueError
```

**Complexity:** O(n) time and space; the DFS uses an explicit stack, so a 100,000-node chain
is fine.

**Pitfalls:**

- Treating "no roots" as the only cycle case: a cycle can sit beside a valid tree.
- Flagging the same parent listed twice as "two parents".
- A recursive DFS on a long chain: Python's recursion limit.
""",
    """
**What this part adds:** answer after every entry, without recomputing from scratch.

**Idea:** keep the set of everything seen as a child, and a set of **candidates**. On
`add(node, kids)`: the node becomes a candidate unless it's already known as a child; each kid
goes into `children` and is discarded from the candidates. Return the sorted candidates. Each
`add` costs O(len(kids)) plus sorting the candidates, which are few when the input is mostly
one tree.

**Walkthrough** the example:

```text
add B [D]      children {D}          candidates {B}
add A [B, C]   children {D, B, C}    candidates {A}         B removed
add X []       children unchanged    candidates {A, X}
add C [E, F]   C is a child: not added; E, F become children   {A, X}
```

**Complexity:** O(k + r log r) per `add` for k children and r candidates.

**Pitfalls:**

- Recomputing `nodes - children` on every add: O(n) per call, O(n^2) in total.
- Adding a node as a candidate when it was already seen as a child earlier (C above).

**Follow-ups:** the unspecified "bucketize by boundary" question that reuses this format
(ask for its exact definition before coding); validating as you stream (keep `parent_of` and
flag a second parent at once; cycles need a check when an edge joins two existing nodes);
union-find for connectivity as edges arrive (discussion).
""",
]

DISCUSSION_ANSWERS["bb-tree-root"] = [
    """
Give each node an index, and `union(parent, child)` for every edge, always making the parent's
root the representative (attach the child's set under the parent's). With that rule each
set's representative is the topmost node in it, so after all edges the root is the node
whose representative is itself and that never appeared as a child. A union that finds both
already in the same set means a cycle.

It's more machinery than two sets for a one-off question. It earns its place when edges keep
arriving and you're asked "are X and Y in the same tree?" or "how many trees are there?" after
each one: union-find answers both in almost O(1) per operation, where the set approach would
need a traversal. Mention it, and use the sets unless the follow-up asks for connectivity.
""",
    """
Options, from strictest to most forgiving:

- **Raise** (`ValueError` with a clear message): right for a library whose callers must fix
  their input. Simple to test.
- **Return a result object**, e.g. `{"roots": [...], "errors": [...]}`, listing every
  problem found: better when the caller wants all problems at once (a validation report).
- **Log and skip** the bad entries and return the best answer: right for a log-processing
  service that mustn't stop on one malformed record, as long as the skipped entries are
  counted in metrics so a spike gets noticed.

For a service, the result object or log-and-skip is usually right: one corrupt log line
shouldn't break the pipeline. Whatever you pick, make the error message name the node and both
parents (or the cycle), and test each case.
""",
    """
You only need two facts about every node: "seen" and "seen as a child". So stream the file
once and keep just those sets; their size is the number of **distinct** nodes, not the number
of entries, which is often small enough.

If even the node set is too big: hash-partition by node name into k files, writing every
parent name as a `seen` record and every child as a `child` record to the file for its hash.
Each file fits in memory; within it, the nodes with a `seen` record but no `child` record are
roots. The same node always lands in the same file, so the answer is the union of the per-file
roots. This is the MapReduce version: map emits `(node, is_child)`, reduce keeps the nodes
whose records are all `is_child = false`. Alternatively an external sort of all names with a
flag, then one pass over the sorted stream.
""",
]
ROOT["editorial"] = EDITORIALS["bb-tree-root"]
ROOT["discussion_answers"] = DISCUSSION_ANSWERS["bb-tree-root"]

PROBLEMS = [ADD_TWO, DUPLICATES, PALINDROME, ACTIVE, ROOT]
