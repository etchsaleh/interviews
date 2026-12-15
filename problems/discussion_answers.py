"""Sample answers for the discussion questions of the non-Stripe problems.

One list per problem id, in the same order as the problem's ``discussion`` list.
problems/__init__.py attaches each list as ``discussion_answers``. Stripe problems keep
theirs in problems/stripe_editorials.py.
"""

DISCUSSION_ANSWERS = {}

DISCUSSION_ANSWERS["product-permit-tracker"] = [
    r"""
Keep the files out of the database and out of the JSON API:

- **Storage:** put the bytes in object storage (S3, GCS, or a disk volume for a small
  office) and add a `documents` table: `id, application_id, filename, content_type, size,
  sha256, storage_key, uploaded_by, created_at`.
- **Upload:** `POST /applications/<id>/documents` as `multipart/form-data`, or better for
  large drawings, return a short-lived **presigned upload URL** so the file goes straight
  to storage and your server only records the metadata.
- **Checks:** cap the size (Flask's `MAX_CONTENT_LENGTH`), check the type from the file's
  first bytes rather than its extension, virus-scan before it becomes visible, never use
  the client's filename as a storage path.
- **Download:** check the caller may see the application, then redirect to a short-lived
  signed URL.
- **Audit:** a replaced drawing is a new row, not an overwrite, and the upload goes in the
  history like a status change.

If summaries should cover the documents, the cache key must include the documents (for
example their hashes), not only the status.
""",
    r"""
The reference `transition` reads the application, checks the workflow, then runs
`UPDATE ... WHERE id = ?`. Two reviewers can both read `under_review`, both pass the
check, and both write: one approves, one rejects. The last write wins, and the history
shows two moves **from** `under_review`, which never happened one after the other.

Make the update conditional on the status you checked, in the same transaction as the
history row:

```python
cur = conn.execute(
    "UPDATE applications SET status = ?"
    " WHERE id = ? AND status = ?",
    (target, app_id, current),
)
if cur.rowcount != 1:
    conn.rollback()
    return error(409, "status changed; reload")
```

The second reviewer gets 409 and sees the new status. Alternatives: `BEGIN IMMEDIATE`
in SQLite (takes the write lock before the read), `SELECT ... FOR UPDATE` in Postgres,
or a `version` column the client sends back (`If-Match` / ETag) for optimistic locking.

The summary cache has the same race: two first requests both miss and both call the
LLM, and the second plain `INSERT` hits the primary key and raises `IntegrityError`
(a 500). Use `INSERT OR IGNORE`.
""",
    r"""
Old app versions stay installed for months, so plan for several versions at once:

- **Additive changes don't need a new version:** new endpoints, new optional request
  fields, new response fields. Tell the mobile team to ignore unknown fields.
- **Breaking changes do:** renaming or removing a field, a new required field, changing a
  type or meaning. A **new status value** is breaking too if the app switches over every
  status, so agree up front that unknown statuses render as a generic state.
- **How:** a path prefix (`/v1/applications`) is the simplest. Stripe pins each client to
  a dated version and sends it in a header, translating responses for older versions in
  one layer.
- **Retiring a version:** log which version each request uses, announce a deadline, send
  `Deprecation` / `Sunset` headers, and have the app check a minimum supported version
  at start-up so you can ask users to update.
""",
    r"""
The address is already a known field, so you don't need the model to state it at all.

- **Show facts from the database, not from the summary.** Render applicant, address,
  type and status from the record, and let the summary cover only the free-text
  description. A label says the summary is AI-generated.
- **Check automatically:** before caching, verify the summary mentions no address other
  than the stored one (normalise case and abbreviations), or ask the model for structured
  output (`{"address": ..., "summary": ...}`) and compare the field to the record. On a
  mismatch, retry once, then show "summary unavailable" and log the case.
- **Measure:** a "summary is wrong" button that saves the prompt and reply, plus a weekly
  sample reviewed by a person, gives an error rate you can track after prompt changes.
- **Cache key:** it's `(application_id, status)`. If you ever allow editing an application,
  include a hash of the prompt inputs, or a corrected address keeps its old summary.
""",
    r"""
SQLite is a good fit while the app runs on **one machine** with modest writes: no server
to run, and backups are a file copy (use its backup API so the copy is consistent).
Switch to Postgres when:

- the app runs on **several machines**. SQLite needs the file on a local disk; sharing it
  over a network filesystem is unsafe.
- **write contention** shows up. SQLite allows one writer at a time for the whole
  database (WAL mode lets readers carry on while it writes).
- you need managed backups, point-in-time recovery, replicas or failover.

What changes: `?` placeholders become `%s` with psycopg; `INSERT ... RETURNING id`
instead of `lastrowid`; an identity column for ids; a connection pool; schema migrations
with a tool such as Alembic instead of `CREATE TABLE IF NOT EXISTS`; `ILIKE` plus a
trigram index for the `q` search; row locks (`SELECT ... FOR UPDATE`) for transitions.
Keep the SQL in one module so the switch touches one file.
""",
    r"""
- **Authentication:** staff sign in through the municipality's identity provider
  (OIDC or SAML single sign-on), so leavers lose access when IT disables them. Applicants
  get their own accounts or emailed magic links.
- **Roles:** applicant (own applications only), reviewer (transitions within their
  municipality), admin (manages users).
- **Tenancy:** add `municipality_id` to every application and filter **every** query by
  the caller's municipality in one data-access layer, not in each endpoint. Postgres
  row-level security can enforce it in the database too.
- **Don't leak existence:** return 404, not 403, for an application in another
  municipality, or ids can be probed.
- **Fix the audit trail:** today `actor` comes from the request body, so anyone can act
  as anyone. Take it from the authenticated user.
- Summaries, documents and search results go through the same check.
""",
]

DISCUSSION_ANSWERS["ai-llm-client"] = [
    r"""
First find out which limit you hit. Anthropic's API limits each model by requests per
minute, input tokens per minute and output tokens per minute, and a 429 response says
how long to wait in its `retry-after` header.

- **Throttle on the client:** cap concurrency and add a token bucket sized to your limits,
  so you stay under them instead of bouncing off 429s. If several workers share one API
  key, they need **one shared limiter** (a central queue, or a counter in Redis), or each
  worker's "safe" rate adds up to too much.
- **Back off properly:** honour `retry-after`, otherwise exponential backoff with jitter so
  all workers don't retry at the same instant.
- **Queue:** put the jobs on a durable queue with a fixed pool of consumers. It smooths
  bursts and survives restarts.
- **Batch API:** if nobody is waiting for the answers, the Message Batches API runs them
  asynchronously at half the price and finishes within 24 hours (usually much sooner),
  and you stop managing concurrency yourself.
""",
    r"""
Retries fix bad luck, not a bad setup. In order:

1. **Constrain the output:** structured outputs (`output_config.format` with a JSON
   schema) make the reply match the schema, so the fence and prose cases disappear.
   Strict tool use is the other route: define a `record_invoice` tool with the invoice
   schema and `strict: true`, and read its input.
2. **A better prompt:** define each field precisely (which total: with or without tax?
   which date format?), put the document inside tags, include one or two worked
   examples, and say what to return when a field is missing (`null`) instead of
   guessing.
3. **Still validate in code.** A schema guarantees the shape, not the truth: check that
   the total is positive and that the date is real, and compare against simple rules
   (the total appears in the document).
4. Then keep a small retry that feeds the validation error back, as in part 3.

Measure each change on a set of real invoices with known answers.
""",
    r"""
Separate where the **model runs** from where **your data is stored and logged**, then
check each option against the actual legal requirement.

- **A cloud provider's region:** Claude is offered through Amazon Bedrock, Google Cloud
  Vertex AI and Microsoft Foundry, which run in specific regions and geographies. Check
  that the model you need is offered in a region inside the country (or the allowed
  area), and that cross-region routing is turned off or limited to allowed regions.
- **The provider's own controls:** Anthropic's API has an `inference_geo` request
  parameter to keep inference in a named geography, but today the choice is global or
  the US, so it only helps US requirements.
- **Self-hosting:** an open-weights model on in-country hardware gives full control, at
  the cost of model quality and running GPUs yourself.
- **Reduce what you send:** redact or pseudonymise personal data before the call and map
  it back afterwards.

Also settle the contract (data processing agreement, data retention), and where your own
logs and caches live.
""",
    r"""
Log **about** the call, not its contents:

- **Per call:** a request id (the response's `id` and its `request-id` header), model,
  prompt-template version, latency, HTTP status, retry count, `stop_reason`, input and
  output tokens, a hash of the document (to spot repeats), and the customer or job id.
- **Outcome:** for extraction, whether validation passed, how many attempts it took, and
  which field failed.
- **Contents:** off by default. When you need examples to debug, store a sampled,
  redacted copy in a separate store with access control and a short retention period.

Metrics and alerts: error rate by type (429, 529, 5xx, timeouts), p50/p95 latency,
tokens and cost per day, and the validation failure rate (a jump usually means a prompt
or model change). Put one trace id on the whole job so a slow batch can be followed call
by call.
""",
    r"""
The job is I/O-bound: almost all the time is spent waiting for HTTP responses, and
Python releases the GIL while it waits, so both work.

- **Threads** (`ThreadPoolExecutor(max_workers=n)`): reuse the synchronous `complete` and
  `requests` unchanged; `executor.map` returns results in input order. Fine up to tens or
  a few hundred requests in flight.
- **asyncio:** better for thousands of concurrent requests (a task costs much less than a
  thread) and for clean timeouts and cancellation. It needs an async HTTP client such as
  `httpx` or `aiohttp`, an `asyncio.Semaphore` for the limit, and `asyncio.gather`, which
  also keeps input order. One blocking call inside it stalls the whole event loop.
- **Processes** only if there is heavy CPU work, such as parsing large documents.

For this batch of a few dozen prompts, threads are the simplest correct choice.
""",
]

DISCUSSION_ANSWERS["ai-agent-loop"] = [
    r"""
Enforce it in the loop, not in the prompt; "ask before sending" is a request the model can
ignore.

- **Mark tools:** read-only tools run immediately; tools with side effects
  (`approve_permit`, `send_email`) need approval.
- **Pause:** when the model asks for a marked tool, don't run the handler. Save the
  conversation and the pending `tool_use` block (id, name, input), and show an approver
  exactly what will happen: the recipient, the text, the permit id.
- **Resume:** on approval, run the handler and send its `tool_result`. On rejection, send a
  `tool_result` with `is_error: true` and the reason ("the reviewer declined: wrong
  recipient"), so the model can change course.
- **Safety:** record who approved what, let approvals expire, and pass an idempotency key
  to the action so a retry can't send the email twice.

A simpler design: the agent only drafts (`draft_email`), and a person presses Send in
your UI.
""",
    r"""
You can only debug what you recorded, so trace every run:

- one **trace id** per run, and a span for each model call and each tool call;
- for model calls: model, system prompt and tool list versions, the messages sent, the
  reply's content blocks, `stop_reason`, tokens, latency;
- for tool calls: name, input, output (or the exception), latency.

Then read the run and find the **first** step that went wrong. The usual causes:

- the model picked the wrong tool or wrong arguments (the tool description is unclear);
- a tool returned wrong or confusing data (a bug in your code, not the model);
- the model misread a correct result;
- something important fell out of context.

Replay the recorded run with the recorded tool results to check a fix, then add the case
to your eval set so it can't come back.
""",
    r"""
Each request resends the whole conversation, so a huge tool result is paid for on every
later turn, and can push out what matters.

- **Return less:** the tool returns metadata and the first part, with a note such as
  "pages 1-5 of 200; call `read_pages(start, end)` for more", or a search tool that
  returns only the relevant passages.
- **Extract in the tool:** run a cheaper model call inside the tool to pull out what the
  task needs, and return that.
- **Clean up context:** drop or shorten old tool results once they've been used (context
  editing), or summarise older turns.
- **Cut the cost of what stays:** prompt caching makes a repeated prefix much cheaper on
  later calls.
- **Guard:** count tokens before sending, and cap any single tool result's size.
""",
    r"""
Use a **fixed workflow** when you can write the steps down in advance, such as "extract
fields, validate, look up the parcel, draft the letter". Your code calls the model at
each step, so it is cheaper, faster, easier to test, and fails in predictable places.

Use an **agent** when the path depends on what it finds and can't be listed ahead of
time: researching an unusual case, debugging, multi-step questions over many sources.
You pay with more tokens, more latency, and less predictable behaviour.

Rules of thumb: start with the simplest thing (one call, then a workflow) and move to an
agent only when evals show the workflow can't handle real cases. Keep destructive actions
in deterministic code even inside an agent. A common middle ground is a workflow in
which one step is a small agent.
""",
    r"""
Test in layers:

- **Loop mechanics, deterministically:** a scripted fake model (like this problem's mock)
  checks parallel calls, chained calls, handler errors and `max_steps`, with no
  real model involved.
- **Behaviour, with an eval set:** realistic tasks with checkable outcomes, run against
  the real model with fake or sandboxed tools:
  - **final answer:** exact or programmatic checks where possible, an LLM grader with a
    rubric for free text (checked against human grades on a sample);
  - **trajectory:** required tools called, forbidden ones never called, steps under a
    limit.
- **Run each task several times.** Outputs vary, so report a pass rate per task, not a
  single pass or fail.
- **Gate releases:** run the suite on every change to the prompt, tools or model, compare
  with the last release, and add every production failure as a new case.
""",
]

DISCUSSION_ANSWERS["ai-rag-retrieval"] = [
    r"""
- **Keywords** (TF-IDF, BM25) win on exact terms: section numbers, zone codes such as
  "R-3", product names, rare words. They fail when the question uses different words
  than the text ("porch" vs "deck").
- **Embeddings** match meaning and handle paraphrases, but can miss exact identifiers and
  numbers.
- **Hybrid:** run both and merge the rankings, commonly with reciprocal rank fusion
  (each document scores `sum(1 / (60 + rank))` over the lists it appears in), then
  optionally rerank the top results with a reranking model.

Decide with data: build a labeled query set (next question), measure recall@k and MRR for
each method, and break the results down by query type (exact codes vs plain-language
questions). Then read the failures. Switch when the gain holds on queries you didn't tune
on, and it's worth the extra cost and moving parts.
""",
    r"""
- **Domain experts:** permit office staff know what people ask. Have them write real
  questions (from emails, phone logs, help-desk tickets, FAQs) and mark which sections
  answer each. Start with 50 to 100.
- **Real usage:** once a pilot runs, sample real queries from logs and have experts label
  them. These are the most representative.
- **Synthetic:** have an LLM write questions for each chunk, which gives labels for free.
  Review a sample by hand, and watch for questions that copy the chunk's wording: they
  make keyword search look better than it will be on real users.
- **Include hard cases:** questions with no answer in the documents, and questions that
  need two sections.

You run the process; the experts own the labels. Keep a held-out part you never tune on,
and version the set as the regulations change.
""",
    r"""
Evaluate generation separately from retrieval:

- **Faithfulness:** is every claim in the answer supported by the retrieved passages?
- **Correctness:** does it match a reference answer written by an expert?
- **Citations:** does each cited section actually say what the answer claims?
- **Abstention:** when the documents don't answer it, does it say so instead of
  guessing?

How: a test set of questions with reference answers and gold passages, graded by an LLM
with a clear rubric, with the grader checked against human grades on a sample. To tell
whose fault an error is, run the generator with the **gold** passages: if it's still
wrong, the prompt or model is the problem, not retrieval.

Fixes that help: require answers to quote or cite their sources (Claude's citations
feature returns the exact passages), tell the model to answer only from the provided
text, and put the passages before the question.
""",
    r"""
In **retrieval**, before anything reaches the model. A prompt instruction such as "don't
reveal confidential sections" is not access control; the model can be talked out of it.

- Store access metadata on every chunk (department, allowed groups), copied from the
  source document when you index it.
- At query time, filter the search to chunks the user may see **inside the search**, not
  afterwards, or a user can end up with fewer than `k` results, or worse, results they
  shouldn't see.
- Keep permissions in sync with the source system: re-index or re-check when access
  changes or a document is removed.
- Logs, caches and the answers themselves contain confidential text: key caches by the
  user's permissions and protect the logs.
- For strong separation (different agencies), use separate indexes.
""",
    r"""
- **Size is a trade-off:** small chunks match precisely but lose context ("this applies
  to..." without the "this"); large chunks keep context but dilute the score and cost
  more tokens in the prompt.
- **Follow the structure:** split on sections and clauses rather than every N words, and
  put the section title at the start of each chunk so it stands on its own.
- **Overlap** (often 10-20%) stops a sentence that crosses a boundary from being lost.
- **Choose with the eval set:** try a few sizes and overlaps and keep the one with the
  best recall@k.

Tables: word-based chunking separates rows from their headers. Keep a small table in one
chunk, or turn each row into a sentence that repeats the headers ("Zone R-3: maximum
height 10 m").

Scanned PDFs have no text, only images, so they need OCR first. OCR mistakes (`l` vs `1`,
`O` vs `0`) break keyword matching, and multi-column layouts can come out in the wrong
order. Check extraction quality on a sample before you index.
""",
]

