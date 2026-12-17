"""More Bloomberg questions from 2026 reports (phone screens and onsite coding).

As in bloomberg.py, a rule the report leaves open is fixed in the statement, and the statement
says so. Where a report's own notes were wrong (the Candy Crush stack, the round-robin
counting, the gas-tank shortest path), the editorial explains the correct version. The reported
Meeting Rooms II is the app's existing problem; the Bloomberg page links it.
"""
import textwrap

from problems.multipart import T

CATEGORY = "Bloomberg"
EDITORIALS = {}
DISCUSSION_ANSWERS = {}

# ============================================================ round-robin schedules
RR_SOLUTION = '''def round_robin_schedules(n: int) -> list:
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


def one_schedule(n: int) -> list:
    teams = list(range(1, n + 1)) + ([None] if n % 2 else [])   # None: the bye slot
    size = len(teams)
    rounds = []
    for _ in range(size - 1):
        pairs = [(teams[i], teams[size - 1 - i]) for i in range(size // 2)]
        rounds.append([(min(a, b), max(a, b)) for a, b in pairs if a is not None and b is not None])
        teams = [teams[0], teams[-1]] + teams[1:-1]  # keep team 1 fixed, rotate the rest
    return rounds
'''

# Shared by the tests: turn tuples into lists (results travel as JSON) and sort the schedules.
RR_NORM = '''
def norm(schedules):
    return sorted([[[list(pair) for pair in rnd] for rnd in schedule] for schedule in schedules])


def valid(n, rounds):
    """Any valid schedule: right round count and size, no team twice in a round, every pair once."""
    want = n - 1 if n % 2 == 0 else n
    seen = set()
    if len(rounds) != want:
        return False
    for rnd in rounds:
        teams = [t for pair in rnd for t in pair]
        if len(rnd) != n // 2 or len(set(teams)) != len(teams) or not all(1 <= t <= n for t in teams):
            return False
        seen.update(frozenset(pair) for pair in rnd)
    return len(seen) == n * (n - 1) // 2
'''


def _rr(code):
    return RR_NORM.strip() + "\n\n\n" + textwrap.dedent(code).strip()


RR_N6 = [
    [[[1, 2], [3, 4], [5, 6]], [[1, 3], [2, 5], [4, 6]], [[1, 4], [2, 6], [3, 5]], [[1, 5], [2, 4], [3, 6]], [[1, 6], [2, 3], [4, 5]]],
    [[[1, 2], [3, 4], [5, 6]], [[1, 3], [2, 6], [4, 5]], [[1, 4], [2, 5], [3, 6]], [[1, 5], [2, 3], [4, 6]], [[1, 6], [2, 4], [3, 5]]],
    [[[1, 2], [3, 5], [4, 6]], [[1, 3], [2, 4], [5, 6]], [[1, 4], [2, 5], [3, 6]], [[1, 5], [2, 6], [3, 4]], [[1, 6], [2, 3], [4, 5]]],
    [[[1, 2], [3, 5], [4, 6]], [[1, 3], [2, 6], [4, 5]], [[1, 4], [2, 3], [5, 6]], [[1, 5], [2, 4], [3, 6]], [[1, 6], [2, 5], [3, 4]]],
    [[[1, 2], [3, 6], [4, 5]], [[1, 3], [2, 4], [5, 6]], [[1, 4], [2, 6], [3, 5]], [[1, 5], [2, 3], [4, 6]], [[1, 6], [2, 5], [3, 4]]],
    [[[1, 2], [3, 6], [4, 5]], [[1, 3], [2, 5], [4, 6]], [[1, 4], [2, 3], [5, 6]], [[1, 5], [2, 6], [3, 4]], [[1, 6], [2, 4], [3, 5]]],
]

RR_N5 = [
    [[[2, 3], [4, 5]], [[1, 4], [3, 5]], [[1, 5], [2, 4]], [[1, 3], [2, 5]], [[1, 2], [3, 4]]],
    [[[2, 3], [4, 5]], [[1, 5], [3, 4]], [[1, 4], [2, 5]], [[1, 2], [3, 5]], [[1, 3], [2, 4]]],
    [[[2, 4], [3, 5]], [[1, 3], [4, 5]], [[1, 4], [2, 5]], [[1, 5], [2, 3]], [[1, 2], [3, 4]]],
    [[[2, 4], [3, 5]], [[1, 5], [3, 4]], [[1, 2], [4, 5]], [[1, 3], [2, 5]], [[1, 4], [2, 3]]],
    [[[2, 5], [3, 4]], [[1, 3], [4, 5]], [[1, 5], [2, 4]], [[1, 2], [3, 5]], [[1, 4], [2, 3]]],
    [[[2, 5], [3, 4]], [[1, 4], [3, 5]], [[1, 2], [4, 5]], [[1, 5], [2, 3]], [[1, 3], [2, 4]]],
]

