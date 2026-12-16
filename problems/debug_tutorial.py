"""A hands-on tour of the step debugger: three planted bugs, each found with a different tool.

The starter is the buggy code; each part names one failing test and walks through the debugger
features that find it (exception stop, Variables at a call, a conditional breakpoint + watch).
The bugs are the classic Python surprises for Java developers.
"""
from problems.multipart import T

STARTER = '''def summarize(lines, currency="usd", totals={}):
    """Total the amount (in cents) per merchant, for one currency.

    lines: strings like "acct_1,1200,usd" (merchant, amount, currency)
    totals: a dict to add to; when it isn't given, start from an empty one
    """
    for line in lines:
        merchant, amount, cur = line.split(",")
        if cur == currency:
            totals[merchant] = totals.get(merchant, 0) + amount
    return totals
'''

SOLUTION = '''def summarize(lines, currency="usd", totals=None):
    """Total the amount (in cents) per merchant, for one currency.

    lines: strings like "acct_1,1200,usd" (merchant, amount, currency)
    totals: a dict to add to; when it isn't given, start from an empty one
    """
    if totals is None:                          # a new dict on every call
        totals = {}
    for line in lines:
        merchant, amount, cur = line.split(",")
        if cur.lower() == currency.lower():     # currency codes in any case
            totals[merchant] = totals.get(merchant, 0) + int(amount)
    return totals
'''

DESCRIPTION = """
*A guided tour of this app's debugger. The code in the editor already works on paper, but it
has **three bugs**, each a classic Python surprise for Java developers. Each part points at one
failing test and shows which debugger tool finds it. Don't read the code for the bug: use the
tools, so the steps are in your hands when the bug is in 2,000 lines of someone else's library.*

```python
summarize(["acct_1,1200,usd", "acct_2,300,usd", "acct_1,800,usd"])
    ->  {"acct_1": 2000, "acct_2": 300}
```

`summarize(lines, currency="usd", totals=None)` adds up the amount (integer cents) per merchant
for the lines in `currency`. Currency codes match in any case (`USD` is `usd`). If you pass a
`totals` dict, the amounts are added to it; if not, each call starts from an empty dict.

**The debugger in one minute** (the panel opens under the editor):

| Control | What it does | PyCharm / IntelliJ |
|---|---|---|
| Click a line number | add or remove a breakpoint (●) | click the gutter |
| **Debug** | runs the **selected test case** and pauses at the first breakpoint hit; with none, runs to the end | Debug ▶ |
| ▶ Resume | run to the next breakpoint | F9 |
| Step over | run this line, stay in this function | F8 |
| Step into | follow the call into the function | F7 |
| Step out | finish this function, back to the caller | Shift+F8 |
| ⟳ Rerun | start the session again | Ctrl+F5 |
| Stop on exceptions | pause on the line that raises | exception breakpoint |

The panel shows **Variables**, **Watches** (any expression, re-evaluated at every pause), the
**Call stack** (click a frame to see its variables), **Breakpoints** (with an optional
condition) and **Output**. The highlighted line in the editor is the line **about to run**, as
in PyCharm. *PyCharm rules* (on by default) keeps the panel to what PyCharm shows: no stepping
back, and pass/fail only when the run ends.
"""