DISCUSSION_ANSWERS["ai-sensor-pipeline"] = [
    r"""
You can no longer sort everything and compute windows at the end.

- **Event time vs arrival time:** group by the reading's timestamp, not by when it
  arrived.
- **Watermarks:** track "all readings up to time T have probably arrived" (for example
  the latest timestamp seen minus 2 minutes). Emit a window once the watermark passes
  its end.
- **Late data:** within an allowed lateness, update the window and re-emit it (consumers
  upsert by `(sensor, metric, window_start)`). After that, send the reading to a
  late-data table instead of dropping it silently.
- **Duplicates:** keep-last now needs state: the last value per `(ts, sensor, metric)`,
  kept for the lateness period.
- **Gaps:** a gap is only known when the next reading arrives, so also alert when a
  sensor has been silent for `max_gap_s` by the clock.

Stream processors such as Apache Flink or Beam provide windows, watermarks and state.
""",
    r"""
Store and forward:

- **At the site,** the gateway writes every reading to durable local storage (an
  append-only file or a SQLite table) **before** it counts as received. Size the disk for
  the longest outage you plan for, plus a margin, and decide what happens when it fills.
- **Upload in batches** when the link returns, oldest first, while new readings keep
  flowing.
- **Acknowledge:** the server confirms each batch only after it is safely stored; the
  gateway deletes a batch only after the confirmation.
- **Idempotent ingestion:** retries resend batches, so the server must be safe to call
  twice. Deduplicating on `(ts, sensor, metric)`, the part 2 keep-last rule, does exactly
  that. At-least-once delivery plus an idempotent consumer means no loss and no double
  counting.
- **Monitor** the backlog size and the age of the oldest unsent reading per site.
""",
    r"""
- **Who:** the site's field technicians (they fix wiring and calibration) need errors per
  sensor; the data or ML team needs rates and trends. End users of the forecast don't
  need raw errors.
- **Never drop silently:** write rejected lines to a quarantine table with the raw line,
  the reason and the time, so they can be counted, inspected and replayed after a fix.
- **Sensor health:** track each sensor's error rate and, beyond the range check, the
  failures that pass validation:
  - stuck values (the same reading for hours),
  - sudden jumps,
  - drift away from neighbouring sensors.
- **Protect the model:** mark unhealthy sensors and exclude them from the model's input,
  or flag their values as missing. Don't fill them in quietly.
- **Gate:** if the error rate or the share of missing data passes a threshold, alert, and
  block retraining.
""",
    r"""
Estimate first. Assume 3 metrics per sensor, one reading a minute:
50,000 × 3 = 150,000 readings a minute, 78.84 billion a year. At about 16 bytes a reading
after compression that is about 1.3 TB; in a plain row store with indexes, several times
more.

- **Storage:** a time-series database (such as TimescaleDB or InfluxDB), or Parquet files
  on object storage partitioned by day, queried with DuckDB, Spark or a warehouse such as
  BigQuery. Sort within a partition by `(sensor, ts)`, because the model reads one
  sensor's history at a time.
- **Downsample:** keep raw readings for, say, 90 days, and keep window aggregates (this
  problem's `summarize`, per minute and per hour) for longer. Most forecasting needs
  aggregates.
- **Queries:** "sensor X's hourly averages for the last 6 months" touches one sensor's
  rows within a range of partitions, not the whole year.
""",
    r"""
- **Freshness:** time since the last reading, per sensor and per site.
- **Volume:** readings per minute compared with what's expected (sensors × metrics ×
  rate); a drop means a site or a gateway is down.
- **Quality:** validation errors by reason and by sensor, duplicates, late readings,
  gaps, stuck sensors.
- **Pipeline:** processing lag, job failures and retries, the edge backlog, storage
  growth.
- **Data drift:** each metric's distribution (mean, spread) against a baseline, so a
  recalibrated sensor stands out.
- **Downstream:** the share of the model's input that is complete, and forecast error
  once the real values arrive.

Alert on a few user-facing targets (for example "95% of readings are stored within
5 minutes"), and keep the rest on dashboards per site.
""",
]

DISCUSSION_ANSWERS["rw-log-triage"] = [
    r"""
The access log shows **when** and **where**, rarely **why**. Line the incident's start
time up against:

- **What changed:** deploys, config changes, feature flags, certificate renewals, data
  migrations. "Since this morning" usually means something changed this morning.
- **Application logs:** the exceptions and stack traces behind the 5xx responses.
- **Dependencies:** database (slow queries, locks, a full connection pool), caches,
  third-party APIs the portal calls.
- **Infrastructure:** CPU, memory, garbage-collection pauses, disk space, network.
- **The edge:** load balancer or proxy logs. Timeouts there (502, 504) may never reach
  the app's log.
- **Traffic:** did volume jump, and is one client responsible? Group by the `user=` field
  and by IP to spot a crawler or a runaway script.

Report the timeline with evidence, the most likely cause, and how to confirm it.
""",
    r"""
- **Alert on what users feel:** error rate and latency of important endpoints, not CPU.
- **Require it to last:** fire only when the condition holds for several minutes, which is
  part 3's "consecutive bad windows" idea. One bad minute is a blip.
- **Require enough traffic:** `min_requests` exists so that 1 failure out of 2 requests at
  3 a.m. doesn't page anyone.
- **Burn-rate alerts:** with an error budget (say 99.9% success a month), page when the
  budget is being spent fast over both a short and a long window, and open a ticket for
  slow spending. Short windows catch outages quickly; the long window filters noise.
- **Make pages actionable:** group related alerts, include a dashboard and runbook link,
  and review every page afterwards; delete alerts nobody acts on.
""",
    r"""
Latency is skewed: most requests are fast and a few are very slow. The average mixes
them, so it can look fine while 1 user in 20 waits 10 seconds, and a single huge request
moves it a lot. p95 says "95% of requests were at least this fast", which is closer to
what users experience.

- **p99** when traffic is high (1% of a million requests is 10,000 unhappy users) and when
  one page makes many calls: with 20 calls, the chance that at least one is slower than
  p95 is `1 - 0.95**20`, about 64%.
- **Max** for debugging (timeouts, the single worst request), not for alerting; it's one
  request.
- Percentiles can't be averaged across servers or windows. Keep histograms and compute the
  percentile from the merged histogram.
""",
    r"""
- **Stream it:** iterating over a file reads one line at a time, so memory doesn't grow
  with the file. Counts and error counts per window are simple running totals.
- **p95 is the hard part:** an exact p95 needs every duration. Keep a histogram (fixed
  latency buckets) or a sketch such as t-digest per endpoint and window instead: small,
  and they can be merged.
- **Parallelise:** split by rotated file or by time range, compute partial aggregates
  per chunk, and merge them (map-reduce). Merging is easy because counts add up and
  histograms add bucket by bucket.
- **Keep it live:** tail the log, or have a log shipper (Fluent Bit, Vector) send lines to
  a stream; update per-minute aggregates as lines arrive and store them in a time-series
  database. Better still, have the app publish request metrics (a Prometheus histogram)
  directly.
- Keep the raw logs in cheap storage for deep dives.
""",
]

DISCUSSION_ANSWERS["rw-reconcile"] = [
    r"""
Record the reason when the match is made, not afterwards: have the matcher return a small
explanation with each probable pair.

```text
bank #12 -> L-7   probable
  amount   -1,250.00 = -1,250.00
  date     02/03 vs 01/03 (1 day apart)
  ref      "INV-1001" found in description
  others   L-9: same amount, 2 days apart
```

Show it side by side in the review screen with Confirm and Reject buttons. Listing the
candidates that lost and why helps the accountant catch the wrong choice. Rank the list so
the strongest evidence (a reference found) comes first and the weakest (amount only, two
days apart) gets the most attention.
""",
    r"""
That's many-to-one matching: one bank line equals the **sum** of several ledger entries.

1. **Use references first:** if the description lists `INV-1001 INV-1002 INV-1003`,
   parse them out and check the amounts add up. Cheap and reliable.
2. **Otherwise search for a combination:** among unmatched entries from the same payer
   and date window, find a subset whose amounts sum to the bank amount. That's the
   subset sum problem, which is exponential in general, so limit it: only a few
   candidates (same counterparty), at most 3 to 5 entries per group, and a DP over cents
   or a search that stops early.
3. **Always a probable match,** never automatic, and show the parts in the explanation.

Also expect the reverse (one invoice paid in instalments) and small differences such as
bank fees deducted from the payment; handle those with an explicit tolerance and a
reason code.
""",
    r"""
Floats are binary fractions, and most decimal amounts such as 0.10 or 19.99 have no exact
binary value. Errors are tiny, but matching needs **exact** equality, and conversions can
truncate:

```python
>>> 0.1 + 0.2 == 0.3
False
>>> int(19.99 * 100)       # 1998.9999999999998
1998
>>> round(2.675, 2)        # stored as 2.67499...
2.67
```

So parsing "19.99" as a float and converting to cents gives 1998, and the bank line no
longer matches the ledger's 1999. Sums of many floats drift too.

Parse the string straight into integer cents (split on the `.`), or use
`Decimal("19.99")`, which is exact for decimal amounts, and quantize with an explicit
rounding mode when you have to round.
""",
    r"""
Store the accountants' decisions, and make the matcher respect them:

- **Stable ids:** ledger entries have ids; bank lines often don't. Use the bank's
  transaction id if the export has one, otherwise a hash of date, description and amount
  plus a counter for identical lines.
- **Decisions table:** `(bank_key, ledger_id, decision, who, when)`.
- **On rerun:** take confirmed pairs out of both pools **before** matching, so they can't
  be undone or reused. Never propose a rejected pair again.
- **Deterministic:** same input and decisions give the same output (the tie-breaking
  rules already ensure this), so nothing reshuffles between runs.
- **Idempotent import:** loading the same statement twice must not create duplicates.
- Keep an audit log, and let someone with the right role undo a confirmation explicitly.
""",
]

DISCUSSION_ANSWERS["rw-clinic-scheduler"] = [
    r"""
Checking for overlap and then inserting are two steps, so two requests can both pass the
check. Let the database decide:

- **Postgres exclusion constraint:** store each booking's time as a range and forbid
  overlapping ranges for the same doctor. The second insert fails, and that request gets
  "that slot was just taken" plus fresh slots.

```sql
EXCLUDE USING gist (
  doctor_id WITH =,
  tsrange(starts_at, ends_at) WITH &&
) WHERE (NOT cancelled)
```

  (`doctor_id WITH =` inside a GiST index needs the `btree_gist` extension.)
- **Or lock:** in one transaction, `SELECT ... FOR UPDATE` the doctor's row, check for
  overlaps, insert, commit.
- **If slots are fixed** (always 15-minute slots), a unique constraint on
  `(doctor_id, slot_start)` is enough.

For a nicer experience, hold the slot for a few minutes while the patient fills in the
form, with an expiry.
""",
    r"""
- **Real datetimes:** store dates and times with the clinic's time zone **name** (such as
  `Europe/London`), not a fixed offset, so "9-12 every Tuesday" stays 9-12 local time
  across daylight-saving changes.
- **Rules plus exceptions:** store working hours as recurrence rules (iCalendar's
  `FREQ=WEEKLY;BYDAY=TU`), plus exceptions: holidays, leave, one-off extra sessions.
- **Expand on demand:** to answer a query for a week, expand the rules into concrete
  working blocks for those days, apply the exceptions, subtract bookings, then run the
  same slot logic per day.
- **Bookings are concrete:** a booking is a stored start and end. Changing the rule later
  shouldn't move existing appointments; list the ones that no longer fit for staff to
  rebook.
""",
    r"""
**Store** the facts:

- doctors, and their schedule rules and exceptions;
- patients;
- bookings: doctor, patient, start, end, status (booked, cancelled, attended, no-show),
  created and cancelled times. Cancel by changing the status, not by deleting, for audit
  and for no-show statistics.

**Compute** what's derived: free slots and the earliest slot, from schedules minus
bookings. Stored free-slot lists go stale with every booking.

Tradeoff: some systems pre-generate **slot rows** for the coming weeks instead. Then
booking is "claim this row" (`UPDATE ... WHERE booked_by IS NULL`), which makes double
booking easy to prevent and free slots a simple query, at the cost of regenerating rows
when schedules change. If computing on the fly gets slow, cache each doctor's free slots
per day and invalidate on every booking or cancellation.
""",
    r"""
Features:

- **Reminders** by SMS or email 1-2 days before, with one-tap cancel or reschedule, so
  cancellations come early enough to refill.
- **A waitlist** that offers a freed slot to the next patient automatically, first to
  accept gets it.
- **Easy online cancellation.** If cancelling means a phone queue, people just don't
  come.
- Possibly **overbooking** based on each clinic's measured no-show rate, used carefully:
  when everyone turns up, patients wait.

Measure:

- no-show rate and late-cancellation rate;
- share of cancelled slots that were refilled;
- slot utilisation;
- time to the next available appointment.

Run reminders as an experiment: randomise patients into reminder and no-reminder groups
and compare no-show rates, with patient complaints and waiting time as guard metrics.
""",
]

DISCUSSION_ANSWERS["rw-inventory-reorder"] = [
    r"""
A trailing 30-day average lags: it under-orders as summer starts and over-orders as it
ends. What matters is the **coming** lead time, not the last month.

- **Seasonal index:** from past years, compute each month's usage relative to the yearly
  average (July = 1.4 × normal), and multiply the recent level by the index of the months
  the order must cover.
- **A forecasting method with seasonality,** such as Holt-Winters exponential smoothing,
  once there's at least a couple of years of history.
- **Sparse parts:** slow movers with lumpy demand (zero most days) need different methods,
  such as Croston's; averages swing a lot.

Choose with a **backtest:** replay last year's events with each rule and count stockouts
and average stock held. Better forecasting should cut both.
""",
    r"""
- **Measure real lead times:** from purchase order and receipt dates, per supplier and
  part. Promised lead times are usually optimistic.
- **Plan on a high percentile,** such as the 90th, not the average.
- **Or size safety stock for both kinds of uncertainty.** With average daily demand `d`,
  its standard deviation `σ_d`, average lead time `L` and its standard deviation `σ_L`:
  `safety stock = z × sqrt(L × σ_d² + d² × σ_L²)`, where `z` sets the service level
  (z ≈ 1.65 for about 95%).
- **Watch open orders:** flag orders past their expected date so planners chase them, and
  count a late order as less certain stock.
- Keep supplier scorecards (on-time rate) so the numbers drive purchasing decisions too.
""",
    r"""
The rules compare against thresholds and round up, and both are where tiny float errors
change the answer. Two real cases:

```python
>>> 49 / 3 * 15        # avg 49/3, lead+safety 15
244.99999999999997     # exactly 245
>>> 7 / 3 * 51         # avg 7/3, lead+safety+30 = 51
119.00000000000001     # exactly 119
```

- With 245 on hand, the rule "reorder at **or below** 245" says reorder, but the float
  check `245 <= 244.99999999999997` says no.
- `math.ceil` of the second gives **120** instead of 119: one unit too many, and possibly a
  whole extra pack.

`Fraction(sum, n)` keeps the average exact, so comparisons and `ceil` are right. Integer
arithmetic works too: compare `on_hand * n <= total * days`.
""",
    r"""
- **Shadow mode first:** run the tool next to the planners for a month without acting on
  it, and review the differences with them each week. Where the tool was wrong, fix the
  rule; where they were, the evidence speaks for itself.
- **Explain every line:** average usage, reorder point, on hand, on order, and how the
  quantity was computed, so a planner can check a number with a calculator.
- **Fix the data:** wrong stock counts make every recommendation wrong. The `negative`
  list is a starting point for a recount.
- **Allow overrides with a reason** and log them. Repeated overrides show where the rules
  are missing something (a known project, an obsolete part).
- **Show results:** stockouts and stock levels before and after, and a backtest on last
  year showing which stockouts the tool would have prevented.
- Start with one warehouse or a few critical parts.
""",
]

DISCUSSION_ANSWERS["rw-json-normalize"] = [
    r"""
Both shapes appear as columns: records with a string fill `origin`, records with a dict
fill `origin.city`, `origin.geo.lat`... and leave `origin` empty, so each row uses one or
the other.

That also breaks the round trip: if empty cells are read back as values, a row has both
`origin` and `origin.city`, and `unflatten` raises because `origin` is a prefix of another
key. Drop empty cells before unflattening.

What to tell the client: the API is inconsistent, so the column layout depends on which
shipments are in that night's export. Better to normalise on the way in with an explicit
mapping (a plain `"RTM"` becomes `origin.code`), agree a fixed column list for the CSV
(part 2's `columns`), and report records that don't fit instead of silently producing a
different file.
""",
    r"""
The flat key `x.2025` can't say whether `2025` was a dict key or a list index, so some
information is lost. Options:

- **Different syntax for indexes:** write list positions in brackets (`items[0].sku`), so
  a plain digit segment is always a dict key. This is the common fix.
- **A type map:** export a second small file listing which paths are lists, and use it
  when unflattening.
- **Quote keys** that look like numbers, or escape them.
- **Keep it as JSON:** put the whole field in one cell as JSON text when it's not meant to
  be edited in Excel.

Then add a property test: `unflatten(flatten(r)) == r` for random nested records,
including digit keys, empty lists and empty dicts.
""",
    r"""
Two passes over the data, holding only the column list in memory:

1. **Pass 1:** stream the records (page through the API, or read a JSON Lines file saved
   during download) and collect the column union in first-seen order: a list plus a set.
   Write the records to a local file as you go so pass 2 doesn't call the API again.
2. **Pass 2:** read the saved file again, flatten each record, and write its row straight
   to the output with `csv.writer`.

Memory is then the number of columns, not records. Alternatives:

- **A fixed column list** agreed with the client: one pass, and a stable file layout every
  night.
- Write rows to a temporary file in pass 1 and only the header at the end, prepending it.

For very large files, compress the output (`.csv.gz`), and check that Excel is still the
right tool: a sheet holds at most 1,048,576 rows.
""",
    r"""
What Excel does when it opens a CSV:

- `00123` becomes the number 123 (leading zeros gone);
- IDs longer than 15 digits lose their last digits, because Excel keeps only 15
  significant digits;
- `3-4` or `MAR1` become dates;
- cells starting with `=`, `+`, `-` or `@` run as **formulas**, which is a security problem
  (CSV injection).

What to do:

- **Deliver `.xlsx`** with those columns typed as text (`openpyxl` can do it). This is the
  most reliable fix.
- If it must be CSV, show the team how to import it (Data → From Text/CSV) with the ID
  columns set to Text, rather than double-clicking.
- Neutralise formula cells by prefixing a `'` and document it.
- Write UTF-8 with a BOM (`encoding="utf-8-sig"`) so Excel shows accented city names
  correctly.
""",
]

DISCUSSION_ANSWERS["rw-config-diff"] = [
    r"""
With `None` meaning delete, `null` can't be stored as a value. Options:

- **A separate delete marker,** such as `{"$delete": true}`, so `None` is an ordinary
  value.
- **Explicit operations:** JSON Patch (RFC 6902) lists `add`, `remove` and `replace`, so
  `{"op": "replace", "path": "/a", "value": null}` sets a real null.

How real tools do it:

- **JSON Merge Patch (RFC 7386)** has the same rule as here: `null` removes the member,
  and the RFC says it doesn't suit documents that use explicit `null` values.
- **Helm:** setting a key to `null` in a values override deletes that key from the merged
  values.
- **Kustomize** (Kubernetes strategic merge patch): `null` deletes a field, and the
  `$patch: delete` directive removes a list item or map.
""",
    r"""
When the list holds **things with an identity**, such as alarm rules, escalation contacts
or devices, a ward wants to change one item without copying the whole list. Replacing
the list then silently drops future additions to the base list.

Merge by key: match items on `id`, merge matching items recursively, append new ones, and
use a delete marker for removals. Kubernetes does this for containers keyed by `name`
(strategic merge patch's patch merge key). Keep replacement for plain lists of values,
where order matters (`escalation: ["nurse", "charge_nurse"]`).

The diff should then use the id in the path, not the index:

```text
~ alarms.rules[id=spo2].low: 90 -> 88
+ alarms.rules[id=etco2]: {...}
```

With indexes, inserting one item at the front shows every following item as changed,
which hides the one real change.
""",
    r"""
**Present** the effect, not the file:

- **Plain language with units and direction:** "ICU, SpO2 low alarm: 90% → 88% (alarms
  later)".
- **Resolved values per ward,** before and after, and which layer sets them, because a
  change to the hospital-wide file affects every ward that doesn't override it.
- **Who asked for it and why,** with a link to the request.

**Block automatic go-live** (two-person sign-off, clinical engineering plus a clinician):

- alarms made less sensitive or disabled;
- longer silence or snooze times;
- escalation steps removed;
- anything outside a safe range, enforced by a schema with minimum and maximum values per
  setting;
- keys deleted, which silently fall back to a less strict layer.

Then roll out to one ward first, and keep a one-click rollback.
""",
    r"""
**Detect** with optimistic concurrency: every edit records the version it started from (a
hash of the file, or a version number). Saving succeeds only if the stored version is
still that one; otherwise the second editor is told the file changed. Over HTTP, that's
`If-Match` with an ETag and a `412 Precondition Failed` response. Keeping configs in git
with reviewed merge requests gives the same check, plus history.

**Resolve** with a three-way merge using part 1's diff: diff each edit against the common
base.

- Changes to **different paths** combine automatically.
- Two edits to the **same path** with different values are a conflict, shown to a person
  to decide.

Either way, the merged result goes through the same sign-off as any other change.
""",
]

