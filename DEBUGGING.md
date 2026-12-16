# Debugging Python, for Java developers

In Java the compiler catches a whole class of mistakes before anything runs: a wrong type, an
undefined variable, a missing return. Python checks those only when the line runs, so more of
your bugs show up at runtime, in a traceback, a failed test, or a wrong value with no error at
all. That makes the debugger and the tests your main tools. This page covers how to read what
Python tells you, which bugs to expect, and the three ways to step through code: this app's
debugger, PyCharm or VS Code, and `pdb` in a terminal.

[TOC]

## Start with the 20-minute tutorial

[Debugger Tutorial: Three Python Bugs](/problem/debugger-tutorial) is a short function with three
planted bugs. Each part walks you through one debugger tool:

1. **An exception**: stop on the line that raises and read the variables there.
2. **State that survives between calls**: step into a call and see a value that should be
   empty, then step backwards to where it was filled.
3. **A line that silently never runs**: a conditional breakpoint and a watch.

Every control has the same key as IntelliJ and PyCharm, so the habits carry over to the IDE
you'll use in the interview.

## Reading a traceback

```text
Traceback (most recent call last):
  File "/home/me/report.py", line 12, in <module>
    print(summarize(rows))
          ~~~~~~~~~^^^^^^
  File "/home/me/report.py", line 8, in summarize
    totals[merchant] = totals.get(merchant, 0) + amount
                       ~~~~~~~~~~~~~~~~~~~~~~~~^~~~~~~~
TypeError: unsupported operand type(s) for +: 'int' and 'str'
```

- **Read it bottom-up.** "Most recent call last": the **last line** is the exception and its
  message, and the frame just above it is the line that raised. A Java stack trace is the other
  way round (the throwing frame first, then `at ...` callers).
- **The `^` and `~` marks** (Python 3.11+) point at the expression that failed (`^` the
  operator or call, `~` its operands), which matters when a line does several things.
- **The top frames are the callers.** In a test run, the first frames are pytest's and your
  test's; the interesting frames are the last ones in code you can change.
- **Chained exceptions:** "During handling of the above exception, another exception occurred"
  or "The above exception was the direct cause of the following exception" (from
  `raise X from err`) are Java's `Caused by:`, but the **original** exception is printed
  **first** and the newest last.

## Exceptions you'll meet

| Python | Closest Java | What it usually means |
|---|---|---|
| `AttributeError: 'NoneType' object has no attribute 'x'` | `NullPointerException` | a function returned `None`: a missing `return`, or a method that changes in place (`xs.sort()`, `d.update()`) used as a value |
| `TypeError: 'NoneType' object is not subscriptable` | `NullPointerException` | the same, followed by `[...]` |
| `KeyError: 'acct_1'` | `map.get` returning `null` | `d[key]` raises for a missing key; use `key in d` or `d.get(key, default)` |
| `IndexError: list index out of range` | `ArrayIndexOutOfBoundsException` | off by one, or an empty list |
| `TypeError: unsupported operand type(s) for +: 'int' and 'str'` | a compile error | a number still in text form, from `split`, `input()`, CSV or JSON |
| `TypeError: can only concatenate str (not "int") to str` | a compile error | the same the other way round: use an f-string |
| `ValueError: invalid literal for int() with base 10: '12.5'` | `NumberFormatException` | `int()` of text that isn't a whole number |
| `ValueError: not enough values to unpack (expected 3, got 2)` | none | `a, b, c = line.split(",")` on a line with a different number of fields |
| `RuntimeError: dictionary changed size during iteration` | `ConcurrentModificationException` | adding or removing keys while looping over the dict; loop over `list(d)` instead |
| `RecursionError: maximum recursion depth exceeded` | `StackOverflowError` | deep recursion; the default limit is about 1,000 frames, much lower than Java's |
| `NameError: name 'x' is not defined` | a compile error | a typo, or a name used before the line that defines it ran |
| `UnboundLocalError: cannot access local variable 'x' ...` | none | assigning to `x` anywhere in a function makes it local in the **whole** function; reading it before that assignment fails (use `nonlocal` or `global`, or pass it in) |
| `TypeError: 'list' object is not callable` | none | a variable named `list` (or `sum`, `id`, `type`, `max`) hides the built-in |
| `ModuleNotFoundError: No module named 'requests'` | `ClassNotFoundException` | the wrong interpreter or virtual environment is selected |

