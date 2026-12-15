# int_m2_bikemap: ride maps

<!-- quickstart:start -->
## Quick start

Work on a fresh copy so this folder stays untouched (from the repository root):

```bash
cp -R onsite_kits/int_m2_bikemap ~/attempt-int_m2_bikemap && cd ~/attempt-int_m2_bikemap
git init -q && git add -A && git commit -qm start      # so `git diff` shows only your changes
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m pytest -q
```

Then start a 60-minute timer, read `SPEC.md` and `DOCS.md` and start working.

```bash
pytest -q                          # whole test suite
pytest -q -x                       # stop at the first failure
pytest -q --lf                     # rerun only the tests that failed last time
pytest -q tests/test_geo.py        # one file
pytest -q "tests/test_geo.py::test_zero_distance"
                                   # one test (copy ids from the failure output)
pytest -q -k "some_name"           # tests whose names match
pytest -q -s                       # show your print() output
pytest -x --pdb                    # open the debugger at the first failure
```


Tips:
- At the `(Pdb)` prompt: `w` shows the call stack, `u`/`d` move up/down a frame, `p expr` prints, `n` next line, `s` step into, `c` continue, `ll` lists the function, `q` quits. `breakpoint()` in any line of code stops there too (remove it before you finish).
- The tests start their own copy of the mock API; you only need to run it yourself to explore.
- Print the raw JSON of one response before writing parsing code (`pytest -q -s` shows prints).
- Add your own tests in a new file under `tests/`; never edit the existing ones.
<!-- quickstart:end -->

## Goal

You maintain `bikemap`, a small Python library that turns rides recorded on bike computers into
maps and statistics using the Pathfinder maps API. Read `DOCS.md` (the API and the
ride file format) and `SPEC.md` (the task), then implement Part 1. Look at the raw
data first (`data/ride_canal_loop.geojson`, a landmarks page from the API) before
writing code.

Repository map:

- `bikemap/` - the library: models, geo helpers, timestamps, PNG helpers, error types
  (there is no HTTP client code yet: you write the API calls)
- `mock_map/` - local copy of the Pathfinder API (`python -m mock_map`)
- `data/` - a recorded ride and the landmarks served by the local API
- `scenarios/` - scenario files for the local API
- `tests/` - existing test suite

Run the local API in one terminal and try calls from another (the health endpoint
needs no key):

```
python -m mock_map
curl http://127.0.0.1:8700/v1/health
```

## Time limit

60 minutes in total: about 10 minutes for setup and reading, then about 45-50 minutes
of work. The spec has more parts than most people finish; get each part correct
before moving on.

## Rubric dimensions practiced

- Reading API docs carefully
- Authenticated HTTP calls and pagination
- Data modeling
- Correctness on edge cases
- Error handling
- Code structure
- Testing
- Communication (talk through decisions as you go)

## Rules

- Do not edit the existing tests. Add your own tests for the code you write.
- All five parts are in `SPEC.md`. Do them in order and finish (or decide to stop)
  one part before starting the next.
- Use only the standard library plus what `requirements.txt` lists (`requests` and
  `pytest`; no imaging libraries are needed: the API draws the image).
