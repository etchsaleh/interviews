# Stripe onsite practice kits

Full, offline rehearsals of two Stripe onsite rounds (Bug Squash and Integration). Each folder is what the candidate gets:
run it on your own machine, in your own editor, with a 60-minute timer, as in the real round.
Each kit's `README.md` has the quick start and the rules. No AI assistants for these rounds.
The app's **Kits & IDE** page (`/kits`) downloads each kit as a .zip and opens four of the Bug Squash
kits in the browser (not requests) (editor, pytest, step debugger); the starting states there are listed on the page.

| Round | Kit | What you do | Starting state |
|---|---|---|---|
| Bug Squash | [`rep_bug_squash_mako_3bugs`](rep_bug_squash_mako_3bugs) | A vendored copy of the Mako template engine (MIT licence, `LICENSE` inside) with three bugs in unrelated subsystems, described as user reports in `ISSUE.md` | `6 failed, 511 passed` |
| Bug Squash | [`rep3_bug_squash_colander`](rep3_bug_squash_colander) | A copy of the Colander 2.0 validation library (Repoze licence, `LICENSE.txt` and `COPYRIGHT.txt` inside) with three planted bugs, described as user reports in `ISSUE.md`. Its `README.md` also has a PyCharm debugger checklist | `19 failed, 500 passed` |
| Bug Squash | [`rep4_bug_squash_streamjson`](rep4_bug_squash_streamjson) | `streamjson`, a streaming JSON library (reader, writer, dataclass binding) written for this kit on the design of Square's Moshi (`NOTICE.md`), with three planted bugs in separate subsystems, described as user reports in `ISSUE.md`. Its `README.md` also has a PyCharm debugger checklist | `33 failed, 272 passed` |
| Bug Squash | [`rep2_bug_squash_paykit`](rep2_bug_squash_paykit) | `paykit`, a small payments toolkit (HTTP client with retries, money and currency, webhooks, ledger) with many failing tests; choosing what to fix first is part of it | `10 failed, 9 passed` |
| Bug Squash | [`rep5_bug_squash_requests`](rep5_bug_squash_requests) | A copy of requests 2.34.2, the HTTP library (Apache-2.0, `LICENSE` and `NOTICE.md` inside), with one planted bug: a `POST` whose body is a file object hangs after a `307` redirect. The failing tests hang until a 60-second timeout fails them; the suite runs offline against a local httpbin server. Its `README.md` also has a PyCharm debugger checklist. Download-only | `2 failed, 611 passed, 15 skipped, 4 deselected, 1 xfailed` |
| Integration | [`int_m2_bikemap`](int_m2_bikemap) | Turn a GeoJSON ride into a rendered map and statistics through a local mock maps API (`python -m mock_map`): 5 parts in `SPEC.md`, API reference in `DOCS.md` | `39 passed` (part 1 is new code) |

Requires Python 3.11+ and git; everything else installs from each kit's `requirements.txt` and
runs offline afterwards.

```bash
cp -R onsite_kits/rep_bug_squash_mako_3bugs ~/attempt-mako && cd ~/attempt-mako
git init -q && git add -A && git commit -qm start      # so `git diff` shows only your changes
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m pytest -q
```

Rules for every kit: don't edit the existing tests (add new ones in a new file), change only
the library code, think out loud, and stop when the timer ends. Answer keys aren't included.
The app has a quicker, browser-based version of the integration task:
the *BikeMap: Ride to Map Integration* problem.