PARTS = [
    {
        "title": "Bug 1: an exception (stop where it's raised)",
        "description": """
1. Click **Run tests**. Case 1 fails with a `TypeError`. Read the last line of the error
   first: Python tracebacks list the **most recent call last**, the opposite of a Java stack
   trace, so the line that failed is at the bottom.
2. Click **Debug** (Case 1 is selected). With no breakpoints the run doesn't pause: it ends,
   as it would in PyCharm.
3. Tick **Stop on exceptions** and press **⟳ Rerun**. The debugger pauses on the line that
   raised (shown in red), like PyCharm's exception breakpoint.
4. Look at **Variables**: what is `amount`? The quotes give it away.
5. Fix it, click **Run tests** again.

*In Java the compiler would have stopped `int + String` from compiling as arithmetic. Python
checks types only when the line runs, so the debugger's Variables panel is where you see them.*
""",
    },
    {
        "title": "Bug 2: state that survives between calls (Variables at a call)",
        "description": """
Click **Run tests** to run this part's cases. Case 2 calls `summarize` twice, and the second
call returns more merchants than it was given.

1. Untick **Stop on exceptions**, select **Case 2**, and set a breakpoint on the first line of
   the function body, `for line in lines:`.
2. Click **Debug**. It pauses in the first call: `lines` is `['acct_1,100,usd']` and `totals`
   is `{}`, as expected. Add the watch `id(totals)` (type it in **Watches**, press Enter): the
   object's identity, like Java's `System.identityHashCode`.
3. Press **▶ Resume** (F9) until `lines` is `['acct_9,5,usd']`: the second call. (The `for`
   line runs again at the end of each loop, so one Resume pauses there first.)
4. Look at `totals` and `id(totals)`. A new call should start with an empty dict. Is it empty,
   and is it a new object?

*A default value is evaluated **once**, when `def` runs, and then shared by every call. In Java
there are no default arguments, so this one bites everyone coming from Java. The idiom is
`totals=None`, then `if totals is None: totals = {}` inside the function.*
""",
    },
    {
        "title": "Bug 3: a line that silently never runs (conditional breakpoint)",
        "description": """
Click **Run tests** to run this part's cases. Case 4 expects `acct_2` in the result, but it's
missing, with no error at all.

1. Remove the breakpoint from Bug 2 (click its ●), then select **Case 4** and click the line number of the `if cur == currency:` line: a ● marks
   the breakpoint.
2. Click **Debug**. It stops the first time that line runs, for `acct_1`. You want `acct_2`.
3. Under **Breakpoints** in the panel, type the condition `merchant == "acct_2"` and press
   Enter. Now the breakpoint stops only on that merchant's line, like a conditional breakpoint
   in PyCharm (right-click the ●). Press **⟳ Rerun**: it pauses on `acct_2`'s line.
4. Add the watch `cur == currency` and look at `cur` and `currency` in **Variables**.
5. **Step over** (F8): the next highlighted line shows whether the body ran.
6. Fix it, run the tests. All of them should pass now.

*`==` on strings compares the text, like Java's `equals` (Python has no `equals`; `is` is the
identity check, Java's `==` on objects). Case matters, as in Java.*
""",
    },
]

TESTS = [
    T(1, 'result = summarize(["acct_1,1200,usd", "acct_2,300,usd", "acct_1,800,usd"])',
      {"acct_1": 2000, "acct_2": 300}, label="totals per merchant"),
    T(2, '''
        first = summarize(["acct_1,100,usd"])
        result = summarize(["acct_9,5,usd"])
    ''', {"acct_9": 5}, label="a second call starts from an empty dict"),
    T(2, '''
        running = {"acct_1": 50}
        summarize(["acct_1,25,usd"], totals=running)
        result = [running, summarize([])]
    ''', [{"acct_1": 75}, {}], label="a totals dict you pass is added to; no lines gives {}"),
    T(3, 'result = summarize(["acct_1,100,usd", "acct_2,300,USD", "acct_1,50,eur"])',
      {"acct_1": 100, "acct_2": 300}, label="currency codes in any case"),
    T(3, 'result = [summarize(["acct_1,100,EUR", "acct_1,7,usd"], currency="eur"), summarize(["acct_3,9,Usd"], currency="USD")]',
      [{"acct_1": 100}, {"acct_3": 9}], label="another currency; the argument in capitals"),
]

EDITORIALS = [
    """
**What this part adds:** the amount from `split` is a string, and `0 + "1200"` raises
`TypeError: unsupported operand type(s) for +: 'int' and 'str'`.

**How to spot it:** a `TypeError` naming `'int' and 'str'` means a value you thought was a
number is still text, almost always straight out of `split`, `input()`, a CSV or JSON field.

**Brute force:** add `print(type(amount), repr(amount))` before the line. It works, but you
must guess where to put it; the debugger's exception stop shows every variable at the failing
line in one go, without editing the code.

**Walkthrough** Case 1 in the debugger:

```text
line 8  merchant, amount, cur = line.split(",")   amount = '1200'  (quotes: a str)
line 10 totals.get(merchant, 0) + amount          0 + '1200'  ->  TypeError (red line)
```

**Steps:**

1. Tick **Stop on exceptions**, press **⟳ Rerun**.
2. Read `amount` in **Variables**: `'1200'`, with quotes.
3. Convert where the text becomes a number: `int(amount)`.

**Pitfalls:**

- Converting in the wrong place (`str(totals.get(...))`) makes the error go away and the
  answer wrong: `"01200"`.
- `print(amount)` shows `1200` for both the int and the str; `repr` (and the debugger) show
  the quotes.
""",
    """
**What this part adds:** `totals={}` is created once, when `def` runs, so every call that
doesn't pass `totals` shares (and keeps filling) the same dict.

**Idea:** use `None` as the default and create the dict inside the function, where it's new on
every call. Callers who pass their own dict still get it filled.

**Walkthrough** Case 2:

```text
breakpoint on "for line in lines:"
pause 1 (call 1): lines = ['acct_1,100,usd']   totals = {}
pause 2 (call 1, end of the loop)               totals = {'acct_1': 100}
pause 3 (call 2): lines = ['acct_9,5,usd']     totals = {'acct_1': 100}   <- already filled
watch id(totals): the same number at every pause
returns {'acct_1': 100, 'acct_9': 5}; expected {'acct_9': 5}
```

**Steps:**

1. `def summarize(lines, currency="usd", totals=None):`
2. First line: `if totals is None: totals = {}`.

**Pitfalls:**

- `totals = totals or {}` looks the same but replaces an **empty** dict the caller passed, so
  their dict is never filled.
- The same trap with `[]`, `set()` or any object: only immutable defaults (`None`, numbers,
  strings, tuples) are safe.
- In a full test run, the shared dict leaks from one test into the next, so **later** tests
  fail while the first passes: a strong hint of this bug in any codebase.
""",
    """
**What this part adds:** `cur == currency` is `"USD" == "usd"`, which is `False`, so the line
is skipped silently. Nothing raises, so only stepping (or a watch) shows it.

**Idea:** normalize both sides before comparing: `cur.lower() == currency.lower()` (or
`casefold()` for international text).

**Walkthrough** Case 4 with the breakpoint `merchant == "acct_2"`:

```text
Rerun, pauses at: if cur == currency:     cur = 'USD', currency = 'usd'
watch cur == currency  ->  False
Step over -> the next line is the loop again: the body never ran for acct_2
```

**Steps:**

1. Compare `cur.lower() == currency.lower()`.
2. Run every test: the earlier fixes must still pass.

**Pitfalls:**

- Lower-casing only one side fails when the argument is `"USD"` (Case 5).
- `is` instead of `==` sometimes "works" for short strings and fails for others: never use `is`
  for values.

**Follow-ups:** trailing spaces (`"usd "`) would fail the same way: `strip()` each field; a
line with the wrong number of fields raises `ValueError: not enough values to unpack` at the
`split` line; amounts like `"12.50"` need a decision (reject, or `Decimal`).
""",
]

