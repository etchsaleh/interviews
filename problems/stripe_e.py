"""Stripe questions reported in 2026: phone screens and onsite coding rounds.

Same live format as stripe_d.py: parts revealed one at a time, plain functions, your own
examples. Where a report leaves a rule open, the statement fixes it and says so. When a later
part changes what an earlier function returns, it gets a new function, so the earlier tests
keep passing (as the interviewer would expect: the old use case must still work).
"""
import textwrap

from problems.multipart import T

CATEGORY = "Stripe"
EDITORIALS = {}
DISCUSSION_ANSWERS = {}

BITFONT_SOLUTION = '''PIXELS = {"0": ".", "1": "#"}


def render_character(grid: list[str]) -> list[str]:
    rows = []
    for row in grid:
        if any(cell not in PIXELS for cell in row):
            raise ValueError(f"invalid pixel in row {row!r}")
        rows.append("".join(PIXELS[cell] for cell in row))
    return rows


def _glyphs(text: str, font: dict) -> list[list[str]]:
    chars = font["chars"]
    missing = [c for c in text if c not in chars]
    if missing:
        raise ValueError(f"no glyph for {missing[0]!r}")
    return [chars[c] for c in text]


def _side_by_side(glyphs: list[list[str]]) -> list[str]:
    if not glyphs:
        return []
    height = len(glyphs[0])
    return ["".join(glyph[r] for glyph in glyphs) for r in range(height)]


def render_word(text: str, font: dict) -> list[str]:
    return render_character(_side_by_side(_glyphs(text, font)))


def char_to_length(c: str) -> int:
    if "0" <= c <= "9":
        return ord(c) - ord("0")
    if "a" <= c <= "z":
        return ord(c) - ord("a") + 10
    raise ValueError(f"invalid run length {c!r}")


def decode_rle(encoded_rows: list[str]) -> list[str]:
    rows = []
    for encoded in encoded_rows:
        pixel, parts = "0", []
        for c in encoded:
            parts.append(pixel * char_to_length(c))
            pixel = "1" if pixel == "0" else "0"      # flip even after a run of 0
        rows.append("".join(parts))
    return rows


def render_word_rle(text: str, font: dict) -> list[str]:
    return render_character(_side_by_side([decode_rle(g) for g in _glyphs(text, font)]))
'''
SLOTS_SOLUTION = '''from datetime import datetime, timedelta

FMT = "%Y-%m-%d %H:%M"
SLOT = timedelta(minutes=30)


def _minutes(text: str) -> int:
    hours, minutes = text.split(":")
    return int(hours) * 60 + int(minutes)


def generate_time_slots(start_date: str, end_date: str, working_hours: list[dict]) -> list[tuple[str, str]]:
    by_day = {}
    for row in working_hours:
        day, start, end = row["day_of_week"], _minutes(row["start_time"]), _minutes(row["end_time"])
        if not (isinstance(day, int) and 0 <= day <= 6):
            raise ValueError(f"day_of_week must be 0..6, got {day!r}")
        if start >= end:
            raise ValueError(f"start_time must be before end_time: {row}")
        by_day.setdefault(day, []).append((start, end))
    merged = {}
    for day, intervals in by_day.items():
        out = []
        for start, end in sorted(intervals):
            if out and start <= out[-1][1]:           # overlapping or touching: one interval
                out[-1][1] = max(out[-1][1], end)
            else:
                out.append([start, end])
        merged[day] = out

    lo, hi = datetime.strptime(start_date, FMT), datetime.strptime(end_date, FMT)
    slots = []
    if lo >= hi:
        return slots
    day = lo.replace(hour=0, minute=0)
    while day <= hi:
        for start, end in merged.get(day.weekday(), []):
            work_start, work_end = day + timedelta(minutes=start), day + timedelta(minutes=end)
            cursor = work_start
            if lo > work_start:                        # jump to the first boundary at or after lo
                steps = -(-(lo - work_start) // SLOT)
                cursor = work_start + steps * SLOT
            limit = min(work_end, hi)
            while cursor + SLOT <= limit:
                slots.append((cursor.strftime(FMT), (cursor + SLOT).strftime(FMT)))
                cursor += SLOT
        day += timedelta(days=1)
    return slots
'''
FACTORY_SOLUTION = '''def find_minimum_cost(stages: list[list[list[int]]]) -> int:
    if not stages:
        return 0
    best = {}                                         # position -> cheapest total ending there
    for cost, pos in stages[0]:
        best[pos] = min(best.get(pos, cost), cost)
    for stage in stages[1:]:
        nxt = {}
        for cost, pos in stage:
            total = cost + min(prev + abs(p - pos) for p, prev in best.items())
            nxt[pos] = min(nxt.get(pos, total), total)
        best = nxt
    return min(best.values())


def find_minimum_cost_skip_one(stages: list[list[list[int]]]) -> int:
    n = len(stages)
    if n <= 1:
        return 0

    def forward(order):
        """table[i] = {position: cheapest total over order[0..i] ending at that factory}"""
        tables, best = [], {}
        for i, stage in enumerate(order):
            nxt = {}
            for cost, pos in stage:
                total = cost if i == 0 else cost + min(v + abs(p - pos) for p, v in best.items())
                nxt[pos] = min(nxt.get(pos, total), total)
            best = nxt
            tables.append(best)
        return tables

    pre = forward(stages)                             # pre[i]: stages 0..i, ending at stage i
    suf = forward(stages[::-1])[::-1]                 # suf[i]: stages i..n-1, starting at stage i
    answers = [min(suf[1].values()), min(pre[n - 2].values())]   # skip the first or the last
    for s in range(1, n - 1):
        left, right = pre[s - 1], suf[s + 1]
        answers.append(min(lv + rv + abs(lp - rp) for lp, lv in left.items() for rp, rv in right.items()))
    return min(answers)
'''
URL_SOLUTION = '''def compress_word(w: str) -> str:
    return f"{w[0]}{len(w) - 2}{w[-1]}"


def compress(s: str) -> str:
    return "/".join(".".join(compress_word(m) for m in major.split(".")) for major in s.split("/"))


def compress_bounded(s: str, m: int) -> str:
    out = []
    for major in s.split("/"):
        minors = major.split(".")
        if len(minors) <= m:
            out.append(".".join(compress_word(w) for w in minors))
        else:
            head = [compress_word(w) for w in minors[:m - 1]]
            out.append(".".join(head + [compress_word("".join(minors[m - 1:]))]))
    return "/".join(out)
'''
CURRENCY_SOLUTION = '''class CurrencyConverter:
    def __init__(self, rates: str):
        self.rates = {}                               # from -> {to: rate}, as listed
        for entry in filter(None, (e.strip() for e in rates.split(","))):
            source, target, rate = entry.split(":")
            self.rates.setdefault(source, {})[target] = float(rate)   # a later duplicate wins
        self.currencies = set(self.rates)
        for targets in self.rates.values():
            self.currencies.update(targets)

    def get_rate(self, source: str, target: str) -> float | None:
        if source == target:
            return 1.0
        if target in self.rates.get(source, {}):
            return self.rates[source][target]
        if source in self.rates.get(target, {}):
            return 1.0 / self.rates[target][source]
        return None

    def get_rate_one_hop(self, source: str, target: str) -> float | None:
        direct = self.get_rate(source, target)
        if direct is not None:
            return direct
        best = None
        for middle in self.currencies - {source, target}:
            first, second = self.get_rate(source, middle), self.get_rate(middle, target)
            if first is not None and second is not None and (best is None or first * second > best):
                best = first * second
        return best

    def get_best_rate(self, source: str, target: str) -> float | None:
        if source == target:
            return 1.0
        best = None

        def dfs(current, rate, visited):
            nonlocal best
            if current == target:
                if best is None or rate > best:
                    best = rate
                return
            for nxt in self.currencies:
                if nxt not in visited:
                    edge = self.get_rate(current, nxt)
                    if edge is not None:
                        visited.add(nxt)
                        dfs(nxt, rate * edge, visited)
                        visited.remove(nxt)

        if source in self.currencies:
            dfs(source, 1.0, {source})
        return best
'''
WORKERS_SOLUTION = '''def assign_tasks(workers: list[str], tasks: list[dict]) -> list[dict]:
    load = {w: 0 for w in workers}
    out = []
    for task in tasks:
        if not workers:
            break
        best = min(workers, key=lambda w: load[w])    # min keeps the first of equal loads
        out.append({"taskId": task["id"], "worker": best})
        load[best] += task["duration"]
    return out


def assign_skilled_tasks(workers: list[dict], tasks: list[dict], offline_events: list[dict] | None = None) -> list[dict]:
    order = {w["name"]: i for i, w in enumerate(workers)}
    load = {name: 0 for name in order}
    history = {name: set() for name in order}
    online = set(order)
    leaving = {}
    for event in offline_events or []:
        leaving.setdefault(event["afterTaskIndex"], []).append(event["worker"])
    out = []
    for index, task in enumerate(tasks):
        needed = set(task["requiredSpecialties"])
        eligible = [w["name"] for w in workers if w["specialty"] in needed and w["name"] in online]
        if eligible:
            account = task.get("accountId")
            familiar = [n for n in eligible if account is not None and account in history[n]]
            pool = familiar or eligible
            best = min(pool, key=lambda n: (load[n], order[n]))
            out.append({"taskId": task["id"], "worker": best})
            load[best] += task["duration"]
            if account is not None:
                history[best].add(account)
        for name in leaving.get(index, []):            # applies even if this task was skipped
            online.discard(name)
    return out
'''
PAYOUTS_SOLUTION = '''def _dollars(cents: int) -> str:
    return f"{cents // 100}.{cents % 100:02d}"


def schedule_payouts(transactions: list[dict], payout_interval: int) -> list[dict]:
    groups = {}
    for t in transactions:
        day = (t["day"] // payout_interval + 1) * payout_interval   # next payout strictly after
        groups.setdefault(day, []).append(t)
    return [{"day": day, "amount": _dollars(sum(t["amount"] for t in ts)), "transaction_ids": [t["id"] for t in ts]}
            for day, ts in sorted(groups.items())]


def schedule_merchant_payouts(transactions: list[dict], merchants: list[dict]) -> list[dict]:
    by_name = {m["name"]: m for m in merchants}
    groups = {}
    for t in transactions:
        m = by_name[t["merchant"]]
        first, interval = m["first_payout"], m["payout_interval"]
        earliest = max(t["day"] + 1, t["day"] + m.get("hold_days", 0))   # after the day, and the hold done
        if earliest <= first:
            day = first
        else:
            day = first + -(-(earliest - first) // interval) * interval
        groups.setdefault((day, t["merchant"]), []).append(t)
    return [{"day": day, "merchant": name, "amount": _dollars(sum(t["amount"] for t in ts)),
             "transaction_ids": [t["id"] for t in ts]}
            for (day, name), ts in sorted(groups.items())]
'''
RBAC_SOLUTION = '''class RBACRoleResolver:
    def __init__(self, accounts: list[dict], user_role_assignments: list[dict]):
        self.parent = {a["accountId"]: a["parent"] for a in accounts}
        self.roles = {}                               # (user, account) -> set of roles
        self.users = {}                               # account -> users assigned there
        for a in user_role_assignments:
            self.roles.setdefault((a["userId"], a["accountId"]), set()).add(a["role"])
            self.users.setdefault(a["accountId"], set()).add(a["userId"])

    def _chain(self, account_id: str) -> list[str]:
        chain, current = [], account_id
        while current is not None:
            chain.append(current)
            current = self.parent.get(current)
        return chain

    def get_direct_roles(self, user_id: str, account_id: str) -> list[str]:
        return sorted(self.roles.get((user_id, account_id), ()))

    def get_user_roles(self, user_id: str, account_id: str) -> list[str]:
        found = set()
        for account in self._chain(account_id):
            found |= self.roles.get((user_id, account), set())
        return sorted(found)

    def get_users_for_account(self, account_id: str) -> list[str]:
        found = set()
        for account in self._chain(account_id):
            found |= self.users.get(account, set())
        return sorted(found)

    def get_users_for_account_with_filter(self, account_id: str, role_filters: list[str]) -> list[str]:
        need = set(role_filters)
        return [u for u in self.get_users_for_account(account_id)
                if need <= set(self.get_user_roles(u, account_id))]
'''

# ============================================================ BitFont
BITFONT_FONT = '''FONT = {
    "face": "Simple Font",
    "chars": {
        "H": ["10001", "10001", "11111", "10001", "10001"],
        "I": ["111", "010", "010", "010", "111"],
        "T": ["11111", "00100", "00100", "00100", "00100"],
    },
}
'''

