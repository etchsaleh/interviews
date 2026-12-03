"""Patterns, part 1: linked lists, binary trees, stacks.

The classic interview patterns Google and Bloomberg lean on, one problem per idea, each
with a detailed editorial: how to spot it, the brute force, the idea, a walkthrough on a
small example, steps, complexity, pitfalls, follow-ups and Python notes.

Linked-list and tree problems use LeetCode's ListNode / TreeNode, predefined in the editor.
Tests store plain lists (level order with None for trees); `structures` tells the harness
which arguments to convert and how to read the result back.
"""

LIST_NODE = '''# Predefined (like LeetCode):
# class ListNode:
#     def __init__(self, val=0, next=None):
#         self.val = val
#         self.next = next
'''
TREE_NODE = '''# Predefined (like LeetCode):
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right
'''
LIST_TIP = """
- `null` → `None`, and `while (node != null)` → `while node:`.
- There's no `ListNode` import: it's predefined here, like on LeetCode. In your own custom
  tests, `build_list([1, 2, 3])` makes a list and `to_list(head)` reads one back.
- Tuple assignment swaps pointers without a temp: `prev, cur = cur, cur.next`.
"""
TREE_TIP = """
- `TreeNode` is predefined. In custom tests, `build_tree([3, 9, 20, None, None, 15, 7])`
  makes a tree from LeetCode's level-order array and `to_tree(root)` reads one back.
- Recursion depth is limited (~1000 frames by default): fine for balanced trees, but a
  10,000-node chain needs an explicit stack.
- `Queue<TreeNode>` → `collections.deque`; `queue.poll()` → `q.popleft()`.
"""

