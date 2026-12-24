# pypractice — Python interview practice

A small local web app for interview prep in Python, built for a Java engineer making the
switch. It leads with **real-world coding rounds** (messy data, business rules, scale),
product engineering and applied-AI problems, with classic DSA (graphs, queues, caching) as
warm-ups, plus **system design** practice. It also has a 4-week [study plan](STUDY_PLAN.md),
and a [Python Reference](PYTHON_REFERENCE.md) covering the standard library and Python for Java developers.

## Run it

Needs **Python 3.10+** (interviews use modern Python, and so does this app). macOS's built-in
`python3` is 3.9, so install a newer one first: `brew install python@3.12` (or from python.org).

```bash
python3.12 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000.

## What's inside

| Page | What it does |
|---|---|
| **Onsite kits** (`onsite_kits/`) | Mock onsite rounds: five Bug Squash repositories (Mako, Colander and the Moshi-style streamjson, each with three planted bugs, a payments toolkit, and requests with the 307 redirect bug) and the BikeMap integration with a local mock API. See `onsite_kits/README.md` |
| **Kits & IDE** (`/kits`, `/kit/<id>`) | Each kit as a .zip for PyCharm or VS Code, and the four Bug Squash kits workable in the app: a file tree, an editor for every file (edits saved in the browser, reset per file or all), pytest with *Run failed*, a 60-minute timer and the step debugger across the library and the tests. Also "download every problem", a PyCharm setup guide and the debugger keys side by side |
| **Debugging guide** (`/debugging`) | Debugging Python for Java developers: reading a traceback, the exceptions to expect and what they usually mean, silent bugs (mutable defaults, aliasing, truthiness, `//` and `%` on negatives), the step-by-step method, and the app, PyCharm, VS Code and pdb controls side by side. The app's debugger follows **PyCharm rules** by default (pauses at breakpoints only, no stepping back, pass/fail at the end), with a quick guide in its panel |
| **Debugger** (problem pages and kits) | Click a line number for a breakpoint (with an optional condition), then **Debug** a test case or your own custom case. The run is recorded (`debugger.py`, `sys.settrace`), so you can step over (F8), into (F7), out (Shift+F8), resume (F9) and also step **back**; it shows variables (changes highlighted), watch expressions, the call stack (click a frame for its locals) and output, and can stop on exceptions. Up to 4,000 steps from the first breakpoint hit |
| **Download for your IDE** (problem pages, `tools/export.py`) | A problem as a folder: `solution.py` (your current code), `test_solution.py` (every app test case as a pytest test, part by part), `problem.md`, and the reference solution and editorial under `spoilers/`. Breakpoints in `solution.py` work in PyCharm and VS Code; time limits switch off while a debugger is attached. `python tools/export.py --all --out ~/practice` exports every problem |
| **Problems** (`/`) | 184 problems: Real-world (7), Multi-level (4), Product Engineering (1), Applied AI (4), Multi-part (6), Google L4 (34), Google Screen (7), Stripe (30), Bloomberg (27), Patterns (28), Graphs (5), Queues (4), Caching (4), Python OOP (2), Fundamentals (13, including a hands-on debugger tutorial), APIs (8). Filter by difficulty and by topic (Graphs, Dynamic programming, Parsing and simulation and so on); a topic shows its templates and a "which template?" guide. Shows solved ticks and best times |
| **Real-world** | Grounded multi-part rounds with no puzzle tricks: *Log Triage*, *Payment Reconciliation*, *Clinic Scheduling*, *Inventory Reorder*, *Normalize Nested Records* (flatten/unflatten JSON, CSV export), *Config Diff and Merge* (diff, deep merge, layered provenance) and *Monthly Sales Report* (Decimal parsing, pivot, fixed-width report). Each has scale tests that an O(n²) approach fails |
| **Google L4** | 34 algorithm rounds in the format Google L4 candidates report: one problem plus follow-ups (unlocked as parts) in 45 minutes. Design-a-structure (snapshot array, timestamped store, trimmed stream average, range overwrite, URL router), graphs and trees (word ladder, org chart with binary lifting, alien order, islands online, bottleneck paths, expression trees, template expansion), intervals (meeting rooms, on-call timelines, rental fleets, weighted job scheduling), DP and search (query segmentation, ski routes, split workload), each cross-referenced with LeetCode where one matches. Practise them with **Doc mode** (interview mode with no highlighting, autocomplete or running code) |
| **Google Screen** | 7 phone-screen questions reported in 2026, kept only where the full statement is known: tilting a 2048 board, distinct values per window, the median by quickselect, the root of the largest tree, longest-match tokenization with a trie, the largest value in two BSTs, and the largest island perimeter. One function each, with large timed tests |
| **Multi-level** | 90-minute progressive rounds, one class extended over 4 levels: *In-Memory DB* (scans, TTL, backup/restore), *Bank System* (top spenders, scheduled payments, merges, historical balances), *Cloud Storage* (largest files, user quotas, backups) and *Job Queue* (priorities, retries and dead letters, tenant limits, timeouts) |
| **Product Engineering** | *Build a Permit Tracker*: a Flask + SQLite backend built in 5 parts (create/validate, review workflow + audit history, search + pagination, persistence, an AI summary feature with caching), graded through Flask's test client |
| **Applied AI** | Multi-part problems for FDE / applied-AI roles: an LLM API client (retries, structured extraction, bounded concurrency), an agent tool-use loop, RAG chunking/ranking/evals, and a sensor-data pipeline. LLM problems run against a built-in mock of the Messages API, so no API key or network is needed |
| **Multi-part** | Question-bank style rounds (durable cache, IPv4/CIDR iterator, monster battle, file dedup, cluster messaging, GPU credits). Parts unlock one at a time as your tests pass; earlier parts' tests keep running; discussion follow-ups appear at the end |
| **Problem** (`/problem/<id>`) | Description, *Twists to try*, Java tips, test list, an **Editorial** for every problem (multi-part ones get one per part, revealed as each part unlocks), editor, *Run tests* (Ctrl/⌘+Enter), a **Test cases** panel (a pill per case with a pass/fail dot; the selected case shows each parameter by name, then Output next to Expected; **+** copies the selected case into an editable custom case, with an optional Expected, that runs on every Run and Submit), *Show solution*, a **timer** with target times (Easy 10 min, Medium 20 min), a **Complexity** estimate under every run (time and space read from your code's structure by `complexity.py`, with line-by-line reasons and the editorial's target for comparison), and a **Pythonic review** under every run: an AST check (`pythonic.py`) that flags Java habits (`range(len())`, `== None`, manual counting dicts, `+=` string building, camelCase, getters/setters…) with the idiomatic fix |
| **Interview mode** (toggle on any problem) | Only a few example tests are visible; the rest run hidden when you **Submit**. Solution, editorial and Java tips are hidden. You write your own `assert`s in a second editor. Parts unlock only on Submit. Finishing shows a **scorecard** (time per part, submissions, own asserts, style notes, an honest self-check) that you save to Progress |
| **Study Plan** (`/plan`) | 4-week sequence (fundamentals → core patterns → realistic problems → interview conditions) with a daily routine, rules for when to move on, a coding-round playbook, behavioural prep, and an optional applied-AI track |
| **Google** (`/google`) | Google's coding loop in one page: the rounds, what the interviewer writes up, a 45-minute round minute by minute, coding in a Google Doc, the 41 Google problems grouped by topic, the follow-up chain, Python traps, and BFS / union-find / topological sort / Dijkstra templates to write from memory |
| **Stripe** (`/stripe`) | The Stripe loop by stage, one tab each, with a stage overview, each stage's practice problems (with solved ticks) and its own contents. **Online assessment:** format and scoring, the ten reported questions in order with each one's trap, shared patterns, a minute-by-minute plan, Python traps and a cheat sheet. **Phone screen:** how the live round works (parts revealed one at a time, no test runner) and fourteen reported questions: a transaction fee calculator, invoice / payment reconciliation, an email subscription scheduler, business account verification (KYC), a merchant payout reserve calculator, a store closing-time penalty, a Stripe Capital loan ledger, an Accept-Language header parser (with q-weights), mutually ranked apartment swaps, a merchant payout scheduler, time slots from weekly working hours, factory cost across stages, a currency exchange rate converter and an RBAC role resolver. **Virtual onsite:** the five rounds from Stripe's interview guide (design, Bug Squash, AI-enabled programming, integration, experience & goals) with a setup checklist, a debugging method, reported questions for each round, two runnable practice problems (a transaction rule parser and the BikeMap integration) and onsite coding problems (a bitmap text renderer, URL segment compression, support task assignment, and moving money between accounts) |
| **Bloomberg** (`/bloomberg`) | The Bloomberg loop in three stages, built from Bloomberg's 2026 candidate guide plus 2025–2026 reports. **Technical screen (90 minutes, two problems):** the guide's day-1 screen and day-2 coding round combined: the format and timing, the four scoring criteria, interviewers' advice, a stdin template, 35 reported questions in one table (date, which round, pattern, what's probed), fourteen timed mock rounds, the guide's practice list mapped to problems here, answers to the language questions the guide lists (threads and the GIL, thread safety, memory, OOP, errors, with the Java contrast), and the Underground System variant. Practice covers every reported question: 27 Bloomberg problems (from Add Two Numbers II, Candy Crush 1D and round-robin schedules to Wordle with a minimax solver, LRU then LFU behind a pluggable policy, subway connectivity, Valid Triangle Number, N-ary Huffman decoding and Top K Frequent Words with a stream) plus links to existing ones (Decode String, Merge Intervals, Validate BST, Meeting Rooms II, LRU Cache, Word Search, Trapping Rain Water, Underground System, and the random-pick pool for the lottery question). **System design:** the round's format, preparing a design you built, and practice prompts. **Leadership & HR:** the themes asked, stories mapped to Bloomberg's values, why Bloomberg, questions to ask, and what HR covers |
| **System Design** (`/system-design`) | Four tabs. **The round**: the five-step delivery framework with timings, a clarifying-question checklist, what's scored. **Cheat sheet**: latency, capacity and availability numbers, core concepts, communication patterns, key technologies (Redis, Kafka, Postgres, DynamoDB, Cassandra, Elasticsearch, S3, SQS, etcd), patterns, and reliability, security and observability (rate limiting, OAuth 2.0, OWASP API Top 10, Prometheus, Grafana, SLOs). **Worked designs**: 12 full answers (URL shortener, chat, news feed, video, ride hailing, Netflix-scale streaming, e-commerce, rate limiter, notifications, file sync, job scheduler, payments), each with estimates, entities, API, an architecture diagram with numbered flows, and deep dives. **Practice prompts**: 18 deliberately vague prompts (4 applied-AI ones: government permits, hospital, LLM gateway, eval & monitoring; 3 Google Solution Design ones; 2 Bloomberg-style ones: live market data and price alerts) with a 45-min mock timer, notes, and reveal-after sections |
| **Role Prep** (`/fde`) | Prep for AI product engineer / deployed roles: what Brain Co.'s AI Product Engineer postings ask for, React + TypeScript drills that build a UI on your Permit Tracker API, a TypeScript-for-Java cheat sheet, and 9 customer role-plays (discovery, writing the spec, prioritising, pilot scoping, a hallucination in front of the client, air-gapped constraints, scope creep, explaining accuracy, proving ROI) |
| **Playground** (`/playground`) | Run any snippet and see its `print` output |
| **Autocomplete** (every editor, toggle in the editor bar) | Type-aware completion: infers types from assignments, annotations, loops, chained calls, indexing and `self.` attributes, and lists your own classes' methods. Fuzzy matching (`mc` → `most_common`), keyword arguments inside calls, a docs panel (signature, what it does, cost, return type, example, Java equivalent) and a signature tooltip with the current argument highlighted. Picking a method adds its parentheses; picking a stdlib name adds its import |
| **Python Q&A** (`/python-interview`) | Two tabs. Technical discussion: 78 interview questions with model answers hidden until you click (fundamentals, collections, functions, OOP, iterators and generators, decorators, scope and closures, advanced Python, the GIL and concurrency, DSA, practical Python, APIs, databases, testing, Git, backend). Cheatsheets: one screen per topic, including threading, multiprocessing, async/await and Flask / FastAPI / Django side by side. Every Python example runs in the test suite |
| **Python Reference** (`/reference`) | One reference, with Java → Python syntax, HTTP, interview patterns and LLM apps in §24–28. The standard library in depth: how to choose a data structure, and the methods of str/list/dict/set, `collections`, `heapq`, `bisect`, `itertools`, `functools`, dataclasses, pathlib, csv/json, datetime, `re`, Decimal, generators, concurrency, logging. Every example is checked by `tools/check_reference.py` |
| **Drills** (`/drills`) | 138 fluency drills of 1½–5 minutes across 17 sections (built-ins, strings, dicts, `collections`, sorting, heapq/bisect, itertools, dataclasses, generators, datetime, regex, CSV/JSON, Decimal, errors, and 21 *fix the bug* drills). A daily spaced-repetition queue: solve on target and a drill comes back in 1, 2, 4, 8… days; miss it and it comes back tomorrow. The idiomatic answer is shown after each pass |
| **Quiz** (`/quiz`) | 61 *what does this print?* questions on the Python behaviour Java engineers get wrong (closures, copying, identity, scope, slicing, numbers, classes). Multiple choice with explanations, spaced repetition, phone-friendly |
| **Progress** (`/progress`) | Dashboard from your browser history: streak and activity, a redo queue (over target, solution used, many failed runs), results by category, weakest topics, drill and quiz mastery, saved interview scorecards, and export/import of your progress |
| **Mock API** (`/mock/...`) | In-memory REST API the API problems call: users, paginated orders, todos (POST), login + bearer token, a flaky 503 endpoint, `/echo`, and a mock LLM at `/mock/llm/v1/messages` (`mock_llm.py`). Open `/mock` for the list |