DISCUSSION_ANSWERS["rw-sales-report"] = [
    r"""
- **Parsing:** accept a leading minus on units (or read an explicit return flag if the
  export has one); the unit price stays positive. Decide what `0` units means.
- **Which month:** a return can be booked in the month it happens or against the original
  sale's month. That's a finance policy, so ask; accounting normally books it when it
  happens.
- **Pivot:** cells and totals can now be zero or negative. Consider separate gross sales,
  returns and net figures, since net alone hides a spike in returns.
- **Percentage change:** with a zero or negative base month, "% change" is undefined or
  flips sign (from -100 to +50 is "-150%"). Skip those months, as zero is skipped today,
  or rank by absolute change instead.
""",
    r"""
Probably not. A small base makes any change look huge: $10 → $90 is +800% but only $80,
while a region going from $1M to $800k (-20%) matters far more.

Better rankings:

- **Absolute change** in dollars, showing the percentage alongside.
- **A minimum base:** only rank months whose previous month was at least, say, $1,000 or
  1% of total sales.
- **Contribution to the total change:** how much of the company's month-over-month change
  each region explains.
- **Unusualness:** the change compared with that region's normal month-to-month
  variation, so a steady region's -15% stands out more than a volatile one's.
- **Seasonality:** compare with the same month last year.

Ask finance what decision the list feeds; that decides the ranking.
""",
    r"""
Count by reason, and keep every rejected row:

- Return `[line number, reason, raw row]` for each bad row (for example
  `[1532, "unit_price", "12.345"]`), not just a count.
- Show a summary in the report: "412 rows rejected (4.1%): 380 unit_price, 32 date", with
  the full list attached as a CSV the system's owners can open.
- 4% is rarely 4% random noise; usually one systematic cause (a new price format, a
  locale change, a new region with blank fields). Group by reason and look at a few
  examples.
- Track the rate month by month and alert when it jumps.
- Say in the report what was excluded, so nobody reads totals without knowing.
""",
    r"""
To rebuild exactly the same report next year, keep everything that produced it:

- **The raw export,** exactly as received, with its SHA-256 hash.
- **The code version** (git commit) and pinned dependency versions.
- **Parameters:** report month, filters, rule versions.
- **The output:** the report and the rejected-row list, with their hashes.
- **Who ran it and when.**

Store it all in write-once storage with a retention period that matches the audit rules
(for example S3 Object Lock in compliance mode). Since the code uses integer cents and
sorts everything, rerunning the stored commit on the stored input gives a byte-identical
report, which is the real proof.
""",
]

DISCUSSION_ANSWERS["mp-durable-cache"] = [
    r"""
`fsync` after every write means each `call()` waits for the disk to confirm, roughly
0.1 to 10 ms depending on the device, which caps throughput at a few hundred to a few
thousand calls per second. Alternatives:

- **Group commit:** callers append, and one `fsync` covers everything written since the
  last one. Each caller still waits for the `fsync` that covers its write, so nothing
  acknowledged is lost, but one flush serves many calls.
- **Periodic fsync** (Redis's `appendfsync everysec`, Postgres's
  `synchronous_commit = off`): fast, but a power cut loses up to that interval of
  acknowledged writes.

What "no data loss" promises depends on the failure:

- **Process crash:** `write` + `flush` is enough, because the OS still holds the data.
- **OS crash or power loss:** needs `fsync`, and a disk that really flushes its cache. For
  a newly created file, also `fsync` the directory.
- **Disk failure:** nothing on one machine survives it; that needs replication.

It's also a **cache**: a lost entry costs one recomputation. Ask whether durability is
worth the latency at all.
""",
    r"""
It depends on the cached functions and on `fsync`. A hit does little CPU work (building
the key with `json.dumps`, writing one line) and then waits for `fsync`, so with
`fsync` on every call the cache is usually **I/O-bound**: it spends its time waiting, not
computing. Expensive cached functions can make misses CPU-bound.

How to measure:

- Compare **wall time** (`time.perf_counter()`) with **CPU time**
  (`time.process_time()`) over many calls. CPU time much smaller than wall time means
  waiting.
- Profile with `cProfile` to see where CPU time goes (`json.dumps`? the function itself?).
- Turn `fsync` off in an experiment: if throughput jumps 10×, the disk was the
  bottleneck.
- At the OS level: the `time` command (user + sys vs real), `iostat` for disk use,
  `strace -c` to count `fsync` calls.
""",
    r"""
The reference doesn't log evictions. Recovery replays every write through the same
`_store`, which evicts at the same moments, so the evictions happen again by themselves.
That only works if the cache is reopened with the **same capacity**: with a smaller one,
recovery would evict different entries.

Logging evictions:

- makes the log self-describing: recovery no longer depends on the capacity;
- adds a line for most misses once the cache is full, so the file grows faster;
- barely changes recovery time, which is proportional to the log's length either way.
  Compaction is what bounds both size and recovery time.

Either way, the values of evicted entries stay in the file until the next compaction.
""",
    r"""
Each process keeps its own in-memory `OrderedDict`. With a lock on the file alone,
appends don't interleave, but the processes still disagree: each knows only about its
own hits and misses, so LRU order and evictions differ between them. To agree, every
process would also have to read the others' appends.

Compaction makes it worse: `os.replace` swaps in a new file, but another process's open
handle still points to the **old, now unlinked** file, and its later appends vanish.

So prefer a **single owner**: one process owns the cache and the file, and others ask it
through a queue or a socket. That gives one LRU order, one log and no locking, and is
how Redis and memcached work. If you must share the file, take an exclusive lock
(`fcntl.flock`) for every append and for compaction, and have every process reopen the
file after a compaction.
""",
    r"""
**When:** when the log is much longer than the live data, for example when it holds more
than twice as many lines as there are entries. Each compaction then costs about as many
writes as the calls since the last one, so the cost per call stays constant on average.
Also possible: on a timer during quiet periods, or at start-up after recovery.

**Crash halfway:** the reference writes the new file to `log.tmp`, `fsync`s it, then
`os.replace`s it over the log. A rename is atomic on POSIX, so:

- crash **before** the rename: the old log is untouched, and recovery ignores the leftover
  `.tmp` (delete it at start-up);
- crash **after** the rename: the new log is complete.

So there's never a half-written log. To make the rename itself survive a power cut,
`fsync` the directory after `os.replace`.
""",
]

DISCUSSION_ANSWERS["mp-ip-iterator"] = [
    r"""
Constant memory: the iterator stores four integers (`current`, `low`, `high`,
`delta`), whatever the block size. A /8 has 2**24 = 16,777,216 addresses, and none of
them is stored. Don't build a list unless the caller asks (`next_batch` holds only one
batch).

Each `next()` is O(1): a bounds check, an add, and building the dotted string (four
shifts, four `str` calls, a `join`). The string building dominates. Python's per-call
overhead means roughly a million addresses per second per core (about 1.1 million
when measured), so a /8 takes around 15 seconds.
""",
    r"""
Most of the time goes to Python overhead and building strings, so:

- **Stay in integers** as long as possible; many consumers (range checks, set lookups)
  never need the dotted string.
- **Reuse the first three octets:** they change only every 256 addresses, so build the
  prefix (`"192.168.1."`) once per 256 and append a precomputed `"0"`..`"255"`. Tested
  on 2**20 addresses, this is about 7× faster than converting each address from scratch.
- **Let C do the looping:** iterate a `range(low, high + 1, step)` and convert in
  batches instead of calling `__next__` per address.
- **Parallelise:** split the range into sub-ranges, one per process (they're
  independent).
- With NumPy, the octets of millions of addresses can be computed in a few array
  operations.
""",
    r"""
**Validation:** must the code reject `"256.1.1.1"`, `"1.2.3"`, a prefix of 33, or
whitespace, and how (exception or skip)? And leading zeros: `"01.2.3.4"` is ambiguous
(some tools read it as octal), and Python's `ipaddress` rejects it. If the interviewer
says inputs are valid, you save minutes.

**CIDR seed:** here the block is computed **from** the seed, so the seed is always inside
it. The real question is whether host bits may be set: is `"192.168.1.5/29"` allowed,
or must the input be the network address `"192.168.1.0/29"`? Python's
`ipaddress.ip_network` raises `ValueError` ("has host bits set") unless you pass
`strict=False`.

Also worth asking: IPv6 too? Does `step` count from the seed or from the network
address?
""",
    r"""
Turn everything into integer ranges `[lo, hi]`:

- **Containment:** A contains B when `A.lo <= B.lo` and `B.hi <= A.hi`. For CIDR, it's
  the same as: A's prefix is no longer than B's, and B's address masked with A's mask
  equals A's network.
- **Overlap:** two ranges overlap when `a.lo <= b.hi and b.lo <= a.hi`.

Useful fact: two CIDR blocks never partly overlap; they're either disjoint or one
contains the other.

The standard library does this too: `b.subnet_of(a)`, `a.supernet_of(b)`,
`a.overlaps(b)`.

For many blocks: sort by `lo` and sweep to find overlaps in O(n log n); for "which block
contains this address" lookups, a binary trie on the address bits gives longest-prefix
match, which is how routers do it.
""",
]

DISCUSSION_ANSWERS["mp-monster-battle"] = [
    r"""
- **A new type:** keep the multipliers in a table, a dict
  `{(attacker_type, defender_type): multiplier}`, instead of if/else chains. A new type is
  then an enum member plus table entries; no logic changes.
- **Poison:** a `StatusEffect` class with a hook such as `on_turn_start(monster, log)`.
  A monster holds a list of effects; the battle loop calls the hooks each turn and
  removes expired effects. Poison deals damage in its hook; new effects are new classes.
- **Healing:** a turn is no longer always an attack. Introduce actions (`Attack`, `Heal`)
  chosen by the monster or a strategy, and give `Monster` a `max_health` so `heal` can
  cap.
- **Logging:** have the classes produce events and one formatter turn them into lines, so
  new actions don't spread string formatting everywhere.

This is the open/closed principle: add behaviour with new classes or data, without
editing the battle loop.
""",
    r"""
Today it does: after `battle`, the caller's monsters are damaged or dead. That surprises a
caller who wants to replay the battle, simulate several matchups with the same teams, or
compare strategies.

Alternatives:

- **Copy on entry:** `copy.deepcopy` the teams at the start, fight the copies, and return
  a result with the log, the winner and the final state. Simple, and the caller's objects
  are untouched.
- **Separate state from definitions:** keep `Monster` immutable (name, max health,
  attack, type) and track current health in a `BattleState` dict. Clean, and simulations
  are cheap.
- **Keep mutation but say so:** document it, and name it accordingly.

I'd copy on entry and return a result object.
""",
    r"""
Give each strategy one method and pass it in; the loop just calls it:

```python
class FirstAlive:
    def attacker(self, team, defender):
        return team.get_first_alive()

class MostDamage:
    def attacker(self, team, defender):
        alive = [m for m in team.monsters
                 if m.is_alive()]
        return max(alive, key=lambda m:
                   m.calculate_damage(defender))
```

`max` returns the first of several equal maximums, which is exactly the tie rule.

`battle(team_a, team_b, targeting=FirstAlive())`, and the old flag maps to a strategy
for compatibility. Each team could have its own strategy, defender selection can be a
second method, and new strategies need no change to `battle`. Define the interface with
a `typing.Protocol` so any object with that method fits.
""",
    r"""
Don't call the global `random.random()` inside the battle; **inject** the source of
randomness:

- Pass a `random.Random` instance in (`battle(..., rng=random.Random(42))`). The same seed
  gives the same battle, so a test can compare an exact log.
- For specific branches, pass a fake whose `random()` returns scripted values (always
  crit, never crit), so a test can check that a crit doubles damage without hunting for a
  seed that happens to crit.
- To check the crit **rate**, run many battles with different seeds and assert the
  observed rate is within a tolerance of the configured chance.

Seeded logs are fragile across refactors (one extra `random()` call shifts everything), so
prefer scripted fakes for behaviour tests.
""",
]

DISCUSSION_ANSWERS["mp-file-dedup"] = [
    r"""
Usually **I/O-bound**: the work is reading file contents. SHA-256 runs at very roughly
1-2 GB/s per core on modern CPUs, while a hard disk reads around 100-200 MB/s. On a fast
NVMe drive (several GB/s), hashing can become the bottleneck.

Find out: compare wall time with CPU time; watch the disk with `iostat` and the CPU with
`top` (one core at 100% means CPU-bound).

**Threads are fine for both cases:** Python releases the GIL during file reads and also
inside `hashlib` when hashing more than 2047 bytes at a time, so threads can hash in
parallel. Processes aren't needed. Parallel reads help on SSDs (they handle many
requests at once) but can hurt on a single hard disk, where the head then seeks between
files; measure.
""",
    r"""
**SHA-256** (or BLAKE2b, often faster without SHA hardware support): fast enough, and no
one can construct a collision. Avoid MD5 and SHA-1 if files might be chosen by an
attacker: colliding files have been published for both (SHAttered for SHA-1). Fast
non-cryptographic hashes such as xxHash are fine for the 1 KB prefix stage, since the
final stage decides.

Accidental collision risk: by the birthday bound, about `n² / 2**257` for n files. Even
for a billion files (2**30), that's about 2**-197, around 10**-59, far below the chance
of a hardware error.

**Byte-compare at the end?** Not needed for correctness with SHA-256, but worth it when
the next step is **destructive** (deleting or hard-linking duplicates): it costs one more
read and also protects against bugs in your own code.
""",
    r"""
Every file has the same size and prefix, so every file is read in full; that's
unavoidable, since you can't prove two files are identical without reading every byte.
What matters now:

- **Read each file once,** in chunks (memory stays constant), with bigger chunks (1 MB)
  for throughput.
- **Hard links:** paths with the same `(st_dev, st_ino)` from `os.stat` are the same file.
  Group them without reading.
- **Compare in lockstep instead of hashing:** read the candidates chunk by chunk side by
  side and split groups at the first difference. That helps when files differ early;
  identical files still need a full read.
- **Read in parallel** if the storage handles it.

Estimate the time: 10 such files is 100 GB, about 200 s at 500 MB/s. Show progress, and
make the scan resumable.
""",
    r"""
Same stages as the single-machine version, as a MapReduce-style job:

1. **Map:** each machine walks its own disks and emits `(size, path)`.
2. **Shuffle by size:** send records with the same size to the same reducer, which drops
   sizes that appear once.
3. **Prefix stage:** for the surviving candidates, the machine that **holds** each file
   computes its prefix hash (move the computation to the data, not the file to the
   computation). Shuffle again by `(size, prefix hash)`.
4. **Full-hash stage:** the same with the full hash. The reducers output the groups.

Practical issues:

- **Skew:** sizes such as 0 or 4,096 bytes can have millions of files; split hot keys
  across reducers.
- **Failures:** make stages restartable and write intermediate results to storage.
- **Change:** files may change during the scan, so re-check size and modification time
  before acting.
""",
    r"""
Keep an index and update it as files change:

- **Watch** file-system events: Linux inotify (`IN_CLOSE_WRITE` means a file was written
  and closed), macOS FSEvents, or the `watchdog` library across platforms.
- **Index:** a database mapping size → paths, plus cached prefix and full hashes keyed by
  `(path, size, mtime)`, computed lazily the first time a second file of the same size
  appears.
- **On a new file:** look up its size; if others match, compare prefix hashes, then full
  hashes, as in the batch version.
- **Also handle** deletes, renames and modifications (invalidate cached hashes).
- **Watchers can miss events:** inotify's queue overflows under load (`IN_Q_OVERFLOW`), so
  run a periodic full scan as a safety net.

If you control the writers, deduplicate at write time instead: store content by hash
(content-addressed storage) and the duplicate never lands.
""",
]

DISCUSSION_ANSWERS["mp-cluster-messages"] = [
    r"""
**Detect:** each parent starts a timer when it sends requests to its children. A child
that hasn't replied when the timer fires is resent its request, with the same request id
and exponential backoff.

**Recover:** a resend can arrive after the child already finished and its reply was the
lost message. The reference ignores a repeated request id (`_seen`), so the child would
stay silent forever. A child must therefore **remember its answer per request id and
resend it** when the request repeats. With that, retries are safe in both directions.

**Timeouts grow with depth:** a parent's wait includes its whole subtree's work and
retries, so a fixed timeout fires too early high in the tree. Have children acknowledge
quickly and send progress heartbeats, and use the timeout only for silence.

After a few failed retries, report failure (or a partial answer) to the root rather than
waiting forever.
""",
    r"""
If a node crashes mid-job, its whole subtree's answer never arrives, and its children
can't reach anyone else (they only talk to their parent and children). Without timeouts,
the root waits forever.

With timeouts, the root still can't be sure: in an asynchronous network, a crashed node
and a very slow one look the same. A timeout is a **guess**. So the root can only say
"complete, assuming nothing was slower than T", or report a partial answer: "at least
N machines; the subtree under node 7 didn't answer".

Ways to improve:

- **Heartbeats** between neighbours to suspect failures earlier;
- **Re-parenting** orphaned children to a living ancestor;
- **Making the answer's meaning explicit:** a count is a snapshot at some time, and
  machines can join or leave during it.
""",
    r"""
In the reference, per node:

- **While a job runs:** `_pending[rid]`, the set of children still owed an answer
  (O(children)) and their results. For `count` those are small numbers; for `topology`
  they're whole subtree strings, which near the root means most of the tree. It's deleted
  as soon as the node replies.
- **Forever:** `_seen` gets one request id per job and never shrinks. That's a memory
  leak in a long-running cluster.

Why it can't simply forget: a duplicate can arrive "at any later time". Bounded fixes:

- **Increasing ids:** the root numbers jobs (`count-1`, `count-2`...), so a node can keep
  a high-water mark plus a small window of recent ids, and drop anything older than the
  window.
- **A maximum delay:** if the network guarantees duplicates arrive within some time T,
  forget an id T after the job ends.
""",
    r"""
**Time:** requests go down level by level and results come up, and siblings work in
parallel, so a job takes about `2 × depth` message delays: 2 × 10,000 = 20,000. At 1 ms
per hop, about 20 seconds, however many nodes there are. Total messages: 2 per non-root
node, about 2 million.

**Topology message size:** a node's reply contains its whole subtree. The root's final
answer contains all 1 million ids, several megabytes in one string. The total bytes sent
is worse: every id is copied once per ancestor, so the sum is (number of nodes × average
depth × id length). In a tree that deep, it can reach gigabytes.

Options:

- don't send the topology to the root at all: each node keeps its own part, and the
  root fetches pieces on demand;
- stream fragments instead of nesting whole subtrees in one message;
- compress messages;
- question whether the whole map must be printed in one place.
""",
    r"""
**Custom strings** (`REQ|count|rid`): short, fast and easy to read in a log. But you own
the escaping: an id containing `|`, `,` or `(` breaks parsing or the topology format,
and adding a field means touching every `split`.

**JSON:** handles escaping and nesting, is self-describing (`{"type": "res", "rid": ...}`),
lets you add fields such as a version or a sender without breaking old nodes, and is easy
to validate. It's larger and slower to parse.

**At scale:** a schema-based binary format such as Protocol Buffers: small, fast, and
versioned, at the cost of a build step.

For this exercise, JSON with a `version` field is the safest choice.
""",
]

