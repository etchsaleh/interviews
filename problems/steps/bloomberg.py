"""Per-part solutions for the Bloomberg track (see problems/steps/__init__.py)."""

_GREP_FLAGS = '''import re
from dataclasses import dataclass


@dataclass(frozen=True)
class GrepFlags:
    case_insensitive: bool = False
    invert_match: bool = False
    line_numbers: bool = False
    regex: bool = False


'''

STEPS = {
    "bb-add-two-numbers-ii": [
        ('''def add_two_numbers(l1: ListNode | None, l2: ListNode | None) -> ListNode | None:
    def reverse(node):
        prev = None
        while node:
            node.next, prev, node = prev, node, node.next
        return prev

    a, b = reverse(l1), reverse(l2)      # least significant digit first, so they line up
    head, carry = None, 0
    while a or b or carry:
        total = carry + (a.val if a else 0) + (b.val if b else 0)
        carry, digit = divmod(total, 10)
        head = ListNode(digit, head)     # prepend: the result comes out most significant first
        a = a.next if a else None
        b = b.next if b else None
    return head
''', "The quickest correct idea: reverse both lists so the digits line up from the units end, "
     "add column by column with a carry, and prepend each new digit so the answer comes out most "
     "significant first. O(n + m) time and O(1) extra space, but it rewires the input nodes."),
        (None, "Reversing writes to the nodes, which this part forbids. Keep the same addition loop "
               "and change only how digits are read: copy each list's values into a Python list and "
               "pop() from the end, which walks the digits backwards without touching a node. The "
               "price is O(n + m) extra space for the two stacks."),
    ],
    "bb-duplicate-records": [
        ('''def find_duplicates(lines: list[str]) -> list[str]:
    last_seen = {}                       # (text, title) -> latest timestamp
    out = []
    for line in lines:
        _id, text, title, timestamp = (field.strip() for field in line.split(","))
        key, t = (text, title), int(timestamp)
        if key in last_seen and t - last_seen[key] <= 60:
            out.append(line)
        last_seen[key] = t               # a duplicate is still the latest occurrence
    return out
''', "One pass with a dict from content to its latest timestamp. Updating the timestamp even "
     "for a duplicate is what makes id4 count (it's within 60 s of id3, not of id1)."),
        (None, "The class needs the same parsing, so it moves into _parse() and 60 becomes WINDOW: "
               "a small refactor before adding anything. The dict alone grows forever, so add a deque "
               "of (timestamp, content) in arrival order. Before handling a record, pop entries older "
               "than the window, and delete the content only if that entry is still its latest "
               "timestamp (a later repeat keeps it alive). Memory is now bounded by the window."),
    ],
    "bb-active-users": [
        ('''from collections import Counter, deque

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
''', "Events arrive in order, so the oldest is always at the front: a deque expires them from "
     "the left. A Counter of events per user still in the window makes the answer len(counts), "
     "so each query costs only the expiries it does (amortised O(1))."),
        (None, "Late events break the deque: the oldest event may now be in the middle. Swap the "
               "deque for a min-heap keyed on timestamp, so the next event to expire is always on "
               "top. Everything else (the Counter, the expiry loop, the answer) is unchanged, which "
               "is the point to make out loud: only the container changed. add() becomes O(log n)."),
    ],
    "bb-tree-root": [
        ('''def find_root(edges: list) -> str:
    nodes, children = set(), set()
    for parent, kids in edges:
        nodes.add(parent)
        nodes.update(kids)
        children.update(kids)
    (root,) = nodes - children           # a valid tree has exactly one
    return root
''', "The root is the only node that is never anyone's child: collect all nodes and all "
     "children, and take the set difference. Repeats and order don't matter because sets absorb "
     "them."),
        ('''def find_root(edges: list) -> str:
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
''', "The set difference still finds the roots, but it can't detect bad input, so keep more "
     "structure: parent_of (setdefault catches a second, different parent the moment it appears) "
     "and kids_of for a traversal. Then DFS from every root; anything not reached sits on a cycle. "
     "Cycles are found by reachability rather than by searching for a loop, which is simpler."),
        (None, "Streaming means no rebuild per entry, so keep the part-1 idea incrementally: a set of "
               "nodes seen as children, and a set of candidates (seen as a parent, never as a child). "
               "Each add touches only the new node and its children, so it costs O(children) plus the "
               "sort of the answer."),
    ],
    "bb-round-robin-schedule": [
        ('''def round_robin_schedules(n: int) -> list:
    schedules, rounds, played = [], [], set()

    def next_round():
        if len(rounds) == n - 1:                     # every round filled: one schedule
            schedules.append(list(rounds))
            return
        rival = len(rounds) + 2                      # round r is where team 1 meets team r + 2
        played.add((1, rival))
        fill([t for t in range(2, n + 1) if t != rival], [(1, rival)])
        played.remove((1, rival))

    def fill(free, pairs):
        if not free:                                 # this round is complete
            rounds.append(sorted(pairs))
            next_round()
            rounds.pop()
            return
        low, rest = free[0], free[1:]                # the lowest unmatched team takes the left slot
        for i, other in enumerate(rest):
            if (low, other) not in played:
                played.add((low, other))
                pairs.append((low, other))
                fill(rest[:i] + rest[i + 1:], pairs)
                pairs.pop()
                played.remove((low, other))

    next_round()
    return schedules
''', "Backtracking at two levels: next_round() fixes team 1's opponent (which also fixes the "
     "round order, so no schedule is produced twice), and fill() pairs the lowest free team with "
     "each partner not yet played. Pairing the lowest team first means each round is built in one "
     "canonical way, so there are no duplicate rounds either."),
        ('''def round_robin_schedules(n: int) -> list:
    schedules, rounds, played = [], [], set()

    def next_round():
        if len(rounds) == n - 1:                     # every round filled: one schedule
            schedules.append(list(rounds))
            return
        rival = len(rounds) + 2                      # round r is where team 1 meets team r + 2
        played.add((1, rival))
        fill([t for t in range(2, n + 1) if t != rival], [(1, rival)])
        played.remove((1, rival))

    def fill(free, pairs):
        if not free:                                 # this round is complete
            rounds.append(sorted(pairs))
            next_round()
            rounds.pop()
            return
        low, rest = free[0], free[1:]                # the lowest unmatched team takes the left slot
        for i, other in enumerate(rest):
            if (low, other) not in played:
                played.add((low, other))
                pairs.append((low, other))
                fill(rest[:i] + rest[i + 1:], pairs)
                pairs.pop()
                played.remove((low, other))

    next_round()
    return schedules


def schedules_with_byes(n: int) -> list:
    if n % 2 == 0:
        return round_robin_schedules(n)
    ghost = n + 1                                    # playing the ghost means sitting out
    result = []
    for schedule in round_robin_schedules(ghost):
        rounds = []
        for pairs in schedule:
            (bye,) = [a for a, b in pairs if b == ghost]   # the ghost is the highest number: always on the right
            rounds.append((bye, [pair for pair in pairs if pair[1] != ghost]))
        result.append([pairs for _, pairs in sorted(rounds)])   # round i: team i + 1 sits out
    return result
''', "Reuse instead of rewrite: add a ghost team n + 1 so n + 1 is even, run part 1 unchanged, "
     "and read 'plays the ghost' as 'has the bye'. Then drop the ghost's pair from each round and "
     "re-sort the rounds by who sits out, as the new ordering rule asks."),
        (None, "Enumerating schedules explodes long before n = 600, so add a direct construction, the "
               "circle method: fix team 1, put the rest in a ring, pair position i with position "
               "size - 1 - i, and rotate the ring by one each round. Odd n reuses the ghost idea as a "
               "None slot. O(n^2) time, which is the size of the output anyway."),
    ],
    "bb-gas-grid": [
        ("""from collections import deque

MOVES = ((1, 0), (-1, 0), (0, 1), (0, -1))


def can_reach(grid: list[str], start_gas: int, capacity: int) -> bool:
    rows, cols = len(grid), len(grid[0])
    start = next((r, c) for r, row in enumerate(grid) for c, cell in enumerate(row) if cell == "S")
    seen = {(start, start_gas)}                  # a state is (cell, gas left)
    queue = deque([(start, start_gas)])
    while queue:
        (r, c), gas = queue.popleft()
        if grid[r][c] == "E":
            return True
        if gas == 0:
            continue
        for dr, dc in MOVES:
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "#":
                left = capacity if grid[nr][nc] == "G" else gas - 1
                if ((nr, nc), left) not in seen:
                    seen.add(((nr, nc), left))
                    queue.append(((nr, nc), left))
    return False
""", "The cell alone isn't enough state: reaching a cell with more gas can open paths that a "
     "visit with less gas couldn't. So search over (cell, gas) pairs, refilling to capacity on "
     "a G. Revisiting a cell is allowed (the third example goes right to G and back past S); "
     "only repeating an exact state is pointless."),
        (None, "BFS already explores in order of moves, so carry the move count and return it at E. "
               "Then tighten the state space: for each cell keep only the most gas any visit has "
               "brought, and enqueue a new visit only if it brings more (a visit with less gas and at "
               "least as many moves can't do better). can_reach() becomes a one-line wrapper, so "
               "there's one search to get right instead of two."),
    ],
    "bb-candy-crush-1d": [
        ("""def crush(s: str, k: int = 3) -> str:
    stack = []                                   # [char, count]; only the top can be k or longer
    for ch in s:
        if stack and stack[-1][0] == ch:
            stack[-1][1] += 1
            continue
        if stack and stack[-1][1] >= k:          # the top run is complete: remove it
            stack.pop()
            if stack and stack[-1][0] == ch:     # its two neighbours now touch
                stack[-1][1] += 1
                continue
        stack.append([ch, 1])
    if stack and stack[-1][1] >= k:
        stack.pop()
    return "".join(ch * count for ch, count in stack)
""", "A stack of [char, count] runs. A run can only be crushed once a different character "
     "arrives (it might still grow before that), so check the top when the character changes, "
     "pop it if it reached k, and merge the new character into the run underneath if they match. "
     "One final check at the end. O(n)."),
        ("""def crush_runs(runs: list, k: int = 3) -> list:
    stack = []                                   # [value, count]; only the top can be k or longer
    for value, count in runs:
        if stack and stack[-1][0] == value:
            stack[-1][1] += count
            continue
        if stack and stack[-1][1] >= k:          # the top run is complete: remove it
            stack.pop()
            if stack and stack[-1][0] == value:  # its two neighbours now touch
                stack[-1][1] += count
                continue
        stack.append([value, count])
    if stack and stack[-1][1] >= k:
        stack.pop()
    return stack


def crush(s: str, k: int = 3) -> str:
    return "".join(value * count for value, count in crush_runs([(ch, 1) for ch in s], k))
""", "The part 1 loop already works on runs; it just always added 1. Generalise it to add "
     "`count`, and part 1 becomes a wrapper that feeds single characters as runs of 1. One "
     "algorithm, two entry points: never expand 10**9 into a string."),
        (None, "Streaming reuses the same stack, but the answer is needed after every character, "
               "while the top run may still grow. So keep a running length of everything on the "
               "stack, and report it minus the top run when the top has reached k (it will be "
               "crushed as soon as a different character arrives). Each add is O(1) amortised; "
               "state() builds the string only when asked."),
    ],
    "bb-equal-frequency": [
        ("""from collections import Counter


def all_equal_frequency(s: str) -> bool:
    return len(set(Counter(s).values())) <= 1
""", "Count each character, then check there's at most one distinct count (zero for the empty "
     "string). O(n) time, O(alphabet) space."),
        ("""from collections import Counter


def all_equal_frequency(s: str) -> bool:
    return len(set(Counter(s).values())) <= 1


def can_remove_one(s: str) -> bool:
    count_of_counts = Counter(Counter(s).values())   # f -> how many characters occur f times
    if len(count_of_counts) == 1:
        (freq, chars), = count_of_counts.items()
        return freq == 1 or chars == 1           # drop any one of them, or trim the only character
    if len(count_of_counts) == 2:
        (low, low_chars), (high, high_chars) = sorted(count_of_counts.items())
        return (low == 1 and low_chars == 1) or (high == low + 1 and high_chars == 1)
    return False
""", "Instead of trying every removal, count the counts: how many characters occur f times. "
     "One removal can fix things only if there are at most two distinct frequencies, and then "
     "only in a few shapes: everything occurs once, a single character exists, a single "
     "character occurs once (delete it), or a single character occurs one more than the rest "
     "(trim it). O(n) time."),
        (None, "The prefix question asks part 2 after every character, so the shape check moves into "
               "_one_removal_balances(count_of_counts) and can_remove_one() becomes a wrapper. Then "
               "maintain count_of_counts incrementally as each character's frequency goes from old to "
               "old + 1 (decrement one bucket, increment the next). Each step is O(1), so the whole "
               "scan is O(n)."),
    ],
    "bb-collatz-steps": [
        ("""def collatz_steps(n: int) -> int:
    steps = 0
    while n != 1:
        n = n // 2 if n % 2 == 0 else 3 * n + 1
        steps += 1
    return steps
""", "Just follow the rule and count. Python ints are arbitrary precision, so 2**100 and the "
     "huge values on the way need no special handling (this is the point a Java answer would "
     "need BigInteger for)."),
        ("""def collatz_steps(n: int) -> int:
    steps = 0
    while n != 1:
        n = n // 2 if n % 2 == 0 else 3 * n + 1
        steps += 1
    return steps


def longest_chain(limit: int) -> int:
    steps = [0] * (limit + 1)                    # steps[x], filled in for every x below start
    best_start = 1
    for start in range(2, limit + 1):
        n, walked = start, 0
        while n >= start:                        # walk until the value drops below start
            n = n // 2 if n % 2 == 0 else 3 * n + 1
            walked += 1
        steps[start] = walked + steps[n]
        if steps[start] > steps[best_start]:     # strictly more: ties keep the smaller start
            best_start = start
    return best_start
""", "Reuse work: when a sequence from `start` drops below `start`, the rest of its length is "
     "already in the table, so stop there and add it. Starts are processed in increasing order, "
     "so every smaller value is filled in. Strictly greater keeps the smallest start on ties."),
        (None, "Ranking needs the same table, so extract the loop into steps_table(limit) and have "
               "longest_chain() use it: refactor first, then add the new function. kth_by_steps() "
               "sorts the range by (steps, value), which encodes the tie-break directly in the key. "
               "O(m log m) for m numbers in the range."),
    ],
    "bb-pascal-triangle": [
        ("""def generate(num_rows: int) -> list[list[int]]:
    rows = []
    for i in range(num_rows):
        row = [1] * (i + 1)                      # the edges are 1
        for j in range(1, i):
            row[j] = rows[-1][j - 1] + rows[-1][j]
        rows.append(row)
    return rows
""", "Each row starts as all 1s (the edges), and each inner entry is the sum of the two above "
     "it. O(n^2) time and output."),
        ("""def generate(num_rows: int) -> list[list[int]]:
    rows = []
    for i in range(num_rows):
        row = [1] * (i + 1)                      # the edges are 1
        for j in range(1, i):
            row[j] = rows[-1][j - 1] + rows[-1][j]
        rows.append(row)
    return rows


def get_row(row_index: int) -> list[int]:
    row = [1] * (row_index + 1)
    for i in range(2, row_index + 1):            # turn row i - 1 into row i, in place
        for j in range(i - 1, 0, -1):            # right to left: row[j - 1] is still the old value
            row[j] += row[j - 1]
    return row
""", "Keep one row and update it in place. The trick is direction: going right to left, "
     "row[j - 1] hasn't been overwritten yet, so row[j] += row[j - 1] uses the previous row's "
     "values. O(k) space instead of O(k^2)."),
        (None, "Rows are far too slow for n = 200,000, so switch to the formula C(n, k) = n! / "
               "(k! (n-k)!) mod a prime. Precompute factorials, one modular inverse with Fermat "
               "(pow(x, MOD - 2, MOD)), then all inverse factorials backwards with "
               "inv_fact[i-1] = inv_fact[i] * i. Each query is then three multiplications: O(1)."),
    ],
    "bb-todo-list": [
        ("""class TodoList:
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
""", "A dict from id to text gives O(1) add and delete and keeps insertion order. Ids come from "
     "a counter that is never reset, so a deleted id is never reused. Store check_todo now: "
     "part 1 doesn't need it, but it's part of the constructor."),
        (None, "get_todo() filters the same dict, asking check_todo for each id on every call. Don't "
               "cache done-state: it lives elsewhere and can change between calls, which is the "
               "point of the follow-up. O(n) calls per get_todo."),
    ],
    "bb-vertical-order": [
        ("""from collections import defaultdict, deque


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
""", "BFS visits nodes top to bottom and, within a row, left to right: exactly the order this "
     "part wants. So tag each node with its column (left child col - 1, right col + 1), append "
     "values as they come off the queue, and track the column range to output without sorting."),
        (None, "Ties now break by value, and BFS order no longer decides them. Keep the same walk but "
               "also carry the row, store (row, value) per column, and sort each column: tuples sort "
               "by row first, then value, which is the rule. O(n log n) for the sorts; part 1 stays "
               "untouched."),
    ],
    "bb-friend-requests": [
        ("""def num_friend_requests(ages: list) -> int:
    count = [0] * 121
    for age in ages:
        count[age] += 1
    total = 0
    for a in range(15, 121):                  # below 15 nobody qualifies, not even your own age
        if count[a]:
            for b in range(a // 2 + 8, a + 1):    # b > a / 2 + 7 and b <= a
                total += count[a] * (count[b] - (a == b))   # nobody requests themselves
    return total
""", "200,000 people but only 120 ages: count people per age and work with age pairs, "
     "multiplying counts. The rules reduce to a / 2 + 7 < b <= a; same-age pairs subtract one "
     "so nobody requests themselves. O(n + 120^2)."),
        (None, "With unbounded ages the table is gone, but the shape survives: for each distinct age a, "
               "count the people aged in [a // 2 + 8, a] with two binary searches over the sorted ages, "
               "minus the person themselves. O(n log n)."),
    ],
    "bb-grep": [
        (_GREP_FLAGS + '''def grep(lines, pattern: str, flags: GrepFlags = None) -> list:
    return [line for line in lines if pattern in line]
''', "Plain substring search with `in`, which treats '.' literally. The input is an iterator, "
     "so loop over it once; the flags class is already there for later parts."),
        (_GREP_FLAGS + '''def make_matcher(pattern: str, flags: GrepFlags):
    """Build the line test once; the loop never looks at the flags."""
    if flags.case_insensitive:
        needle = pattern.lower()

        def test(line):
            return needle in line.lower()
    else:
        def test(line):
            return pattern in line
    if flags.invert_match:
        return lambda line: not test(line)
    return test


def grep(lines, pattern: str, flags: GrepFlags = None) -> list:
    flags = flags or GrepFlags()
    matches = make_matcher(pattern, flags)
    return [line for line in lines if matches(line)]
''', "Don't put `if flags...` inside the loop. Build the test function once in make_matcher(): "
     "pick the comparison (lowercase the pattern once for case-insensitive), then wrap it with "
     "`not` for invert. The loop just calls matches(line). This structure is what makes the "
     "next two parts small."),
        (_GREP_FLAGS + '''def make_matcher(pattern: str, flags: GrepFlags):
    """Build the line test once; the loop never looks at the flags."""
    if flags.case_insensitive:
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
''', "Line numbers are about output, not matching, so they get their own small factory, "
     "make_formatter(). enumerate(lines, 1) numbers every input line, including the ones that "
     "are filtered out. The matcher is untouched."),
        (None, "Regex is one more branch in make_matcher(): compile once (with re.IGNORECASE when "
               "asked) and test with search(), which matches anywhere in the line. Invert and line "
               "numbers keep working without any change, which is the payoff of building the matcher "
               "and formatter up front."),
    ],
    "bb-anagram-steps": [
        ("""from collections import Counter


def min_steps(s: str, t: str) -> int:
    need = Counter(s)
    need.subtract(t)                    # positive: t is short of that letter
    return sum(d for d in need.values() if d > 0)
""", "Same length means every letter t is short of is matched by one it has too many of, so one "
     "replacement fixes one shortage. Count s minus t and add up the positive differences."),
        (None, "Appending can only add letters, so every difference has to be filled on whichever side "
               "is short: the answer is the sum of absolute differences. Same Counter, one-word change "
               "in the sum."),
    ],
    "bb-wordle": [
        ("""from collections import Counter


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
""", "Two passes, because greens claim letters before any yellow does. Pass 1 marks greens and "
     "counts the target letters they didn't use; pass 2 goes left to right, giving Y while copies "
     "remain. A single pass gets 'array' vs 'radar' wrong."),
        ("""from collections import Counter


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
""", "For each guess, bucket the possible targets by the feedback it would give (a Counter of "
     "feedback strings) and score it by its largest bucket. All three tie-breaks fit in one "
     "tuple key: (largest bucket, not possible, word), since False sorts before True. "
     "O(words x possible) feedback calls: 90,000 at most."),
        (None, "The game loop is now short because the pieces exist: guess with best_guess(), compute "
               "the real feedback, stop on the secret, else keep only targets that would have given "
               "the same feedback. No new logic, just composition."),
    ],
    "bb-grid-wall-breaks": [
        ("""from collections import deque


def shortest_path(grid: list, k: int) -> int:
    m, n = len(grid), len(grid[0])
    seen = {(0, 0, k)}                      # a state is (row, col, breaks left)
    queue = deque([(0, 0, k)])
    steps = 0
    while queue:
        for _ in range(len(queue)):          # one BFS level = one more step
            r, c, left = queue.popleft()
            if r == m - 1 and c == n - 1:
                return steps
            for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= nr < m and 0 <= nc < n:
                    remaining = left - grid[nr][nc]
                    if remaining >= 0 and (nr, nc, remaining) not in seen:
                        seen.add((nr, nc, remaining))
                        queue.append((nr, nc, remaining))
        steps += 1
    return -1
""", "Shortest path in an unweighted grid is BFS, but the position alone isn't the state: "
     "arriving with more breaks left is different. So BFS over (row, col, breaks left), level by "
     "level to count steps. Up to m * n * (k + 1) states, fine for 20 x 20."),
        (None, "At 100 x 100 with k = 10,000 the state space is 10^8, so prune twice. First, a "
               "staircase path has m + n - 3 interior cells; with that many breaks the answer is "
               "simply m + n - 2. Second, BFS reaches a cell in increasing step order, so a later "
               "arrival is only worth exploring with strictly more breaks left: keep best[r][c] "
               "instead of a set of states. Each cell is then enqueued at most k + 1 times, and far "
               "fewer in practice."),
    ],
    "bb-flight-split": [
        ("""def two_city_cost(costs: list) -> int:
    # Most negative sf - ny first: the people for whom San Francisco saves the most.
    order = sorted(costs, key=lambda c: c[0] - c[1])
    half = len(costs) // 2
    return sum(sf for sf, _ in order[:half]) + sum(ny for _, ny in order[half:])
""", "Greedy: imagine everyone flies to New York, then move half of them to San Francisco. "
     "Moving a person changes the total by sf - ny, so move the ones with the most negative "
     "difference: sort by it and split. O(n log n)."),
        (None, "The same argument works for any k: move the k people with the smallest sf - ny. "
               "Generalise half to k in a new function and make two_city_cost() call it with n // 2, "
               "so the logic lives in one place."),
    ],
    "bb-subway": [
        ("""from collections import deque


class SubwayMap:
    def __init__(self, stations: list, links: list):
        adj = {s: [] for s in stations}
        for a, b in links:
            adj[a].append(b)
            adj[b].append(a)
        self.component = {}                          # station -> a label shared by its component
        for s in stations:
            if s in self.component:
                continue
            self.component[s] = s
            queue = deque([s])
            while queue:                             # BFS labels the whole component once
                u = queue.popleft()
                for v in adj[u]:
                    if v not in self.component:
                        self.component[v] = s
                        queue.append(v)

    def are_connected(self, a, b) -> bool:
        return self.component[a] == self.component[b]
""", "The network never changes, so do the work once: label every connected component with a "
     "BFS in the constructor (O(stations + links)), and each query is a dict comparison, O(1)."),
        ("""class SubwayMap:
    def __init__(self, stations: list, links: list):
        self.parent = {s: s for s in stations}       # union-find over stations
        self.size = {s: 1 for s in stations}
        for a, b in links:
            self.add_link(a, b)

    def _find(self, s):
        root = s
        while self.parent[root] != root:
            root = self.parent[root]
        while self.parent[s] != root:                # path compression
            self.parent[s], s = root, self.parent[s]
        return root

    def add_link(self, a, b) -> None:
        ra, rb = self._find(a), self._find(b)
        if ra != rb:
            if self.size[ra] < self.size[rb]:        # union by size
                ra, rb = rb, ra
            self.parent[rb] = ra
            self.size[ra] += self.size[rb]

    def are_connected(self, a, b) -> bool:
        return self._find(a) == self._find(b)
""", "Labels can't absorb new links cheaply (merging two components relabels one of them). "
     "Replace them with union-find: add_link unions two roots, are_connected compares roots. "
     "With union by size and path compression both are near O(1) amortised. The constructor "
     "simply calls add_link for the initial links, so there is one code path."),
        (None, "Union-find answers 'connected?' but forgets the links themselves, and a route needs "
               "them. So also keep an adjacency list in add_link, and answer route() with a BFS "
               "(fewest links = unweighted shortest path), recording each station's predecessor and "
               "walking back from b. Check connectivity first so an impossible route costs O(1)."),
    ],
    "bb-top-k-tickers": [
        ("""class TickerBoard:
    def __init__(self):
        self.counts = {}

    def insert(self, symbol: str) -> None:
        self.counts[symbol] = self.counts.get(symbol, 0) + 1

    def delete(self, symbol: str) -> None:
        count = self.counts.get(symbol, 0)
        if count == 0:
            return                               # nothing to remove: a no-op
        if count == 1:
            del self.counts[symbol]
        else:
            self.counts[symbol] = count - 1

    def top_k(self, k: int) -> list:
        return sorted(self.counts, key=lambda s: (-self.counts[s], s))[:k]
""", "Simplest correct version: a dict of counts, and top_k sorts by (-count, symbol), which "
     "puts the highest count first and breaks ties alphabetically. O(n log n) per top_k, fine "
     "for 2,000 operations."),
        (None, "top_k is now the hot call, so keep a max-heap of (-count, symbol) and push a fresh "
               "entry whenever a count changes, instead of updating in place (heaps can't). Old "
               "entries go stale; top_k pops, skips any entry whose count no longer matches the dict "
               "(lazy deletion), collects k live ones and pushes them back. Each stale entry is "
               "removed once, so top_k costs about k log n plus that cleanup."),
    ],
    "bb-flatten-multilevel": [
        ("""class Node:
    def __init__(self, val, prev=None, next=None, child=None):
        self.val, self.prev, self.next, self.child = val, prev, next, child


def flatten(head):
    def flat(node):                              # flatten the level starting at node; return its tail
        last = node
        while node:
            after = node.next
            if node.child:
                child_tail = flat(node.child)
                node.next, node.child.prev = node.child, node
                node.child = None
                child_tail.next = after
                if after:
                    after.prev = child_tail      # the back link that is easy to forget
                last = child_tail
            else:
                last = node
            node = after
        return last

    if head:
        flat(head)
    return head
""", "Recursion mirrors the structure: flattening a level returns its tail, so when a node has "
     "a child, flatten the child level first, then splice it between the node and its old next. "
     "Fix all four pointers (next, prev on both ends) and clear child. Recursion depth equals "
     "nesting depth: 50 is fine."),
        (None, "100,000 levels would blow Python's 1,000-frame recursion limit, so remove the "
               "recursion. Walk the list once; at a node with a child, find the child level's tail, "
               "splice the whole level in right after the node, and keep walking: the walk then "
               "enters the spliced level and handles its children the same way. O(n) time, O(1) "
               "extra space."),
    ],
    "bb-valid-triangle": [
        ("""def triangle_number(nums: list) -> int:
    nums = sorted(nums)
    total = 0
    for k in range(len(nums) - 1, 1, -1):         # nums[k] is the longest side
        i, j = 0, k - 1
        while i < j:
            if nums[i] + nums[j] > nums[k]:
                total += j - i                    # every i' in [i, j) works with this j
                j -= 1
            else:
                i += 1
    return total
""", "Sort, then fix the longest side nums[k]: only a + b > c needs checking. Two pointers "
     "below k: if nums[i] + nums[j] > nums[k], every index from i to j - 1 also works with j, "
     "so add j - i at once and move j down; otherwise move i up. O(n^2)."),
        (None, "With 200,000 numbers but only 1,001 possible values, count by value instead of by "
               "index. Choose sides by value x <= y <= z and multiply the counts, with combinations "
               "for repeated values (comb(c, 3) for x, x, x and so on). A prefix sum over the counts "
               "answers 'how many values lie strictly between y and x + y' in O(1). O(V^2) for "
               "V = 1,001 distinct values, independent of n."),
    ],
    "bb-cache-eviction": [
        ('''from collections import OrderedDict


class LRUCache:
    def __init__(self, capacity: int):
        self.capacity = capacity
        self.data = OrderedDict()             # least recently used first

    def get(self, key: int) -> int:
        if key not in self.data:
            return -1
        self.data.move_to_end(key)
        return self.data[key]

    def put(self, key: int, value: int) -> None:
        if key in self.data:
            self.data.move_to_end(key)
        elif len(self.data) == self.capacity:
            self.data.popitem(last=False)
        self.data[key] = value
''', "An OrderedDict is a hash map plus a doubly linked list, which is exactly an LRU "
     "cache: move_to_end() on every use, popitem(last=False) to evict the oldest. All O(1). Say "
     "what it replaces: a dict plus your own linked list of nodes."),
        ('''from collections import OrderedDict, defaultdict


class LRUCache:
    def __init__(self, capacity: int):
        self.capacity = capacity
        self.data = OrderedDict()             # least recently used first

    def get(self, key: int) -> int:
        if key not in self.data:
            return -1
        self.data.move_to_end(key)
        return self.data[key]

    def put(self, key: int, value: int) -> None:
        if key in self.data:
            self.data.move_to_end(key)
        elif len(self.data) == self.capacity:
            self.data.popitem(last=False)
        self.data[key] = value


class LFUCache:
    def __init__(self, capacity: int):
        self.capacity = capacity
        self.values, self.freq = {}, {}
        self.buckets = defaultdict(OrderedDict)   # use count -> keys, least recently used first
        self.min_freq = 0

    def _touch(self, key):
        f = self.freq[key]
        del self.buckets[f][key]
        if not self.buckets[f]:
            del self.buckets[f]
            if self.min_freq == f:
                self.min_freq = f + 1
        self.freq[key] = f + 1
        self.buckets[f + 1][key] = None

    def get(self, key: int) -> int:
        if key not in self.values:
            return -1
        self._touch(key)
        return self.values[key]

    def put(self, key: int, value: int) -> None:
        if key in self.values:
            self.values[key] = value
            self._touch(key)
            return
        if len(self.values) == self.capacity:
            old, _ = self.buckets[self.min_freq].popitem(last=False)
            if not self.buckets[self.min_freq]:
                del self.buckets[self.min_freq]
            del self.values[old], self.freq[old]
        self.values[key], self.freq[key] = value, 1
        self.buckets[1][key] = None
        self.min_freq = 1
''', "LFU needs two orders: by use count, then by recency within a count. Keep a bucket "
     "per count, each an OrderedDict of keys (least recent first), plus min_freq. A use moves "
     "the key from bucket f to f + 1 and bumps min_freq if bucket f emptied; eviction pops the "
     "oldest key of bucket min_freq; a new key resets min_freq to 1. Everything O(1)."),
        (None, "Two caches now duplicate the value bookkeeping, so split responsibilities: Cache owns "
               "the values and capacity, and an EvictionPolicy owns only the ordering of keys through "
               "four hooks. LRU and LFU become policies (the same structures as before, minus values), "
               "and any other policy, like the tests' FIFO, plugs in. One subtle change: delete() can "
               "empty the lowest bucket, so LFUPolicy.on_remove must recompute min_freq. The part 1 "
               "and 2 classes stay for their own tests."),
    ],
    "bb-huffman-decode": [
        ('''def decode(tree: list, codes: list) -> str:
    out, node = [], tree
    for code in codes:
        node = node[code]                  # follow the child with that index
        if isinstance(node, str):          # a leaf: emit it and start again at the root
            out.append(node)
            node = tree
    return "".join(out)
''', "Walk the tree: each code picks a child; reaching a string means a full character, so "
     "emit it and return to the root. One step per code, O(n)."),
        ('''def decode(tree: list, codes: list) -> str:
    out, node = [], tree
    for code in codes:
        node = node[code]                  # follow the child with that index
        if isinstance(node, str):          # a leaf: emit it and start again at the root
            out.append(node)
            node = tree
    return "".join(out)


class StreamDecoder:
    def __init__(self, tree: list):
        self.tree = tree
        self.node = tree                   # where the half-read code has got to

    def feed(self, codes: list) -> str:
        out = []
        for code in codes:
            self.node = self.node[code]
            if isinstance(self.node, str):
                out.append(self.node)
                self.node = self.tree
        return "".join(out)

    def at_boundary(self) -> bool:
        return self.node is self.tree
''', "The same walk, with the current node stored on the object instead of in a local, so "
     "a half-read character survives between chunks. at_boundary() is simply 'are we back at "
     "the root?'."),
        (None, "Encoding goes the other way, so don't search the tree per character: walk it once and "
               "record each leaf's path in a table, then concatenate table lookups. O(tree + output)."),
    ],
    "bb-top-k-words": [
        ('''import heapq
from collections import Counter


def top_k_frequent(words: list, k: int) -> list:
    counts = Counter(words)
    return heapq.nsmallest(k, counts, key=lambda w: (-counts[w], w))
''', "Count, then take the k smallest by (-count, word): highest count first, ties "
     "alphabetical. heapq.nsmallest keeps a heap of size k, so it's O(n log k), which answers "
     "the follow-up."),
        (None, "Per-call recounting is too slow, so keep counts live and a heap of (-count, word) with "
               "lazy deletion: push a new entry on each add, and in top() skip entries whose count is "
               "out of date. The k live entries popped go back on the heap. The same pattern as the "
               "Top K Tickers problem: name it if you've seen it."),
    ],
}
