<!-- stage: round -->
<p class="lede">System design rounds are open-ended on purpose. You're judged less on the "right"
diagram and more on <strong>how you get there</strong>: pinning down requirements, making
assumptions out loud, choosing components for a reason and defending the trade-offs. A backend
background is an advantage: lean on it.</p>

## The delivery framework

Use the same five steps every time, so you never wonder what to do next. Say the plan out loud at
the start ("requirements, entities, API, a high-level design, then deep dives: sound good?").

<ol class="framework">
<li><strong>Requirements</strong>Functional (the 3 to 5 things users do), non-functional (scale, latency, availability, consistency), out of scope.<em>~5 min</em></li>
<li><strong>Core entities</strong>The nouns the system stores and moves: users, posts, rides, payments. Fields come later.<em>~2 min</em></li>
<li><strong>API</strong>One endpoint or message per functional requirement, with the important fields.<em>~5 min</em></li>
<li><strong>High-level design</strong>Boxes and arrows that satisfy every functional requirement. Walk one request end to end.<em>~10–15 min</em></li>
<li><strong>Deep dives</strong>Meet the non-functional requirements: scale the hot path, consistency, failures, edge cases.<em>~10–15 min</em></li>
</ol>

| Minutes (45) | Step | What good looks like |
|---|---|---|
| 0–5 | **Requirements** | A short written list the interviewer agrees with. Non-functional requirements are *quantified*: "p99 under 200 ms", "100M daily users", "a few seconds of staleness is fine". |
| 5–8 | **Entities, estimates** | Entities listed. Estimates only where they change a decision ("230k messages a second, so one database won't take the writes"). |
| 8–13 | **API** | REST or RPC signatures; who is authenticated; pagination; idempotency keys on writes that move money or create things. |
| 13–25 | **High-level design** | A simple design that works first. Name each component and what it stores. |
| 25–40 | **Deep dives** | Two or three, each tied to a non-functional requirement. Offer options, pick one, say why. |
| 40–45 | **Wrap up** | Bottlenecks, failure modes, what you'd monitor, what you'd do next. |

**Drive, but check in.** Lead the conversation, and at each transition ask whether the interviewer
wants to go somewhere else. Many interviewers have specific deep dives in mind.

## Clarifying questions: a checklist

When the prompt is vague, it's deliberate. Work through these out loud:

- **Users and use cases:** who uses it? What are the top 2 or 3 things they do? What's explicitly out of scope?
- **Scale:** how many users, requests a second, items stored? Growth over 1 to 3 years? Spiky traffic?
- **Latency:** what must feel instant? What can be asynchronous?
- **Consistency:** is it OK to see stale data briefly? Where is it *not* OK (money, inventory, bookings)?
- **Availability:** what happens if it's down for 5 minutes? Multiple regions?
- **Data:** how big are the items? Retention? Personal data and compliance?
- **Constraints:** existing systems, cloud provider, team size, deadline, budget.

If the interviewer says "you decide", **state an assumption and move on**:
"I'll assume 10M daily users and that a few seconds of staleness in the feed is fine."

## What the interviewer is scoring

<div class="cheat-grid" markdown="1">
<div class="cheat-card k-service" markdown="1">
#### Problem navigation
Did you find the hard part of *this* problem (the celebrity fan-out, the double booking, the
lost payment) and spend your time there, instead of on generic boxes?
</div>
<div class="cheat-card k-db" markdown="1">
#### Solution design
A working design that meets the requirements, with components that each have a reason to exist.
Simple where it can be, sophisticated only where the requirements force it.
</div>
<div class="cheat-card k-queue" markdown="1">
#### Technical depth
Can you go one level down when asked: how the cache is invalidated, how the lock expires, what
the database does on a hot partition, what happens on retry?
</div>
<div class="cheat-card k-edge" markdown="1">
#### Communication
Thinking out loud, a clean diagram, trade-offs stated as "I chose X because R; it costs Y; if Z
mattered more I'd pick W."
</div>
</div>

The bar rises with level. A mid-level candidate is expected to produce a sound high-level design
and go deep when prompted; a senior candidate should find the deep dives themselves and compare
options without being asked.

## Common mistakes