DISCUSSION_ANSWERS["mp-gpu-credits"] = [
    r"""
A **min-heap** of live grants, `[expires_at, seq, remaining]`, so the grant that expires
soonest is always on top:

- **add a grant:** push, O(log g), with g live grants;
- **usage:** take from the top grant; a grant used up is popped, O(log g). Each grant is
  pushed and popped once, so all the burning together costs O(n log n);
- **expiry:** pop grants whose end is in the past, O(log g) each, also once per grant;
- **balance:** a running total kept with the heap, so O(1) after catching up.

Events live in a list sorted by time (`bisect.insort`): O(log n) to find the spot, and
O(n) worst case to shift the list. When events arrive in time order, the insert goes at
the end and is cheap. `get_balance` only applies events since the last call, so the
in-order workload costs O(log g) per event. An event in the past resets and replays
everything: O(n log n).
""",
    r"""
A late event only changes what happens **after** its timestamp, but everything after it
can change (a late grant may expire sooner and change which grant later usage burned).
So replay from that point instead of from the start:

- **Checkpoints:** save the state (heap, total, debt) every K events. For a late event at
  time t, restore the last checkpoint before t and replay from there: O(K + events
  after t) instead of O(all events).
- **An allowed lateness window:** if events are rarely more than a few minutes late,
  keep only that recent stretch mutable and treat older state as final (like streaming
  watermarks), with a rare full rebuild for very late events.
- **Persistent data structures** give every version of the state cheaply, at the cost of
  complexity.
""",
    r"""
- **Ledger as the source of truth** in a database, with usage events carrying unique ids
  so a retried event isn't charged twice.
- **Check before a job starts:** the scheduler asks the ledger first. Better, **reserve**
  the job's estimated cost (like a card authorisation) and settle the actual usage when
  it ends, so a customer can't start more jobs than their balance covers.
- **Metering:** running jobs report usage regularly (GPU-seconds every minute), so a long
  job burns credit as it runs, and can be stopped or warned when credit runs out.
- **Tiers:** credits limit total spend, while rate limits control burstiness: a token
  bucket per customer for job starts, and a cap on GPUs in use at once (higher tiers get
  more).
- **Debt policy:** decide how much negative balance a tier may run before new jobs are
  refused, and notify customers before that happens.
""",
    r"""
- **One writer per customer:** route all of a customer's events to one place, such as a
  message-queue partition keyed by customer id, so one consumer applies them in order
  without races.
- **Or database transactions:** lock the customer's row (`SELECT ... FOR UPDATE`) or use
  serializable isolation while applying an event.
- **Idempotency:** each event has a unique id with a unique constraint, so retries from
  the producing services are harmless.
- **Append-only events:** store events as the source of truth and derive balances from
  them (event sourcing). The ledger can then be rebuilt and audited.
- **Clocks:** timestamps from different services can disagree. Decide whose clock
  defines an event's time, and handle late events as in the previous answer.
""",
]

DISCUSSION_ANSWERS["ml-inmemory-db"] = [
    r"""
Keep each record's field names **sorted** as you write, instead of sorting on every scan:

- **A sorted list plus `bisect`:** `insort` on a new field is O(log f) to find the spot
  plus O(f) to shift the list (a fast memory move in practice); deleting is the same.
  `scan` is then O(f) with no sort.
- **Prefix scans:** `bisect_left(names, prefix)` finds the first candidate, then walk
  forward while names start with the prefix: O(log f + matches).
- **`SortedDict` from `sortedcontainers`** gives O(log f) inserts and deletes if records
  get huge.
- **Or cache:** keep the sorted list and drop it on any write, so many scans between
  writes pay for one sort.

Expiry: with lazy expiry, expired names stay in the sorted list and scans skip them.
Removing them eagerly costs the same O(f) delete per expiring field.
""",
    r"""
- **An expiry heap:** push `(expires_at, key, field)` whenever a TTL is set. At the start
  of each call, pop entries whose time has passed and delete the field **only if it
  still has that expiry**; it may have been overwritten or deleted since, which leaves
  stale heap entries to skip. Each TTL costs O(log n) once, amortized.
- **Bound the work per call:** remove at most, say, 100 entries per call, so one call
  never stalls on a mass expiry; the rest go on later calls.
- **Sampling (what Redis does):** besides deleting a key lazily when it's accessed, Redis
  regularly tests a small random sample of keys with a TTL, deletes the expired ones,
  and repeats while more than about 25% of the sample was expired. That keeps the share
  of expired-but-present keys low without a full scan.
""",
    r"""
- **Copy-on-write:** store the data in a persistent (immutable, structure-sharing) map. A
  backup keeps a reference to the current version, O(1); a write copies only the path to
  the changed entry, O(log n). Restore points the database at the old version, O(1),
  plus recomputing TTLs. Redis uses the operating system's copy-on-write: it `fork`s and
  the child writes the snapshot while the parent keeps serving.
- **Write-ahead log plus periodic snapshots:** a backup only records its timestamp and
  the log position. Restore loads the nearest snapshot before that point and replays the
  log up to it: O(snapshot size + log entries replayed), so snapshot more often to make
  restores faster.

Either way, remember the TTL rule: the backup must give each field its **remaining** time
at backup time, so the expiry is recomputed from the restore time.
""",
    r"""
- **TTL:** visibility compares an expiry with the caller's timestamp. A late caller with
  an older timestamp sees a field another caller already saw expire.
- **Overwrites:** with last write wins by arrival, a `set` stamped 10 that arrives after a
  `set` stamped 12 replaces the newer value.
- **Backups:** "the latest backup at or before t" assumes backups were stored in time
  order; out-of-order backups break the lookup, and restores become ambiguous.

Ways to handle it:

- **Reject** a call older than the last timestamp seen. Simplest, and makes the problem
  visible.
- **One clock:** the server assigns timestamps on arrival instead of trusting clients.
- **Versions (MVCC):** keep each field's versions by timestamp; `get(t)` reads the latest
  version at or before t, so out-of-order writes land in the right place. Bigtable does
  this.
""",
    r"""
Start with **one lock around every public method**. Each method reads and writes several
structures (records, the expiry heap, backups), so each must be atomic. The GIL doesn't
make a multi-step operation atomic, and iterating a dict while another thread changes it
raises `RuntimeError: dictionary changed size during iteration`.

To allow more parallelism:

- **Lock striping:** N locks, picked by `hash(key) % N`. `set`, `get`, `delete` and scans
  touch one key, so different keys proceed in parallel.
- **Backup and restore** touch everything: take all stripe locks in a fixed order, or use
  a global readers-writer lock (single-key operations share it; backup and restore take
  it exclusively).
- **Reads that clean up** (lazy expiry deleting on `get`) are writes; either make reads
  pure or treat them as writers.

Python's standard library has no readers-writer lock, so keep the single lock until
measurements show contention.
""",
]

DISCUSSION_ANSWERS["ml-bank-system"] = [
    r"""
- **Integers in minor units, per currency:** store `(amount, currency)` with the amount in
  the currency's smallest unit. Currencies differ: JPY has no minor unit, USD has 2
  decimals, KWD has 3 (ISO 4217 lists them).
- **Never add different currencies:** an account holds a balance per currency, and
  `top_spenders` must say which currency, or convert at a stated rate.
- **Conversion:** a transfer between currencies needs an exchange rate with a timestamp,
  an explicit rounding rule (with `Decimal` and a named rounding mode), and a record of
  both amounts and the rate, so it can be audited.
- **Floats:** decimal amounts have no exact binary value, so `0.1 + 0.2 != 0.3` and
  `int(19.99 * 100) == 1998`; balances drift and equality checks fail.
""",
    r"""
Keep the accounts ordered by `(-total, account_id)` all the time:

- **A sorted container** (`SortedList` from `sortedcontainers`, a balanced tree, a skip
  list, or a Redis sorted set): when a total changes, remove the old entry and insert the
  new one, O(log N). `top_spenders(n)` reads the first n entries, O(log N + n).
- **A bounded heap** works for a **fixed** n, because totals only grow: an account can
  only enter the top n through its own update, so compare it with the smallest of the
  top n (O(log n)). It breaks when n varies between calls, and when a merge removes an
  account that was in the top n, since the replacement must come from the rest.

So the sorted container is the general answer: O(log N) per transfer, payment or merge,
and cheap queries.
""",
    r"""
**Scheduling:** payments live in the database with `due_at` and `status = 'pending'`,
indexed by `due_at`. Workers repeatedly claim due payments:

```sql
SELECT ... WHERE status = 'pending'
  AND due_at <= now()
LIMIT 100 FOR UPDATE SKIP LOCKED
```

`SKIP LOCKED` lets several workers take different payments without waiting on each other.

**Exactly once:** in **one transaction**, debit the account and set the status to
`executed` or `skipped` (with `WHERE status = 'pending'`). A crash before the commit rolls
everything back and the payment runs again; after the commit it's marked and never
reruns.

If the payment calls an outside system (another bank), that call can't join your
transaction. Send it with an **idempotency key** (the payment id) so a retry after a crash
doesn't pay twice, and record what you'll send in the same transaction (the outbox
pattern). "Exactly once" in practice means at-least-once attempts plus an idempotent
effect.
""",
    r"""
The reference keeps, per account, a list of `(time, balance)` changes and answers
`get_balance` with `bisect`: O(log k) per query, but memory grows with every operation.

To bound it:

- **Snapshots plus a log:** store each account's balance at the end of each day, plus the
  transactions. `get_balance(t)` takes the last snapshot before t and replays that day's
  transactions up to t.
- **Retention:** keep the detailed log for as long as regulation and the product require
  (often years for a bank), then keep only daily or monthly snapshots, so old queries get
  coarser answers.
- **Tiered storage:** move old history to cheap archive storage and answer old queries
  from there, more slowly.

The transaction log itself is usually kept as the legal record, so in practice you bound
what's **in memory**, not what exists.
""",
    r"""
**Lost updates:** two transfers both read a balance of 100, both subtract, both write, and
one subtraction disappears. Fixes:

- in a database, let it do the arithmetic atomically:
  `UPDATE accounts SET balance = balance - ? WHERE id = ? AND balance >= ?`, and check
  that one row changed;
- or lock the rows (`SELECT ... FOR UPDATE`) inside a transaction.

**Deadlocks:** transfer A→B locks A then waits for B while B→A locks B and waits for A.
Always lock in one global order, such as sorted account id:

```python
first, second = sorted([source, target])
with locks[first], locks[second]:
    ...  # check the balance, move the money
```

Databases also detect deadlocks and abort one transaction, so the application must be
ready to retry it.
""",
]

DISCUSSION_ANSWERS["ml-cloud-storage"] = [
    r"""
**Sorted names plus `bisect`:** files sharing a prefix are adjacent in sorted order, so
find the first with `bisect_left`, walk while names match, and pick the n largest:

```python
i = bisect_left(names, prefix)
hits = []
while (i < len(names)
       and names[i].startswith(prefix)):
    hits.append(names[i])
    i += 1
top = heapq.nsmallest(
    n, hits, key=lambda f: (-sizes[f], f))
```

That's O(log N + m log n) for m matches, fast for narrow prefixes. Adds and deletes use
`insort` / `del`: O(log N) to find the spot, O(N) to shift (or O(log N) with a
`SortedList`).

**A trie with per-node top-k:** each node keeps the k largest files below it. A query is
O(prefix length + k) for n ≤ k, even for broad prefixes. But an add updates every node on
its path, O(L × k), and deleting a file that's in a node's top k means rebuilding that
node's list from its children. Choose the trie only if broad prefixes are common.
""",
    r"""
It matters when users own millions of files, or merges happen in a request path: the
request takes as long as the file count.

For O(1) merges, store ownership **indirectly** with a union-find (disjoint set):

- each file points to the user it was created by;
- a merge links user 2's root to user 1's root, O(1), and adds the used size and the
  capacity at the root;
- finding a file's real owner follows the links to the root. With path compression and
  union by size, that's nearly O(1) amortized.

Catch: user 2's id can be created again later. Give each created user a fresh internal
number, and map the external id to the current number, so a new user with an old id isn't
linked to the merged one.
""",
    r"""
- **Copy-on-write:** keep each user's files in a persistent (immutable, structure-sharing)
  map. A backup stores a reference to the current version, O(1), and later changes create
  new versions that share most of the structure.
- **A change log since the backup:** record each add and delete for the user. A backup
  clears the log; a restore undoes the logged changes in reverse.

Restore cost: with copy-on-write, O(1) to get the backed-up file list, but the work is
still proportional to the files involved, because restore must delete the current files
and re-check each backed-up name, since the spec skips names now owned by someone else.
With a change log, it's proportional to the changes since the backup, which is a big
win when backups are recent and users have many files.
""",
    r"""
Every public method is check-then-act on shared dicts:

- `add_file`: two threads both see the name as free, both insert, and one size
  silently wins.
- `add_file_by`: both pass the capacity check, so the user ends up over capacity.
- `merge_user` and `restore_user` take many steps; another thread can see the files half
  moved, or add a name in the middle of a restore.

Fixes:

- **One lock around every public method:** simple and correct, and each call is short
  and in memory, so contention is rarely a problem.
- **Finer locks if needed:** one lock for the global name table, plus one per user, always
  taken in a fixed order (global first, then users by id) so a merge, which needs two
  users, can't deadlock.

The GIL doesn't help: it makes single bytecode steps atomic, not a check followed by a
write.
""",
    r"""
- **Log every operation:** append each successful change (add, delete, add user, merge,
  restore, backup) to a write-ahead log and `fsync` it before returning. A merge or
  restore is **one** record, so replay applies it all or nothing.
- **Rebuild on start:** replay the log into the dicts and rebuild the derived indexes
  (sorted names, per-user totals). Indexes are never stored, so they can't disagree with
  the data.
- **Snapshots:** periodically write the whole state to a new file, then truncate the log,
  so start-up doesn't replay years of history.
- **Or use a database** such as SQLite as the source of truth: write in a transaction
  first, then update memory. The in-memory indexes are a cache rebuilt at start-up.
""",
]

DISCUSSION_ANSWERS["ml-job-queue"] = [
    r"""
- **Visibility timeout** (Amazon SQS): a message handed to a worker is hidden for a set
  time. If the worker doesn't delete it in time, it becomes visible again for another
  worker.
- **Leases with heartbeats:** a worker holds a lease with an expiry and renews it while
  working, so long jobs don't time out but crashed workers lose the job quickly.
- **Connection-based acknowledgements** (RabbitMQ): an unacknowledged message is
  requeued when the worker's connection or channel closes.

All of them mean a job can run **more than once** (the "crashed" worker may only have
been slow), so jobs must be idempotent, or results must be checked by attempt (next
question).
""",
    r"""
With the current API, `complete(job_id)` from the old worker is accepted and finishes the
**new** attempt, which is still running.

- **Attempt ids:** `next_job` returns `(job_id, attempt)`, and `complete` must send the
  same attempt. Accept it only if that attempt is the one currently running; otherwise
  return `False`.
- **Fencing tokens:** the same idea extended to side effects: every lease carries a number
  that only grows, and whatever the worker writes to (storage, a results table) rejects
  writes with an older number than it has seen. Then even a paused worker that wakes up
  later can't overwrite the newer attempt's output.
""",
    r"""
**Aging:** raise a job's effective priority the longer it waits:
`effective = priority + (now - enqueued_at) / A`, one level per A milliseconds. That
seems to need re-sorting as time passes, but every job ages at the same rate, so the
order is the order of `priority - enqueued_at / A`, which never changes. Keep the heap
key as `priority * A - enqueued_at`: no re-sorting.

**Fairness between tenants:** instead of one global priority order, pick the **tenant**
first, then that tenant's best job:

- round-robin over tenants with queued jobs;
- **weighted fair queueing** or deficit round robin, where a tenant's weight (its tier)
  decides its share of workers;
- per-tenant quotas over time, not only concurrency.
""",
    r"""
In `complete(..., ok=False)` (and on timeout): instead of re-queuing now, set
`not_before = now + backoff`, with
`backoff = random.uniform(0, min(cap, base * 2 ** failures))` ("full jitter", so failed
jobs don't all retry at the same instant).

`next_job` changes: waiting jobs go into a **delay heap** ordered by `not_before`. At the
start of each call, move jobs whose time has come into the normal queues, as timeouts are
already handled, and they then take their place at the back of their priority.

Two more improvements:

- honour the API's `retry-after` when it sends one;
- the rate limit is shared by **all** jobs, so put a global limiter (a token bucket for
  the LLM API) in front of `next_job`: when the API is saturated, hand out nothing rather
  than start jobs that will fail.
""",
    r"""
Two common designs:

- **A shared database:** jobs in Postgres; workers claim the best job with
  `ORDER BY priority DESC, seq LIMIT 1 FOR UPDATE SKIP LOCKED`, inside a transaction that
  also checks and increments the tenant's running count (a conditional update on the
  tenant row). Leases with expiry times replace the in-memory timeouts. Correct and
  simple to operate; the database becomes the limit at very high job rates.
- **One scheduler process:** keep this exact in-memory structure in one leader process
  that logs every change; workers ask it for jobs over the network, and a standby takes
  over if it dies (leader election). Exact order and limits, with the leader as the
  bottleneck.

**Sharding** by tenant scales further but loses strict global priority order; usually
fine if you only promise priority within a tenant.
""",
]