## Bugs that don't raise: what to watch for

These give wrong values with no error, so they're found by stepping and comparing each
variable with what you expected:

- **Mutable default arguments.** `def f(items=[])` creates the list **once**, when `def` runs;
  every call without `items` shares it. Use `items=None`, then `if items is None: items = []`.
- **Aliasing.** `b = a` doesn't copy a list or dict: both names point to the same object, like
  two Java references. `list(a)`, `a.copy()` and `dict(a)` copy one level; `copy.deepcopy(a)`
  copies everything. `[[0] * 3] * 3` is three references to **one** row.
- **In-place methods return `None`.** `xs = xs.sort()` sets `xs` to `None`; use `xs.sort()` or
  `xs = sorted(xs)`.
- **Truthiness.** `0`, `""`, `[]`, `{}` and `None` are all false, so `if count:` skips a count of
  0. Write `if count is not None:` when 0 is a valid value.
- **Division and remainders.** `/` always returns a float (`7 / 2 == 3.5`); `//` rounds down, so
  `-7 // 2 == -4` where Java gives `-3`, and `-7 % 2 == 1` where Java gives `-1`.
- **`is` vs `==`.** `==` compares values (Java's `equals`); `is` compares identity (Java's `==` on
  objects). Use `is` only for `None`.
- **Changing a list while looping over it** skips elements, with no error. Build a new list, or
  loop over a copy: `for x in list(xs):`.
- **Iterators run out.** `zip`, `map`, `filter`, a generator or a file can be looped over once;
  the second loop sees nothing.
- **Closures in loops capture the variable, not its value.** `[lambda: i for i in range(3)]`
  gives three functions that all return 2. Bind it: `lambda i=i: i`.
- **Comparing text.** `"10" < "9"` is `True` (character by character), and `"USD" == "usd"` is
  `False`. Convert numbers with `int()`, and normalize case and spaces before comparing.
- **Floats for money.** `0.1 + 0.2 != 0.3`. Keep cents as `int`, or use `Decimal`.
- **Ranges and slices exclude the end.** `range(1, n)` stops at `n - 1`; `xs[2:5]` is three
  elements.

## This app's debugger

Problems have a **Debug** button next to Run tests, and each [Bug Squash kit](/kits) has one that steps
through the library and its tests.

- **It behaves like PyCharm by default.** Debug runs the selected test case and pauses at the
  first breakpoint hit; with no breakpoint it runs to the end, and with *Stop on exceptions*
  ticked it pauses where an exception is raised. Pass/fail appears when the run ends, and you
  can't step backwards: to look again, **⟳ Rerun**, as in PyCharm.
- **PyCharm rules** is the switch for that. Under the hood the app records the run and steps
  through the recording, so with the switch off it can also step backwards (◀), restart from the
  first line and show a step count. Keep it on to practise the way the interview works.
- **Changing a breakpoint or a watch** keeps your place. **Editing the code** needs a new
  session, as in PyCharm.
- **The highlighted line is about to run**, as in PyCharm. A red line raised an exception.
- **Panels:** Variables (highlighted when the last step changed them, as in PyCharm), Watches
  (any expression, evaluated at every pause), Call stack (click a frame to see the caller's
  variables at the moment it made the call), Breakpoints (each with an optional condition) and
  Output (what was printed so far).
- **Long runs:** it keeps 4,000 steps from the first breakpoint hit; put the breakpoint near the
  part you care about.
- **What it can't do that PyCharm can:** change a variable or call a function while paused
  (Evaluate Expression), and show values inline in the editor. Practise those in PyCharm.

