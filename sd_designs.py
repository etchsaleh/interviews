"""Worked system designs: one strong answer per classic prompt, in the order a candidate
would present it (requirements, numbers, entities, API, high-level design, deep dives).

Estimates are computed from the stated assumptions (86,400 s a day). "Real-world" notes only
cite designs their companies have described publicly.
"""

DESIGNS = [
    # ------------------------------------------------------------------ URL shortener
    {
        "id": "url-shortener",
        "title": "URL shortener",
        "subtitle": "TinyURL, bit.ly",
        "level": "Warm-up",
        "prompt": "url-shortener",
        "core": "A read-heavy key-value lookup: generate unique short codes, then serve redirects from cache.",
        "functional": [
            "Create a short link for a long URL, optionally with a custom alias and an expiry.",
            "Visiting the short link redirects to the long URL.",
            "Link owners see click counts (minutes of delay are fine).",
        ],
        "non_functional": [
            "Redirects fast: under ~50 ms at p99 inside our system.",
            "Highly available reads: a dead redirect is a broken email campaign.",
            "Codes are unique and never reused; short (7 characters or fewer).",
            "Scale: 100M new links a month, 100 reads per write.",
        ],
        "out_of_scope": ["Link editing", "Spam and malware scanning (mention it, don't design it)"],
        "estimates": """
| | |
|---|---|
| Writes | 100M / month ÷ 2.6M s ≈ **40 / s** |
| Reads | ×100 ≈ **3,900 / s** average; plan for ~5× peaks |
| Links in 5 years | 100M × 60 = **6 billion** |
| Storage | 6B × ~500 bytes ≈ **3 TB**: one sharded store, or a key-value service |
| Code space | 62⁷ ≈ **3.5 trillion** codes, so 7 base62 characters last for centuries at this rate |
""",
        "entities": [
            ("Link", "code (PK), long_url, owner_id, created_at, expires_at"),
            ("ClickEvent", "code, ts, referrer, country (streamed, aggregated later)"),
        ],
        "api": """POST /v1/links            {long_url, alias?, expires_at?}  → 201 {code, short_url}
GET  /{code}                                              → 302 Location: long_url
GET  /v1/links/{code}/stats                               → {clicks_total, clicks_by_day[]}""",
        "diagram": {
            "cols": 5, "rows": 3.8,
            "nodes": [
                ("client", "Client", "browser / app", "client", 0, 1.1),
                ("gw", "API gateway", "auth, rate limits", "edge", 1, 1.1),
                ("shorten", "Shorten service", "", "service", 2, 0.3),
                ("redirect", "Redirect service", "stateless", "service", 2, 1.9),
                ("counter", "ID allocator", "Redis INCRBY", "cache", 3, 0.3),
                ("db", "Link store", "code → URL", "db", 4, 1.1),
                ("cache", "Cache", "hot codes, LRU", "cache", 3, 1.9),
                ("events", "Click events", "Kafka", "queue", 3, 2.9),
                ("stats", "Stats aggregator", "counts per day", "service", 4, 2.9),
            ],
            "edges": [
                ("client", "gw", "1", {"both": True}),
                ("gw", "shorten", "2"),
                ("shorten", "counter", "3"),
                ("shorten", "db", "4"),
                ("gw", "redirect", "5"),
                ("redirect", "cache", "6"),
                ("cache", "db", "7", {"dash": True}),
                ("redirect", "events", "8", {"dash": True}),
                ("events", "stats", "", {"dash": True}),
            ],
        },
        "flows": [
            ("1–4", "Create", "The shorten service takes the next ID from its leased block (it asks the allocator for 1,000 at a time with `INCRBY`), encodes it in base62, and inserts `code → url`. A custom alias is an insert that fails on a duplicate key."),
            ("5–7", "Redirect", "The redirect service reads the cache; on a miss it reads the store and fills the cache. It answers `302` with the long URL, or `404` / `410` for unknown or expired codes."),
            ("8", "Count", "Each redirect emits a click event asynchronously; an aggregator rolls them up into daily counts. The redirect never waits on analytics."),
        ],
        "deep_dives": [
            ("How do you generate unique short codes?", """
Two good options:

- **Counter + base62:** a global counter guarantees uniqueness with no collision checks. Avoid a
  round trip per link by **leasing ranges** (each server takes 1,000 IDs at once; a crash only
  wastes the rest of a range). Sequential codes are guessable, so if enumeration matters,
  scramble the number with a reversible permutation before encoding.
- **Random 7 characters + insert-if-absent:** no coordination; with billions of codes used out of
  3.5 trillion, collisions are rare and a unique constraint plus a retry handles them.

Hashing the long URL (MD5, then truncate) is the option to argue *against*: truncated hashes
collide, and the same URL from two owners should usually get two codes.
"""),
            ("301 or 302?", """
**301 (permanent)** lets browsers cache the redirect, so repeat clicks never reach you: less load,
but you lose analytics and can't change or expire the link. **302 (temporary)** sends every click
through you. Pick 302 when analytics or expiry matter (they do here), and absorb the load with
the cache and, for extreme hot links, short-lived CDN caching.
"""),
            ("How do you make redirects fast at 20k / s peak?", """
Reads are ~100× writes and highly skewed, so a cache in front of the store does almost all the
work: a few GB of Redis holds the hot set, with LRU eviction. The store is a primary-key lookup,
so a key-value database (DynamoDB, Cassandra) or sharded Postgres keyed by `code` both work. The
redirect service is stateless and scales horizontally behind the load balancer.
"""),
            ("What about expired links and abuse?", """
Store `expires_at` and check it on read (return `410 Gone`); a background job deletes expired
rows lazily. Rate-limit link creation per account and IP at the gateway, and check long URLs
against a malware/phishing list asynchronously, disabling bad links.
"""),
        ],
        "tradeoffs": [
            "Counter-based codes (no collisions, guessable) vs random codes (unguessable, need a uniqueness check).",
            "302 for analytics and expiry vs 301 for less traffic.",
            "Key-value store (simple scaling on a single access pattern) vs relational (familiar, needs sharding past a few TB).",
        ],
        "listen_for": [
            "The read:write ratio drives the design: cache first.",
            "A concrete, collision-free ID scheme and why 7 characters is enough.",
            "Analytics off the hot path.",
        ],
    },
    # ------------------------------------------------------------------ chat
    {
        "id": "chat",
        "title": "Real-time chat",
        "subtitle": "WhatsApp, Messenger",
        "level": "Core",
        "prompt": "chat",
        "core": "Persistent connections for delivery, a durable per-conversation log for history, and a router that finds the recipient's connection.",
        "functional": [
            "Send 1:1 and group messages (groups up to a few hundred members).",
            "Recipients online get messages in real time; offline ones get them on reconnect, plus a push notification.",
            "Sent / delivered / read receipts.",
            "Send photos and videos.",
        ],
        "non_functional": [
            "Delivery under ~500 ms when both sides are online.",
            "No message lost once the server acknowledges it; order preserved within a conversation.",
            "Scale: 500M daily users, 20B messages a day.",
            "Works over flaky mobile networks (reconnects, retries, duplicates).",
        ],
        "out_of_scope": ["Voice and video calls", "Message search"],
        "estimates": """
| | |
|---|---|
| Messages | 20B / day ≈ **230k / s** average, more at peak |
| Concurrent connections | if 1 in 5 daily users is online at peak: **100M sockets**, so thousands of gateway servers |
| Message storage | 20B × ~200 bytes ≈ **4 TB / day** of text (media lives in object storage) |
""",
        "entities": [
            ("Conversation", "conversation_id, type (direct/group), members[]"),
            ("Message", "conversation_id (partition), message_id (time-ordered), sender_id, body / media_ref, sent_at"),
            ("Cursor", "user_id, conversation_id, last_delivered_id, last_read_id"),
            ("Session", "user_id → gateway server and connection id (in Redis, with a TTL)"),
        ],
        "api": """WebSocket (one per device, after authenticating):
  → send     {client_msg_id, conversation_id, body | media_ref}
  ← ack      {client_msg_id, message_id}          # stored: safe to show as "sent"
  ← message  {conversation_id, message_id, sender_id, body}
  → receipt  {conversation_id, message_id, kind: delivered | read}

HTTP:
  GET  /v1/conversations/{id}/messages?after={message_id}&limit=100   # catch-up sync
  POST /v1/media → {upload_url, media_ref}                            # pre-signed upload""",
        "diagram": {
            "cols": 6, "rows": 3.4,
            "nodes": [
                ("a", "Sender", "phone", "client", 0, 0.4),
                ("b", "Recipient", "phone", "client", 0, 2.4),
                ("gw1", "Gateway A", "WebSockets", "service", 1.6, 0.4),
                ("gw2", "Gateway B", "WebSockets", "service", 1.6, 2.4),
                ("chat", "Chat service", "order, persist", "service", 3, 1.4),
                ("sessions", "Session registry", "user → gateway", "cache", 4, 0.4),
                ("store", "Message store", "Cassandra-style", "db", 5, 1.4),
                ("push", "Push service", "APNs / FCM", "ext", 4, 2.4),
            ],
            "edges": [
                ("a", "gw1", "1"),
                ("gw1", "chat", "2"),
                ("chat", "store", "3"),
                ("chat", "sessions", "4"),
                ("chat", "gw2", "5"),
                ("gw2", "b", "6"),
                ("chat", "push", "7", {"dash": True}),
            ],
        },
        "flows": [
            ("1–3", "Send", "The sender's gateway forwards the message to the chat service, which assigns a time-ordered `message_id`, appends it to the conversation's log, and only then acks the sender (dedup on `client_msg_id`, so a retried send isn't stored twice)."),
            ("4–6", "Deliver", "The chat service looks up each recipient's live sessions in the registry and routes the message to those gateways, which push it down the open sockets."),
            ("7", "Offline", "No session (or no delivery receipt within a few seconds): send a push notification. When the app reconnects it pulls everything after its `last_delivered_id`."),
        ],
        "deep_dives": [
            ("How do you know which server a user is connected to?", """
A **session registry**: when a socket opens, the gateway writes `user_id → (gateway_id, conn_id)`
to Redis with a TTL it refreshes by heartbeat. Routing looks the recipient up and sends to that
gateway (directly over RPC, or via a per-gateway topic in a pub/sub layer). A user with three
devices has three entries. If a gateway dies, its entries expire and clients reconnect elsewhere,
then catch up from their cursor, so nothing is lost.
"""),
            ("How do you guarantee ordering and no loss on flaky networks?", """
- **Persist before ack:** the sender only marks a message sent after the server stored it.
- **Idempotent sends:** clients retry with the same `client_msg_id`; the server deduplicates.
- **Order per conversation, not globally:** the store partitions by `conversation_id` and sorts by
  a time-ordered ID (Snowflake-style: timestamp, then machine, then sequence). Clients display by
  that ID, not by arrival time.
- **Catch-up by cursor:** delivery over the socket is best effort; correctness comes from
  `GET messages?after=last_delivered_id` on reconnect.
"""),
            ("Which database for messages, and why?", """
The access pattern is "append to a conversation" and "read the latest N of a conversation": a
wide-column store (Cassandra, ScyllaDB) with partition key `conversation_id` and clustering key
`message_id` fits it exactly and scales writes horizontally. Real world: Discord has described
storing trillions of messages this way, first in Cassandra and later in ScyllaDB. Very busy
conversations can be split into time buckets (`conversation_id, month`) so no partition grows
without bound.
"""),
            ("How do group messages fan out?", """
For groups of a few hundred, fan out on write: one stored message, then route a copy to each
member's live sessions and update per-member cursors lazily. The message is stored once; only
delivery is per member. Very large broadcast channels switch to pull (members fetch the channel
log), the same trade-off as news feeds.
"""),
            ("What about media and end-to-end encryption?", """
Media never goes through the chat path: the client uploads to object storage with a pre-signed
URL and sends a small message containing the reference; recipients download through the CDN.
With end-to-end encryption (WhatsApp uses the Signal protocol), the server only stores and routes
ciphertext, so features like server-side search are off the table: mention it as a trade-off.
"""),
        ],
        "tradeoffs": [
            "WebSockets (true push, stateful servers) vs long polling (simpler, more overhead per message).",
            "Store-then-deliver (durable, a little latency) vs deliver-then-store (faster, can lose messages).",
            "Fan-out on write for small groups vs pull for huge channels.",
        ],
        "listen_for": [
            "Stateful connection layer separated from stateless business logic.",
            "Exactly where a message becomes durable, and how retries avoid duplicates.",
            "Offline delivery by cursor sync, with push only as a nudge.",
        ],
    },
    # ------------------------------------------------------------------ news feed
    {
        "id": "news-feed",
        "title": "News feed",
        "subtitle": "Instagram, Twitter / X",
        "level": "Core",
        "prompt": None,
        "core": "Precompute each user's feed on write, except for accounts with huge followings, which are merged in at read time.",
        "functional": [
            "Post a photo or text.",
            "Follow and unfollow accounts.",
            "See a feed of posts from followed accounts, newest first, with infinite scroll.",
        ],
        "non_functional": [
            "Feed loads in under ~500 ms.",
            "Eventual consistency is fine: a new post may take up to a minute to appear for followers.",
            "Scale: 500M daily users, 100M posts a day, ~10 feed loads per user per day.",
            "Some accounts have tens of millions of followers.",
        ],
        "out_of_scope": ["Ranking by ML (mention where it plugs in)", "Comments and likes"],
        "estimates": """
| | |
|---|---|
| Feed reads | 500M × 10 / day ≈ **58k / s** |
| Posts | 100M / day ≈ **1,200 / s** |
| Fan-out writes | 100M posts × 200 followers on average ≈ **230k feed inserts / s** |
| Feed cache | 500 post IDs × 8 bytes per user ≈ 4 KB; for 500M users **≈ 2 TB** of Redis (cache active users only) |
""",
        "entities": [
            ("Post", "post_id (time-ordered), author_id, caption, media_refs[], created_at"),
            ("Follow", "follower_id, followee_id (indexed both ways)"),
            ("FeedEntry", "user_id → list of post_ids (cache, capped at ~500)"),
        ],
        "api": """POST /v1/posts                         {caption, media_refs[]}   → 201 {post_id}
POST /v1/users/{id}/follow                                       → 204
GET  /v1/feed?cursor={post_id}&limit=20                          → {posts[], next_cursor}""",
        "diagram": {
            "cols": 6.1, "rows": 3.2,
            "nodes": [
                ("client", "Client", "app", "client", 0, 1.4),
                ("gw", "API gateway", "", "edge", 1, 1.4),
                ("media", "Media", "S3 + CDN", "blob", 1, 0.2),
                ("post", "Post service", "", "service", 2.2, 0.4),
                ("posts", "Post store", "+ cache", "db", 2.2, 1.4),
                ("feed", "Feed service", "build a page", "service", 2.2, 2.4),
                ("bus", "Post events", "Kafka", "queue", 3.4, 0.4),
                ("fanout", "Fan-out workers", "skip celebrities", "service", 4.6, 0.4),
                ("graph", "Follow graph", "followers by user", "db", 4.6, 1.4),
                ("feeds", "Feed cache", "Redis lists", "cache", 4.6, 2.4),
            ],
            "edges": [
                ("client", "gw", "", {"both": True}),
                ("client", "media", "", {"dash": True}),
                ("gw", "post", "1"),
                ("post", "posts", "2"),
                ("post", "bus", "3", {"dash": True}),
                ("bus", "fanout", "4", {"dash": True}),
                ("fanout", "graph", "5"),
                ("fanout", "feeds", "6", {"via": [(5.55, 0.4), (5.55, 2.4)], "at": 0.5}),
                ("gw", "feed", "7"),
                ("feed", "feeds", "8"),
                ("feed", "posts", "9"),
            ],
        },
        "flows": [
            ("1–3", "Post", "The client uploads media to object storage first (pre-signed URL), then creates the post. The post service stores it and publishes a `post_created` event."),
            ("4–6", "Fan out", "Workers page through the author's followers and push the post ID onto each follower's feed list (trimmed to ~500). Authors above a follower threshold are skipped."),
            ("7–9", "Read", "The feed service reads the user's cached list, merges in recent posts from the celebrities they follow, then hydrates post IDs into posts with a batch read from the post cache."),
        ],
        "deep_dives": [
            ("Fan-out on write or on read?", """
- **On write (push):** precompute feeds when someone posts. Reads are a single cache lookup,
  which is what users notice; the cost is write amplification.
- **On read (pull):** build the feed when requested by querying every followed account. Cheap
  writes, slow and expensive reads.
- **Hybrid** (what large feeds use; Twitter has described this): push for normal accounts, pull
  for the few accounts with millions of followers, merged at read time. One celebrity post would
  otherwise mean tens of millions of writes.
"""),
            ("How does pagination stay stable while new posts arrive?", """
Cursor pagination by `post_id`: post IDs are time-ordered (Snowflake-style), so "the next 20 older
than this ID" never skips or repeats when new posts are added at the top. Offsets would shift.
"""),
            ("What happens for inactive users and cold caches?", """
Don't maintain feeds for users who haven't opened the app in weeks: skip them during fan-out
(cheaper), and rebuild on their next visit with a pull from the people they follow. The same path
rebuilds any feed lost from the cache.
"""),
            ("Where does ranking go?", """
Candidate generation stays as above (the feed list plus celebrity posts); a ranking service scores
the candidates (recency, affinity, engagement predictions) before the page is returned. Keeping
the two steps separate lets the model change without touching storage.
"""),
        ],
        "tradeoffs": [
            "Push (fast reads, write amplification) vs pull (cheap writes, slow reads) vs hybrid.",
            "Feed cache in memory (fast, costly, rebuildable) vs persisted feed tables.",
            "Strict chronological order vs ranked feed.",
        ],
        "listen_for": [
            "The celebrity problem, named and solved with the hybrid.",
            "Media uploads that bypass the app servers.",
            "Cursor-based pagination.",
        ],
    },
    # ------------------------------------------------------------------ video streaming
    {
        "id": "video",
        "title": "Video upload and streaming",
        "subtitle": "YouTube",
        "level": "Core",
        "prompt": "file-processing",
        "core": "Upload once to object storage, transcode into many small segments at several bitrates, and serve them through a CDN with adaptive bitrate playback.",
        "functional": [
            "Upload videos, including very large files.",
            "Watch videos with quality that adapts to the viewer's connection.",
            "See video metadata (title, channel, views).",
        ],
        "non_functional": [
            "Playback starts in about 2 seconds and doesn't stall.",
            "Uploads are resumable; processing can take minutes.",
            "Videos are never lost once uploaded.",
            "Huge read volume, served worldwide.",
        ],
        "out_of_scope": ["Recommendations", "Comments", "Live streaming"],
        "estimates": """
| | |
|---|---|
| Uploads | YouTube has publicly cited about **500 hours of video uploaded per minute** |
| Storage per video | every rendition (e.g. 240p to 4K) is stored: several times the size of the original |
| Egress | dominated by watching: the reason the CDN, not the origin, serves almost every byte |
""",
        "entities": [
            ("Video", "video_id, owner_id, title, status (uploading/processing/ready/failed), duration, manifest_url"),
            ("Rendition", "video_id, resolution, bitrate, codec, segment prefix in object storage"),
            ("UploadSession", "upload_id, video_id, parts received"),
        ],
        "api": """POST /v1/videos                         {title, size}      → {video_id, upload_id, part_urls[]}
PUT  <pre-signed part URL>             bytes              (direct to object storage, retry per part)
POST /v1/videos/{id}/complete                             → 202 {status: "processing"}
GET  /v1/videos/{id}                                      → {title, status, manifest_url}
GET  <CDN>/videos/{id}/master.m3u8  then  /720p/seg_00042.ts …""",
        "diagram": {
            "cols": 6, "rows": 3.4,
            "nodes": [
                ("creator", "Creator", "", "client", 0, 0.4),
                ("viewer", "Viewer", "player", "client", 0, 2.4),
                ("api", "Video API", "metadata", "service", 1.2, 1.4),
                ("raw", "Raw uploads", "S3 multipart", "blob", 2.4, 0.4),
                ("queue", "Transcode jobs", "queue", "queue", 3.6, 0.4),
                ("workers", "Transcoders", "split, encode", "service", 4.8, 0.4),
                ("segments", "Segments", "renditions", "blob", 4.8, 1.6),
                ("meta", "Video DB", "status, manifests", "db", 2.4, 1.6),
                ("cdn", "CDN", "edge caches", "blob", 2.4, 2.6),
            ],
            "edges": [
                ("creator", "api", "1"),
                ("creator", "raw", "2"),
                ("raw", "queue", "3", {"dash": True}),
                ("queue", "workers", "4", {"dash": True}),
                ("workers", "segments", "5"),
                ("workers", "meta", "6", {"dash": True, "at": 0.4}),
                ("viewer", "api", "7"),
                ("api", "meta", ""),
                ("viewer", "cdn", "8"),
                ("cdn", "segments", "9", {"dash": True}),
            ],
        },
        "flows": [
            ("1–2", "Upload", "The API creates the video record and returns pre-signed URLs for a multipart upload; the client sends parts straight to object storage, retrying only failed parts."),
            ("3–6", "Process", "An upload-complete event queues a job. Workers split the video into chunks, transcode chunks in parallel into each resolution and bitrate, package them as HLS/DASH segments with manifests, and mark the video ready."),
            ("7–9", "Watch", "The player gets the manifest URL, then fetches segments from the nearest CDN edge, which pulls from the origin on a miss. The player picks a rendition per segment from measured bandwidth (adaptive bitrate)."),
        ],
        "deep_dives": [
            ("Why segments and adaptive bitrate?", """
Each rendition is cut into segments of a few seconds. The manifest lists every rendition, and the
player switches between them at segment boundaries as bandwidth changes: start low for a fast
start, climb when the buffer is healthy, drop before it runs dry. Segments are ordinary HTTP
files, so CDNs cache them like any static asset.
"""),
            ("How do you make transcoding fast and reliable?", """
Model it as a DAG of tasks (split → encode each chunk × each rendition → package → thumbnails →
publish), run by workers pulling from a queue. Chunk-level tasks give parallelism (a long video
finishes in roughly the time of one chunk) and cheap retries (a failed chunk re-runs alone). Jobs
are idempotent: outputs go to deterministic paths, so a retry overwrites rather than duplicates.
"""),
            ("How do you handle very large and interrupted uploads?", """
Multipart upload to object storage: the file is sent in parts (on S3, 5 MB to 5 GB each, up to
10,000 parts), each retried on its own, so a dropped connection costs one part, not the whole
file. Track received parts in the upload session so the client can resume.
"""),
            ("How do you count views at this scale?", """
Never increment a database row per view. Emit view events to a stream, aggregate in a stream
processor (counts per video per minute), and write the totals periodically. Show an approximate
count, refreshed every so often.
"""),
        ],
        "tradeoffs": [
            "Transcode every rendition upfront (fast playback) vs on demand for rarely watched videos (less storage).",
            "Shorter segments (faster quality switches, more requests) vs longer segments.",
            "Approximate, delayed view counts vs exact, expensive ones.",
        ],
        "listen_for": [
            "Uploads and playback bypass the app servers (pre-signed URLs, CDN).",
            "Transcoding as an asynchronous, parallel, retryable pipeline.",
            "Adaptive bitrate streaming explained in a sentence.",
        ],
    },
    # ------------------------------------------------------------------ ride hailing
    {
        "id": "ride-hailing",
        "title": "Ride hailing",
        "subtitle": "Uber, Lyft",
        "level": "Core",
        "prompt": None,
        "core": "A fast in-memory geospatial index of driver locations, plus a matching flow that locks a driver so they can't be booked twice.",
        "functional": [
            "Riders enter pickup and destination and see a fare estimate.",
            "Riders request a ride and are matched to a nearby driver.",
            "Drivers accept or decline; both sides see live location until the trip ends.",
        ],
        "non_functional": [
            "Match within seconds; a driver is never assigned two rides at once.",
            "Location updates are frequent and high volume.",
            "Highly available in every city; a regional outage stays regional.",
        ],
        "out_of_scope": ["Payments (assume a payment service)", "Surge pricing details", "Ratings"],
        "estimates": """
| | |
|---|---|
| Location updates | 1M active drivers every 5 s = **200k writes / s**: an in-memory index, not a database row per update |
| Ride requests | far fewer: even 20M rides a day is ≈ **230 / s** |
| Index size | 1M drivers × ~100 bytes ≈ **100 MB**: fits in memory, sharded by region |
""",
        "entities": [
            ("Ride", "ride_id, rider_id, driver_id?, pickup, destination, status, fare_estimate, timestamps"),
            ("DriverLocation", "driver_id → (lat, lng, updated_at, status: available / on_trip) in the geo index"),
            ("Driver", "driver_id, vehicle, status"),
        ],
        "api": """POST /v1/fare-estimates     {pickup, destination}        → {estimate_id, fare, eta}
POST /v1/rides              {estimate_id}                → 201 {ride_id, status: "matching"}
POST /v1/drivers/location   {lat, lng}                   (every few seconds)
POST /v1/rides/{id}/accept  (driver)                     → 200 | 409 already taken
Updates to rider and driver: WebSocket or push notifications""",
        "diagram": {
            "cols": 6, "rows": 3.4,
            "nodes": [
                ("rider", "Rider app", "", "client", 0, 0.4),
                ("driver", "Driver app", "", "client", 0, 2.4),
                ("gw", "API gateway", "", "edge", 1, 1.4),
                ("ride", "Ride service", "trip state", "service", 2.2, 0.4),
                ("match", "Matching", "rank by ETA", "service", 3.4, 1.4),
                ("loc", "Location service", "ingest", "service", 2.2, 2.4),
                ("geo", "Geo index", "Redis GEO / H3", "cache", 4.6, 2.4),
                ("lock", "Driver locks", "SET NX + TTL", "cache", 4.6, 0.4),
                ("db", "Ride DB", "Postgres", "db", 3.4, 0.0),
                ("notify", "Notifications", "push / socket", "ext", 5.0, 1.4),
            ],
            "edges": [
                ("driver", "gw", "1", {"dash": True}),
                ("gw", "loc", ""),
                ("loc", "geo", "2"),
                ("rider", "gw", "3"),
                ("gw", "ride", "4"),
                ("ride", "db", ""),
                ("ride", "match", "5"),
                ("match", "geo", "6"),
                ("match", "lock", "7"),
                ("match", "notify", "8"),
            ],
        },
        "flows": [
            ("1–2", "Track", "Drivers send their location every few seconds; the location service updates the in-memory geo index (and samples the trail to durable storage asynchronously)."),
            ("3–5", "Request", "The ride service creates the ride in `matching` state and asks the matching service for a driver."),
            ("6–8", "Match", "Matching queries available drivers near the pickup, ranks them by ETA, locks the best one, and offers the ride with a ~10 s timeout. On decline or timeout it releases the lock and tries the next driver."),
        ],
        "deep_dives": [
            ("How do you find nearby drivers quickly?", """
Bucket the map into cells and index drivers by cell: **geohash** (Redis GEO commands store points
in a sorted set by geohash and answer radius queries), a **quadtree**, or a hexagonal grid such as
**H3**, which Uber built and open-sourced. A query reads the pickup cell and its neighbours,
filters by `available`, then ranks candidates by road ETA, not straight-line distance. Shard the
index by city or region: queries never cross cities.
"""),
            ("How do you stop a driver from getting two rides?", """
Make assignment a single atomic step. Lock the driver before offering: `SET lock:driver:{id}
{ride_id} NX PX 10000` in Redis succeeds for only one ride, and the TTL frees the driver if
matching crashes. When the driver accepts, commit with a conditional update in the database
(`UPDATE rides SET driver_id = ... WHERE ride_id = ... AND status = 'matching'`) and set the
driver `on_trip`. If either step fails, the next candidate is tried.
"""),
            ("200k location writes a second: what stores them?", """
Only the latest position matters for matching, so keep it in memory (Redis or in-process indexes
in the location service) and overwrite. Stream raw updates through Kafka for consumers that need
history (trip receipts, ETA models, fraud), and persist the trail in batches. A database write
per update would be both slow and pointless.
"""),
            ("How does the trip progress, and what if a phone goes offline?", """
The ride is a state machine (`matching → driver_assigned → arriving → in_progress → completed`,
or `cancelled`) stored in the ride database; every transition is a conditional update from the
expected previous state, so duplicated or late messages can't move it backwards. Clients
reconnect and fetch the current state; nothing depends on a socket staying up.
"""),
        ],
        "tradeoffs": [
            "Offer to one driver at a time (no double booking, slower) vs several at once (faster, needs first-accept-wins).",
            "Geohash (simple, edge effects at cell borders) vs H3 hexagons (uniform neighbours) vs quadtree (adapts to density).",
            "Fresher locations (more writes and battery) vs longer update intervals.",
        ],
        "listen_for": [
            "Separate the high-volume location path from the low-volume ride path.",
            "A real geospatial index, not `SELECT ... ORDER BY distance`.",
            "An explicit answer to double booking.",
        ],
    },
    # ------------------------------------------------------------------ netflix
    {
        "id": "netflix",
        "title": "Streaming service at global scale",
        "subtitle": "Netflix",
        "level": "Stretch",
        "prompt": None,
        "core": "A small catalog watched by everyone: push content into caches inside ISPs ahead of time, and keep the control plane resilient.",
        "functional": [
            "Browse a personalised catalog.",
            "Press play and stream a title in the best quality the connection allows.",
            "Resume where you left off on any device.",
        ],
        "non_functional": [
            "Playback starts fast and rarely rebuffers, at evening peak, worldwide.",
            "The service stays up when a cloud region or a dependency fails.",
            "Licensed content is protected (DRM).",
        ],
        "out_of_scope": ["The recommendation models themselves", "Billing"],
        "estimates": """
| | |
|---|---|
| Catalog | thousands of titles, not billions: every title can be pre-encoded and pre-positioned |
| Traffic | sharply peaked in the evening in each time zone; most bytes are video segments |
| Implication | the hard problem is **delivery**, not storage or upload throughput (contrast with YouTube) |
""",
        "entities": [
            ("Title", "title_id, metadata, available encodes per device profile"),
            ("PlaybackSession", "session_id, user_id, title_id, chosen CDN servers, DRM licence"),
            ("ViewingHistory", "user_id, title_id, position, updated_at"),
        ],
        "api": """GET  /v1/home                                → rows of titles (personalised)
POST /v1/playback/{title_id}                  → {manifest_url, servers[], licence_url}
POST /v1/history  {title_id, position}        (every few seconds while watching)""",
        "diagram": {
            "cols": 6, "rows": 3.6,
            "nodes": [
                ("tv", "Device", "player", "client", 0, 1.4),
                ("edge", "API gateway", "per region", "edge", 1.2, 0.4),
                ("play", "Playback service", "steering, DRM", "service", 2.4, 0.4),
                ("home", "Personalisation", "home rows", "service", 2.4, 1.6),
                ("state", "User data", "history, profiles", "db", 3.6, 1.6),
                ("ocaisp", "CDN in the ISP", "caches near users", "blob", 2.4, 2.8),
                ("origin", "Encoded catalog", "object storage", "blob", 4.8, 2.8),
                ("encode", "Encoding pipeline", "per-title", "service", 4.8, 0.4),
            ],
            "edges": [
                ("tv", "edge", "1"),
                ("edge", "home", ""),
                ("home", "state", ""),
                ("edge", "play", "2"),
                ("tv", "ocaisp", "3", {"both": False}),
                ("encode", "origin", "", {"dash": True}),
                ("origin", "ocaisp", "0", {"dash": True}),
            ],
        },
        "flows": [
            ("0", "Pre-position", "Every day, a fill planner predicts tomorrow's popular titles per region and copies their files from the origin to the CDN servers inside ISPs, during off-peak hours."),
            ("1–2", "Start playback", "The device asks the control plane (running in the cloud) to play a title; the playback service checks entitlement, issues a DRM licence and returns a manifest plus a ranked list of CDN servers that hold the file and are healthy and close."),
            ("3", "Stream", "The player streams segments directly from those servers with adaptive bitrate, switching servers if one degrades."),
        ],
        "deep_dives": [
            ("How is delivery different from YouTube's?", """
With a small catalog you can **push** instead of waiting for misses. Netflix runs its own CDN,
Open Connect, with appliances inside ISPs and exchange points, filled with predicted-popular
content during off-peak windows, so peak-hour traffic stays inside the ISP. The control plane
(browse, playback authorisation, steering) runs in AWS. Say the general principle: when demand is
predictable, prefetch.
"""),
            ("Why encode per title?", """
A cartoon and a grainy action film need very different bitrates for the same visual quality.
Netflix has described per-title (and later per-shot) encoding: analyse each title and pick its
own bitrate ladder, so simple content streams at lower bitrates with no visible loss. Encoding
runs once per title and device profile; it's an offline batch job, unlike UGC transcoding.
"""),
            ("How does the service stay up when things fail?", """
- **Active-active regions:** each user can be served from more than one region; traffic is shifted
  away from a failing one.
- **Fallbacks per dependency:** timeouts, circuit breakers and bulkheads around every call; if
  personalisation is down, show a popular-titles row instead of an error.
- **Test failure on purpose:** Netflix popularised chaos engineering (Chaos Monkey) to prove
  instances and services can die without user impact.
"""),
            ("How do you keep \"continue watching\" in sync?", """
Players post their position every few seconds; writes go to a highly available store keyed by
`(user, title)` with last-write-wins. A few seconds of staleness across devices is acceptable,
so availability wins over strict consistency here.
"""),
        ],
        "tradeoffs": [
            "Run your own CDN (cost and quality control at huge scale) vs a commercial CDN (no hardware, less control).",
            "Pre-positioning (great hit rates, storage at the edge) vs pull-through caching (simpler).",
            "Graceful degradation (stale or generic results) vs failing loudly.",
        ],
        "listen_for": [
            "The control plane / data plane split.",
            "Pre-positioning popular content because demand is predictable.",
            "Concrete resilience patterns, not \"add redundancy\".",
        ],
    },
    # ------------------------------------------------------------------ e-commerce
    {
        "id": "ecommerce",
        "title": "E-commerce checkout",
        "subtitle": "Amazon",
        "level": "Core",
        "prompt": None,
        "core": "Cache-heavy, eventually consistent browsing; strongly consistent inventory and orders, coordinated by a saga.",
        "functional": [
            "Search and browse products; view product pages.",
            "Add to cart; the cart survives across devices.",
            "Check out: reserve stock, take payment, create the order.",
        ],
        "non_functional": [
            "Browsing is fast and always available, even if slightly stale.",
            "Never sell stock you don't have; never charge twice.",
            "Survive flash-sale spikes (10× normal) on a few hot products.",
        ],
        "out_of_scope": ["Shipping logistics", "Seller tools", "Reviews"],
        "estimates": """
| | |
|---|---|
| Reads vs writes | browsing outnumbers checkouts by orders of magnitude: cache and CDN for reads |
| Orders | e.g. 10M orders / day ≈ **120 / s** average, with spikes many times that |
| Hot spot | a flash-sale item: thousands of buyers updating **one** stock counter |
""",
        "entities": [
            ("Product", "product_id, title, price, attributes, image_refs"),
            ("Inventory", "sku, warehouse, available, reserved"),
            ("Cart", "user_id → items[{sku, qty}]"),
            ("Order", "order_id, user_id, items, total, status, payment_id, idempotency_key"),
        ],
        "api": """GET  /v1/search?q=…&cursor=…                    → {products[], next_cursor}
GET  /v1/products/{id}                          → product (cacheable)
PUT  /v1/cart/items/{sku}       {qty}           → cart
POST /v1/checkout               Idempotency-Key: …   → 202 {order_id, status: "pending"}
GET  /v1/orders/{id}                            → {status: pending | confirmed | failed}""",
        "diagram": {
            "cols": 6, "rows": 3.4,
            "nodes": [
                ("client", "Shopper", "web / app", "client", 0, 1.4),
                ("cdn", "CDN", "images, pages", "blob", 1, 0.2),
                ("gw", "API gateway", "", "edge", 1, 1.4),
                ("catalog", "Catalog + search", "Elasticsearch", "service", 2.2, 0.4),
                ("cart", "Cart service", "key-value", "service", 2.2, 2.4),
                ("order", "Order service", "saga", "service", 3.4, 1.4),
                ("inv", "Inventory", "reserve / commit", "db", 4.6, 0.4),
                ("pay", "Payments", "PSP", "ext", 4.6, 2.4),
                ("events", "Order events", "Kafka", "queue", 5.0, 1.4),
            ],
            "edges": [
                ("client", "cdn", "", {"dash": True}),
                ("client", "gw", "", {"both": True}),
                ("gw", "catalog", "1"),
                ("gw", "cart", "2"),
                ("gw", "order", "3"),
                ("order", "inv", "4"),
                ("order", "pay", "5"),
                ("order", "events", "6", {"dash": True}),
            ],
        },
        "flows": [
            ("1–2", "Browse and cart", "Product pages and search come from caches, the CDN and a search index fed from the catalog database. The cart lives in a highly available key-value store."),
            ("3–5", "Checkout", "The order service creates a `pending` order (keyed by the idempotency key), reserves stock for each item with a time limit, then authorises payment."),
            ("6", "Confirm", "On success it commits the reservation, confirms the order and emits an event (email, fulfilment, analytics). On failure it releases the reservation and marks the order failed."),
        ],
        "deep_dives": [
            ("How do you avoid overselling?", """
Keep stock changes atomic in one place. Reserve with a conditional update:
`UPDATE inventory SET available = available - 1, reserved = reserved + 1 WHERE sku = ? AND
available >= 1`: one row changed means you got it. Reservations expire (e.g. 10 minutes) so
abandoned checkouts return stock. For a flash sale on one SKU, put the counter in Redis and use
an atomic decrement (or a Lua script) as the gate, then queue the winners for the normal
checkout.
"""),
            ("Checkout touches three services: how do you keep them consistent?", """
A **saga**: a sequence of local transactions, each with a compensating action (reserve stock ↔
release it; authorise payment ↔ void it). An orchestrator (the order service) records each step
so it can resume after a crash. Distributed transactions (two-phase commit) across services are
the alternative to argue against: they block on failures and couple everything.
"""),
            ("How do you make \"Place order\" safe to retry?", """
The client sends an **idempotency key** with checkout; the order service stores it with the
order (unique constraint) and returns the existing order for a repeat. The payment call passes
its own idempotency key to the payment provider, so a timeout followed by a retry never
charges twice.
"""),
            ("Why can the cart be eventually consistent?", """
Losing an "add to cart" costs a sale, so the cart favours availability: always accept writes,
reconcile later. Amazon's Dynamo paper (2007) used exactly this example. Inventory and payment
are the opposite: correctness beats availability, so they use strongly consistent stores.
"""),
        ],
        "tradeoffs": [
            "Reserve stock at add-to-cart (fair, ties up stock) vs at checkout (more abandoned-cart stock available).",
            "Saga with compensation (available, eventually consistent) vs two-phase commit (consistent, fragile).",
            "Synchronous order confirmation vs `202 Accepted` and polling or a push update.",
        ],
        "listen_for": [
            "Different consistency choices for browsing, cart and inventory, with reasons.",
            "A precise oversell-prevention mechanism.",
            "Idempotency on checkout and payment.",
        ],
    },
    # ------------------------------------------------------------------ rate limiter
    {
        "id": "rate-limiter",
        "title": "Distributed rate limiter",
        "subtitle": "API gateway throttling",
        "level": "Core",
        "prompt": "rate-limiter",
        "core": "A token bucket per client, stored in Redis and updated atomically by a script, checked in the gateway before any work is done.",
        "functional": [
            "Limit each client (API key, user or IP) to a configured rate per endpoint, e.g. 100 requests a minute with short bursts allowed.",
            "Reject with `429 Too Many Requests` and tell the client when to retry.",
            "Rules can change without a deploy.",
        ],
        "non_functional": [
            "Adds at most a millisecond or two per request.",
            "Accurate across hundreds of gateway servers (a client can't multiply its limit by spreading requests).",
            "If the limiter's store fails, the API keeps working.",
        ],
        "out_of_scope": ["DDoS protection at the network edge (mention it's a different layer)"],
        "estimates": """
| | |
|---|---|
| Checks | one per API request: at 1B requests / day ≈ **11.6k / s**, peaks higher |
| State | one small hash per active client × rule: millions of keys, a few hundred MB |
| Latency budget | one Redis round trip in the same data center (well under a millisecond) |
""",
        "entities": [
            ("Rule", "match (client tier, endpoint), capacity, refill_rate"),
            ("Bucket", "key = rl:{client}:{rule} → {tokens, ts} with a TTL"),
        ],
        "api": """Internal: allow(client_id, rule_id, cost=1) → (allowed, remaining, retry_after)

Response headers on every request:
  X-RateLimit-Limit: 100   X-RateLimit-Remaining: 37
On rejection:
  429 Too Many Requests    Retry-After: 2""",
        "diagram": {
            "cols": 5, "rows": 3,
            "nodes": [
                ("client", "API client", "", "client", 0, 1),
                ("gw", "Gateway", "limiter middleware", "edge", 1.3, 1),
                ("redis", "Redis cluster", "buckets, Lua", "cache", 2.6, 2),
                ("rules", "Rules config", "cached locally", "db", 2.6, 0),
                ("api", "API servers", "", "service", 3.9, 1),
            ],
            "edges": [
                ("client", "gw", "1"),
                ("gw", "rules", "", {"dash": True}),
                ("gw", "redis", "2", {"both": True}),
                ("gw", "api", "3"),
            ],
        },
        "flows": [
            ("1", "Request", "The gateway identifies the client (API key, user, or IP) and the matching rule from a locally cached rules table."),
            ("2", "Check", "It runs one atomic script in Redis that refills the client's bucket for the elapsed time, takes a token if there is one, and returns the remaining count."),
            ("3", "Forward or reject", "Allowed requests continue to the API; rejected ones get `429` with `Retry-After`, before any expensive work happens."),
        ],
        "deep_dives": [
            ("Which algorithm, and why?", """
| Algorithm | How | Trade-off |
|---|---|---|
| Fixed window | count per minute bucket | simple; allows 2× the limit across a window boundary |
| Sliding log | store every request timestamp | exact; memory grows with traffic |
| Sliding window counter | weight the previous window's count by overlap | close approximation, two counters (Cloudflare has described using it) |
| **Token bucket** | tokens refill at a rate up to a capacity; a request takes one | allows controlled bursts, two numbers of state; widely used (AWS API Gateway throttling, and Stripe has written about it) |
| Leaky bucket | requests drain from a queue at a fixed rate | smooths output; adds queueing delay |

Token bucket is the usual answer for APIs: bursts are normal for real clients.
"""),
            ("How do you keep the count correct across many gateway servers?", """
Keep the bucket in a shared store and update it **atomically**: a read-then-write from the
gateway would race. A Redis Lua script runs as one step:

```lua
-- KEYS[1] bucket key; ARGV: capacity, refill per second, now (ms), cost
local b = redis.call("HMGET", KEYS[1], "tokens", "ts")
local capacity, rate = tonumber(ARGV[1]), tonumber(ARGV[2])
local now, cost = tonumber(ARGV[3]), tonumber(ARGV[4])
local tokens = tonumber(b[1]) or capacity
local ts = tonumber(b[2]) or now
tokens = math.min(capacity, tokens + (now - ts) / 1000 * rate)
local allowed = 0
if tokens >= cost then tokens = tokens - cost; allowed = 1 end
redis.call("HSET", KEYS[1], "tokens", tokens, "ts", now)
redis.call("PEXPIRE", KEYS[1], math.ceil(capacity / rate * 1000))
return {allowed, math.floor(tokens)}
```

Shard keys across a Redis cluster by client, so one client's bucket always lives on one node.
"""),
            ("What if Redis is slow or down?", """
Decide explicitly: **fail open** (allow requests, maybe with a generous local in-memory limit
per gateway) for most APIs, because an outage of the limiter shouldn't become an outage of the
product; **fail closed** for abuse-sensitive endpoints like login or SMS sending. Put a tight
timeout on the Redis call either way.
"""),
            ("How do clients behave well?", """
Return `Retry-After` and the remaining-quota headers; document limits; clients retry with
exponential backoff and jitter. Different tiers (free, paid) are just different rules.
"""),
        ],
        "tradeoffs": [
            "Central store (accurate, one network hop) vs local counters per server (fast, over-admits by the number of servers).",
            "Fail open (availability) vs fail closed (protection).",
            "Token bucket (bursts) vs leaky bucket (smooth output).",
        ],
        "listen_for": [
            "An algorithm chosen with a reason, and its state in a couple of fields.",
            "Atomic updates (script or transaction), not read-modify-write.",
            "A stated failure policy.",
        ],
    },
    # ------------------------------------------------------------------ notifications
    {
        "id": "notifications",
        "title": "Notification delivery",
        "subtitle": "push, email, SMS, in-app",
        "level": "Core",
        "prompt": "notifications",
        "core": "Accept fast, queue per channel and priority, and let workers deliver with retries, provider rate limits and deduplication.",
        "functional": [
            "Product teams send notifications to users by email, push, SMS or in-app, from templates.",
            "Users' preferences and opt-outs are respected.",
            "Send now or at a scheduled time; see delivery status.",
        ],
        "non_functional": [
            "Urgent messages (one-time codes, security alerts) go out in seconds, even during a marketing blast.",
            "At-least-once delivery without duplicates the user notices.",
            "Handle bursts: a campaign to 50M users in minutes.",
            "Respect each provider's rate limits and survive provider outages.",
        ],
        "out_of_scope": ["Building an email server or SMS gateway (use providers)"],
        "estimates": """
| | |
|---|---|
| Campaign burst | 50M messages in 10 minutes ≈ **83k / s** |
| Transactional | steady and small by comparison, but latency-critical |
| Implication | separate queues so the burst can't delay the one-time codes |
""",
        "entities": [
            ("Notification", "notification_id (idempotency), user_id, template_id, data, channel, priority, send_at, status"),
            ("Preference", "user_id, channel, category, opted_in"),
            ("Device", "user_id, push token, platform"),
        ],
        "api": """POST /v1/notifications   Idempotency-Key: …
  {user_id | segment_id, template_id, data, channels[], priority, send_at?}   → 202 {notification_id}
GET  /v1/notifications/{id}                                                    → {status per channel}""",
        "diagram": {
            "cols": 6, "rows": 3.4,
            "nodes": [
                ("svc", "Product service", "caller", "client", 0, 1.4),
                ("api", "Notification API", "validate, dedupe", "service", 1.2, 1.4),
                ("prefs", "Preferences", "+ templates", "db", 1.2, 0.2),
                ("sched", "Scheduler", "send_at later", "service", 1.2, 2.6),
                ("q", "Queues", "channel × priority", "queue", 2.6, 1.4),
                ("push", "Push workers", "", "service", 3.9, 0.4),
                ("email", "Email workers", "", "service", 3.9, 1.4),
                ("sms", "SMS workers", "", "service", 3.9, 2.4),
                ("prov", "Providers", "APNs, FCM, email, SMS", "ext", 5.1, 1.4),
                ("status", "Status store", "", "db", 2.6, 2.6),
            ],
            "edges": [
                ("svc", "api", "1"),
                ("api", "prefs", "2"),
                ("api", "q", "3"),
                ("api", "sched", "", {"dash": True}),
                ("sched", "q", "", {"dash": True}),
                ("q", "push", ""),
                ("q", "email", "4"),
                ("q", "sms", ""),
                ("push", "prov", ""),
                ("email", "prov", "5"),
                ("sms", "prov", ""),
                ("sms", "status", "6", {"dash": True}),
            ],
        },
        "flows": [
            ("1–3", "Accept", "The API deduplicates on the idempotency key, checks preferences, renders the template, and enqueues one message per channel on a queue for that priority (scheduled sends wait in the scheduler)."),
            ("4–5", "Deliver", "Channel workers send through the provider, within that provider's rate limits, retrying transient errors with backoff."),
            ("6", "Record", "Workers record each attempt's outcome. Hard failures (invalid token, bounced address) update the user's devices and contacts; repeated failures go to a dead-letter queue."),
        ],
        "deep_dives": [
            ("How do urgent messages beat a marketing blast?", """
Separate queues (or Kafka topics) per priority and channel, with workers reserved for the high
priority ones. A campaign can fill the bulk queue for an hour while one-time codes flow through
an almost empty one. Rate-limit bulk sends per provider so they never use up the shared quota.
"""),
            ("At-least-once without duplicates?", """
Queues redeliver after timeouts, so the same message can reach a worker twice. Make delivery
idempotent: before sending, `SET sent:{notification_id}:{channel} 1 NX EX 86400` in Redis (or a
unique row); if it already exists, skip. Some duplicates are still possible if a worker crashes
between sending and recording, so accept "at least once, rarely twice" and say so.
"""),
            ("What about campaigns to millions of users?", """
Don't enqueue 50M messages from one request. Store the campaign, then have a fan-out job page
through the segment and enqueue in batches, checking preferences per user. That makes it
resumable and lets you throttle the rate.
"""),
            ("What happens when a provider is down?", """
Retries with exponential backoff and jitter, a circuit breaker per provider so workers stop
hammering a failing one, and a secondary provider for critical channels (a second SMS vendor).
Messages that exhaust retries land in a dead-letter queue for inspection and replay.
"""),
        ],
        "tradeoffs": [
            "One queue (simple) vs per-priority queues (isolation).",
            "Strict dedup (extra store write per message) vs tolerating rare duplicates.",
            "One provider per channel (simple) vs failover providers (resilience, more integration work).",
        ],
        "listen_for": [
            "Priority isolation, explained with the one-time-code example.",
            "Idempotency keys at the API and dedup at delivery.",
            "Provider rate limits and failure handling.",
        ],
    },
    # ------------------------------------------------------------------ file storage
    {
        "id": "file-storage",
        "title": "Cloud file storage and sync",
        "subtitle": "Google Drive, Dropbox",
        "level": "Core",
        "prompt": None,
        "core": "Split files into content-addressed chunks in object storage; keep file versions and chunk lists in a strongly consistent metadata store; sync devices by change notifications.",
        "functional": [
            "Upload and download files of any size.",
            "Changes sync automatically to the user's other devices.",
            "Share files and folders with view or edit permission; keep version history.",
        ],
        "non_functional": [
            "Never lose a file (very high durability).",
            "Sync quickly and only transfer what changed.",
            "Metadata is strongly consistent: two devices never silently overwrite each other.",
        ],
        "out_of_scope": ["Real-time collaborative editing (Google Docs is a different problem)", "Search inside files"],
        "estimates": """
| | |
|---|---|
| Users | e.g. 50M daily users with a few GB each: **petabytes** of chunks, all in object storage |
| Chunking | Dropbox has described 4 MB blocks; a 1 GB file is 256 chunks |
| Savings | editing 1 MB in a 1 GB file uploads one or two chunks, not the whole file |
""",
        "entities": [
            ("File", "file_id, owner_id, parent_folder_id, name, latest_version"),
            ("FileVersion", "file_id, version, chunk_hashes[], size, modified_by, created_at"),
            ("Chunk", "hash (SHA-256) → object storage key, size, ref_count"),
            ("Share", "resource_id, grantee, role (viewer / editor)"),
        ],
        "api": """POST /v1/files/{id}/uploads      {chunk_hashes[]}          → {missing: [{hash, upload_url}]}
PUT  <pre-signed URL>            chunk bytes
POST /v1/files/{id}/versions     {base_version, chunk_hashes[]} → 201 {version} | 409 conflict
GET  /v1/changes?cursor=…                                   → {changes[], cursor}   (long poll)
GET  /v1/files/{id}/content                                 → chunk URLs""",
        "diagram": {
            "cols": 6, "rows": 3.4,
            "nodes": [
                ("dev1", "Laptop", "sync client", "client", 0, 0.3),
                ("dev2", "Phone", "sync client", "client", 0, 2.5),
                ("api", "Metadata API", "", "service", 1.4, 0.3),
                ("meta", "Metadata DB", "files, versions, ACLs", "db", 2.8, 0.3),
                ("log", "Change log", "per namespace", "queue", 4.2, 0.3),
                ("notify", "Change feed", "long poll", "service", 4.2, 1.4),
                ("blocks", "Chunk storage", "S3, by hash", "blob", 2.8, 2.5),
            ],
            "edges": [
                ("dev1", "api", "1"),
                ("dev1", "blocks", "2", {"at": 0.62}),
                ("api", "meta", "3"),
                ("meta", "log", "4", {"dash": True}),
                ("log", "notify", "", {"dash": True}),
                ("notify", "dev2", "5", {"dash": True, "at": 0.25}),
                ("dev2", "blocks", "6"),
            ],
        },
        "flows": [
            ("1–2", "Upload changes", "The client splits the file into chunks and hashes them, asks which hashes the server lacks, and uploads only those, directly to object storage."),
            ("3–4", "Commit", "It then commits a new version listing all chunk hashes, conditional on the version it started from; the metadata change is appended to the namespace's change log."),
            ("5–6", "Sync", "Other devices hold a long poll on the change feed; when it returns they fetch the new version's chunk list and download only the chunks they don't already have."),
        ],
        "deep_dives": [
            ("Why chunk and hash?", """
Content-addressed chunks give **resumable transfers** (per chunk), **delta sync** (only changed
chunks move) and **deduplication** (two identical chunks, in one account or across versions, are
stored once). Fixed-size chunks are simple; content-defined chunking (boundaries chosen by a
rolling hash) keeps unchanged chunks aligned when bytes are inserted near the start of a file.
"""),
            ("What if two devices edit the same file offline?", """
Commits are conditional: "create version 8 based on version 7". The second device's commit fails
with `409` because the base moved. Don't merge binary files automatically; keep both, saving one
as a conflicted copy, which is what Dropbox does. Optimistic concurrency fits: conflicts are rare.
"""),
            ("How do you get very high durability?", """
Object storage does the heavy lifting: S3 is designed for 99.999999999% (eleven nines)
durability by storing data redundantly across devices and facilities. Chunks are immutable, so
replication is easy; deletes are lazy (reference counts plus a garbage collector, after a grace
period for version history). Back up the metadata database separately: without it, chunks are
unlabelled bytes.
"""),
            ("How do you model sharing and permissions?", """
An ACL table on folders and files (grantee, role), inherited down the folder tree. Check
permission on every metadata call and only then hand out short-lived pre-signed chunk URLs. Cache
resolved permissions per user and folder, and invalidate on share changes.
"""),
        ],
        "tradeoffs": [
            "Fixed-size chunks (simple) vs content-defined chunks (better dedup after inserts).",
            "Long polling (simple, works through proxies) vs WebSockets for change notifications.",
            "Keep every version (user-friendly, storage cost) vs version limits and retention windows.",
        ],
        "listen_for": [
            "Data and metadata stored separately, with different consistency needs.",
            "Chunk-level upload, resume and dedup.",
            "A concrete conflict strategy.",
        ],
    },
    # ------------------------------------------------------------------ job scheduler
    {
        "id": "job-scheduler",
        "title": "Distributed job scheduler",
        "subtitle": "cron at scale, delayed tasks",
        "level": "Core",
        "prompt": "job-scheduler",
        "core": "Durable job records indexed by run time, claimed with row locks or leases, executed by a worker pool that retries idempotent jobs.",
        "functional": [
            "Schedule a job to run once at a time, or on a cron schedule.",
            "Jobs run on a pool of workers; failures retry with backoff.",
            "See status and history; cancel jobs.",
        ],
        "non_functional": [
            "No scheduled job is ever skipped; jobs start within a couple of seconds of their time.",
            "At-least-once execution (jobs must be idempotent).",
            "Scale to millions of executions a day; scheduler and workers scale independently.",
        ],
        "out_of_scope": ["Multi-step workflow orchestration (mention Temporal-style engines)"],
        "estimates": """
| | |
|---|---|
| Executions | 10M / day ≈ **116 / s** average, with spikes at round hours (cron loves `0 * * * *`) |
| Due-job polling | one indexed query a second per shard is cheap |
| History | 10M rows / day: partition by day and expire |
""",
        "entities": [
            ("Job", "job_id, owner, payload, schedule (cron or one-off), retry_policy, enabled"),
            ("Execution", "execution_id, job_id, run_at, status (scheduled/running/succeeded/failed), attempt, lease_until, worker_id"),
        ],
        "api": """POST   /v1/jobs   {payload, run_at | cron, retry_policy}   → 201 {job_id}
GET    /v1/jobs/{id}/executions?cursor=…                  → history
DELETE /v1/jobs/{id}                                       → 204 (cancels future runs)""",
        "diagram": {
            "cols": 5, "rows": 3,
            "nodes": [
                ("client", "Job owner", "service or user", "client", 0, 1),
                ("api", "Jobs API", "", "service", 1.1, 1),
                ("db", "Jobs DB", "index on run_at", "db", 2.3, 1),
                ("sched", "Schedulers", "one per shard", "service", 2.3, 0),
                ("q", "Ready queue", "", "queue", 3.5, 0),
                ("workers", "Workers", "heartbeats", "service", 3.5, 2),
            ],
            "edges": [
                ("client", "api", "1"),
                ("api", "db", "2"),
                ("sched", "db", "3", {"both": True}),
                ("sched", "q", "4"),
                ("q", "workers", "5"),
                ("workers", "db", "6"),
            ],
        },
        "flows": [
            ("1–2", "Schedule", "The API stores the job and its next execution row with `run_at`."),
            ("3–4", "Dispatch", "Each scheduler shard repeatedly claims due executions (`run_at <= now`, status scheduled), marks them queued, and pushes them to the ready queue."),
            ("5–6", "Run", "Workers take jobs, run them, and record the result. Failures schedule a retry at `now + backoff`; for cron jobs, completion creates the next execution."),
        ],
        "deep_dives": [
            ("How do several schedulers avoid running the same job twice?", """
Claim rows atomically. In Postgres:

```sql
UPDATE executions SET status = 'queued', claimed_at = now()
WHERE execution_id IN (
  SELECT execution_id FROM executions
  WHERE status = 'scheduled' AND run_at <= now()
  ORDER BY run_at LIMIT 500
  FOR UPDATE SKIP LOCKED)
RETURNING execution_id, job_id;
```

`SKIP LOCKED` lets many schedulers poll concurrently without blocking or double-claiming. At
larger scale, shard executions by job ID and give each shard one active scheduler (a lease in
etcd or ZooKeeper).
"""),
            ("What if a worker dies mid-job?", """
Workers hold a **lease** (`lease_until`, extended by heartbeat) or rely on the queue's visibility
timeout. If the lease expires, the execution is re-queued. That's why execution is at-least-once
and jobs must be idempotent (dedupe by `execution_id` in whatever the job writes).
"""),
            ("How do you hit the exact second at high volume?", """
Two tiers: a periodic loader moves executions due in the next minute from the database into an
in-memory structure (a Redis sorted set scored by timestamp, or a timing wheel), and a tight loop
pops what's due every few hundred milliseconds. The database stays the source of truth.
"""),
            ("What about multi-step jobs?", """
When a job is a workflow (charge, then ship, then email, with retries and timeouts per step),
use a workflow engine that persists each step's state: Uber built Cadence for this, and its
creators later forked it as Temporal; Airflow covers batch data pipelines.
"""),
        ],
        "tradeoffs": [
            "Database polling (simple, durable) vs in-memory timers (precise, must be rebuilt after crashes).",
            "At-least-once with idempotent jobs vs trying for exactly-once (not achievable end to end).",
            "Push to workers (scheduler tracks capacity) vs workers pull from a queue (natural back-pressure).",
        ],
        "listen_for": [
            "A specific claiming mechanism (SKIP LOCKED, leases, or sharding with a leader).",
            "Worker failure handled by leases or visibility timeouts.",
            "Idempotency as the contract for job authors.",
        ],
    },
    # ------------------------------------------------------------------ payments
    {
        "id": "payments",
        "title": "Payment processing",
        "subtitle": "Stripe-style payments API",
        "level": "Stretch",
        "prompt": "webhooks",
        "core": "Idempotent APIs, a payment state machine, a double-entry ledger, and the outbox pattern so every state change reliably produces events and webhooks.",
        "functional": [
            "Merchants create payments that charge a customer's card, and issue refunds.",
            "Merchants get payment status by API and by webhook.",
            "Money movements are recorded for balances, payouts and reconciliation.",
        ],
        "non_functional": [
            "Never charge twice, never lose a payment: correctness over latency.",
            "Every movement is auditable and reconciles with the card networks' and banks' records.",
            "Card data handled under PCI DSS, with as little of the system in scope as possible.",
            "Highly available API; external providers can be slow or fail.",
        ],
        "out_of_scope": ["Fraud models (mention where they plug in)", "Payouts to merchant bank accounts in detail"],
        "estimates": """
| | |
|---|---|
| Volume | e.g. 100M payments / day ≈ **1,200 / s** average, a few times that at peak |
| Ledger | each payment writes several balanced entries: billions of rows a year, append-only |
| Latency | dominated by the card network round trip (hundreds of ms), not our services |
""",
        "entities": [
            ("Payment", "payment_id, merchant_id, amount, currency, status, idempotency_key, provider_ref"),
            ("LedgerEntry", "entry_id, transaction_id, account, debit / credit, amount, currency, created_at"),
            ("Event (outbox)", "event_id, type, payload, created_at, published_at"),
            ("WebhookEndpoint", "merchant_id, url, secret, enabled_events"),
        ],
        "api": """POST /v1/payments    Idempotency-Key: 5f1c…
  {amount: 2000, currency: "usd", payment_method: "pm_…"}   → 200 {id, status: "succeeded" | "requires_action" | "failed"}
POST /v1/refunds     Idempotency-Key: …   {payment_id, amount?}
GET  /v1/payments/{id}
Webhook → merchant:  POST <their URL>  {type: "payment.succeeded", data}  + signature header""",
        "diagram": {
            "cols": 5.8, "rows": 3.4,
            "nodes": [
                ("merchant", "Merchant server", "", "client", 0, 1.4),
                ("api", "Payments API", "idempotency", "edge", 1.2, 1.4),
                ("vault", "Card vault", "tokenisation, PCI", "db", 1.2, 0.2),
                ("pay", "Payment service", "state machine", "service", 2.4, 1.4),
                ("psp", "Card networks", "acquirer / PSP", "ext", 3.6, 0.2),
                ("db", "Payments DB", "payments, ledger, outbox", "db", 3.6, 1.4),
                ("recon", "Reconciliation", "settlement files", "service", 4.8, 1.4),
                ("relay", "Outbox relay", "", "service", 3.6, 2.6),
                ("bus", "Events", "Kafka", "queue", 2.4, 2.6),
                ("hooks", "Webhook sender", "retries, signing", "service", 1.2, 2.6),
            ],
            "edges": [
                ("merchant", "api", "1"),
                ("api", "pay", "2"),
                ("pay", "vault", "", {"dash": True}),
                ("pay", "psp", "3", {"both": True}),
                ("pay", "db", "4"),
                ("db", "relay", "5", {"dash": True}),
                ("relay", "bus", "", {"dash": True}),
                ("bus", "hooks", "", {"dash": True}),
                ("hooks", "merchant", "6", {"dash": True}),
                ("recon", "db", "", {"dash": True}),
            ],
        },
        "flows": [
            ("1–2", "Request", "The API looks up the idempotency key: a repeat returns the stored response. Otherwise it records the key as in progress and hands the payment to the payment service."),
            ("3–4", "Charge", "The service calls the card network through the provider with a card token (raw card numbers live only in the vault), then in **one database transaction** updates the payment's state, writes balanced ledger entries and writes an event row to the outbox."),
            ("5–6", "Notify", "A relay publishes outbox rows to the event stream; the webhook sender signs and delivers them to the merchant, retrying with backoff for days."),
        ],
        "deep_dives": [
            ("How do idempotency keys work exactly?", """
Stripe's API takes an `Idempotency-Key` header. The server stores `(merchant, key) → request
hash, status, response`. A new key: insert it (unique constraint), process, save the response. A
repeat with the same body: return the saved response. Same key, different body: reject with an
error. A repeat while the first is still in flight: return a conflict so the client retries
later. Keys expire after a retention period (Stripe documents 24 hours).
"""),
            ("The provider timed out. Did the charge happen?", """
You don't know, so don't blindly retry with a new request. Mark the payment `unknown`, retry the
**same** request with the provider's idempotency key, or query the provider for the status, and
let a background job resolve stragglers. Reconciliation against the provider's settlement files
catches anything still mismatched.
"""),
            ("Why a double-entry ledger?", """
Every movement is a transaction of entries that sum to zero (debit the customer's
receivable, credit the merchant's balance and the fee account). Entries are append-only:
corrections are new entries, never updates. Balances are sums, so they're auditable and
reproducible, and an imbalance is detectable immediately.
"""),
            ("How do you never miss a webhook?", """
The **transactional outbox**: write the event in the same transaction as the state change, so
either both happen or neither does; a relay publishes unpublished rows and marks them. Webhooks
are at-least-once, signed (HMAC with the endpoint's secret and a timestamp), retried with
exponential backoff, and carry an event ID so merchants can deduplicate.
"""),
            ("How do you keep PCI scope small?", """
Card numbers go from the customer's browser straight to a tokenisation service (the vault), which
returns a token; everything else, including the merchant's servers, only sees tokens. Only the
vault and the code that talks to the card networks are in the strictest compliance scope.
"""),
        ],
        "tradeoffs": [
            "Synchronous result (simple for merchants) vs async with webhooks (needed for 3-D Secure and slow methods).",
            "Strong consistency in one database (simple, scale by sharding merchants) vs distributed transactions (avoid).",
            "Outbox relay (reliable, a little latency) vs publishing directly from the request (can lose events).",
        ],
        "listen_for": [
            "Idempotency at the API and towards providers, including the unknown-outcome case.",
            "A ledger, not a mutable balance column.",
            "The outbox pattern for events.",
        ],
    },
]