Your code is saved in the browser (localStorage) as you type.

## How it works

- `runner.py` writes your code to a temp dir and runs `harness.py` in a **separate Python
  process** (per-test time limits, 20 s overall), which calls your function with each test's arguments and
  reports return values, `print` output and tracebacks.
- API problems receive `base_url` (pointing at `/mock` on this same server) as their
  first argument, so they make real HTTP calls.
- The editor is CodeMirror loaded from a CDN; offline it falls back to a plain textarea.
- Drills (`drills/`) are tiny function-mode problems graded by the same runner; quiz answers are
  checked by actually running each snippet. `python tools/check_content.py` validates both (the
  test suite runs it too), including that every reference solution passes the Pythonic review.
- Progress (activity log, spaced-repetition boxes, scorecards) lives in localStorage; the
  Progress page can export and import it.

> ⚠️ The app executes whatever code you type, so it binds to `127.0.0.1` only. Don't
> expose it on a network.

## Static build (no server)

`tools/build_static.py` renders every page with the Flask app and writes a static version to
`build/static/`: one page with in-page routes, plus Python running in the browser via
[Pyodide](https://pyodide.org) in a Web Worker (`web/worker.js`, `web/local.js`,
`web/web_runner.py`). Time limits are scaled for WebAssembly, and a test that overruns is
stopped by terminating the worker and resuming on a fresh one. Problems that call the mock
HTTP API can be read but not run there. Progress lives in that site's browser storage. The
Bug Squash kits run pytest in the browser too (pure-Python wheels from `--wheels`).