- Jumping to boxes before agreeing what you're building.
- Designing for planet scale when the requirement is 100 requests a second: over-engineering is a negative signal.
- Naming technologies without saying *why* ("Kafka" is not a reason; "a replayable log so the indexer can rebuild" is).
- Estimates that don't lead anywhere. Compute a number only when it decides something.
- Going silent. The interviewer can only grade what they hear.
- Ignoring failure: what happens when the database, a queue or a third-party API is down, slow, or returns twice?
- Never checking in: ask "Does this match what you had in mind? Where would you like me to go deeper?"

## Google L4: the Solution Design round

Since late 2026 some Google L4 loops include a 60-minute **Solution Design** round. Ask your
recruiter whether yours does. It is narrower than a classic high-level design: the scale is
modest, and the interviewer wants **concrete APIs, a data model, how the sub-systems fit
together, what you'd build first, and how you'd test it**. Sharding and global replication
rarely come up. Practise with the prompts tagged **Solution Design** in the Practice prompts tab
(use the 45-minute timer and keep going for the last 15 minutes). A good 60 minutes looks like this:

| Minutes | What you do |
|---|---|
| 0–8 | Clarify users, the core flows and what's out of scope. Write the 3–4 must-have flows down. |
| 8–20 | **APIs**: endpoints or method signatures with request and response fields, errors, idempotency, pagination. |
| 20–30 | **Data model**: tables or documents, keys, indexes, the one or two queries that matter most. |
| 30–42 | **How the pieces fit**: walk one request through every component, then one failure (a dependency down, a retry, a duplicate). |
| 42–50 | **Prioritisation**: what ships in v1, what waits, and why (risk, user value, effort). |
| 50–60 | **Testing**: unit tests for the tricky logic, integration tests per API, a load or failure test, and the metric you'd watch after launch. |

## How to practise on this page

1. **Learn the vocabulary** from the Cheat sheet tab: numbers, building blocks, patterns.
2. **Study the Worked designs**: each follows the framework above, with a diagram, numbered
   request flows and the deep dives interviewers usually push on. Read one, then close it and
   redraw it from memory.
3. **Do timed mocks** from the Practice prompts tab: read only the brief, press Start, write your
   questions and assumptions in the notes box before designing, then compare with the reveals.

<!-- stage: cheat -->
<p class="lede">The facts and patterns that come up again and again. Learn these once and most
designs become a matter of picking the right pieces and explaining why.</p>

## Numbers to know

<div class="cheat-grid two" markdown="1">
<div class="cheat-card k-service" markdown="1">
#### Latency, roughly

| Operation | Time |
|---|---|
| Read from memory | ~100 ns |
| Random read from SSD | ~100 µs |
| Round trip in one data center | ~0.5 ms |
| Disk seek (spinning disk) | ~10 ms |
| Round trip across a continent | ~50–100 ms |
| Round trip between continents | ~150 ms |

Memory is about 1,000× faster than SSD, which is about 1,000× faster than a cross-ocean hop: that's why caches and CDNs exist.
</div>
<div class="cheat-card k-db" markdown="1">
#### One machine can handle (rules of thumb)

| Component | Ballpark |
|---|---|
| App server | hundreds to a few thousand requests / s |
| Postgres / MySQL | thousands to tens of thousands of simple queries / s; a few TB comfortably |
| Redis node | ~100k operations / s; data must fit in RAM |
| Kafka broker | hundreds of MB / s across its partitions |
| Server memory | hundreds of GB is ordinary |

Say "roughly" and move on; the point is whether you need one box or a hundred.
</div>
<div class="cheat-card k-queue" markdown="1">
#### Converting traffic

| Per day | Per second |
|---|---|
| 1 million | ≈ 12 |
| 100 million | ≈ 1,160 |
| 1 billion | ≈ 11,600 |

A day is 86,400 s (≈ 10⁵), a 30-day month ≈ 2.6M s, a year ≈ 31.5M s. Peaks are commonly 2× to 10× the average.
</div>
<div class="cheat-card k-blob" markdown="1">
#### Sizes

