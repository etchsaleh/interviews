# requests: an upload that hangs after a redirect

<!-- quickstart:start -->
## Quick start

Work on a fresh copy so this folder stays untouched (from the repository root):

```bash
cp -R onsite_kits/rep5_bug_squash_requests ~/attempt-requests && cd ~/attempt-requests
git init -q && git add -A && git commit -qm start      # so `git diff` shows only your changes
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m pytest -q
```

Starting state: `2 failed, 611 passed, 15 skipped, 4 deselected, 1 xfailed`. The whole
suite takes a little over three minutes, two of them spent on the two failing tests:
each one hangs until the 60-second timeout stops it (`Failed: Timeout (>60.0s)`), and
the hang is the symptom. Once both pass, the suite takes about 80 seconds. Then start a
60-minute timer, read `ISSUE.md` and start working.

```bash
pytest -q                          # whole test suite (slow: see above)
pytest -q --lf                     # rerun only the tests that failed last time
pytest -q tests/test_requests.py -k "redirect"
                                   # tests whose names match
pytest -q --timeout=10 --lf        # fail a hanging test sooner while you investigate
pytest -q -s                       # show your print() output
pytest -x --pdb                    # open the debugger at the first failure
```

Tips:
- Pick ONE failing test, rerun only it while you investigate, then run the whole suite at the end.
- Compare what the failing tests send with a similar test that passes.
- `git diff` before you say you are done: the change should be small and explainable.
  `git stash` / `git stash pop` compares behaviour with and without it.
<!-- quickstart:end -->

## Goal

This repository is a copy of [requests](https://github.com/psf/requests) 2.34.2,
the Python HTTP library (licence and changes in `NOTICE.md`). One user report,
in `ISSUE.md`, describes a problem in it. The existing test suite starts a local
httpbin server for its HTTP tests, so it runs offline.

Your task: find the root cause in the library code and fix it so that

- the behaviour described in `ISSUE.md` is correct, and
- the complete existing test suite passes.

Aim for a small, targeted change. Be ready to explain how you found the
problem, why your change is the right one, and what else the same cause
affects. A fix that only makes the reproduction pass (for example by treating
file objects differently in one place) is weaker than one at the root cause.

`pip install -r requirements.txt` installs this folder in editable mode, so
edits under `src/requests/` take effect immediately, in the tests and in the
snippet from `ISSUE.md`. The library is about a dozen modules; the request
flow runs through `api.py`, `sessions.py`, `models.py` and `adapters.py`.

Four tests are left out (the `4 deselected`, set in `pyproject.toml`):
`TestTimeout::test_connect_timeout` and `TestTimeout::test_total_timeout_connect`
expect a connection to the unroutable address `10.255.255.1` to time out, which
fails differently behind a proxy or on some networks. They have nothing to do
with the report. `requirements-dev.txt` is upstream's own file and is test data
here (three tests upload it); install from `requirements.txt`.

## Time limit

60 minutes: about 10 minutes for setup and reading, then roughly 45-50 minutes
of debugging. Stop when the timer ends, even if something is still failing.
There is one planted bug, so use the spare time to explain the cause, check
your fix against the related tests and say what you would add as a regression
test.

## Debugging in PyCharm

The real round is on your own machine, in your own editor, and interviewers like
to see a debugger used well. Set PyCharm up once on this kit before the day:

1. **Open the folder** (`~/attempt-requests`) as a project.
2. **Interpreter**: Settings → Project → Python Interpreter → Add Interpreter →
   Add Local Interpreter → existing environment, and pick `.venv/bin/python`
   from the folder.
3. **Test runner**: Settings → Tools → Python Integrated Tools → Testing →
   Default test runner: `pytest`.
4. **Check it**: open `tests/test_requests.py`, click the green arrow next to a
   failing test and choose **Debug**. A breakpoint (click in the gutter) inside
   `src/requests/sessions.py` should stop there. If it does, you are ready.

The 60-second timeout stands down while a debugger is attached (PyCharm's or
pdb), so it never stops a test you are paused in. The flip side: if you resume a
failing test under the debugger, it hangs until you press the red Stop button.

Moves worth practising (default keymap; on macOS some differ, as the Run menu shows):

| Move | Key (Windows/Linux) | Use it to |
|---|---|---|
| Step Over | F8 | run the current line, stay in this function |
| Step Into | F7 | follow a call into the library |
| Step Out | Shift+F8 | finish this function, back to the caller |
| Resume | F9 | run to the next breakpoint |
| Evaluate Expression | Alt+F8 | call methods or try a fix on live values while paused |
| Conditional breakpoint | right-click the breakpoint | stop only when e.g. `resp.status_code == 307` |
| Exception breakpoint | Run → View Breakpoints → + → Python Exception Breakpoint | stop where an exception is raised, not where it is reported |

Also useful: **Frames** (left of the Debugger tab) moves up the call stack to see
who passed the bad value; **right-click the snippet file → Debug** works for the
reproduction in `ISSUE.md`; and **Find Usages** (Alt+F7) and **Go to
Declaration** (Ctrl+B / Cmd+B) are quicker than reading a file top to bottom.

The same moves in plain pdb, if PyCharm misbehaves on the day: `pytest -x --pdb`,
then `w` (stack), `u`/`d` (up/down a frame), `p expr`, `n` (next), `s` (step
into), `c` (continue), `ll` (list the function), `q` (quit). `breakpoint()` on
any line stops there too (remove it before you finish).

## Rubric dimensions practiced

- Navigating a widely used code base you may know as a user but not from the
  inside: sessions, prepared requests and the redirect loop
- Using failing tests and a small reproduction to localize a problem
  quickly, then confirming the hypothesis before changing code
- Making a minimal, well-scoped fix at the root cause, without collateral changes
- Communicating: state hypotheses out loud, explain what each experiment
  showed, summarize the fix in one or two sentences

## Rules

- The tests are the spec. Never edit or delete existing tests (and do not
  change the pytest settings in `pyproject.toml`). Adding NEW tests in a new
  file under `tests/` is fine.
- Change only the library code under `src/requests/`.
- Do not upgrade or swap dependencies, and do not compare against a downloaded
  or installed copy of requests.
- Any tooling is fine: a debugger, print statements, `git diff`, `git grep`,
  `git stash`. The repository has a single commit, so history will not help.