PROBLEMS = [
    # ------------------------------------------------------------------ linked lists
    {
        "id": "reverse-linked-list",
        "title": "Reverse a Linked List",
        "difficulty": "Easy",
        "category": "Patterns",
        "tags": ["linked list", "pointers"],
        "entry": "reverse_list",
        "structures": {"args": ["list"], "result": "list"},
        "description": """
Given the `head` of a singly linked list, reverse it in place and return the new head.

```
1 -> 2 -> 3 -> 4 -> 5   becomes   5 -> 4 -> 3 -> 2 -> 1
reverse_list([1, 2])  ->  [2, 1]
reverse_list([])      ->  []
```

Tests show lists as Python lists; your function receives and returns `ListNode`s.
""",
        "java_tip": LIST_TIP,
        "starter": LIST_NODE + """
def reverse_list(head: ListNode | None) -> ListNode | None:
    pass
""",
        "solution": """def reverse_list(head: ListNode | None) -> ListNode | None:
    prev = None
    while head:
        head.next, prev, head = prev, head, head.next
    return prev
""",
        "tests": [
            {"args": [[1, 2, 3, 4, 5]], "expected": [5, 4, 3, 2, 1]},
            {"args": [[1, 2]], "expected": [2, 1]},
            {"args": [[]], "expected": []},
            {"args": [[7]], "expected": [7]},
            {"gen": "args = [list(range(100_000))]\nexpected = list(range(99_999, -1, -1))",
             "label": "100,000 nodes (recursion would overflow the stack)", "time_limit_ms": 1500},
        ],
        "followups": ["Do it recursively, and say why it fails on 100,000 nodes in Python.",
                      "Reverse only positions left..right (LeetCode 92).",
                      "Reverse in groups of k (LeetCode 25)."],
        "editorial": """
**How to spot it:** "in place" on a linked list means re-pointing `next` fields, not copying values.

**Brute force:** copy the values into a Python list, reverse it, write them back. O(n) time
but O(n) extra space, and it dodges what the interviewer wants to see: pointer handling.

**Idea:** walk the list once, turning each `next` pointer around. Keep three references:
`prev` (the reversed part so far), `head` (the node being moved) and the rest of the list.

**Walkthrough** on `1 -> 2 -> 3`:

```
prev = None   head = 1 -> 2 -> 3
step 1: 1.next = None    prev = 1           head = 2 -> 3
step 2: 2.next = 1       prev = 2 -> 1      head = 3
step 3: 3.next = 2       prev = 3 -> 2 -> 1 head = None   -> return prev
```

**Steps:** `prev = None`; while `head`: point `head.next` at `prev`, then advance `prev` to
`head` and `head` to the old `head.next`. Return `prev`.

**Complexity:** O(n) time, O(1) space.

**Pitfalls:** losing the rest of the list by overwriting `head.next` before saving it. In
Python, the tuple assignment `head.next, prev, head = prev, head, head.next` evaluates every
right-hand value first, so nothing is lost. If you write it as separate lines, save
`nxt = head.next` first. The recursive version uses O(n) stack and hits Python's recursion
limit at about 1,000 nodes.

**Follow-ups:** reverse a sub-range `left..right` (find the node before `left`, reverse
`right - left + 1` nodes, reconnect both ends), or every k nodes. Both reuse this loop.

**Python notes:** `while head:` is the idiom for `while (head != null)`.
""",
    },
    {
        "id": "merge-two-sorted-lists",
        "title": "Merge Two Sorted Lists",
        "difficulty": "Easy",
        "category": "Patterns",
        "tags": ["linked list", "two pointers", "dummy node"],
        "entry": "merge_two_lists",
        "structures": {"args": ["list", "list"], "result": "list"},
        "description": """
Merge two sorted linked lists into one sorted list, by splicing their nodes together (don't
create new nodes). Return the head of the merged list.

```
merge_two_lists([1, 2, 4], [1, 3, 4])  ->  [1, 1, 2, 3, 4, 4]
merge_two_lists([], [0])               ->  [0]
```
""",
        "java_tip": LIST_TIP,
        "starter": LIST_NODE + """
def merge_two_lists(a: ListNode | None, b: ListNode | None) -> ListNode | None:
    pass
""",
        "solution": """def merge_two_lists(a: ListNode | None, b: ListNode | None) -> ListNode | None:
    dummy = tail = ListNode()
    while a and b:
        if a.val <= b.val:
            tail.next, a = a, a.next
        else:
            tail.next, b = b, b.next
        tail = tail.next
    tail.next = a or b
    return dummy.next
""",
        "tests": [
            {"args": [[1, 2, 4], [1, 3, 4]], "expected": [1, 1, 2, 3, 4, 4]},
            {"args": [[], []], "expected": []},
            {"args": [[], [0]], "expected": [0]},
            {"args": [[5], [1, 2, 3]], "expected": [1, 2, 3, 5]},
            {"args": [[1, 1, 1], [1, 1]], "expected": [1, 1, 1, 1, 1]},
            {"gen": "args = [list(range(0, 100_000, 2)), list(range(1, 100_000, 2))]\nexpected = list(range(100_000))",
             "label": "50,000 + 50,000 nodes", "time_limit_ms": 1500},
        ],
        "followups": ["Merge k sorted lists (LeetCode 23): a heap of (value, index, node) gives O(N log k).",
                      "Do it recursively; what does it cost in stack space?"],
        "editorial": """
**How to spot it:** two sorted sequences merged into one is the merge step of merge sort:
two pointers, always take the smaller head.

**Brute force:** collect every value, sort, build a new list. O(n log n) and it creates new
nodes, which the problem forbids.

**Idea:** a **dummy node** in front of the result removes every "is the result still empty?"
special case. `tail` always points at the last node of the result; attach the smaller of the
two heads to it and advance.

**Walkthrough** on `[1, 4]` and `[2, 3]`:

```
dummy -> ?          a = 1 -> 4   b = 2 -> 3
take 1 (a)          dummy -> 1           a = 4
take 2 (b)          dummy -> 1 -> 2      b = 3
take 3 (b)          dummy -> 1 -> 2 -> 3 b = None
loop ends; attach the rest of a: ... -> 3 -> 4      return dummy.next
```

**Steps:** `dummy = tail = ListNode()`; while both lists have nodes, link the smaller head
to `tail.next` and advance that list and `tail`. Then `tail.next = a or b` attaches whatever
remains in one step. Return `dummy.next`.

**Complexity:** O(n + m) time, O(1) space.

**Pitfalls:** forgetting the leftover tail (the loop stops when *either* list runs out);
using `<` instead of `<=` doesn't break correctness here, but `<=` keeps the merge stable,
which matters when nodes carry more than a value.

**Follow-ups:** k lists: push `(node.val, i, node)` for every head into a `heapq`, pop the
smallest, push its successor. The index `i` breaks ties so Python never compares two
`ListNode`s (which would raise `TypeError`). O(N log k).

**Python notes:** `a or b` returns the first truthy operand, the remaining list (or `None`).
""",
    },
    {
        "id": "linked-list-cycle",
        "title": "Linked List Cycle",
        "difficulty": "Easy",
        "category": "Patterns",
        "tags": ["linked list", "fast and slow pointers"],
        "entry": "has_cycle",
        "structures": {"args": ["cycle"]},
        "description": """
Return `True` if the linked list starting at `head` contains a cycle (some node's `next`
points back to an earlier node), else `False`. Use O(1) extra space.

Tests write a list as `[values, pos]`: the tail links back to the node at index `pos`, or
nowhere when `pos` is -1.

```
has_cycle([[3, 2, 0, -4], 1])  ->  True     (-4 links back to 2)
has_cycle([[1], -1])           ->  False
```
""",
        "java_tip": LIST_TIP + "- In custom tests, `build_list([3, 2, 0, -4], pos=1)` builds the cycle.\n",
        "starter": LIST_NODE + """
def has_cycle(head: ListNode | None) -> bool:
    pass
""",
        "solution": """def has_cycle(head: ListNode | None) -> bool:
    slow = fast = head
    while fast and fast.next:
        slow, fast = slow.next, fast.next.next
        if slow is fast:
            return True
    return False
""",
        "tests": [
            {"args": [[[3, 2, 0, -4], 1]], "expected": True},
            {"args": [[[1, 2], 0]], "expected": True},
            {"args": [[[1], -1]], "expected": False},
            {"args": [[[], -1]], "expected": False},
            {"args": [[[1, 2, 3], 2]], "expected": True, "label": "tail points to itself"},
            {"args": [[[1, 2, 3, 4], -1]], "expected": False},
            {"gen": "args = [[list(range(200_000)), 100_000]]\nexpected = True",
             "label": "200,000 nodes, cycle halfway", "time_limit_ms": 1500},
        ],
        "followups": ["Return the node where the cycle starts (LeetCode 142): after they meet, restart one pointer at head; step both by one; they meet at the entry.",
                      "Find the middle of a list in one pass with the same two pointers."],
        "editorial": """
**How to spot it:** "cycle" plus "O(1) space" on a linked list is Floyd's tortoise and hare:
two pointers moving at different speeds.

**Brute force:** remember every node in a `set`; a repeat means a cycle. O(n) time and
O(n) space. Fine to say first, and correct; the follow-up is O(1) space.

**Idea:** move `slow` one step and `fast` two steps. Without a cycle, `fast` falls off the
end. With one, both end up going round the loop, and `fast` gains one node per step on
`slow`, so it catches up within one lap: they land on the same node.

**Walkthrough** on `3 -> 2 -> 0 -> -4 -> (back to 2)`:

```
step   slow   fast
start   3      3
1       2      0
2       0      2      (fast went -4, then back to 2)
3      -4     -4      same node -> True
```

**Steps:** `slow = fast = head`; while `fast` and `fast.next` exist, advance both; if they
are the **same object** (`is`), return `True`. If the loop ends, return `False`.

**Complexity:** O(n) time, O(1) space.

**Pitfalls:** comparing values (`slow.val == fast.val`) instead of identity: two different
nodes can hold the same value. Checking only `fast` and not `fast.next` before
`fast.next.next` raises `AttributeError` on even-length lists.

**Follow-ups:** where does the cycle start? When they meet, reset one pointer to `head` and
move both one step at a time; they meet at the entry. (The distance from head to the entry
equals the distance from the meeting point to the entry, going round.)

**Python notes:** `is` compares identity, like Java's `==` on objects; `==` would call
`__eq__`.
""",
    },
    {
        "id": "remove-nth-from-end",
        "title": "Remove Nth Node From End",
        "difficulty": "Medium",
        "category": "Patterns",
        "tags": ["linked list", "two pointers", "dummy node"],
        "entry": "remove_nth_from_end",
        "structures": {"args": ["list", None], "result": "list"},
        "description": """
Remove the `n`-th node from the **end** of the list and return its head. `n` is always valid
(1 ≤ n ≤ length). Do it in one pass.

```
remove_nth_from_end([1, 2, 3, 4, 5], 2)  ->  [1, 2, 3, 5]
remove_nth_from_end([1], 1)              ->  []
remove_nth_from_end([1, 2], 2)           ->  [2]
```
""",
        "java_tip": LIST_TIP,
        "starter": LIST_NODE + """
def remove_nth_from_end(head: ListNode | None, n: int) -> ListNode | None:
    pass
""",
        "solution": """def remove_nth_from_end(head: ListNode | None, n: int) -> ListNode | None:
    dummy = ListNode(0, head)
    lead = trail = dummy
    for _ in range(n):
        lead = lead.next
    while lead.next:
        lead, trail = lead.next, trail.next
    trail.next = trail.next.next
    return dummy.next
""",
        "tests": [
            {"args": [[1, 2, 3, 4, 5], 2], "expected": [1, 2, 3, 5]},
            {"args": [[1], 1], "expected": []},
            {"args": [[1, 2], 1], "expected": [1]},
            {"args": [[1, 2], 2], "expected": [2], "label": "remove the head"},
            {"args": [[1, 2, 3], 3], "expected": [2, 3]},
            {"gen": "args = [list(range(100_000)), 1]\nexpected = list(range(99_999))",
             "label": "100,000 nodes", "time_limit_ms": 1500},
        ],
        "followups": ["Find the middle node in one pass.", "Rotate the list right by k places (LeetCode 61)."],
        "editorial": """
**How to spot it:** "n-th from the end" in one pass: keep two pointers n apart, so when the
front one reaches the end, the back one is where you need to be.

**Brute force:** count the length L in one pass, then walk L - n nodes and unlink the next.
Two passes, O(1) space. Perfectly good to mention; the follow-up asks for one pass.

**Idea:** start `lead` and `trail` at a dummy node in front of the head. Move `lead` n steps.
Then move both until `lead` is on the last node: `trail` now sits just **before** the node to
remove. The dummy makes removing the head the same as removing any other node.

**Walkthrough** on `[1, 2, 3, 4, 5]`, n = 2:

```
dummy -> 1 -> 2 -> 3 -> 4 -> 5
lead moves 2:   lead = 2, trail = dummy
move both:      (3, 1) (4, 2) (5, 3)   lead.next is None: stop
trail = 3: unlink 3.next (4)  ->  1 -> 2 -> 3 -> 5
```

**Steps:** `dummy = ListNode(0, head)`; `lead = trail = dummy`; advance `lead` n times; while
`lead.next`, advance both; `trail.next = trail.next.next`; return `dummy.next`.

**Complexity:** O(L) time, O(1) space.

**Pitfalls:** returning `head` instead of `dummy.next` (wrong when the head was removed);
off-by-one in the gap: with both pointers starting at the dummy and the loop on
`lead.next`, a gap of exactly n leaves `trail` before the target.

**Follow-ups:** the same "gap" trick finds the k-th from the end, and splitting a list in the
middle uses slow/fast pointers instead.

**Python notes:** `ListNode(0, head)` uses the constructor's `next` argument to build the
dummy in one line.
""",
    },
    {
        "id": "add-two-numbers",
        "title": "Add Two Numbers",
        "difficulty": "Medium",
        "category": "Patterns",
        "tags": ["linked list", "carry", "simulation"],
        "entry": "add_two_numbers",
        "structures": {"args": ["list", "list"], "result": "list"},
        "description": """
Two non-negative integers are stored as linked lists of digits in **reverse** order (the ones
digit first). Return their sum as a list in the same format. No leading zeros, except the
number 0 itself.

```
add_two_numbers([2, 4, 3], [5, 6, 4])  ->  [7, 0, 8]       (342 + 465 = 807)
add_two_numbers([9, 9, 9], [1])        ->  [0, 0, 0, 1]    (999 + 1 = 1000)
```
""",
        "java_tip": LIST_TIP + "- `divmod(total, 10)` gives the carry and the digit in one call.\n",
        "starter": LIST_NODE + """
def add_two_numbers(a: ListNode | None, b: ListNode | None) -> ListNode | None:
    pass
""",
        "solution": """def add_two_numbers(a: ListNode | None, b: ListNode | None) -> ListNode | None:
    dummy = tail = ListNode()
    carry = 0
    while a or b or carry:
        total = carry + (a.val if a else 0) + (b.val if b else 0)
        carry, digit = divmod(total, 10)
        tail.next = tail = ListNode(digit)
        a = a.next if a else None
        b = b.next if b else None
    return dummy.next
""",
        "tests": [
            {"args": [[2, 4, 3], [5, 6, 4]], "expected": [7, 0, 8]},
            {"args": [[0], [0]], "expected": [0]},
            {"args": [[9, 9, 9, 9, 9, 9, 9], [9, 9, 9, 9]], "expected": [8, 9, 9, 9, 0, 0, 0, 1]},
            {"args": [[1], [9, 9]], "expected": [0, 0, 1], "label": "carry into a new digit"},
            {"args": [[5], [5]], "expected": [0, 1]},
            {"gen": "args = [[9] * 50_000, [1]]\nexpected = [0] * 50_000 + [1]",
             "label": "50,000 digits, carry all the way", "time_limit_ms": 1500},
        ],
        "followups": ["The digits are stored most-significant first (LeetCode 445): use two stacks, or reverse first.",
                      "Why not convert to int, add, and convert back? (It works in Python, whose ints are unbounded; say so, then do it digit by digit.)"],
        "editorial": """
**How to spot it:** grade-school addition. Reverse order is the friendly case: the ones
digits come first, which is where addition starts.

**Brute force:** turn each list into a Python `int`, add, turn the sum back into digits.
Python ints have no size limit, so this even works; in Java it overflows `long` past 19
digits. Mention it, then do what the question is testing: digit-by-digit with a carry.

**Idea:** walk both lists together. At each position add the two digits (0 for a list that
has ended) and the carry; the new digit is `total % 10`, the new carry `total // 10`. Keep
going while either list or the carry remains.

**Walkthrough** on `[9, 9]` + `[1]` (99 + 1):

```
position   a   b   carry in   total   digit   carry out
0          9   1   0          10      0       1
1          9   -   1          10      0       1
2          -   -   1          1       1       0
result 0 -> 0 -> 1   (100)
```

**Steps:** dummy node; `while a or b or carry`: compute `total`, `carry, digit =
divmod(total, 10)`, append a node, advance whichever lists remain.

**Complexity:** O(max(n, m)) time, O(max(n, m)) space for the result.

**Pitfalls:** stopping when both lists end and dropping a final carry (`[5] + [5]` must give
`[0, 1]`); advancing a list that is already `None`.

**Follow-ups:** most-significant-first input: push both lists' digits onto stacks (or reverse
the lists), add from the top, and build the result by prepending nodes.

**Python notes:** `tail.next = tail = ListNode(digit)` assigns left to right: first
`tail.next`, then `tail`, which is why one line both links and advances.
""",
    },

    # ------------------------------------------------------------------ trees
    {
        "id": "level-order-traversal",
        "title": "Level Order Traversal",
        "difficulty": "Medium",
        "category": "Patterns",
        "tags": ["binary tree", "BFS", "deque"],
        "entry": "level_order",
        "structures": {"args": ["tree"]},
        "description": """
Return the values of a binary tree level by level, left to right: a list of lists.

Trees are written in LeetCode's level order, with `None` for a missing child:

```
        3
       / \\
      9   20          level_order([3, 9, 20, None, None, 15, 7])
         /  \\         ->  [[3], [9, 20], [15, 7]]
        15   7

level_order([])  ->  []
```
""",
        "java_tip": TREE_TIP,
        "starter": TREE_NODE + """
def level_order(root: TreeNode | None) -> list[list[int]]:
    pass
""",
        "solution": """from collections import deque


def level_order(root: TreeNode | None) -> list[list[int]]:
    if not root:
        return []
    levels, queue = [], deque([root])
    while queue:
        level = []
        for _ in range(len(queue)):
            node = queue.popleft()
            level.append(node.val)
            queue.extend(child for child in (node.left, node.right) if child)
        levels.append(level)
    return levels
""",
        "tests": [
            {"args": [[3, 9, 20, None, None, 15, 7]], "expected": [[3], [9, 20], [15, 7]]},
            {"args": [[1]], "expected": [[1]]},
            {"args": [[]], "expected": []},
            {"args": [[1, 2, 3, 4, None, None, 5]], "expected": [[1], [2, 3], [4, 5]]},
            {"args": [[1, 2, None, 3, None, 4]], "expected": [[1], [2], [3], [4]], "label": "a chain"},
            {"gen": "n = 2 ** 16 - 1\nargs = [list(range(n))]\nexpected = [list(range(2 ** d - 1, 2 ** (d + 1) - 1)) for d in range(16)]",
             "label": "65,535 nodes", "time_limit_ms": 2000},
        ],
        "followups": ["Zigzag order: reverse every other level (LeetCode 103).",
                      "Return each level's average, or its maximum.",
                      "Do it with DFS, passing the depth down."],
        "editorial": """
**How to spot it:** "level by level" is breadth-first search. Anything per level (averages,
rightmost node, zigzag) is this same loop with a different body.

**Brute force:** DFS with the depth as a parameter, appending each value to `levels[depth]`.
That's also O(n) and a fine answer; BFS is the more natural fit and avoids recursion depth.

**Idea:** a queue holds the next nodes to visit. At the start of each round the queue holds
exactly one level, so `len(queue)` tells you how many nodes to pop for this level; their
children form the next level.

**Walkthrough** on `[3, 9, 20, None, None, 15, 7]`:

```
queue [3]          pop 1 node   level [3]        queue [9, 20]
queue [9, 20]      pop 2 nodes  level [9, 20]    queue [15, 7]
queue [15, 7]      pop 2 nodes  level [15, 7]    queue []   -> done
```

**Steps:** return `[]` for an empty tree; `queue = deque([root])`; while the queue is not
empty, pop `len(queue)` nodes into `level`, pushing their non-`None` children; append
`level`.

**Complexity:** O(n) time, O(w) space where w is the widest level (up to n/2).

**Pitfalls:** using `list.pop(0)`, which is O(n) per pop and makes the whole thing O(n²) on
big trees; reading `len(queue)` inside the loop condition after you've started pushing
children (take the count first, as `range(len(queue))` does).

**Follow-ups:** zigzag: reverse `level` on odd depths (or append to a `deque` from either
side). Right side view: keep the last value of each level. Max depth: count the levels.

**Python notes:** `range(len(queue))` is evaluated once, so the loop pops exactly this level
even though the queue grows during it.
""",
    },
    {
        "id": "validate-bst",
        "title": "Validate a Binary Search Tree",
        "difficulty": "Medium",
        "category": "Patterns",
        "tags": ["binary tree", "BST", "DFS", "bounds"],
        "entry": "is_valid_bst",
        "structures": {"args": ["tree"]},
        "description": """
Return `True` if the tree is a valid binary search tree: for **every** node, all values in
its left subtree are strictly smaller and all values in its right subtree strictly larger.

```
is_valid_bst([2, 1, 3])                         ->  True
is_valid_bst([5, 1, 4, None, None, 3, 6])       ->  False   (4 is in 5's right subtree)
is_valid_bst([5, 4, 6, None, None, 3, 7])       ->  False   (3 is in 5's right subtree)
```
""",
        "java_tip": TREE_TIP + "- `Long.MIN_VALUE` sentinels → `-math.inf` / `math.inf` (or `None` for 'no bound').\n",
        "starter": TREE_NODE + """
def is_valid_bst(root: TreeNode | None) -> bool:
    pass
""",
        "solution": """import math


def is_valid_bst(root: TreeNode | None) -> bool:
    stack = [(root, -math.inf, math.inf)]
    while stack:
        node, low, high = stack.pop()
        if not node:
            continue
        if not low < node.val < high:
            return False
        stack.append((node.left, low, node.val))
        stack.append((node.right, node.val, high))
    return True
""",
        "tests": [
            {"args": [[2, 1, 3]], "expected": True},
            {"args": [[5, 1, 4, None, None, 3, 6]], "expected": False},
            {"args": [[5, 4, 6, None, None, 3, 7]], "expected": False, "label": "deep violation"},
            {"args": [[1, 1]], "expected": False, "label": "duplicates are not allowed"},
            {"args": [[]], "expected": True},
            {"args": [[2147483647]], "expected": True},
            {"args": [[10, 5, 15, None, None, 6, 20]], "expected": False},
            {"gen": "import itertools\n"
                    "n = 2 ** 15 - 1\n"
                    "order, queue = [], [(0, n)]\n"
                    "for lo, hi in queue:\n"
                    "    if lo < hi:\n"
                    "        mid = (lo + hi) // 2\n"
                    "        order.append(mid)\n"
                    "        queue += [(lo, mid), (mid + 1, hi)]\n"
                    "args = [order]\nexpected = True",
             "label": "32,767-node balanced BST", "time_limit_ms": 2000},
        ],
        "followups": ["Do it with an in-order traversal: a BST's in-order values are strictly increasing.",
                      "Find the k-th smallest value (see Kth Smallest in a BST)."],
        "editorial": """
**How to spot it:** a BST rule is about a node and its **whole** subtree, not just its
children. Whenever a constraint flows down a tree, pass bounds down with the recursion.

**Brute force:** for every node, scan its entire left and right subtrees for a violating
value. O(n²) on a chain. The common wrong answer is checking only
`left.val < node.val < right.val`, which accepts `[5, 4, 6, None, None, 3, 7]` (3 sits in
5's right subtree).

**Idea:** every node has an allowed open interval `(low, high)`. The root allows
`(-inf, inf)`. Going left tightens the upper bound to the parent's value; going right
tightens the lower bound.

**Walkthrough** on `[5, 4, 6, None, None, 3, 7]`:

```
node 5  range (-inf, inf)   ok
node 4  range (-inf, 5)     ok
node 6  range (5, inf)      ok
node 3  range (5, 6)        3 is not > 5  -> False
```

**Steps:** a stack of `(node, low, high)` starting with `(root, -inf, inf)`; pop, skip
`None`, fail if not `low < val < high`, push the left child with `(low, val)` and the right
with `(val, high)`. Recursion works the same way.

**Complexity:** O(n) time, O(h) space (h = tree height; the stack holds one path's worth of
pending siblings).

**Pitfalls:** checking only direct children; using `<=` (duplicates make it invalid here);
using `0` or `-2**31` as a sentinel, which breaks on extreme values.

**Follow-ups:** in-order traversal visits a BST in sorted order, so another solution is
"in-order values are strictly increasing", tracked with a `prev` variable.

**Python notes:** chained comparison `low < node.val < high` reads like the maths;
`math.inf` compares correctly with any int.
""",
    },
    {
        "id": "lowest-common-ancestor",
        "title": "Lowest Common Ancestor",
        "difficulty": "Medium",
        "category": "Patterns",
        "tags": ["binary tree", "DFS", "recursion"],
        "entry": "lowest_common_ancestor",
        "structures": {"args": ["tree", "node", "node"], "result": "node"},
        "description": """
Given a binary tree (not necessarily a BST) and two of its nodes `p` and `q`, return their
lowest common ancestor: the deepest node that has both as descendants. A node counts as a
descendant of itself.

Tests pass `p` and `q` as **values**; your function receives the actual nodes, and tests read
the value of the node you return. Values are unique.

```
            3
          /   \\
         5     1          lowest_common_ancestor(tree, 5, 1)  ->  3
        / \\   / \\         lowest_common_ancestor(tree, 5, 4)  ->  5
       6   2 0   8
          / \\
         7   4
```
""",
        "java_tip": TREE_TIP,
        "starter": TREE_NODE + """
def lowest_common_ancestor(root: TreeNode, p: TreeNode, q: TreeNode) -> TreeNode:
    pass
""",
        "solution": """def lowest_common_ancestor(root: TreeNode, p: TreeNode, q: TreeNode) -> TreeNode:
    if root is None or root is p or root is q:
        return root
    left = lowest_common_ancestor(root.left, p, q)
    right = lowest_common_ancestor(root.right, p, q)
    if left and right:
        return root
    return left or right
""",
        "tests": [
            {"args": [[3, 5, 1, 6, 2, 0, 8, None, None, 7, 4], 5, 1], "expected": 3},
            {"args": [[3, 5, 1, 6, 2, 0, 8, None, None, 7, 4], 5, 4], "expected": 5, "label": "p is an ancestor of q"},
            {"args": [[1, 2], 1, 2], "expected": 1},
            {"args": [[6, 2, 8, 0, 4, 7, 9, None, None, 3, 5], 3, 5], "expected": 4},
            {"args": [[6, 2, 8, 0, 4, 7, 9, None, None, 3, 5], 0, 9], "expected": 6},
            {"args": [[3, 5, 1, 6, 2, 0, 8, None, None, 7, 4], 7, 8], "expected": 3},
        ],
        "followups": ["The tree is a BST: walk down from the root, going left while both are smaller, right while both are larger.",
                      "Nodes have parent pointers: it becomes 'intersection of two linked lists'.",
                      "p or q might not be in the tree: return None then."],
        "editorial": """
**How to spot it:** "lowest common ancestor" in a plain binary tree is a post-order DFS: each
subtree reports what it found, and the parent decides.

**Brute force:** find the root-to-node path for `p` and for `q` (two DFS passes), then walk
both paths together; the last shared node is the answer. O(n) time and O(h) extra lists.
Good to say; the one-pass recursion is shorter.

**Idea:** `lca(node)` returns `p` or `q` if it finds one in this subtree, the LCA if it found
both, or `None`. If the left and right subtrees **each** found one, this node is where the
paths split: it's the answer. If only one side found something, pass that up.

**Walkthrough** for `p = 7`, `q = 4` in the example tree:

```
lca(6) -> None          lca(7) -> 7 (it's p)      lca(4) -> 4 (it's q)
lca(2): left 7, right 4 -> both found -> 2
lca(5): left None, right 2 -> 2
lca(1) -> None
lca(3): left 2, right None -> 2       answer 2
```

**Steps:** if `root` is `None`, `p` or `q`, return it. Recurse left and right. Both
non-`None` → return `root`; otherwise return whichever is non-`None`.

**Complexity:** O(n) time, O(h) space for the recursion.

**Pitfalls:** comparing values instead of nodes when values can repeat (use `is`);
forgetting that a node is its own descendant (the `root is p` early return handles the
"p is above q" case, test 2).

**Follow-ups:** in a BST you don't need to search both sides: if both values are smaller,
go left; both larger, go right; otherwise you're at the split point. O(h) time, O(1) space.

**Python notes:** `left or right` returns whichever is not `None` (nodes are truthy).
""",
    },
    {
        "id": "right-side-view",
        "title": "Binary Tree Right Side View",
        "difficulty": "Medium",
        "category": "Patterns",
        "tags": ["binary tree", "BFS"],
        "entry": "right_side_view",
        "structures": {"args": ["tree"]},
        "description": """
Standing on the right of a binary tree, list the values you can see from top to bottom: the
**last** node of each level.

```
       1
      / \\
     2   3           right_side_view([1, 2, 3, None, 5, None, 4])  ->  [1, 3, 4]
      \\   \\
       5   4         right_side_view([1, 2, 3, 4])                 ->  [1, 3, 4]
```

In the second tree, 4 hangs off the **left** subtree but is still the rightmost node of its level.
""",
        "java_tip": TREE_TIP,
        "starter": TREE_NODE + """
def right_side_view(root: TreeNode | None) -> list[int]:
    pass
""",
        "solution": """from collections import deque


def right_side_view(root: TreeNode | None) -> list[int]:
    view, queue = [], deque([root] if root else [])
    while queue:
        view.append(queue[-1].val)
        for _ in range(len(queue)):
            node = queue.popleft()
            queue.extend(child for child in (node.left, node.right) if child)
    return view
""",
        "tests": [
            {"args": [[1, 2, 3, None, 5, None, 4]], "expected": [1, 3, 4]},
            {"args": [[1, None, 3]], "expected": [1, 3]},
            {"args": [[]], "expected": []},
            {"args": [[1, 2, 3, 4]], "expected": [1, 3, 4], "label": "visible node from the left subtree"},
            {"args": [[1, 2]], "expected": [1, 2]},
        ],
        "followups": ["Left side view.", "Do it with DFS: visit right before left and record the first node seen at each new depth."],
        "editorial": """
**How to spot it:** "what's visible from the side" = one value per level, so it's a
level-order traversal (see Level Order Traversal) that keeps one node per level.

**Brute force:** compute the full level order and take `level[-1]` of each. That's already
O(n); the direct version just avoids building the lists.

**Idea:** in BFS, at the start of each level the queue holds that level left to right, so
`queue[-1]` is its rightmost node.

**Walkthrough** on `[1, 2, 3, 4]`:

```
queue [1]        see 1     next queue [2, 3]
queue [2, 3]     see 3     next queue [4]
queue [4]        see 4     done -> [1, 3, 4]
```

**Steps:** BFS level by level; before popping a level, append `queue[-1].val`.

**Complexity:** O(n) time, O(w) space (w = widest level).

**Pitfalls:** following only right children (`root.right.right...`): it misses test 4, where
the visible node is in the left subtree.

**Follow-ups:** DFS alternative: recurse right child first, passing the depth; the first
node you reach at each depth is the visible one (`if depth == len(view): view.append(val)`).

**Python notes:** a `deque` supports `queue[-1]` (peek at the right end) in O(1).
""",
    },
    {
        "id": "kth-smallest-bst",
        "title": "Kth Smallest in a BST",
        "difficulty": "Medium",
        "category": "Patterns",
        "tags": ["BST", "in-order traversal", "stack"],
        "entry": "kth_smallest",
        "structures": {"args": ["tree", None]},
        "description": """
Return the `k`-th smallest value (1-indexed) in a binary search tree.

```
      3
     / \\
    1   4            kth_smallest([3, 1, 4, None, 2], 1)  ->  1
     \\               kth_smallest([3, 1, 4, None, 2], 3)  ->  3
      2
```
""",
        "java_tip": TREE_TIP + "- `Deque<TreeNode> stack = new ArrayDeque<>()` → a plain list: `append` / `pop`.\n",
        "starter": TREE_NODE + """
def kth_smallest(root: TreeNode | None, k: int) -> int:
    pass
""",
        "solution": """def kth_smallest(root: TreeNode | None, k: int) -> int:
    stack, node = [], root
    while stack or node:
        while node:
            stack.append(node)
            node = node.left
        node = stack.pop()
        k -= 1
        if k == 0:
            return node.val
        node = node.right
    raise ValueError("k is larger than the tree")
""",
        "tests": [
            {"args": [[3, 1, 4, None, 2], 1], "expected": 1},
            {"args": [[3, 1, 4, None, 2], 3], "expected": 3},
            {"args": [[5, 3, 6, 2, 4, None, None, 1], 3], "expected": 3},
            {"args": [[1], 1], "expected": 1},
            {"args": [[2, 1, 3], 3], "expected": 3},
            {"gen": "n = 2 ** 15 - 1\n"
                    "order, queue = [], [(0, n)]\n"
                    "for lo, hi in queue:\n"
                    "    if lo < hi:\n"
                    "        mid = (lo + hi) // 2\n"
                    "        order.append(mid)\n"
                    "        queue += [(lo, mid), (mid + 1, hi)]\n"
                    "args = [order, 5]\nexpected = 4",
             "label": "32,767 nodes, small k: stop early", "time_limit_ms": 1000},
        ],
        "followups": ["The tree changes often and you query k-th often: store subtree sizes in each node for O(h) queries.",
                      "Write the in-order traversal as a generator and take the k-th item with itertools.islice."],
        "editorial": """
**How to spot it:** anything "sorted order" or "k-th smallest" on a BST is an **in-order
traversal** (left, node, right), which visits values in increasing order.

**Brute force:** collect every value with any traversal, sort, index `k - 1`. O(n log n)
time, O(n) space. In-order skips the sort; the iterative version also stops early.

**Idea:** an iterative in-order traversal with a stack: go as far left as possible pushing
nodes, pop one (that's the next smallest), then continue from its right child. Count pops;
the k-th pop is the answer.

**Walkthrough** on `[3, 1, 4, None, 2]`, k = 3:

```
push 3, push 1           (go left)
pop 1    k: 3 -> 2       go to 1.right = 2; push 2
pop 2    k: 2 -> 1       2 has no right child
pop 3    k: 1 -> 0       return 3
```

**Steps:** `node = root`; while the stack or `node`: push the left spine; pop; decrement k;
return at 0; move to the right child.

**Complexity:** O(h + k) time, O(h) space.

**Pitfalls:** building the full sorted list when k is small (the 32,767-node test only needs
5 pops); recursion that keeps going after finding the answer.

**Follow-ups:** frequent queries on a changing tree: augment each node with its subtree size;
then compare k with `size(left) + 1` to go left, stop, or go right with a reduced k.

**Python notes:** a generator version is elegant: `def inorder(n): if n: yield from
inorder(n.left); yield n.val; yield from inorder(n.right)` and
`next(islice(inorder(root), k - 1, None))`, but recursive generators are slow on deep trees.
""",
    },

    # ------------------------------------------------------------------ stacks
    {
        "id": "min-stack",
        "title": "Min Stack",
        "difficulty": "Medium",
        "category": "Patterns",
        "tags": ["stack", "design"],
        "entry": "MinStack",
        "mode": "class",
        "description": """
Design a stack that supports `push`, `pop`, `top` and `get_min` (the smallest value
currently in the stack), **all in O(1)**.

```python
s = MinStack()
s.push(-2); s.push(0); s.push(-3)
s.get_min()   # -3
s.pop()
s.top()       # 0
s.get_min()   # -2
```

Tests list operations and their arguments, LeetCode style:
`["MinStack", "push", "get_min"], [[], [5], []]  ->  [None, None, 5]`.
`pop`, `top` and `get_min` are only called on a non-empty stack.
""",
        "java_tip": """
- `Stack<Integer>` / `Deque` → a list: `append` to push, `pop()` to pop, `[-1]` to peek.
- Methods are snake_case in Python: `get_min`, not `getMin`.
- Storing pairs is free: `self.stack.append((val, current_min))`.
""",
        "starter": """class MinStack:
    def __init__(self):
        pass

    def push(self, val: int) -> None:
        pass

    def pop(self) -> None:
        pass

    def top(self) -> int:
        pass

    def get_min(self) -> int:
        pass
""",
        "solution": """class MinStack:
    def __init__(self):
        self.stack = []  # (value, smallest value at or below this one)

    def push(self, val: int) -> None:
        smallest = min(val, self.stack[-1][1]) if self.stack else val
        self.stack.append((val, smallest))

    def pop(self) -> None:
        self.stack.pop()

    def top(self) -> int:
        return self.stack[-1][0]

    def get_min(self) -> int:
        return self.stack[-1][1]
""",
        "tests": [
            {"args": [["MinStack", "push", "push", "push", "get_min", "pop", "top", "get_min"],
                      [[], [-2], [0], [-3], [], [], [], []]],
             "expected": [None, None, None, None, -3, None, 0, -2]},
            {"args": [["MinStack", "push", "push", "get_min", "pop", "get_min"], [[], [1], [1], [], [], []]],
             "expected": [None, None, None, 1, None, 1], "label": "duplicate minimums"},
            {"args": [["MinStack", "push", "push", "push", "get_min", "pop", "get_min", "pop", "get_min"],
                      [[], [3], [5], [2], [], [], [], [], []]],
             "expected": [None, None, None, None, 2, None, 3, None, 3]},
            {"gen": "n = 30_000\n"
                    "ops = ['MinStack'] + ['push'] * n + ['get_min', 'pop'] * n\n"
                    "arguments = [[]] + [[n - i] for i in range(n)] + [[], []] * n\n"
                    "expected = [None] * (n + 1)\n"
                    "for i in range(n):\n"
                    "    expected += [i + 1, None]\n"
                    "args = [ops, arguments]",
             "label": "30,000 pushes, then get_min after every pop", "time_limit_ms": 2000},
        ],
        "followups": ["Max stack with pop_max (LeetCode 716): a heap or sorted structure plus lazy deletion.",
                      "Use O(1) extra space per push only when the minimum changes (a second stack of minimums)."],
        "editorial": """
**How to spot it:** "O(1) min/max of a changing stack": store the answer alongside each
element, because a stack only ever removes the most recent item.

**Brute force:** a plain list, and `get_min` does `min(self.stack)`: O(n) per call. The test
with 30,000 `get_min` calls on a shrinking stack makes that roughly 450 million comparisons.

**Idea:** when you push a value, also record the minimum of the stack **including** it:
`min(val, previous minimum)`. Popping removes the pair, so the minimum underneath is already
stored on the new top. Nothing is ever recomputed.

**Walkthrough** of the example:

```
push -2   stack [(-2, -2)]
push 0    stack [(-2, -2), (0, -2)]
push -3   stack [(-2, -2), (0, -2), (-3, -3)]   get_min -> -3
pop       stack [(-2, -2), (0, -2)]             top -> 0, get_min -> -2
```

**Steps:** one list of `(value, min_so_far)` tuples. `push` computes `min_so_far` from the
current top; `pop` pops; `top` and `get_min` read `stack[-1]`.

**Complexity:** O(1) time for every operation, O(n) space.

**Pitfalls:** a single "current minimum" variable: after popping the minimum you can't
recover the previous one. A separate min-stack that only pushes on `val < min` breaks on
duplicates (use `<=`), which is why pairs are simpler.

**Follow-ups:** a min-**queue** (sliding-window minimum) needs a monotonic deque instead;
see Daily Temperatures for monotonic stacks.

**Python notes:** tuples unpack cleanly (`value, smallest = self.stack[-1]`), and
`stack[-1]` is the idiomatic peek.
""",
    },
    {
        "id": "daily-temperatures",
        "title": "Daily Temperatures",
        "difficulty": "Medium",
        "category": "Patterns",
        "tags": ["monotonic stack", "array"],
        "entry": "daily_temperatures",
        "description": """
For each day, return how many days you'd wait for a **warmer** temperature, or 0 if none
comes.

```
daily_temperatures([73, 74, 75, 71, 69, 72, 76, 73])  ->  [1, 1, 4, 2, 1, 1, 0, 0]
daily_temperatures([30, 60, 90])                      ->  [1, 1, 0]
```
""",
        "java_tip": """
- `Deque<Integer> stack` → a list of indices; `stack[-1]` peeks.
- `new int[n]` → `[0] * n`.
""",
        "starter": """def daily_temperatures(temps: list[int]) -> list[int]:
    pass
""",
        "solution": """def daily_temperatures(temps: list[int]) -> list[int]:
    wait = [0] * len(temps)
    stack = []  # indices of days still waiting, temperatures decreasing
    for day, temp in enumerate(temps):
        while stack and temps[stack[-1]] < temp:
            earlier = stack.pop()
            wait[earlier] = day - earlier
        stack.append(day)
    return wait
""",
        "tests": [
            {"args": [[73, 74, 75, 71, 69, 72, 76, 73]], "expected": [1, 1, 4, 2, 1, 1, 0, 0]},
            {"args": [[30, 40, 50, 60]], "expected": [1, 1, 1, 0]},
            {"args": [[30, 60, 90]], "expected": [1, 1, 0]},
            {"args": [[50]], "expected": [0]},
            {"args": [[90, 80, 70]], "expected": [0, 0, 0]},
            {"args": [[70, 70, 71]], "expected": [2, 1, 0], "label": "equal is not warmer"},
            {"gen": "n = 100_000\n"
                    "args = [list(range(n, 0, -1)) + [n + 1]]\n"
                    "expected = [n - i for i in range(n)] + [0]",
             "label": "100,000 cooling days, then a hot one", "time_limit_ms": 1500},
        ],
        "followups": ["Next greater element in a circular array (LeetCode 503): loop over the array twice.",
                      "Stock span (LeetCode 901): the same stack, looking backwards."],
        "editorial": """
**How to spot it:** "the next greater (or smaller) element" for every position is the
signature of a **monotonic stack**.

**Brute force:** for each day, scan forward until a warmer day. O(n²): on a long cooling
streak followed by one hot day (the last test), every day scans to the end.

**Idea:** keep a stack of the days still waiting for a warmer day. Their temperatures are
decreasing from bottom to top (a warmer day would already have resolved the ones below it).
Each new day pops every waiting day that's colder than it: the new day is their answer.

**Walkthrough** on `[73, 74, 75, 71, 69, 72, 76]` (stack shows day:temp):

```
day 0 (73)  stack [0:73]
day 1 (74)  pops 0 -> wait[0] = 1             stack [1:74]
day 2 (75)  pops 1 -> wait[1] = 1             stack [2:75]
day 3 (71)                                    stack [2:75, 3:71]
day 4 (69)                                    stack [2:75, 3:71, 4:69]
day 5 (72)  pops 4 -> 1, pops 3 -> 2          stack [2:75, 5:72]
day 6 (76)  pops 5 -> 1, pops 2 -> 4          stack [6:76]
```

**Steps:** `wait = [0] * n`; for each day, while the top of the stack is colder, pop it and
set its wait to `day - earlier`; then push the day. Days left on the stack keep 0.

**Complexity:** O(n) time (each index is pushed and popped at most once), O(n) space.

**Pitfalls:** pushing temperatures instead of indices (you need the index to compute the
distance); popping on `<=`, which treats an equal temperature as warmer.

**Follow-ups:** the same template answers "previous smaller element", "largest rectangle in
a histogram" and "stock span", by flipping the comparison or the direction.

**Python notes:** `while stack and ...` relies on an empty list being falsy.
""",
    },
    {
        "id": "decode-string",
        "title": "Decode String",
        "difficulty": "Medium",
        "category": "Patterns",
        "tags": ["stack", "string", "parsing"],
        "entry": "decode_string",
        "description": """
Decode a string where `k[text]` means `text` repeated `k` times. Brackets can nest, `k` can
have several digits, and the input is always well formed.

```
decode_string("3[a]2[bc]")      ->  "aaabcbc"
decode_string("3[a2[c]]")       ->  "accaccacc"
decode_string("2[abc]3[cd]ef")  ->  "abcabccdcdcdef"
```
""",
        "java_tip": """
- `StringBuilder` → build a list of pieces and `"".join(parts)` at the end; strings are immutable.
- `Character.isDigit(c)` → `c.isdigit()`; `"ab" * 3` repeats a string.
""",
        "starter": """def decode_string(s: str) -> str:
    pass
""",
        "solution": """def decode_string(s: str) -> str:
    stack = []  # (text before this bracket, repeat count)
    current, count = [], 0
    for ch in s:
        if ch.isdigit():
            count = count * 10 + int(ch)
        elif ch == "[":
            stack.append((current, count))
            current, count = [], 0
        elif ch == "]":
            before, times = stack.pop()
            before.append("".join(current) * times)
            current = before
        else:
            current.append(ch)
    return "".join(current)
""",
        "tests": [
            {"args": ["3[a]2[bc]"], "expected": "aaabcbc"},
            {"args": ["3[a2[c]]"], "expected": "accaccacc"},
            {"args": ["2[abc]3[cd]ef"], "expected": "abcabccdcdcdef"},
            {"args": ["abc"], "expected": "abc"},
            {"args": ["10[a]"], "expected": "aaaaaaaaaa", "label": "two-digit count"},
            {"args": ["2[a2[b]c]"], "expected": "abbcabbc"},
            {"args": ["3[z]2[2[y]pq4[2[jk]e1[f]]]ef"],
             "expected": "zzzyypqjkjkefjkjkefjkjkefjkjkefyypqjkjkefjkjkefjkjkefjkjkefef"},
        ],
        "followups": ["Do it recursively: a helper that decodes until the matching ']' and returns where it stopped.",
                      "Validate the input and report malformed brackets."],
        "editorial": """
**How to spot it:** nested brackets where the inner part must be finished before the outer
can be: a **stack** (or recursion, which uses the call stack).

**Brute force:** repeatedly find an innermost `k[...]` (no `[` inside it) with a regex and
replace it with its expansion, until no brackets remain. Correct, but each pass rescans the
string, so it's quadratic in the output size. Fine as a first idea to state.

**Idea:** scan once. Keep the text being built at the current depth and the number being
read. On `[`, save (text so far, count) on the stack and start fresh inside. On `]`, the
inner text is done: pop the saved state and append `inner * count` to the outer text.

**Walkthrough** on `3[a2[c]]`:

```
'3'  count 3
'['  push ([], 3)          current []
'a'  current [a]
'2'  count 2
'['  push ([a], 2)         current []
'c'  current [c]
']'  pop ([a], 2)  -> current [a, cc]
']'  pop ([], 3)   -> current ["acc" * 3]  = "accaccacc"
```

**Steps:** for each character: digit → `count = count * 10 + int(ch)`; `[` → push and reset;
`]` → pop, append the repeated inner text to the saved text; letter → append.

**Complexity:** O(n + output length) time and space.

**Pitfalls:** reading only single-digit counts (`10[a]`); concatenating strings in a loop
(`s += ch`) instead of collecting pieces, which can turn quadratic.

**Follow-ups:** the recursive version: `parse(i)` returns `(decoded, next_index)` and calls
itself after each `[`. Same complexity; often easier to explain.

**Python notes:** `"".join(current) * times` repeats a string; collecting pieces in a list and
joining once is the `StringBuilder` idiom.
""",
    },
]