| Thing | Size |
|---|---|
| UUID / Snowflake ID | 16 bytes / 8 bytes |
| Timestamp | 8 bytes |
| A short text post with metadata | ~0.5–1 KB |
| A compressed photo | ~100 KB – a few MB |
| KB → MB → GB → TB → PB | ×1,000 each (2¹⁰ ≈ 10³) |

1 KB × 1 billion = 1 TB. 1 MB × 1 million = 1 TB.
</div>
</div>

### Availability: what the nines allow

| Availability | Downtime a year | Downtime a month | Downtime a week |
|---|---|---|---|
| 99% | 3.65 days | 7.3 hours | 1.7 hours |
| 99.9% | 8.77 hours | 43.8 minutes | 10.1 minutes |
| 99.95% | 4.38 hours | 21.9 minutes | 5.0 minutes |
| 99.99% | 52.6 minutes | 4.4 minutes | 1.0 minute |
| 99.999% | 5.3 minutes | 26.3 seconds | 6.0 seconds |

Dependencies called **in series multiply**: two services at 99.9% give at most 99.8%.
Redundant copies **in parallel** multiply the failure chance instead: two independent 99% replicas
give 1 − 0.01² = 99.99%, if failures really are independent.

## Building blocks

| Block | What it's for | Watch out for |
|---|---|---|
| **Load balancer** (L4 / L7) | Spread traffic over servers, health checks, TLS termination | L4 balances connections (good for WebSockets); L7 can route on path and headers |
| **API gateway** | One entry point: authentication, rate limiting, routing, request validation | Keep business logic out of it |
| **Stateless app servers** | Scale horizontally: any server handles any request | Keep sessions in a shared store or in signed tokens |
| **Cache** (Redis, Memcached) | Cut latency and database load on hot reads | Invalidation, stampedes on expiry, stale data, memory limits |
| **CDN** | Serve static and cacheable content close to users | Cache keys, TTLs and purges |
| **Relational database** | Transactions, joins, constraints: the default choice | Vertical limits, then read replicas, then sharding |
| **Key-value / wide-column store** | Massive scale on simple, known access patterns | Design tables around queries; few joins |
| **Object storage** (S3) | Files, images, video, backups | Upload and download with pre-signed URLs, not through your servers |
| **Queue** (SQS, RabbitMQ) | Hand work to workers, absorb spikes, retry | At-least-once delivery: consumers must be idempotent |
| **Log / stream** (Kafka, Kinesis) | Many consumers of the same events, replay, ordering per key | Partition count caps consumer parallelism |
| **Search index** (Elasticsearch, OpenSearch) | Full-text search, filters, facets | A derived copy: the database stays the source of truth |
| **Coordination** (ZooKeeper, etcd) | Leader election, configuration, locks with leases | For small metadata only, never bulk data |

## Core concepts