DISCUSSION_ANSWERS["g-snapshot-array"] = [
    r"""
A naive history appends one entry per `set`, so a million edits between two snaps cost a
million entries, though only the last can ever be read.

The fix: each slot's history holds at most **one entry per snapshot interval**. If the
slot's last entry belongs to the version still open (`ids[-1] == version`), overwrite its
value instead of appending. A million edits then cost one entry, and memory is
O(distinct (slot, interval) pairs + snaps), at most the number of `set` calls.

The per-version change set (`_changed`) is a set, so it also stores the slot only once
however often it's edited.
""",
    r"""
Say the oldest snapshot to keep is c.

- **Each slot:** keep its **latest entry with id ≤ c**, because that's the value
  `get(slot, c)` returns, and delete the older ones. `bisect_right(ids, c)` still finds
  the kept entry, so reads of c and later are unchanged.
- **Only touch slots that need it:** a slot has something to prune only if it was edited
  in one of the versions being dropped, and the per-version change sets list exactly
  those. The cost is proportional to what's removed, not to `length`.
- **Change sets** of versions ≤ c can go too; `diff` between kept snapshots only reads
  sets after the older one.
- **Don't renumber** snapshots. Ids are what devices store; asking for a dropped id raises
  `ValueError` like an unknown one.
""",
    r"""
`diff` merges the change sets of every version between the two snapshots, then compares
`get` for each candidate: about Σ|sets| + U log h, where U is the size of the union. A
full scan compares all slots: about `length × log h`.

The scan wins when Σ|sets| is close to or above `length`:

- the union covers almost every slot anyway;
- the same slots were edited in thousands of intervals (Σ|sets| far bigger than the union
  it produces), for example 10 slots edited before each of 100,000 snapshots.

Since both costs can be estimated cheaply (keep a prefix sum of change-set sizes), pick
the cheaper one per call. Simpler alternative: cap the merge, and switch to the scan once
it has touched `length` entries.
""",
    r"""
**By hand**, in a few lines each:

- the statement's example;
- `get` of a slot never set (0), and a snap with no edits;
- several sets between two snaps (last wins), and a set **after** a snap not changing it;
- `diff` where a slot goes 5 → 7 → 5 (not a difference), `diff(s, s) == []`, swapped
  arguments;
- bad index (`IndexError`) and unknown snap id (`ValueError`).

**Randomized:** a reference model that copies the whole array on every `snap()`. Run
thousands of random operations on a small store (length 5, values 0-3, so values often
repeat) against both, and check the property: for every slot i and snapshot s,
`get(i, s) == copies[s][i]`; `diff(a, b)` equals the indices where `copies[a]` and
`copies[b]` differ. Use fixed seeds so a failure can be replayed, and print the operation
list when one fails.
""",
]

DISCUSSION_ANSWERS["g-timestamped-store"] = [
    r"""
Two problems.

- **Wrong order:** with clocks a few hundred milliseconds apart, a write that really
  happened later can carry an earlier timestamp. The older value then wins, and "what was
  the flag at 10:42:07?" is wrong around the change.
- **Replicas disagree:** "the later **call** wins" uses arrival order, and each replica sees
  a different arrival order, so two replicas can keep different winners for the same
  timestamp.

Instead:

- break ties deterministically, for example by `(timestamp, replica_id)`, so every replica
  picks the same winner;
- order with **logical** time: Lamport clocks or hybrid logical clocks (physical time plus
  a counter that never goes backwards);
- or send all writes through one ordered log (a leader, or consensus such as Raft) that
  assigns versions. Google's Spanner uses clocks with a known error bound and waits out
  the uncertainty before committing.
""",
    r"""
`list.insert` moves every later element one place, but it's a fast memory copy: inserting
at the front of a 100,000-element list took about 20 µs when measured. The occasional
straggler is cheap.

It hurts when stragglers are **common** on huge keys: inserting 100,000 values each at the
front (fully reversed arrival) took about 1.1 s, and it grows quadratically, so millions
would take minutes.

Options:

- **`SortedList`** (`sortedcontainers`): a list of small sorted lists, inserts in about
  O(log n); or a B-tree or skip list.
- **Main list plus a buffer:** since most writes arrive in order, append those to the main
  list, put stragglers into a small sorted side list, search both on `get`, and merge the
  side list in when it grows. That's the idea behind log-structured merge trees.
""",
    r"""
- **Drop repeated values (lossless for `get`):** a write that sets the same value as the
  write just before it doesn't change any `get` answer, so it can go. Flags rarely change,
  so this often removes most entries. `history`, which lists writes, would change, so
  decide whether history must be exact.
- **A retention cutoff:** for writes older than the cutoff, keep only the **last** one
  before it. `get(t)` stays exact for every `t` at or after the cutoff. For earlier `t` the
  store can no longer tell, so return "history truncated" rather than a value that may be
  wrong.
- **Archive:** move old entries to cheap storage instead of deleting them, if incident
  reviews may need them.
""",
    r"""
**Each call:** append one record `(op, key, value, timestamp)` to a log file and `fsync`
before returning (or group several calls per `fsync`). A delete is a record too, so
tombstones survive.

**At start-up:** replaying calls one by one works, but stragglers make that up to
O(h) per insert. Faster:

1. read every record, grouping by key in file order;
2. sort each key's records by timestamp with Python's **stable** sort, so records with
   equal timestamps stay in arrival order;
3. keep the last record of each equal-timestamp run, so "the later call wins" still
   holds.

That's O(N log N) in total. To keep start-up fast as the log grows, periodically write a
snapshot of the sorted lists and start a new log after it.
""",
]

DISCUSSION_ANSWERS["g-stream-average"] = [
    r"""
The window removes a **specific** element: the oldest one. With lazy deletion you don't
remove it from the heap right away; you remember "this entry is gone" and skip it when it
reaches the top.

If entries were just values, "the 9 is gone" would be ambiguous when the window holds two
9s, possibly in different buckets (one among the dropped high values, one in the middle).
Marking the wrong one makes bucket sizes and sums wrong.

With `(value, arrival_id)`, every entry is unique:

- "is it still live?" is an exact lookup by id;
- a dict from id to bucket says which bucket to update;
- tuples compare by id when values tie, which gives a total order, so "move the smallest
  item of the high bucket" is always well defined.
""",
    r"""
Stale entries sit in a heap until they reach the top. One buried deep in the heap may
never get there, so without a limit, memory grows with the length of the **stream**, not
the window: unbounded for a dashboard that runs for months.

The reference bounds it: when a bucket's heap holds more than `2 × live + 32` entries, it
rebuilds the heaps from the live entries in O(live). Heaps therefore stay O(n). The
rebuild happens only after at least `live + 32` discards since the last one, so its cost
is O(1) amortized per discard.

Alternatives: a structure with real deletion, such as an indexed heap that tracks each
entry's position (O(log n) delete), or a `SortedList`.
""",
    r"""
No. The values to drop are the largest across **all** hosts, not each host's largest, and
hosts have different volumes, so per-host trimmed means can't be combined into the global
one.

Ship **mergeable summaries** instead:

- **count and sum:** the plain mean merges exactly;
- **a histogram** with fixed buckets (often logarithmic): merging adds bucket counts.
  Percentiles and a trimmed mean are then accurate to about one bucket's width;
  logarithmic buckets give a bounded **relative** error;
- **t-digest** or **DDSketch**: small sketches built for this, merge cleanly, and are most
  accurate at the tails, where latency matters.

From the merged summary, the trimmed mean is the average of the values between two
percentiles (using bucket midpoints), so it's approximate; how approximate depends on the
bucket widths or the sketch's settings.
""",
    r"""
**Hand-made windows:**

- `n = 1`; a window not yet full;
- duplicates: dropping 1 from `[5, 9, 9]` leaves `[5, 9]` → 7.0;
- the dropped maximum (the 500) sliding **out** of the window, so another value must
  become "dropped";
- all values equal; negative values;
- `drop_high + drop_low = n - 1`, so one value is left;
- errors: a window with too few values, invalid constructor arguments.

**Randomized:** a brute force that keeps a deque and, on `average()`, computes
`sum(sorted(w)[lo:len(w) - hi]) / (len(w) - lo - hi)`. Feed both thousands of values from
a small range (to force duplicates), with random `n`, `drop_high` and `drop_low`, and
compare after every `add`. Both divide an exact integer sum by a count, so the floats
should be identical, not just close. Use fixed seeds.
""",
]

DISCUSSION_ANSWERS["g-range-overwrite"] = [
    r"""
The last booking wins. Going backwards from the last booking, the **first** value a slot
receives is its final value, so a slot that's already painted is never touched again:
each slot is written once.

But you still have to **skip** painted slots quickly. A boolean array only tells you
whether a slot is painted; stepping over a long painted stretch slot by slot is still
O(n) per booking, so O(n × q) overall when bookings overlap heavily.

The union-find pointer `next[i]` means "the first unpainted slot at or after i". After
painting slot i, link it to i + 1. With path compression, a lookup jumps over a whole
painted stretch at once, so all lookups together cost O((n + q) α(n)), effectively
linear.
""",
    r"""
- **Offline union-find:** needs every booking up front and an array of size n. Very fast
  and short to write.
- **Ordered interval map:** sorted runs `(start, value)`. A paint splits the runs at
  `left` and `right + 1`, removes the runs in between, and inserts one. Works live, uses
  memory proportional to the number of runs, and handles n = 10^9.

**With cancellations,** neither is enough: cancelling must reveal whatever was underneath,
but both throw that away. You need every booking kept, with the rule "a slot shows the
latest live booking covering it". One structure: a segment tree over the slots
(coordinate-compressed), where each node holds the ids of bookings that cover its whole
range, in a max-heap. A lookup takes the largest live id among the O(log n) nodes on the
path from root to leaf. Cancelling just marks the id dead; a dead id is discarded when it
reaches the top of a node's heap (lazy deletion).

I'd ship the interval map for live bookings, and the segment tree only if cancellations
are required.
""",
    r"""
Inserting into a Python list of m runs shifts up to m pointers. That's a fast memory copy,
so it's fine up to hundreds of thousands of runs. A paint also **removes** the runs it
covers, so m often stays small.

It matters in the worst case: many small paints (say every other slot) create millions of
runs, and each paint costs O(m), so the total is O(q × m).

Alternatives with O(log m) updates:

- a balanced search tree or skip list keyed by run start (`SortedDict` from
  `sortedcontainers` in Python, `TreeMap` in Java);
- a **segment tree with lazy assignment:** "set range to value" in O(log n). With n up to
  10^9, build nodes only when first needed (a dynamic segment tree, depth about 30), or
  compress coordinates if the bookings are known.
""",
    r"""
**By hand first:**

- a booking nested inside an earlier one, and the reverse (a wide booking after a narrow
  one replaces it);
- touching ranges (`right + 1 == next left`) and identical ranges (the later wins);
- single-slot bookings at slot 0 and slot n - 1;
- campaign id `0`: it's a real value, so painting 0 must still count as painted and not
  look "free";
- `n = 0` with no bookings; an invalid booking after valid ones (raises before painting
  anything).

**Randomized:** the naive painter (write every slot of every booking) on small n
(around 20) with random bookings, comparing the whole timeline. For `Canvas`, after each
paint compare `color(i)` for every slot with the naive array. Fixed seeds, and print the
bookings when a case fails.
""",
]

DISCUSSION_ANSWERS["g-word-ladder"] = [
    r"""
Precompute the **wildcard buckets** once per catalogue version: for each code, its L
patterns (`"B*T"`, `"*AT"`, `"BA*"`) map to the set of codes matching them. For 50,000
codes of length 10, that's 500,000 entries, built once instead of on every query.

Updates:

- **add a code:** add it to its L buckets, O(L);
- **remove a code:** discard it from its L buckets, O(L).

For the daily rebuild, build the new index beside the old one and swap the reference in
one step, so queries never see a half-built index. If some routes are asked again and
again, cache their answers too, keyed by catalogue version.
""",
    r"""
**When it helps:** with branching factor b and answer length d, one-sided BFS explores
about b^d codes; searching from both ends and meeting in the middle explores about
2 × b^(d/2). That matters when codes have many neighbours and plans are long. You need
the target known in advance, which it is.

**Stopping rule:**

- expand one **complete layer** at a time, always from the side with the smaller
  frontier;
- when that layer reaches codes the other side has already visited, finish the layer,
  and return the smallest `dist_from_start + dist_to_target` over all meeting points
  found in it.

Finishing the layer costs little and makes the rule easy to argue, and for the count or
the lexicographically smallest plan you need every meeting point of that layer anyway.
""",
    r"""
**Shard the buckets** by a hash of the pattern, so each machine owns some patterns and
their codes. The visited set can be sharded by a hash of the code.

**One BFS layer:**

1. for every frontier code, generate its L patterns and group them by shard;
2. send **one batched request per shard**, all in parallel, getting back the codes in
   those buckets (one round trip);
3. check and add the new codes to the visited set, grouped by its shards (a second
   round trip, or combine it with the next layer's request).

So about one or two parallel round trips per layer, and as many layers as the answer
is long. The traffic is proportional to frontier size × L × bucket size. Watch for
**hot patterns** (`"*AT"` matching thousands of codes): cap or split large buckets.
""",
    r"""
**An independent brute force** for tiny catalogues: enumerate paths with a plain DFS that
never revisits a code and is cut off at the shortest length (known from part 1), and count
them. It shares no code with the BFS counting.

**Catalogues with counts you can work out by hand:**

- start `AA`, target `BB`, catalogue `{AB, BA, BB}`: 2 plans;
- every string of length L over `{A, B}`, from `AA...A` to `BB...B`: each position must
  flip exactly once, in any order, so there are **L!** plans (6 for L = 3, 24 for L = 4);
- k diamonds in a row (two routes through each): 2^k plans;
- duplicates in the catalogue: the count must not change;
- unreachable target: 0; `start == target`: 1.

Then a randomized comparison of the brute force and the real function on small random
catalogues over a 2-3 letter alphabet, so that many paths exist.
""",
]

DISCUSSION_ANSWERS["g-org-chart"] = [
    r"""
- **Binary lifting:** O(n log n) memory (17 ancestors each for 100,000 people), O(log n)
  per query, answers queries as they come, and gives distance easily with depths.
- **Euler tour + sparse table:** turns LCA into a range-minimum query over the tour,
  answered in **O(1)**. The plain sparse table is also O(n log n) memory, so pick it for
  very high query volume, not to save memory. Replacing the sparse table with a segment
  tree gives O(n) memory and O(log n) queries.
- **Tarjan's offline LCA:** if all queries are known up front (a nightly batch), one
  traversal with union-find answers them all in O((n + q) α(n)) time and O(n + q)
  memory.

Also: real org charts are shallow (often 10-15 levels), so walking up from both people
using depths is O(depth) and may be all you need. The 100,000-deep chain is a test case.
""",
    r"""
A move changes the ancestors and depths of the person's **whole subtree**, so every
precomputed table in that subtree is stale. Rebuilding just that part is
O(subtree × log n).

Options:

- **Keep the live parent map as the truth** and answer by walking up with depths. With a
  shallow real chart that's fast and never stale; keep the tables only if profiling says
  so.
- **Nightly rebuild plus today's moves:** answer from the tables unless one of the two
  people is in a subtree that moved today, in which case walk up with the live map.
- **A dynamic-tree structure** (link-cut trees) supports moves and LCA in O(log n)
  amortized, but it's a lot of code for this problem.

On staleness: for routing approvals, a few minutes is fine, but check the approver's
authority again when they approve, so a stale answer can't approve anything.
""",
    r"""
Validate **once, when the chart is loaded**, not on every query:

- exactly one person has no manager;
- every manager also appears as an employee;
- no employee appears twice;
- no cycles: walking up from everyone must reach the CEO. Equivalently, count the
  people reachable from the CEO with an iterative traversal; anyone unreached is in a
  cycle or under a missing manager.

What to return: reject the load with a list of **specific** problems ("cycle: a → b → a",
"manager x not found for y") sent to the HR data owners, and keep serving yesterday's
good chart. If the business needs partial service, load the valid tree and quarantine the
bad records; queries involving them return a clear error, not a guess. Never let a query
loop forever on a cycle.
""",
    r"""
Use the simple version (collect one person's ancestors in a set, walk up from the other)
as the reference. It's obviously correct and fast enough on small charts.

- **Random trees from a fixed seed:** node i picks a random parent among nodes 0..i-1,
  which always gives a valid tree. Add fixed shapes: a chain, a star, a Y, a complete
  binary tree.
- **Queries:** random pairs, plus `a == b`, ancestor and descendant pairs, the CEO, and
  unknown names.
- **Compare** `common_manager` and `distance` for every query, with charts of up to a few
  hundred people, so the reference stays fast.
- **One large chain** (100,000 deep) checks that nothing recurses.

Printing the seed on failure makes every failure reproducible.
""",
]

DISCUSSION_ANSWERS["g-alien-order"] = [
    r"""
Lexicographic order is transitive: if every **neighbouring** pair is in order under some
alphabet, the whole list is sorted under it, so every pair is in order. Any alphabet
that satisfies the neighbouring constraints therefore satisfies all pairwise constraints;
comparing non-neighbours adds nothing new.

Cost of all pairs: 60,000 × 59,999 / 2 ≈ 1.8 billion comparisons of up to 10 letters
each, far too slow. Neighbours only: 59,999 comparisons.

Neighbours are also enough to catch the prefix error (`"abc"` before `"ab"`).
""",
    r"""
The alphabet is unique exactly when Kahn's algorithm always has **one** letter available.
When it has two or more, their relative order isn't fixed by the catalogue.

To report precisely which pairs are undetermined, compute **reachability** in the
constraint graph: letters x and y are ordered only if there's a path x → ... → y or
y → ... → x. With at most 26 letters, the transitive closure is trivial (26³ steps, or
bitsets). Every pair with no path either way is undetermined.

Send the merge job the partial order, for example "c before a, b before d; {a, d}
undetermined", and let it fall back to a stated default (such as a-z) for those pairs,
flagging names whose order depends on them.
""",
    r"""
- **New constraints:** compare neighbours within the new chunk, plus the last name of the
  previous chunk with the first of the new one, if the chunks follow each other in the
  global order.
- **Keep the transitive closure**, a 26 × 26 reachability matrix, so each new edge can be
  checked at once:
  - adding `u → v` is a **contradiction** exactly when `v` already reaches `u`: an O(1)
    lookup;
  - otherwise update: everything that reaches `u` (and `u` itself) now reaches everything
    `v` reaches (and `v` itself). That's at most 26 × 26 updates, or 26 bitset ORs.
- **Prefix errors** are caught while comparing the neighbours.

So a bad chunk is rejected the moment its first contradicting pair arrives, with the
pair of names responsible.
""",
    r"""
**Hand-made first:**

- the statement's example;
- a cycle (`["z", "x", "z"]`) and a prefix error (`["abc", "ab"]`);
- equal names next to each other;
- one name, so no constraints (expect plain a-z order);
- `["ab", "abc"]` (a prefix in the right order);
- the empty list.

**Random valid catalogues:** pick a random secret alphabet over a few letters, generate
random words, and sort them with
`sorted(words, key=lambda w: [rank[c] for c in w])`. Python's list comparison already
puts a prefix first.

Then check **properties**, not equality with the secret (several alphabets may fit):
sorting the words with the returned alphabet must give back the same list. For
`is_unique_order` and `possible_first_letters`, compare with a brute force over all
orderings of up to 6 letters.
""",
]