| Move | This app | PyCharm / IntelliJ | VS Code | pdb |
|---|---|---|---|---|
| Continue to the next breakpoint | ▶ Resume, F9 | F9 | F5 | `c` |
| Step over: run the line, stay here | Step over, F8 | F8 | F10 | `n` |
| Step into the call on this line | Step into, F7 | F7 | F11 | `s` |
| Step out: finish this function | Step out, Shift+F8 | Shift+F8 | Shift+F11 | `r` |
| Evaluate an expression | Watches | Alt+F8 | Debug Console | `p expr` |
| Stop where an exception is raised | Stop on exceptions | exception breakpoint | Breakpoints panel: Raised Exceptions | `pytest --pdb` (after it's raised) |
| Start again | ⟳ Rerun | Ctrl+F5 | Ctrl+Shift+F5 | `restart` |
| Go back a step | only with PyCharm rules off | no | no | no |

The PyCharm keys are the Windows/Linux keymap; on macOS F7 and F8 are the same, Resume is ⌥⌘R
Evaluate is ⌥F8 and Rerun is ⌘R. The Run menu shows the keys for your keymap.

## The method

A debugger doesn't find bugs by itself; this does:

1. **Reproduce:** run the one failing test and read the assertion: expected vs actual is your
   first clue.
2. **Predict, then step:** set a breakpoint before the part you suspect, and before each step
   say what the variables should become. The first
   step where they disagree with your prediction is where the bug is, or where it starts.
3. **Bisect:** if the run is long, put a breakpoint halfway. If the values are already wrong
   there, the bug is earlier; if they're right, it's later. Repeat.
4. **Fix the cause, minimally,** at the step where the value first went wrong, not where the
   error was reported.
5. **Run every test**, not just the one you fixed.

In a Bug Squash round, say each prediction out loud: the interviewer is grading the method.
The [Stripe page](/stripe) has the round's details and the reported repositories.

## PyCharm and VS Code

**PyCharm:** the setup (virtual environment, pytest as the test runner, a first breakpoint) is
on the [Kits & IDE page](/kits#pycharm). Two settings to know for library code:

- **Step Into My Code** (Alt+Shift+F7) skips library frames; plain **Step Into** (F7) follows
  calls into them.
- If F7 still skips library files, look at Settings → Build, Execution, Deployment → Debugger →
  Stepping → *Do not step into library scripts*.

**VS Code** (with the Python extension):

1. Command Palette → *Python: Select Interpreter* → your `.venv`.
2. Testing view → *Configure Python Tests* → pytest → the tests folder.
3. Right-click a test's run icon → *Debug Test*.
4. By default VS Code only stops in **your** code. For a Bug Squash library, add this to
   `.vscode/launch.json`:

```json
{
  "version": "0.2.0",
  "configurations": [
    {
      "name": "Debug tests (all code)",
      "type": "debugpy",
      "request": "launch",
      "purpose": ["debug-test"],
      "justMyCode": false
    }
  ]
}
```

## pdb and pytest in a terminal

`breakpoint()` (a built-in) anywhere in the code stops there in `pdb`, or in your IDE's
debugger when it runs the program. With pytest:

```bash
python -m pytest tests/test_report.py::test_totals -x    # one test, stop at the first failure
python -m pytest -k totals --pdb                          # open pdb where a test fails
python -m pytest --lf -l                                  # only last run's failures, with locals
python -m pytest -s                                       # show print() output as it happens
python -m pytest --trace tests/test_report.py::test_totals   # pdb at the start of the test
```

| pdb command | Does |
|---|---|
| `n` / `s` / `r` / `c` | step over / step into / step out / continue |
| `l` / `ll` | list the code around the line / the whole function |
| `p expr`, `pp expr` | print a value, pretty-print a nested one |
| `w`, `u`, `d` | the call stack, move up to the caller, back down |
| `b file.py:42, x > 3` | a breakpoint, with an optional condition |
| `display expr` | a watch: printed whenever it changes |
| `!stmt` | run a statement, e.g. `!x = 0` |
| `q` | quit |

## Print debugging, done well

Prints are fine for a quick look, and Stripe's interview guide allows them, but in a Bug Squash
round the reports say a working debugger is what's watched. When you do print:

- `print(f"{amount=}")` prints the name and the value, as `repr`: `amount='1200'`. The quotes
  tell a `str` from an `int`, which plain `print(amount)` doesn't.
- `from pprint import pprint` for nested dicts and lists.
- pytest captures output and shows it only for failing tests; use `-s` to see it live.
- Remove them before you submit.