<div class="cheat-grid" markdown="1">
<div class="cheat-card k-service" markdown="1">
#### Scaling
Scale **vertically** (a bigger machine) until it stops being enough, then **horizontally**
(more machines). Horizontal needs stateless servers and a way to split data. Say which part is
the bottleneck before scaling it.
</div>
<div class="cheat-card k-db" markdown="1">
#### Sharding (partitioning)
Split data across nodes by a **shard key**. Pick a key that spreads load evenly *and* keeps each
common query on one shard (`user_id` for a user's data, `conversation_id` for chat).
Hash-based spreads well; range-based supports range scans but can create hot spots.
Cross-shard queries and transactions are the cost.
</div>
<div class="cheat-card k-db" markdown="1">
#### Consistent hashing
Place nodes and keys on a hash ring; a key belongs to the next node clockwise. Adding or removing
one of N nodes moves only about 1/N of the keys. **Virtual nodes** (many points per server)
even out the load. Used by Dynamo-style stores and many caches.
</div>
<div class="cheat-card k-db" markdown="1">
#### Replication
**Leader–follower:** writes go to the leader, followers serve reads and take over on failure;
asynchronous followers can lag (stale reads). **Multi-leader** and **leaderless** (Dynamo,
Cassandra) accept writes in several places and must resolve conflicts.
**Quorums:** with N copies, writing to W and reading from R where **R + W > N** makes every read
overlap the latest write (e.g. N = 3, W = 2, R = 2).
</div>
<div class="cheat-card k-edge" markdown="1">
#### CAP and PACELC
During a network **p**artition a distributed store must choose **c**onsistency (refuse some
requests) or **a**vailability (answer, maybe stale). PACELC adds: **e**lse, with no partition,
you still trade **l**atency against **c**onsistency. In interviews: pick per feature. Inventory
and payments want consistency; feeds, likes and presence want availability.
</div>
<div class="cheat-card k-cache" markdown="1">
#### Caching
**Cache-aside** (most common): read the cache; on a miss read the database and fill the cache;
on write, update the database then delete the key. **Write-through** writes both (fresher, slower
writes). **Write-behind** writes the cache and flushes later (fast, can lose data). Evict with
**LRU** or TTLs; prevent **stampedes** with request coalescing or jittered TTLs. Cache what is
read far more than it is written.
</div>
<div class="cheat-card k-db" markdown="1">
#### Indexes
**B-tree** (default in relational databases): point lookups and range scans. **LSM tree**
(Cassandra, RocksDB): fast writes, compaction in the background. **Inverted index**: full-text
search. **Geospatial**: geohash, quadtree or R-tree. An index speeds reads and slows every write
to that table, so index for the queries you named.
</div>
<div class="cheat-card k-db" markdown="1">
#### Transactions and isolation
ACID in one database is the easy case: use it. Postgres defaults to **Read Committed**, MySQL
(InnoDB) to **Repeatable Read**. For a check-then-write race (double booking), use a row lock
(`SELECT … FOR UPDATE`), a unique constraint, a conditional update
(`… WHERE version = 7`), or **Serializable** isolation.
</div>
<div class="cheat-card k-service" markdown="1">
#### Unique IDs
**UUIDv4:** random, no coordination, poor index locality. **UUIDv7** (RFC 9562): timestamp
first, so IDs sort by time. **Snowflake-style** 64-bit IDs: 41 bits of milliseconds (≈ 69.7
years), 10 bits of machine ID, 12 bits of sequence (4,096 IDs per millisecond per machine).
Time-ordered IDs make cursor pagination and "latest first" queries cheap.
</div>
<div class="cheat-card k-cache" markdown="1">
#### Geospatial search
Divide the map into cells and index points by cell, then search a cell and its neighbours.
**Geohash** (a string prefix per cell; Redis GEO uses it), **quadtree** (splits busy areas
further), **H3** (hexagons, open-sourced by Uber), **S2** (cells on a sphere, Google). Postgres
has PostGIS.
</div>
</div>

## Communication

<div class="cheat-grid two" markdown="1">
<div class="cheat-card k-edge" markdown="1">
#### API styles

| Style | Use it when |
|---|---|
| **REST** over HTTP + JSON | The default for public and product APIs: resources, verbs, status codes, cacheable GETs |
| **gRPC** (HTTP/2, Protobuf) | Service-to-service calls: typed contracts, smaller payloads, streaming |
| **GraphQL** | Many clients needing different shapes of the same data in one round trip |

Paginate lists with a **cursor** (an opaque "after this item" token), not offsets, when data
changes underneath. Put an **Idempotency-Key** on writes that must not happen twice.
</div>
<div class="cheat-card k-edge" markdown="1">
#### Getting updates to clients

| Technique | How | Best for |
|---|---|---|
| Polling | Client asks every N seconds | Rare updates, simplicity |
| Long polling | Server holds the request until there's news | Moderate rates, works everywhere |
| Server-Sent Events | One long HTTP response streaming events; browsers reconnect automatically | Server-to-client only: feeds, prices, progress |
| WebSockets | Full-duplex connection upgraded from HTTP | Chat, collaboration, games |
| Webhooks | *Your* server calls *their* URL on an event | Server-to-server notifications |

Persistent connections make servers stateful: route by user to the right server and plan for
reconnects.
</div>
</div>

## Key technologies

<div class="cheat-grid" markdown="1">
<div class="cheat-card k-cache" markdown="1">
#### Redis
In-memory data structures: strings, hashes, lists, sets, **sorted sets** (leaderboards,
time-ordered queues), streams, geo. Commands run one at a time, so each one is atomic; **Lua
scripts** make multi-step updates atomic. Redis Cluster shards keys over 16,384 hash slots.
<span class="k-label">Use for</span> caching, rate limiting, sessions, counters, leaderboards, locks with TTLs.
<span class="k-label">Watch out</span> memory-bound; persistence (RDB snapshots, AOF) is optional and asynchronous by default, so don't treat it as the only copy of data you can't lose.
</div>
<div class="cheat-card k-queue" markdown="1">
#### Kafka
A durable, partitioned, replicated append-only log. Order is guaranteed **within a partition**;
the message key picks the partition. In a consumer group each partition is read by one consumer,
so partitions cap parallelism. Retention is time or size based (7 days by default); consumers
track offsets and can replay. Messages are limited to about 1 MB by default.
<span class="k-label">Use for</span> event streams with many consumers, change data capture, buffering bursts, replay.
<span class="k-label">Watch out</span> a hot key overloads one partition; exactly-once only holds inside Kafka's transactional pipelines.
</div>
<div class="cheat-card k-db" markdown="1">
#### PostgreSQL
The default relational database: ACID transactions, rich indexes, JSONB, full-text search,
PostGIS. Scale reads with replicas, then partition or shard. `SELECT … FOR UPDATE SKIP LOCKED`
(since 9.5) turns a table into a reliable work queue.
<span class="k-label">Use for</span> anything with relationships, constraints or money.
<span class="k-label">Watch out</span> one primary takes all writes; replicas lag.
</div>
<div class="cheat-card k-db" markdown="1">
#### DynamoDB
Managed key-value / document store. Items are addressed by a **partition key** (plus an optional
**sort key** for ranges within a partition). Items up to 400 KB. Each partition serves up to
3,000 read units and 1,000 write units a second, so spread keys. Global secondary indexes are
eventually consistent; conditional writes and transactions are available.
<span class="k-label">Use for</span> huge scale on known access patterns with little operational work.
<span class="k-label">Watch out</span> design around queries up front; ad-hoc queries are expensive.
</div>
<div class="cheat-card k-db" markdown="1">
#### Cassandra / ScyllaDB
Leaderless wide-column stores built for writes (LSM trees). Rows are grouped by **partition key**
and sorted by **clustering columns**: perfect for "latest N events of X". Consistency is chosen
per query (`ONE`, `QUORUM`, `ALL`).
<span class="k-label">Use for</span> chat history, activity logs, time series, very high write rates.
<span class="k-label">Watch out</span> no joins; unbounded partitions; deletes leave tombstones.
</div>
<div class="cheat-card k-service" markdown="1">
#### Elasticsearch / OpenSearch
A distributed **inverted index** for full-text search, filters and aggregations. Near-real-time:
new documents become searchable after a refresh (1 second by default). Data is split into shards
with replicas.
<span class="k-label">Use for</span> search boxes, log search, faceted browsing.
<span class="k-label">Watch out</span> not a primary store: feed it from the database with change data capture or events.
</div>
<div class="cheat-card k-blob" markdown="1">
#### S3 (object storage)
One PUT takes up to 5 GB, so larger files use **multipart upload** (parts of 5 MB to 5 GB, up to 10,000 parts, retried individually). Strongly consistent
read-after-write since December 2020; designed for eleven nines of durability. **Pre-signed
URLs** let clients upload and download directly.
<span class="k-label">Use for</span> any file or blob; data lakes; backups.
<span class="k-label">Watch out</span> latency is tens of milliseconds: not for small hot random reads.
</div>
<div class="cheat-card k-queue" markdown="1">
#### SQS
A managed queue. A received message is hidden for the **visibility timeout** (30 s by default,
up to 12 hours) and reappears if not deleted, so delivery is at least once. Messages are kept 4
days by default, up to 14. **FIFO** queues add ordering per message group and deduplication over
5 minutes. Use a dead-letter queue after N failed receives.
<span class="k-label">Use for</span> job queues between services.
<span class="k-label">Watch out</span> no replay once a message is deleted (use Kafka for that).
</div>
<div class="cheat-card k-edge" markdown="1">
#### ZooKeeper / etcd
Small, strongly consistent stores built on consensus (ZooKeeper's ZAB, etcd's Raft). Clients get
**leases** and **watches**: the basis for leader election, service discovery, configuration and
distributed locks.
<span class="k-label">Use for</span> "exactly one of these should be active".
<span class="k-label">Watch out</span> locks need **fencing tokens**: a paused lock holder can wake up after its lease expired.
</div>
</div>

## Patterns

<div class="cheat-grid" markdown="1">
<div class="cheat-card k-edge" markdown="1">
#### Real-time updates
Clients hold a WebSocket or SSE connection to a gateway; a registry maps user → gateway; services
publish to the right gateway (directly or via pub/sub). Delivery over the socket is best effort:
clients catch up from a cursor after reconnecting. *Chat, live prices, ride tracking.*
</div>
<div class="cheat-card k-queue" markdown="1">
#### Long-running work
Accept the request, store a job, return `202 Accepted` with a job ID; workers process it from a
queue; the client polls or gets a push or webhook when done. Retries need idempotent jobs.
*Video transcoding, reports, imports.*
</div>
<div class="cheat-card k-db" markdown="1">
#### Contention (many writers, one thing)
Make the decision atomic in one place: a conditional update, a unique constraint, a row lock, an
atomic counter in Redis, or a short reservation with a TTL. Queue the buyers if demand is
extreme. *Tickets, inventory, booking, driver assignment.*
</div>
<div class="cheat-card k-cache" markdown="1">
#### Scaling reads
In order: indexes and query fixes, a cache, read replicas, a CDN for anything public, then
denormalised read models. Precompute what's expensive to assemble (feeds, counters). *Anything
read-heavy.*
</div>
<div class="cheat-card k-db" markdown="1">
#### Scaling writes
Shard by a key that spreads writes; batch small writes; buffer bursts in a queue or log; use a
write-optimised store (LSM). For one hot counter, split it into N sub-counters and sum on read.
*Likes, metrics, location updates.*
</div>
<div class="cheat-card k-blob" markdown="1">
#### Large files
Never stream uploads through your app servers: hand out **pre-signed URLs**, upload in parts
(resumable), store metadata separately, process asynchronously on an upload event, and serve
through a CDN. *Photos, video, file sync.*
</div>
<div class="cheat-card k-service" markdown="1">
#### Multi-step processes
A **saga**: local transactions in order, each with a compensating action if a later step fails
(release the stock, void the payment). Publish events reliably with the **transactional
outbox** (write the event row in the same transaction; a relay publishes it). For complex flows,
a workflow engine (Temporal) persists each step.
</div>
<div class="cheat-card k-ext" markdown="1">
#### Idempotency
Every retried operation needs a stable key: an `Idempotency-Key` header, a client-generated
message ID, or a natural key with a unique constraint. Store the key with the result and return
the stored result for repeats. Delivery is at least once; *processing* is made effectively once.
</div>
</div>

## Reliability, security and observability

### Rate limiting algorithms

| Algorithm | How it works | Trade-off |
|---|---|---|
| Fixed window | Count requests per calendar minute | Simple; allows up to 2× the limit around a window boundary |
| Sliding log | Keep each request's timestamp; count those in the last minute | Exact; memory grows with the limit |
| Sliding window counter | Current window's count plus the previous window's, weighted by overlap | A close approximation with two counters (Cloudflare has described using it) |
| Token bucket | Tokens refill at a steady rate up to a capacity; each request spends one | Allows controlled bursts; two numbers of state. Common for APIs (AWS API Gateway throttling uses it) |
| Leaky bucket | Requests queue and drain at a fixed rate | Smooth output, added delay |

Apply limits per API key, user or IP at the gateway; keep the counters in Redis and update them
atomically; return `429 Too Many Requests` with `Retry-After`. The **Distributed rate limiter**
worked design has the full answer, including a tested Lua script.

### Resilience patterns

<div class="cheat-grid" markdown="1">
<div class="cheat-card k-service" markdown="1">
#### Timeouts and retries
Every network call gets a timeout. Retry only idempotent operations, with **exponential backoff
and jitter** and a cap, so a recovering service isn't flattened by synchronised retries.
</div>
<div class="cheat-card k-cache" markdown="1">
#### Circuit breakers and bulkheads
A **circuit breaker** stops calling a failing dependency for a while and fails fast; a
**bulkhead** gives each dependency its own connection or thread pool so one slow dependency can't
use them all up.
</div>
<div class="cheat-card k-queue" markdown="1">
#### Load shedding and degradation
When overloaded, reject low-priority work early (`503` with `Retry-After`) rather than slowing
everything. Degrade gracefully: serve stale cache or a generic page instead of an error.
</div>
<div class="cheat-card k-db" markdown="1">
#### Redundancy
No single points of failure: several instances behind a load balancer, database replicas with
automatic failover, multiple availability zones, and for the highest tiers multiple regions.
Back up, and test restores.
</div>
</div>

### Authentication and authorization

**Authentication** is who you are; **authorization** is what you may do.

<div class="cheat-grid two" markdown="1">
<div class="cheat-card k-edge" markdown="1">
#### OAuth 2.0 and OpenID Connect
OAuth 2.0 lets a **client** act on a user's behalf with an **access token** from an
**authorization server**, which a **resource server** (the API) checks. Pick the grant by client:

- **Authorization code with PKCE**: web apps, mobile apps and single-page apps.
- **Client credentials**: service-to-service, no user involved.
- **Device authorization**: TVs and devices without a keyboard.

The implicit and password grants are discouraged by the OAuth 2.0 Security Best Current Practice
(RFC 9700). **OpenID Connect** adds sign-in on top: an **ID token** (a JWT) describing the user.
</div>
<div class="cheat-card k-edge" markdown="1">
#### Tokens, sessions and keys

- **Sessions:** a random ID in a cookie (`HttpOnly`, `Secure`, `SameSite`), state on the server. Easy to revoke.
- **JWTs:** signed (not encrypted) claims, `header.payload.signature`. Verify signature, `exp`, `iss` and `aud`. Stateless, so hard to revoke: keep access tokens short-lived and use refresh tokens.
- **API keys:** for server-to-server; store only a hash; scope and rotate them.
- **mTLS:** both sides present certificates; common between internal services.
</div>
<div class="cheat-card k-service" markdown="1">
#### Authorization models

- **RBAC:** permissions attach to roles (admin, editor, viewer).
- **ABAC:** rules over attributes (department, region, time of day).
- **ReBAC:** permissions follow relationships ("editor of the folder this doc is in"), the model in Google's Zanzibar paper.

Check authorization on **every object access** on the server, not just in the UI.
</div>
<div class="cheat-card k-cache" markdown="1">
#### OWASP API Security Top 10 (2023)

1. Broken object level authorization
2. Broken authentication
3. Broken object property level authorization
4. Unrestricted resource consumption
5. Broken function level authorization
6. Unrestricted access to sensitive business flows
7. Server-side request forgery
8. Security misconfiguration
9. Improper inventory management
10. Unsafe consumption of APIs
</div>
</div>

**API security habits worth saying out loud:** TLS everywhere; validate input against a schema;
least-privilege credentials; secrets in a secrets manager, never in code; encryption at rest for
sensitive data; rate limits and request size limits; signed webhooks (HMAC with a timestamp);
audit logs for sensitive actions; collect as little personal data as the feature needs.

### Observability: logs, metrics, traces

<div class="cheat-grid" markdown="1">
<div class="cheat-card k-service" markdown="1">
#### Logs
Structured (JSON) events with a request ID and trace ID on every line, so one request can be
followed across services. Great for debugging a specific case; expensive to keep at full volume,
so sample or tier retention.
</div>
<div class="cheat-card k-db" markdown="1">
#### Metrics
Numbers aggregated over time: **counters** (requests, errors), **gauges** (queue depth, memory),
**histograms** (latency distributions, for percentiles). Cheap to store and query: the basis of
dashboards and alerts. Watch percentiles (p50, p99), not just averages.
</div>
<div class="cheat-card k-queue" markdown="1">
#### Distributed traces
A trace follows one request through every service as a tree of **spans** with timings. Context
travels in headers (the W3C `traceparent` header); **OpenTelemetry** is the vendor-neutral
standard for producing logs, metrics and traces.
</div>
<div class="cheat-card k-edge" markdown="1">
#### What to measure
- **RED** for every service: Rate, Errors, Duration.
- **USE** for every resource: Utilization, Saturation, Errors.
- **Four golden signals** (Google SRE book): latency, traffic, errors, saturation.
</div>
</div>

<div class="cheat-grid two" markdown="1">
<div class="cheat-card k-cache" markdown="1">
#### Prometheus
Pulls (**scrapes**) metrics from each service's `/metrics` endpoint over HTTP and stores time
series identified by a name and **labels**. Queried with **PromQL**; **Alertmanager** groups and
routes alerts. Keep label values bounded: a `user_id` label creates a series per user.

```text
# share of requests failing over the last 5 minutes
sum(rate(http_requests_total{status=~"5.."}[5m]))
  / sum(rate(http_requests_total[5m]))

# p99 latency from a histogram
histogram_quantile(0.99,
  sum by (le) (rate(http_request_duration_seconds_bucket[5m])))
```
</div>
<div class="cheat-card k-blob" markdown="1">
#### Grafana dashboards
Grafana draws dashboards and alerts over many data sources (Prometheus for metrics, Loki for
logs, Tempo for traces). A useful service dashboard reads top to bottom:

1. The SLO and error budget left.
2. RED: request rate, error rate, p50 / p99 latency.
3. Saturation: CPU, memory, connection pools, queue depth.
4. Dependencies: latency and errors for each downstream call.

Link panels to logs and traces so an alert leads straight to the failing requests.
</div>
</div>

### SRE: SLIs, SLOs and error budgets

<div class="cheat-grid" markdown="1">
<div class="cheat-card k-service" markdown="1">
#### SLI
A measurement of user experience, usually a ratio: *good events / all events*, e.g. the share of
requests that succeed in under 300 ms.
</div>
<div class="cheat-card k-db" markdown="1">
#### SLO
The target for an SLI over a window: "99.9% of requests succeed in under 300 ms, over 30 days".
Internal, and the thing you alert on.
</div>
<div class="cheat-card k-ext" markdown="1">
#### SLA
A contract with customers, with consequences (credits) when missed. Set looser than the SLO so
you hear about problems before customers are owed anything.
</div>
<div class="cheat-card k-queue" markdown="1">
#### Error budget
1 − SLO: at 99.9% over 30 days, 0.1% of requests may fail, the same as **43.2 minutes** of full
outage. Budget left: ship faster. Budget spent: slow down and fix reliability. Alert on the
**burn rate** (how fast the budget is going), not on every error.
</div>
</div>

Other SRE habits to mention: blameless postmortems, reducing toil through automation, on-call
runbooks, and capacity planning.

## Trade-offs to have ready

| Decision | Option A | Option B |
|---|---|---|
| Consistency | Strong: simpler reasoning, higher latency, less available | Eventual: fast and available, users may see stale data |
| Sync vs async | Request/response: simple, immediate result | Queue and workers: resilient, smooths spikes, harder to debug |
| SQL vs NoSQL | Flexible queries, transactions, constraints | Scale and predictable latency on known access patterns |
| Push vs pull | Push: real time, the server tracks clients | Pull: simple, wasteful, delayed |
| Fan-out on write vs read | Fast reads, expensive for accounts with huge followings | Cheap writes, slower reads; hybrid is common |
| Monolith vs services | Fast to build, one deploy | Independent scaling and teams; network and operational cost |
| Build vs buy | Control, cost at scale | Speed to market; often right for a small team |

**How to say a trade-off:** "I'm choosing X because of requirement R. The cost is Y; if Z turns
out to matter more, I'd switch to W." That sentence is most of the grade.

## Further reading

- [OAuth 2.0](https://oauth.net/2/): the specs, grant types and security guidance in one place.
- [Grafana documentation](https://grafana.com/docs/): dashboards, alerting, Loki and Tempo.
- [Google SRE books](https://sre.google/books/): *Site Reliability Engineering*, *The Site
  Reliability Workbook* and *Building Secure and Reliable Systems*, free to read online.
- The OWASP API Security Top 10 (search for the 2023 edition): each risk with examples and prevention.
