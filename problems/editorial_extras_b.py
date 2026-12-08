"""Extra editorial sections for the multi-part problems.

"How to spot it", "Brute force" and "Walkthrough" are added to part 1; "Follow-ups" (beyond
the problem's last part) is added to the last part.
"""

EXTRAS = {
    # ------------------------------------------------------------ real-world
    "rw-log-triage": {
        "spot": "messy text lines with a fixed shape: one anchored regex per line with `fullmatch`, "
                "count the rejects, never crash on a bad line.",
        "brute": "`line.split(\" \")` and indexing fields: works on clean lines, but every validation "
                 "(method, status, `ms` suffix, extra spaces) becomes its own `if`, and one forgotten "
                 "check crashes on bad input.",
        "walk": """on four lines:

```
"2026-03-01T10:00:05Z GET /api/permits/17 200 123ms user=u42"   fits -> entry, ts 1772359205
"2026-13-01T10:00:05Z GET / 200 5ms"                           regex fits, month 13 -> skipped 1
"2026-03-01T10:00:06Z FETCH / 200 5ms"                         unknown method -> skipped 2
""                                                             blank -> ignored, not counted
```""",
        "follow": "a multi-gigabyte log: iterate lines lazily (a generator over the file), keep only "
                  "aggregates, and never build the full entry list. Timestamps with offsets: "
                  "`datetime.fromisoformat` handles `+02:00`. Log formats that change mid-file: try a list "
                  "of patterns in order.",
    },
    "rw-reconcile": {
        "spot": "CSV exports plus money: the `csv` module for quoting, `Decimal` for parsing, integer "
                "cents everywhere after that.",
        "brute": "`line.split(\",\")` breaks on quoted descriptions with commas; `float` money gives "
                 "`1.005 * 100 = 100.49999...`. Both pass the happy path and fail on real exports.",
        "walk": """of the bank export:

```
line 2  01/03/2026,"ACME STEEL, INV-1001",(1,250.00)  -> 2026-03-01, -125000 cents
line 3  31/02/2026,Fee,10.00                          -> no 31 February: errors [3]
line 4  02/03/2026,Fee,12.345                         -> 3 decimals: errors [3, 4]
```""",
        "follow": "one bank payment covering several invoices: search small subsets of open ledger "
                  "items within a date window for an exact sum. Several currencies: match only within a "
                  "currency, convert at the transaction date's rate. Keep an audit trail of why each "
                  "match was made.",
    },
    "rw-clinic-scheduler": {
        "spot": "times of day and overlaps: convert `\"HH:MM\"` to minutes once, and use half-open "
                "intervals where `[a, b)` and `[c, d)` overlap exactly when `a < d and c < b`.",
        "brute": "a minute-by-minute boolean array for the day, marking bookings, then checking each "
                 "candidate's minutes: correct and fine for one day (1,440 cells), just more code than the "
                 "overlap test.",
        "walk": """on hours `[["09:00", "12:00"]]`, booking `["09:30", "10:00"]`, duration 30:

```
09:00  [540, 570) vs booking [570, 600): no overlap   keep
09:15  [555, 585)  overlaps                           skip
09:30, 09:45       overlap                            skip
10:00  [600, 630)  starts as the booking ends         keep
...    11:30 is the last start (11:30 + 30 = 12:00)
```""",
        "follow": "several days and time zones: store UTC datetimes and convert at the edges (DST days "
                  "have 23 or 25 hours). Two patients booking the same slot at once: the check and the "
                  "insert must be one transaction (a unique constraint on doctor and start time).",
    },
    "rw-inventory-reorder": {
        "spot": "a stream of events that changes state: **replay** them in order into a dict.",
        "brute": "recomputing each SKU's stock from all its events whenever you need it: O(events) per "
                 "query instead of once.",
        "walk": """of a short event list:

```
receive VALVE-2 10   {VALVE-2: 10}
issue   VALVE-2 3    {VALVE-2: 7}
issue   PUMP-1 2     {VALVE-2: 7, PUMP-1: -2}      (unseen SKU starts at 0)
count   VALVE-2 5    {VALVE-2: 5, PUMP-1: -2}      (a count overwrites)
negative -> ["PUMP-1"]
```""",
        "follow": "several warehouses: key by `(warehouse, sku)` and report per site. Events arriving "
                  "late: sort by event time before replaying, or keep snapshots and replay from the last "
                  "one before the late event. Reorder points from demand: average daily issues × lead "
                  "time plus a safety stock.",
    },
    "rw-json-normalize": {
        "spot": "nested data to flat columns is a **recursive walk** carrying the path so far, writing "
                "leaves into one shared output dict.",
        "brute": "returning a new dict from every level and merging with `{**out, **sub}` copies the "
                 "growing result at each level: quadratic on a shipment with 20,000 items.",
        "walk": """on `{"id": "S1", "origin": {"geo": {"lat": 1}}, "tags": ["a"], "items": [{"sku": "P"}], "meta": {}}`:

```
id                     scalar                  "id": "S1"
origin -> geo -> lat   nested dicts            "origin.geo.lat": 1
tags                   list of scalars: kept   "tags": ["a"]
items                  list with a dict        "items.0.sku": "P"
meta                   empty dict: kept        "meta": {}
```""",
        "follow": "keys that contain dots: escape them (`a\\.b`) or use a tuple path. Files too big for "
                  "memory: stream records (`ijson`, or JSON Lines) and write CSV rows as you go, which "
                  "needs the column set up front (a first pass, or a fixed schema).",
    },
    "rw-config-diff": {
        "spot": "comparing two trees: walk both **together** over the union of keys, recursing only "
                "where both sides are dicts.",
        "brute": "flatten both configs to `{path: value}` and compare the two flat dicts. That works, "
                 "but it reports every leaf of an added dict separately instead of one line.",
        "walk": """on `old = {"alarms": {"spo2_low": 90, "silence_s": 120}}` and
`new = {"alarms": {"spo2_low": 88, "rr_high": 30}, "ehr_sync": {"interval_s": 300}}`:

```
alarms        dicts on both sides: recurse
  rr_high     only in new     + alarms.rr_high: 30
  silence_s   only in old     - alarms.silence_s: 120
  spo2_low    90 vs 88        ~ alarms.spo2_low: 90 -> 88
ehr_sync      only in new     + ehr_sync: {"interval_s": 300}
sort the lines by path
```""",
        "follow": "lists compared element by element (`difflib.SequenceMatcher` finds inserted and "
                  "removed items). Output as JSON Patch (RFC 6902) so tools can apply it. Rules that "
                  "ignore noisy keys (timestamps, version stamps).",
    },
    "rw-sales-report": {
        "spot": "hand-typed exports: **validate the text with a strict pattern, then convert**, and count "
                "what you reject.",
        "brute": "`float(price)` and `int(units)` in a `try`: accepts `\"NaN\"`, `\"1e3\"`, `\"+3\"` and "
                 "turns `19.99` into 1998 cents.",
        "walk": """of four rows:

```
["2026-01-15", "North", "Glucose strips", "12", "19.99"]   ok: 1999 cents, amount 23988
["2026-02-30", "North", "Gauze", "2", "4.50"]              no 30 February -> bad 1
["2026-01-16", "South", "Gauze", "1.5", "4.50"]            units not whole -> bad 2
["2026-01-17", "East", "Masks", "3", "$1,299.00"]          ok: 129900 cents, amount 389700
```""",
        "follow": "European formats (`1.299,00`): parse per locale, never guess per row. Refund lines "
                  "with negative units: a separate, explicit rule. Exports too big for memory: "
                  "`csv.reader` over the open file, aggregating as you go.",
    },

    # ------------------------------------------------------------ multi-level
    "ml-inmemory-db": {
        "spot": "a multi-level class round: choose the **core structure the later levels will extend** "
                "(here a dict of dicts), and keep every method O(1) from level 1.",
        "brute": "a list of `(key, field, value)` tuples: every operation scans it, and the "
                 "100,000-operation test times out.",
        "walk": """of the example:

```
set(1, user1, name, ann)    {user1: {name: ann}}
get(2, user1, name)         "ann"
get(3, user1, age)          None
delete(4, user1, name)      True     record now empty: removed -> {}
delete(5, user1, name)      False
```""",
        "follow": "beyond backups: thread safety (one lock around each public method), durability "
                  "(append every write to a log file and replay it on start), and a memory cap with LRU "
                  "eviction of whole records.",
    },
    "ml-bank-system": {
        "spot": "money between accounts: one dict of balances, and **validate everything before changing "
                "anything**, so a rejected request leaves no trace.",
        "brute": "accounts in a list scanned by id: O(n) per call. Debiting first and checking the target "
                 "afterwards loses money on failure.",
        "walk": """of the example:

```
create_account(1, a)      True     {a: 0}
create_account(2, a)      False
create_account(3, b)      True     {a: 0, b: 0}
deposit(4, a, 100)        100
transfer(5, a, b, 30)     70       {a: 70, b: 30}
transfer(6, a, b, 71)     None     70 < 71: nothing changes
deposit(7, zz, 5)         None
```""",
        "follow": "concurrency: a lock per account, always acquired in a fixed order (by id) to avoid "
                  "deadlock in transfers. Idempotency: callers send a transfer id, and a repeat with the "
                  "same id returns the first result. Multiple currencies: balances per `(account, "
                  "currency)`.",
    },
    "ml-cloud-storage": {
        "spot": "named items with O(1) add, lookup and delete: a dict from name to size is the single "
                "source of truth; later levels add indexes around it.",
        "brute": "a list of `(name, size)` pairs scanned per call: quadratic over hundreds of thousands "
                 "of files.",
        "walk": """of the example:

```
add_file(docs/a.txt, 10)    True     {docs/a.txt: 10}
add_file(docs/a.txt, 99)    False    size stays 10
get_file_size(docs/a.txt)   10
get_file_size(nope)         None
delete_file(docs/a.txt)     10       {}
delete_file(docs/a.txt)     None
```""",
        "follow": "directory listings by prefix: a sorted list with `bisect` (or a trie of path "
                  "segments). Storage dedup: key file contents by hash and count references. Quotas per "
                  "organisation: one more level of the same capacity checks.",
    },
    "ml-job-queue": {
        "spot": "\"highest priority first, then oldest\" with cancellations: a **heap of "
                "`(-priority, seq, id)`** plus a state dict, cancelling lazily.",
        "brute": "a list and `max(...)` on every `next_job`, `list.remove` on cancel: O(n) each, and the "
                 "60,000-job test times out.",
        "walk": """of the example:

```
submit a (1)    push (-1, 0, a)
submit b (5)    push (-5, 1, b)
submit c (5)    push (-5, 2, c)
submit b (9)    False: id used
next_job        pop (-5, 1, b) -> "b" running
cancel c        True: state cancelled (entry stays in the heap)
cancel b        False: running
next_job        pop (-5, 2, c) cancelled, skip; pop (-1, 0, a) -> "a"
next_job        heap empty -> None
```""",
        "follow": "many machines: a shared store with a visibility timeout (a job taken but not "
                  "acknowledged reappears, as in SQS). Durability: persist submissions before "
                  "acknowledging them. Weighted fairness between tenants: pick the tenant with the least "
                  "used share, then its best job.",
    },
    "product-permit-tracker": {
        "spot": "a product backend in stages: **an app factory** (`create_app`) holding its own state, "
                "validation that reports every bad field, then storage behind a small interface.",
        "brute": "module-level dicts for storage: the tests share state and fail in confusing ways, and "
                 "the persistence stage needs a rewrite.",
        "walk": """of three requests:

```
POST /applications {"applicant": "Ana", "address": "1 Main St", "type": "solar"}
  -> 201 {"id": 1, "applicant": "Ana", ..., "description": "", "status": "submitted"}
POST /applications {"applicant": "", "type": "barn"}
  -> 400 {"error": ..., "fields": ["address", "applicant", "type"]}
GET /applications/2
  -> 404 {"error": ...}
```""",
        "follow": "authentication and roles (applicants see their own; reviewers see all), an audit log "
                  "of every status change, schema migrations for the SQLite file, and rate limits on the "
                  "AI summary endpoint, which costs money per call.",
    },

    # ------------------------------------------------------------ applied AI
    "ai-llm-client": {
        "spot": "calling a JSON API by hand: one `requests.post` with the right headers and `json=`, "
                "then read the response's **list of content blocks**, not a single string.",
        "brute": "returning `reply[\"content\"][0][\"text\"]` passes a simple mock and breaks as soon as "
                 "the first block isn't text or the text is split.",
        "walk": """of one call:

```
POST /llm/v1/messages   x-api-key, anthropic-version: 2023-06-01, content-type: application/json
body {"model": ..., "max_tokens": 1024, "messages": [{"role": "user", "content": "Hi"}]}
reply content [{"type": "thinking", ...}, {"type": "text", "text": "Hel"}, {"type": "text", "text": "lo"}]
join the text blocks -> "Hello"
```""",
        "follow": "streaming responses (server-sent events, reading text deltas as they arrive); cost "
                  "tracking from `usage`; prompt caching for a long shared system prompt; a circuit "
                  "breaker that stops calling a provider that keeps failing.",
    },
    "ai-agent-loop": {
        "spot": "\"let the model use tools\" is a **loop**: call, run the requested tools, send the "
                "results back, stop when the model answers with text or the step budget runs out.",
        "brute": "a single call that hopes for a final answer: works for tasks that need no tools and "
                 "fails on all the others.",
        "walk": """of a one-tool task:

```
call 1   messages [user: task]
         -> stop_reason tool_use, block {id: t1, name: weather, input: {city: Oslo}}
         append the assistant content unchanged
         handlers["weather"](city="Oslo") -> "4C"
         append user [{"type": "tool_result", "tool_use_id": "t1", "content": "4C"}]
call 2   -> stop_reason end_turn, text "It's 4C in Oslo."   -> return it
```""",
        "follow": "human approval before dangerous tools (payments, deletes); trimming or summarising "
                  "old turns when the conversation outgrows the context window; tracking tokens and "
                  "stopping at a cost budget, not only a step count.",
    },
    "ai-rag-retrieval": {
        "spot": "overlapping chunks are a **sliding window** with step `max_words - overlap`, and the loop "
                "stops when a window reaches the end.",
        "brute": "slicing characters instead of words cuts words in half; recomputing word lists per "
                 "chunk is slower but correct.",
        "walk": """on `"a b c d e f g h i j"`, `max_words = 4`, `overlap = 1` (step 3):

```
start 0   "a b c d"    0 + 4 < 10: continue
start 3   "d e f g"    3 + 4 < 10: continue
start 6   "g h i j"    6 + 4 >= 10: reached the end, stop
```""",
        "follow": "chunk on sentence or heading boundaries, not fixed word counts; hybrid retrieval "
                  "(keyword scores plus embeddings) with a reranker; cache embeddings by chunk hash so "
                  "unchanged documents aren't re-embedded.",
    },
    "ai-sensor-pipeline": {
        "spot": "field data: a **per-line validator** that returns either a clean record or the first "
                "failing reason, in the order the spec lists them.",
        "brute": "one big `try/except` around the whole line loses which check failed, and `float()` "
                 "happily accepts `nan` and `inf`.",
        "walk": """of seven lines:

```
1  timestamp,sensor_id,metric,value       header: skipped
2  2026-03-01T10:00:05Z,s-7,temp_c,21.5   reading, ts 1772359205
3  # calibration                          comment: skipped
4  2026-03-01T10:00:05Z,s-8,temp_c        3 fields -> [4, "fields"]
5  2026-03-01T25:00:00Z,s-7,temp_c,20     hour 25 -> [5, "timestamp"]
6  2026-03-01T10:00:06Z,s-7,wind,3        -> [6, "metric"]
7  2026-03-01T10:00:07Z,s-7,humidity,nan  not finite -> [7, "value"]
```""",
        "follow": "late and duplicated readings in a live stream: deduplicate on `(sensor, metric, ts)` "
                  "and accept late data up to a watermark. Unit drift (a sensor switching to Fahrenheit): "
                  "range checks per metric that flag, rather than drop, suspicious values.",
    },

    # ------------------------------------------------------------ multi-part
    "mp-durable-cache": {
        "spot": "a bug hunt: write down the inputs that break the current code **before** changing it, "
                "then make the cache key canonical and hashable.",
        "brute": "`repr((args, kwargs))` as the key is hashable, but keyword order changes it "
                 "(`f(a=1, b=2)` vs `f(b=2, a=1)` miss each other).",
        "walk": """of the original key `(name,) + args + tuple(kwargs.values())`:

```
f(1, y=2)   ("f", 1, 2)
f(1, 2)     ("f", 1, 2)        same key, different call -> wrong cached value
f([1, 2])   ("f", [1, 2])      hashing a list -> TypeError
fixed: ("f", "[1]", '{"y": 2}')  vs  ("f", "[1, 2]", "{}")   distinct and hashable
```""",
        "follow": "several processes sharing the cache file: a file lock around reads and writes, or "
                  "SQLite, which handles it. A size cap in bytes rather than entries. Expiry per entry "
                  "(see LRU Cache with Expiry).",
    },
    "mp-ip-iterator": {
        "spot": "counting through structured values with carries (IPs, version numbers, clock times): "
                "**convert to one integer**, add, convert back.",
        "brute": "incrementing the last octet with per-octet carry logic: works, and is where the "
                 "`x.x.255.255` bugs hide.",
        "walk": """from `"10.0.0.254"`:

```
parse   (10 << 24) | (0 << 16) | (0 << 8) | 254 = 167772414
next -> "10.0.0.254"    value 167772415
next -> "10.0.0.255"    value 167772416
next -> "10.0.1.0"      the carry came for free
```""",
        "follow": "IPv6: the same trick with 128-bit integers (Python ints are unbounded), or the "
                  "standard library's `ipaddress` module, which also parses CIDR blocks. Say you'd use "
                  "it in production and hand-roll it in the interview.",
    },
    "mp-monster-battle": {
        "spot": "an OOP simulation: give each rule **one owner** (the monster owns health, the team owns "
                "\"who's next\", the battle owns turns and logging).",
        "brute": "one long function with lists of dicts: it passes part 1 and then every new rule "
                 "touches every line.",
        "walk": """of A = [Goblin 10 HP, 4 attack] vs B = [Orc 6 HP, 5 attack]:

```
Battle begins: A vs B
Goblin attacks Orc for 4 damage. Orc has 2 HP remaining.
Orc attacks Goblin for 5 damage. Goblin has 5 HP remaining.
Goblin attacks Orc for 4 damage. Orc is eliminated!
Battle ends: A wins!
```""",
        "follow": "a speed stat that decides turn order: a heap keyed by next action time. Status "
                  "effects with durations (poison for 3 turns): a list of effects ticked at the start of "
                  "each turn. Load monsters from data (JSON) instead of code.",
    },
    "mp-file-dedup": {
        "spot": "\"same content\" across many files means **group by a content hash**; equal hashes "
                "(SHA-256) mean equal bytes in practice.",
        "brute": "compare every pair of files byte by byte: O(n²) reads of every file.",
        "walk": """of three files:

```
root/a.txt     "hello"   sha256 2cf24dba...
root/x/b.txt   "hello"   sha256 2cf24dba...
root/c.txt     "world"   sha256 486ea462...
groups {2cf2...: [a.txt, x/b.txt], 486e...: [c.txt]}   keep 2+ -> [[a.txt, x/b.txt]]
```""",
        "follow": "millions of files on many machines: group by size first (free from `stat`), then hash "
                  "only the colliding sizes, map-reduce style. Repeated runs: cache each hash by "
                  "`(path, size, mtime)` and rehash only files that changed.",
    },
    "mp-cluster-messages": {
        "spot": "aggregating over a tree of machines with asynchronous messages: **scatter-gather** (ask "
                "every child, wait for all replies, combine, answer the parent).",
        "brute": "there's no shortcut: no node can see the whole tree. The common wrong version replies "
                 "after the first child answers, or assumes replies arrive in order.",
        "walk": """of a tree `r -> a, b` and `a -> c`, counting machines (one possible delivery order):

```
outside -> r "count"     r asks a and b          r waits for {a, b}
b is a leaf              b replies 1             r waits for {a}, sum 1
a asks c                 a waits for {c}
c is a leaf              c replies 1 to a        a done: replies 1 + 1 = 2
r gets 2                 r done: prints 1 + 1 + 2 = 4
```""",
        "follow": "machines that crash: a timeout per child, reporting a partial answer. Several jobs at "
                  "once: tag every message with a job id and keep per-job state. A general graph rather "
                  "than a tree: build a spanning tree first (the echo algorithm), ignoring messages from "
                  "nodes already visited.",
    },
    "mp-gpu-credits": {
        "spot": "balances over **time** with events arriving out of order: store events, and answer each "
                "query from the events at or before its timestamp.",
        "brute": "the part-1 scan over every grant per query is the right first answer; part 3 is where "
                 "it needs to scale.",
        "walk": """of four queries:

```
add_credit(a, 10, timestamp=10, expiration=20)   active 10..30
add_credit(b, 5, timestamp=25, expiration=5)     active 25..30
get_balance(9)    None
get_balance(26)   15
get_balance(30)   15      (both ends inclusive)
get_balance(31)   None
```""",
        "follow": "per-customer ledgers with an audit trail of every burn; burning the soonest-expiring "
                  "grant first (a heap by expiry); a ledger that must survive restarts (append-only event "
                  "log, rebuilt on start).",
    },

    # ------------------------------------------------------------ Google L4
    "g-random-pool": {
        "spot": "\"O(1) insert, delete **and** get-random\" needs two structures that cover each other's "
                "weakness: a list (random index in O(1)) and a dict from item to index (O(1) lookup), "
                "with **swap-with-last** removal. Weighted picks with updates add a Fenwick tree.",
        "brute": "a `set` and `random.choice(list(s))`: O(n) per pick. A plain list with `list.remove`: "
                 "O(n) per removal. Both are fine to say first; the 100,000-operation test rules them out.",
        "walk": """of add a, b, c, then remove a:

```
add a     servers [a]          pos {a: 0}
add b     servers [a, b]       pos {a: 0, b: 1}
add c     servers [a, b, c]    pos {a: 0, b: 1, c: 2}
remove a  last is c: move it to index 0, pop the end
          servers [c, b]       pos {c: 0, b: 1}
pick      random.choice(servers): c or b, 50 / 50
```""",
        "follow": "duplicates allowed (each copy counts once more: LeetCode 381): map each item to a "
                  "**set** of indices. Picks that must also be least-loaded (\"power of two choices\"): "
                  "pick two at random and send to the less busy one, which is what real load balancers "
                  "do. Many processes sharing one pool: each keeps a local copy fed by health-check "
                  "events; randomness still balances load without coordination.",
    },
    "g-snapshot-array": {
        "spot": "\"what was the value at version v?\" is **versioned data**: copy-on-snap first, then "
                "per-slot histories with binary search.",
        "brute": "copy the whole array on every snap. It's the part-1 answer: correct, simple, and "
                 "O(length) memory per snap, which part 2 rules out.",
        "walk": """of the example:

```
set(0, 5)    current [5, 0, 0]
snap() -> 0  snaps [[5, 0, 0]]
set(0, 6)    current [6, 0, 0]
set(2, 1)    current [6, 0, 1]
snap() -> 1  snaps [[5, 0, 0], [6, 0, 1]]
get(0, 0) -> 5    get(0, 1) -> 6    get(1, 1) -> 0
```""",
        "follow": "persist snapshots to disk (append the edits of each version to a log); many "
                  "concurrent writers (snap must see a consistent state: a lock or a version counter "
                  "read once); compress long histories by dropping versions nobody can query any more.",
    },
    "g-timestamped-store": {
        "spot": "\"the latest value at or before time t\" is **sorted timestamps plus `bisect_right`**.",
        "brute": "keep every write in a list and scan for the largest timestamp `<= t`: O(n) per `get`.",
        "walk": """of the example:

```
set(dark_mode, on, 10)     times [10]           values [on]
set(dark_mode, off, 30)    times [10, 30]       values [on, off]
set(dark_mode, beta, 20)   insert at 1          times [10, 20, 30]   values [on, beta, off]
get(dark_mode, 25)         bisect_right -> 2, so index 1 -> "beta"
get(dark_mode, 9)          bisect_right -> 0 -> ""
```""",
        "follow": "many stragglers make `list.insert` O(n): use a sorted container (or append and sort "
                  "lazily before the next read). Old versions nobody reads: compact them. Replicated "
                  "writes with equal timestamps: break ties by replica id so every replica agrees.",
    },
    "g-stream-average": {
        "spot": "\"statistic over the last n values\" is a **window**: a deque plus a running aggregate "
                "updated on the way in and on the way out.",
        "brute": "`sum(values[-n:]) / len(...)` on each call: O(n) per `average()`, and n is up to 100,000.",
        "walk": """with `n = 3`:

```
add 10    window [10]            sum 10    average 10.0
add 20    window [10, 20]        sum 30    average 15.0
add 30    window [10, 20, 30]    sum 60
add 70    drop 10: [20, 30, 70]  sum 120   average 40.0
```""",
        "follow": "a time window (last 60 seconds) instead of a count: store timestamps and expire from "
                  "the left. Percentiles: two heaps for the median, or a sketch (t-digest) for p99 at "
                  "scale. An exponential moving average needs O(1) memory and no window at all.",
    },
    "g-range-overwrite": {
        "spot": "range updates where **later overwrites earlier**: simulate first; to scale, process the "
                "bookings in reverse so each slot is painted once, skipping painted slots with a "
                "\"next unpainted\" pointer (union-find).",
        "brute": "the simulation itself: O(n × bookings) in the worst case. It is the right part-1 answer.",
        "walk": """of the example, `paint(6, [(0, 3, 7), (2, 5, 9), (1, 1, 4)])`:

```
start              0 0 0 0 0 0
(0, 3, 7)          7 7 7 7 0 0
(2, 5, 9)          7 7 9 9 9 9
(1, 1, 4)          7 4 9 9 9 9
```""",
        "follow": "range assignment plus range queries (sum or max of slots) online: a segment tree with "
                  "lazy propagation. A sparse timeline (n in the billions): a sorted map of interval "
                  "start to `(end, campaign)`, splitting intervals at each booking's ends.",
    },
    "g-word-ladder": {
        "spot": "fewest single changes from one valid state to another: **BFS** over states, with "
                "wildcard buckets (`B*T`) to find neighbours quickly.",
        "brute": "comparing every pair of codes to build the graph: O(n² · L), too slow for 50,000 codes.",
        "walk": """on `BAT -> COG` with `[BAT, BOT, COT, COG, BOG]`:

```
dist 0   BAT
dist 1   BOT              (bucket B*T)
dist 2   COT, BOG         (buckets *OT and BO*)
dist 3   COG              (bucket CO* from COT)   -> 3
```""",
        "follow": "bidirectional BFS (expand the smaller frontier each round) cuts the explored states "
                  "dramatically. Insertions and deletions allowed too: add buckets for codes with one "
                  "character removed.",
    },
    "g-org-chart": {
        "spot": "\"lowest common X\" in a tree given as parent pointers: **depths, then lift** the deeper "
                "node and walk both up together.",
        "brute": "collect all of `a`'s managers in a set, then walk `b` upwards until you hit one: O(depth) "
                 "time and space. Fine, and it's a good first answer.",
        "walk": """for `intern` and `eng2` in the example:

```
depth   intern 3, eng2 2
lift intern one level            -> eng1 (depth 2)
eng1 != eng2: both up            -> cto, cto
equal                            -> "cto"
```""",
        "follow": "a batch of queries known up front: offline Tarjan LCA in one DFS. A chart that changes "
                  "(re-orgs) between queries: recompute depths lazily for the affected subtree, or use "
                  "link-cut trees at very large scale.",
    },
    "g-alien-order": {
        "spot": "\"an order consistent with these pairwise facts\" is a **topological sort**; the facts "
                "come from the first difference between neighbouring names.",
        "brute": "try every permutation of the letters and check the list is sorted under it: 26! "
                 "orders. Comparing every pair of names (not just neighbours) also works but is O(n²).",
        "walk": """on `["wrt", "wrf", "er", "ett", "rftt"]`:

```
wrt / wrf    t before f
wrf / er     w before e
er / ett     r before t
ett / rftt   e before r
Kahn from w (in-degree 0):  w -> e -> r -> t -> f   -> "wertf"
```""",
        "follow": "an invalid prefix order (`\"abc\"` before `\"ab\"`) means no alphabet exists: check it "
                  "while comparing neighbours. The lexicographically smallest valid alphabet: a min-heap "
                  "instead of a queue in Kahn's algorithm.",
    },
    "g-islands-online": {
        "spot": "connected regions that only **merge** as items arrive: union-find with a running count.",
        "brute": "re-count the islands with a flood fill after every report: O(rows × cols) per report, "
                 "about 8·10⁹ steps on the largest test.",
        "walk": """on 3 x 3 with `[(0, 0), (0, 1), (1, 2), (2, 1), (1, 1)]`:

```
(0,0)  new land: count 1
(0,1)  new land: count 2, union with (0,0) -> 1
(1,2)  new land, no land neighbours: count 2
(2,1)  new land: count 3
(1,1)  new land: count 4, unions with (0,1), (1,2), (2,1) -> 1
result [1, 1, 2, 3, 1]
```""",
        "follow": "a grid too big to allocate: store parents in a dict keyed by `(row, col)`, only for "
                  "land. Diagonal connectivity: check eight neighbours. 3-D maps: six neighbours, same "
                  "structure.",
    },
    "g-query-segmentation": {
        "spot": "\"can this string be split into dictionary words?\" is **DP over positions**: whether "
                "`query[i:]` splits depends only on `i`.",
        "brute": "plain recursion tries every split and re-solves the same suffixes: exponential on "
                 "inputs like `\"aaaa...ab\"` with words `a, aa, aaa`.",
        "walk": """on `"cheapflightstokyo"` (17 letters), filling `ok[i]` from the end (only the useful
positions shown):

```
ok[17]  True                              the empty suffix
ok[12]  "tokyo" + ok[17]                  True
ok[11]  no word starts with "s..."        False
ok[5]   "flight" + ok[11] False; "flights" + ok[12] True   -> True
ok[0]   "cheap" + ok[5]                   True
```""",
        "follow": "the **most likely** split rather than any split: score words by frequency and "
                  "maximise the sum of log-probabilities (the same DP with `max`). A trie of the "
                  "vocabulary avoids building every slice.",
    },
    "g-ski-routes": {
        "spot": "longest path where moves only go strictly downhill: the moves form a **DAG**, so "
                "\"longest from here\" is a DP (memoised DFS, or cells sorted by height).",
        "brute": "DFS from every cell exploring every downhill path without memoisation: exponential on "
                 "a smooth slope.",
        "walk": """on the example, cells in increasing elevation (run = 1 + best strictly lower neighbour):

```
1 (2,1)  -              1        6 (1,1)  (2,1)=1            2
1 (2,2)  -              1        8 (1,2)  (1,1)=2, ...       3
2 (2,0)  (2,1)=1        2        9 (0,0)  (1,0)=3            4
4 (0,2)  -              1        9 (0,1)  (1,1)=2, (0,2)=1   3
6 (1,0)  (2,0)=2        3        longest run -> 4
```""",
        "follow": "moves onto equal heights too: plateaus create cycles, so collapse each plateau into "
                  "one node first. Diagonal moves: eight neighbours, same DP. A grid too large for memory: "
                  "process it in tiles sorted by elevation.",
    },
    "g-split-workload": {
        "spot": "\"minimise the maximum\" (or maximise the minimum) where checking a candidate answer is "
                "easy: **binary search on the answer** with a greedy feasibility check.",
        "brute": "try every way to place `k - 1` cuts: C(n - 1, k - 1) plans. A DP over (prefix, groups) "
                 "is O(n²·k), still too slow for 10⁵ jobs.",
        "walk": """on `[4, 8, 3, 6, 5]`, k = 2 (search the cap between max = 8 and sum = 26):

```
cap 17   [4, 8, 3] [6, 5]          2 groups: ok     -> hi = 17
cap 12   [4, 8] [3, 6] [5]         3 groups: no     -> lo = 13
cap 15   [4, 8, 3] [6, 5]          ok               -> hi = 15
cap 14   [4, 8] [3, 6, 5]          ok               -> hi = 14
cap 13   [4, 8] [3, 6] [5]         no               -> lo = 14   answer 14
```""",
        "follow": "jobs that may be reordered: the problem becomes NP-hard; the standard heuristic sorts "
                  "jobs longest first and gives each to the least loaded machine (a heap). The fewest "
                  "machines that meet a deadline: the same greedy check, counting groups.",
    },
    "g-meeting-rooms": {
        "spot": "\"how many overlap at once?\" is a **sweep**: sort by start and keep the end times of "
                "the meetings in progress in a min-heap (or sweep +1/-1 events).",
        "brute": "for every meeting, count how many others are in progress at its start: O(n²).",
        "walk": """on `[[0, 30], [5, 10], [15, 20]]`:

```
[0, 30]    heap [30]                       rooms 1
[5, 10]    earliest end 30 > 5: new room   heap [10, 30]   rooms 2
[15, 20]   earliest end 10 <= 15: reuse    heap [20, 30]   rooms 2
```""",
        "follow": "assign actual room numbers (LeetCode 2402): a heap of free room ids plus a heap of "
                  "`(end, room)` for busy ones. The events alternative: sort `(start, +1)` and "
                  "`(end, -1)` with ends before starts at equal times, and track the running maximum.",
    },
    "g-message-gate": {
        "spot": "\"don't repeat X within T seconds\" is a **hash map from key to last time**. When "
                "memory has to stay bounded, add a **queue in time order** so old entries can be "
                "dropped from the front, the same shape as a sliding-window rate limiter.",
        "brute": "keep a list of every `(time, message)` printed and scan it on each call: O(n) per "
                 "call and memory that never shrinks.",
        "walk": """with a 10 s window (`last` maps message -> last print time; the queue holds prints in time order):

```
call            queue before trim     last[msg]   result
(1, "foo")      []                    -           print    queue [(1,foo)]
(2, "bar")      [(1,foo)]             -           print    queue [(1,foo),(2,bar)]
(3, "foo")      [(1,foo),(2,bar)]     1           3 < 11: suppress
(10, "foo")     [(1,foo),(2,bar)]     1           10 < 11: suppress
(11, "foo")     trim (1,foo)          -           print    queue [(2,bar),(11,foo)]
(12, "bar")     trim (2,bar)          -           print
```

Trimming pops entries with `time <= now - 10` and deletes their map key, so the map only ever
holds messages printed in the last 10 seconds.""",
        "follow": "allow up to `burst` prints per window: keep a small deque of print times per "
                  "message and allow while it has fewer than `burst` recent ones. Many threads: one "
                  "lock around the check-and-record, or shard the map by message hash. Out-of-order "
                  "timestamps from many machines: buffer briefly and sort, or accept a little slack.",
    },
    "g-nesting-boxes": {
        "spot": "\"longest chain where each item fits strictly inside the next\" in two dimensions "
                "is **sort one dimension, LIS on the other** (LeetCode 354, Russian Doll Envelopes).",
        "brute": "sort by width, then the O(n²) DP: `best[i] = 1 + max(best[j])` over smaller crates "
                 "`j`. Correct, and the expected first answer; too slow for 100,000 crates.",
        "walk": """on `[[5, 4], [6, 4], [6, 7], [2, 3]]`. Sort by width ascending and, for equal
widths, height **descending**, then run LIS on the heights:

```
sorted      [2, 3]  [5, 4]  [6, 7]  [6, 4]
height      3       4       7       4
tails       [3]     [3, 4]  [3,4,7] [3, 4, 7]   (4 replaces 4: no change)   -> 3
```

The descending tie-break stops `[6, 4]` and `[6, 7]` from both joining a chain: equal widths
don't nest. With `rotate=True`, normalise each crate to `(short, long)` first: `[4, 5]`,
`[4, 6]`, `[6, 7]`, `[2, 3]` gives the chain `[2, 3] -> [4, 5] -> [6, 7]`, also 3.""",
        "follow": "return the chain itself: store each crate's predecessor index when it lands in "
                  "`tails`. Three dimensions: sorting no longer reduces it to LIS; O(n²) DP, or a "
                  "2-D Fenwick/CDQ divide and conquer for large n. Allowing equal sizes to nest: "
                  "sort heights ascending on ties and use `bisect_right`.",
    },
    "g-two-budget-jobs": {
        "spot": "\"pick items, each at most once, under a capacity\" is a **0/1 knapsack**; two "
                "capacities (CPU and memory) make the table 2-D: `best[c][m]`.",
        "brute": "every subset of jobs: 2ⁿ, which is 2⁶⁰ here. Memoised recursion on "
                 "`(index, cpu_left, mem_left)` is the same DP top-down: 60 × 101 × 101 states.",
        "walk": """for `max_value` on `[(2, 4, 10), (3, 1, 4), (1, 3, 5), (4, 4, 12)]`,
cpu = 5, mem = 6. `best[c][m]` is the best value within budgets `c` and `m`; each job updates
the table from the top corner **down** so it's used once:

```
after job   best[5][6]   why
(2,4,10)    10           job 0 fits
(3,1,4)     14           best[2][5] + 4 = 10 + 4: jobs 0 and 1
(1,3,5)     14           best[4][3] + 5 = 4 + 5 = 9 is worse
(4,4,12)    14           best[1][2] + 12 = 0 + 12 is worse
```

For **Show the plan**, keep one table per job (or one bit per job and cell): walking back from
`(5, 6)`, a value that changed at job `i` means job `i` was taken.""",
        "follow": "this is O(n · cpu · mem): three nested loops, and that's the bound to state. "
                  "Interviewers reaching for \"O(N²)\" usually mean dropping the job dimension from "
                  "memory (the in-place downward update), not from time. Large budgets with small "
                  "values: flip the table to `min cpu for (value, mem)`. Edge cases to say out loud: "
                  "zero-size jobs, a zero budget, and jobs bigger than either budget.",
    },
    "g-brace-expansion": {
        "spot": "\"generate every combination\" with output that can be exponential is "
                "**backtracking / cartesian product**; nested brackets add **recursive descent** "
                "parsing. Counting instead of listing turns into multiplying and adding.",
        "brute": "repeatedly find an innermost `{...}`, substitute each alternative and re-scan the "
                 "string: correct but re-parses every partial string, so it's far slower than "
                 "parsing once.",
        "walk": """for `r{a{1,2},b}`: parse into a tree once, then expand bottom-up.

```
pattern   r  {  a{1,2} , b  }
tree      seq[ "r", group[ seq["a", group["1","2"]], seq["b"] ] ]
inner     group["1","2"]                 -> ["1", "2"]
alt 1     "a" x ["1","2"]                -> ["a1", "a2"]
alt 2     "b"                            -> ["b"]
group     union                          -> ["a1", "a2", "b"]
whole     "r" x [...]                    -> ["ra1", "ra2", "rb"]
```

Counting uses the same tree: a sequence multiplies its parts' counts and a group adds its
alternatives' counts, so `{a,b}` repeated 100 times is 2¹⁰⁰ without listing anything.""",
        "follow": "why memoising doesn't help the listing: the output itself is up to 2ⁿ strings, "
                  "so any algorithm that lists them is at least that big; caching only saves "
                  "re-parsing. Lazily stream names with generators (`itertools.product`) instead of "
                  "building the list. Ranges like `{1..20}`: one more token in the parser.",
    },
    "g-friend-groups": {
        "spot": "\"are these two connected (yet)?\" or \"when does everything become one group?\" "
                "with edges only ever **added** is **union-find**. Removals you know in advance: "
                "run time backwards so they become additions.",
        "brute": "after every log, BFS the whole friendship graph to count groups: O(L · (n + L)). "
                 "For queries, a BFS per query on the edges up to its time.",
        "walk": """on `n = 4`, logs `[(20, 0, 1), (5, 2, 3), (30, 1, 2), (40, 0, 3)]` sorted by time:

```
time  union   merged?   groups
5     2-3     yes       3      {0} {1} {2,3}
20    0-1     yes       2      {0,1} {2,3}
30    1-2     yes       1      -> answer 30
```

Unfriending, on friendships `0-1, 1-2, 2-0, 2-3` and unfriends `[2-3, 0-1, 1-2]`, backwards:
start with only `2-0` (never removed): groups 3 -> record 3 (after the last unfriend), add
1-2 -> record 2, add 0-1 -> record 2, add 2-3. Reversed: `[2, 2, 3]`.""",
        "follow": "live mixed friend/unfriend events: a fully dynamic connectivity structure is "
                  "out of scope at L4; say \"offline divide and conquer over time, or rebuild "
                  "periodically\". Streams: the union-find holds O(n), independent of how many logs "
                  "arrive. Too big for one machine: shard by person, merge components in rounds "
                  "(label propagation), or keep union-find on the edge stream with a compact "
                  "parent array.",
    },
    "g-course-plan": {
        "spot": "\"X must happen before Y\" over many items is a **DAG**: order it with "
                "**topological sort**. \"Fewest rounds\" is the number of Kahn levels; \"earliest "
                "finish with durations\" is the longest weighted path, computed in that order.",
        "brute": "repeatedly scan all courses for one whose prerequisites are done: O(n²) and slow "
                 "for 100,000 courses. A DFS from every course to find the longest chain without "
                 "memoisation is exponential.",
        "walk": """on prerequisites `0->1, 0->2, 1->3, 2->3`, durations `[3, 2, 5, 1]`:

```
term 1   {0}         0 runs 0..3
term 2   {1, 2}      1 runs 3..5, 2 runs 3..8
term 3   {3}         3 starts at max(5, 8) = 8, runs 8..9
```

Order `[0, 1, 2, 3]`, 3 terms, finish time 9.""",
        "follow": "at most k courses per term is NP-hard in general (LeetCode 1494 has n <= 15: "
                  "bitmask DP). Rejecting a prerequisite that would create a cycle: check whether "
                  "`later` can already reach `before` with a DFS before adding the edge. "
                  "Lexicographically smallest order: a min-heap instead of the queue.",
    },
    "g-healthy-stretch": {
        "spot": "\"longest contiguous stretch with at most k bad items\" is a **sliding window**: "
                "grow on the right, shrink from the left once the window holds k + 1 bad items. "
                "For a stream with O(k) memory, remember only **where** the bad items are.",
        "brute": "every start and end, counting zeros: O(n²) for 1,000,000 checks, about 5 × 10¹¹ "
                 "steps. Trying \"flip each zero\" and measuring the run is O(n · zeros).",
        "walk": """on `[1, 1, 0, 1, 1, 1, 0, 1]`, k = 1 (`zeros` holds the window's zero positions):

```
i  check  zeros   left  window  best
0  1      []      0     0..0    1
2  0      [2]     0     0..2    3
5  1      [2]     0     0..5    6
6  0      [6]     3     3..6    6     second zero: left = 2 + 1
7  1      [6]     3     3..7    6
```""",
        "follow": "any values instead of 0/1 (LeetCode 424): the window is valid while "
                  "`size - count of its most common value <= k`. A last-24-hours version also "
                  "expires old minutes from the left. Distributed: each slice returns its length, "
                  "its prefix and suffix runs (with up to k excuses), and its best; combine "
                  "neighbours like a segment-tree merge.",
    },
    "g-warehouse-robot": {
        "spot": "a custom **simulation** with a huge repeat count: simulate carefully, then "
                "notice the system has finitely many **states** (position and direction), so it must "
                "cycle. Store when each state was first seen and skip whole cycles.",
        "brute": "run the program `times` times: fine for 10 runs, never finishes for 10¹⁸.",
        "walk": """on `["...", ".R.", "..."]` with program `FR` (state at the start of each run):

```
run  state           F moves to   R turns to
0    (1, 1, north)   (0, 1)       east
1    (0, 1, east)    (0, 2)       south
2    (0, 2, south)   (1, 2)       west
3    (1, 2, west)    (1, 1)       north
4    (1, 1, north)   seen at run 0: cycle of 4 runs
```

`times = 10**18`: `(10**18 - 4) % 4 = 0` more runs, so the robot ends at `[1, 1]`. It visited
4 cells.""",
        "follow": "on an infinite floor with no shelves, the robot is bounded exactly when it's "
                  "back at the start **or** not facing north after one run (LeetCode 1041). For "
                  "huge programs and grids, precompute each state's next state and use binary "
                  "lifting (jump 2^j runs) instead of storing a long history.",
    },
    "stripe-region-router": {
        "spot": "a Stripe-style OA: **a command interpreter** over stdin. The algorithm is easy; "
                "the score comes from exact output on every rule and malformed line, across all "
                "parts, and code quality is reviewed. Structure it as parse -> validate -> "
                "mutate, one method per command.",
        "brute": "one long `if/elif` chain inside the read loop works for part 1 but gets hard "
                 "to extend by part 3. A `Router` class with one method per command and a "
                 "single `try/except` dispatcher keeps each part a small addition.",
        "walk": """on the part 3 example:

```
command                    state after                                output
REGISTER node-A 0 0 1      A (healthy, load 0/1)                      OK
REGISTER node-B 0 0 1      + B (healthy, load 0/1)                    OK
REGISTER node-C 10 10 100  + C (healthy, load 0/100)                  OK
SET_HEALTHY node-C false   C unhealthy                                OK
ROUTE 0 0                  healthy by (dist, name): A, B -> A 1/1     node-A 0 node-A,node-B
ROUTE 0 0                  A full -> B 1/1                            node-B 0 node-A,node-B
ROUTE 0 0                  both full                                  None node-A,node-B
```""",
        "follow": "OA strategy: read every part before coding; paste each sample as a local "
                  "test and diff the output; pre-write haversine with `min(1.0, a)` and check "
                  "it against SFO-JFK (about 4150 km). Scaling routing: bucket datacenters by a "
                  "coarse lat/lon grid or geohash and search outward.",
    },
    "stripe-merchant-alerts": {
        "spot": "**per-key sliding window + alert state machine.** \"In the last 30 seconds\" with a "
                "stream of timestamped events means a deque per key with running totals; \"no "
                "duplicate while active\" and \"resolve\" mean a set of active alerts per merchant.",
        "brute": "for every log, rescan all earlier logs of that merchant with timestamps in "
                 "`[T-29, T]` and recount: O(n^2), but a perfect checker for random tests (the "
                 "randomized test does exactly this). The deque makes each log added and expired once.",
        "walk": """on the part 3 example (`[T-29, T]` per merchant):

```
log                  merchant1 window      merchant2 window      events
10,merchant1,500,6   500x6                 -                     10 TRIGGER merchant1 500
16,merchant2,500,6   500x6                 500x6                 16 TRIGGER merchant2 500
45,merchant1,200,1   [16,45]: 200x1        500x6                 45 RESOLVE merchant1 500
45,merchant2,200,1   200x1                 [16,45]: 500x6 200x1  still 6*100 > 1: stays active
```""",
        "follow": "OA strategy: put the condition in one `breached(code)` helper so part 2 is a "
                  "one-line change and part 3 reuses it; keep codes as ints for the sort; compare "
                  "the 1% in integers. Production follow-ups: late events (a watermark, emit after "
                  "it passes), noisy alerts (minimum volume, different trigger and resolve "
                  "thresholds), and memory (evict merchants whose deque is empty).",
    },
    "stripe-fraud-rings": {
        "spot": "**connected components with \"shared X\" links.** \"Same group if they share a "
                "device, transitively\" is union-find (or BFS over a customer-device graph). Each "
                "new part adds a link type or a per-group aggregate, not a new algorithm.",
        "brute": "compare every pair of customers and merge their sets while any two rings share "
                 "a device or card: O(n^2) or worse, but easy to trust, so the randomized test "
                 "uses it. Union-find with a \"first customer per key\" map is near O(n).",
        "walk": """on the part 3 example (`customer:device:card:risk`):

```
line          key used           first_user / union                 rings so far
A:d1:123:90   (dev,d1) (card,123) new, new                           {A}
B:d2:456:50   (dev,d2) (card,456) new, new                           {A} {B}
C:d3:123:0    (card,123) -> A     union(C, A)                        {A,C} {B}
D:d2:789:100  (dev,d2) -> B       union(D, B)                        {A,C} {B,D}
E:d2:456:30   (dev,d2) (card,456) union(E, B) twice (same root)      {A,C} {B,D,E}

risks: {A,C} drop C (0) -> 90/1 = 90.0;  {B,D,E} -> 180/3 = 60.0;  sorted -> [90.0, 60.0]
```""",
        "follow": "OA strategy: keep one `group_customers` helper and make each part a thin "
                  "function on top. If an example contradicts the stated rule (the reported "
                  "E:d2:123), code the rule, note the discrepancy, and check what the hidden "
                  "tests reward. Follow-ups: streaming (union-find is already incremental), "
                  "super-shared keys like a cafe's device (cap users per key), deletions "
                  "(rebuild periodically, or a graph with BFS).",
    },
    "stripe-card-ranges": {
        "spot": "**sort intervals, then fix the boundaries greedily.** \"Cover the whole range "
                "with no gaps, extending neighbours\" never needs the 10^10 card numbers: only "
                "the N starts and ends. The real traps are formatting (16 digits, leading zeros) "
                "and off-by-one on touching ranges.",
        "brute": "paint every card number and read off the runs: correct, but the range has "
                 "10^10 numbers; on a tiny window it's the randomized checker. For part 3, "
                 "painting ranges over a list one at a time is O(N^2) and too slow at 100,000.",
        "walk": """example 2 (offsets; BIN 123456):

```
sorted              after the pass                          why
1000000000-2000000000 VISA    -> 0000000000-2999999999 VISA        first starts at 0; gap 2000000001-2999999999 goes left
3000000000-4000000000 MC      -> 3000000000-4999999999 MC          gap 4000000001-4999999999 goes left
5000000000-6000000000 AMEX    -> 5000000000-9999999999 AMEX        last ends at 9999999999
```""",
        "follow": "OA strategy: read the BIN as a string, print with `f\"{x:0{width}d}\"`, and "
                  "test example 2 by hand before submitting. Say out loud that the statement "
                  "leaves the middle-gap direction open and that you follow the example (left). "
                  "Lookups: keep the filled starts and use `bisect_right(starts, offset) - 1`.",
    },
    "stripe-chat-billing": {
        "spot": "**group by key, then price in integer cents.** Records -> totals per "
                "`(user, plan)` -> a pricing rule per plan. The traps are money and blocks: "
                "floats, `/` instead of `//`, and proration fractions.",
        "brute": "price every session on its own and add them up: simpler, but wrong here, "
                 "because blocks and allowances apply to the month's totals per plan (two "
                 "150-token sessions are 3 blocks, not 2).",
        "walk": """part 3 example, userA (4 sessions):

```
plan   sessions  input   output   share  fee     allowance (in/out)   billed blocks      cents
payg   2         200     200      -      -       -                    2 in, 2 out        6 + 8 = 14
fixed  2         20100   10100    2/4    750     20000 / 10000        1 in, 1 out        750 + 3 + 4 = 757
                                                                               total     771 -> $7.71
```""",
        "follow": "OA strategy: write a `price(plan, input, output, share)` helper so each "
                  "part only changes it; check every example's arithmetic in cents before "
                  "submitting. Real billing: prorate by days, version price tables, and make "
                  "the run idempotent (an invoice id per user and month).",
    },
    "stripe-deploy-windows": {
        "spot": "**interval algebra on a circular timeline.** Union of allowed minus union of "
                "freeze is merge + subtract. \"Recurring week\" plus time-zone shifts means "
                "wrap-around: unroll the circle into several copies instead of special-casing it.",
        "brute": "check every minute of the week (10,080 of them) against every row: fine for "
                 "a handful of rows and the randomized checker here, too slow at 100,000 rows. "
                 "Interval endpoints are all that matter.",
        "walk": """part 2 example: `9000,0,60,3` and `0,180,allowed,120`

```
local [0, 180) at UTC+2      -> UTC [-120, 60)
copies (-1..3 weeks)          -> ..., [-120, 60), [9960, 10140), [20040, 20220), ...
cutoff 9000, horizon 19080    -> [9960, 10140) is the only piece inside
cut into 60-minute windows    -> [9960, 10020], [10020, 10080], [10080, 10140]   (k = 3)
```""",
        "follow": "OA strategy: route on `part` first; write `merge` and `subtract` as tested "
                  "helpers before any time-zone code; then convert with `utc = local - offset` "
                  "and unroll. Before coding part 2, write down your answers to the open "
                  "conventions (coordinates past 10080, `<=` vs `<` on the minimum length) and "
                  "keep each in one line so you can flip it if a test fails.",
    },
    "stripe-split-tender": {
        "spot": "**greedy drain in a fixed order** plus a **range lookup**. Gift cards drain "
                "soonest-expiring first (ties by id); the rest goes on the card with a surcharge "
                "picked by the card number's range. Exact money (cents, `Fraction` rates) is the hidden test.",
        "brute": "sort the customer's cards on every charge: fine. Floats are the real trap: "
                 "`int(100 * (1 + 0.15))` is 114, not 115. Keep rates as `Fraction(rate)` or "
                 "integer basis points.",
        "walk": """cards gcA 30 (valid before 50), gcB 100 (no expiry); at time 10 charge 200 on card
90210, ranges ["90000-99999:0.10"]

```
valid, sorted by expiry -> gcA 30, gcB 100
drain                   -> gcA:30, gcB:100, remaining 70
90210 in 90000-99999    -> 70 * 11/10 = 77
output                  -> "77,gcA:30,gcB:100"
```""",
        "follow": "OA strategy: write `charge` for parts 1-2 with plain loops, then add the "
                  "surcharge as a separate step. Refunds: card first up to what the card paid, "
                  "the rest as store credit that never expires. Print with the exact separators "
                  "from the examples.",
    },
    "stripe-ledger": {
        "spot": "**event simulation with a calendar.** Each FUND gets an effective day "
                "(weekends, cutoffs) and a settlement day; BALANCE sums what has settled. Two "
                "helpers, `is_weekend` and `next_business_day`, carry every part.",
        "brute": "on each BALANCE, re-scan every earlier FUND and add the ones settled by that "
                 "day: O(n^2), fine for 1,000 commands and used as the randomized checker. A "
                 "heap keyed by settlement day makes it O(n log n).",
        "walk": """part 4 example

```
FUND 1,10 ACH 5,000,000   eff day 1: day 5.0M, week 5.0M   -> accepted, settles day 2
FUND 1,11 ACH 1,000       day 1 would be 5,001,000          -> rejected
FUND 1,21 ACH 4,000,000   21 >= 20, eff day 2: week 9.0M    -> accepted, settles day 3
FUND 3,10 ACH 2,000,000   week would be 11.0M               -> rejected
BALANCE 2 / 3 / 4         -> 5000000, 9000000, 9000000
```""",
        "follow": "OA strategy: write the calendar helpers first and test them on days 5-9 "
                  "(Friday to Tuesday). Compute the effective day once and use it for "
                  "settlement and limits alike. Check both limits before updating either.",
    },
}