PROBLEM = {
    "id": "debugger-tutorial",
    "title": "Debugger Tutorial: Three Python Bugs",
    "difficulty": "Easy",
    "category": "Fundamentals",
    "tags": ["debugging", "tutorial", "mutable default", "types"],
    "entry": "summarize",
    "mode": "script",
    "target_minutes": 20,
    "timeout": 30,
    "description": DESCRIPTION,
    "parts": PARTS,
    "discussion": [
        "How would you find the same three bugs in PyCharm, without a debugger that can step backwards?",
        "Which of these bugs would a type checker (mypy) or a linter have caught before running anything?",
    ],
    "discussion_answers": [
        """
- **Bug 1:** Run → View Breakpoints → **+** → Python Exception Breakpoint → `TypeError`, then
  Debug the test. It stops on the raising line with `amount = '1200'` in the Variables view.
  Or run `pytest --pdb` and type `p amount` at the prompt.
- **Bug 2:** exactly as in the app: a breakpoint on the first line of the body, Debug the
  test, and Resume (F9) to the second call: `totals` is already filled. To see where it was
  filled, Rerun (Ctrl+F5) and step through the first call.
- **Bug 3:** right-click the breakpoint on the `if`, type `merchant == "acct_2"` as its
  condition, Debug, then Evaluate Expression (Alt+F8) `cur == currency`.

The method is the same: find the step where a value first differs from what you expected, then
look at why.
""",
        """
- **Bug 1:** yes, with type hints: `def summarize(lines: list[str], ...)` makes `amount` a
  `str`, and mypy reports `Unsupported operand types for + ("int" and "str")`.
- **Bug 2:** yes: linters flag mutable defaults (pylint's `dangerous-default-value`, ruff's
  `B006`). This app's code review hints flag it too.
- **Bug 3:** no: comparing two strings is valid code. Only a test, or the debugger, shows that
  the data has `USD` where the code expects `usd`.

In a Bug Squash round the repository already has tests; the debugger is how you get from a
failing test to the line, quickly and methodically.
""",
    ],
    "java_tip": """
*This tab maps the Java habits.*

- `System.out.println(x)` → `print(x)`; `print(f"{x=}")` prints the name and the value
  (`x='1200'`), and `repr(x)` shows the quotes that tell a str from an int.
- Python checks types when a line runs, not when it compiles: `0 + "1200"` is a runtime
  `TypeError`, not a compile error.
- No method overloading and no default-argument rules like Java's: a default value is created
  **once** with the function.
- `a == b` on strings compares text (Java's `equals`); `a is b` is identity (Java's `==`).
- `breakpoint()` in the code stops there in any debugger (pdb in a terminal, PyCharm's when
  running under it).
""",
    "starter": STARTER,
    "solution": SOLUTION,
    "tests": TESTS,
    "editorial": EDITORIALS,
}

PROBLEMS = [PROBLEM]
