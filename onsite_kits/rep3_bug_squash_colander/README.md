# Colander: three user reports

<!-- quickstart:start -->
## Quick start

Work on a fresh copy so this folder stays untouched (from the repository root):

```bash
cp -R onsite_kits/rep3_bug_squash_colander ~/attempt-colander && cd ~/attempt-colander
git init -q && git add -A && git commit -qm start      # so `git diff` shows only your changes
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m pytest -q
```

Starting state: `19 failed, 500 passed`. Then start a 60-minute timer, read `ISSUE.md` and
start working.

```bash
pytest -q                          # whole test suite
pytest -q -x                       # stop at the first failure
pytest -q --lf                     # rerun only the tests that failed last time
pytest -q tests/test_colander.py::TestInvalid
                                   # one test class (copy ids from the failure output)
pytest -q -k "asdict"              # tests whose names match
pytest -q -s                       # show your print() output
pytest -x --pdb                    # open the debugger at the first failure
```

Tips:
- Pick ONE failing test, rerun only it while you investigate, then run the whole suite at the end.
- Many failures can share one cause. Group the failing tests by what they exercise before you
  read any code.
- `git diff` before you say you are done: the change should be small and explainable.
  `git stash` / `git stash pop` compares behaviour with and without it.
<!-- quickstart:end -->

## Goal

This repository is a copy of [Colander](https://github.com/Pylons/colander) 2.0,
the Python library for validating and serializing data with schemas (licence in
`LICENSE.txt` and `COPYRIGHT.txt`). Three separate user reports, collected in
`ISSUE.md`, describe problems in it. The existing unit test suite is large and
fine-grained; use it to narrow the search.

Your task: find the root causes in the library code and fix them so that

- the behaviour described in each report in `ISSUE.md` is correct, and
- the complete existing test suite passes.

Aim for small, targeted changes. Be ready to explain how you found each
problem and why your change is the right one. Fixing two of three cleanly
and explaining them well beats three rushed changes.

`pip install -r requirements.txt` installs this folder in editable mode, so
edits under `src/colander/` take effect immediately, in the tests and in the
snippets from `ISSUE.md`. Nearly all of the library is one file,
`src/colander/__init__.py` (about 2,800 lines). The suite runs in about a second.

## Time limit

60 minutes: about 10 minutes for setup and reading, then roughly 45-50 minutes
of debugging. Stop when the timer ends, even if something is still failing.

## Debugging in PyCharm

The real round is on your own machine, in your own editor, and interviewers like
to see a debugger used well. Set PyCharm up once on this kit before the day:

1. **Open the folder** (`~/attempt-colander`) as a project.
2. **Interpreter**: Settings → Project → Python Interpreter → Add Interpreter →
   Add Local Interpreter → existing environment, and pick `.venv/bin/python`
   from the folder.
3. **Test runner**: Settings → Tools → Python Integrated Tools → Testing →
   Default test runner: `pytest`.
4. **Check it**: open `tests/test_colander.py`, click the green arrow next to a
   failing test and choose **Debug**. A breakpoint (click in the gutter) inside
   `src/colander/__init__.py` should stop there. If it does, you are ready.

Moves worth practising (default keymap; on macOS some differ, as the Run menu shows):

| Move | Key (Windows/Linux) | Use it to |
|---|---|---|
| Step Over | F8 | run the current line, stay in this function |
| Step Into | F7 | follow a call into the library |
| Step Out | Shift+F8 | finish this function, back to the caller |
| Resume | F9 | run to the next breakpoint |
| Evaluate Expression | Alt+F8 | call methods or try a fix on live values while paused |
| Conditional breakpoint | right-click the breakpoint | stop only when e.g. `msg is None` |
| Exception breakpoint | Run → View Breakpoints → + → Python Exception Breakpoint | stop where a `TypeError` is raised, not where it is reported |

Also useful: **Frames** (left of the Debugger tab) moves up the call stack to see
who passed the bad value; **right-click a snippet file → Debug** works for the
reproductions in `ISSUE.md`; and **Find Usages** (Alt+F7) and **Go to
Declaration** (Ctrl+B / Cmd+B) are quicker than reading the file top to bottom.

The same moves in plain pdb, if PyCharm misbehaves on the day: `pytest -x --pdb`,
then `w` (stack), `u`/`d` (up/down a frame), `p expr`, `n` (next), `s` (step
into), `c` (continue), `ll` (list the function), `q` (quit). `breakpoint()` on
any line stops there too (remove it before you finish).

## Rubric dimensions practiced

- Navigating a large, idiomatic code base you have never seen: schema nodes,
  types, validators and the error tree
- Using failing unit tests and small reproductions to localize a problem
  quickly, then confirming the hypothesis before changing code
- Making minimal, well-scoped fixes without collateral changes
- Prioritizing under time pressure and communicating: state hypotheses out
  loud, explain what each experiment showed, summarize each fix in one or two
  sentences

## Rules

- The tests are the spec. Never edit or delete existing tests (and do not
  change `pytest.ini`). Adding NEW tests in a new file under `tests/` is fine.
- Change only the library code under `src/colander/`.
- Do not upgrade or swap dependencies, and do not compare against a downloaded
  or installed copy of Colander.
- Any tooling is fine: a debugger, print statements, `git diff`, `git grep`,
  `git stash`. The repository has a single commit, so history will not help.