DISCUSSION_ANSWERS["g-islands-online"] = [
    r"""
**Quadratic input:** one long island, such as a snake filling most of the grid, with
cells repeatedly sunk and re-added near its middle. Each sink rebuilds an island of size
about n, so q events cost O(q × n). Sinking a giant island one cell at a time does the
same: n + (n - 1) + ...

**If all events are known in advance:**

- **Reverse time** when the events allow it: if land is only removed after being built,
  processing backwards turns sinks into adds, which union-find handles.
- **Offline dynamic connectivity** in general: give each cell's lifetime (from add to
  sink) to the O(log q) nodes of a segment tree over time that cover it, then walk the
  tree depth-first with a union-find **that can undo**: union by size, no path
  compression, and a stack of changes to roll back. Total about O((n + q) log q log n).
""",
    r"""
1. **Tiles in parallel:** count each tile's islands with its own union-find and label
   each island locally. Keep only the labels of land cells on the tile's border.
2. **Stitch the borders:** for each pair of neighbouring tiles, compare their facing
   border cells; where both are land, union the two local labels in a global union-find
   over `(tile, label)` pairs. That structure is small: only islands touching a border
   take part.
3. **Total:** the sum of all local counts minus the number of successful global unions.

Phases 1 and 2 are a natural MapReduce job. Planet specifics: tiles wrap around at ±180°
longitude, and polar tiles need care.
""",
    r"""
- **Union by size alone** keeps trees shallow (height at most log n), so a find costs
  O(log n).
- **Path compression alone** gives O(log n) amortized per operation in the worst case.
- **Both together** give O(α(n)) amortized, where α (the inverse Ackermann function) is
  at most 4 for any input that could ever exist: effectively constant.
- **Neither:** unions can build a chain, so a find can cost O(n) and the whole run
  becomes quadratic.

Union by size also tracks each island's size, which part 2 needs for "largest island".
""",
    r"""
**Reference:** after every event, recount the islands from scratch with a BFS over the
whole grid. Slow, but obviously right on small grids (say 6 × 6 with 200 events).
Generate random events from a fixed seed, biased towards adds, with many sinks of cells
that are land, and compare the counts after every event.

**Small grids that catch splitting bugs:**

- a **plus** shape: sinking the centre leaves **4** islands;
- a **ring:** sinking one cell leaves **1** island (catches code that assumes every sink
  separates its neighbours); sinking two opposite cells gives 2;
- a line of three: sinking the middle gives 2;
- sinking and re-adding the same cell;
- sinking water, adding land twice, coordinates outside the grid, a 1 × 1 grid.
""",
]

DISCUSSION_ANSWERS["g-query-segmentation"] = [
    r"""
**Hash set:** simple, but heavy in Python: a set of 1 million short strings measured about
92 MB, so 10 million is roughly a gigabyte. The scan also checks up to 40 substrings at
every position, slicing and hashing each one: O(n × L²) character work.

**Trie:** from each position, walk the query one letter at a time and stop as soon as no
word continues. That's O(n × L) worst case, and usually much less, because most
positions die after a few letters. A plain Python trie of dicts uses far more memory than
a set, though, so use a compact one: a double-array trie, a DAWG, or a finite-state
transducer (Lucene uses FSTs for its term dictionary; `marisa-trie` is a Python option).

Verdict: for 10 million words, a compact trie beats a hash set for this all-prefixes
scan. For a small vocabulary, a set limited to the word lengths that exist is simpler and
fast enough.
""",
    r"""
Use a **unigram language model**: each word w has probability `p(w) = count(w) / total`
from query logs, and a segmentation's score is the sum of `log p(w)` over its words. Pick
the highest score.

The DP keeps its shape; only the cost changes:
`best[i] = max over words ending at i of best[j] + log p(query[j:i])`. Still O(n × L) with
a trie. Rare words naturally lose to common ones ("cheap flights" beats "che apflights"),
and the word count no longer decides on its own.

Extensions:

- give unknown pieces a small penalty probability, so typos don't make the query
  unsplittable;
- a **bigram** model scores word pairs; the DP state becomes (position, previous word),
  which is larger but more accurate.
""",
    r"""
Query understanding usually gets a small slice of the search's total time, often a few
milliseconds. Measure: for a 20-30 character query, this DP takes microseconds in
compiled languages and well under a millisecond in Python, so the main risks are a cold
vocabulary and abusive inputs.

- **Precompute** the vocabulary structure (trie, probabilities) at deploy time, and load
  it once per process.
- **Cache** results for frequent queries in an LRU keyed by the query string. Query
  traffic is heavily skewed, so a small cache catches much of it.
- **Precompute offline** the segmentations of the most common unspaced queries.
- **Cap the input:** a 10,000-character query is abuse, not a search; truncate it or
  refuse it.
- **Degrade gracefully:** if segmentation runs out of time, pass the query through
  unsplit.
""",
    r"""
In a few lines each:

- **Empty query:** `can_segment("", [])` is `True`, `fewest_words` gives `[]`, the count
  is 1.
- **Unusable words:** a vocabulary word longer than the query, one with letters the query
  doesn't have, and the empty string (must be ignored, not loop forever or add to the
  count).
- **A tie:** the statement's `"abcd"` example must give `["a", "bcd"]`.
- **Duplicates** in the vocabulary don't change the count.
- **Ambiguity:** `"catsanddog"` with the statement's words counts 2.
- **No split:** `"cheapflightstokio"` gives `False`, `None`, `0`.
- **The whole query is one word.**

Then compare against a brute force that tries every set of cut points on queries of up
to about 12 letters.
""",
]

DISCUSSION_ANSWERS["g-ski-routes"] = [
    r"""
20,000 × 20,000 = 400 million cells, about 1.6 GB as 4-byte integers before any DP
values. A run can cross tile borders many times, in both directions, so tiles can't
simply be processed one after another.

**Iterate tiles to a fixed point:**

- each tile stores its elevations plus a one-cell **halo** (its neighbours' border
  elevations);
- compute the DP inside the tile, using the current best values of the halo cells as
  inputs;
- exchange the border cells' DP values with neighbouring tiles and recompute any tile
  whose inputs changed;
- stop when no border value changes. The number of rounds is bounded by how many times
  the best runs cross tile borders.

What crosses borders: the halo elevations once, then the border cells' DP values each
round (and, for counting, their path counts).

Alternatively, sort all cells by height on disk (an external sort) and do one ascending
pass; but that pass reads neighbours' values at random positions, which is slow on disk.
""",
    r"""
With noise, "strictly lower" is almost always true or false by accident:

- a flat plateau becomes a random slope, so runs wander across it following the noise,
  and lengths reflect the noise, not the terrain;
- exact ties almost never happen, so the tie rules stop mattering;
- results change from one survey to the next.

Fixes:

- **Require a minimum drop:** move only if the next cell is lower by more than ε, set
  from the sensor's noise level. Every move still goes strictly downhill by a fixed
  amount, so there can be no cycles.
- **Quantise** elevations to the sensor's real precision (for example 0.1 m) before
  comparing, which brings ties back.
- **Smooth** the grid first (a small average filter) to remove spikes.
""",
    r"""
**Recursion with memoization:** short and natural, but a run can pass through all 90,000
cells, so the recursion goes 90,000 deep.

- **Python:** the default recursion limit is 1,000, so it raises `RecursionError`. Raising
  the limit only goes so far: deep recursion can crash the interpreter itself, and
  running it in a thread with a bigger stack is fragile. Convert to an explicit stack.
- **Java:** frames are cheaper, but 90,000 frames can still overflow the default thread
  stack (`StackOverflowError`). Run the search in a `Thread` created with a bigger stack
  size, or go iterative.

**Sort cells by height:** sort ascending, and compute each cell from its lower neighbours,
which are always done already. No recursion at all, O(N log N) for the sort, and it
handles the tie rule and the counts in the same pass. In Java, avoid sorting boxed
objects: pack height and index into one `long` and sort a primitive array.
""",
    r"""
- `[[1, 2, 1]]`: the 2 starts two runs of length 2, so `count_longest_runs` gives 2 and
  `best_run` gives `[[0, 1], [0, 0]]` (the smaller next cell).
- A flat 2 × 2 grid: every cell is its own run of length 1, so the count is 4.
- A single cell, and the empty grids `[]` and `[[]]`.
- A staircase `[[4, 3, 2, 1]]`: one run of length 4.
- A peak with four equal neighbours:

```text
0 1 0
1 2 1
0 1 0
```

  Each 1 has two lower 0 neighbours, so there are 4 × 2 = **8** longest runs (length 3),
  and the smallest is `[[1, 1], [0, 1], [0, 0]]`.
- Two longest runs from different start cells, to check the start-cell tie rule.

Then compare against a brute-force DFS that enumerates every run on random 4 × 4 grids
with values 0-3, so that ties are common.
""",
]

DISCUSSION_ANSWERS["g-split-workload"] = [
    r"""
Let `feasible(T)` mean "the jobs can be cut into at most k groups, each totalling at most
T". If a split works for T, the **same split** works for any larger T, so the answers
look like `False ... False True ... True` as T grows. Binary search finds the first
`True` between `max(jobs)` and `sum(jobs)` in about log₂(10^14) ≈ 47 checks.

Each check is a greedy pass: put jobs into the current group until the next one would
exceed T, then start a new group. Greedy is exact here: filling a group as much as
possible never leaves later groups with more work.

What would break it:

- a constraint that larger T can violate, such as a **minimum** load per machine;
- a feasibility check that isn't exact (once jobs can be reordered, greedy is no longer
  correct);
- a non-monotone cost, such as a penalty for idle machines.
""",
    r"""
It becomes multiprocessor scheduling (minimise the makespan on identical machines),
which is **NP-hard**, so there's no known fast exact algorithm.

Heuristic to ship: **LPT (longest processing time first):** sort jobs longest first and
give each to the currently least-loaded machine (a min-heap of loads),
O(n log n + n log k). It's guaranteed within `4/3 - 1/(3k)` of the optimum, and usually
much closer in practice.

Improve on it if needed with local search (swap jobs between the busiest and the
least-busy machine), or solve small instances exactly with an integer-programming
solver.
""",
    r"""
Fix what has run, re-plan what hasn't:

- **Fixed:** finished jobs, and the job each machine is running now.
- **Re-plan:** the jobs not yet started, still in order and still contiguous per machine.
  Jobs at the edge of a machine's group can move to the neighbouring machine.
- **How:** each machine starts with its expected finish time for its current work; run
  the same binary search over the remaining jobs, where machine i's capacity for a
  candidate T is `T - committed_i`.
- **When:** each time a job finishes or a running job passes its estimate by some margin,
  using the updated durations.

Also learn from it: record actual durations and use their history (a high percentile,
not the mean) as the next night's estimates.
""",
    r"""
**Optimality on small inputs:** a brute force that tries every way to cut. With n jobs
there are n - 1 gaps, so enumerate all sets of at most k - 1 cut gaps (2^(n-1) sets for
n ≤ 12), compute each split's busiest group, and take the minimum. For `split_plan`,
check that the plan is valid (sizes add up, at most k groups, each total ≤ the answer)
and matches the brute force's earliest-fullest choice.

**Boundary stress:**

- `k = 1` (answer = sum) and `k ≥ n` (answer = largest job);
- all zeros (0) and no jobs;
- one huge job (10^9) among tiny ones;
- totals landing exactly on T (off-by-one in the search bounds or in "≤ T");
- the largest values: sums reach 10^14, fine for Python ints but an overflow for a Java
  `int`; use `long`.
""",
]

DISCUSSION_ANSWERS["g-meeting-rooms"] = [
    r"""
It depends what "now" means:

- **Rooms in use at time t:** each booking adds +1 at `start` and -1 at `end`. Keep these
  deltas in a Fenwick tree over (compressed) times; the answer is the prefix sum up to t,
  O(log n) per booking and per query.
- **Rooms needed at the busiest moment** (the batch answer): a segment tree over time
  with "add 1 to [start, end)" and "maximum over all times", both O(log n) with lazy
  propagation.

Times go up to 10^9, so compress them if bookings are known in advance; otherwise use a
segment tree that creates nodes only when needed (depth about 30). A sorted map of
time → delta (`TreeMap` in Java) is simpler, but finding the peak then means scanning it.
""",
    r"""
New rule: a meeting may only use a room with `capacity ≥ attendees`, and among free rooms
that fit, the natural choice is **best fit**: the smallest one, saving big rooms for big
meetings.

It can't stay optimal as a greedy. Rooms: small (5), large (10).

- M1 `[0, 5)`, 5 people: best fit takes the small room.
- M2 `[1, 10)`, 5 people: the small room is busy, so it takes the large one.
- M3 `[6, 8)`, 10 people: the large room is busy until 10, so M3 fails.

Swapping M1 and M2's rooms would have fit all three; deciding that needs lookahead. In
general it's an assignment problem (matching, or an integer program). In practice: best
fit, plus re-optimising the assignment of meetings that haven't started yet whenever a
booking fails.
""",
    r"""
Problems:

- **Cascades:** one delay pushes the next meeting in that room, and so on, so late in a
  busy day delays pile up.
- **Unfairness:** whoever asks for a popular time is delayed; long meetings hold rooms
  and push many short ones; delays also clash with attendees' other meetings.
- **Hidden cost:** the requester asked for 10:00 and silently gets 10:40.

Measure:

- the share of meetings delayed;
- average, p95 and maximum delay;
- delay by team or requester, to see who pays;
- the number of delays that create a conflict in someone's calendar.

Alternatives: offer the nearest free slot or another floor instead of silently delaying,
or cap meeting lengths during peak hours.
""",
    r"""
- **Half-open boundaries:** `[0, 10)` and `[10, 20)` need **1** room; identical meetings
  need 2.
- **Equal starts:** processed in input order in `busiest_room`, so swapping the order of
  two meetings with the same start can change which room each gets.
- **Smallest id:** with several free rooms, the smallest id is taken; with all busy, the
  room that frees first wins, with ties going to the smaller id.
- **Delays:** a delayed meeting keeps its duration and starts when the room frees.
- **The statement's example:** counts end 2-2 and the answer is room 0.
- **`free_windows`:** touching meetings `[1, 3)` and `[3, 5)` leave no zero-length window
  between them; meetings before 0 or past the horizon are clipped; no meetings gives
  `[[0, horizon]]`; `horizon = 0` gives `[]`.
""",
]

DISCUSSION_ANSWERS["g-random-pool"] = [
    r"""
`list.pop(i)` moves every element after `i` one place left: O(n).

**Swap with the last element:** copy the last server into the removed server's slot,
update that server's index in the dict, then pop the end. That's O(1).

It's safe because the list's order means nothing: `pick` draws a uniformly random
**index**, so any arrangement of the same servers gives every server the same chance.
The swap changes one server's position, which is exactly why the dict entry for the
moved server must be updated (forgetting that is the classic bug, and removing the last
element itself is the edge case to test).
""",
    r"""
A hash map is O(1) on average, but:

- **Collisions:** if many keys land in the same slots, operations degrade towards O(n).
  Attackers can try this deliberately with crafted keys (hash flooding); Python defends
  by randomising string hashes per process with a keyed hash (SipHash).
- **Resizing:** when the table grows, one insert copies every entry, O(n) for that call.
  It's O(1) amortized, but shows up as an occasional latency spike.

Here, server ids come from your own health checks, not from users, so flooding isn't a
realistic threat, and the pool changes size slowly. I wouldn't worry, beyond noting the
resize spike if strict per-request latency matters.
""",
    r"""
The Fenwick tree stores float partial sums, updated by adding `new_weight - old_weight`.
Each addition can round, so after many updates:

- partial sums drift from the true sums, so probabilities are slightly off;
- a removed server can leave a tiny non-zero leftover (`1e-17`), so it is still picked
  very rarely;
- a random target near the total can fail to land on any server and run past the end of
  the array.

Fixes:

- **Use integers:** scale weights to fixed-point (for example thousandths:
  1.75 → 1750). Exact, and the cleanest.
- Or **rebuild** the tree from the true weights every so often, and clamp the search
  result to a valid index.
""",
    r"""
**Consistency:** keep one source of truth for pool membership: a registry such as etcd,
Consul or ZooKeeper, or the health checker itself. Every load balancer process watches it
and applies changes. Views will differ for a moment; that's acceptable if a request sent
to a just-removed server is retried elsewhere (part 3's `exclude`).

**Balance:** independent random picks still balance: each server's total load is the sum
of many independent choices, so it concentrates around the expected share. Short-term
imbalance remains: with n requests over n servers, the busiest gets about
`log n / log log n` requests. **"Power of two choices"** (pick two at random and use the
less loaded) drops that to about `log log n`, if processes can see load.
""",
    r"""
- **Inject the randomness:** pass a `random.Random(seed)` into the pool. With a fixed seed
  the test is deterministic: it gives the same result on every run, so it can't flake.
- **Test the mapping with a fake:** an RNG object returning chosen numbers, such as a
  value just below a weight boundary, checks that the right server is returned without
  any statistics.
- **Test the distribution with a fixed seed:** pick 100,000 times and compare counts with
  the expected shares. Use a generous bound (say 5 standard deviations of the binomial,
  or a chi-squared test at p < 10^-6). A real bug still fails it, and the fixed seed
  means it either always passes or always fails.
- **Independence:** count consecutive pairs; a round-robin "random" fails this
  immediately.
""",
]

DISCUSSION_ANSWERS["g-message-gate"] = [
    r"""
`should_print` is check-then-act. Two threads can both see "not printed in the last
10 seconds" and both return `True`, printing the line twice. Worse, the cleanup structure
(a queue of expiry times) and the dict can be changed by two threads at once and end up
inconsistent.

**Smallest lock that fixes it:** one `threading.Lock` around the whole body of
`should_print`. It's O(1) amortized and short, so contention is low. Finer options:

- lock striping by message (`locks[hash(message) % N]`) for the check-and-update;
- the shared expiry queue then needs its own lock.

That's more complex for little gain; start with one lock and measure.
""",
    r"""
First, the solution raises `ValueError` when a timestamp goes backwards; that check has to
go. Then two things break:

- **Cleanup:** it drops entries older than `t - window`, but a late call stamped up to 2 s
  earlier may still need one of them. Keep entries for `window + 2` seconds.
- **The decision:** a late call may arrive after a print stamped **later** than itself, so
  "the last print" can be in its future.

Options:

- **A reorder buffer:** hold calls for 2 seconds and process them in timestamp order.
  Exact, at the cost of 2 s of extra log latency.
- **Keep a short sorted list of recent print times per message** and check for a print
  within `window` of the late timestamp on **either** side. No delay, a bit more memory,
  and the rule must be restated for late arrivals.
""",
    r"""
- **Fixed windows** (one counter per message per `t // window` bucket): the least memory,
  O(1) per message. But a burst at the end of one bucket and another at the start of the
  next lets up to **2 × burst** copies through within one window length.
- **Sliding log** (what this solution does: the print times of the last window, at most
  `burst` per message): exact, and with a small burst that's a few integers per message.
- **Sliding-window counter:** estimate the count as the current bucket plus a weighted
  share of the previous one. Small memory, close but approximate; common in
  high-volume rate limiters.

With a small `burst`, the sliding log is cheap, so I'd ship it.
""",
    r"""
- **A shared store:** each process asks Redis `SET msg:<hash> 1 NX EX 10`: set the key
  only if it doesn't exist, with a 10-second expiry. A success means "print it". It's
  atomic, and keys expire by themselves, so memory stays bounded. For bursts, use a
  counter or a sorted set of print times per message. Cost: one round trip per message.
- **Route by message:** hash each message to one owner process (consistent hashing), so
  all decisions about a message happen in one place, in memory.
- **Accept local dedup:** each process deduplicates on its own, so a message can print up
  to 50 times per window. Often good enough, and the cheapest.

Also decide whose clock defines the 10 seconds: the shared store's expiry, not each
machine's own clock.
""",
]