```bash
npm pack pyodide@0.26.4 codemirror@5.65.16 && tar xzf pyodide-0.26.4.tgz && mkdir cm && tar xzf codemirror-5.65.16.tgz -C cm
pip download tzdata --no-deps -d wheels
pip download --no-deps --only-binary :all: --python-version 3.12 --platform any -d kitwheels \
    pytest==8.3.3 pluggy==1.5.0 iniconfig==2.0.0 packaging==24.1 translationstring==1.4 iso8601==2.1.0
# plus a pure-Python MarkupSafe wheel in kitwheels/ (see WHEELS in tools/build_static.py)
python tools/build_static.py --pyodide package --tzdata wheels/tzdata-*.whl --codemirror-css cm/package/lib/codemirror.css --wheels kitwheels
```

## Adding a problem

Append a dict to `problems/focus.py`, `problems/algorithms.py` or `problems/api.py` (multi-part rounds go in `problems/multipart.py`, `problems/realworld*.py`, `problems/levels_*.py` or `problems/applied_ai.py`; drills and quiz items go in a module under `drills/`, see `drills/__init__.py` for the format):

```python
{
    "id": "my-problem", "title": "My Problem", "difficulty": "Easy",
    "category": "Fundamentals", "tags": ["list"],  # one of CATEGORY_ORDER in problems/__init__.py
    "entry": "my_func",                      # function the tests call
    "description": "...markdown...",
    "java_tip": "...markdown...",
    "starter": "def my_func(nums):\n    pass\n",
    "solution": "def my_func(nums):\n    return sum(nums)\n",
    "tests": [{"args": [[1, 2, 3]], "expected": 6}],
    # optional: "compare": "unordered" | "unordered_nested" | "float"
    # optional: "mode": "class"  (LeetCode-style operations/arguments tests)
    # optional: "needs_base_url": True  (API problems)
    # optional: "followups": ["twist 1", "twist 2"]  (shown as "Twists to try")
}
```

Multi-part problems (`problems/multipart.py`) use `"mode": "script"`: each test is a
Python snippet that runs with the solution's names in scope plus a fresh `tmpdir`, and
stores its answer in `result`. Tests carry a `"part"` number, the problem has `"parts"`
(title + description) and `"discussion"` prompts. Test-only helpers (cluster
simulator, file-tree fixtures, read tracking) live in `practice_helpers.py`.

Then run the tests — they check every reference solution passes and every starter fails:

```bash
python -m pytest -q
```
