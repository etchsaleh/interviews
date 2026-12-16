# streamjson: three user reports

<!-- quickstart:start -->
## Quick start

Work on a fresh copy so this folder stays untouched (from the repository root):

```bash
cp -R onsite_kits/rep4_bug_squash_streamjson ~/attempt-streamjson && cd ~/attempt-streamjson
git init -q && git add -A && git commit -qm start      # so `git diff` shows only your changes
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m pytest -q
```

Starting state: `33 failed, 272 passed`. Then start a 60-minute timer, read `ISSUE.md` and
start working.

```bash
pytest -q                          # whole test suite
pytest -q -x                       # stop at the first failure
pytest -q --lf                     # rerun only the tests that failed last time
pytest -q tests/test_reader_path.py
                                   # one file (copy ids from the failure output)
pytest -q -k "string"              # tests whose names match (here: the text reader/writer runs)
pytest -q -s                       # show your print() output
pytest -x --pdb                    # open the debugger at the first failure
```

Tips:
- Pick ONE failing test, rerun only it while you investigate, then run the whole suite at the end.
- Many failures can share one cause. Group the failing tests by what they exercise before you
  read any code. Many tests run twice, once per implementation (`[string]` and `[value]` in the
  test id): a test that fails for one and passes for the other is a strong hint.
- `git diff` before you say you are done: the change should be small and explainable.
  `git stash` / `git stash pop` compares behaviour with and without it.
<!-- quickstart:end -->

## Goal

`streamjson` is a small streaming JSON library in pure Python, about 2,000
lines with no dependencies. It is modelled on the design of Square's Moshi
library for Java and Kotlin (see `NOTICE.md`): if you have used Moshi or
Jackson's streaming API, the shape will be familiar.

- `JsonReader` pulls one token at a time and always knows its position as a
  JSONPath (`$.orders[1].items[0].qty`), which goes into every error message.
  Two implementations: `JsonStringReader` tokenizes text,
  `JsonValueReader` walks dicts and lists that are already decoded.
- `JsonWriter` pushes tokens. `JsonStringWriter` writes text,
  `JsonValueWriter` builds dicts and lists. Property names are *deferred*:
  `name()` only records the name, so a `None` property can be left out.
- `JsonAdapter`s convert Python types on top of them; a `Binder` finds the
  adapter for a type, including dataclasses (`class_adapter.py`).

Three separate user reports, collected in `ISSUE.md`, describe problems in it.
Your task: find the root causes in the library code and fix them so that

- the behaviour described in each report in `ISSUE.md` is correct, and
- the complete existing test suite passes.

Aim for small, targeted changes. Be ready to explain how you found each
problem and why your change is the right one. Fixing two of three cleanly
and explaining them well beats three rushed changes.

Where things are:

| File | What it does |
|---|---|
| `streamjson/scope.py` | the scope constants and how a path is built from the stacks |
| `streamjson/reader.py` | the reader API, shared helpers, number parsing |
| `streamjson/string_reader.py` | the text tokenizer |
| `streamjson/value_reader.py` | the reader over Python objects |
| `streamjson/writer.py` | the writer API |
| `streamjson/string_writer.py`, `value_writer.py` | the two writers |
| `streamjson/adapters.py` | built-in adapters (str, int, Decimal, Enum, list, dict...) |
| `streamjson/binder.py` | type to adapter lookup |
| `streamjson/class_adapter.py` | dataclasses |
| `tests/shop.py`, `data/orders.json` | the orders feed the end-to-end tests use |

The suite runs in under a second.

## Time limit

60 minutes: about 10 minutes for setup and reading, then roughly 45-50 minutes
of debugging. Stop when the timer ends, even if something is still failing.

## Debugging in PyCharm

The real round is on your own machine, in your own editor, and interviewers like
to see a debugger used well. Set PyCharm up once on this kit before the day:

1. **Open the folder** (`~/attempt-streamjson`) as a project.
2. **Interpreter**: Settings → Project → Python Interpreter → Add Interpreter →
   Add Local Interpreter → existing environment, and pick `.venv/bin/python`
   from the folder.
3. **Test runner**: Settings → Tools → Python Integrated Tools → Testing →
   Default test runner: `pytest`.
4. **Check it**: open `tests/test_reader_path.py`, click the green arrow next to
   `test_array_of_objects` and choose **Debug**. A breakpoint (click in the gutter)
   inside `streamjson/string_reader.py` should stop there. If it does, you are ready.

Moves worth practising (default keymap; on macOS some differ, as the Run menu shows):

| Move | Key (Windows/Linux) | Use it to |
|---|---|---|
| Step Over | F8 | run the current line, stay in this function |
| Step Into | F7 | follow a call into the library |
| Step Out | Shift+F8 | finish this function, back to the caller |
| Resume | F9 | run to the next breakpoint |
| Evaluate Expression | Alt+F8 | call methods or try a fix on live values while paused (`reader.path`) |
| Conditional breakpoint | right-click the breakpoint | stop only when e.g. `self._stack_size == 3` |
| Exception breakpoint | Run → View Breakpoints → + → Python Exception Breakpoint | stop where a `JsonStateError` is raised, not where it is reported |

Also useful: **Frames** (left of the Debugger tab) moves up the call stack to see
who passed the bad value; **right-click a snippet file → Debug** works for the
reproductions in `ISSUE.md`; and **Find Usages** (Alt+F7) and **Go to
Declaration** (Ctrl+B / Cmd+B) are quicker than reading the files top to bottom.

The same moves in plain pdb, if PyCharm misbehaves on the day: `pytest -x --pdb`,
then `w` (stack), `u`/`d` (up/down a frame), `p expr`, `n` (next), `s` (step
into), `c` (continue), `ll` (list the function), `q` (quit). `breakpoint()` on
any line stops there too (remove it before you finish).

## Rubric dimensions practiced

- Navigating an unfamiliar library with two implementations of one interface,
  and using the one that works as a reference for the one that doesn't
- Using failing unit tests and small reproductions to localize a problem
  quickly, then confirming the hypothesis before changing code
- Making minimal, well-scoped fixes without collateral changes
- Prioritizing under time pressure and communicating: state hypotheses out
  loud, explain what each experiment showed, summarize each fix in one or two
  sentences

## Rules

- The tests are the spec. Never edit or delete existing tests (and do not
  change `pytest.ini`). Adding NEW tests in a new file under `tests/` is fine.
- Change only the library code under `streamjson/`.
- Any tooling is fine: a debugger, print statements, `git diff`, `git grep`,
  `git stash`. The repository has a single commit, so history will not help.