DISCUSSION_ANSWERS["g-nesting-boxes"] = [
    r"""
After sorting by width, the LIS on depths picks boxes with increasing depth. Boxes with
the **same width** must never both be picked, because width must be strictly smaller.

- **Depth descending within a width:** the depths of same-width boxes go down (or stay
  equal), so a strictly increasing subsequence can contain at most one of them.
- **Depth ascending:** `[2, 3]` then `[2, 5]` gives depths 3, 5, which is increasing, so
  the LIS takes both even though their widths are equal. Wrong.

The strictness in depth comes from the LIS itself: use `bisect_left`, so an equal depth
replaces a tail instead of extending the chain.
""",
    r"""
Normalise each crate to `(short side, long side)`. Claim: if crate a fits in crate b in
**some** orientation, it also fits with both sorted.

Say a fits as `a1 < b1` and `a2 < b2`. Then:

- `min(a) ≤ a1 < b1` and `min(a) ≤ a2 < b2`, so `min(a) < min(b)`;
- `a1 < b1 ≤ max(b)` and `a2 < b2 ≤ max(b)`, so `max(a) < max(b)`.

So the sorted orientations fit whenever any orientation does, and a crate never fits only
in its unsorted orientation. After normalising, it's the part 2 problem.
""",
    r"""
During the binary-search LIS, also store:

- `tail_idx[L]`: the index of the box ending the best chain of length L + 1 so far;
- `parent[i]`: when box i lands at position `pos`, the box before it in its chain,
  `tail_idx[pos - 1]` (none if `pos == 0`).

At the end, start from `tail_idx[length - 1]` and follow `parent` links back, then
reverse. That's O(n) extra memory and doesn't change the O(n log n) time.

Return the boxes in their original orientation if rotation was used, so record which way
each crate was turned.
""",
    r"""
No. Sorting by one dimension and running LIS on a second ignores the third: a chain needs
all three dimensions strictly increasing, a 3-D dominance order.

What works:

- **Sort by one dimension, then O(n²) DP** over pairs (longest path in a DAG): fine for a
  few thousand boxes.
- **O(n log² n)** with divide and conquer over the sorted order (the CDQ technique) plus a
  Fenwick tree for prefix maxima on the third dimension: needed for 100,000 boxes.
- **Rotation** still works by sorting each box's three sides, by the same argument as
  for 2-D.
""",
]

DISCUSSION_ANSWERS["g-two-budget-jobs"] = [
    r"""
Drop the **jobs** dimension: keep one table `dp[c][m]`, the best result using the jobs
processed so far, and update it in place for each job.

The loops must run **backwards** (c from `cpu` down to the job's CPU, m from `mem` down to
its memory). Then `dp[c - job_cpu][m - job_mem]`, read while updating `dp[c][m]`, still
holds the value from **before** this job, so each job is used at most once. Going
forwards, that cell may already include the current job, which would let it run twice.

Memory drops from O(n × cpu × mem) to O(cpu × mem); time stays O(n × cpu × mem).
""",
    r"""
A table of 10^9 × 10^9 is impossible, but 30 jobs means only 2^30 ≈ 10^9 subsets: still
too many to try one by one, but **meet in the middle** works:

1. Split the jobs into two halves of 15. Each half has 2^15 = 32,768 subsets; list them
   all with their CPU, memory and value.
2. For each subset A of the first half, find the best-valued subset B of the second half
   with `B.cpu ≤ cpu - A.cpu` and `B.mem ≤ mem - A.mem`: a 2-D "best value under two
   limits" query.
3. Answer those queries offline: sort B subsets by CPU and A subsets by remaining CPU, sweep,
   and insert B subsets into a Fenwick tree over (compressed) memory that keeps prefix
   maxima of value.

That's about O(2^15 × log 2^15) instead of 2^30. An integer-programming solver, or a
branch-and-bound search with good pruning, also handles 30 items easily.
""",
    r"""
Run the loops **forwards** (c from the job's CPU up to `cpu`, m from its memory up to
`mem`). Then `dp[c - job_cpu][m - job_mem]` may already include this job, so it can be
added again: unlimited copies of each job. That's the only change.

```python
for jc, jm, value in jobs:  # job cpu, job mem
    for c in range(jc, cpu + 1):
        for m in range(jm, mem + 1):
            with_job = dp[c - jc][m - jm] + value
            dp[c][m] = max(dp[c][m], with_job)
```

The 0/1 version is the same code with both ranges reversed:
`range(cpu, jc - 1, -1)` and `range(mem, jm - 1, -1)`.
""",
    r"""
No. Take `cpu = mem = 10` and three jobs written as `(cpu, mem, value)`:

- A = `(6, 6, 7)`: value per resource 7 / 12 ≈ 0.58;
- B = `(5, 5, 5)` and C = `(5, 5, 5)`: 5 / 10 = 0.5 each.

Greedy takes A first (best ratio). Then neither B nor C fits (6 + 5 > 10), so it ends with
**7**. The optimum is B + C = **10**.

Greedy by ratio is only guaranteed optimal for the **fractional** single-resource version,
where you may run part of a job. With whole jobs it can be arbitrarily bad, so use it at
most as a quick lower bound to prune a search.
""",
]

DISCUSSION_ANSWERS["g-brace-expansion"] = [
    r"""
Building the names costs O(N × L), where N is the number of names produced and L their
length, plus sorting and removing duplicates (this solution returns sorted, distinct
names): O(N log N) string comparisons.

No algorithm can do better in the worst case, because the **output itself** has that size:
with g groups of two alternatives there are 2^g names, and every character of every name
must be written. Part 1 allows 16 groups, so 65,536 names; a pattern of length p can describe about
2^(p/5) names (`{a,b}` is 5 characters), exponential in the input.
""",
    r"""
**expand:** hardly. A repeated sub-pattern such as `{a,b}` appearing many times could reuse
its parsed list of alternatives, but the cost is in building the product, which is the
size of the output. Memoizing can't shrink the output.

**count_expansions:** it doesn't need it. Counting multiplies counts for concatenations
and adds them for alternatives, so one left-to-right pass with a stack is already linear
in the pattern's length. Memoizing would only help a **naive** recursive parser that
rescans the same text (for example to find matching braces again and again, which is
quadratic). Precompute the matching braces, or use one pass, and the problem disappears.

The difference: expand is bound by the output, count by the input.
""",
    r"""
`itertools.product` over sorted groups is **not** enough: it orders by the tuple of
choices, not by the resulting string. With `{a,ab}{b,c}` it gives `ab, ac, abb, abc`,
but sorted order is `ab, abb, abc, ac`.

A **best-first search** with a heap works:

- the heap holds `(text so far, next group index)`, starting with `("", 0)`;
- pop the smallest; if all groups are used, yield it (skip it if it equals the last one
  yielded, which removes duplicates); otherwise push one entry per alternative of the
  next group.

It's correct because appending never makes a string smaller: once a complete name is the
smallest entry in the heap, nothing still in the heap can lead to a smaller name. Memory
is the heap's frontier, not the whole output. For nested patterns, parse first, then run
the same search over the parse tree's positions.
""",
    r"""
Different choices can produce the **same** string: `{a,ab}{b,c}` gives `ab` once, but
`{a,ab}{c,bc}` gives `abc` twice. Counting distinct names means knowing which choices
collide, which is close to listing them. In general it's hard: counting the distinct
strings of a given length accepted by a nondeterministic automaton is a #P-complete
problem.

It can still be fast when collisions are impossible or easy to rule out:

- each group's alternatives are distinct and all the **same length** (or every group is
  followed by a separator that no alternative contains). Then different choices always
  give different strings, so the distinct count is the product of distinct alternatives
  per group;
- the names share structure: build a minimal acyclic automaton (a DAWG) and count its
  paths, which works when the automaton stays small.
""",
]

DISCUSSION_ANSWERS["g-friend-groups"] = [
    r"""
Union-find can't split groups, and the offline tricks need all events in advance.

- **Recompute on demand:** if group counts are needed rarely (for a dashboard), rebuild
  with union-find from the current friendships each time: O(n + m) per query.
- **Local repair on unfriend:** remove the edge, then search from **both** ends at the same
  time, alternating one step each. If they meet, the group survived; if one search runs
  out first, it found the smaller piece, so relabel only that piece. Cheap when cuts split
  off small groups, which is typical in social graphs.
- **Fully dynamic connectivity** (Holm, de Lichtenberg and Thorup): O(log² n) amortized per
  update, but long and hard to get right. Link-cut trees alone handle only forests, not
  graphs with cycles.
- **Micro-batches:** buffer a few seconds of events and process each batch offline.

I'd ship local repair with a periodic full rebuild, since it is simple and fast on real
social graphs.
""",
    r"""
It keeps a union-find over the n people (parent and size arrays, O(n)) plus the number of
groups. Each log is one union; when the group count reaches 1, return that timestamp and
**stop reading**. Memory is O(n) however long the stream is.

That assumes the stream arrives in timestamp order. If logs can arrive late, you can't
stop at the first moment everyone is connected, because a late log with an earlier
timestamp might connect everyone earlier. You then need a bound on lateness: wait that
long past the candidate time before declaring the answer.
""",
    r"""
First check whether it really doesn't fit: a billion 4-byte parents is 4 GB, plus sizes,
which fits in a large server's memory. Streaming all friendships through one union-find
may be the simplest solution.

If it must be distributed:

- **Shard by person:** each machine runs union-find over the friendships inside its range,
  producing local groups.
- **Merge:** friendships crossing shards become edges between local group representatives,
  a much smaller graph. Merge those on one machine or repeat the process.
- **Or label propagation** in a graph engine (Pregel, Spark GraphX's connected
  components): each person repeatedly adopts the smallest label among their friends.
  Simple, but it takes as many rounds as the graph's diameter.
""",
    r"""
Process the logs sorted by time with **union by size and no path compression**, and when
root `ra` is attached under root `rb` at time t, store `time[ra] = t` on that edge.

- Trees stay O(log n) tall thanks to union by size.
- Edge times increase going up a tree: an edge added later sits higher.
- `a` and `b` are connected by time t exactly when every edge on the tree path between
  them has a time ≤ t. Walk up from both to where their paths meet, checking the maximum
  edge time: O(log n) per query, in any order, with no sorting of the queries.

Path compression must stay off, because it rewires nodes and loses the recorded times.
This is a simple persistent union-find.
""",
]

DISCUSSION_ANSWERS["g-course-plan"] = [
    r"""
**Greedy fails.** With k = 2 and prerequisites `0→5, 1→5, 2→3, 2→4, 2→5`, courses 0, 1
and 2 all have a longest remaining chain of 2. Breaking the tie by course number takes
{0, 1}, then {2} alone, then {3, 4}, then {5}: **4 terms**. Taking {0, 2} first unlocks 3
and 4, giving {0, 2}, {1, 3}, {4, 5}: **3 terms**. Chain length ignores how many courses a
course unlocks. In general this scheduling problem is NP-hard.

**For n ≤ 15, a DP over subsets:** `dp[mask]` is the fewest terms to finish the courses in
`mask`. From a mask, the available courses are those not taken whose prerequisites are
all in `mask`. If at most k are available, take them all; otherwise try every k-sized
subset of them. A BFS from the empty mask to the full mask gives the answer. Enumerating
subsets of subsets bounds the work by about 3^n, about 14 million for n = 15.
""",
    r"""
Adding `u → v` creates a cycle exactly when `v` can already reach `u`.

- **Simple:** a DFS from `v` looking for `u`. It only explores what `v` reaches and stops
  as soon as it finds `u`, which is usually far less than a full Kahn pass.
- **Better at scale:** keep a topological order `ord` up to date. If `ord[u] < ord[v]`, the
  new edge agrees with the order: accept it in O(1). Otherwise search only the courses
  whose positions lie between `ord[v]` and `ord[u]`, and either find the cycle or reorder
  that region (the Pearce-Kelly algorithm).

For a training catalogue of a few thousand courses, the DFS is plenty.
""",
    r"""
Replace Kahn's FIFO queue with a **min-heap** of available courses: always take the
smallest-numbered course whose prerequisites are done. Each step picks the smallest
possible next course, so the resulting order is the lexicographically smallest valid
one. Cost: O((n + m) log n).
""",
    r"""
**DFS with three colours** reports it more easily. A course is white (unvisited), gray (on
the current DFS path) or black (done). Meeting a **gray** course means you've found a
cycle, and it's exactly the part of the current path from that course to here, already
on your stack. Write the DFS with an explicit stack in Python, since chains can be long.

**Kahn's algorithm** only tells you a cycle exists: some courses never reach in-degree 0.
To name it, take any remaining course and keep stepping to a remaining prerequisite;
every remaining course has one, so you must eventually revisit a course, and the steps
between the two visits are a cycle. That's an extra O(n) pass.
""",
]

DISCUSSION_ANSWERS["g-healthy-stretch"] = [
    r"""
The window now tracks a **count per value** inside it and `max_freq`, the largest count.
A window is valid when `length - max_freq ≤ k`: change everything except the most common
value.

- Extend the right end, update that value's count and `max_freq`.
- If the window became invalid, move the left end one step (decrementing that count).

The trick: `max_freq` is never decreased when the left end moves. A stale, too-large
`max_freq` can only keep the window at its current size, never report a longer one than
exists, and the answer only grows when a real higher frequency appears. So it's O(n),
with a dict of counts for arbitrary values.
""",
    r"""
The tracker already keeps the window's start (as a minute number) and the positions of
the excused failures in it (at most k + 1, O(k)). Add two integers: the start and end
minute of the best stretch. Whenever the current window becomes the longest so far, set
`best = (window_start, now)`. Memory stays O(k).

If the stream can restart or be split across processes, report minutes as absolute
timestamps rather than counters.
""",
    r"""
Two things expire now:

- **Failures and the window start:** the window can't start before `now - 1439`, so the
  oldest excused failures fall out of it as time passes.
- **The best stretch itself:** yesterday's record no longer counts, and a stretch
  partly older than 24 hours only counts for its recent part.

Simplest correct approach: keep the last 1,440 checks (one day of minutes, memory bounded
by the time window, not the history) and recompute the best stretch inside them with the
usual sliding window on each new minute, 1,440 steps. That's cheap at one check per
minute. A faster version keeps candidate windows in a monotonic deque, but at this size it
isn't worth the complexity.
""",
    r"""
Each machine returns an O(k) **summary** of its slice:

- its length and its number of failures;
- the offsets of its first k + 1 failures and its last k + 1 failures (all of them if
  there are fewer);
- the best stretch lying entirely inside it.

A stretch crossing a boundary is the end of one slice, any whole slices in between, and
the start of the next. The summaries hold exactly the failures such a stretch can
contain. A whole slice can sit inside a stretch only if it has at most k failures, in
which case its summary lists all of them.

Combining two neighbouring summaries gives the summary of the joined slice, and the
operation is associative, so you can reduce in a tree (pairs, then pairs of pairs): log₂
50 ≈ 6 rounds.
""",
]

DISCUSSION_ANSWERS["g-warehouse-robot"] = [
    r"""
One run moves the robot by some offset and turns it by some angle. Over four runs:

- **Still facing north after a run:** the same offset is added each time, so after 4 runs
  it is 4 × offset away. Unless that offset is zero, it drifts away forever.
- **Facing another direction:** each run's offset is the first one rotated by 90°, 180° or
  270°, and over four runs the rotations cancel, so it's back at the start (after 2 runs
  when it turns 180°).

So the robot stays within a bounded area **exactly when it's back at its start after 4
runs**, which is the whole LeetCode 1041 answer: simulate 4 runs (or 1 run and check
"at the start, or not facing north").
""",
    r"""
**State:** both robots' cells and directions, the position in the program, and whose turn
it is: `(cell1, dir1, cell2, dir2, command index, turn)`. A robot whose next cell is the
other robot's cell treats it like a shelf.

**Cycle size:** with C floor cells, the robot pair alone has up to (4C)² states, times the
program length and the 2 turns. For a 100 × 100 floor that's (40,000)², 1.6 billion,
before multiplying by the program, so the cycle can be enormous.

You can't store every state seen. Use Floyd's or Brent's cycle detection, which needs
O(1) memory, on the states at the start of each run, and stop early if the robots are
both back in a state seen at a checkpoint.
""",
    r"""
At this size the idea needs care. There are 10^8 cells × 4 directions = 4 × 10^8 states,
and computing one run's result costs up to 10^6 steps, so a **full** table (one run end
for every state) is out of reach, and so are binary-lifting tables of 4 × 10^8 × 60
entries.

What works:

- **Only the states actually reached:** run-start states follow one path in the
  functional graph (state → state after one run), which must eventually cycle. Record
  each run-start state with its run number in a dict; at the first repeat you know the
  cycle start and length, and `times` reduces with modular arithmetic.
- **Make one run cheaper:** collapse consecutive `F`s, and jump along a row or column to
  the next shelf with a per-row and per-column sorted list of shelf positions (`bisect`).
- **Binary lifting** pays off when you have many start states or many different `times`
  queries on a graph small enough to tabulate, as with part 2's sizes.
""",
    r"""
The **single-step function** first: `(grid, cell, direction, command) → (cell,
direction)`. It holds all the rules, and every other function is built on it.

- `F` into a shelf, and off each of the four edges: stays put, keeps direction;
- `L` and `R` from each of the four directions (north + `L` = west);
- a 1 × 1 grid (every `F` is blocked) and the statement's `["R#"]`;
- the robot in a corner facing outwards.

Then `patrol` with `times = 0`, 1, 4, 5 and 10^18 against a naive loop for small values of
`times` (up to about 50) on random small grids, and `cells_visited` against a naive
simulation that collects cells in a set.
""",
]

DISCUSSION_ANSWERS["g-lr-swaps"] = [
    r"""
A move swaps a piece with an **empty** slot, never with another piece, so the order of
the pieces (the string with the `X`s removed) never changes. That forces the matching:
the k-th piece of `start` must become the k-th piece of `end`. Once the matching is fixed,
every condition is about one matched pair (same letter, `L` not moving right, `R` not
moving left), so one left-to-right pass checks them all.

The conditions are also enough: move the left-moving pieces in left-to-right order and the
right-moving ones in right-to-left order. Each then finds empty slots all the way to its
target, because the pieces it would bump into either moved already or move away from it.
""",
    r"""
Each move shifts exactly one piece by one slot. Pieces can't pass each other, so piece k
always ends at the k-th piece position of `end`. An `L` can only move left and an `R`
only right, so a piece can't wander: it takes exactly `|i - j|` moves. Every successful
sequence therefore has `sum(|i - j|)` moves, whatever the order of the moves.
""",
    r"""
`B` still can't pass other pieces, so the order check stays: same sequence of letters
after removing `X`s, matched k-th to k-th. Only the direction check changes: for a `B`
there is none. The proof that the conditions are enough still works (move left-going
pieces left to right, right-going ones right to left).

What breaks is part 3's claim. A `B` can step back and forth, so sequences of moves can
now have different lengths. `sum(|i - j|)` is still the **fewest** moves, because each
piece can go straight to its target.
""",
]