BITFONT = {
    "id": "stripe-bitfont",
    "title": "BitFont: Bitmap Text Renderer",
    "difficulty": "Medium",
    "category": CATEGORY,
    "stage": "Onsite coding",
    "tags": ["strings", "simulation", "run-length encoding"],
    "entry": "render_word",
    "mode": "script",
    "target_minutes": 45,
    "timeout": 30,
    "description": """
*A Stripe onsite coding question reported in 2026 (medium frequency), in three parts. Reports
say candidates rarely finish all three, so get parts 1 and 2 solid.*

A text renderer draws characters with a **bitmap font**: each character is a grid of pixels,
on or off. A grid is a list of equal-length strings of `0` (off) and `1` (on). A font maps
each character to its grid:

```python
FONT = {
    "face": "Simple Font",
    "chars": {
        "H": ["10001", "10001", "11111", "10001", "10001"],
        "I": ["111", "010", "010", "010", "111"],
    },
}
```

Pictures use `.` for an off pixel and `#` for an on pixel. Every function returns a list of
strings, one per row.

*Some reports describe part 2 differently: a phrase printer that wraps to a new line when the
next glyph would pass a width such as 72 columns. Ask which one you have; the second
discussion question covers the wrap.*
""",
    "parts": [
        {
            "title": "Render one character",
            "description": """
```python
def render_character(grid: list[str]) -> list[str]: ...
```

Turn each `0` into `.` and each `1` into `#`. It must work for any grid size; an empty grid
gives `[]` and an empty row gives `""`. Any other character in the grid is invalid: raise
`ValueError`.

```python
render_character(["0001000", "0101000"])  ->  ["...#...", ".#.#..."]
```
""",
        },
        {
            "title": "Render a word",
            "description": """
```python
def render_word(text: str, font: dict) -> list[str]: ...
```

Draw the glyphs of `text` **side by side, with no space between them**, as one picture. All
glyphs in a font have the same height (the number of rows), but widths differ. Empty text
gives `[]`. A character that isn't in `font["chars"]` raises `ValueError` (this version's
choice; ask in the interview).

```python
render_word("HI", FONT)  ->  ["#...####",
                              "#...#.#.",
                              "#####.#.",
                              "#...#.#.",
                              "#...####"]
```
""",
        },
        {
            "title": "Compressed (RLE) fonts",
            "description": """
Large fonts are stored compressed with **run-length encoding**: each row is a string of run
lengths that **alternate between off and on, always starting with off**. A digit `0`-`9` is a
run of 0 to 9 pixels; a letter `a`-`z` is a run of 10 to 35 (`a` is 10, `b` is 11, ...).

A run of length `0` adds no pixels but still counts as a turn: `"05"` is 0 off then 5 on,
`11111`. Any other character raises `ValueError`.

```python
def decode_rle(encoded_rows: list[str]) -> list[str]: ...
def render_word_rle(text: str, font: dict) -> list[str]: ...
```

`decode_rle` returns the rows as `0`/`1` strings. `render_word_rle` is `render_word` for a
font whose glyphs are RLE rows. Within one glyph, the decoded rows all have the same width.

```python
decode_rle(["532", "19"])  ->  ["0000011100", "0111111111"]   5 off, 3 on, 2 off; 1 off, 9 on
decode_rle(["a0", "05"])   ->  ["0000000000", "11111"]
```
""",
        },
    ],
    "discussion": [
        "The fonts come in two kinds now (raw and RLE). How would you give callers one entry point, and what would you check before trusting a font?",
        "Some reports have part 2 wrap at a fixed width (say 72 columns) instead. How would you change render_word, and which boundary cases would you test?",
        "How would you test the renderer quickly in the interview without comparing long lists by eye?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `"".join(...)` builds a string from pieces; `+=` in a loop works but reads worse.
- `str.translate(str.maketrans("01", ".#"))` maps characters in one call (it leaves other
  characters alone, so validate separately).
- `"0" * 5` is `"00000"`; `"0" * 0` is `""`.
- `ord(c) - ord("a") + 10` turns `a`..`z` into 10..35; compare characters directly:
  `"a" <= c <= "z"`.
- `zip(*rows)` and `"".join(glyph[r] for glyph in glyphs)` are handy for row-by-row work.
""",
    "starter": '''def render_character(grid: list[str]) -> list[str]:
    pass


def render_word(text: str, font: dict) -> list[str]:
    pass


def decode_rle(encoded_rows: list[str]) -> list[str]:
    pass


def render_word_rle(text: str, font: dict) -> list[str]:
    pass
''',
    "solution": BITFONT_SOLUTION,
    "tests": [
        T(1, 'result = render_character(["0001000", "0101000"])', ["...#...", ".#.#..."], label="example"),
        T(1, 'result = [render_character([]), render_character([""]), render_character(["1"]), render_character(["0", "1", "0"])]',
          [[], [""], ["#"], [".", "#", "."]], label="empty grid, empty row, 1x1, one column"),
        T(1, textwrap.dedent("""
            out = []
            for grid in (["0120"], ["10", "1 "], ["#."]):
                try:
                    render_character(grid)
                    out.append("no error")
                except ValueError:
                    out.append("ValueError")
            result = out
        """), ["ValueError", "ValueError", "ValueError"], label="any other character is invalid"),
        T(1, textwrap.dedent("""
            grid = ["01" * 500] * 300
            out = render_character(grid)
            result = [len(out), out[0][:6], len(out[-1])]
        """), [300, ".#.#.#", 1000], label="300 x 1000 grid", time_limit_ms=3000),
        T(2, BITFONT_FONT + 'result = render_word("HI", FONT)',
          ["#...####", "#...#.#.", "#####.#.", "#...#.#.", "#...####"], label="example"),
        T(2, BITFONT_FONT + 'result = [render_word("", FONT), render_word("I", FONT), render_word("TIT", FONT)[0], render_word("TIT", FONT)[2]]',
          [[], ["###", ".#.", ".#.", ".#.", "###"], "#############", "..#...#...#.."],
          label="empty text, one glyph, a glyph used twice"),
        T(2, BITFONT_FONT + textwrap.dedent("""
            try:
                render_word("HAT", FONT)
                result = "no error"
            except ValueError:
                result = "ValueError"
        """), "ValueError", label="a character not in the font"),
        T(2, textwrap.dedent("""
            font = {"face": "Tall", "chars": {"a": ["1", "0"], "b": ["01", "10"], "c": ["", ""]}}
            result = [render_word("abc", font), render_word("cc", font)]
        """), [["#.#", ".#."], ["", ""]], label="different widths, including a zero-width glyph"),
        T(2, BITFONT_FONT + textwrap.dedent("""
            out = render_word("HIT" * 2000, FONT)
            result = [len(out), len(out[0]), out[2][:8]]
        """), [5, 26000, "#####.#."], label="6,000 characters", time_limit_ms=3000),
        T(3, 'result = decode_rle(["532", "19"])', ["0000011100", "0111111111"], label="example"),
        T(3, 'result = [decode_rle(["a0", "05"]), decode_rle(["0000"]), decode_rle([""]), decode_rle([]), decode_rle(["z"])[0].count("0")]',
          [["0000000000", "11111"], [""], [""], [], 35], label="zero-length runs still flip; empty rows; z is 35"),
        T(3, 'result = decode_rle(["1a1", "0b", "90a"])',
          ["0" + "1" * 10 + "0", "1" * 11, "0" * 9 + "1" * 0 + "0" * 10],
          label="letters mid-row, starting with on, a zero in the middle"),
        T(3, textwrap.dedent("""
            out = []
            for rows in (["5A"], ["5-1"], ["1 2"]):
                try:
                    decode_rle(rows)
                    out.append("no error")
                except ValueError:
                    out.append("ValueError")
            result = out
        """), ["ValueError", "ValueError", "ValueError"], label="uppercase and other characters are invalid"),
        T(3, textwrap.dedent("""
            font = {"face": "RLE Font", "chars": {"H": ["0131", "0131", "05", "0131", "0131"], "I": ["03", "111", "111", "111", "03"]}}
            result = render_word_rle("HI", font)
        """), ["#...####", "#...#.#.", "#####.#.", "#...#.#.", "#...####"], label="render an RLE font"),
        T(3, textwrap.dedent("""
            font = {"face": "RLE Font", "chars": {"x": ["z" * 40, "0" + "z" * 40]}}
            out = render_word_rle("x" * 50, font)
            result = [len(out[0]), len(out[1]), out[0][:3], out[1][:3], out[0].count("#")]
        """), [70000, 70000, "...", "###", 35000], label="wide RLE glyphs (1,400 pixels each)", time_limit_ms=3000),
    ],
}

EDITORIALS["stripe-bitfont"] = [
    """
**What this part adds:** map each cell of a `0`/`1` grid to `.`/`#`, rejecting anything else.

**How to spot it:** a per-character **translation table**; the only decisions are validation and
the empty cases.

**Brute force:** there's nothing slower worth writing; the tempting shortcut is a chain of `replace` calls, which lets bad characters through (see the pitfalls).

**Idea:** a dict `{"0": ".", "1": "#"}`. For each row, check every cell is a key, then join the
mapped cells.

**Walkthrough** `["0001000", "0101000"]`:

```text
0001000  ->  ...#...
0101000  ->  .#.#...
```

**Steps:**

1. For each row, raise `ValueError` if any cell isn't `0` or `1`.
2. Append `"".join(PIXELS[cell] for cell in row)` to the result.

**Complexity:** O(cells).

**Pitfalls:**

- `row.replace("0", ".").replace("1", "#")` silently keeps a stray `2` or space.
- Returning one joined string with newlines: the contract is a list of rows.
- An empty grid is `[]`, and `[""]` is one empty row, not an error.
""",
    """
**What this part adds:** several glyphs side by side, glyphs of different widths.

**How to spot it:** **row-wise concatenation**. Row `r` of the word is row `r` of every glyph
joined together. Concatenate the binary rows first, then reuse part 1 to draw once.

**Idea:** look up every glyph (raise on a missing character), take the height from the first
glyph, and build `"".join(glyph[r] for glyph in glyphs)` for each `r`. Then `render_character`.

**Walkthrough** `"HI"`:

```text
row   H        I      joined
0     10001 + 111  =  10001111  ->  #...####
1     10001 + 010  =  10001010  ->  #...#.#.
2     11111 + 010  =  11111010  ->  #####.#.
```

**Complexity:** O(total pixels).

**Pitfalls:**

- Adding a space column between letters: the canonical version has none (ask).
- Taking the height from `len(text)` or the widest glyph instead of the glyph's row count.
- Drawing each glyph first and then joining pictures works too, but converting once keeps the
  validation in one place.
""",
    """
**What this part adds:** decode run-length rows, then render as before.

**How to spot it:** a **toggle state machine**: a current pixel value that flips after every
run, whatever its length.

**Idea:** for each row, start with pixel `"0"`; for each character emit `pixel * length` and
flip. `length` is the digit value, or `ord(c) - ord("a") + 10` for letters. `render_word_rle`
decodes each glyph and reuses the part 2 joining.

**Walkthrough** `"532"` and `"05"`:

```text
532:  5 x "0" -> 00000, flip; 3 x "1" -> 111, flip; 2 x "0" -> 00   = 0000011100
05:   0 x "0" -> "",   flip; 5 x "1" -> 11111                      = 11111
```

**Complexity:** O(encoded length + decoded pixels).

**Pitfalls:**

- Skipping the flip on a `0` run: every later run in the row is inverted.
- `int(c, 36)` decodes `a` as 10 too, but also accepts uppercase; validate if that matters.
- Starting with "on" when the row starts with a long run: the first run is always off.

**Follow-ups:** a single `render(text, font)` that dispatches on the font kind; encoding
(the inverse), where a run longer than 35 needs a `z0` split.
""",
]

DISCUSSION_ANSWERS["stripe-bitfont"] = [
    """
Dispatch on what the font says it is, and fail loudly on anything else:

```python
RAW_FACES, RLE_FACES = {"Simple Font"}, {"RLE Font"}

def render(text: str, font: dict) -> list[str]:
    if font.get("face") in RAW_FACES:
        return render_word(text, font)
    if font.get("face") in RLE_FACES:
        return render_word_rle(text, font)
    raise ValueError(f"unsupported font {font.get('face')!r}")
```

An explicit `"encoding": "raw" | "rle"` key is cleaner than a list of face names if you
control the schema; ask which one the font carries. Before trusting a font: every glyph has
the font's height, the rows within a glyph have one width (after decoding, for RLE), and the
rows contain only valid characters. Check once when the font is loaded, not on every render.
""",
    """
Keep a current line (a list of glyphs) and its width; before adding a glyph, start a new line
if `width + glyph_width > limit`. Each finished line renders with the part 2 code, and lines
are separated (often by an empty row, ask).

```python
lines, line, width = [], [], 0
for ch in text:
    w = len(font["chars"][ch][0])
    if line and width + w > limit:
        lines.append(line)
        line, width = [], 0
    line.append(ch)
    width += w
if line:
    lines.append(line)
```

Test the boundaries: a glyph that makes the line exactly `limit` wide stays on it (`>` not
`>=`); a single glyph wider than the limit goes on its own line instead of looping forever;
empty text; and, if words must not be split, wrap at spaces instead of glyphs.
""",
    """
Compare whole pictures as text, so a failure shows the rows side by side:

```python
def check(got: list[str], want: str) -> None:
    want_rows = want.strip("\\n").splitlines()
    if got != want_rows:
        for g, w in zip(got, want_rows):
            print(("   " if g == w else "-> ") + g + "  |  " + w)
        raise AssertionError("picture differs")
```

Write the expected picture as a triple-quoted string, which is also easy for the interviewer
to read. Cases worth having: the given example, an empty grid and empty text, one glyph,
glyphs of different widths, a zero-length run at the start, in the middle and at the end of an
RLE row, and a run of 10 (`a`) to catch off-by-one in the letter mapping.
""",
]
BITFONT["editorial"] = EDITORIALS["stripe-bitfont"]
BITFONT["discussion_answers"] = DISCUSSION_ANSWERS["stripe-bitfont"]

# ============================================================ time slots
SLOTS_HOURS = '''HOURS = [
    {"day_of_week": 0, "start_time": "09:00", "end_time": "12:00"},   # Monday
    {"day_of_week": 1, "start_time": "13:00", "end_time": "14:00"},   # Tuesday
    {"day_of_week": 2, "start_time": "10:00", "end_time": "12:00"},   # Wednesday
]
'''

SLOTS = {
    "id": "stripe-time-slots",
    "title": "Time Slots from Weekly Working Hours",
    "difficulty": "Easy",
    "category": CATEGORY,
    "stage": "Phone screen",
    "tags": ["datetime", "intervals", "boundaries"],
    "entry": "generate_time_slots",
    "mode": "script",
    "target_minutes": 40,
    "timeout": 30,
    "description": """
*A Stripe phone-screen question reported in 2026, in two parts. The round asks you to write
your own test cases.*

A booking page offers 30-minute slots. Given a date range and a table of working hours that
repeats every week, list every slot a customer can book.

```python
def generate_time_slots(start_date: str, end_date: str,
                        working_hours: list[dict]) -> list[tuple[str, str]]: ...
```

- `start_date` and `end_date` are `"YYYY-MM-DD HH:MM"`, in one time zone (no DST).
- Each working-hours row is `{"day_of_week": int, "start_time": "HH:MM", "end_time": "HH:MM"}`,
  with `day_of_week` 0 for Monday up to 6 for Sunday (Python's `date.weekday()`), and times
  between `00:00` and `23:59`.
- Return slots as `(start, end)` pairs in the same `"YYYY-MM-DD HH:MM"` format, **sorted by
  start**.

A slot is exactly 30 minutes. In each working interval, slots start at `start_time` and every
30 minutes after it. A slot is offered only if it lies **entirely** inside the interval and
inside the range: it starts at or after `start_date` and ends at or before `end_date` (ending
exactly at `end_time` or `end_date` is fine). If `start_date >= end_date`, return `[]`.
""",
    "parts": [
        {
            "title": "Slots in the range",
            "description": """
In this part, a weekday's working intervals don't overlap or touch.

```python
generate_time_slots("2026-03-02 10:15", "2026-03-04 11:45", HOURS)   # Monday to Wednesday
->  [("2026-03-02 10:30", "2026-03-02 11:00"),
     ("2026-03-02 11:00", "2026-03-02 11:30"),
     ("2026-03-02 11:30", "2026-03-02 12:00"),
     ("2026-03-03 13:00", "2026-03-03 13:30"),
     ("2026-03-03 13:30", "2026-03-03 14:00"),
     ("2026-03-04 10:00", "2026-03-04 10:30"),
     ("2026-03-04 10:30", "2026-03-04 11:00"),
     ("2026-03-04 11:00", "2026-03-04 11:30")]
```

with `HOURS` Monday `09:00-12:00`, Tuesday `13:00-14:00`, Wednesday `10:00-12:00`. Monday's
`10:00-10:30` slot starts before `start_date`; Wednesday's `11:30-12:00` ends after `end_date`.
""",
        },
        {
            "title": "Merge overlapping hours, reject bad rows",
            "description": """
The working-hours table now comes from user settings, so it can be messy.

- Intervals on the same weekday that **overlap or touch** are merged into one before slots
  are made (`09:00-10:15` and `10:15-11:00` become `09:00-11:00`), so no slot is listed twice
  and slots count from the merged start.
- A row whose `day_of_week` isn't an integer from 0 to 6 raises `ValueError`.
- A row whose `start_time` isn't strictly before its `end_time` raises `ValueError`.

Validate every row, even rows for days outside the range.

```python
hours = [{"day_of_week": 0, "start_time": "09:00", "end_time": "10:00"},
         {"day_of_week": 0, "start_time": "09:30", "end_time": "11:00"}]
generate_time_slots("2026-03-02 00:00", "2026-03-03 00:00", hours)
->  [("2026-03-02 09:00", "2026-03-02 09:30"), ("2026-03-02 09:30", "2026-03-02 10:00"),
     ("2026-03-02 10:00", "2026-03-02 10:30"), ("2026-03-02 10:30", "2026-03-02 11:00")]
```
""",
        },
    ],
    "discussion": [
        "The interviewer adds time zones: working hours are in the merchant's zone and the range is in UTC. What changes, and what happens on a DST change?",
        "Why compare full datetimes on the first and last day instead of dates, and what bug does checking only the date give?",
        "How would you find the first slot in O(1) instead of stepping from the start of the interval, and does it matter here?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `datetime.strptime(s, "%Y-%m-%d %H:%M")` parses, `dt.strftime(...)` formats: like
  `LocalDateTime.parse` with a `DateTimeFormatter`.
- `timedelta(minutes=30)` is `Duration.ofMinutes(30)`; datetimes add and compare with `+`,
  `<`, `<=`.
- `dt.weekday()` is 0 for Monday, like `getDayOfWeek().getValue() - 1`.
- `dt.replace(hour=0, minute=0)` gives midnight of that day; `dt.date()` drops the time.
- A `timedelta` divided by a `timedelta` is a float; `//` gives an int number of steps.
""",
    "starter": '''def generate_time_slots(start_date: str, end_date: str, working_hours: list[dict]) -> list[tuple[str, str]]:
    pass
''',
    "solution": SLOTS_SOLUTION,
    "tests": [
        T(1, SLOTS_HOURS + 'result = generate_time_slots("2026-03-02 10:15", "2026-03-04 11:45", HOURS)', [
            ["2026-03-02 10:30", "2026-03-02 11:00"], ["2026-03-02 11:00", "2026-03-02 11:30"],
            ["2026-03-02 11:30", "2026-03-02 12:00"], ["2026-03-03 13:00", "2026-03-03 13:30"],
            ["2026-03-03 13:30", "2026-03-03 14:00"], ["2026-03-04 10:00", "2026-03-04 10:30"],
            ["2026-03-04 10:30", "2026-03-04 11:00"], ["2026-03-04 11:00", "2026-03-04 11:30"],
        ], label="example"),
        T(1, textwrap.dedent("""
            hours = [{"day_of_week": 0, "start_time": "09:00", "end_time": "10:00"}]
            result = [
                generate_time_slots("2026-03-02 09:01", "2026-03-02 18:00", hours),
                generate_time_slots("2026-03-02 08:00", "2026-03-02 09:59", hours),
                generate_time_slots("2026-03-02 09:00", "2026-03-02 10:00", hours),
            ]
        """), [[["2026-03-02 09:30", "2026-03-02 10:00"]], [["2026-03-02 09:00", "2026-03-02 09:30"]],
               [["2026-03-02 09:00", "2026-03-02 09:30"], ["2026-03-02 09:30", "2026-03-02 10:00"]]],
          label="start mid-slot; end mid-slot; ending exactly at the end is fine"),
        T(1, SLOTS_HOURS + textwrap.dedent("""
            result = [
                generate_time_slots("2026-03-05 00:00", "2026-03-08 23:59", HOURS),
                generate_time_slots("2026-03-02 11:00", "2026-03-02 11:00", HOURS),
                generate_time_slots("2026-03-04 11:00", "2026-03-02 09:00", HOURS),
                generate_time_slots("2026-03-02 00:00", "2026-03-09 00:00", []),
            ]
        """), [[], [], [], []], label="no working day in range; empty or reversed range; no hours"),
        T(1, textwrap.dedent("""
            hours = [{"day_of_week": 6, "start_time": "09:15", "end_time": "10:30"},
                     {"day_of_week": 6, "start_time": "08:00", "end_time": "08:45"}]
            result = generate_time_slots("2026-03-08 00:00", "2026-03-09 00:00", hours)
        """), [["2026-03-08 08:00", "2026-03-08 08:30"], ["2026-03-08 09:15", "2026-03-08 09:45"],
               ["2026-03-08 09:45", "2026-03-08 10:15"]],
          label="Sunday; slots count from :15; a 15-minute tail is dropped; rows out of order"),
        T(1, textwrap.dedent("""
            hours = [{"day_of_week": 4, "start_time": "16:00", "end_time": "17:00"},
                     {"day_of_week": 0, "start_time": "09:00", "end_time": "09:30"}]
            result = generate_time_slots("2026-03-06 16:30", "2026-03-09 09:30", hours)
        """), [["2026-03-06 16:30", "2026-03-06 17:00"], ["2026-03-09 09:00", "2026-03-09 09:30"]],
          label="Friday to Monday over a weekend; starting exactly on a slot boundary"),
        T(1, textwrap.dedent("""
            hours = [{"day_of_week": d, "start_time": "00:00", "end_time": "23:30"} for d in range(7)]
            out = generate_time_slots("2026-01-01 00:00", "2026-12-31 23:59", hours)
            result = [len(out), out[0], out[-1]]
        """), [17155, ["2026-01-01 00:00", "2026-01-01 00:30"], ["2026-12-31 23:00", "2026-12-31 23:30"]],
          label="a whole year", time_limit_ms=4000),
        T(2, textwrap.dedent("""
            hours = [{"day_of_week": 0, "start_time": "09:00", "end_time": "10:00"},
                     {"day_of_week": 0, "start_time": "09:30", "end_time": "11:00"}]
            result = generate_time_slots("2026-03-02 00:00", "2026-03-03 00:00", hours)
        """), [["2026-03-02 09:00", "2026-03-02 09:30"], ["2026-03-02 09:30", "2026-03-02 10:00"],
               ["2026-03-02 10:00", "2026-03-02 10:30"], ["2026-03-02 10:30", "2026-03-02 11:00"]], label="example"),
        T(2, textwrap.dedent("""
            hours = [{"day_of_week": 0, "start_time": "10:15", "end_time": "11:00"},
                     {"day_of_week": 0, "start_time": "09:00", "end_time": "10:15"},
                     {"day_of_week": 0, "start_time": "09:00", "end_time": "09:30"}]
            result = generate_time_slots("2026-03-02 00:00", "2026-03-03 00:00", hours)
        """), [["2026-03-02 09:00", "2026-03-02 09:30"], ["2026-03-02 09:30", "2026-03-02 10:00"],
               ["2026-03-02 10:00", "2026-03-02 10:30"], ["2026-03-02 10:30", "2026-03-02 11:00"]],
          label="touching intervals merge (no 10:15 slot); a duplicate inside another"),
        T(2, textwrap.dedent("""
            hours = [{"day_of_week": 2, "start_time": "09:00", "end_time": "12:00"},
                     {"day_of_week": 2, "start_time": "10:00", "end_time": "10:30"},
                     {"day_of_week": 2, "start_time": "12:30", "end_time": "13:00"}]
            result = generate_time_slots("2026-03-04 10:10", "2026-03-04 13:00", hours)
        """), [["2026-03-04 10:30", "2026-03-04 11:00"], ["2026-03-04 11:00", "2026-03-04 11:30"],
               ["2026-03-04 11:30", "2026-03-04 12:00"], ["2026-03-04 12:30", "2026-03-04 13:00"]],
          label="one interval inside another; a gap stays a gap"),
        T(2, textwrap.dedent("""
            bad_rows = [
                {"day_of_week": 7, "start_time": "09:00", "end_time": "10:00"},
                {"day_of_week": -1, "start_time": "09:00", "end_time": "10:00"},
                {"day_of_week": 1, "start_time": "10:00", "end_time": "10:00"},
                {"day_of_week": 1, "start_time": "11:00", "end_time": "10:00"},
            ]
            out = []
            for row in bad_rows:
                try:
                    generate_time_slots("2026-03-02 00:00", "2026-03-02 00:30", [row])
                    out.append("no error")
                except ValueError:
                    out.append("ValueError")
            result = out
        """), ["ValueError"] * 4, label="bad day or empty interval raises, even outside the range"),
    ],
}

EDITORIALS["stripe-time-slots"] = [
    """
**What this part adds:** walk the days in the range and emit 30-minute slots inside each day's
working intervals, clipped to the range.

**How to spot it:** **calendar iteration plus interval clipping**. The trap is the boundary
days: compare full datetimes, not dates.

**Brute force:** step minute by minute through the whole range and test every 30-minute window against the working hours: O(minutes in the range), slow for long ranges and easy to get off the slot grid.

**Idea:** parse both bounds; group the rows by weekday; for each calendar day from the start's
date to the end's date, turn each interval into datetimes on that day. Start a cursor at the
first slot boundary at or after `max(work_start, start_date)` and emit while
`cursor + 30 min <= min(work_end, end_date)`.

**Walkthrough** the example's Monday (`09:00-12:00`, range starts `10:15`):

```text
boundaries from 09:00: 09:00 09:30 10:00 10:30 ...
first at or after 10:15: 10:30
emit 10:30-11:00, 11:00-11:30, 11:30-12:00; 12:00-12:30 ends past 12:00, stop
```

**Steps:**

1. Parse `start_date` and `end_date`; return `[]` if `start >= end`.
2. Group intervals by weekday (converted to minutes since midnight).
3. For each calendar day from `start.date()` to `end.date()`, and each interval of that weekday: move the cursor to the first grid point at or after `start_date`, then emit while the slot ends by `min(work_end, end_date)`.

**Complexity:** O(D·H + S): D days, H intervals per day, S slots.

**Pitfalls:**

- Checking only the date on the first or last day: offers `10:00` on a range starting `10:15`.
- `<` instead of `<=` for the end: drops a slot ending exactly at `end_date` or `end_time`.
- Starting slots at `start_date` (`10:15-10:45`) instead of on the interval's 30-minute grid.
- Comparing `"HH:MM"` strings works only because they're zero-padded; parse them.
""",
    """
**What this part adds:** merge overlapping or touching intervals per weekday, and validate rows.

**How to spot it:** the classic **merge intervals** step (sort by start, fold), run before the
part 1 loop, which doesn't change.

**Idea:** validate each row as you group it (`0 <= day <= 6`, `start < end`). Per weekday,
sort by start; extend the last merged interval when `start <= last_end`, else open a new one.
`<=` makes touching intervals one, so `10:15` doesn't restart the grid.

**Walkthrough** `09:00-10:15`, `10:15-11:00`, `09:00-09:30`:

```text
sorted:  09:00-09:30, 09:00-10:15, 10:15-11:00
fold:    [09:00-09:30] -> [09:00-10:15] -> [09:00-11:00]
slots:   09:00 09:30 10:00 10:30
```

**Complexity:** O(R log R) for the merge, then as part 1.

**Pitfalls:**

- `<` in the merge: touching intervals stay separate and the second restarts the grid at 10:15.
- Validating only the rows you use: a bad row for Saturday must still raise.
- `isinstance(True, int)` is true in Python; reject booleans too if the schema matters.

**Follow-ups:** time zones and DST (see the discussion); holidays and one-off exceptions; a buffer between bookings; removing slots that are already booked; slots of other lengths.
""",
]

DISCUSSION_ANSWERS["stripe-time-slots"] = [
    """
Store working hours as wall-clock times in the merchant's zone (`zoneinfo.ZoneInfo`), build
each day's interval as an aware datetime in that zone, and convert to UTC only to compare with
the range. On DST days an interval can be 30 or 60 minutes shorter or longer in real time, and
a wall-clock time can be skipped (02:30 on spring-forward) or happen twice (fall-back). Decide
the rule: Python's `fold` attribute picks which of two repeated times you mean, and a skipped
time should usually move the slot or drop it. Step the slot grid in wall-clock time so slots
stay on `:00`/`:30` locally, and test the two DST dates of the merchant's zone explicitly.
""",
    """
The range starts and ends at a time of day, not a whole day. If you only check
`day.date() >= start.date()`, the first day offers every slot of the day, including those
before 10:15, and the last day offers slots after 11:45. Comparing the full slot datetimes
against `start_date` and `end_date` handles both, and the middle days pass the check
trivially. Mention the inclusive ends: a slot may start exactly at `start_date` and end
exactly at `end_date`.
""",
    """
Slots sit on a grid counted from `work_start`, so the first valid start is
`work_start + ceil((lower - work_start) / 30 min) * 30 min` with
`lower = max(work_start, start_date)`. In Python, `-(-(lower - work_start) // SLOT)` is the
ceiling division for timedeltas. It only saves the few steps before the first slot of the
first day (at most a day's worth of 30-minute steps), so it doesn't change the complexity,
which is dominated by the slots you output. It's still worth mentioning, and it's the right
approach if slots were 1 minute long or ranges started far before the interval.
""",
]
SLOTS["editorial"] = EDITORIALS["stripe-time-slots"]
SLOTS["discussion_answers"] = DISCUSSION_ANSWERS["stripe-time-slots"]

# ============================================================ factory cost
FACTORY = {
    "id": "stripe-factory-cost",
    "title": "Factory Cost: Cheapest Path Across Stages",
    "difficulty": "Medium",
    "category": CATEGORY,
    "stage": "Phone screen",
    "tags": ["dynamic programming", "greedy", "graphs"],
    "entry": "find_minimum_cost",
    "mode": "script",
    "target_minutes": 45,
    "timeout": 30,
    "description": """
*A Stripe phone-screen question reported in 2026, in four parts. The one report finished
parts 1 and 2 and was told readability mattered more than the optimal algorithm.*

A product is made in **stages**, in order. For each stage there are several factories to
choose from, each `[build_cost, position]`, where `position` is a point on a railway line.
Choose **exactly one factory per stage**.

The total cost is the sum of the chosen build costs plus the **transit** between consecutive
stages: `|position_of_stage_i - position_of_stage_i+1|`. The first stage has no inbound
transit. Every stage has at least one factory; no stages at all costs 0.

```python
def find_minimum_cost(stages: list[list[list[int]]]) -> int: ...
```
""",
    "parts": [
        {
            "title": "Build cost only",
            "description": """
For now every factory sits at the same position, so transit is free and only build costs
count.

```python
stages = [[[10, 0], [20, 0], [35, 0]],
          [[35, 0], [50, 0], [25, 0]],
          [[30, 0], [5, 0], [40, 0]]]
find_minimum_cost(stages)  ->  40      10 + 25 + 5
```
""",
        },
        {
            "title": "Add transit, three stages",
            "description": """
Positions now differ, so transit counts. In this part there are **exactly 3 stages** (the
prompt limits it on purpose: solve this one first).

```python
stages = [[[100, 2], [50, 0], [30, 1]],
          [[100, 1], [20, 2], [10, 5]],
          [[10, 1], [12, 1], [5, 3]]]
find_minimum_cost(stages)  ->  51      build 30 + 10 + 5, transit |1-5| + |5-3|
```
""",
        },
        {
            "title": "Any number of stages",
            "description": """
Same rule, but any number of stages (up to a few hundred, each with up to a few dozen
factories). Trying every combination no longer finishes.
""",
        },
        {
            "title": "Skip exactly one stage",
            "description": """
```python
def find_minimum_cost_skip_one(stages: list[list[list[int]]]) -> int: ...
```

One stage must be skipped. The others keep their order, and transit is measured across the
gap: from the stage before the skipped one to the stage after it. Skipping the first or last
stage is allowed. With one stage or none, the answer is 0.

```python
stages = [[[10, 0], [20, 2]],
          [[100, 5]],
          [[15, 1], [25, 3]],
          [[5, 2], [15, 0]]]
find_minimum_cost_skip_one(stages)  ->  32     skip stage 1: 10 + 15 + 5, transit |0-1| + |1-2|
```
""",
        },
    ],
    "discussion": [
        "Part 1 is greedy and part 3 needs DP. Why does greedy stop working once transit counts, and how would you explain the switch to the interviewer?",
        "How do you make the part 4 answer faster than running the part 3 DP once per skipped stage?",
        "Could the part 3 DP be faster than O(n·m²)? Think about what transit |p - q| looks like.",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `min(cost for cost, _ in stage)` unpacks each `[cost, position]` pair in the loop.
- `itertools.product(*stages)` yields every combination (one factory per stage): a good brute
  force to test the DP against.
- `min(prev[k] + abs(p - q) for k, (c, q) in enumerate(...))` is a generator: no list built.
- Keep only the previous row of the DP: `prev, cur = cur, []`.
- `float("inf")` is a safe starting minimum; `min()` on an empty sequence raises.
""",
    "starter": '''def find_minimum_cost(stages: list[list[list[int]]]) -> int:
    pass


def find_minimum_cost_skip_one(stages: list[list[list[int]]]) -> int:
    pass
''',
    "solution": FACTORY_SOLUTION,
    "tests": [
        T(1, 'result = find_minimum_cost([[[10, 0], [20, 0], [35, 0]], [[35, 0], [50, 0], [25, 0]], [[30, 0], [5, 0], [40, 0]]])',
          40, label="example"),
        T(1, 'result = [find_minimum_cost([]), find_minimum_cost([[[7, 3]]]), find_minimum_cost([[[5, 4], [5, 4]], [[0, 4]]])]',
          [0, 7, 5], label="no stages; one factory; equal costs and zero cost"),
        T(1, textwrap.dedent("""
            stages = [[[(i * 37 + j * 11) % 1000, 9] for j in range(50)] for i in range(2000)]
            result = find_minimum_cost(stages)
        """), sum(min((i * 37 + j * 11) % 1000 for j in range(50)) for i in range(2000)),
          label="2,000 stages at one position", time_limit_ms=4000),
        T(2, 'result = find_minimum_cost([[[100, 2], [50, 0], [30, 1]], [[100, 1], [20, 2], [10, 5]], [[10, 1], [12, 1], [5, 3]]])',
          51, label="example"),
        T(2, 'result = find_minimum_cost([[[1, 0], [3, 10]], [[2, 10]], [[2, 10]]])',
          7, label="the cheapest factory per stage isn't the cheapest route (greedy gives 15)"),
        T(2, 'result = find_minimum_cost([[[3, 4]], [[2, 1], [0, 9]], [[4, 4]]])',
          15, label="transit back and forth along the line"),
        T(3, 'result = [find_minimum_cost([[[5, 0], [1, 9]], [[2, 1]]]), find_minimum_cost([[[1, 0]], [[1, 5]], [[1, 0]], [[1, 5]], [[1, 0]]])]',
          [8, 25], label="two stages; five stages"),
        T(3, textwrap.dedent("""
            import itertools as _it
            import random as _random
            rng = _random.Random(11)
            ok = True
            for _ in range(300):
                stages = [[[rng.randint(0, 40), rng.randint(0, 15)] for _ in range(rng.randint(1, 4))]
                          for _ in range(rng.randint(1, 6))]
                best = min(sum(c for c, _ in combo) + sum(abs(combo[i][1] - combo[i + 1][1]) for i in range(len(combo) - 1))
                           for combo in _it.product(*stages))
                if find_minimum_cost(stages) != best:
                    ok = False
            result = ok
        """), True, label="randomized against trying every combination"),
        T(3, textwrap.dedent("""
            stages = [[[(i * 7 + j * 13) % 50, (i * 31 + j * 17) % 200] for j in range(30)] for i in range(300)]
            result = find_minimum_cost(stages) > 0
        """), True, label="300 stages x 30 factories", time_limit_ms=4000),
        T(4, 'result = find_minimum_cost_skip_one([[[10, 0], [20, 2]], [[100, 5]], [[15, 1], [25, 3]], [[5, 2], [15, 0]]])',
          32, label="example"),
        T(4, 'result = [find_minimum_cost_skip_one([]), find_minimum_cost_skip_one([[[9, 9]]]), find_minimum_cost_skip_one([[[4, 0]], [[3, 50]]])]',
          [0, 0, 3], label="none or one stage; two stages leave one, no transit"),
        T(4, 'result = [find_minimum_cost_skip_one([[[50, 0]], [[1, 0]], [[1, 0]]]), find_minimum_cost_skip_one([[[1, 0]], [[1, 0]], [[50, 0]]])]',
          [2, 2], label="skipping the first or the last stage"),
        T(4, 'result = find_minimum_cost_skip_one([[[0, 0]], [[0, 100]], [[0, 0]]])',
          0, label="skipping a far-away stage removes its transit both ways"),
        T(4, textwrap.dedent("""
            import itertools as _it
            import random as _random
            rng = _random.Random(5)

            def brute(stages):
                if not stages:
                    return 0
                return min(sum(c for c, _ in combo) + sum(abs(combo[i][1] - combo[i + 1][1]) for i in range(len(combo) - 1))
                           for combo in _it.product(*stages))

            ok = True
            for _ in range(250):
                stages = [[[rng.randint(0, 40), rng.randint(0, 15)] for _ in range(rng.randint(1, 3))]
                          for _ in range(rng.randint(0, 6))]
                want = 0 if len(stages) <= 1 else min(brute(stages[:i] + stages[i + 1:]) for i in range(len(stages)))
                if find_minimum_cost_skip_one(stages) != want:
                    ok = False
            result = ok
        """), True, label="randomized against trying every skip and combination"),
        T(4, textwrap.dedent("""
            stages = [[[(i * 7 + j * 13) % 50, (i * 31 + j * 17) % 200] for j in range(20)] for i in range(200)]
            result = find_minimum_cost_skip_one(stages) <= find_minimum_cost(stages)
        """), True, label="200 stages x 20 factories", time_limit_ms=6000),
    ],
}

EDITORIALS["stripe-factory-cost"] = [
    """
**What this part adds:** one factory per stage, build cost only.

**How to spot it:** with no cost linking the stages, each choice is **independent**: greedy is
optimal. Say so, because the next parts break it.

**Brute force:** try every combination with `itertools.product`: m^n, needless while stages are independent, but a handy oracle for the later parts.

**Idea:** sum the cheapest build cost of each stage.

**Walkthrough** the example: stage minima 10, 25, 5, total 40.

**Steps:**

1. Return 0 for no stages.
2. Sum `min(cost for cost, _ in stage)` over the stages.

**Complexity:** O(total factories), which is optimal: you have to look at every factory once.

**Pitfalls:**

- Sorting each stage to take the first: O(m log m) for no gain.
- `min([])` raises: no stages must return 0 before any `min`.
""",
    """
**What this part adds:** transit between consecutive stages, exactly three stages.

**How to spot it:** choices now interact, so greedy fails (the second test: the cheapest
first factory is far from everything after it). With three stages, **nested loops over all combinations**
are fine and easy to read, as the prompt intends.

**Idea:** three loops, or `itertools.product(*stages)`, computing build plus the two transits
and keeping the minimum. Prune when the running cost already reaches the best.

**Walkthrough** the example: `[30,1] -> [10,5] -> [5,3]` costs 45 build + 4 + 2 transit = 51;
no other combination is cheaper.

**Complexity:** O(m³) for three stages of m factories.

**Pitfalls:**

- Keeping greedy and adding transit afterwards: on `[[1,0],[3,10]], [[2,10]], [[2,10]]` it
  picks `[1,0]` and pays 10 of transit (15), while `[3,10]` costs 7.
- Counting inbound transit for the first stage.
""",
    """
**What this part adds:** any number of stages: combinations grow as m^n.

**How to spot it:** a **layered graph shortest path**: each stage is a layer, every factory
links to every factory in the next layer. Layers only go forward, so a DP over layers works.

**Idea:** `best[j]` is the cheapest total for stages 0..i ending at factory j. For the next
stage, `new[k] = cost_k + min_j(best[j] + |pos_j - pos_k|)`. The answer is `min(best)` after
the last stage.

**Walkthrough** `[[1,0],[3,10]], [[2,10]], [[2,10]]` (best cost ending at each position):

```text
stage 0:  {pos 0: 1, pos 10: 3}
stage 1:  pos 10: 2 + min(1 + |0-10|, 3 + 0) = 5
stage 2:  pos 10: 2 + 5 + 0 = 7               answer 7
```

**Complexity:** O(n·m²) time, O(m) space.

**Pitfalls:**

- Keeping only the single best previous factory: the cheapest one may be far away (stage 1
  above prefers the 3 at position 10 over the 1 at position 0).
- Recursion over stages without memoization: back to m^n.
""",
    """
**What this part adds:** exactly one stage is removed; transit bridges the gap.

**How to spot it:** **remove one element and stitch**: precompute a prefix DP and a suffix DP
so each choice of skipped stage is a cheap combine.

**Idea:** `pre[i][j]`: cheapest cost of stages 0..i ending at factory j of stage i (the part 3
DP). `suf[i][j]`: cheapest cost of stages i..n-1 starting at factory j (the same DP run on the
reversed list). Skipping stage s costs `min_{a,b}(pre[s-1][a] + suf[s+1][b] + |pos_a - pos_b|)`;
skipping the first is `min(suf[1])`, the last `min(pre[n-2])`.

**Walkthrough** the example, skipping stage 1 (`[100,5]`):

```text
pre[0]  (stage 0 alone)          pos 0: 10            pos 2: 20
suf[2]  (stages 2-3, from 2)     pos 1: 15 + (5 + 1) = 21     pos 3: 25 + (5 + 1) = 31
stitch  10 + 21 + |0-1| = 32 (best);  20 + 21 + |2-1| = 42;  ...
```

The other skips cost more (skipping stage 0, 2 or 3 keeps the 100), so the answer is 32.

**Complexity:** O(n·m²) for the two DPs, plus O(m²) per skip: O(n·m²) total, instead of
O(n²·m²) for rerunning the DP n times.

**Pitfalls:**

- Forgetting that skipping the first or last stage has no gap to bridge.
- n = 2: skipping leaves one stage, so the answer is its cheapest build cost, no transit.

**Follow-ups:** skip up to k stages (add a 'skips used' dimension to the DP); positions in two dimensions; a factory that can only be used once across several products; returning the chosen factories, not just the cost.
""",
]

DISCUSSION_ANSWERS["stripe-factory-cost"] = [
    """
Greedy is right when every decision is independent: part 1's total is a sum of per-stage
terms. Transit adds a term that depends on two neighbouring choices, so the cheapest factory
in one stage can force expensive transit later (test 2: `[1, 0]` is cheapest in stage 1, but
everything after it is at 10). Say it in those words, show the counterexample, then propose
the brute force for three stages (the prompt asks for that), and the DP once stages are
unbounded: "the best way to end at factory k only depends on the best ways to end at each
factory of the previous stage". Interviewers in the report valued that readable progression
over jumping straight to the optimum.
""",
    """
Run the part 3 DP forwards (prefix: best cost of stages 0..i ending at each factory of stage
i) and backwards (suffix: best cost of stages i..n-1 starting at each factory of stage i).
Skipping stage s then joins `prefix[s-1]` and `suffix[s+1]` with one transit term, which is
O(m²) per s. Total O(n·m²), the same as one DP, instead of O(n²·m²) for n reruns. It's the
same "remove one element" trick as product of array except self, or the best subarray after
deleting one element.
""",
    """
Yes. `min_j(best[j] + |p_j - q|)` is a **distance transform** of the previous row. Sort the
factories of both stages by position; sweeping left to right, keep
`min(best[j] - p_j)` over factories at or left of q, which gives the best `best[j] + q - p_j`;
sweep right to left with `min(best[j] + p_j)` for the other side. Each stage then costs
O(m log m) for sorting (or O(m) if positions are kept sorted), so the DP is O(n·m log m). The
"two smallest values of the previous row" trick from some write-ups only applies when transit
doesn't depend on positions (or for the different "no two consecutive stages in the same
column" problem); here it would be wrong.
""",
]
FACTORY["editorial"] = EDITORIALS["stripe-factory-cost"]
FACTORY["discussion_answers"] = DISCUSSION_ANSWERS["stripe-factory-cost"]

# ============================================================ URL compression
URL = {
    "id": "stripe-url-compression",
    "title": "URL Segment Compression",
    "difficulty": "Easy",
    "category": CATEGORY,
    "stage": "Onsite coding",
    "tags": ["strings", "parsing"],
    "entry": "compress",
    "mode": "script",
    "target_minutes": 35,
    "timeout": 30,
    "description": """
*A Stripe onsite coding question reported in 2026, in two parts. A third part exists, but
candidates were told to skip it and spend the time on tests and refactoring instead; the
interviewer praised that.*

A string is made of **major parts** separated by `/`, each made of **minor parts** separated
by `.`, for example `abcd/erfgsh/google.com.abc`.

To compress a part, keep its first and last characters and replace everything between them
with the **number** of characters removed: `google` becomes `g4e`, `com` becomes `c1m`.

Every minor part has at least 2 characters, and there are no empty parts (no leading `/` or
`..`). *Ask about one-character parts in the interview: `len - 2` would be negative.*
""",
    "parts": [
        {
            "title": "Compress every part",
            "description": """
```python
def compress(s: str) -> str: ...
```

Compress every minor part and keep the separators.

```python
compress("abcd/erfgsh/google.com.abc")  ->  "a2d/e4h/g4e.c1m.a1c"
```
""",
        },
        {
            "title": "At most m minor parts",
            "description": """
```python
def compress_bounded(s: str, m: int) -> str: ...
```

`m >= 1`. A major part with **at most `m`** minor parts is compressed as in part 1. One with
**more** keeps its first `m - 1` minor parts (compressed as in part 1), then joins all the
remaining minor parts' **original** characters (dots dropped) into one, compressed with the
same rule. So the result has exactly `m` minor parts.

```python
compress_bounded("abcd/erfgsh/google.com.abc", 2)  ->  "a2d/e4h/g4e.c4c"    com + abc -> comabc
compress_bounded("abcd/erfgsh/google.com.abc", 1)  ->  "a2d/e4h/g10c"       googlecomabc, 12 letters
compress_bounded("abcd/erfgsh/google.com.abc", 5)  ->  "a2d/e4h/g4e.c1m.a1c"
```
""",
        },
    ],
    "discussion": [
        "How would you handle a minor part of length 1, or empty parts, and why does the choice depend on who reads the output?",
        "The input arrives as a character stream. Which part can you compute in one pass with O(1) memory, and which can't you?",
        "With the third part skipped, what tests and refactors would you show in the remaining time?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `s.split("/")` and `"/".join(parts)` are the two halves of the job; Python's `split` takes
  a plain string, not a regex, so `.` needs no escaping (unlike Java's `split("\\\\.")`).
- `w[0]`, `w[-1]` and `len(w) - 2`: negative indexes count from the end.
- `f"{w[0]}{len(w) - 2}{w[-1]}"` builds the token; a multi-digit count needs nothing special.
- `minors[:m - 1]` and `minors[m - 1:]` split a list in two; `m - 1 == 0` gives `[]` and the
  whole list.
""",
    "starter": '''def compress(s: str) -> str:
    pass


def compress_bounded(s: str, m: int) -> str:
    pass
''',
    "solution": URL_SOLUTION,
    "tests": [
        T(1, 'result = compress("abcd/erfgsh/google.com.abc")', "a2d/e4h/g4e.c1m.a1c", label="example"),
        T(1, 'result = [compress("ab"), compress("abc"), compress("ab.cd/ef"), compress("stripe.com")]',
          ["a0b", "a1c", "a0b.c0d/e0f", "s4e.c1m"], label="two-letter parts; one major; one minor each"),
        T(1, 'result = compress("internationalization/a" + "x" * 120 + "z.io")',
          "i18n/a120z.i0o", label="multi-digit counts"),
        T(1, textwrap.dedent("""
            s = "/".join(".".join("seg" + str(i) * 5 for i in range(10)) for _ in range(2000))
            out = compress(s)
            result = [len(out.split("/")), out.split("/")[0].split(".")[:2]]
        """), [2000, ["s60", "s61"]], label="20,000 parts", time_limit_ms=3000),
        T(2, textwrap.dedent("""
            s = "abcd/erfgsh/google.com.abc"
            result = [compress_bounded(s, 2), compress_bounded(s, 1), compress_bounded(s, 5)]
        """), ["a2d/e4h/g4e.c4c", "a2d/e4h/g10c", "a2d/e4h/g4e.c1m.a1c"], label="examples"),
        T(2, 'result = [compress_bounded("aa.bb.cc", 3), compress_bounded("aa.bb.cc", 2), compress_bounded("ab.cd.ef.gh", 2)]',
          ["a0a.b0b.c0c", "a0a.b2c", "a0b.c4h"], label="exactly m parts; one over; several folded"),
        T(2, 'result = [compress_bounded("abc/de.fg.hi/jklmn", 1), compress_bounded("xw.yz", 1)]',
          ["a1c/d4i/j3n", "x2z"], label="each major part decided separately; m = 1"),
        T(2, 'result = compress_bounded("www.example.co.uk/path/to.file.tar.gz", 2)',
          "w1w.e9k/p2h/t0o.f7z", label="folding uses the original letters, not the compressed ones"),
    ],
}

EDITORIALS["stripe-url-compression"] = [
    """
**What this part adds:** compress each dot-separated part, keeping both kinds of separator.

**How to spot it:** **split, map, join**, twice: `/` then `.`. One helper,
`compress_word(w) = f"{w[0]}{len(w) - 2}{w[-1]}"`, does the real work.

**Brute force:** none worth naming; a character-by-character state machine works but is the over-built version for this part (it's the streaming answer in the discussion).

**Idea:** split on `/`, split each major on `.`, compress each minor with the helper, and
join back in the same order.

**Walkthrough** `google.com.abc`:

```text
google -> g + 4 + e = g4e
com    -> c + 1 + m = c1m
abc    -> a + 1 + c = a1c        joined: g4e.c1m.a1c
```

**Steps:**

1. `majors = s.split("/")`, and for each `major.split(".")`.
2. Map every minor through `compress_word` and join with `.`, then the majors with `/`.

**Complexity:** O(n).

**Pitfalls:**

- Building the count one digit at a time and getting `i1 8n` wrong: `str(18)` handles it.
- Splitting on `.` first: loses which minors belong to which major.
""",
    """
**What this part adds:** a major part with more than m minors keeps m - 1 of them and folds
the rest into one.

**Idea:** keep the minors list from the split. If `len(minors) <= m`, part 1. Otherwise
compress `minors[:m - 1]` one by one and `"".join(minors[m - 1:])` as a single word, so the
helper is reused as is.

**Walkthrough** `google.com.abc` with m = 2:

```text
3 minors > 2:  keep google -> g4e;  fold com + abc = comabc -> c4c     -> g4e.c4c
m = 1:         keep nothing;        fold googlecomabc (12) -> g10c
```

**Complexity:** O(n).

**Pitfalls:**

- Folding the compressed tokens (`c1m` + `a1c`) instead of the original letters.
- Keeping `m` parts and then folding the rest: the result would have m + 1 parts.
- m = 1: `minors[:0]` is empty, so the join must not leave a leading `.`.

**Follow-ups:** one-character and empty parts (see the discussion); streaming input; decoding is impossible (the middle letters are gone), so ask what the output is for.
""",
]

DISCUSSION_ANSWERS["stripe-url-compression"] = [
    """
`len(w) - 2` is -1 for one character, so decide explicitly:

- **Pass it through unchanged** (`a`): readable, but the output no longer has the
  first-count-last shape.
- **Clamp to zero** (`a0a`): uniform, but `a0a` would also be the compression of `aa`, so it
  can't be decoded unambiguously.
- **Reject the input** with `ValueError`: right if the format is a contract.

Empty parts (`a//b`, a leading `/`) have no first character at all: skip them, keep them
empty, or reject. If something downstream parses the output, its rules decide; if it's for
people (a shortened log line), passing through is friendliest. Ask, then write a test for the
choice.
""",
    """
Part 1 streams: for the current minor part keep its first character, its last character and
a count; at each `.` or `/` (and at the end) emit `first + str(count - 2) + last` and the
separator. That's O(1) memory besides the output.

Part 2 doesn't stream in one pass with O(1) memory: you can't tell whether the m-th minor part
stands alone or starts a fold until you see whether another `.` follows before the next `/`.
Buffer the current major part's minors (at least from the (m-1)-th on), or keep running
first/last/count for the "tail so far" alongside the separate parts, and decide at the `/`.
The tail's first character is the first character of minor m - 1 and its count is the total
length minus 2, so even then you only need the m - 1 compressed heads plus three values.
""",
    """
Tests: a table with the given examples; two-character parts (`a0b`); a count of 10 or more;
a major part with exactly m minors (unchanged) and with m + 1 (fold two); m = 1; several major
parts where only some fold; and the one-character case once you've agreed the rule.

Refactors: one `compress_word` helper used by both functions; `compress` written as
`compress_bounded(s, infinity)` or both sharing a `compress_major(minors, m)`; names that say
major and minor; type hints and a docstring with the format. Then mention what you'd do with
more time (input validation, streaming) without starting it.
""",
]
URL["editorial"] = EDITORIALS["stripe-url-compression"]
URL["discussion_answers"] = DISCUSSION_ANSWERS["stripe-url-compression"]

# ============================================================ currency converter
CURRENCY = {
    "id": "stripe-currency-converter",
    "title": "Currency Exchange Rate Converter",
    "difficulty": "Medium",
    "category": CATEGORY,
    "stage": "Phone screen / onsite",
    "tags": ["graphs", "DFS", "hash map", "parsing"],
    "entry": "CurrencyConverter",
    "mode": "script",
    "target_minutes": 50,
    "timeout": 30,
    "description": """
*A Stripe question from a 2025 report (phone screen and onsite coding), in three parts.*

A payments platform converts money between currencies. Rates arrive as one string of
comma-separated `FROM:TO:RATE` entries, each meaning **1 unit of FROM = RATE units of TO**:

```python
"USD:EUR:0.85,EUR:GBP:0.88,USD:JPY:110"
```

```python
class CurrencyConverter:
    def __init__(self, rates: str): ...
```

- The empty string means no rates. Entries may have spaces around them. If the same
  `FROM:TO` pair is listed twice, the later rate wins.
- A rate listed as `A:B` also gives `B -> A` as `1 / rate`, unless `B:A` is listed itself
  (then the listed one is used).
- Converting a currency to itself is `1.0`, even for a currency not in the list.
- Each method returns a `float`, or `None` when no conversion is possible.

*The prompt calls the method `getRate`; the Python names here are snake_case. The source
splits the last part in two ("best rate" and "any path length"), but its own best-rate example
already needs a three-step path, so they're one part here.*
""",
    "parts": [
        {
            "title": "Direct rates",
            "description": """
```python
def get_rate(self, source: str, target: str) -> float | None: ...
```

Use only a listed rate or its reverse.

```python
c = CurrencyConverter("USD:EUR:0.85,EUR:GBP:0.88,USD:JPY:110")
c.get_rate("USD", "EUR")  ->  0.85
c.get_rate("EUR", "USD")  ->  1.1764705882352942     1 / 0.85
c.get_rate("USD", "GBP")  ->  None                   no listed rate either way
```
""",
        },
        {
            "title": "One currency in between",
            "description": """
```python
def get_rate_one_hop(self, source: str, target: str) -> float | None: ...
```

Like `get_rate`, but when there is no direct rate, convert through **exactly one** other
currency: `rate(source -> middle) * rate(middle -> target)`, each step direct or reversed. If
several middle currencies work, return the **highest** result. A direct rate, when there is
one, is returned as is.

```python
c.get_rate_one_hop("USD", "GBP")  ->  0.748     0.85 * 0.88
c.get_rate_one_hop("GBP", "JPY")  ->  None      needs two currencies in between
```
""",
        },
        {
            "title": "Best rate over any path",
            "description": """
```python
def get_best_rate(self, source: str, target: str) -> float | None: ...
```

Now allow any number of currencies in between, each used **at most once** per path, and return
the **highest** rate over all paths (a direct rate competes with the others).

```python
c = CurrencyConverter("USD:EUR:0.85,USD:GBP:0.75,EUR:GBP:0.88,GBP:CAD:1.7,EUR:CAD:1.45")
c.get_best_rate("USD", "CAD")  ->  1.275
#   USD -> GBP -> CAD          0.75 * 1.7         = 1.275   (best)
#   USD -> EUR -> GBP -> CAD   0.85 * 0.88 * 1.7  = 1.2716
#   USD -> EUR -> CAD          0.85 * 1.45        = 1.2325

c = CurrencyConverter("USD:EUR:0.85,EUR:GBP:0.88,GBP:JPY:150,JPY:AUD:0.012")
c.get_best_rate("USD", "AUD")  ->  1.3464    (to floating-point precision)
c.get_best_rate("AUD", "USD")  ->  1 / 1.3464
```
""",
        },
    ],
    "discussion": [
        "What is arbitrage in this graph, how would you detect it, and why does it matter for 'best rate'?",
        "Rates are floats. Where does precision bite, and what would you use instead for money?",
        "Rates change every second and there are millions of conversion requests. How would you serve them?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `rates.setdefault(a, {})[b] = rate` builds a nested dict in one line (Java's
  `computeIfAbsent(a, k -> new HashMap<>()).put(b, rate)`).
- `filter(None, parts)` drops empty strings, e.g. from `"".split(",")`, which is `[""]`.
- A nested function can update an outer variable with `nonlocal best`.
- `float("0.85")` parses; compare floats with `math.isclose(a, b)` in your own tests, never
  `==` after arithmetic.
- `set - {a, b}` removes elements without changing the original set.
""",
    "starter": '''class CurrencyConverter:
    def __init__(self, rates: str):
        pass

    def get_rate(self, source: str, target: str) -> float | None:
        pass

    def get_rate_one_hop(self, source: str, target: str) -> float | None:
        pass

    def get_best_rate(self, source: str, target: str) -> float | None:
        pass
''',
    "solution": CURRENCY_SOLUTION,
    "tests": [
        T(1, textwrap.dedent("""
            c = CurrencyConverter("USD:EUR:0.85,EUR:GBP:0.88,USD:JPY:110")
            result = [c.get_rate("USD", "EUR"), round(c.get_rate("EUR", "USD"), 9), c.get_rate("USD", "GBP")]
        """), [0.85, round(1 / 0.85, 9), None], label="examples"),
        T(1, textwrap.dedent("""
            c = CurrencyConverter("USD:EUR:0.85")
            result = [c.get_rate("USD", "USD"), c.get_rate("XYZ", "XYZ"), c.get_rate("USD", "XYZ"), c.get_rate("XYZ", "USD")]
        """), [1.0, 1.0, None, None], label="same currency; unknown currencies"),
        T(1, textwrap.dedent("""
            c = CurrencyConverter(" USD:EUR:0.80 , EUR:USD:1.30 ,USD:EUR:0.90")
            result = [c.get_rate("USD", "EUR"), c.get_rate("EUR", "USD"), CurrencyConverter("").get_rate("USD", "EUR")]
        """), [0.9, 1.3, None], label="spaces; a later duplicate wins; a listed reverse is used as listed; no rates"),
        T(2, textwrap.dedent("""
            c = CurrencyConverter("USD:EUR:0.85,EUR:GBP:0.88,USD:JPY:110")
            result = [round(c.get_rate_one_hop("USD", "GBP"), 9), c.get_rate_one_hop("GBP", "JPY"), c.get_rate_one_hop("USD", "EUR")]
        """), [0.748, None, 0.85], label="examples; a direct rate is returned as is"),
        T(2, textwrap.dedent("""
            c = CurrencyConverter("USD:EUR:0.85,EUR:GBP:0.88,USD:JPY:110")
            result = [round(c.get_rate_one_hop("GBP", "USD"), 9), round(c.get_rate_one_hop("JPY", "EUR"), 9)]
        """), [round(1 / 0.748, 9), round(0.85 / 110, 9)], label="reversed steps"),
        T(2, textwrap.dedent("""
            c = CurrencyConverter("A:X:2,X:B:3,A:Y:4,Y:B:1,A:Z:1,B:Z:1")
            result = [c.get_rate_one_hop("A", "B"), c.get_rate("A", "B")]
        """), [6.0, None], label="several middle currencies: the highest wins"),
        T(3, textwrap.dedent("""
            c = CurrencyConverter("USD:EUR:0.85,USD:GBP:0.75,EUR:GBP:0.88,GBP:CAD:1.7,EUR:CAD:1.45")
            result = round(c.get_best_rate("USD", "CAD"), 9)
        """), 1.275, label="example: best of several paths"),
        T(3, textwrap.dedent("""
            c = CurrencyConverter("USD:EUR:0.85,EUR:GBP:0.88,GBP:JPY:150,JPY:AUD:0.012")
            result = [round(c.get_best_rate("USD", "AUD"), 9), round(c.get_best_rate("AUD", "USD"), 9)]
        """), [1.3464, round(1 / 1.3464, 9)], label="example: a four-step chain, and back"),
        T(3, textwrap.dedent("""
            c = CurrencyConverter("A:B:1,B:C:2,C:A:1,D:E:5")
            result = [c.get_best_rate("A", "C"), c.get_best_rate("A", "D"), c.get_best_rate("A", "A"), c.get_best_rate("Q", "A")]
        """), [2.0, None, 1.0, None], label="a cycle doesn't loop; disconnected; same; unknown"),
        T(3, textwrap.dedent("""
            c = CurrencyConverter("A:B:1,B:C:1,A:C:0.5")
            result = [c.get_best_rate("A", "C"), c.get_rate_one_hop("A", "C")]
        """), [1.0, 0.5], label="a longer path beats a direct rate (but not in get_rate_one_hop)"),
        T(3, textwrap.dedent("""
            names = [f"C{i}" for i in range(8)]
            entries = [f"{a}:{b}:{1 + ((i * 7 + j * 3) % 10) / 10}" for i, a in enumerate(names) for j, b in enumerate(names) if i < j]
            c = CurrencyConverter(",".join(entries))
            result = c.get_best_rate("C0", "C7") >= c.get_rate("C0", "C7")
        """), True, label="8 currencies, every pair listed", time_limit_ms=8000),
    ],
}

EDITORIALS["stripe-currency-converter"] = [
    """
**What this part adds:** parse the rates and answer a direct or reversed lookup.

**How to spot it:** a **nested dict** `rates[from][to]` gives O(1) lookups; the reverse is a
second lookup with `1 / rate`.

**Brute force:** scan the list of entries on every query looking for the pair either way round: O(n) per lookup.

**Idea:** split on commas, skip empty entries, split each on `:`, store floats. `get_rate`:
same currency is 1.0; listed forward wins; else listed backward as a reciprocal; else `None`.

**Walkthrough** `get_rate("EUR", "USD")`: `rates["EUR"]` has no `USD`; `rates["USD"]["EUR"]`
is 0.85, so return `1 / 0.85 = 1.1765`.

**Steps:**

1. Parse: `rates.setdefault(source, {})[target] = float(rate)` for each non-empty entry.
2. `get_rate`: 1.0 for the same currency; the listed rate; else `1 / rate` of the listed reverse; else `None`.

**Complexity:** O(n) to parse, O(1) per lookup.

**Pitfalls:**

- Storing both directions in one dict at parse time, then letting a reciprocal overwrite a
  listed rate (`EUR:USD:1.30` must stay 1.30).
- `"".split(",")` is `[""]`: an empty string must not crash.
- Returning `-1` instead of `None`: follow the contract you agreed.
""",
    """
**What this part adds:** when there's no direct rate, go through one middle currency.

**Idea:** collect all currencies at parse time. For each middle currency other than the two
ends, multiply `get_rate(source, middle)` and `get_rate(middle, target)` when both exist, and
keep the maximum.

**Walkthrough** `USD -> GBP`: no direct rate; middle EUR gives `0.85 * 0.88 = 0.748`; middle
JPY gives nothing (no JPY-GBP rate). Return 0.748.

**Complexity:** O(C) per query, C currencies.

**Pitfalls:**

- Returning the first middle found: with several, the highest is the useful answer (ask, and
  state your choice).
- Using a middle equal to the source or target (a rate to itself is 1.0, which would just
  repeat the direct check).
""",
    """
**What this part adds:** paths of any length, the best product over all of them.

**How to spot it:** currencies are nodes, rates are weighted edges both ways, and the path
value is a **product**. Find the maximum over simple paths: **DFS with a visited set**
(backtracking), since a currency is used at most once.

**Idea:** `dfs(current, rate_so_far, visited)`: at the target, update the best; otherwise try
every unvisited neighbour with `rate_so_far * edge`, and un-visit on the way back.

**Walkthrough** `USD -> CAD`:

```text
USD -> EUR (0.85) -> CAD (1.45)            1.2325
USD -> EUR (0.85) -> GBP (0.88) -> CAD     1.2716
USD -> GBP (0.75) -> CAD (1.7)             1.275    best
USD -> GBP (0.75) -> EUR (1/0.88) -> CAD   1.2358
```

**Complexity:** exponential in the worst case (all simple paths), fine for a handful of
currencies. Without arbitrage, `-log(rate)` turns it into a shortest path (Bellman-Ford).

**Pitfalls:**

- Plain BFS with one global visited set: the first time a node is reached may not be on the
  best path.
- Forgetting reverse edges: AUD -> USD needs every edge reversed.
- Comparing floats with `==` in your own checks; round or use `math.isclose`.

**Follow-ups:** arbitrage detection with Bellman-Ford on `-log(rate)`; `Decimal` or scaled integers for money; precomputing rates to a base currency so each query is O(1); fees per conversion step.
""",
]

DISCUSSION_ANSWERS["stripe-currency-converter"] = [
    """
Arbitrage is a cycle whose rates multiply to more than 1: start with 1 USD, go around, end
with more. With such a cycle, "best rate over any walk" is unbounded, which is why the part 3
version only allows each currency once per path. To detect it, take edge weights
`-log(rate)`: a product above 1 becomes a negative sum, so arbitrage is a **negative cycle**,
which Bellman-Ford finds (relax all edges V - 1 times; if an edge still improves on pass V,
there's a negative cycle). Without negative cycles, Bellman-Ford also gives the best rate in
O(V·E) instead of enumerating paths. In practice rates come from one consistent source and
fees make real arbitrage rare, but a detector is a good sanity check on the data.
""",
    """
`0.85 * 0.88` is not exactly 0.748 in binary floating point, and errors compound along long
paths and through reciprocals (`1 / 0.85`). For displaying a rate that's fine; for money it
isn't. Use `decimal.Decimal` for amounts and rates with an explicit precision and rounding
mode, or keep amounts in integer minor units (cents) and rates as scaled integers
(rate × 10^8). Round once, at the end, with the currency's number of decimals (JPY has 0,
most have 2, some 3), and decide the rounding mode (banker's or half-up) with finance. In
tests, compare with `math.isclose` or after rounding.
""",
    """
Don't search per request. Rates update every second, conversions happen millions of times, so
precompute: keep each currency's rate to one base currency (USD) from the latest feed, and
convert any A to B as `rate(A -> USD) * rate(USD -> B)`, O(1). If you need best paths, rerun
the graph computation when the feed updates (a few hundred currencies is small), and publish
an immutable snapshot with a version and timestamp; requests read the current snapshot.
Reject or flag rates older than a TTL, record the snapshot version on every conversion so a
charge can be explained later, and cache popular pairs at the edge. Quotes shown to a user
should be locked for a short time so the price doesn't change between quote and payment.
""",
]
CURRENCY["editorial"] = EDITORIALS["stripe-currency-converter"]
CURRENCY["discussion_answers"] = DISCUSSION_ANSWERS["stripe-currency-converter"]

# ============================================================ worker task assignment
WORKERS_DATA = '''TASKS = [
    {"id": "task1", "duration": 5},
    {"id": "task2", "duration": 3},
    {"id": "task3", "duration": 7},
    {"id": "task4", "duration": 2},
    {"id": "task5", "duration": 4},
]
SKILLED = [
    {"name": "alice", "specialty": "billing"},
    {"name": "bob", "specialty": "technical"},
    {"name": "charlie", "specialty": "billing"},
    {"name": "diana", "specialty": "technical"},
]
BILLING = [{"name": name, "specialty": "billing"} for name in ("alice", "bob", "charlie")]
ACCOUNTS = ["acme", "globex", "acme", "acme", "globex"]


def names(assignments):
    return [a["worker"] for a in assignments]
'''

WORKERS = {
    "id": "stripe-worker-assignment",
    "title": "Support Task Assignment",
    "difficulty": "Medium",
    "category": CATEGORY,
    "stage": "OA / onsite coding",
    "tags": ["greedy", "hash map", "simulation", "tie-breaking"],
    "entry": "assign_skilled_tasks",
    "mode": "script",
    "target_minutes": 50,
    "timeout": 30,
    "description": """
*A Stripe question from a 2025 report (online assessment and onsite coding), in four parts.
Each part adds one rule.*

A support platform hands tasks to workers. Tasks arrive in order, each
`{"id": str, "duration": int, ...}`, and are assigned one at a time. The result is a list of
`{"taskId": ..., "worker": ...}` in task order.

**Workload** is the total duration of the tasks a worker has been given so far. Ties are
always broken by the worker's position in the `workers` list (earlier wins).
""",
    "parts": [
        {
            "title": "Least busy worker",
            "description": """
```python
def assign_tasks(workers: list[str], tasks: list[dict]) -> list[dict]: ...
```

Give each task to the worker with the **lowest workload**, then add its duration to theirs.
With no workers, return `[]`.

```python
assign_tasks(["alice", "bob", "charlie"], TASKS)   # durations 5, 3, 7, 2, 4
->  alice (all 0), bob (0), charlie (0), bob (3 is lowest), alice (alice and bob at 5)
```
""",
        },
        {
            "title": "Skills",
            "description": """
Workers now have a specialty, and each task lists the specialties that can handle it.

```python
def assign_skilled_tasks(workers: list[dict], tasks: list[dict],
                         offline_events: list[dict] | None = None) -> list[dict]: ...
```

`workers` are `{"name": ..., "specialty": ...}`; tasks gain `"requiredSpecialties": [...]`. A
worker is **eligible** when their specialty is **any one** of the task's required specialties.
Among eligible workers, pick the lowest workload (ties by list position). A task with no
eligible worker is **skipped**: it doesn't appear in the result. (`offline_events` is for
part 4.)

```text
SKILLED = alice billing, bob technical, charlie billing, diana technical
task1 billing        -> alice     (alice 0, charlie 0)
task2 technical      -> bob       (bob 0, diana 0)
task3 billing, tech  -> charlie   (everyone eligible; charlie and diana at 0, charlie first)
task4 billing        -> alice     (alice 5, charlie 7)
task5 technical      -> diana     (bob 3, diana 0)
```
""",
        },
        {
            "title": "Account affinity",
            "description": """
Tasks may carry an `"accountId"`. Customers prefer to keep talking to the same person:

1. Find the eligible workers (as in part 2).
2. Of those, the ones who have **already been assigned a task for this account** go first:
   pick the lowest workload among them.
3. If none of the eligible workers has, pick from all eligible workers as before.

A task without `accountId` has no affinity. Being familiar with an account never makes a
worker eligible: the skill comes first.

```text
three billing workers; accounts acme, globex, acme, acme, globex
task1 acme    -> alice   (nobody knows acme; all at 0)
task2 globex  -> bob     (nobody knows globex; bob and charlie at 0)
task3 acme    -> alice   (alice knows acme, even though charlie is at 0)
task4 acme    -> alice
task5 globex  -> bob
```
""",
        },
        {
            "title": "Workers going offline",
            "description": """
`offline_events` is a list of `{"worker": name, "afterTaskIndex": i}`: the worker goes
offline **right after the task at index `i` of `tasks`** has been handled (0-based, whether or
not that task was assigned) and gets no further tasks. Their workload and account history
stay, but they're no longer eligible. Events for indexes past the end do nothing.

```text
same input as part 3, offline_events = [{"worker": "alice", "afterTaskIndex": 2}]
task1 -> alice, task2 -> bob, task3 -> alice, (alice goes offline)
task4 acme    -> charlie  (alice is gone; bob 3, charlie 0)
task5 globex  -> bob
```
""",
        },
    ],
    "discussion": [
        "Finding the least busy worker scans everyone for every task. When would you use a heap instead, and what makes the heap harder once skills and affinity arrive?",
        "Affinity can pile every task for a big account onto one worker. How would you limit that?",
        "Workers come back online, and tasks have real start and end times. What changes in the model?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `min(candidates, key=lambda n: (load[n], order[n]))` picks by workload, then list
  position: tuples compare element by element.
- `min` already returns the **first** of equal elements, so `min(workers, key=load.get)` is
  enough when the candidates are in list order.
- `{w["name"]: i for i, w in enumerate(workers)}` gives each worker's position.
- `task.get("accountId")` is `None` when the key is missing; `dict.setdefault(k, []).append(v)`
  groups the offline events by index.
- `familiar or eligible` picks the first non-empty list.
""",
    "starter": '''def assign_tasks(workers: list[str], tasks: list[dict]) -> list[dict]:
    pass


def assign_skilled_tasks(workers: list[dict], tasks: list[dict], offline_events: list[dict] | None = None) -> list[dict]:
    pass
''',
    "solution": WORKERS_SOLUTION,
    "tests": [
        T(1, WORKERS_DATA + 'result = assign_tasks(["alice", "bob", "charlie"], TASKS)', [
            {"taskId": "task1", "worker": "alice"}, {"taskId": "task2", "worker": "bob"},
            {"taskId": "task3", "worker": "charlie"}, {"taskId": "task4", "worker": "bob"},
            {"taskId": "task5", "worker": "alice"},
        ], label="example"),
        T(1, WORKERS_DATA + 'result = [assign_tasks([], TASKS), assign_tasks(["solo"], TASKS[:2]), assign_tasks(["a", "b"], [])]',
          [[], [{"taskId": "task1", "worker": "solo"}, {"taskId": "task2", "worker": "solo"}], []],
          label="no workers; one worker; no tasks"),
        T(1, textwrap.dedent("""
            tasks = [{"id": f"t{i}", "duration": d} for i, d in enumerate([0, 0, 4, 1, 1, 0])]
            result = [a["worker"] for a in assign_tasks(["x", "y"], tasks)]
        """), ["x", "x", "x", "y", "y", "y"],
          label="zero-length tasks change nothing; ties by list order"),
        T(1, textwrap.dedent("""
            workers = [f"w{i}" for i in range(200)]
            tasks = [{"id": str(i), "duration": (i * 7) % 13 + 1} for i in range(5000)]
            out = assign_tasks(workers, tasks)
            result = [len(out), out[0]["worker"], out[199]["worker"]]
        """), [5000, "w0", "w199"], label="200 workers, 5,000 tasks", time_limit_ms=4000),
        T(2, WORKERS_DATA + textwrap.dedent("""
            needs = [["billing"], ["technical"], ["billing", "technical"], ["billing"], ["technical"]]
            tasks = [dict(t, requiredSpecialties=n) for t, n in zip(TASKS, needs)]
            result = names(assign_skilled_tasks(SKILLED, tasks))
        """), ["alice", "bob", "charlie", "alice", "diana"], label="example"),
        T(2, WORKERS_DATA + textwrap.dedent("""
            tasks = [{"id": "a", "duration": 2, "requiredSpecialties": ["legal"]},
                     {"id": "b", "duration": 2, "requiredSpecialties": ["technical"]},
                     {"id": "c", "duration": 2, "requiredSpecialties": []}]
            result = assign_skilled_tasks(SKILLED, tasks)
        """), [{"taskId": "b", "worker": "bob"}], label="a task nobody can do is skipped"),
        T(2, textwrap.dedent("""
            workers = [{"name": "p", "specialty": "x"}, {"name": "q", "specialty": "y"}]
            tasks = [{"id": str(i), "duration": 1, "requiredSpecialties": ["y", "x", "y"]} for i in range(4)]
            result = [a["worker"] for a in assign_skilled_tasks(workers, tasks)]
        """), ["p", "q", "p", "q"], label="ties go to list order, not the order of required specialties"),
        T(3, WORKERS_DATA + textwrap.dedent("""
            tasks = [dict(t, requiredSpecialties=["billing"], accountId=a) for t, a in zip(TASKS, ACCOUNTS)]
            result = names(assign_skilled_tasks(BILLING, tasks))
        """), ["alice", "bob", "alice", "alice", "bob"], label="example"),
        T(3, textwrap.dedent("""
            workers = [{"name": "ann", "specialty": "billing"}, {"name": "ben", "specialty": "technical"},
                       {"name": "cat", "specialty": "technical"}]
            tasks = [
                {"id": "1", "duration": 1, "requiredSpecialties": ["billing"], "accountId": "acme"},
                {"id": "2", "duration": 1, "requiredSpecialties": ["technical"], "accountId": "acme"},
                {"id": "3", "duration": 9, "requiredSpecialties": ["technical"], "accountId": "acme"},
                {"id": "4", "duration": 1, "requiredSpecialties": ["technical"], "accountId": "zeta"},
            ]
            result = [a["worker"] for a in assign_skilled_tasks(workers, tasks)]
        """), ["ann", "ben", "ben", "cat"], label="history without the skill doesn't count; history beats workload"),
        T(3, textwrap.dedent("""
            workers = [{"name": n, "specialty": "s"} for n in ("a", "b", "c")]
            tasks = [{"id": "1", "duration": 5, "requiredSpecialties": ["s"], "accountId": "k"},
                     {"id": "2", "duration": 1, "requiredSpecialties": ["s"], "accountId": "j"},
                     {"id": "3", "duration": 1, "requiredSpecialties": ["s"], "accountId": "j"},
                     {"id": "4", "duration": 1, "requiredSpecialties": ["s"]},
                     {"id": "5", "duration": 1, "requiredSpecialties": ["s"], "accountId": "k"}]
            out = assign_skilled_tasks(workers, tasks)
            tasks[2]["accountId"] = "k"
            out2 = assign_skilled_tasks(workers, tasks)
            result = [[a["worker"] for a in out], [a["worker"] for a in out2]]
        """), [["a", "b", "b", "c", "a"], ["a", "b", "a", "c", "a"]],
          label="no accountId means no affinity; several familiar workers"),
        T(4, WORKERS_DATA + textwrap.dedent("""
            tasks = [dict(t, requiredSpecialties=["billing"], accountId=a) for t, a in zip(TASKS, ACCOUNTS)]
            result = names(assign_skilled_tasks(BILLING, tasks, [{"worker": "alice", "afterTaskIndex": 2}]))
        """), ["alice", "bob", "alice", "charlie", "bob"], label="example"),
        T(4, textwrap.dedent("""
            workers = [{"name": n, "specialty": "s"} for n in ("a", "b")]
            tasks = [{"id": "0", "duration": 1, "requiredSpecialties": ["nobody"]},
                     {"id": "1", "duration": 1, "requiredSpecialties": ["s"]},
                     {"id": "2", "duration": 1, "requiredSpecialties": ["s"]}]
            events = [{"worker": "a", "afterTaskIndex": 0}, {"worker": "b", "afterTaskIndex": 1}, {"worker": "a", "afterTaskIndex": 9}]
            result = assign_skilled_tasks(workers, tasks, events)
        """), [{"taskId": "1", "worker": "b"}], label="an event after a skipped task still applies; everyone offline"),
        T(4, WORKERS_DATA + textwrap.dedent("""
            tasks = [dict(t, requiredSpecialties=["billing"], accountId=a) for t, a in zip(TASKS, ACCOUNTS)]
            result = [names(assign_skilled_tasks(BILLING, tasks, [])), names(assign_skilled_tasks(BILLING, tasks, None))]
        """), [["alice", "bob", "alice", "alice", "bob"]] * 2, label="no events behaves like part 3"),
    ],
}

EDITORIALS["stripe-worker-assignment"] = [
    """
**What this part adds:** assign each task to the worker with the lowest running total.

**How to spot it:** **greedy load balancing** with a deterministic tie-break.

**Brute force:** re-sum each worker's assigned durations for every task: O(t²) overall instead of keeping a running total.

**Idea:** a dict of workloads; for each task `min(workers, key=load.get)` (min returns the
first of equal values, which is the list-order tie-break), record it, add the duration.

**Walkthrough** the example:

```text
task   loads before (a, b, c)   pick
1      0, 0, 0                  alice
2      5, 0, 0                  bob
3      5, 3, 0                  charlie
4      5, 3, 7                  bob
5      5, 5, 7                  alice
```

**Steps:**

1. `load = {w: 0 for w in workers}`.
2. For each task: `best = min(workers, key=lambda w: load[w])`, append `{"taskId": ..., "worker": best}`, add the duration.

**Complexity:** O(t·w); a heap of `(load, index, name)` makes it O(t log w).

**Pitfalls:**

- Breaking ties by name or by dict order of a set: use list position.
- `min([])` raises: no workers returns `[]`.
""",
    """
**What this part adds:** only workers with a matching specialty are candidates; tasks nobody
can do are skipped.

**Idea:** filter `workers` (kept in list order) by `specialty in set(required)`, then pick by
`(load, position)`.

**Walkthrough** task3 (`billing`, `technical`): all four eligible with loads 5, 3, 0, 0;
charlie and diana tie at 0 and charlie comes first.

**Complexity:** O(t·w).

**Pitfalls:**

- Building candidates from a set: loses the order, and the tie-break with it.
- Ordering candidates by the order of `requiredSpecialties`: the tie-break is the workers
  list.
- Appending an entry for a skipped task.
""",
    """
**What this part adds:** prefer eligible workers who already served this account.

**Idea:** keep `history[name] = set of accounts`. Split the eligible list into familiar and
the rest; pick from `familiar or eligible`. After assigning, add the account to the worker's
history.

**Walkthrough** task3 (acme): eligible alice 5, bob 3, charlie 0; familiar = [alice], so alice
gets it despite the higher load.

**Complexity:** O(t·w).

**Pitfalls:**

- Letting history make an unskilled worker eligible.
- Recording `None` as an account for tasks without one, then matching it later.
""",
    """
**What this part adds:** workers leave after a given task index.

**Idea:** group events by index; keep an `online` set and filter on it when choosing. After
handling task i (assigned or skipped), remove that index's workers.

**Walkthrough** the example: after task index 2 alice leaves; task4 (acme) has no familiar online worker,
so it goes to the least busy of bob (3) and charlie (0): charlie.

**Complexity:** O(t·w + e).

**Pitfalls:**

- Processing the event before the task at that index: "after" means after.
- Putting the removal after a `continue` for skipped tasks, so it never happens (a bug in a
  widely shared write-up of this problem).
- Clearing a worker's history or load when they go offline.

**Follow-ups:** a heap per specialty for large teams; workers coming back online; a cap on open tasks per worker; real start and end times (see the discussion).
""",
]

DISCUSSION_ANSWERS["stripe-worker-assignment"] = [
    """
For part 1 alone, a min-heap of `(load, index, name)` gives O(log w) per task: pop the best,
push it back with the new load. Once eligibility depends on the task, the global minimum may
be ineligible, so you'd keep **one heap per specialty** (a task with several specialties
compares the tops of its heaps) and use lazy deletion: when a worker's load changes or they go
offline, push a new entry and skip stale ones when popping (check the entry against the current
load and online set). Affinity adds yet another index (per account, a heap of familiar
workers). With tens of workers the linear scan is simpler and fast enough: say that, and
switch only if w is large.
""",
    """
Make affinity a preference, not a rule: only honour it while the familiar worker's load is
within some margin of the least busy eligible worker (say 1.5× or +60 minutes), or cap open
tasks per worker. Another option is a team of two or three workers per big account and
balancing inside the team. Measure what matters (resolution time, customer satisfaction,
per-worker queue length) to tune the margin, and make the rule explicit in the code so the
behaviour is predictable: `if familiar and load[best_familiar] <= load[best_any] + margin`.
""",
    """
Coming back online: replace the one-way event with intervals of availability, or events of
both kinds processed in order, and decide whether history survives (usually yes). Real
times: tasks get an arrival time and a duration, workers become busy until a time, and the
simulation becomes event-driven: a priority queue of "worker free at t" events, and tasks
wait in a queue when nobody eligible is free. Workload then means current queue or busy time
rather than a lifetime total, which also fixes the unfairness of counting old tasks forever.
""",
]
WORKERS["editorial"] = EDITORIALS["stripe-worker-assignment"]
WORKERS["discussion_answers"] = DISCUSSION_ANSWERS["stripe-worker-assignment"]

# ============================================================ merchant payout scheduler
PAYOUTS = {
    "id": "stripe-payout-scheduler",
    "title": "Merchant Payout Scheduler",
    "difficulty": "Medium",
    "category": CATEGORY,
    "stage": "Phone screen",
    "tags": ["scheduling", "money", "hash map", "sorting"],
    "entry": "schedule_merchant_payouts",
    "mode": "script",
    "target_minutes": 45,
    "timeout": 30,
    "description": """
*A Stripe phone-screen question first reported in November 2026, in three parts. Candidates
meeting it cold finished part 2 and could only describe part 3.*

Stripe pays merchants their money in batches called **payouts**, on a schedule. Each
transaction is `{"id": str, "amount": int, "day": int}`: `amount` in **cents** (never
negative), `day` a day number (0 or more).

Transactions paid out on the same day are combined: the payout's amount is their sum and it
lists their ids **in input order**. Amounts are returned in **dollars as text with two
decimals** (`1050` cents is `"10.50"`). Days with no transactions have no payout.

**The rule to get right:** a transaction goes into the next payout **strictly after** its
day. One that happens **on** a payout day waits for the following payout.

*The source leaves some boundaries open (see each part). The statement fixes them; in the
interview, ask before coding.*
""",
    "parts": [
        {
            "title": "One schedule",
            "description": """
```python
def schedule_payouts(transactions: list[dict], payout_interval: int) -> list[dict]: ...
```

Payouts happen on days `payout_interval`, `2 * payout_interval`, `3 * payout_interval`, ...
Return one `{"day": int, "amount": str, "transaction_ids": [...]}` per payout day, sorted by
day.

```python
transactions = [{"id": "t1", "amount": 1050, "day": 0},
                {"id": "t2", "amount": 200, "day": 7},
                {"id": "t3", "amount": 5, "day": 3}]
schedule_payouts(transactions, 7)
->  [{"day": 7, "amount": "10.55", "transaction_ids": ["t1", "t3"]},
     {"day": 14, "amount": "2.00", "transaction_ids": ["t2"]}]     t2 is on day 7, so it waits
```
""",
        },
        {
            "title": "A schedule per merchant",
            "description": """
```python
def schedule_merchant_payouts(transactions: list[dict], merchants: list[dict]) -> list[dict]: ...
```

Each transaction gains `"merchant"`. Each merchant is
`{"name": str, "first_payout": int, "payout_interval": int}` and is paid on days
`first_payout`, `first_payout + payout_interval`, ... Every transaction's merchant is in
`merchants`.

- A transaction goes to the merchant's first payout day strictly after its day; one before
  `first_payout` goes to `first_payout` (this version's choice).
- Group by **(merchant, day)**: different merchants are never combined.
- Return `{"day", "merchant", "amount", "transaction_ids"}`, sorted by day, then by merchant
  name (this version's choice).

```python
merchants = [{"name": "acme", "first_payout": 3, "payout_interval": 5},    # 3, 8, 13, ...
             {"name": "bolt", "first_payout": 2, "payout_interval": 2}]    # 2, 4, 6, 8, ...
transactions = [{"id": "a1", "amount": 500, "day": 1, "merchant": "acme"},
                {"id": "b1", "amount": 250, "day": 2, "merchant": "bolt"},
                {"id": "a2", "amount": 125, "day": 3, "merchant": "acme"},
                {"id": "b2", "amount": 100, "day": 7, "merchant": "bolt"}]
->  [{"day": 3, "merchant": "acme", "amount": "5.00", "transaction_ids": ["a1"]},
     {"day": 4, "merchant": "bolt", "amount": "2.50", "transaction_ids": ["b1"]},
     {"day": 8, "merchant": "acme", "amount": "1.25", "transaction_ids": ["a2"]},
     {"day": 8, "merchant": "bolt", "amount": "1.00", "transaction_ids": ["b2"]}]
```
""",
        },
        {
            "title": "Hold period",
            "description": """
Merchants may have `"hold_days"` (missing means 0). A transaction on day `d` may only be paid
on a payout day `p` with `p - d >= hold_days` (a payout exactly `hold_days` later is allowed;
this version's choice) and, as before, `p > d`. It goes to the **earliest** of the merchant's
payout days that satisfies both. Grouping and output are as in part 2.

```python
merchants = [{"name": "acme", "first_payout": 3, "payout_interval": 5, "hold_days": 4}]
transactions = [{"id": "a1", "amount": 500, "day": 1, "merchant": "acme"},    # 3 is too soon: 8
                {"id": "a2", "amount": 100, "day": 4, "merchant": "acme"}]    # 4 + 4 = 8: 8
->  [{"day": 8, "merchant": "acme", "amount": "6.00", "transaction_ids": ["a1", "a2"]}]
```
""",
        },
    ],
    "discussion": [
        "Why keep amounts in integer cents until the very end, and how do you format 5 cents correctly?",
        "How do you find the next payout day without looping day by day, and what are the off-by-one traps?",
        "Payouts can fail (a bank rejects them) and transactions can be refunded after they're scheduled. What would you add?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `divmod(cents, 100)` gives dollars and cents; `f"{dollars}.{cents:02d}"` pads `5` to `05`.
- `f"{cents / 100:.2f}"` goes through a float; fine for display at these sizes, but the
  integer version never rounds wrong.
- `-(-a // b)` is ceiling division for positive `b` (Python's `//` floors).
- A tuple key `(day, merchant)` sorts by day, then merchant: `sorted(groups.items())`.
- `m.get("hold_days", 0)` reads an optional field.
""",
    "starter": '''def schedule_payouts(transactions: list[dict], payout_interval: int) -> list[dict]:
    pass


def schedule_merchant_payouts(transactions: list[dict], merchants: list[dict]) -> list[dict]:
    pass
''',
    "solution": PAYOUTS_SOLUTION,
    "tests": [
        T(1, textwrap.dedent("""
            transactions = [{"id": "t1", "amount": 1050, "day": 0},
                            {"id": "t2", "amount": 200, "day": 7},
                            {"id": "t3", "amount": 5, "day": 3}]
            result = schedule_payouts(transactions, 7)
        """), [{"day": 7, "amount": "10.55", "transaction_ids": ["t1", "t3"]},
               {"day": 14, "amount": "2.00", "transaction_ids": ["t2"]}], label="example"),
        T(1, textwrap.dedent("""
            transactions = [{"id": "a", "amount": 1, "day": 6}, {"id": "b", "amount": 99, "day": 20},
                            {"id": "c", "amount": 0, "day": 2}, {"id": "d", "amount": 123456789, "day": 1}]
            result = [schedule_payouts(transactions, 1), schedule_payouts([], 5)]
        """), [[{"day": 2, "amount": "1234567.89", "transaction_ids": ["d"]},
                {"day": 3, "amount": "0.00", "transaction_ids": ["c"]},
                {"day": 7, "amount": "0.01", "transaction_ids": ["a"]},
                {"day": 21, "amount": "0.99", "transaction_ids": ["b"]}], []],
          label="interval 1: always the next day; cents formatting; no transactions"),
        T(1, textwrap.dedent("""
            transactions = [{"id": "x", "amount": 100, "day": 10}, {"id": "y", "amount": 100, "day": 9},
                            {"id": "z", "amount": 100, "day": 0}]
            result = schedule_payouts(transactions, 10)
        """), [{"day": 10, "amount": "2.00", "transaction_ids": ["y", "z"]},
               {"day": 20, "amount": "1.00", "transaction_ids": ["x"]}],
          label="day 9 makes the day-10 payout, day 10 waits; ids in input order"),
        T(1, textwrap.dedent("""
            transactions = [{"id": str(i), "amount": i, "day": i % 1000} for i in range(50000)]
            out = schedule_payouts(transactions, 30)
            result = [len(out), out[0]["day"], out[-1]["day"], len(out[0]["transaction_ids"])]
        """), [34, 30, 1020, 1500], label="50,000 transactions", time_limit_ms=3000),
        T(2, textwrap.dedent("""
            merchants = [{"name": "acme", "first_payout": 3, "payout_interval": 5},
                         {"name": "bolt", "first_payout": 2, "payout_interval": 2}]
            transactions = [{"id": "a1", "amount": 500, "day": 1, "merchant": "acme"},
                            {"id": "b1", "amount": 250, "day": 2, "merchant": "bolt"},
                            {"id": "a2", "amount": 125, "day": 3, "merchant": "acme"},
                            {"id": "b2", "amount": 100, "day": 7, "merchant": "bolt"}]
            result = schedule_merchant_payouts(transactions, merchants)
        """), [{"day": 3, "merchant": "acme", "amount": "5.00", "transaction_ids": ["a1"]},
               {"day": 4, "merchant": "bolt", "amount": "2.50", "transaction_ids": ["b1"]},
               {"day": 8, "merchant": "acme", "amount": "1.25", "transaction_ids": ["a2"]},
               {"day": 8, "merchant": "bolt", "amount": "1.00", "transaction_ids": ["b2"]}], label="example"),
        T(2, textwrap.dedent("""
            merchants = [{"name": "zed", "first_payout": 10, "payout_interval": 7},
                         {"name": "amy", "first_payout": 10, "payout_interval": 3}]
            transactions = [{"id": "z1", "amount": 1, "day": 0, "merchant": "zed"},
                            {"id": "a1", "amount": 2, "day": 9, "merchant": "amy"},
                            {"id": "z2", "amount": 3, "day": 10, "merchant": "zed"},
                            {"id": "a2", "amount": 4, "day": 10, "merchant": "amy"},
                            {"id": "z3", "amount": 5, "day": 16, "merchant": "zed"}]
            result = schedule_merchant_payouts(transactions, merchants)
        """), [{"day": 10, "merchant": "amy", "amount": "0.02", "transaction_ids": ["a1"]},
               {"day": 10, "merchant": "zed", "amount": "0.01", "transaction_ids": ["z1"]},
               {"day": 13, "merchant": "amy", "amount": "0.04", "transaction_ids": ["a2"]},
               {"day": 17, "merchant": "zed", "amount": "0.08", "transaction_ids": ["z2", "z3"]}],
          label="before first_payout; on a payout day; same day sorted by merchant name"),
        T(2, 'result = schedule_merchant_payouts([], [{"name": "m", "first_payout": 1, "payout_interval": 1}])', [],
          label="no transactions"),
        T(3, textwrap.dedent("""
            merchants = [{"name": "acme", "first_payout": 3, "payout_interval": 5, "hold_days": 4}]
            transactions = [{"id": "a1", "amount": 500, "day": 1, "merchant": "acme"},
                            {"id": "a2", "amount": 100, "day": 4, "merchant": "acme"}]
            result = schedule_merchant_payouts(transactions, merchants)
        """), [{"day": 8, "merchant": "acme", "amount": "6.00", "transaction_ids": ["a1", "a2"]}], label="example"),
        T(3, textwrap.dedent("""
            merchants = [{"name": "m", "first_payout": 0, "payout_interval": 1, "hold_days": 3},
                         {"name": "n", "first_payout": 5, "payout_interval": 10, "hold_days": 0},
                         {"name": "o", "first_payout": 5, "payout_interval": 10}]
            transactions = [{"id": "m1", "amount": 1, "day": 4, "merchant": "m"},
                            {"id": "n1", "amount": 1, "day": 5, "merchant": "n"},
                            {"id": "o1", "amount": 1, "day": 5, "merchant": "o"}]
            result = schedule_merchant_payouts(transactions, merchants)
        """), [{"day": 7, "merchant": "m", "amount": "0.01", "transaction_ids": ["m1"]},
               {"day": 15, "merchant": "n", "amount": "0.01", "transaction_ids": ["n1"]},
               {"day": 15, "merchant": "o", "amount": "0.01", "transaction_ids": ["o1"]}],
          label="exactly hold_days later is allowed; hold 0 and no hold behave like part 2"),
        T(3, textwrap.dedent("""
            merchants = [{"name": "m", "first_payout": 20, "payout_interval": 7, "hold_days": 30}]
            transactions = [{"id": "early", "amount": 10, "day": 0, "merchant": "m"},
                            {"id": "late", "amount": 10, "day": 14, "merchant": "m"}]
            result = schedule_merchant_payouts(transactions, merchants)
        """), [{"day": 34, "merchant": "m", "amount": "0.10", "transaction_ids": ["early"]},
               {"day": 48, "merchant": "m", "amount": "0.10", "transaction_ids": ["late"]}],
          label="a hold longer than the gap to first_payout skips payouts"),
        T(3, textwrap.dedent("""
            import random as _random
            rng = _random.Random(3)
            ok = True
            for _ in range(300):
                merchants = [{"name": f"m{k}", "first_payout": rng.randint(0, 9), "payout_interval": rng.randint(1, 6),
                              "hold_days": rng.randint(0, 8)} for k in range(3)]
                transactions = [{"id": f"t{i}", "amount": rng.randint(0, 999), "day": rng.randint(0, 30),
                                 "merchant": rng.choice(merchants)["name"]} for i in range(rng.randint(0, 12))]
                groups = {}
                for t in transactions:
                    m = next(x for x in merchants if x["name"] == t["merchant"])
                    p = m["first_payout"]
                    while p <= t["day"] or p - t["day"] < m["hold_days"]:
                        p += m["payout_interval"]
                    groups.setdefault((p, t["merchant"]), []).append(t)
                want = [{"day": d, "merchant": n, "amount": f"{sum(t['amount'] for t in ts) // 100}.{sum(t['amount'] for t in ts) % 100:02d}",
                         "transaction_ids": [t["id"] for t in ts]} for (d, n), ts in sorted(groups.items())]
                if schedule_merchant_payouts(transactions, merchants) != want:
                    ok = False
            result = ok
        """), True, label="randomized against stepping payout by payout"),
    ],
}

EDITORIALS["stripe-payout-scheduler"] = [
    """
**What this part adds:** map each transaction to the next payout day and sum per day.

**How to spot it:** **bucket by a computed key**, then sort the buckets. The key is the next
multiple of the interval **strictly** after the day.

**Brute force:** step day by day from the transaction's day until reaching a payout day: O(interval) per transaction. Too slow only for long intervals, and a good oracle for testing the formula.

**Idea:** `payout = (day // interval + 1) * interval`. Group into a dict of lists, then for each
day in sorted order sum the cents and format once.

**Walkthrough** interval 7:

```text
t1 day 0  -> (0 // 7 + 1) * 7 = 7
t3 day 3  -> 7
t2 day 7  -> (7 // 7 + 1) * 7 = 14     on a payout day: the next one
day 7: 1050 + 5 = 1055 -> "10.55"      day 14: 200 -> "2.00"
```

**Steps:**

1. For each transaction, `day = (t["day"] // interval + 1) * interval`; append it to `groups[day]`.
2. For each day in sorted order, sum the cents, format with `divmod(total, 100)`, list the ids.

**Complexity:** O(n + P log P), P payout days.

**Pitfalls:**

- `ceil(day / interval) * interval`: puts a transaction on a payout day into that payout.
- `f"{cents / 100}"` prints `10.5` and `2.0`; format with two decimals.
- Summing dollars as floats per transaction: sum cents, convert once.
""",
    """
**What this part adds:** each merchant has its own start and interval; group by
(merchant, day).

**Idea:** for a transaction on day d with schedule (first, interval): if `d < first`, the payout
is `first`; else `first + (k) * interval` with `k = (d - first) // interval + 1`, the first
payout strictly after d. Key the dict by `(day, merchant)` so sorting the keys gives day, then
name.

**Walkthrough** acme (3, 8, 13, ...) and bolt (2, 4, 6, 8, ...): a1 day 1 -> 3; b1 day 2 (a bolt
payout day) -> 4; a2 day 3 (an acme payout day) -> 8; b2 day 7 -> 8. Day 8 has two payouts, one
per merchant, acme first.

**Complexity:** O(n + P log P).

**Pitfalls:**

- Keying by day only: merges two merchants' money.
- A day before `first_payout` giving a negative k and a payout before the schedule starts.
""",
    """
**What this part adds:** a transaction must wait `hold_days` before it can be paid.

**Idea:** both conditions are lower bounds on the payout day: `p >= d + 1` and
`p >= d + hold_days`. Take `earliest = max(d + 1, d + hold)` and find the first payout day
at or after it: `first` if `earliest <= first`, else
`first + ceil((earliest - first) / interval) * interval`.

**Walkthrough** acme (3, 8, ...), hold 4: a1 day 1 -> earliest 5 -> 8; a2 day 4 -> earliest 8
-> 8 (exactly 4 days later is allowed). One payout of 6.00.

**Complexity:** O(n + P log P).

**Pitfalls:**

- Adding the hold to the payout found in part 2 (`next_payout + hold`): that lands on a day
  with no payout.
- With hold 0, `max(d + 1, d)` keeps the strictly-after rule; dropping the `d + 1` breaks it.
- Changing the boundary (`>` vs `>=` on the hold) without asking.

**Follow-ups:** weekends and bank holidays moving a payout; minimum payout amounts carried over; refunds and failed payouts (see the discussion); different currencies per merchant.
""",
]

DISCUSSION_ANSWERS["stripe-payout-scheduler"] = [
    """
Floats can't represent most decimal fractions (`0.1 + 0.2 != 0.3`), and summing thousands of
float amounts drifts by a cent. Integer cents add exactly; convert once at the output.
Formatting: `dollars, cents = divmod(total, 100)` and `f"{dollars}.{cents:02d}"` turns 5 into
`0.05` and 1050 into `10.50`. With refunds (negative totals), `divmod(-5, 100)` is `(-1, 95)`,
so format the absolute value and add the sign. Mention that not every currency has two
decimals (JPY has none), so the number of decimals belongs to the currency.
""",
    """
Payout days form an arithmetic sequence `first + k * interval`, so the next one is a formula:
the smallest k with `first + k * interval >= earliest` is `ceil((earliest - first) / interval)`
(and k = 0 when `earliest <= first`). In integers, `-(-(earliest - first) // interval)`. The
traps: a transaction **on** a payout day (strictly after means `earliest = d + 1`), a day
before the first payout (k would be negative), and the hold boundary (exactly `hold_days`
later: ask). A loop that steps payout by payout is a fine first version and a good test
oracle; the formula is O(1).
""",
    """
Model payouts as records with a state (scheduled, paid, failed, returned), not just a
computed list. A failed payout goes back to the merchant's balance and is retried in the
next payout (or held until the merchant fixes their bank details), with idempotency keys so a
retry never pays twice. Refunds after scheduling are negative transactions: they reduce the
next payout, and if the balance goes negative, the merchant owes money (debit their bank,
or net against future payouts). Keep a ledger of every movement so the payout amount can be
explained line by line, and recompute schedules from the ledger rather than editing totals.
""",
]
PAYOUTS["editorial"] = EDITORIALS["stripe-payout-scheduler"]
PAYOUTS["discussion_answers"] = DISCUSSION_ANSWERS["stripe-payout-scheduler"]

# ============================================================ RBAC
RBAC_DATA = '''ACCOUNTS = [
    {"accountId": "org_1", "parent": None},
    {"accountId": "wksp_1", "parent": "org_1"},
    {"accountId": "wksp_2", "parent": "org_1"},
    {"accountId": "team_1", "parent": "wksp_1"},
]
ASSIGNMENTS = [
    {"userId": "usr_1", "accountId": "org_1", "role": "admin"},
    {"userId": "usr_2", "accountId": "wksp_1", "role": "editor"},
    {"userId": "usr_3", "accountId": "wksp_1", "role": "viewer"},
    {"userId": "usr_1", "accountId": "wksp_2", "role": "editor"},
]
'''

RBAC = {
    "id": "stripe-rbac",
    "title": "RBAC Role Resolver",
    "difficulty": "Medium",
    "category": CATEGORY,
    "stage": "Phone screen / onsite",
    "tags": ["trees", "hash map", "access control"],
    "entry": "RBACRoleResolver",
    "mode": "script",
    "target_minutes": 45,
    "timeout": 30,
    "description": """
*A Stripe question reported in 2026 (phone screen and onsite coding), in four parts.*

Stripe organizations contain workspaces, which contain teams: accounts form a **tree**. Users
get roles on accounts, and a role on an account also applies to **every account below it**.

```python
ACCOUNTS = [
    {"accountId": "org_1", "parent": None},
    {"accountId": "wksp_1", "parent": "org_1"},
    {"accountId": "wksp_2", "parent": "org_1"},
    {"accountId": "team_1", "parent": "wksp_1"},
]
ASSIGNMENTS = [
    {"userId": "usr_1", "accountId": "org_1", "role": "admin"},
    {"userId": "usr_2", "accountId": "wksp_1", "role": "editor"},
    {"userId": "usr_3", "accountId": "wksp_1", "role": "viewer"},
    {"userId": "usr_1", "accountId": "wksp_2", "role": "editor"},
]

class RBACRoleResolver:
    def __init__(self, accounts: list[dict], user_role_assignments: list[dict]): ...
```

Each account has at most one parent and there are no cycles. A user may have several roles on
one account; an assignment listed twice counts once. Names are case-sensitive. Every method
returns a list **sorted alphabetically** without duplicates (this version's choice: the source
leaves the order open). Unknown users or accounts give `[]`.

*The prompt uses camelCase (`getUserRoles`); the names here are snake_case. A four-part
phone-screen version puts the hierarchy on **users** instead (a user inherits a parent user's
roles) and asks, in the last part, for every user with a given set of roles. Ask which
hierarchy carries the inheritance.*
""",
    "parts": [
        {
            "title": "Direct roles",
            "description": """
```python
def get_direct_roles(self, user_id: str, account_id: str) -> list[str]: ...
```

The roles assigned to the user **on that account itself** (no inheritance yet).

```python
r = RBACRoleResolver(ACCOUNTS, ASSIGNMENTS)
r.get_direct_roles("usr_1", "org_1")   ->  ["admin"]
r.get_direct_roles("usr_1", "wksp_2")  ->  ["editor"]
r.get_direct_roles("usr_3", "org_1")   ->  []
```
""",
        },
        {
            "title": "Inherited roles",
            "description": """
```python
def get_user_roles(self, user_id: str, account_id: str) -> list[str]: ...
```

The user's roles on the account **including** those assigned on any ancestor (parent,
grandparent, ...).

```python
r.get_user_roles("usr_1", "wksp_1")  ->  ["admin"]              from org_1
r.get_user_roles("usr_1", "wksp_2")  ->  ["admin", "editor"]
r.get_user_roles("usr_2", "team_1")  ->  ["editor"]             from wksp_1
r.get_user_roles("usr_2", "org_1")   ->  []                     roles don't flow up
```
""",
        },
        {
            "title": "Who has access",
            "description": """
```python
def get_users_for_account(self, account_id: str) -> list[str]: ...
```

Every user with **any** role on the account, directly or inherited.

```python
r.get_users_for_account("org_1")   ->  ["usr_1"]
r.get_users_for_account("wksp_1")  ->  ["usr_1", "usr_2", "usr_3"]
r.get_users_for_account("wksp_2")  ->  ["usr_1"]
```
""",
        },
        {
            "title": "Filter by roles",
            "description": """
```python
def get_users_for_account_with_filter(self, account_id: str, role_filters: list[str]) -> list[str]: ...
```

The users who have **all** the roles in `role_filters` on the account (directly or
inherited). An empty filter returns everyone with access.

```python
# usr_1: admin on org_1 and editor on wksp_1; usr_2 editor and usr_3 viewer on wksp_1
f("wksp_1", [])                   ->  ["usr_1", "usr_2", "usr_3"]
f("wksp_1", ["admin"])            ->  ["usr_1"]
f("wksp_1", ["editor"])           ->  ["usr_1", "usr_2"]
f("wksp_1", ["admin", "editor"])  ->  ["usr_1"]
f("wksp_1", ["superadmin"])       ->  []
```
""",
        },
    ],
    "discussion": [
        "What's the cost of get_user_roles, and how would you make it fast if it's called on every API request?",
        "Roles are added and removed while the system runs. How do you keep caches correct?",
        "How would you add role hierarchies (admin implies editor implies viewer) or explicit denies?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- A tuple key `roles[(user_id, account_id)]` replaces a nested map.
- `found |= other_set` is `addAll`; `need <= have` (`issubset`) checks "has all the roles".
- `self.parent.get(account)` returns `None` for the root and for unknown accounts: one
  `while current is not None` loop walks up.
- `sorted(a_set)` returns a sorted list; sets have no order of their own.
""",
    "starter": '''class RBACRoleResolver:
    def __init__(self, accounts: list[dict], user_role_assignments: list[dict]):
        pass

    def get_direct_roles(self, user_id: str, account_id: str) -> list[str]:
        pass

    def get_user_roles(self, user_id: str, account_id: str) -> list[str]:
        pass

    def get_users_for_account(self, account_id: str) -> list[str]:
        pass

    def get_users_for_account_with_filter(self, account_id: str, role_filters: list[str]) -> list[str]:
        pass
''',
    "solution": RBAC_SOLUTION,
    "tests": [
        T(1, RBAC_DATA + textwrap.dedent("""
            r = RBACRoleResolver(ACCOUNTS, ASSIGNMENTS)
            result = [r.get_direct_roles("usr_1", "org_1"), r.get_direct_roles("usr_1", "wksp_2"),
                      r.get_direct_roles("usr_2", "wksp_1"), r.get_direct_roles("usr_3", "org_1")]
        """), [["admin"], ["editor"], ["editor"], []], label="examples"),
        T(1, RBAC_DATA + textwrap.dedent("""
            extra = ASSIGNMENTS + [{"userId": "usr_1", "accountId": "org_1", "role": "billing"},
                                   {"userId": "usr_1", "accountId": "org_1", "role": "admin"}]
            r = RBACRoleResolver(ACCOUNTS, extra)
            result = [r.get_direct_roles("usr_1", "org_1"), r.get_direct_roles("usr_1", "wksp_1"),
                      r.get_direct_roles("nobody", "org_1"), r.get_direct_roles("usr_1", "nowhere"),
                      r.get_direct_roles("USR_1", "org_1")]
        """), [["admin", "billing"], [], [], [], []],
          label="several roles, sorted; a duplicate counts once; no inheritance yet; unknowns; case"),
        T(2, RBAC_DATA + textwrap.dedent("""
            r = RBACRoleResolver(ACCOUNTS, ASSIGNMENTS)
            result = [r.get_user_roles("usr_1", "org_1"), r.get_user_roles("usr_1", "wksp_1"),
                      r.get_user_roles("usr_1", "wksp_2"), r.get_user_roles("usr_2", "wksp_1"),
                      r.get_user_roles("usr_2", "org_1")]
        """), [["admin"], ["admin"], ["admin", "editor"], ["editor"], []], label="examples"),
        T(2, RBAC_DATA + textwrap.dedent("""
            more = ASSIGNMENTS + [{"userId": "usr_2", "accountId": "team_1", "role": "editor"},
                                  {"userId": "usr_2", "accountId": "team_1", "role": "auditor"}]
            r = RBACRoleResolver(ACCOUNTS, more)
            result = [r.get_user_roles("usr_1", "team_1"), r.get_user_roles("usr_2", "team_1"),
                      r.get_user_roles("usr_3", "wksp_2"), r.get_user_roles("usr_1", "ghost")]
        """), [["admin"], ["auditor", "editor"], [], []],
          label="from the grandparent; the same role twice counts once; siblings don't share; unknown account"),
        T(2, textwrap.dedent("""
            accounts = [{"accountId": f"a{i}", "parent": f"a{i - 1}" if i else None} for i in range(2000)]
            assignments = [{"userId": f"u{i % 50}", "accountId": f"a{i}", "role": f"r{i % 7}"} for i in range(0, 2000, 3)]
            r = RBACRoleResolver(accounts, assignments)
            result = [len(r.get_user_roles("u0", "a1999")), sum(len(r.get_user_roles(f"u{k}", "a1999")) for k in range(50))]
        """), [7, 350], label="a chain 2,000 accounts deep", time_limit_ms=4000),
        T(3, RBAC_DATA + textwrap.dedent("""
            r = RBACRoleResolver(ACCOUNTS, ASSIGNMENTS)
            result = [r.get_users_for_account("org_1"), r.get_users_for_account("wksp_1"),
                      r.get_users_for_account("wksp_2"), r.get_users_for_account("team_1")]
        """), [["usr_1"], ["usr_1", "usr_2", "usr_3"], ["usr_1"], ["usr_1", "usr_2", "usr_3"]], label="examples"),
        T(3, textwrap.dedent("""
            accounts = [{"accountId": "root", "parent": None}, {"accountId": "leaf", "parent": "root"},
                        {"accountId": "other", "parent": None}]
            assignments = [{"userId": "b", "accountId": "root", "role": "x"}, {"userId": "a", "accountId": "leaf", "role": "x"},
                           {"userId": "b", "accountId": "leaf", "role": "y"}, {"userId": "c", "accountId": "other", "role": "x"}]
            r = RBACRoleResolver(accounts, assignments)
            result = [r.get_users_for_account("leaf"), r.get_users_for_account("root"), r.get_users_for_account("nope")]
        """), [["a", "b"], ["b"], []], label="each user once, sorted; two separate trees; unknown account"),
        T(4, textwrap.dedent("""
            accounts = [{"accountId": "org_1", "parent": None}, {"accountId": "wksp_1", "parent": "org_1"}]
            assignments = [{"userId": "usr_1", "accountId": "org_1", "role": "admin"},
                           {"userId": "usr_1", "accountId": "wksp_1", "role": "editor"},
                           {"userId": "usr_2", "accountId": "wksp_1", "role": "editor"},
                           {"userId": "usr_3", "accountId": "wksp_1", "role": "viewer"}]
            r = RBACRoleResolver(accounts, assignments)
            f = r.get_users_for_account_with_filter
            result = [f("wksp_1", []), f("wksp_1", ["admin"]), f("wksp_1", ["editor"]),
                      f("wksp_1", ["admin", "editor"]), f("wksp_1", ["superadmin"])]
        """), [["usr_1", "usr_2", "usr_3"], ["usr_1"], ["usr_1", "usr_2"], ["usr_1"], []], label="examples"),
        T(4, RBAC_DATA + textwrap.dedent("""
            r = RBACRoleResolver(ACCOUNTS, ASSIGNMENTS)
            f = r.get_users_for_account_with_filter
            result = [f("org_1", ["editor"]), f("wksp_2", ["editor", "editor"]), f("team_1", ["viewer"]), f("ghost", [])]
        """), [[], ["usr_1"], ["usr_3"], []], label="roles don't flow up; repeated filter; inherited; unknown account"),
    ],
}

EDITORIALS["stripe-rbac"] = [
    """
**What this part adds:** look up the roles a user has on one account.

**How to spot it:** an **index** keyed by the question you'll ask: `(user, account) -> set of
roles`.

**Brute force:** scan every assignment on each query: O(R) per call, fine once, slow on every API request.

**Idea:** build the dict once in `__init__` from the assignments (a set removes duplicates);
answer with `sorted(index.get((user, account), ()))`. Keep `parent` per account for later.

**Walkthrough** the example: the index holds `(usr_1, org_1): {admin}`,
`(usr_2, wksp_1): {editor}`, `(usr_3, wksp_1): {viewer}`, `(usr_1, wksp_2): {editor}`, so
`get_direct_roles("usr_1", "wksp_2")` is `["editor"]` and `("usr_3", "org_1")` finds no key: `[]`.

**Steps:**

1. In `__init__`, build `parent` per account and `roles[(user, account)]` as sets.
2. `get_direct_roles` returns `sorted(roles.get((user, account), ()))`.

**Complexity:** O(R) to build, O(k log k) per query for k roles.

**Pitfalls:**

- Scanning all assignments per query: O(R) each time.
- Returning the internal set: callers can mutate it, and its order is arbitrary.
""",
    """
**What this part adds:** roles flow down the tree.

**Idea:** walk from the account up through `parent` until `None`, collecting the user's roles
on each account into a set.

**Walkthrough** `usr_1` on `wksp_2`: wksp_2 gives `editor`, org_1 gives `admin`:
`["admin", "editor"]`.

**Complexity:** O(depth) lookups per query.

**Pitfalls:**

- Walking down instead of up (roles flow from ancestors to descendants).
- A parent missing from `accounts`: `parent.get` returns `None` and the walk stops, which is
  the safe behaviour.
""",
    """
**What this part adds:** the reverse question: who has access to an account?

**Idea:** a second index, `account -> set of users assigned there`. Union it over the
account's ancestor chain.

**Walkthrough** `wksp_1`: wksp_1 has usr_2, usr_3; org_1 has usr_1: three users.

**Complexity:** O(depth + users found).

**Pitfalls:**

- Collecting users from descendants instead of ancestors.
- Listing a user twice when they have roles at two levels: use a set.
""",
    """
**What this part adds:** keep only users with all the requested roles.

**Idea:** for each user from part 3, compute their inherited roles (part 2) and keep them if
`set(role_filters) <= roles`. An empty filter is a subset of everything, so it returns all
users without a special case.

**Walkthrough** `["admin", "editor"]` on wksp_1: usr_1 has admin (org_1) and editor (wksp_1);
usr_2 has only editor; usr_3 only viewer: `["usr_1"]`.

**Complexity:** O(U · depth) per query.

**Pitfalls:**

- `any` instead of `all`.
- Checking only direct roles: usr_1's `admin` is inherited.

**Follow-ups:** caching effective roles and invalidating them (see the discussion); role hierarchies and explicit denies; inheritance through a user hierarchy instead of accounts; auditing who granted what.
""",
]

DISCUSSION_ANSWERS["stripe-rbac"] = [
    """
`get_user_roles` costs O(depth) dictionary lookups, and the tree is shallow (organization,
workspace, team), so it's cheap already. For a hot path: precompute each account's ancestor
list once (or store depth and walk), and cache the effective roles per `(user, account)`, for
example with `functools.lru_cache` on a function returning a tuple (lists aren't hashable).
For "who has access" at scale, precompute per account the set of users with inherited access
and update it on changes. Measure first: a few lookups per request rarely needs a cache.
""",
    """
On every assignment change, invalidate what depends on it: the cached roles for that user on
the account **and all its descendants**, and the "users for account" sets of the account's
subtree. Simplest correct approach: a global version number bumped on every change, part of
every cache key, so old entries are just never read again. In a distributed system, publish
change events so other servers invalidate too, and keep cache TTLs short as a backstop.
Removing access is the dangerous direction: a stale cache that still grants a revoked role
is a security bug, so prefer reading through to the source for permission checks or keep the
TTL very short.
""",
    """
Role hierarchy: define `implies = {"admin": {"editor"}, "editor": {"viewer"}}` and expand a
user's roles to their closure (a DFS over `implies`) after collecting them; then a filter for
`viewer` also matches admins. Explicit denies: store deny assignments too and decide the
precedence, usually **deny wins** and a deny on an ancestor can't be overridden below it
(or, if the product wants it, the nearest assignment wins). Write the rule down and test the
conflicting cases: allow on org with deny on team, and the reverse.
""",
]
RBAC["editorial"] = EDITORIALS["stripe-rbac"]
RBAC["discussion_answers"] = DISCUSSION_ANSWERS["stripe-rbac"]

PROBLEMS = [BITFONT, SLOTS, FACTORY, URL, CURRENCY, WORKERS, PAYOUTS, RBAC]