ROUND_ROBIN = {
    "id": "bb-round-robin-schedule",
    "title": "Round-Robin Tournament Schedules",
    "difficulty": "Hard",
    "category": CATEGORY,
    "stage": "Phone screen / onsite",
    "tags": ["backtracking", "recursion", "math"],
    "entry": "round_robin_schedules",
    "mode": "script",
    "target_minutes": 40,
    "timeout": 30,
    "description": """
*Reported once from Bloomberg, last in February 2026 (phone screen and onsite coding): enumerate
every round-robin schedule, then the odd-n case with a bye. The report leaves open which
schedules count as different; the statement fixes that (rounds are not told apart by their
order), which is what makes its reference counts (1 schedule for 4 teams, 6 for 6) come out
right.*

Teams are numbered `1..n`. A **round** pairs teams off so that no team plays twice in it. A
**schedule** is a list of rounds in which every pair of teams meets **exactly once**.

Two schedules that only list the same rounds in a different order, or the same pairs in a
different order, are the **same** schedule. To make each schedule come out one way, write it in
this **canonical form**:

- a pair is `(a, b)` with `a < b`;
- a round's pairs are sorted;
- rounds are ordered by a fixed rule, given in each part.

The number of schedules explodes (6 for 6 teams, 6,240 for 8, over a billion for 10), so the
tests go up to 8 teams.
""",
    "parts": [
        {
            "title": "Every schedule, even n",
            "description": """
```python
def round_robin_schedules(n: int) -> list[list[list[tuple[int, int]]]]: ...
```

`n` is even, `2 <= n <= 8`. A schedule has `n - 1` rounds of `n / 2` pairs. Order the rounds
by team 1's opponent: **round `i` (from 0) is the one where team 1 plays team `i + 2`**.
Return every schedule once, in any order.

```python
round_robin_schedules(4)
# [[[(1, 2), (3, 4)],
#   [(1, 3), (2, 4)],
#   [(1, 4), (2, 3)]]]        exactly one schedule
round_robin_schedules(2)      # [[[(1, 2)]]]
len(round_robin_schedules(6)) # 6
```
""",
        },
        {
            "title": "Odd n: a bye each round",
            "description": """
```python
def schedules_with_byes(n: int) -> list[list[list[tuple[int, int]]]]: ...
```

Now `2 <= n <= 8` may be odd. With odd `n`, each round leaves exactly one team out (it has a
**bye**), so a schedule has `n` rounds of `(n - 1) / 2` pairs, and every team sits out exactly
once. A round lists only its pairs: the team that's missing is the one with the bye. Order the
rounds by who sits out: **round `i` (from 0) is the one where team `i + 1` has the bye**.

For even `n`, return exactly what part 1 returns.

```python
schedules_with_byes(3)
# [[[(2, 3)],                team 1 sits out
#   [(1, 3)],                team 2 sits out
#   [(1, 2)]]]               team 3 sits out
len(schedules_with_byes(5))  # 6
```
""",
        },
        {
            "title": "Just one schedule, any n",
            "description": """
```python
def one_schedule(n: int) -> list[list[tuple[int, int]]]: ...
```

The interviewer caps the output at **one** schedule, for any `n >= 2` (the tests go up to
600). Any valid schedule passes, and the order of rounds, of pairs and inside a pair is free
here: `n - 1` rounds of `n / 2` pairs for even `n`, `n` rounds of `(n - 1) / 2` pairs for odd
`n`, no team twice in a round, every pair exactly once.

Enumeration can't get there, so this needs a direct construction.
""",
        },
    ],
    "discussion": [
        "Why do the counts grow so fast (1, 6, 6,240, then over a billion for 10 teams)? What does that mean for the running time of part 1?",
        "Your part 1 recursion explores dead ends: rounds that can't be completed. How would you prune them earlier?",
        "Prove that the circle method in part 3 makes every pair meet exactly once.",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- Nested functions see the outer function's variables, so the recursion can share one
  `rounds` list and one `played` set instead of passing them down (Java needs fields or
  parameters). Reassigning an outer variable needs `nonlocal`; mutating it doesn't.
- `schedules.append(list(rounds))` stores a **copy**: appending `rounds` itself would store a
  reference that the backtracking later empties.
- Tuples are hashable, so `(a, b)` can go straight into a set.
- `rest[:i] + rest[i + 1:]` is "the list without element i" in one expression.
""",
    "starter": '''def round_robin_schedules(n: int) -> list:
    pass


def schedules_with_byes(n: int) -> list:
    pass


def one_schedule(n: int) -> list:
    pass
''',
    "solution": RR_SOLUTION,
    "tests": [
        T(1, _rr("result = norm(round_robin_schedules(4))"),
          [[[[1, 2], [3, 4]], [[1, 3], [2, 4]], [[1, 4], [2, 3]]]], label="example: 4 teams, one schedule"),
        T(1, _rr("result = norm(round_robin_schedules(2))"), [[[[1, 2]]]], label="2 teams"),
        T(1, _rr("result = norm(round_robin_schedules(6))"), RR_N6, label="6 teams: all 6 schedules"),
        T(1, _rr("""
            schedules = norm(round_robin_schedules(8))
            canonical = all(rnd[0] == [1, i + 2] and rnd == sorted(rnd) and all(a < b for a, b in rnd)
                            for schedule in schedules for i, rnd in enumerate(schedule))
            distinct = len({str(s) for s in schedules})
            result = [len(schedules), distinct, all(valid(8, s) for s in schedules), canonical]
        """), [6240, 6240, True, True], label="8 teams: 6,240 schedules, all valid, canonical and distinct",
          time_limit_ms=6000),
        T(2, _rr("result = norm(schedules_with_byes(3))"),
          [[[[2, 3]], [[1, 3]], [[1, 2]]]], label="example: 3 teams"),
        T(2, _rr("result = norm(schedules_with_byes(5))"), RR_N5, label="5 teams: all 6 schedules"),
        T(2, _rr("result = [norm(schedules_with_byes(4)), norm(schedules_with_byes(2))]"),
          [[[[[1, 2], [3, 4]], [[1, 3], [2, 4]], [[1, 4], [2, 3]]]], [[[[1, 2]]]]], label="even n: same as part 1"),
        T(2, _rr("""
            schedules = norm(schedules_with_byes(7))
            sits_out = all({t for pair in rnd for t in pair} == set(range(1, 8)) - {i + 1}
                           for schedule in schedules for i, rnd in enumerate(schedule))
            result = [len(schedules), len({str(s) for s in schedules}), all(valid(7, s) for s in schedules), sits_out]
        """), [6240, 6240, True, True], label="7 teams: 6,240 schedules, round i gives team i + 1 the bye",
          time_limit_ms=6000),
        T(3, _rr("result = [n for n in range(2, 41) if not valid(n, one_schedule(n))]"), [],
          label="valid for every n from 2 to 40"),
        T(3, _rr("result = [valid(4, one_schedule(4)), valid(3, one_schedule(3)), len(one_schedule(9)), len(one_schedule(10))]"),
          [True, True, 9, 9], label="small n; odd n has n rounds, even n has n - 1"),
        T(3, _rr("result = [valid(600, one_schedule(600)), valid(599, one_schedule(599))]"), [True, True],
          label="600 and 599 teams", time_limit_ms=5000),
    ],
}

EDITORIALS["bb-round-robin-schedule"] = [
    """
**What this part adds:** enumerate every way to split all pairs into `n - 1` perfect rounds,
each schedule exactly once.

**How to spot it:** "return **all** valid arrangements" with constraints that can fail
halfway is backtracking: build one choice at a time, undo it, try the next. The hard part is
not the search but **symmetry**: the same schedule can be built in many orders, and each
order must be ruled out by a rule, not by deduplicating afterwards.

**Brute force:** list all perfect matchings of the teams (3 for n = 4, 15 for 6, 105 for
8), try every combination of `n - 1` of them, and keep the combinations that cover every
pair. For n = 8 that's C(105, 7), about 2.3 * 10^10 combinations: hopeless.

**Idea:** two symmetries to break.

1. **Inside a round**, pairs can be listed in any order and each pair two ways. Always give
   the **lowest unmatched team** the left slot and try each possible partner for it. Every
   matching is then built exactly once, already sorted.
2. **Across rounds**, the same set of rounds can come in any order. Team 1 meets each other
   team exactly once, so it meets them in `n - 1` different rounds: name round `i` after
   team 1's opponent, `i + 2`, and **fix** that pair before filling the rest of the round.

A shared `played` set rejects any pair used in an earlier round.

**Walkthrough** n = 4:

```text
round 0: fix (1,2); lowest free is 3, partner 4      -> [(1,2),(3,4)]
round 1: fix (1,3); lowest free is 2, partner 4      -> [(1,3),(2,4)]
round 2: fix (1,4); lowest free is 2, partner 3      -> [(1,4),(2,3)]
all 3 rounds filled -> one schedule; nothing else to try
```

For n = 6 the search hits dead ends: a round can be half filled and then have no unplayed
partner left for the next team. Backtracking undoes the last pair and tries another.

**Steps:**

1. `schedules, rounds, played = [], [], set()`.
2. `next_round()`: if `len(rounds) == n - 1`, append a copy of `rounds`. Otherwise fix
   `(1, len(rounds) + 2)`, mark it played, call `fill` with the other teams, then unmark it.
3. `fill(free, pairs)`: if `free` is empty, append `sorted(pairs)` to `rounds`, call
   `next_round()`, pop. Otherwise take `low = free[0]`; for each unplayed partner, mark,
   recurse with both removed, unmark.

**Complexity:** proportional to the number of schedules times the work per schedule, plus
the dead ends: fine to n = 8, impossible at n = 10 (1,225,566,720 schedules) whatever the
code. Depth is only `n^2 / 2` pairs, so recursion is safe.

**Pitfalls:**

- Not fixing team 1's opponent: every schedule comes out `(n - 1)!` times (6 times for
  n = 4, 120 times for n = 6).
- Appending `rounds` instead of `list(rounds)`: later backtracking empties the stored lists.
- Deduplicating at the end with a set: correct, but it searches `(n - 1)!` times more.
""",
    """
**What this part adds:** odd `n`, where each round leaves one team out.

**Idea:** add a **ghost** team `n + 1`. Playing the ghost means sitting out. Every schedule
for `n + 1` (even) is a schedule for `n` with byes and vice versa, so run part 1 on `n + 1`,
drop the ghost's pair from each round, and reorder the rounds by who sat out: that's the
rule this part asks for (part 1's order, by team 1's opponent, would put team 1's bye,
its round against the ghost, last).

**Walkthrough** n = 3, ghost 4:

```text
part 1 on 4:  [(1,2),(3,4)]  [(1,3),(2,4)]  [(1,4),(2,3)]
drop ghost:   [(1,2)] bye 3  [(1,3)] bye 2  [(2,3)] bye 1
sort by bye:  [(2,3)], [(1,3)], [(1,2)]
```

The ghost has the highest number, so in a canonical pair it is always on the right: the bye
team is the `a` of the pair `(a, n + 1)`.

**Complexity:** the same as part 1 for `n + 1` teams.

**Pitfalls:**

- Writing a second search for odd `n` (a bye per round, each team once): it works, but it's
  a lot of new code for what one extra team gives for free.
- Forgetting the even case: it must return part 1's answer.
""",
    """
**What this part adds:** one schedule, fast, for any `n`.

**Idea:** the **circle method**. Put the teams in a row (add a `None` slot for the bye when
`n` is odd), fold the row in half and pair the two ends inward: `teams[i]` with
`teams[size - 1 - i]`. Then keep `teams[0]` fixed and rotate everyone else one place, and
repeat for `size - 1` rounds. Pairs that include `None` are byes and are dropped.

**Walkthrough** n = 4:

```text
1 2 3 4    pairs (1,4) (2,3)
1 4 2 3    pairs (1,3) (4,2)
1 3 4 2    pairs (1,2) (3,4)
```

Each pair meets exactly once (the discussion has the proof).

**Complexity:** O(n^2) time and output: `n - 1` rounds of `n / 2` pairs, plus an O(n)
rotation per round.

**Pitfalls:**

- Rotating the whole row, team 1 included: then pairs repeat.
- Forgetting the bye slot for odd `n`: the fold then leaves a team unpaired.

**Follow-ups:** counting schedules without listing them (the counts are known only for small
`n`; there's no simple formula); fairness constraints such as home and away balance (each
team should alternate where possible); scheduling with fixed constraints ("A can't play in
round 1"), where the search from part 1 comes back with extra pruning.
""",
]

DISCUSSION_ANSWERS["bb-round-robin-schedule"] = [
    """
The counts are the number of ways to split all pairs into perfect rounds (a "1-factorization"
of the complete graph): 1, 1, 6, 6,240 and 1,225,566,720 for 2, 4, 6, 8 and 10 teams. Each new
pair of teams multiplies the choices in every round, and the number of rounds grows too, so
growth is far faster than exponential.

For the running time this means there's no useful bound in terms of `n` alone: any algorithm
that lists all schedules costs at least the size of its output. What you can say is how much
work you do **per schedule** and per dead end. Interviewers accept "output-sensitive: fine to 8
teams, impossible at 10 whatever the code", followed by "if you only need one, part 3 is
O(n^2)".
""",
    """
A few prunes, cheapest first:

- **Forward checking.** After placing a pair, check that every team still free in this round
  has at least one unplayed partner among the other free teams. If one has none, the round
  can't be completed: give up now instead of after filling the teams before it.
- **Pick the most constrained team first.** Instead of always the lowest free team, choose the
  free team with the fewest unplayed partners left among the free teams. (This changes which
  team takes the "left" slot, so the canonical order must then come from sorting the finished
  round, and each matching must still be generated once: pair the chosen team with each
  candidate, as now.)
- **Bitmasks.** For up to 64 teams, keep `unplayed[a]` as an int bitmask; "unplayed partners
  of `a` among the free teams" is then one `&`, which makes both checks cheap.

None of this changes the output size, which dominates for 8 teams and up; it cuts the dead
ends. (A check at round boundaries doesn't help: after `r` full rounds every team has played
exactly `r` games, so every team always has exactly as many unplayed opponents as rounds
left.)
""",
    """
Fix team `t0` and arrange the other `m - 1` teams (m even, counting the bye slot) on a circle;
in round `r` the circle is rotated `r` steps. Number the moving positions `0..m - 2` and note
that the pairing folds the row: the moving team at circle position `p` meets the moving team at
position `q` exactly when `p + q` is a fixed constant modulo `m - 1`, and one position each
round meets `t0`.

Take two moving teams `x` and `y` with starting positions `px` and `py`. After `r` rotations
their positions are `px + r` and `py + r`, so they meet when `px + py + 2r` equals the
constant modulo `m - 1`. Because `m - 1` is odd, 2 has an inverse modulo `m - 1`, so exactly
one `r` in `0..m - 2` solves it: they meet exactly once. Team `t0` meets the moving team at
one fixed position each round, and the rotation brings every moving team there once. So every
pair meets exactly once in the `m - 1` rounds, and with an odd `n` the bye slot gives each
team exactly one bye.
""",
]
ROUND_ROBIN["editorial"] = EDITORIALS["bb-round-robin-schedule"]
ROUND_ROBIN["discussion_answers"] = DISCUSSION_ANSWERS["bb-round-robin-schedule"]

# ============================================================ gas tank grid
GAS_SOLUTION = '''from collections import deque

MOVES = ((1, 0), (-1, 0), (0, 1), (0, -1))


def min_moves(grid: list[str], start_gas: int, capacity: int) -> int:
    rows, cols = len(grid), len(grid[0])
    start = next((r, c) for r, row in enumerate(grid) for c, cell in enumerate(row) if cell == "S")
    most_gas = {start: start_gas}                # the most gas any visit has brought to each cell
    queue = deque([(start, start_gas, 0)])
    while queue:
        (r, c), gas, moves = queue.popleft()
        if grid[r][c] == "E":
            return moves
        if gas == 0:
            continue
        for dr, dc in MOVES:
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "#":
                left = capacity if grid[nr][nc] == "G" else gas - 1
                if left > most_gas.get((nr, nc), -1):    # otherwise an earlier visit was at least as good
                    most_gas[(nr, nc)] = left
                    queue.append(((nr, nc), left, moves + 1))
    return -1


def can_reach(grid: list[str], start_gas: int, capacity: int) -> bool:
    return min_moves(grid, start_gas, capacity) != -1
'''

GAS_BIG = '''
import random


def big_grid(seed, size, wall, station):
    rng = random.Random(seed)
    grid = [[rng.choice("#" if rng.random() < wall else ("G" if rng.random() < station else "."))
             for _ in range(size)] for _ in range(size)]
    grid[0][0], grid[-1][-1] = "S", "E"
    return ["".join(row) for row in grid]
'''


def _big(code):
    return GAS_BIG.strip() + "\n\n\n" + textwrap.dedent(code).strip()


GAS = {
    "id": "bb-gas-grid",
    "title": "Gas Tank Grid Reachability",
    "difficulty": "Hard",
    "category": CATEGORY,
    "stage": "Onsite",
    "tags": ["bfs", "grid", "graph", "state space"],
    "entry": "can_reach",
    "mode": "script",
    "target_minutes": 35,
    "timeout": 30,
    "description": """
*Reported once from Bloomberg onsite coding, last in January 2026. The report says to clarify
whether stations refill every time and whether you can stand still; the statement fixes both,
as below.*

A grid is a list of equal-length strings. Each cell is one of:

| cell | meaning |
| --- | --- |
| `.` | empty |
| `#` | wall: can't be entered |
| `G` | gas station: **entering it** fills the tank to `capacity`, every time |
| `S` | start (exactly one); you begin here with `start_gas` |
| `E` | goal (exactly one) |

Each move goes up, down, left or right to a cell inside the grid that isn't a wall, and costs
**1** unit of gas. You can't move with an empty tank, but arriving with 0 is fine. You can't
wait in place. `0 <= start_gas <= capacity`. Grids go up to 150 x 150, with `capacity` up to
20.

```text
S . . #
# # . G        start_gas = capacity = 5
E . . .
```

The direct route from `S` to `E` is 6 moves, one more than the tank holds. Going through `G`
(4 moves, refill to 5) and on to `E` (4 more moves) works: 8 moves.
""",
    "parts": [
        {
            "title": "Can you reach E?",
            "description": """
```python
def can_reach(grid: list[str], start_gas: int, capacity: int) -> bool: ...
```

```python
can_reach(["S..#", "##.G", "E..."], 5, 5)   # True: through the station
can_reach(["S..#", "##.G", "E..."], 3, 3)   # False: 3 isn't enough to get to G and on to E
can_reach(["E..S.G"], 2, 5)                 # True: right to G first, then back past S
can_reach(["S.E"], 1, 9)                    # False: E is 2 moves away
```
""",
        },
        {
            "title": "Fewest moves",
            "description": """
```python
def min_moves(grid: list[str], start_gas: int, capacity: int) -> int: ...
```

Return the fewest moves from `S` to `E`, or `-1` if `E` can't be reached.

```python
min_moves(["S..#", "##.G", "E..."], 5, 5)   # 8
min_moves(["E..S.G"], 2, 5)                 # 7: S -> G is 2, G -> E is 5
min_moves(["E..S.G"], 3, 5)                 # 3: straight there
min_moves(["S#E"], 5, 5)                    # -1
```
""",
        },
    ],
    "discussion": [
        "Why is a plain BFS that marks each cell visited once wrong here? Give the smallest grid you can that breaks it.",
        "The report asks: what if refuelling is optional? And what if it costs a move to stop and refuel? What changes in each case?",
        "What if each station can be used only once? What happens to the state space?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `collections.deque` is the BFS queue (`ArrayDeque`): `append` and `popleft` are O(1);
  `list.pop(0)` is O(n).
- Strings index like arrays, so `grid[r][c]` works on a list of strings: no `char[][]` needed.
- `next(generator)` finds the first match in one line: `next((r, c) for r, row in
  enumerate(grid) for c, cell in enumerate(row) if cell == "S")`.
- Tuples are hashable dict keys: `most_gas[(r, c)]` instead of a 2-D array, or build
  `[[-1] * cols for _ in range(rows)]` (not `[[-1] * cols] * rows`, which shares one row).
""",
    "starter": '''def can_reach(grid: list[str], start_gas: int, capacity: int) -> bool:
    pass


def min_moves(grid: list[str], start_gas: int, capacity: int) -> int:
    pass
''',
    "solution": GAS_SOLUTION,
    "tests": [
        T(1, 'result = [can_reach(["S..#", "##.G", "E..."], 5, 5), can_reach(["S..#", "##.G", "E..."], 3, 3)]',
          [True, False], label="example: through the station; not enough gas"),
        T(1, 'result = [can_reach(["E..S.G"], 2, 5), can_reach(["E..S.G"], 3, 5)]', [True, True],
          label="a cell revisited with more gas (marking cells visited once fails this)"),
        T(1, 'result = [can_reach(["S.E"], 2, 9), can_reach(["S.E"], 1, 9), can_reach(["SE"], 0, 0), can_reach(["S#E"], 5, 5)]',
          [True, False, False, False], label="arrive with 0; one short; an empty tank; a wall"),
        T(1, 'result = [can_reach(["S.G.G.G.E"], 2, 2), can_reach(["SGGGGGGGE"], 1, 1), can_reach(["S.G...E"], 2, 3)]',
          [True, True, False], label="hopping between stations; every station refills; one short after the last"),
        T(1, _big("result = [can_reach(big_grid(1, 150, 0.22, 0.08), 9, 9), can_reach(big_grid(1, 150, 0.22, 0.08), 7, 7)]"),
          [True, False], label="150 x 150 grid", time_limit_ms=3000),
        T(2, 'result = [min_moves(["S..#", "##.G", "E..."], 5, 5), min_moves(["S..#", "##.G", "E..."], 2, 3)]',
          [8, -1], label="example: 8 moves through the station; unreachable"),
        T(2, 'result = [min_moves(["E..S.G"], 2, 5), min_moves(["E..S.G"], 3, 5), min_moves(["S#E"], 5, 5)]',
          [7, 3, -1], label="the detour; straight there; a wall"),
        T(2, 'result = [min_moves(["S.E"], 2, 9), min_moves(["S.G..E"], 2, 3), min_moves(["S.G.G.G.E"], 2, 2)]',
          [2, 5, 8], label="short paths"),
        T(2, _big("""
            grid = big_grid(1, 150, 0.22, 0.08)
            result = [min_moves(grid, 9, 9), min_moves(grid, 12, 12), min_moves(grid, 20, 20), min_moves(grid, 7, 7)]
        """), [312, 300, 298, -1], label="150 x 150 grid, several tank sizes", time_limit_ms=4000),
    ],
}

EDITORIALS["bb-gas-grid"] = [
    """
**What this part adds:** reachability when every move spends a resource and some cells
restore it.

**How to spot it:** a grid and "can you get from S to E" is BFS. The twist, a quantity
carried along the path, means the **state** is not just the cell: being at a cell with 1 gas
and being there with 9 are different situations. When a constraint is carried along the path,
add it to the state: BFS over `(row, col, gas)`.

**Brute force:** DFS over every path, tracking gas. Paths can revisit cells (that's the point
of the detours), so without a visited set it never ends; with a visited set on cells alone it
gives wrong answers (below).

**Idea:** BFS over states `(cell, gas)`. From a state with gas > 0, each open neighbour
gives the state `(neighbour, capacity)` if it's a station, else `(neighbour, gas - 1)`. A
`seen` set over states keeps it finite: at most `rows * cols * (capacity + 1)` states.

A smaller version: keep **the most gas any visit has brought to each cell**, and only enqueue
a new visit if it brings strictly more. A visit with less or equal gas can't do anything the
earlier one couldn't. Each cell is enqueued at most `capacity + 1` times, and the memory is
one number per cell.

**Walkthrough** `["E..S.G"]`, start 2, capacity 5 (columns 0 to 5, S at 3):

```text
start   S(3) gas 2
move 1  col 2 gas 1, col 4 gas 1
move 2  col 1 gas 0 (stuck), G(5) gas 5
move 3  col 4 gas 4   <- col 4 again, with more gas than before: enqueued
move 4  S(3) gas 3
...     col 2 gas 2, col 1 gas 1, E(0) gas 0 at move 7
```

A plain BFS that marks col 4 visited at move 1 never comes back with the fuller tank, and
answers False.

**Steps:**

1. Find `S`. `most_gas = {start: start_gas}`, `queue = deque([(start, start_gas)])`.
2. Pop a state. If it's `E`, return True. If gas is 0, skip it.
3. For each open neighbour, compute the gas on arrival; if it beats `most_gas` there, record
   it and enqueue.
4. Queue empty: return False.

**Complexity:** O(rows * cols * capacity) time; O(rows * cols) for `most_gas` (the queue can
still hold more).

**Pitfalls:**

- `visited` on cells only (the trap the report names).
- Refilling to `capacity` only on the first visit to a station: this statement refills every
  time.
- Checking `gas == 0` **before** looking at `E`: arriving with 0 counts.
""",
    """
**What this part adds:** the fewest moves, not just yes or no.

**Idea:** the same BFS, carrying the move count. Every move costs exactly 1, so BFS already
pops states in order of moves: the first time `E` is popped is the shortest path. The
report's notes suggest switching to Dijkstra for this; that's only needed when moves have
different costs. With unit costs BFS is Dijkstra.

The `most_gas` rule is still safe: BFS enqueues in order of moves, so an earlier visit to a
cell with at least as much gas also had **at most as many moves**. It is at least as good in
both ways, so dropping the later one loses nothing.

**Walkthrough** the example grid, start 5, capacity 5:

```text
S(0,0) -> (0,1) -> (0,2) -> (1,2) -> G(1,3)        4 moves, refill to 5
G(1,3) -> (2,3) -> (2,2) -> (2,1) -> E(2,0)        4 more: 8 in total
```

The direct route `S -> (0,1) -> (0,2) -> (1,2) -> (2,2) -> (2,1) -> E` is 6 moves: the tank
is empty at `(2,1)`, one move short.

**Complexity:** as part 1.

**Pitfalls:**

- Answering with a DFS that stops at the first path to `E`: DFS doesn't explore in order of
  moves, so its first path is often not the shortest.
- Using a priority queue: correct but slower, and it suggests you didn't see that every move
  costs 1.

**Follow-ups:** optional refuelling and refuelling that costs a move (discussion); stations
usable once (discussion); different move costs (then Dijkstra over `(cell, gas)` states);
returning the path itself (store each state's parent).
""",
]

DISCUSSION_ANSWERS["bb-gas-grid"] = [
    """
Plain BFS assumes that the first visit to a cell is the best one, which holds when the only
thing that matters about a visit is how many moves it took. Here a later visit can arrive with
**more gas** (after a detour to a station), and that extra gas can open paths the first visit
couldn't. Marking the cell visited throws that later visit away.

The smallest example in the tests is one row: `["E..S.G"]` with 2 gas and capacity 5. Plain
BFS reaches the cell right of `S` with 1 gas, then the station; coming back from the station
with 4 gas it finds that cell already visited and stops. The left side ran dry at the cell
next to `E`. Answer False; the truth is True in 7 moves.
""",
    """
**Optional refuelling** (free, on entering a station): nothing changes. More gas is never
worse, because gas only limits what you can do. So you'd always refuel; the same code is
right.

**Refuelling costs a move** (you stop for one turn): now each station cell gives two choices,
pass through with `gas - 1`, or stop and spend one extra move to fill up. The state stays
`(cell, gas)`, but a refuel is an extra edge from `(station, g)` to `(station, capacity)` with
cost 1. Every edge still costs 1, so BFS still finds the fewest moves. The `most_gas`
shortcut still works too.

Say it out loud in the interview: "the state space doesn't change, only the edges".
""",
    """
Then it matters **which** stations you've already used, so they become part of the state:
`(cell, gas, used_stations)`, with `used_stations` a bitmask. With `k` stations that's up to
`rows * cols * (capacity + 1) * 2^k` states: fine for a handful of stations, hopeless for
dozens.

Ways to keep it tractable:

- Compress the grid to a graph of the points that matter (`S`, `E` and the stations), with
  BFS distances between them, then search over (current station, used set). Leaving a
  station you always have a full tank, so gas drops out of the state: a hop is allowed when
  its distance is at most `capacity` (or at most `start_gas` from `S`). That's the
  travelling-salesman-style bitmask search, `O(2^k * k^2)` after `k + 1` BFS passes.
- Say up front that it's exponential in the number of stations and ask how many there are.
""",
]
GAS["editorial"] = EDITORIALS["bb-gas-grid"]
GAS["discussion_answers"] = DISCUSSION_ANSWERS["bb-gas-grid"]

# ============================================================ candy crush 1-D
CANDY_SOLUTION = '''def crush_runs(runs: list, k: int = 3) -> list:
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


class CandyStream:
    def __init__(self, k: int = 3):
        self.k = k
        self.stack = []                          # as in crush_runs, but the top may still grow
        self.length = 0                          # characters in the stack

    def add(self, ch: str) -> int:
        stack = self.stack
        if stack and stack[-1][0] == ch:
            stack[-1][1] += 1
        else:
            if stack and stack[-1][1] >= self.k:
                self.length -= stack.pop()[1]
            if stack and stack[-1][0] == ch:
                stack[-1][1] += 1
            else:
                stack.append([ch, 1])
        self.length += 1
        top = stack[-1][1]
        return self.length - (top if top >= self.k else 0)

    def state(self) -> str:
        stack = self.stack
        end = len(stack) - 1 if stack and stack[-1][1] >= self.k else len(stack)
        return "".join(ch * count for ch, count in stack[:end])
'''

# Tests for parts 2 and 3 compare against this slow but obviously right version of the rule.
CANDY_ORACLE = '''
def oracle(s, k=3):
    while True:
        i = 0
        while i < len(s):
            j = i
            while j < len(s) and s[j] == s[i]:
                j += 1
            if j - i >= k:
                break
            i = j
        else:
            return s
        s = s[:i] + s[j:]
'''

CANDY_NESTED = '''
levels = 60_000
left = "".join(("a" if i % 2 else "b") * 2 for i in range(levels))
right = "".join(("a" if i % 2 else "b") for i in reversed(range(levels)))
s = "xy" + left + right + "z"      # 180,003 characters; the middle collapses one level at a time
'''


def _with(prefix, code):
    return textwrap.dedent(prefix).strip() + "\n\n\n" + textwrap.dedent(code).strip()


CANDY = {
    "id": "bb-candy-crush-1d",
    "title": "Candy Crush 1D",
    "difficulty": "Medium",
    "category": CATEGORY,
    "stage": "Phone screen / onsite",
    "tags": ["stack", "strings", "simulation"],
    "entry": "crush",
    "mode": "script",
    "target_minutes": 30,
    "timeout": 30,
    "description": """
*Reported once from Bloomberg, last in January 2026 (phone screen and onsite coding), with a
plain-string input, a run-length-encoded input, a configurable `k` and a streaming
follow-up. The report says "repeatedly remove any run", but the order changes the answer
(see the last example below), so the statement fixes it: the **leftmost** run goes first.
That's also the order a left-to-right scan produces.*

A **run** is a maximal block of equal adjacent characters. Repeat until nothing changes:
**remove the leftmost run of length `k` or more**. Removing it can join the characters on
either side into a new, longer run, which may then be removed too. `k >= 2`, and `k` defaults
to 3.

```text
"aaabbbacd"   remove aaa -> "bbbacd"   remove bbb -> "acd"
"abbcccbba"   remove ccc -> "abbbba"   remove bbbb -> "aa"
"aaaa"        a run of 4 is removed whole -> ""
"abababbbbaaacb"
              leftmost first: remove bbbb -> "ababaaaacb", then aaaa -> "ababcb"
              (removing bbbb and aaa together would leave "ababacb": a different answer)
```

Inputs go up to 200,000 characters (or runs).
""",
    "parts": [
        {
            "title": "Crush a string",
            "description": """
```python
def crush(s: str, k: int = 3) -> str: ...
```

```python
crush("aaabbbacd")         # "acd"
crush("aaaa")              # ""
crush("abba", 2)           # "": bb goes, then aa
crush("aaabbbb", 4)        # "aaa"
crush("abababbbbaaacb")    # "ababcb"
```
""",
        },
        {
            "title": "Run-length input",
            "description": """
```python
def crush_runs(runs: list[tuple], k: int = 3) -> list[list]: ...
```

The input is now run-length encoded: `(value, count)` pairs with `count >= 1`. Values can be
any comparable type (characters, ints), and two neighbouring pairs may have the same value
(they form one run). Apply the same rule and return the result as `[value, count]` pairs,
with neighbouring values different.

```python
crush_runs([(1, 2), (2, 3), (1, 1)])              # []: the 2s go, then 1+1+1
crush_runs([("a", 1), ("a", 1), ("b", 1)])        # [["a", 2], ["b", 1]]
crush_runs([("x", 10**9)])                        # []
crush_runs([("x", 2), ("y", 5), ("x", 1), ("z", 1)])   # [["z", 1]]
```

Counts can be huge, so don't expand the runs into a string.
""",
        },
        {
            "title": "Streaming",
            "description": """
```python
class CandyStream:
    def __init__(self, k: int = 3): ...
    def add(self, ch: str) -> int: ...
    def state(self) -> str: ...
```

Characters now arrive one at a time. After each `add`, return the **length** of the current
state: what `crush` would return for everything added so far. `state()` returns that string.

```python
s = CandyStream()
[s.add(c) for c in "aaaab"]   # [1, 2, 0, 0, 1]
s.state()                     # "b"
```

`add` must be O(1) amortised: 200,000 adds must be fast.
""",
        },
    ],
    "discussion": [
        "The report says to remove *any* run. Show that the order can change the answer, and say which clarifying question you'd ask.",
        "Real Candy Crush removes every run of k or more at the same time, then lets the rest fall together. How would you implement that rule in one dimension, and how fast can it be?",
        "The report's notes suggest: push each character; when the top's count reaches k, pop it. What's wrong with that, and what's the smallest failing input?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- A list is the stack: `append`, `pop()`, and `stack[-1]` to peek (`Deque.peek`).
- Keep `[value, count]` as a small **list**, not a tuple, so `stack[-1][1] += 1` works in
  place; tuples are immutable.
- `"ab" * 3 == "ababab"`, so a run expands with `value * count`, and `"".join(...)` builds the
  string in one go (`StringBuilder`).
- Strings are immutable: `s = s[:i] + s[j:]` copies the whole string each time, which is why
  rescanning after every removal is O(n^2).
""",
    "starter": '''def crush(s: str, k: int = 3) -> str:
    pass


def crush_runs(runs: list, k: int = 3) -> list:
    pass


class CandyStream:
    def __init__(self, k: int = 3):
        pass

    def add(self, ch: str) -> int:
        pass

    def state(self) -> str:
        pass
''',
    "solution": CANDY_SOLUTION,
    "tests": [
        T(1, 'result = [crush("aaabbbacd"), crush("abbcccbba"), crush("aaaa")]', ["acd", "aa", ""],
          label="examples: cascades; a run longer than k"),
        T(1, 'result = [crush(""), crush("ab"), crush("abbbaa"), crush("xyz")]', ["", "ab", "", "xyz"],
          label="empty; nothing to remove; a removal joins a run of 3"),
        T(1, 'result = [crush("abba", 2), crush("aaabbbb", 4), crush("aabbaabba", 2)]', ["", "aaa", "a"],
          label="other values of k"),
        T(1, 'result = crush("abababbbbaaacb")', "ababcb",
          label="leftmost run first (removing all runs at once gives ababacb)"),
        T(1, _with(CANDY_NESTED, "result = crush(s)"), "xyz",
          label="180,003 characters collapsing 60,000 times", time_limit_ms=2000),
        T(2, '''result = [crush_runs([(1, 2), (2, 3), (1, 1)]), crush_runs([("a", 1), ("a", 1), ("b", 1)]),
                    crush_runs([("x", 10**9)]), crush_runs([("x", 2), ("y", 5), ("x", 1), ("z", 1)])]''',
          [[], [["a", 2], ["b", 1]], [], [["z", 1]]], label="examples"),
        T(2, 'result = [crush_runs([]), crush_runs([(7, 1), (8, 2), (7, 1)], 2), crush_runs([(5, 1), (6, 2)])]',
          [[], [], [[5, 1], [6, 2]]], label="empty; k = 2; nothing to remove"),
        T(2, _with(CANDY_ORACLE, """
            import random
            rng = random.Random(4)
            wrong = []
            for _ in range(300):
                k = rng.choice([2, 3, 4])
                runs = [(rng.choice("ab" if rng.random() < 0.5 else "abc"), rng.randint(1, 3)) for _ in range(rng.randint(0, 7))]
                expected = oracle("".join(v * c for v, c in runs), k)
                got = crush_runs(runs, k)
                if "".join(v * c for v, c in got) != expected or any(a[0] == b[0] for a, b in zip(got, got[1:])):
                    wrong.append((runs, k))
            result = wrong[:3]
        """), [], label="300 random inputs against the rule"),
        T(2, """
            import random
            rng = random.Random(11)
            runs = [(rng.choice("abc"), rng.randint(1, 4)) for _ in range(200_000)]
            result = crush_runs(runs)
        """, [["c", 2]], label="200,000 runs", time_limit_ms=2000),
        T(3, """
            s = CandyStream()
            lengths = [s.add(c) for c in "aaaab"]
            result = [lengths, s.state()]
        """, [[1, 2, 0, 0, 1], "b"], label="example"),
        T(3, """
            s = CandyStream(2)
            lengths = [s.add(c) for c in "abba"]
            t = CandyStream()
            more = [t.add(c) for c in "abbcccbba"]
            result = [lengths, s.state(), more, t.state()]
        """, [[1, 2, 1, 0], "", [1, 2, 3, 4, 5, 3, 1, 1, 2], "aa"], label="k = 2; a cascade"),
        T(3, _with(CANDY_ORACLE, """
            import random
            rng = random.Random(8)
            wrong = []
            for _ in range(200):
                k = rng.choice([2, 3, 4])
                text = "".join(rng.choice("abc"[:rng.randint(2, 3)]) for _ in range(rng.randint(1, 14)))
                stream = CandyStream(k)
                for i, ch in enumerate(text, 1):
                    expected = oracle(text[:i], k)
                    if stream.add(ch) != len(expected) or stream.state() != expected:
                        wrong.append((text, k, i))
                        break
            result = wrong[:3]
        """), [], label="every prefix of 200 random strings against the rule"),
        T(3, _with(CANDY_NESTED, """
            stream = CandyStream()
            lengths = [stream.add(ch) for ch in s]
            result = [lengths[-1], max(lengths), stream.state()]
        """), [3, 120002, "xyz"], label="180,003 adds", time_limit_ms=2500),
    ],
}

EDITORIALS["bb-candy-crush-1d"] = [
    """
**What this part adds:** repeated removal with cascades, done in one pass.

**How to spot it:** "remove adjacent things, and the neighbours that meet may be removable
next" is the stack pattern of Valid Parentheses and Remove Adjacent Duplicates: the stack
holds what's left so far, and a removal exposes the previous element to the next one. Here
the stack holds **runs**, `[char, count]`, not single characters.

**Brute force:** scan for the leftmost run of length `k` or more, cut it out, start again.
Each pass is O(n) and there can be O(n) removals: O(n^2), too slow for the 180,000-character
test.

**Idea:** read left to right. A run on top of the stack is only **complete** when a different
character arrives (or the input ends); only then do we know its full length. So:

- same character as the top: extend the top;
- different character: if the top's count is `k` or more, pop it (that's the leftmost
  removable run). The new top may now be the same character: extend it. Otherwise push a new
  run.
- at the end, pop the top if it's `k` or more.

Only the top can ever reach `k`: every run below was checked when it was covered.

**Walkthrough** `"abbcccbba"`, k = 3:

```text
a          [a1]
b, b       [a1, b2]
c, c, c    [a1, b2, c3]
b          c3 is complete and >= 3: pop; top is b2 -> b3     [a1, b3]
b          [a1, b4]
a          b4 complete: pop; top a1 -> a2                    [a2]
end        a2 < 3: keep                                      "aa"
```

**Steps:**

1. `stack = []`.
2. For each character: extend, or pop a complete long top and then extend or push.
3. Pop a long top at the end; join `char * count`.

**Complexity:** O(n) time: each character is pushed or merged once, each run popped once.
O(n) space.

**Pitfalls:**

- Popping as soon as the count **reaches** `k` (the report's own note): `"aaaa"` then leaves
  `"a"`, but the run of 4 must go whole.
- Removing all long runs at once: a different rule (see the discussion).
- Forgetting the final check: `"bbb"` must give `""`.
""",
    """
**What this part adds:** the input is already runs, with possibly huge counts.

**Idea:** the same stack, but a whole run arrives at once: add its count instead of 1. The
logic is unchanged because the stack only ever looks at whole runs anyway. Part 1 is then a
one-liner: `crush_runs([(ch, 1) for ch in s], k)`.

**Walkthrough** `[(x, 2), (y, 5), (x, 1), (z, 1)]`:

```text
(x,2)      [x2]
(y,5)      [x2, y5]
(x,1)      y5 complete: pop; top x2 -> x3      [x3]
(z,1)      x3 complete: pop; push z1           [z1]
end        [[z, 1]]
```

**Complexity:** O(r) for r runs, whatever the counts.

**Pitfalls:**

- Expanding into a string: `("x", 10**9)` is a billion characters.
- Not merging neighbouring input pairs with the same value: `[("a",1),("a",1),("a",1)]` is one
  run of 3.
""",
    """
**What this part adds:** answer after every character, in O(1).

**Idea:** keep exactly the stack from part 1 (where the top may still be growing) and a total
character count. The current answer is "the stack, minus the top if the top is already `k` or
more", because if the input ended now that top would be removed. Removing it can't make the
run below it removable: that run was already checked when it was covered. So the length is
`total - top` or `total`, both O(1).

**Walkthrough** `"aaaab"`:

```text
a -> [a1]  length 1      a -> [a2]  length 2
a -> [a3]  top >= 3: 0   a -> [a4]  top >= 3: 0
b -> a4 complete, pop; push b1     length 1, state "b"
```

**Complexity:** O(1) amortised per `add`; `state()` is O(length).

**Pitfalls:**

- Actually popping the top when it reaches `k`: a fourth `a` would then start a new run instead
  of joining the removed one, and `"aaaab"` would end as `"ab"`.
- Rebuilding the string inside `add`: O(n) per call.

**Follow-ups:** the simultaneous rule (discussion); the 2-D board (LeetCode 723), where
simultaneous removal and gravity are the defined rule and simulation is the expected answer;
undo (keep a log of stack operations).
""",
]

DISCUSSION_ANSWERS["bb-candy-crush-1d"] = [
    """
With `"abababbbbaaacb"` and `k = 3` there are two removable runs, `bbbb` and `aaa`:

```text
leftmost first:  remove bbbb -> "ababa" + "aaacb" = "ababaaaacb"
                 remove aaaa -> "ababcb"
aaa first:       remove aaa  -> "abababbbbcb"
                 remove bbbb -> "ababacb"
```

Two orders, two answers, so "remove any run" isn't a complete specification. Ask: "When
several runs can be removed, which goes first: the leftmost, or all of them at once (as in
the game)?" Then give a small example like this one, so the interviewer sees why it matters.
""",
    """
Simultaneous rule, one round: find every run of length `k` or more in the current sequence,
remove them all, then let the remaining pieces join and repeat until no run is long enough.

```python
def crush_together(s, k=3):
    while True:
        runs = []                                   # [char, count] runs of s
        for ch in s:
            if runs and runs[-1][0] == ch:
                runs[-1][1] += 1
            else:
                runs.append([ch, 1])
        kept = [r for r in runs if r[1] < k]
        if len(kept) == len(runs):
            return s
        s = "".join(ch * n for ch, n in kept)       # neighbours may join into new runs
```

Each round is O(n), and a round can remove as little as one run, so this is O(n^2) in the
worst case (the nested test input takes 60,000 rounds). To do better, keep the runs in a
doubly linked list and after each round only re-check the places where two runs just met;
each run is then removed once and each join checked once, O(n) overall.
""",
    """
It removes a run the moment its count **reaches** `k`, before knowing whether the run is
longer. The smallest failing input is `"aaaa"` with `k = 3`: the note pops the first three
`a`s and pushes the fourth as a new run, giving `"a"`; the rule removes the whole run of four,
giving `""`.

The fix is to pop only when the run is **complete**: when a different character arrives, or
at the end of the input. That's the version in the editorial. Cascades then need no extra
code: after a pop, the incoming character either merges into the new top or is pushed, and
the merged run is checked like any other when the next different character arrives.
""",
]
CANDY["editorial"] = EDITORIALS["bb-candy-crush-1d"]
CANDY["discussion_answers"] = DISCUSSION_ANSWERS["bb-candy-crush-1d"]

# ============================================================ equal character frequency
EQ_SOLUTION = '''from collections import Counter


def all_equal_frequency(s: str) -> bool:
    return len(set(Counter(s).values())) <= 1


def _one_removal_balances(count_of_counts) -> bool:
    """count_of_counts[f] = how many characters occur exactly f times."""
    if len(count_of_counts) == 1:
        (freq, chars), = count_of_counts.items()
        return freq == 1 or chars == 1           # drop any one of them, or trim the only character
    if len(count_of_counts) == 2:
        (low, low_chars), (high, high_chars) = sorted(count_of_counts.items())
        return (low == 1 and low_chars == 1) or (high == low + 1 and high_chars == 1)
    return False


def can_remove_one(s: str) -> bool:
    return _one_removal_balances(Counter(Counter(s).values()))


def longest_balanced_prefix(s: str) -> int:
    freq, count_of_counts, best = Counter(), Counter(), 0
    for length, ch in enumerate(s, 1):
        old = freq[ch]
        if old:
            count_of_counts[old] -= 1
            if not count_of_counts[old]:
                del count_of_counts[old]
        freq[ch] = old + 1
        count_of_counts[old + 1] += 1
        if _one_removal_balances(count_of_counts):
            best = length
    return best
'''

EQ_BRUTE = '''
from collections import Counter as _C


def balanced(t):
    return len(set(_C(t).values())) <= 1


def brute(t):
    return any(balanced(t[:i] + t[i + 1:]) for i in range(len(t)))
'''

EQUAL_FREQ = {
    "id": "bb-equal-frequency",
    "title": "Equal Character Frequency (Remove One)",
    "difficulty": "Medium",
    "category": CATEGORY,
    "stage": "Onsite",
    "tags": ["strings", "hash map", "counting"],
    "entry": "all_equal_frequency",
    "mode": "script",
    "target_minutes": 30,
    "timeout": 30,
    "description": """
*Reported once from Bloomberg onsite coding, last in January 2026; the interviewer pushed for
better time and space after the first answer. The report's wording of part 2 says "exactly one
position i"; its own example `"aaa" -> true` (any of three positions works) shows it means
"remove exactly one character", which is how it's stated here. Part 3 is the generalisation the
report's notes point to (LeetCode 1224).*

Strings are lowercase letters. A string is **balanced** when every character that occurs in it
occurs the same number of times. The empty string is balanced.

Strings go up to 300,000 characters.
""",
    "parts": [
        {
            "title": "All equal?",
            "description": """
```python
def all_equal_frequency(s: str) -> bool: ...
```

```python
all_equal_frequency("abc")      # True
all_equal_frequency("abcabc")   # True
all_equal_frequency("aab")      # False
all_equal_frequency("")         # True
```
""",
        },
        {
            "title": "Remove exactly one character",
            "description": """
```python
def can_remove_one(s: str) -> bool: ...
```

`s` is not empty. Return True if removing **exactly one** character (at any one position)
leaves a balanced string. Removing the only occurrence of a character is allowed: that
character simply disappears. Removing nothing is not an option.

```python
can_remove_one("aabbccc")     # True: remove one c -> aabbcc
can_remove_one("aaabbbccc")   # False: already balanced, but any removal unbalances it
can_remove_one("aaa")         # True: "aa" is balanced
can_remove_one("abc")         # True: "ab"
can_remove_one("aabc")        # True: remove an a -> "abc"
can_remove_one("aabbcd")      # False
```

The interviewer will ask for the best time and space; recounting after each possible removal
is the first answer they push back on.
""",
        },
        {
            "title": "Longest prefix",
            "description": """
```python
def longest_balanced_prefix(s: str) -> int: ...
```

`s` is not empty. Return the length of the **longest prefix** of `s` for which part 2's
answer is True. (A one-character prefix always qualifies: removing it leaves the empty
string.)

```python
longest_balanced_prefix("bbaaecce")        # 7: "bbaaecc" minus one e is bbaacc
longest_balanced_prefix("aaabbbcccddde")   # 13: remove the e
longest_balanced_prefix("aaabbbccc")       # 7: "aaabbbc" minus the c
longest_balanced_prefix("a")               # 1
```

This must be O(n) overall: one pass, with no recounting per prefix.
""",
        },
    ],
    "discussion": [
        "Derive the conditions for part 2 from the count of counts. Which case does a first attempt usually miss?",
        "What are the time and space of your part 2, and why can't it be done in less than O(n) time? What is the space in terms of the alphabet?",
        "How would part 3 change if characters could also be deleted from the end of the window, i.e. for every substring instead of every prefix?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `Counter(s)` is the frequency map in one call (`Map<Character, Integer>` plus a loop), and
  `Counter(Counter(s).values())` is the count of counts.
- A `Counter` returns 0 for a missing key without inserting it, so `freq[ch] += 1` needs no
  `getOrDefault`.
- `(freq, chars), = d.items()` unpacks a one-item dict and raises if it has another size.
- `del counter[key]` when a count drops to 0, or `len(counter)` will still count it.
""",
    "starter": '''def all_equal_frequency(s: str) -> bool:
    pass


def can_remove_one(s: str) -> bool:
    pass


def longest_balanced_prefix(s: str) -> int:
    pass
''',
    "solution": EQ_SOLUTION,
    "tests": [
        T(1, 'result = [all_equal_frequency(w) for w in ["abc", "abcabc", "aab", ""]]', [True, True, False, True],
          label="examples"),
        T(1, 'result = [all_equal_frequency(w) for w in ["a", "aabbcc", "aabbc", "zzzz"]]', [True, True, False, True],
          label="one character; equal pairs; one short"),
        T(1, 'result = [all_equal_frequency("abcdefghijklmnopqrstuvwxyz" * 20_000), all_equal_frequency("abcdefghijklmnopqrstuvwxyz" * 20_000 + "z")]',
          [True, False], label="520,000 characters", time_limit_ms=2000),
        T(2, 'result = [can_remove_one(w) for w in ["aabbccc", "aaabbbccc", "aaa", "abc", "aabc", "aabbcd"]]',
          [True, False, True, True, True, False], label="examples"),
        T(2, 'result = [can_remove_one(w) for w in ["a", "aab", "abcdd", "abbccc", "aaab", "aabbbccc"]]',
          [True, True, True, False, True, False],
          label="one letter; two cases at once; one extra; three counts; a lone extra; two too many"),
        T(2, _with(EQ_BRUTE, """
            import random
            rng = random.Random(6)
            wrong = []
            for _ in range(2000):
                t = "".join(rng.choice("abcd"[:rng.randint(1, 4)]) for _ in range(rng.randint(1, 12)))
                if can_remove_one(t) != brute(t):
                    wrong.append(t)
            result = wrong[:5]
        """), [], label="2,000 random strings against trying every removal"),
        T(2, '''
            big = "abcdefghijklmnopqrstuvwxyz" * 10_000
            result = [can_remove_one(big + "a"), can_remove_one(big + "ab"), can_remove_one(big), can_remove_one(big[:-1])]
        ''', [True, False, False, False], label="260,000 characters: one extra; two extra; balanced; one short", time_limit_ms=2000),
        T(3, 'result = [longest_balanced_prefix(w) for w in ["bbaaecce", "aaabbbcccddde", "aaabbbccc", "a"]]',
          [7, 13, 7, 1], label="examples"),
        T(3, 'result = [longest_balanced_prefix(w) for w in ["ab", "aabbcc", "abcabcabcd", "aabbccd"]]',
          [2, 5, 10, 7], label="small cases"),
        T(3, _with(EQ_BRUTE, """
            import random
            rng = random.Random(7)
            wrong = []
            for _ in range(800):
                t = "".join(rng.choice("abc"[:rng.randint(1, 3)]) for _ in range(rng.randint(1, 13)))
                want = max(n for n in range(1, len(t) + 1) if brute(t[:n]))
                if longest_balanced_prefix(t) != want:
                    wrong.append(t)
            result = wrong[:5]
        """), [], label="800 random strings against checking every prefix"),
        T(3, 'result = longest_balanced_prefix("abcdefghij" * 30_000 + "aa")', 300_001,
          label="300,002 characters", time_limit_ms=2500),
    ],
}

EDITORIALS["bb-equal-frequency"] = [
    """
**What this part adds:** the baseline: are all frequencies equal?

**How to spot it:** any "how often does each character appear" question starts with a
frequency map. The useful second step for this problem is the **count of counts**: how many
characters have each frequency. The answer here, and in every later part, depends only on
that small map, never on which characters they are.

**Brute force:** for each character, count it with `s.count(ch)` and compare: O(n * σ) for an
alphabet of σ letters. Fine, but it re-reads the string per letter.

**Idea:** count once; balanced means at most one distinct frequency (zero for the empty
string).

**Walkthrough** `"aabbc"`: frequencies `{a: 2, b: 2, c: 1}`, distinct values `{2, 1}`, two of
them: not balanced.

**Steps:**

1. `freq = Counter(s)`.
2. Return `len(set(freq.values())) <= 1`.

**Complexity:** O(n) time, O(σ) space (σ = 26 here).

**Pitfalls:**

- Comparing against `freq[s[0]]` without handling the empty string.
""",
    """
**What this part adds:** one removal is allowed, and it is **required**.

**Idea:** build the count of counts, `cc[f]` = number of characters occurring `f` times.
After removing one occurrence of a character with frequency `f`, that character moves from
`f` to `f - 1` (or disappears when `f = 1`). Work through the shapes `cc` can have:

- **One frequency `f`** (already balanced). A removal breaks it unless `f == 1` (every
  character once: removing one just drops a character, e.g. `abc`) or there's only **one
  distinct character** (`aaa` -> `aa`). This is the case a first attempt misses, and the
  reason `aaabbbccc` is False.
- **Two frequencies `low < high`.** Either a single character has frequency 1 and everyone
  else shares one frequency (remove it: `aabbc`), or a single character has `low + 1` and
  everyone else has `low` (trim it: `aabbccc`).
- **Three or more frequencies:** one removal changes one character's frequency, so at least
  two distinct ones remain: False.

**Walkthrough** `"aabbccc"`: `freq = {a: 2, b: 2, c: 3}`, `cc = {2: 2, 3: 1}`. Two frequencies,
`high = low + 1` and only one character at `high`: True.

**Complexity:** O(n) to count, then O(1) on a map of at most two entries. O(σ) space.

**Pitfalls:**

- Returning True for an already balanced string ("remove nothing"): the removal is required.
- Missing `aaa` (one distinct character): removing one of its copies keeps it balanced.
- Missing `aab` when written as two separate checks: both conditions hold, either is enough.
""",
    """
**What this part adds:** the same question for every prefix, in one pass.

**Idea:** maintain `freq` and `cc` incrementally. Adding character `ch` with old frequency
`f`: decrement `cc[f]` (delete it at 0), increment `cc[f + 1]`. Then run part 2's check on
`cc`, which is O(1) because the check returns at once when `cc` has more than two entries.
Remember the last prefix length that passed.

**Walkthrough** `"bbaaecce"`:

```text
len 1  b            cc {1:1}              one character: ok   best 1
len 2  bb           cc {2:1}              ok                  best 2
len 3  bba          cc {2:1, 1:1}         a single 1: ok      best 3
len 4  bbaa         cc {2:2}              balanced: no
len 5  bbaae        cc {2:2, 1:1}         a single 1: ok      best 5
len 6  bbaaec       cc {2:2, 1:2}         two 1s: no
len 7  bbaaecc      cc {2:3, 1:1}         a single 1: ok      best 7
len 8  bbaaecce     cc {2:4}              balanced: no        answer 7
```

**Complexity:** O(n) time, O(σ) space.

**Pitfalls:**

- `Counter(s[:n])` per prefix: O(n^2).
- Forgetting to delete zero entries from `cc`: `len(cc)` then counts frequencies nobody has.

**Follow-ups:** every substring instead of every prefix (discussion); a general alphabet
(Unicode, or integers as in LeetCode 1224), where σ is no longer a constant but the
algorithm is unchanged; returning which character to remove.
""",
]

DISCUSSION_ANSWERS["bb-equal-frequency"] = [
    """
Let `cc[f]` be how many characters occur exactly `f` times. One removal moves one character
from `f` to `f - 1`, deleting it if `f = 1`.

- **More than two keys:** after the move at least two distinct frequencies remain. False.
- **Two keys `low < high`:** the move must make them one. Either the character moved is the
  only one at `low == 1` and disappears, or it's the only one at `high == low + 1` and drops
  to `low`. Any other move leaves two frequencies.
- **One key `f`:** the string is already balanced, so the move must keep it balanced: either
  `f == 1` (the character disappears, the rest stay at 1) or only one character exists (its
  count drops, still one frequency).

The case a first attempt usually misses is the one-key case: people return True for "already
balanced" (wrong for `aaabbbccc`), or False for all of it (wrong for `aaa` and `abc`).
""",
    """
Part 2 is O(n) time: one pass to count, then O(1) on the count of counts. Space is O(σ) for
the frequency map, plus at most σ entries in the count of counts (and the check only proceeds
when it has two or fewer), so O(1) for a fixed 26-letter alphabet.

It can't be faster than O(n) because a single character can flip the answer: `aabb` is False
and `aabc` is True, and they differ only in the last letter. So any algorithm has to read all n
characters.

The naive approach the interviewer pushes back on is trying each removal and recounting:
O(n^2) by position, or O(n * σ) by trying one removal per distinct character.
""",
    """
For a window that can also lose characters from its left end you can't just keep the best
prefix: you'd recompute for each of the O(n^2) substrings. The incremental structure still
works in both directions, though: removing a character is the mirror of adding one (move it
from `f` to `f - 1` in `cc`). So any question over windows that **slide** (fixed length, or
a two-pointer scan) stays O(1) per step.

The catch is that "removing one makes it balanced" isn't monotone as a window grows or
shrinks (`aab` qualifies, `aabb` doesn't, `aabbc` does again), so a two-pointer scan for the
longest qualifying substring isn't valid. The honest answer is O(n^2) over all substrings: a
fresh incremental pass from each left end, O(1) per step. If the interviewer narrows the
question to windows of one fixed length, the window slides and it's O(n).
""",
]
EQUAL_FREQ["editorial"] = EDITORIALS["bb-equal-frequency"]
EQUAL_FREQ["discussion_answers"] = DISCUSSION_ANSWERS["bb-equal-frequency"]

# ============================================================ collatz steps
COLLATZ_SOLUTION = '''def collatz_steps(n: int) -> int:
    steps = 0
    while n != 1:
        n = n // 2 if n % 2 == 0 else 3 * n + 1
        steps += 1
    return steps


def steps_table(limit: int) -> list[int]:
    steps = [0] * (limit + 1)                    # steps[x], filled in for every x below start
    for start in range(2, limit + 1):
        n, walked = start, 0
        while n >= start:                        # walk until the value drops below start
            n = n // 2 if n % 2 == 0 else 3 * n + 1
            walked += 1
        steps[start] = walked + steps[n]
    return steps


def longest_chain(limit: int) -> int:
    steps = steps_table(limit)
    best_start = 1
    for start in range(2, limit + 1):
        if steps[start] > steps[best_start]:     # strictly more: ties keep the smaller start
            best_start = start
    return best_start


def kth_by_steps(lo: int, hi: int, k: int) -> int:
    steps = steps_table(hi)
    ranked = sorted(range(lo, hi + 1), key=lambda x: (steps[x], x))
    return ranked[k - 1]
'''

COLLATZ = {
    "id": "bb-collatz-steps",
    "title": "Collatz Sequence Steps",
    "difficulty": "Medium",
    "category": CATEGORY,
    "stage": "Phone screen",
    "tags": ["math", "hash map", "memoization"],
    "entry": "collatz_steps",
    "mode": "script",
    "target_minutes": 20,
    "timeout": 30,
    "description": """
*Listed among 2026 Bloomberg questions with no report details (no date, stage or follow-ups),
so this is the standard question: the step count, then the classic follow-up of the longest
chain up to a limit, where memoisation comes in. Part 3 is the harder, well-known version,
LeetCode 1387 (Sort Integers by the Power Value), with bigger ranges than LeetCode's.*

The **Collatz rule** maps a positive integer `n` to the next number in its sequence:

- if `n` is even, the next number is `n / 2` (always an integer);
- if `n` is odd, the next number is `3n + 1`.

Starting from `n`, apply the rule again and again until the value is 1. One **step** is one
application of the rule, so the **step count** of `n` is the number of arrows on the way from
`n` to 1. The step count of 1 is 0: it is already 1, so the rule is never applied.

```text
6 -> 3 -> 10 -> 5 -> 16 -> 8 -> 4 -> 2 -> 1
```

That is 8 arrows, so 6 takes **8 steps**. The start counts as no step, and reaching 1 ends
the sequence (the rule is not applied to 1, which would loop 1 -> 4 -> 2 -> 1).

The values in between can climb far above the start: 27 rises to 9,232 before coming down, and
starts up to 300,000 pass through values above 24 billion. That every start eventually reaches 1
is the unproven Collatz conjecture; it has been checked far beyond anything in these tests, so
your loops always end.

All inputs are Python `int`s; no input is 0, negative, or a float.
""",
    "parts": [
        {
            "title": "Steps to 1",
            "description": """
```python
def collatz_steps(n: int) -> int: ...
```

Return the step count of `n`, for `n >= 1`.

```python
collatz_steps(1)    # 0     already at 1
collatz_steps(2)    # 1     2 -> 1
collatz_steps(6)    # 8     6 -> 3 -> 10 -> 5 -> 16 -> 8 -> 4 -> 2 -> 1
collatz_steps(27)   # 111   it climbs to 9,232 on the way
```

`n` can be much larger than 64 bits: the tests include `2**100` and `2**64 + 1`, and the values
in their sequences are larger still. One test also calls the function once for every `n` from
1 to 30,000 and adds up the results.
""",
        },
        {
            "title": "Longest chain up to a limit",
            "description": """
```python
def longest_chain(limit: int) -> int: ...
```

Consider every start from 1 to `limit`, **both included**. Return the start with the largest
step count. If several starts share the largest step count, return the **smallest** of them.
`1 <= limit <= 300,000`.

```python
longest_chain(1)      # 1     the only start; 0 steps
longest_chain(10)     # 9     19 steps; no start from 1 to 10 takes more
longest_chain(19)     # 18    18 and 19 both take 20 steps, the most up to 19; 18 is smaller
longest_chain(1000)   # 871   178 steps
```

The largest test is `longest_chain(300_000)`, with a 1.5-second limit. Computing every start's
sequence from scratch (part 1 called 300,000 times) takes about 2.5 seconds in plain CPython
and longer in the browser, so reuse work between starts.
""",
        },
        {
            "title": "Rank a range by steps",
            "description": """
```python
def kth_by_steps(lo: int, hi: int, k: int) -> int: ...
```

Take every integer from `lo` to `hi`, **both included**, and sort them by step count, smallest
first. Two integers with the same step count go in increasing order. Return the integer at
position `k` of that order, counting from 1.

`1 <= lo <= hi <= 300,000` and `1 <= k <= hi - lo + 1`, so the answer always exists.

```python
kth_by_steps(12, 15, 2)   # 13
# step counts: 12 -> 9, 13 -> 9, 14 -> 17, 15 -> 17
# sorted: 12 (9), 13 (9), 14 (17), 15 (17); position 2 is 13 (tied with 12, which is smaller)

kth_by_steps(7, 11, 4)    # 7
# sorted: 8 (3), 10 (6), 11 (14), 7 (16), 9 (19); position 4 is 7

kth_by_steps(5, 5, 1)     # 5    a range of one number
```

The largest tests rank the full range 1 to 300,000 (4-second limit) and the 200,001 numbers from
100,000 to 300,000 (2-second limit).
""",
        },
    ],
    "discussion": [
        "What's the time complexity of part 1? What can you say, and what can't you?",
        "Your part 2 caches results for starts up to the limit. Why not cache every value the sequences pass through, and what would that cost?",
        "How would you split part 2 across many machines for a limit of 10^10?",
        "Part 3 now gets 10,000 queries with different ranges, all with `hi <= 300,000`. What do you change?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- Python ints never overflow: `3 * n + 1` is exact even at 2^100, where Java's `long` wraps
  silently past 2^63.
- Use `//` for integer division: `n / 2` gives a float, which loses precision above 2^53.
- `[0] * (limit + 1)` is the `int[]` cache; it's faster than a dict when the keys are dense.
- `functools.cache` memoises a function in one line, but a recursive version on a long chain
  can hit the recursion limit: the loop is safer.
""",
    "starter": '''def collatz_steps(n: int) -> int:
    pass


def longest_chain(limit: int) -> int:
    pass


def kth_by_steps(lo: int, hi: int, k: int) -> int:
    pass
''',
    "solution": COLLATZ_SOLUTION,
    "tests": [
        T(1, 'result = [collatz_steps(n) for n in (1, 6, 27)]', [0, 8, 111], label="examples"),
        T(1, 'result = [collatz_steps(n) for n in (2, 3, 7, 97, 871)]', [1, 7, 16, 118, 178], label="small starts"),
        T(1, 'result = [collatz_steps(2 ** 100), collatz_steps(2 ** 64 + 1), collatz_steps(63_728_127)]',
          [100, 483, 949], label="big numbers: 2^100, past 64 bits, a 949-step chain"),
        T(1, 'result = sum(collatz_steps(n) for n in range(1, 30_001))', 2864311, label="every start up to 30,000"),
        T(2, 'result = [longest_chain(n) for n in (1, 2, 3, 10)]', [1, 2, 3, 9], label="tiny limits"),
        T(2, 'result = [longest_chain(19), longest_chain(55)]', [18, 54], label="ties keep the smaller start"),
        T(2, 'result = [longest_chain(100), longest_chain(1000), longest_chain(10_000)]', [97, 871, 6171],
          label="100, 1,000 and 10,000"),
        T(2, 'result = longest_chain(300_000)', 230631, label="300,000", time_limit_ms=1500),
        T(3, 'result = [kth_by_steps(12, 15, 2), kth_by_steps(7, 11, 4), kth_by_steps(5, 5, 1)]', [13, 7, 5],
          label="examples (LeetCode 1387)"),
        T(3, 'result = [kth_by_steps(12, 15, k) for k in (1, 2, 3, 4)] + [kth_by_steps(1, 1, 1), kth_by_steps(10, 20, 5)]',
          [12, 13, 14, 15, 1, 13], label="ties go to the smaller integer; a range of one"),
        T(3, 'result = [kth_by_steps(1, 300_000, 1), kth_by_steps(1, 300_000, 300_000), kth_by_steps(250_000, 300_000, 1)]',
          [1, 230631, 262144], label="300,000 numbers: fewest steps, most steps, a power of two",
          time_limit_ms=4000),
        T(3, 'result = kth_by_steps(100_000, 300_000, 123_456)', 166631, label="200,001 numbers, a middle rank",
          time_limit_ms=2000),
    ],
}

EDITORIALS["bb-collatz-steps"] = [
    """
**What this part adds:** the rule, carefully.

**How to spot it:** "repeat a rule until a condition" is a plain loop; the only traps are
integer details. Watch for floats from `/`, and the off-by-one in what counts as a step.

**Brute force:** this is the brute force, and it's the answer: there's no shortcut for one
start.

**Idea:** loop while `n != 1`, apply the rule, count.

**Walkthrough** `6`:

```text
6 even -> 3 (1)   3 odd -> 10 (2)   10 -> 5 (3)   5 -> 16 (4)
16 -> 8 (5)   8 -> 4 (6)   4 -> 2 (7)   2 -> 1 (8)      8 steps
```

**Steps:**

1. `steps = 0`.
2. While `n != 1`: `n = n // 2 if n % 2 == 0 else 3 * n + 1`; `steps += 1`.
3. Return `steps`.

**Complexity:** O(steps) arithmetic operations; nobody can bound the steps in terms of `n`
(that's the open conjecture), but in practice they're small: under 1,000 for every start below
10^9.

**Pitfalls:**

- `n / 2`: a float, which is wrong above 2^53 and slow for big ints.
- Counting the values instead of the steps: 1 has 0 steps.
- Recursion: fine for 949 steps, but there's no reason to use it.
""",
    """
**What this part adds:** many starts at once, which is where caching pays.

**Idea:** sequences from different starts merge quickly: 27's sequence passes 82, 41, 124, 62,
31... and many smaller starts pass the same values. Go through the starts in increasing order
and store `steps[start]`. For a new start, follow the rule only **until the value drops below
`start`**; that value's steps are already stored. Add the two.

Every sequence from a start of 2 or more does drop below its start eventually (it reaches 1),
so the inner loop ends; and an even start drops after one step.

**Walkthrough** `limit = 10`:

```text
start 2: 2 -> 1                1 + steps[1] = 1
start 3: 3 -> 10 -> 5 -> 16 -> 8 -> 4 -> 2      6 + steps[2] = 7
start 4: 4 -> 2                1 + steps[2] = 2
...
start 9: 9 -> 28 -> 14 -> 7    3 + steps[7] = 3 + 16 = 19   (the best so far: 9)
start 10: 10 -> 5              1 + steps[5] = 6
```

**Complexity:** in practice a few steps per start on average, so close to O(limit); a list of
`limit + 1` ints. Calling part 1 for every start is about 25 times slower at 300,000.

**Pitfalls:**

- Keeping the best with `>=`: a tie must keep the smaller start.
- A dict keyed by every value seen: correct, but it grows with the values passed through,
  which go far above the limit (discussion).
""",
    """
**What this part adds:** rank a whole range by steps (LeetCode 1387), which needs every step
count in the range, then a selection.

**Idea:** two independent halves.

1. **Step counts for the range.** Part 2's table already does it: build `steps[x]` for every
   `x` up to `hi` (the walk-until-below-start trick needs all smaller starts, so start from 2,
   not from `lo`). For a range far from 1 with few numbers, a dict memo filled by walking each
   number until it hits a known value works too.
2. **Pick the k-th.** Sort the range by the key `(steps[x], x)`: the tuple gives the tie rule
   for free. Sorting is O(n log n); `heapq.nsmallest(k, ...)` is O(n log k), which helps when
   `k` is small; quickselect is O(n) on average if you're asked for better.

**Walkthrough** `kth_by_steps(7, 11, 4)`:

```text
steps:  7 -> 16   8 -> 3   9 -> 19   10 -> 6   11 -> 14
keys:   (16,7) (3,8) (19,9) (6,10) (14,11)
sorted: 8, 10, 11, 7, 9        4th -> 7
```

**Complexity:** O(hi) to build the table (in practice) plus O(n log n) for n = hi - lo + 1
numbers. O(hi) space.

**Pitfalls:**

- Calling part 1 for every number: correct, but about 7 times slower on 200,000 numbers.
- Sorting by steps alone and hoping the sort is stable: it is stable in Python, so sorting
  `range(lo, hi + 1)` by steps alone happens to work, but say why; the tuple key states the
  rule.
- Off by one in `k` (1-based) or in `hi` (inclusive).

**Follow-ups:** many queries (discussion); caching every value seen (discussion); returning the
sequence itself; distributing the search (discussion).
""",
]

DISCUSSION_ANSWERS["bb-collatz-steps"] = [
    """
Part 1 is O(s) for `s` steps, and each step is O(1) for machine-size numbers (O(log n) bit
operations for big ints). What you **can't** say is a bound on `s` in terms of `n`: that every
start reaches 1 at all is the Collatz conjecture, which is unproven. It has been verified by
computer for every start up to about 2^68, and the step counts observed are small and grow
roughly like `log n` (under 1,000 for every start below 10^9).

In an interview, say exactly that: "linear in the number of steps; no proven bound, but
empirically it grows like log n". Claiming O(log n) as a fact is the mistake to avoid.
""",
    """
Values passed through go far above the limit: starts up to 300,000 climb past 2 * 10^10. A list
can't cover that range, so you'd need a dict, which then holds every value any sequence
touched, many more entries than starts, on the order of 100 bytes each in Python.

The benefit is small: with the "stop when you drop below the start" rule, the walk for each
start is already short, because it quickly reaches a smaller start whose answer is known.
Caching the high values would save part of that short walk at a large cost in memory. A
middle ground is to also cache the values below the limit that the walk passes through on the
way down (they're in the list's range anyway), which helps a little and costs nothing extra
in space.
""",
    """
The starts are independent apart from the cache, so split the range: machine `i` takes starts
`[i * L / m, (i + 1) * L / m)`, computes the best start and its step count in its range, and
sends back `(steps, start)`. The coordinator takes the maximum, breaking ties by the smaller
start.

Each machine needs answers for values below its range, which another machine owns. Options:
give each machine its own cache built from 1 upwards for the low values (cheap: the low
values are few and fast), or let it walk without the global cache until the value drops below
a shared precomputed table, for example all starts below 10^8 broadcast to every machine.
Work per start is uneven, so hand out many small chunks from a queue rather than one big
range per machine.
""",
]
DISCUSSION_ANSWERS["bb-collatz-steps"].append("""
Build the step table **once**, up to the largest `hi` (300,000), and keep it: every query then
reads its step counts in O(1), and only the selection is per query.

For the selection: if queries are many and ranges are wide, precompute more. Sort all of
`1..300,000` once by `(steps, x)`; a query then needs the k-th element among those with value
in `[lo, hi]`. Put another way: in the array `key[x] = rank of (steps[x], x)`, find the k-th
smallest value in the index range `[lo, hi]`, the classic "k-th smallest in a subarray"
query, which a persistent segment tree or a wavelet tree answers in O(log n) after O(n log n)
preprocessing. Before reaching for those, ask how many
queries and how wide: 10,000 queries of 1,000 numbers each is just 10 million key lookups and
small sorts, fine with the shared table alone.
""")
COLLATZ["editorial"] = EDITORIALS["bb-collatz-steps"]
COLLATZ["discussion_answers"] = DISCUSSION_ANSWERS["bb-collatz-steps"]

# ============================================================ pascal's triangle
PASCAL_SOLUTION = """MOD = 1_000_000_007


def generate(num_rows: int) -> list[list[int]]:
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


class PascalTable:
    def __init__(self, max_n: int):
        fact = [1] * (max_n + 1)
        for i in range(1, max_n + 1):
            fact[i] = fact[i - 1] * i % MOD
        inv_fact = [1] * (max_n + 1)
        inv_fact[max_n] = pow(fact[max_n], MOD - 2, MOD)     # Fermat: MOD is prime
        for i in range(max_n, 0, -1):
            inv_fact[i - 1] = inv_fact[i] * i % MOD          # 1/(i-1)! = i/i!
        self.fact, self.inv_fact = fact, inv_fact

    def entry(self, n: int, k: int) -> int:
        if k < 0 or k > n:
            return 0
        return self.fact[n] * self.inv_fact[k] % MOD * self.inv_fact[n - k] % MOD
"""

PASCAL = {
    "id": "bb-pascal-triangle",
    "title": "Pascal's Triangle",
    "difficulty": "Medium",
    "category": CATEGORY,
    "stage": "Phone screen",
    "tags": ["math", "dynamic programming", "arrays"],
    "entry": "generate",
    "mode": "script",
    "target_minutes": 25,
    "timeout": 30,
    "description": """
*Listed among 2026 Bloomberg questions by title only (no date, stage or follow-ups), so this is
the standard question and its usual follow-ups: all rows (LeetCode 118), one row in O(k) space
(LeetCode 119), then single entries at scale.*

In **Pascal's triangle**, row 0 is `[1]`, and each later row starts and ends with 1, with every
other entry the sum of the two entries above it:

```text
row 0          1
row 1         1 1
row 2        1 2 1
row 3       1 3 3 1
row 4      1 4 6 4 1
```

Entry `k` of row `n` (both counted from 0) is the binomial coefficient C(n, k), the number of
ways to choose `k` things out of `n`.
""",
    "parts": [
        {
            "title": "The first rows",
            "description": """
```python
def generate(num_rows: int) -> list[list[int]]: ...
```

Return the first `num_rows` rows, row 0 first, each as a list of ints. `0 <= num_rows <= 300`;
for 0, return an empty list.

```python
generate(5)   # [[1], [1, 1], [1, 2, 1], [1, 3, 3, 1], [1, 4, 6, 4, 1]]
generate(1)   # [[1]]
generate(0)   # []
```
""",
        },
        {
            "title": "One row in O(k) space",
            "description": """
```python
def get_row(row_index: int) -> list[int]: ...
```

Return row `row_index` (counted from 0, `0 <= row_index <= 600`) only, using **O(row_index) extra memory**: don't keep the rows above it.
The tests measure peak memory while building row 600 (the whole triangle up to there takes
over 10 MB; one row takes well under 1 MB).

```python
get_row(3)   # [1, 3, 3, 1]
get_row(0)   # [1]
```
""",
        },
        {
            "title": "Single entries, many times",
            "description": """
```python
class PascalTable:
    def __init__(self, max_n: int): ...
    def entry(self, n: int, k: int) -> int: ...
```

The interviewer now wants single entries of rows up to `max_n = 200,000`, for 100,000 queries.
The numbers have tens of thousands of digits, so return them **modulo 1,000,000,007** (a
prime). `entry(n, k)` returns C(n, k) mod 1,000,000,007 for `0 <= n <= max_n`, and 0 when `k` is
outside `0..n`.

```python
t = PascalTable(10)
t.entry(4, 2)    # 6
t.entry(10, 11)  # 0
```

Building rows is far too slow here, and so is `math.comb` per query (it computes the huge exact
number first): each query must be O(1) after an O(max_n) set-up.
""",
        },
    ],
    "discussion": [
        "In Java, which rows still fit in an `int`, and in a `long`? Where does the shortcut C(n, k) = C(n, k - 1) * (n - k + 1) / k overflow first?",
        "Part 2 updates the row from right to left. What goes wrong left to right, and is there another O(k) approach?",
        "Part 3 inverts factorials with Fermat's little theorem. When does that stop working, and what would you do instead?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- Python ints are arbitrary precision, so rows never overflow (Java's `int` does past row 33).
- `[1] * (i + 1)` makes a row of ones; build each row fresh (`[[1] * n] * m` would share one
  list m times).
- `range(i - 1, 0, -1)` counts down from `i - 1` to 1.
- `pow(a, b, m)` is modular exponentiation in one call (`BigInteger.modPow`).
- `math.comb(n, k)` exists; say you know it, then implement what the interviewer asks for.
""",
    "starter": """def generate(num_rows: int) -> list[list[int]]:
    pass


def get_row(row_index: int) -> list[int]:
    pass


class PascalTable:
    def __init__(self, max_n: int):
        pass

    def entry(self, n: int, k: int) -> int:
        pass
""",
    "solution": PASCAL_SOLUTION,
    "tests": [
        T(1, "result = [generate(5), generate(1), generate(0)]",
          [[[1], [1, 1], [1, 2, 1], [1, 3, 3, 1], [1, 4, 6, 4, 1]], [[1]], []], label="examples"),
        T(1, """
            import math
            rows = generate(300)
            result = [len(rows), all(row == [math.comb(i, j) for j in range(i + 1)] for i, row in enumerate(rows))]
        """, [300, True], label="300 rows against C(n, k)", time_limit_ms=3000),
        T(2, "result = [get_row(3), get_row(0), get_row(1), get_row(4)]", [[1, 3, 3, 1], [1], [1, 1], [1, 4, 6, 4, 1]],
          label="examples"),
        T(2, """
            import math
            result = [get_row(33)[16], get_row(34)[17], get_row(67)[33]]
        """, [1166803110, 2333606220, 14226520737620288370], label="past a 32-bit and a 64-bit int"),
        T(2, """
            import math
            import tracemalloc
            tracemalloc.start()
            row = get_row(600)
            _, peak = tracemalloc.get_traced_memory()
            tracemalloc.stop()
            result = [row == [math.comb(600, j) for j in range(601)], peak < 2_000_000]
        """, [True, True], label="row 600 with under 2 MB peak memory", time_limit_ms=5000),
        T(3, """
            t = PascalTable(10)
            result = [t.entry(4, 2), t.entry(10, 11), t.entry(10, -1), t.entry(0, 0), t.entry(10, 10)]
        """, [6, 0, 0, 1, 1], label="examples; outside the row; the edges"),
        T(3, """
            import math
            t = PascalTable(300)
            result = all(t.entry(n, k) == math.comb(n, k) % 1_000_000_007 for n in range(301) for k in range(n + 1))
        """, True, label="every entry of rows 0 to 300 against C(n, k)"),
        T(3, """
            import random
            t = PascalTable(200_000)
            rng = random.Random(5)
            total = 0
            for _ in range(100_000):
                n = rng.randint(0, 200_000)
                total += t.entry(n, rng.randint(-2, n + 2))
            result = [total % 1_000_000_007, t.entry(200_000, 100_000)]
        """, [216621555, 879467333], label="max_n 200,000 and 100,000 queries", time_limit_ms=3000),
    ],
}

EDITORIALS["bb-pascal-triangle"] = [
    """
**What this part adds:** build the triangle row by row.

**How to spot it:** each row depends only on the row above it: that's bottom-up dynamic
programming with the simplest possible recurrence, `row[j] = prev[j - 1] + prev[j]`, and 1 at
both ends.

**Brute force:** compute every entry from the formula C(n, k) = n! / (k! (n - k)!). Correct
(Python's integers are exact), but it recomputes huge factorials for every entry; the
recurrence reuses the row above and only adds.

**Walkthrough** row 4 from row 3 `[1, 3, 3, 1]`:

```text
start   [1, 1, 1, 1, 1]
j = 1   1 + 3 = 4
j = 2   3 + 3 = 6
j = 3   3 + 1 = 4        -> [1, 4, 6, 4, 1]
```

**Steps:**

1. `rows = []`.
2. For `i` in `0..num_rows - 1`: `row = [1] * (i + 1)`; for `j` in `1..i - 1`, `row[j] =
   rows[-1][j - 1] + rows[-1][j]`; append.
3. Return `rows`.

**Complexity:** O(n^2) additions for n rows, which is also the size of the output.

**Pitfalls:**

- `num_rows = 0`: return `[]`, not `[[1]]`.
- Row 1 has no middle: the inner loop must not run (`range(1, 1)` is empty, so it doesn't).
""",
    """
**What this part adds:** one row, without keeping the triangle.

**Idea:** keep a single list and turn row `i - 1` into row `i` **in place**, updating from
**right to left**: `row[j] += row[j - 1]` for `j` from `i - 1` down to 1. Going right to left,
`row[j - 1]` still holds the old row's value when `row[j]` needs it. (Left to right, it would
already have been overwritten.)

**Walkthrough** row 3 to row 4 in `[1, 3, 3, 1, 1]`:

```text
j = 3   row[3] = 1 + 3 = 4    [1, 3, 3, 4, 1]
j = 2   row[2] = 3 + 3 = 6    [1, 3, 6, 4, 1]
j = 1   row[1] = 3 + 1 = 4    [1, 4, 6, 4, 1]
```

**Complexity:** O(k^2) time, O(k) space for row `k`.

**Pitfalls:**

- Updating left to right (discussion).
- Keeping every row "just for now": that's the O(k^2) memory the test catches.
""",
    """
**What this part adds:** O(1) per entry for big rows, with modular arithmetic.

**Idea:** C(n, k) = n! / (k! (n - k)!). Modulo a prime `p` you can't divide directly, but you
can multiply by an **inverse**: by Fermat's little theorem, `a^(p - 2)` is the inverse of `a`
mod `p` whenever `p` doesn't divide `a`. So precompute:

1. `fact[i] = i! mod p` for `i` up to `max_n`;
2. `inv_fact[max_n] = pow(fact[max_n], p - 2, p)`, then walk down with
   `inv_fact[i - 1] = inv_fact[i] * i`, since 1/(i - 1)! = i / i!. That's one `pow` call instead
   of one per entry.

Then `entry(n, k) = fact[n] * inv_fact[k] * inv_fact[n - k] mod p`, reducing after each
multiplication.

**Walkthrough** C(4, 2) with `p = 7` (small, to follow by hand):

```text
fact      1  1  2  6  24 % 7 = 3
4! = 3,  2! = 2;  inverse of 2 mod 7 is 4 (2 * 4 = 8 = 1 mod 7)
C(4, 2) = 3 * 4 * 4 = 48 = 6 mod 7         (and C(4, 2) = 6)
```

**Complexity:** O(max_n) set-up plus one O(log p) `pow`; O(1) per query; O(max_n) space.

**Pitfalls:**

- `math.comb(n, k) % p` per query: correct, but it builds a number with tens of thousands of
  digits each time; the timed test takes minutes that way.
- Forgetting `% p` between multiplications: correct in Python (big ints), but much slower, and
  in Java it overflows.
- `k` outside `0..n` must give 0, not an index error.

**Follow-ups:** `n` at least `p`, or a modulus that isn't prime (discussion); counting the odd
entries of a row (Lucas's theorem with `p = 2`: 2 to the power of the number of 1 bits in `n`);
the sum of a row (2^n).
""",
]

DISCUSSION_ANSWERS["bb-pascal-triangle"] = [
    """
A 32-bit `int` (max 2,147,483,647) holds every entry up to **row 33**: the largest entry there
is C(33, 16) = 1,166,803,110, while row 34 reaches C(34, 17) = 2,333,606,220. That's why
LeetCode 119 caps `rowIndex` at 33. A 64-bit `long` holds every entry up to **row 66**
(C(66, 33) is about 7.2 * 10^18); row 67 reaches about 1.4 * 10^19.

The multiplicative shortcut overflows earlier, because its intermediate product
`C(n, k - 1) * (n - k + 1)` is bigger than the result: with `long` it first overflows in
**row 62**, although every entry of row 62 fits. Fixes: the addition recurrence (its values
never exceed the answer), `BigInteger`, or working modulo a prime as in part 3. In Python none
of this arises, but naming it shows you know where the Java version breaks.
""",
    """
Left to right, `row[j] += row[j - 1]` reads `row[j - 1]` **after** it has already been
updated to the new row's value, so each entry adds the wrong number. From `[1, 3, 3, 1, 1]`,
left to right gives `[1, 4, 7, 8, 1]` instead of `[1, 4, 6, 4, 1]`. Right to left reads only
values not yet updated. (Same idea as the 0/1 knapsack's one-row table, which also runs its
inner loop backwards.)

Another O(k) approach builds the row directly from the multiplicative formula:
`row[j] = row[j - 1] * (k - j + 1) // j`. It's O(k) time instead of O(k^2), and exact in Python
because the product is always divisible by `j`; in Java its intermediate product overflows
sooner (previous question).
""",
    """
Fermat's inverse needs the modulus `p` to be **prime** and the number being inverted not to be
a multiple of `p`. Factorials up to `n` contain the factor `p` once `n >= p`, so the method
breaks when `n >= p`; with `p = 1,000,000,007` and `n <= 200,000` that can't happen.

- **`n >= p`, `p` prime:** use **Lucas's theorem**: write `n` and `k` in base `p` and multiply
  the C(n_i, k_i) of their digits, each computed with the table.
- **Modulus not prime:** inverses exist only for numbers coprime to it (found with the extended
  Euclidean algorithm), so factorials don't work directly. For small `n`, the addition
  recurrence mod `m` needs no division at all (O(n^2) time). For big `n`, factor the modulus
  into prime powers, solve for each, and combine with the Chinese remainder theorem.
""",
]
PASCAL["editorial"] = EDITORIALS["bb-pascal-triangle"]
PASCAL["discussion_answers"] = DISCUSSION_ANSWERS["bb-pascal-triangle"]

PROBLEMS = [ROUND_ROBIN, GAS, CANDY, EQUAL_FREQ, COLLATZ, PASCAL]