DISCUSSION_ANSWERS["g-oncall-timeline"] = [
    r"""
Build a lookup `person[name] = (employee_id, team)` once, and emit those tuples in each
segment instead of bare names. With:

- n = number of rotations,
- P = number of people,
- S = number of segments, and k_i = people in segment i:

time is O(n log n + Σ k_i log k_i): sorting the change times, plus sorting each segment's
list. Space is O(P) for the lookup plus O(Σ k_i) for the output. The extra fields change
nothing asymptotically; they only make each output entry bigger. If Σ k_i is large, keep
the active people in a sorted structure so each segment is copied, not re-sorted.
""",
    r"""
Split the timeline into time ranges, one reducer per range. Each shard sends every
rotation to each range it overlaps, clipped to that range. Each reducer runs the same
sweep on its clipped rotations and gets correct segments inside its range: clipping keeps
everyone who was already on call at the range's start.

Then stitch: walk the ranges in order and join the last segment of one range with the
first of the next when they touch and have the same people. Only the change events (or
clipped rotations) move between machines, not the whole data set.
""",
    r"""
Count touching meetings as overlapping by treating each meeting as the closed range
`[start, end]`. At the same time, process **starts before ends** instead of summing the
changes, and take the peak after each start. `[[1, 3], [3, 5]]` then peaks at 2, at the
single moment 3.

The ranges change shape too: a count can hold at a single instant, so a result such as
`[3, 3]` (a point) becomes possible. With integer minutes, a simpler model is "a meeting
occupies minutes start..end inclusive": put the `-1` at `end + 1`.
""",
]

DISCUSSION_ANSWERS["g-rental-fleet"] = [
    r"""
Maximizing the number of orders served with k cars has a known greedy: process orders by
**return time**. Give each order the car whose last return is the **latest one at or
before** its pickup (the best fit); if no car is back, reject it. Choosing by earliest
return keeps the most room for later orders. Best fit keeps the cars that come back early
for the orders that need them.

```python
from bisect import bisect_right, insort

def most_served(orders, k):
    free = [float("-inf")] * k   # car back times
    served = 0
    for _, p, r in sorted(orders,
                          key=lambda o: o[2]):
        i = bisect_right(free, p) - 1
        if i >= 0:
            free.pop(i)
            insort(free, r)
            served += 1
    return served
```

That's O(n · k) with a plain list; a balanced tree makes it O(n log k).
""",
    r"""
A new car is added only when the lot is empty: every existing car is out on a rental that
covers this pickup time. At that moment, those rentals plus this order overlap, so the
fleet size is the overlap at some moment. Every assignment needs at least the peak
overlap. So the greedy never uses more cars than the peak, and nobody can use fewer.
Which free car it takes doesn't change how many cars there are, only which car serves
which order.
""",
    r"""
Orders now arrive out of pickup order, so you can't run the sweep. The useful fact: rentals
are intervals, so k cars are enough **exactly when** no moment has more than k rentals
overlapping. Keep a structure over time that supports "add 1 on `[pickup, return)`" and
"max over a range" (a segment tree over compressed times). Accept a booking when adding it
keeps the maximum at most k.

What to promise: "a car will be available", not "car #3". Assign the actual cars later
(at pickup time, or by re-running the sweep each day), since an early fixed choice can
paint you into a corner that a re-plan would avoid.
""",
]

DISCUSSION_ANSWERS["g-job-profit"] = [
    r"""
After sorting by end time, the gigs that end by the time gig k starts form a **prefix** of
the sorted list, found with one binary search. `best[prefix]` is then a single lookup.

Sorting by start time works too, but from the other side: process gigs right to left,
with `best[i]` = most profit from gigs i onwards. Then `best[i] = max(best[i + 1],
profit[i] + best[first gig starting at or after end[i]])`. Sorting by start and
recursing forwards on prefixes doesn't work: the earlier gigs compatible with gig k aren't
a prefix in start order.
""",
    r"""
Compatibility becomes `end + 1 <= start`, i.e. `end < start` for integers. Only the
binary search changes:

```python
fits = bisect_left(ends, start, 0, k - 1)
```

`bisect_left` counts the ends strictly below `start`. Everything else stays.
""",
    r"""
Yes, if gigs really arrive in order of end time. The DP is filled in end order anyway:
append the new end to `ends`, `fits = bisect_right(ends, start)` over the earlier ends, and
`best.append(max(best[-1], best[fits] + profit))`. Each arrival is O(log n), and `best[-1]`
is the answer so far.

If arrivals come in any order, a new gig can raise `best` for every later end, and gigs
that start after it can now chain on it. There's no cheap local update: recompute `best`
from the new gig's end onwards (O(n) per arrival), or collect arrivals and recompute in
batches.
""",
]

DISCUSSION_ANSWERS["g-unique-ranges"] = [
    r"""
If `values[l..r+1]` has no repeat, neither does `values[l..r]`. So the smallest valid
`l` for `r + 1` is at least the smallest valid `l` for `r`: `start` never decreases. In
the code, that's the `max` in `lowest = max(lowest, last[value] + 1)`.

Part 2 relies on it twice:

- `bisect_left(start, left, left, right + 1)` needs `start` sorted;
- the split into "runs cut off by `left`" (a prefix of the range) and "runs fully inside"
  (the rest) only works because the first group is contiguous.
""",
    r"""
Track the **second** previous occurrence instead of the first. With `last2` holding the
last two positions of each value, set `lowest2 = max(lowest2, second_previous + 1)` when a
value appears for the third time. `start2[r]` is the smallest `l` such that no value
appears three times in `values[l..r]`. The query is still `start2[right] <= left`, O(1).

In general, "no value more than t times" uses the t-th previous occurrence, kept with a
small deque per value.
""",
    r"""
`start` itself is 10^9 integers (several GB), and the `last` dict needs one entry per
distinct value. Two observations help:

- `start` is non-decreasing, so store only the positions where it changes (a step
  function). A query becomes a binary search over those breakpoints, and there are often far
  fewer of them than values.
- Computing `start` needs, for each position, the previous equal value. Get it without a
  huge dict by sorting `(value, index)` pairs externally on disk, then take a running max.

Keep the compressed breakpoints in memory (or memory-mapped) and answer queries from them.
""",
]

DISCUSSION_ANSWERS["g-template-expand"] = [
    r"""
Add an escape: `%%` means a literal `%`. Match it in the same left-to-right scan, so the
regex decides what each `%` is:

```python
REF = re.compile(r"%%|%([A-Za-z0-9_]+)%")

def expand(template, values):
    def lookup(m):
        if m.group(1) is None:
            return "%"          # it was %%
        return values[m.group(1)]
    return REF.sub(lookup, template)

expand("100%%%USER%", {"USER": "ada"})
# '100%ada'
```

Without an escape, `100%USER%` is ambiguous by design, and no rule can recover the intent.
""",
    r"""
`define` does two walks:

- the cycle check, through everything the new value can reach;
- invalidation, through every name that (transitively) uses the redefined name and is
  cached.

If thousands of names use it, the cost is proportional to those thousands, and the next
`render` of each one recomputes its value. It's paid once per `define`, which is rare by
the problem's own assumptions.

If `define` were frequent, store versions instead: each name keeps a version number, and
each cache entry remembers the versions of what it used. `render` checks them lazily, so
the cost moves to the names that are actually read.
""",
    r"""
**Length only:** memoize lengths instead of strings. A name's length is its literal text
plus the lengths of its references:

```python
def length(name, values, memo):
    if name not in memo:
        text = values[name]
        refs = REF.findall(text)
        plain = len(REF.sub("", text))
        memo[name] = plain + sum(
            length(r, values, memo) for r in refs)
    return memo[name]
```

(recursive for brevity; use part 2's stack for deep chains). Python ints don't overflow, so
2^1000 characters is fine to report.

**Streaming:** a generator that walks the template with an explicit stack and yields
literal pieces as it meets them, instead of building strings. Memory is O(depth), not
O(output).
""",
]

DISCUSSION_ANSWERS["g-url-router"] = [
    r"""
At each segment the search can try a literal branch and then a placeholder branch. If both
exist at every level and the match fails only at the end, it can try up to 2^d branches for
d segments: for example, routes `/a/a/a/.../x` plus `/{p}/{q}/.../y` and a path of `a`s
ending in `z`.

To bound it, memoize failures: remember `(node, i)` pairs that can't match the rest of the
path. There are at most `nodes × segments` such pairs, so the search becomes polynomial.
In practice routers also bound it by limiting depth, or by rejecting ambiguous routes when
they're added.
""",
    r"""
Left-to-right precedence is simple to explain and fast, but it can surprise people:
`/a/{x}` wins over `/{y}/b` for `/a/b`, even though `/{y}/b` also has one literal.

Other reasonable rules:

- **most literal segments wins**, with a tie-break;
- **registration order**;
- **reject ambiguity at registration**: refuse to add a route that could match the same
  path as an existing one with equal priority.

For a shipped API, I'd pick a deterministic rule, document it, and warn (or fail) on
overlapping registrations. A silent precedence rule is where routing bugs hide.
""",
    r"""
Store handlers per method on the route's node: `node.handlers = {"GET": h, "POST": h2}`.
Lookup takes `(method, path)`:

1. Find the best route that matches the path **and** has the method. That's a search with
   an extra condition at the end, so backtracking may skip a route without the method.
2. If none, but some route matches the path at all, return **405 Method Not Allowed**, with
   an `Allow` header listing the methods of the best path-only match.
3. Otherwise return 404.

Separating "path matched" from "method matched" is what makes 405 possible.
""",
]

DISCUSSION_ANSWERS["g-expr-flips"] = [
    r"""
In a tree, a leaf sits in exactly **one** child subtree of each of its ancestors. Flipping it
changes at most one input of every ancestor, and the other input is fixed at its original
value. So the question at each ancestor is simply "with the other input fixed, does a change
in this input change the output?". That's the per-operator rule, and the effect at the root
is the AND of those answers along the path.
""",
    r"""
With shared inputs (a DAG), one flip can reach a gate through **both** inputs. `XOR(x, x)`
is always False: flipping `x` changes both inputs and the output stays the same. The
per-path rule would say "XOR always passes", which is wrong. The paths reconverge, and their
effects can cancel.

Correct options: re-evaluate the cone above each input (O(n) per input, O(n²) total in the
worst case), or symbolic methods (binary decision diagrams), which is what circuit tools use
for this kind of analysis.
""",
    r"""
Keep every node's value and a parent pointer. When an input changes, recompute its parent,
then the parent's parent, and so on. Stop as soon as a node's value doesn't change: nothing
above it can change either. In the worst case that's O(depth) per change, and often much
less.

If part 2's question must stay answerable, store the **local** flag on each edge ("does a
change in this child pass through its parent?"). It depends only on the sibling's value, so
after an update only the edges next to the changed path need refreshing, in the same walk.
A leaf's answer is then the AND of the flags on its path, O(depth) on demand.
""",
]

DISCUSSION_ANSWERS["g-active-users"] = [
    r"""
With unfriending, a user's count can drop, and the leader may stop being the leader. The
single `best` variable can no longer recover: who is next?

Keep buckets instead: `count → users with that count`, plus the current maximum. A change of
±1 moves a user to the neighbouring bucket in O(1). When the top bucket empties, the maximum
drops by exactly one (counts change by one). That's the "All O(1)" structure
(LeetCode 432).

The tie rule needs care: "reached the count first" becomes ambiguous when counts go down
and up again. Simpler: break ties by name, and keep each bucket ordered (a heap with lazy
deletion), for O(log n) per change.
""",
    r"""
Counts only increase, so a user can enter the top list only by their own count going up.
Maintain the current top 10 as a small sorted list:

- On `register`, for each of the two users: if they're in the list, re-sort it; else if they
  now beat the last entry, replace it and re-sort.
- `top(k)` for k ≤ 10 is a slice.

Both are O(10). (If counts could go down, someone outside the list could overtake a falling
member, and the list would need a fallback such as the buckets above.)
""",
    r"""
Three passes of a map-reduce style job:

1. **Normalize and dedupe:** emit `(min(a, b), max(a, b))`, drop self-pairs, and
   deduplicate by shuffling on the pair.
2. **Count partners:** for each pair emit `(a, 1)` and `(b, 1)`; shuffle by user and sum.
   Pairs are already unique, so the sum is the number of distinct partners.
3. **Top 100:** each partition computes its local top 100. Every user lives in exactly one
   partition, so the global top 100 is inside the union of the local lists: merge them on
   one machine.

If exact counts are too expensive, a per-user HyperLogLog sketch estimates distinct
partners in small fixed memory.
""",
]

DISCUSSION_ANSWERS["g-folder-sizes"] = [
    r"""
GNU `du` counts a hard-linked file **once** per run by default: it remembers the inodes it
has seen (the `-l` / `--count-links` option counts every link). That's part 2's `seen` set,
keyed by inode instead of name.

Directories can't be hard-linked (apart from the `.` and `..` entries the file system
manages itself). Linked directories could form cycles, so every tree walk (`du`, `find`,
backups) would need cycle detection. `..` would also become ambiguous, since a directory
would have several parents.
""",
    r"""
Each update walks every ancestor: with a million levels that's a million steps per update.

Trade O(1) queries for O(log n) both ways with an **Euler tour** and a **Fenwick tree**:

- Number entries in DFS order; each entry's subtree is a contiguous range `[tin, tout]`.
- Store each file's size at its position in a Fenwick tree.
- `query(x)` is the range sum over `[tin[x], tout[x]]`; `set_file_size` is one point update.

Both are O(log n), whatever the depth. Adding files needs spare positions (or rebuilding
the numbering).
""",
    r"""
`move(entry, new_folder)` in part 3's structure:

1. Validate: `new_folder` is a folder, and `entry` is not `new_folder` or one of its
   ancestors (walk up from `new_folder`; moving a folder into its own subtree creates a
   cycle).
2. `_add_up(old_parent, -size[entry])`.
3. Set `parent[entry] = new_folder`.
4. `_add_up(new_folder, size[entry])`.

O(depth). With the Euler-tour version, moves break the contiguous ranges. That needs
heavier structures (Euler-tour trees or link-cut trees), a sign that the simpler parent-walk
is the right default.
""",
]

DISCUSSION_ANSWERS["g-bottleneck-path"] = [
    r"""
**Binary search plus BFS:** sort the distinct heights; for a candidate `t`, BFS using only
cells ≤ `t`; find the smallest `t` that connects start and end. That's O(R·C · log V) for V
distinct heights. Each check is a simple, cache-friendly BFS with no heap.

**Heap (Dijkstra):** O(R·C · log(R·C)), and it stops as soon as the end is popped, often
much earlier.

A third option is **union-find**: add cells in increasing height, joining each with its
already-added neighbours, until start and end are connected. The height of the last cell
added is the answer.

All three are fine in an interview; the heap version is usually the shortest to write
correctly.
""",
    r"""
Remember where each cell's best value came from, and walk back from the end:

```python
parent = {start: None}
# when best[(nr, nc)] improves:
#     parent[(nr, nc)] = (r, c)

def path_to(end):
    out, cell = [], end
    while cell is not None:
        out.append(cell)
        cell = parent[cell]
    return out[::-1]
```

Update `parent` only when `best` improves, together with it. The parent then always matches
the recorded best value.
""",
    r"""
The grid no longer fits in memory, so work tile by tile:

- **Per tile:** for the cells on the tile's border, precompute the minimax cost between
  every pair of border cells using only that tile (one heap search per border cell).
- **Across tiles:** run the heap search on a much smaller graph: border cells, with edges
  inside tiles (the precomputed costs) and between neighbouring tiles' border cells.

Only the start's and end's tiles need a search inside them at query time. This is the same
idea as route planners that precompute shortcuts between region boundaries.
""",
]

DISCUSSION_ANSWERS["g-mahjong"] = [
    r"""
Take the smallest value v with tiles left, with c copies. Nothing smaller is left, so each
copy of v is in a triplet `v v v` or in a run that **starts** at v (`v, v+1, v+2`). If r runs
start there, the other c − r copies form triplets, so c − r must be a multiple of 3:
r ≡ c (mod 3).

If r ≥ 3, three runs `(v, v+1, v+2)` use exactly the same tiles as the triplets `v v v`,
`v+1 v+1 v+1`, `v+2 v+2 v+2`. Swapping them keeps the split valid. So if any split works, one
with r = c mod 3 works. The greedy only tries that one, and fails exactly when no split
exists.
""",
    r"""
Nothing in the method depends on the length. For a hand of 3k + 1 tiles, try each of the 9
possible tiles (skipping a fifth copy if that rule stays). For each, check the 3k + 2 tiles
with the same pair loop and greedy over counts. Each check is O(9 · 9) once the counts are
built, so the whole thing is O(9 · 81) plus O(3k) to count. Validation changes to "length ≡ 1
(mod 3)" instead of exactly 13.
""",
    r"""
With 14 tiles in hand, try each **distinct** tile as the discard (at most 14 choices). For
the 13 left, compute `winning_tiles` (part 2), and score the discard by how many tiles win.
A better score counts **copies still available**: for each winning tile, 4 minus the copies
you can see (in your hand, on the table). Pick the discard with the best score. That's at most
14 × 9 winning checks: instant.

If no discard leaves a hand one tile from winning, players use the "shanten" number (how many
tiles away from ready). That needs a search over partial melds, not just the greedy check.
""",
]

DISCUSSION_ANSWERS["g-merge-orders"] = [
    r"""
The order "a before c" in a list `[a, b, c]` follows from "a before b" and "b before c". So
the constraints from one list are the **transitive closure** of its neighbour pairs. Any
topological order of the neighbour graph keeps every path's order, so it keeps every pair's.
That's O(L) edges per list of length L instead of O(L²), with the same answer.
""",
    r"""
Suppose x and y are both ready at some step: neither has an unplaced predecessor. Then there
is no path from x to y (y would have an unplaced predecessor on it), and none from y to x.
Kahn's algorithm completes from **any** choice of ready item when the graph has no cycle. So
placing x next and placing y next both lead to complete orders, and they differ at this
position: at least two orders exist.

If the graph has a cycle, no order exists at all, and the answer is `None` either way.
""",
    r"""
Keep the graph and the current order (a position per item). When a new list adds an edge
u → v:

- if `pos[u] < pos[v]`, the order already respects it: nothing to do;
- otherwise, search from v for u, only among items whose position lies between `pos[v]` and
  `pos[u]`. Finding u means a cycle. Otherwise, reorder just that region so the reachable
  items come after u.

This is incremental topological sorting (the Pearce–Kelly algorithm). The simple version, a
DFS from v looking for u on every new edge, is O(graph) per edge but easy to get right.
""",
]
