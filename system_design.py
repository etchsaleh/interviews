"""System design practice prompts.

Briefs are intentionally vague, like the real thing: the point is to practise asking
clarifying questions, pinning down requirements and talking through trade-offs.
Each prompt's reveal sections are what a strong candidate would cover - read them
*after* you've done a timed attempt.
"""

PROMPTS = [
    {
        "id": "url-shortener",
        "title": "URL shortener",
        "level": "Warm-up",
        "brief": "We want short links for our marketing emails. Design it.",
        "clarify": [
            "Who creates links — internal marketers only, or the public? (abuse, auth)",
            "Expected scale: links created per day? clicks per day? (read:write ratio is usually ~100:1)",
            "Custom aliases? Expiry? Do links ever change destination?",
            "Do we need click analytics, and how fresh (real-time vs daily)?",
            "Latency target for the redirect?",
        ],
        "requirements": """
- **Functional:** create short link (optional custom alias, expiry), redirect, basic click counts.
- **Non-functional:** redirect p99 < 50 ms, highly available reads, links never collide.
- **Estimate:** 1M new links/day ≈ 12 writes/s; 100M clicks/day ≈ 1.2k reads/s (peak ×5).
""",
        "design": """
- **API:** `POST /links {url, alias?, expires_at?} → {code}`; `GET /{code} → 301/302`.
- **ID generation:** base62 of a counter (ranges handed out per app server) or random 7 chars + uniqueness check. 62⁷ ≈ 3.5T codes.
- **Storage:** key-value (DynamoDB/Cassandra) or Postgres `code → url, expires_at, owner`. Simple lookups by primary key.
- **Read path:** load balancer → stateless app servers → **cache (Redis)** in front of the DB; hot links served from cache, plus CDN edge for the most popular.
- **Analytics:** don't write to the DB on every click — emit a click event to a **queue** (Kafka/SQS) and aggregate asynchronously.
""",
        "tradeoffs": [
            "301 (cacheable by browsers, fewer hits, worse analytics) vs 302 (every click reaches you).",
            "Counter-based IDs (no collisions, but guessable/enumerable) vs random IDs (need a collision check).",
            "SQL (simple, consistent, fine at this scale) vs NoSQL (easier horizontal scaling).",
        ],
    },
    {
        "id": "notifications",
        "title": "Notification service",
        "level": "Core",
        "brief": "Several of our products need to notify users. Build the thing they all use.",
        "clarify": [
            "Which channels: email, SMS, push, in-app? All at launch?",
            "Transactional (password reset — must be fast and reliable) vs marketing (bulk, can be slow)?",
            "User preferences / opt-outs / quiet hours?",
            "Volume and burstiness — e.g. a campaign to 10M users at once?",
            "Is at-least-once OK (possible duplicates) or do we need de-duplication?",
        ],
        "requirements": """
- **Functional:** `send(user, template, data, channels, priority)`; preferences & unsubscribe; delivery status.
- **Non-functional:** transactional p95 < 5 s; bulk can take minutes; no lost messages; tolerate provider outages.
""",
        "design": """
- **API gateway → Notification API** validates, renders templates, checks preferences, writes a record, enqueues.
- **Queues per channel and priority** (e.g. `email-high`, `email-bulk`) so a campaign can't delay password resets.
- **Workers** per channel call providers (SES, Twilio, APNs/FCM) with **retries + exponential backoff**, then a **dead-letter queue**.
- **Idempotency key** per notification so retries don't double-send.
- **Status store** (notification id → queued/sent/failed/delivered) fed by provider webhooks.
- Rate limit per provider and per user (no 50 pushes in a minute).
""",
        "tradeoffs": [
            "One queue (simple) vs per-channel/priority queues (isolation, more ops).",
            "Push vs pull for in-app notifications (websocket vs polling).",
            "At-least-once + idempotency vs exactly-once (expensive, rarely truly needed).",
        ],
    },
    {
        "id": "rate-limiter",
        "title": "API rate limiting",
        "level": "Core",
        "brief": "A client hammered our public API and took it down last week. Make sure that can't happen again.",
        "clarify": [
            "Limit by what — API key, user, IP, endpoint? Different tiers per plan?",
            "Hard reject (429) or queue/throttle? Should clients see remaining quota (headers)?",
            "How many API servers / regions? Must limits be exact globally or is approximate OK?",
            "Was the outage really volume, or one expensive endpoint? (maybe needs per-endpoint cost)",
        ],
        "requirements": """
- **Functional:** per-key limits by plan, 429 with `Retry-After` and `X-RateLimit-*` headers, config without deploys.
- **Non-functional:** < 1–2 ms added latency; limiter failure must not take the API down (fail open?).
""",
        "design": """
- Enforce at the **API gateway** (or a middleware) before requests reach services.
- **Algorithm:** token bucket (allows bursts, smooth) or sliding-window counter; store counters in **Redis** with atomic `INCR`/Lua and TTLs.
- Local in-memory pre-check per node to shed obvious abuse without a Redis round trip.
- Limits config in a DB/config service, cached in the gateway.
- Separate **load shedding** / circuit breakers protect the backend even from in-quota traffic.
""",
        "tradeoffs": [
            "Exact global counts (central Redis, extra latency) vs per-node approximate limits.",
            "Fail open (availability) vs fail closed (protection) when Redis is down.",
            "Fixed window (cheap, edge bursts) vs sliding log (exact, memory heavy) vs token bucket.",
        ],
    },
    {
        "id": "file-processing",
        "title": "Client file uploads + processing",
        "level": "Core",
        "brief": "Clients upload files and we process them. Design it.",
        "clarify": [
            "What files and how big? CSVs of 10 MB or videos of 10 GB changes everything.",
            "What is 'processing' — parse/validate, transcode, run a model? How long does it take?",
            "Does the client wait for the result (sync) or get notified later?",
            "How many uploads per day? Spiky (end of month)?",
            "Retention, PII, encryption, per-client isolation requirements?",
        ],
        "requirements": """
- **Functional:** upload, track status, get results/errors, notify on completion.
- **Non-functional:** large files must not go through our app servers; processing scales with backlog; failures are retried and visible.
""",
        "design": """
- Client asks API for a **pre-signed URL** and uploads **directly to object storage** (S3/GCS); multipart for big files.
- Storage event → **queue** → **worker pool** (autoscaled on queue depth) processes and writes results back to object storage.
- **Job table** (id, client, status, attempts, error) drives the status API; webhook or email when done.
- Retries with backoff, poison files to a **DLQ**, idempotent workers (same file processed twice is harmless).
""",
        "tradeoffs": [
            "Direct-to-storage uploads (scales, more client logic) vs proxy through API (simple, bottleneck).",
            "Queue + workers (decoupled, buffers spikes) vs synchronous processing (simple, timeouts).",
            "Serverless functions (no ops, time limits) vs container workers (long jobs, more control).",
        ],
    },
    {
        "id": "slow-dashboard",
        "title": "Our dashboard is slow",
        "level": "Core",
        "brief": "Customers say the analytics dashboard is slow. Fix it — design what you'd build.",
        "clarify": [
            "Slow where — first load, specific widgets, at certain times? Do we have metrics/traces?",
            "How fresh must the numbers be — real-time, 1 minute, daily?",
            "How much data per customer, and what queries — aggregates over months?",
            "Is the DB shared with the transactional app?",
        ],
        "requirements": """
- **Functional:** same dashboards, same numbers.
- **Non-functional:** p95 page load < 1 s; data at most N minutes stale (agree N!); no impact on the main app's DB.
""",
        "design": """
- **Measure first:** tracing shows where time goes (DB query, N+1 calls, payload size, frontend).
- **Caching layers:** CDN for static assets → API response cache in **Redis** keyed by (customer, widget, params) with TTL → DB.
- **Pre-aggregation:** move heavy aggregates to rollup tables or a materialized view / OLAP store (ClickHouse, BigQuery), refreshed by a scheduled or streaming job.
- **Read replica** so dashboards don't load the primary.
- Invalidation: TTL for most widgets; event-driven invalidation for the few that must be fresh.
""",
        "tradeoffs": [
            "TTL caching (simple, briefly stale) vs explicit invalidation (fresh, easy to get wrong).",
            "Cache-aside vs write-through vs pre-computing everything.",
            "Read replicas (cheap, replication lag) vs a separate analytics store (fast, pipeline to own).",
        ],
    },
    {
        "id": "job-scheduler",
        "title": "Job scheduler",
        "level": "Core",
        "brief": "Teams keep writing their own cron boxes. Give them one service for scheduled and background jobs.",
        "clarify": [
            "One-off delayed jobs, recurring cron jobs, or both?",
            "How precise must timing be (seconds vs minutes)? How many jobs/sec at peak?",
            "What happens if a job runs twice? Or is missed while we're down?",
            "Who runs the job code — our workers or callbacks to their services?",
        ],
        "requirements": """
- **Functional:** create/cancel/list jobs, cron syntax, retries, history and logs.
- **Non-functional:** no job silently lost; at-least-once execution; no single point of failure.
""",
        "design": """
- **Jobs table** (`next_run_at` indexed). Scheduler instances poll for due jobs using `SELECT … FOR UPDATE SKIP LOCKED` (or leader election) and push them to a **queue**.
- **Workers** consume, execute (or call the team's webhook), record results, compute the next run for cron jobs.
- Visibility timeouts + heartbeats detect crashed workers; retries with backoff; DLQ.
- Jobs must be **idempotent** (we guarantee at-least-once).
""",
        "tradeoffs": [
            "DB polling (simple, limited throughput) vs time-bucketed queues / delayed messages.",
            "Leader-elected single scheduler (simple) vs partitioned schedulers (scale).",
            "At-least-once + idempotency vs exactly-once.",
        ],
    },
    {
        "id": "webhooks",
        "title": "Webhook delivery",
        "level": "Core",
        "brief": "Enterprise clients want to be told when things happen in our platform. Design it.",
        "clarify": [
            "Which events? Do clients subscribe per event type?",
            "Ordering guarantees per resource?",
            "What if the client's endpoint is down for hours?",
            "Security: how do clients verify it's us?",
            "Volume per client — can one big client slow down the others?",
        ],
        "requirements": """
- **Functional:** subscriptions per event type, signed payloads, retries, delivery log + manual replay.
- **Non-functional:** one slow client must not affect others; deliveries survive our deploys and their outages.
""",
        "design": """
- Services publish domain events to an **event bus** (Kafka/SNS).
- **Dispatcher** matches subscriptions and enqueues deliveries — **per-client queues/partitions** for isolation.
- **Delivery workers:** POST with **HMAC signature** + timestamp, timeouts, exponential backoff for ~24 h, then disable the endpoint and alert the client.
- Delivery log (attempts, status codes) in a DB; dashboard + replay endpoint for clients.
""",
        "tradeoffs": [
            "Per-resource ordering (partitioning, head-of-line blocking) vs unordered (simpler, faster).",
            "Thin events (client fetches details, always fresh) vs fat payloads (fewer calls, stale/PII risk).",
        ],
    },
    {
        "id": "chat",
        "title": "Real-time chat / support widget",
        "level": "Stretch",
        "brief": "Add live chat between our clients' customers and their support agents.",
        "clarify": [
            "1:1 only or group rooms? Typing indicators, read receipts, attachments?",
            "Concurrent connections at peak?",
            "Message history retention and search?",
            "Offline agents — queueing and routing of conversations?",
        ],
        "requirements": """
- **Functional:** send/receive in real time, history, presence, assignment of chats to agents.
- **Non-functional:** < 200 ms delivery, no lost or reordered messages within a conversation.
""",
        "design": """
- **WebSocket gateway** servers behind a load balancer (sticky connections); connection registry in Redis (user → gateway).
- Messages: persist first (DB partitioned by conversation id), then fan out via **pub/sub** to the gateways holding recipients.
- Per-conversation sequence numbers for ordering; clients ack and re-sync on reconnect.
- Routing service assigns conversations to available agents (a queue per team).
""",
        "tradeoffs": [
            "WebSockets vs long polling vs SSE.",
            "Write-then-fanout (durable) vs fanout-then-write (lower latency, risk of loss).",
        ],
    },
    {
        "id": "llm-assistant",
        "title": "LLM-powered assistant for a client",
        "level": "Stretch",
        "brief": "A client wants an AI assistant that answers questions over their internal documents. Design it.",
        "clarify": [
            "Which documents, how many, how often do they change? Permissions per document?",
            "Who uses it and how many queries/day? Latency expectations (streaming OK)?",
            "Accuracy needs — must answers cite sources? What's the cost budget per query?",
            "Data residency / can data leave their cloud?",
        ],
        "requirements": """
- **Functional:** ingest docs, answer with citations, respect per-user permissions, feedback (thumbs up/down).
- **Non-functional:** first token < 2 s, cost per query bounded, no data leaking across users.
""",
        "design": """
- **Ingestion pipeline:** connectors → chunk → embed → **vector index** with ACL metadata; queue-driven, incremental on doc change.
- **Query path:** API gateway (auth, rate limit) → retrieve top-k chunks filtered by user ACL → build prompt → LLM (streaming) → answer + citations.
- **Caching:** cache embeddings and frequent question answers; prompt caching for shared context.
- **Eval & observability:** log queries/retrievals, offline eval set, feedback loop.
""",
        "tradeoffs": [
            "Retrieval (fresh, cheap) vs fine-tuning (style/format, stale knowledge).",
            "Bigger model (quality) vs smaller/faster (latency, cost); route by question difficulty.",
            "Filter ACLs at retrieval time (secure) vs post-filtering (can leak or return empty results).",
        ],
    },
    # ---------------------------------------------- applied AI / deployed (FDE) prompts
    {
        "id": "ai-permitting",
        "title": "AI-assisted building permits for a government",
        "level": "Applied AI",
        "brief": "A national government takes months to approve building permits. They want AI to make it much faster. You're on site next week. Design it.",
        "clarify": [
            "Where does the time actually go today: intake completeness, document review, back-and-forth with applicants, inspections, queueing?",
            "Who are the users: applicants, reviewers, inspectors, managers? What does each need?",
            "What can legally be automated, and what must a human official sign off? Is there an audit or appeal process?",
            "Volumes: applications per month, documents per application (drawings, PDFs, scans, Arabic and English?)",
            "Constraints: data residency, sovereign cloud or on-prem, existing systems to integrate with (case management, GIS, payments)",
            "How will we measure success: median days to decision, % of complete-on-first-submission, reviewer hours saved?",
        ],
        "requirements": """
- **Functional:** completeness check at intake, extraction of key fields from drawings and forms, automated rule checks against codes (setbacks, heights, zoning) with citations, a reviewer workbench with AI suggestions, applicant feedback, and a full audit trail.
- **Non-functional:** a human decides every approval; every AI output is traceable to its sources; data stays in-country; it runs well with patchy connectivity at field offices; bilingual.
- **Success metric agreed up front:** e.g. cut median time-to-decision from 90 to 20 days within 6 months, without raising the appeal rate.
""",
        "design": """
- **Start with a pilot slice:** one permit type in one municipality, with an end-to-end measurable outcome. Expand after it proves out.
- **Intake service:** uploads to object storage in-country, then OCR and layout parsing, then **LLM extraction** into a structured application record (validated against a schema, with confidence and source spans).
- **Rules engine + LLM:** codified rules (deterministic checks on extracted numbers) are the source of truth; the LLM handles unstructured parts (reading notes on drawings, matching code clauses via **RAG over the regulations**) and always cites.
- **Reviewer workbench (React):** queue, side-by-side document and extracted fields, flagged issues with evidence, one-click requests to the applicant. Reviewer edits flow back as **labeled data**.
- **Async pipeline:** a queue plus workers per stage, idempotent and retryable; status per application.
- **Evals and monitoring:** a golden set of past applications with known outcomes; field-level extraction accuracy; precision/recall of flagged issues; drift dashboards; human override rate.
- **Security:** in-country hosting (sovereign cloud or on-prem GPUs/managed model in-region), RBAC by role and municipality, PII redaction in logs, immutable audit log.
""",
        "tradeoffs": [
            "Hosted frontier model in-region vs open-weights model on-prem: quality and speed of iteration vs data control and cost.",
            "Rules engine vs LLM judgement for code compliance: auditability vs coverage of messy inputs (use both, rules win on conflicts).",
            "Automate decisions vs assist reviewers: legal risk and trust; start with assist plus measurable time savings.",
            "Big-bang rollout vs one permit type first: speed of impact vs risk; the pilot creates the eval data you need anyway.",
        ],
    },
    {
        "id": "ai-hospital",
        "title": "Clinical documentation assistant for a health system",
        "level": "Applied AI",
        "brief": "A national health system's doctors spend hours a day on discharge summaries and notes. Build something that helps.",
        "clarify": [
            "Which documents first: discharge summaries, referral letters, progress notes? Who signs them?",
            "Where does the source data live: EHR vendor, HL7/FHIR APIs, scanned records? Can we write back?",
            "Clinical safety: what's the regulatory framing, and who is accountable for errors?",
            "Latency: does the doctor wait at the bedside, or can drafts be prepared overnight?",
            "PHI rules: can data leave the hospital network? Retention? Audit requirements?",
        ],
        "requirements": """
- **Functional:** generate a draft from the patient record, with every statement linked to its source; the clinician edits and signs; write back to the EHR.
- **Non-functional:** no PHI leaves the approved boundary; every draft is reviewed by a human; per-statement provenance; usable during peak ward rounds.
""",
        "design": """
- **Integration layer:** FHIR API (or HL7 feed) adapters into a normalized patient timeline; least-privilege access per encounter.
- **Draft generation:** a template per document type; retrieve relevant timeline items; LLM drafts **with citations to record entries**; a verifier pass flags unsupported statements, medication or dose mismatches, and missing sections.
- **Clinician UI:** draft beside its sources, highlight anything unsupported, edit, sign, write back. Track edit distance as a quality signal.
- **Precompute:** draft overnight for scheduled discharges; on-demand for the rest.
- **Safety and evals:** a clinician-reviewed eval set, error taxonomy (omission, hallucination, wrong dose), staged rollout by ward, kill switch.
""",
        "tradeoffs": [
            "Precomputed drafts (fast, may be stale) vs on-demand (fresh, slower).",
            "One general prompt vs per-document templates: flexibility vs consistency and testability.",
            "Strict verification (more flags, more friction) vs fewer flags (risk of missed errors).",
        ],
    },
    {
        "id": "ai-gateway",
        "title": "Enterprise LLM gateway",
        "level": "Applied AI",
        "brief": "Every team at a global energy company wants to use LLMs. Security is nervous and finance wants to know what it costs. Design the platform.",
        "clarify": [
            "How many teams and apps, and what kinds of workloads: chat, batch document processing, agents?",
            "Which models and providers are allowed? Any on-prem requirement?",
            "What does security need: PII and secret redaction, prompt-injection defences, logging, data residency?",
            "How should cost be attributed: per team, per app, per user? Budgets and hard limits?",
        ],
        "requirements": """
- **Functional:** a single API for all model calls, authentication via company SSO and service identities, per-team quotas and budgets, routing and fallbacks between models/regions, logging and cost dashboards, prompt/response policies.
- **Non-functional:** small latency overhead; streaming support; highly available (a gateway outage takes down every AI feature); no sensitive data in logs.
""",
        "design": """
- **Gateway service** (stateless, behind a load balancer): auth, request validation, policy checks (redaction, allow-listed models), **rate limiting and budgets** in Redis, routing with retries and fallbacks, streaming passthrough.
- **Usage pipeline:** emit usage events (tokens, cost, latency, team) to a queue, then a warehouse; dashboards and alerts on budget burn.
- **Caching:** exact-match response cache for deterministic batch calls; encourage provider prompt caching for shared prefixes.
- **Safety:** input/output filters, audit log with hashed or redacted content, per-app system prompts managed centrally.
- **Developer experience:** SDK-compatible endpoint so teams use standard client libraries with a different base URL.
""",
        "tradeoffs": [
            "Central gateway (control, visibility) vs direct provider access (less latency, no single point of failure).",
            "Logging full prompts (debuggability) vs privacy (redact, sample, or store encrypted with access controls).",
            "Hard budget cut-offs vs soft alerts: protecting spend vs breaking production features.",
        ],
    },
    {
        "id": "ai-evals-monitoring",
        "title": "Quality is slipping in a deployed AI feature",
        "level": "Applied AI",
        "brief": "Our AI assistant is live at a client. They say answers 'got worse' this month. Design how we find out what happened and make sure we catch it next time.",
        "clarify": [
            "What changed this month: model version, prompts, retrieval index, data sources, user population, traffic volume?",
            "What does 'worse' mean to them? Do we have examples, and how many?",
            "What do we log today: inputs, outputs, retrieved documents, latency, user feedback?",
            "Who can label data, and how fast?",
        ],
        "requirements": """
- **Immediate:** reproduce, triage and fix the regression with evidence the client accepts.
- **Ongoing:** offline evals gate every change (prompt, model, index); online monitoring catches drift; a feedback loop turns complaints into test cases.
""",
        "design": """
- **Triage:** collect the reported bad cases; diff the deployed configuration over time (prompt and model versions, index build); replay bad cases against old and new configurations to bisect.
- **Eval set:** a curated golden set (real queries, expected answers or rubrics), categories for each failure type; graders (exact match, programmatic checks, LLM-as-judge calibrated against human labels).
- **CI for AI:** every change runs the eval suite; block on regressions per category, not only the average.
- **Production monitoring:** log traces with versions; sample outputs for review; track feedback rate, escalation rate, refusal rate, retrieval hit rate, latency, cost; alert on shifts.
- **Process:** a weekly review with the client's domain experts; new failures become eval cases.
""",
        "tradeoffs": [
            "LLM-as-judge (cheap, scalable) vs human review (trusted, slow); calibrate one against the other.",
            "Pinning model versions (stability) vs upgrading (quality, cost) behind an eval gate.",
            "Logging everything (debuggability) vs data minimisation for the client's privacy rules.",
        ],
    },
    {
        "id": "sd-room-booking",
        "title": "Meeting-room booking for an office",
        "level": "Solution Design",
        "brief": "Our offices have about 2,000 meeting rooms across 30 buildings. Employees should be able to find a free room and book it. Design the solution: APIs, data, how it fits together, what you'd build first, and how you'd test it.",
        "clarify": [
            "Who books: any employee, or only for themselves? Do assistants book for others?",
            "What do people search by: time, building, floor, capacity, equipment (video, whiteboard)?",
            "Recurring meetings? How far ahead can people book? Maximum length?",
            "Does it integrate with an existing calendar system, or is it the source of truth?",
            "What happens to no-shows: auto-release after 10 minutes?",
            "Peak load: everyone booking Monday at 9:00? Roughly how many bookings a day?",
        ],
        "requirements": """
- **Must have:** search free rooms for a time range with filters; book (no double bookings, ever); cancel; see my bookings.
- **Should have:** recurring bookings; check-in with auto-release; calendar invites.
- **Scale:** 2,000 rooms, ~50k employees, maybe 30k bookings a day: one regional database is plenty. Correctness (no double booking) matters far more than throughput.
""",
        "design": """
- **APIs:** `GET /rooms/available?start&end&building&min_capacity&features` → rooms; `POST /bookings {room_id, start, end, title, idempotency_key}` → `201 booking` or `409 conflict`; `DELETE /bookings/{id}`; `GET /users/me/bookings?from&to` (paginated); `POST /bookings/{id}/check-in`.
- **Data:** `rooms(id, building, floor, capacity, features[])`; `bookings(id, room_id, organizer_id, start, end, status, series_id)` with an index on `(room_id, start)`. Store times in UTC; show the building's time zone.
- **No double bookings:** an exclusion constraint on `(room_id, time range)` for active bookings (Postgres `EXCLUDE USING gist`), or a transaction that locks the room's row and checks overlap (`start < new_end AND end > new_start`). Return 409 with alternatives.
- **How it fits:** web/mobile client → booking API (stateless) → Postgres. A calendar sync worker consumes booking events from a queue and writes invites; a scheduler releases unchecked-in bookings. Search reads a replica; a short cache on room metadata.
- **Recurring:** store the rule plus materialised occurrences for the next N months, so conflicts are checked per occurrence; report which occurrences failed.
- **v1 vs later:** v1 = search, book, cancel, my bookings, the overlap guarantee. Later: recurrence, check-in, calendar sync, analytics on room usage.
- **Testing:** unit tests for the overlap check (touching intervals `[9, 10)` and `[10, 11)` don't conflict; time zones; DST); a concurrency test firing 50 parallel bookings for one slot and asserting exactly one succeeds; API contract tests for 409 and idempotent retries; a load test of Monday 9:00.
""",
        "tradeoffs": [
            "Database constraint (simple, bulletproof) vs application-level locking (portable, easier to get wrong).",
            "Materialising recurring occurrences (easy conflict checks, more rows) vs expanding rules on the fly.",
            "Being the source of truth vs syncing with an external calendar (who wins on conflict?).",
            "Holding a room for 2 minutes while the user fills the form vs first-come-first-served at submit.",
        ],
    },
    {
        "id": "sd-feature-flags",
        "title": "Feature flags with gradual rollout",
        "level": "Solution Design",
        "brief": "Teams want to turn features on for a percentage of users, for specific customers, or by country, and switch them off instantly if something breaks. Design the flag service and how apps use it.",
        "clarify": [
            "Which clients: backend services, web, mobile apps? Which languages?",
            "How fast must a change take effect: seconds, or is a minute fine? What about the kill switch?",
            "Targeting rules: percentage, user or customer lists, attributes like country or plan?",
            "Must a user see the same variant every time (sticky)? Across devices?",
            "Who can change flags, and do we need an audit log and approvals for production?",
            "What happens if the flag service is down?",
        ],
        "requirements": """
- **Must have:** create and edit flags with rules; evaluate a flag for a user consistently; kill switch within seconds; audit log.
- **Non-functional:** flag evaluation is on the hot path of every request, so it must be **local and sub-millisecond**; the service being down must never take apps down.
""",
        "design": """
- **APIs (admin):** `PUT /flags/{key} {rules, default, description}` with optimistic concurrency (`version`); `GET /flags/{key}/history`. **SDK:** `is_enabled(flag_key, context) -> bool` and `variant(flag_key, context) -> str`, evaluated in-process.
- **Data:** `flags(key, version, default, rules_json, updated_by, updated_at)`; `flag_history(key, version, diff, actor, at)`. Rules are an ordered list: first match wins (`customer in [...]` → on; `country == "DE"` → off; `percentage 10%`).
- **Consistent percentages:** `bucket = hash(flag_key + user_id) % 100`; enabled if `bucket < percent`. Raising 10% → 20% keeps the first 10% enabled.
- **How it fits:** admin UI → flag API → database; every change publishes the full flag config (versioned) to a config store / CDN; SDKs poll every ~10 s or hold a streaming connection, and keep the last good config in memory and on disk. Kill switch = publish immediately and push.
- **Failure:** SDK uses the cached config; with nothing cached, it uses the code's default. Never block a request on the flag service.
- **v1 vs later:** v1 = boolean flags, percentage plus allow-lists, server SDK for one language, audit log. Later: multivariate experiments with analytics, mobile SDKs, approval workflows, stale-flag cleanup.
- **Testing:** unit tests for rule evaluation order and bucketing (distribution within 1% over 1M ids; stability when percent increases); SDK tests with the server unreachable; an end-to-end test that a kill switch reaches a running service within N seconds.
""",
        "tradeoffs": [
            "Evaluate in the SDK (fast, works offline, rules ship to clients) vs a server call per evaluation (simple, private rules, latency).",
            "Polling (simple, delay) vs streaming (instant, connection management).",
            "Hashing by user (sticky per user) vs by request (smoother percentages, inconsistent UX).",
        ],
    },
    {
        "id": "sd-doc-comments",
        "title": "Comments on shared documents",
        "level": "Solution Design",
        "brief": "Add comments to a document editor: people select text, start a thread, reply, @-mention colleagues and resolve threads. Design the comments feature end to end.",
        "clarify": [
            "Comments anchor to a text range. What happens to the anchor when the text is edited or deleted?",
            "Who can comment: anyone who can view, or only editors? Are there external users?",
            "Notifications: email, in-app, both? Batched or instant?",
            "Real-time: must others see a new comment instantly while the doc is open?",
            "How many comments can a big document have (thousands?) and how many concurrent viewers?",
        ],
        "requirements": """
- **Must have:** create a thread on a range, reply, edit or delete my comment, resolve and reopen, list threads for a doc; permissions follow the document's sharing.
- **Should have:** @-mentions with notifications; live updates for open viewers; anchors that survive edits.
""",
        "design": """
- **APIs:** `POST /docs/{doc_id}/threads {anchor, body}`; `POST /threads/{id}/comments {body}`; `PATCH /comments/{id}`; `POST /threads/{id}/resolve`; `GET /docs/{doc_id}/threads?status=open&cursor=` (paginated). Every call checks the doc's ACL first.
- **Data:** `threads(id, doc_id, anchor_start, anchor_end, anchor_text, status, created_by)`; `comments(id, thread_id, author_id, body, created_at, edited_at, deleted)`; `mentions(comment_id, user_id)`. Index `threads(doc_id, status)`.
- **Anchors:** store positions relative to the editor's document model (e.g. character ids in the CRDT/OT model, not plain offsets) so edits shift them; if the text is deleted, the thread becomes \"orphaned\" and shows the quoted original.
- **How it fits:** editor client → comments API → database; on write, publish an event. The realtime gateway (the same channel as document edits) fans it out to open viewers. A notification worker consumes the event, resolves mentions and permissions, and sends in-app or batched email.
- **v1 vs later:** v1 = threads, replies, resolve, ACL checks, polling refresh. Later: live push, mentions and email, anchors that track edits, reactions.
- **Testing:** permission tests (a viewer without comment rights gets 403; a revoked user stops getting notifications); anchor tests for insert before, inside and across the range, and deletion; idempotent retries on create; a test that a mention of someone without access doesn't leak the comment.
""",
        "tradeoffs": [
            "Anchoring by offsets (simple, breaks on edits) vs by the editor's internal ids (robust, couples to the editor model).",
            "Separate comments service vs inside the document service (independent scaling vs one ACL source).",
            "Instant notifications (responsive, noisy) vs batched digests.",
        ],
    },
    {
        "id": "bb-market-data",
        "title": "Live prices on every terminal",
        "level": "Bloomberg-style",
        "brief": "A financial data company receives price updates from about 330 exchanges, covering tens of millions of instruments. About 300,000 users run a desktop terminal; each watches a few hundred instruments and expects prices to update live. Design the path from the exchange feeds to the screen, then explain how it scales and what happens when each part fails. (A practice prompt in the style of the Bloomberg guide's design round, not a reported question.)",
        "clarify": [
            "How fresh must a price be on screen: under 100 ms, under a second? Is this for display, or do people trade on it?",
            "Must a client see every tick, or is the latest price enough? (Display usually needs only the latest.)",
            "Is ordering needed per instrument only, or across instruments?",
            "Peak rates: how many updates per second at market open, and how skewed (a few very busy instruments)?",
            "Entitlements: can every user see every exchange, or only what they pay for?",
            "Where are the users: one region or worldwide? What happens when a user's connection drops?",
        ],
        "requirements": """
- **Must have:** subscribe and unsubscribe to instruments; live updates in order per instrument; on connect or reconnect, the current price at once (a snapshot), then updates; only entitled data.
- **Should have:** slow clients don't slow anyone else; per-region delivery; history and replay for debugging.
- **Scale (state your assumptions):** 300,000 users x a few hundred subscriptions is on the order of 100 million subscriptions, but most instruments are quiet; the load is a burst of updates on a small set of busy instruments at market open. Fan-out, not ingest, is the hard part.
""",
        "design": """
- **Feed handlers** per exchange, run as redundant pairs reading both of the exchange's feeds (many exchanges publish two identical feeds; keep the first copy of each message). They normalise prices to one internal format and stamp each update with a **per-instrument sequence number**.
- **Bus:** publish updates to a topic partitioned by instrument (a log such as Kafka for durability and replay, or multicast inside the data centre when latency matters most). Partitioning by instrument keeps each instrument's updates in order.
- **Last-value cache:** per partition, a service that keeps the latest price and sequence number of every instrument, rebuilt from the log after a restart. It answers snapshot requests.
- **Edge gateways** in each region hold the clients' long-lived connections (TCP or WebSocket). Each gateway keeps a table instrument -> connections and subscribes upstream only to instruments someone on it watches, so quiet instruments cost nothing. Entitlements are checked when a client subscribes.
- **Snapshot then deltas:** on subscribe, send the snapshot from the cache, then only updates with a higher sequence number. A client that sees a gap in sequence numbers asks for a fresh snapshot.
- **Slow clients:** conflate per connection: keep only the latest update per instrument and send when the socket can take more, so a slow client sees fewer intermediate prices but never stale ones, and never blocks the gateway.
- **Failures:** a feed handler pair survives one machine; the bus is replicated; a cache rebuilds from the log; a gateway is stateless apart from its subscriptions, so its clients reconnect elsewhere with jittered backoff, resubscribe, and get snapshots. A region can fail over to another one, at higher latency.
- **Busy instruments:** tiers of gateways form a fan-out tree, so one upstream message reaches millions of connections without one machine sending them all.
""",
        "tradeoffs": [
            "Conflation (bounded memory, fresh prices) vs every tick (complete, but a slow client builds an unbounded backlog).",
            "A durable log (replay, simple recovery, milliseconds of latency) vs multicast (microseconds, but no durability; gaps must be filled from elsewhere).",
            "Ordering per instrument (cheap, partitionable) vs across instruments (needs a single sequencer: a bottleneck).",
            "Gateways that only subscribe upstream on demand (less traffic) vs receiving everything (simpler, faster first update).",
            "A reconnect storm after a gateway fails: jittered backoff and snapshot rate limits vs faster recovery.",
        ],
    },
    {
        "id": "bb-price-alerts",
        "title": "Price alerts: late, duplicated and lost",
        "level": "Bloomberg-style",
        "brief": "Users set alerts such as 'tell me when this stock goes above 200'. The existing service checks every alert against the latest prices every few seconds. At market open it falls behind and alerts arrive minutes late; some alerts fire twice; after deploys a few never fire. Find out what's wrong, then redesign it to scale and be reliable. (A practice prompt in the style of the Bloomberg guide's scalability and reliability focus, not a reported question.)",
        "clarify": [
            "How many alerts in total, and how many instruments do they cover? How fast must an alert fire after the price crosses?",
            "How are alerts delivered (terminal pop-up, email, mobile push), and is a duplicate worse than a short delay?",
            "Does 'goes above 200' mean the price crosses 200, or is above 200 when checked? Does a spike that comes back within a second count?",
            "Does an alert fire once and stop, or re-arm?",
            "What does the current service look like, and what do its metrics show at market open?",
        ],
        "requirements": """
- **Must have:** every alert fires once, within seconds of its condition being met, including across crashes and deploys; no alert fires twice from the user's point of view.
- **Should have:** keeps up at market open as alerts and update rates grow; visibility (lag, backlog, fired per minute).
- **Scale:** the current design does work proportional to all alerts every cycle, whatever the market does; the target is work proportional to the updates and the alerts that actually fire.
""",
        "design": """
- **Diagnose first, with numbers:** the lag from price time to alert time, the duration of a check cycle against the number of alerts, retries in the notification path, and what happens to in-flight work on shutdown. Likely findings: the full scan grows with alerts (late), retries without an idempotency key (twice), work acknowledged before it was done, or kept only in memory (lost on deploy).
- **Event-driven evaluation:** consume price updates partitioned by instrument. A worker owns a set of instruments and keeps, per instrument, its active "above" thresholds in a min-heap and its "below" thresholds in a max-heap. An update pops only the alerts it crosses: O(log n) per fired alert, nothing for the rest.
- **Durable state:** alerts live in a database; a worker loads its instruments' active alerts at start and applies new and cancelled alerts from a change stream. It commits its position in the price stream only after the alerts it fired are recorded.
- **Firing once:** mark the alert fired with a conditional update (active -> fired), and in the same transaction write the notification to an outbox table (the transactional outbox). A sender delivers from the outbox using the alert id as the idempotency key, so a retry or a replay can't notify twice.
- **Bursts:** add partitions and workers ahead of market open; if updates are batched for speed, evaluate each batch's high and low, not just its last price, or a spike inside the batch is missed.
- **Deploys:** graceful shutdown (stop consuming, finish, commit), rolling restarts with partition hand-over, and an alert on consumer lag.
""",
        "tradeoffs": [
            "At-least-once delivery plus idempotency keys (simple, standard) vs exactly-once machinery (complex, rarely end to end).",
            "In-memory heaps per instrument (fast; must be rebuilt after a restart) vs querying the database on every update (simple; too slow at market open).",
            "Batching updates (throughput) vs per-update evaluation (latency); batch high/low keeps spikes visible.",
            "Partitioning by instrument (ordered, local) vs by user (even load); very popular instruments may need their alerts split further.",
        ],
    },
]
