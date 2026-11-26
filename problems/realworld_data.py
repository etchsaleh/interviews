"""Real-world data-wrangling problems: nested JSON, layered config, and a sales report.

Same conventions as `problems/realworld.py`: grounded scenarios, multi-part, script tests,
and at least one input per problem big enough that the obvious O(n²) approach is too slow.
"""
from problems.multipart import T


# ===================================================================== JSON normalize
JSON_SOLUTION = r'''import csv
import io
import json


def _is_scalar(value) -> bool:
    return not isinstance(value, (dict, list))


def flatten(record: dict) -> dict:
    flat = {}

    def walk(value, path):
        if isinstance(value, dict) and value:
            for key, child in value.items():
                walk(child, f"{path}.{key}")
        elif isinstance(value, list) and not all(map(_is_scalar, value)):
            for index, child in enumerate(value):
                walk(child, f"{path}.{index}")
        else:                       # scalar, list of scalars, or empty dict
            flat[path] = value

    for key, value in record.items():
        walk(value, key)
    return flat


def to_rows(records: list[dict], columns: list[str] | None = None) -> list[list]:
    flats = [flatten(record) for record in records]
    if columns is None:
        columns = list(dict.fromkeys(key for flat in flats for key in flat))
    return [list(columns)] + [[flat.get(column) for column in columns] for flat in flats]


def _cell(value) -> str:
    if value is None:
        return ""
    if isinstance(value, str):
        return value
    return json.dumps(value)


def to_csv(records: list[dict], columns: list[str] | None = None) -> str:
    header, *rows = to_rows(records, columns)
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(header)
    writer.writerows([_cell(value) for value in row] for row in rows)
    return out.getvalue()


class _Branch(dict):
    """An interior node built from key segments. A leaf value may itself be a dict, like {}."""


def _is_index(segment: str) -> bool:
    return segment.isascii() and segment.isdigit()


def _build(node):
    if not isinstance(node, _Branch):
        return node
    indexes = [_is_index(key) for key in node]
    if all(indexes):
        by_index = {int(key): child for key, child in node.items()}
        if sorted(by_index) != list(range(len(node))):
            raise ValueError(f"list indexes must be 0..n-1, got {sorted(node)}")
        return [_build(by_index[i]) for i in range(len(node))]
    if any(indexes):
        raise ValueError(f"list indexes mixed with field names: {list(node)}")
    return {key: _build(child) for key, child in node.items()}


def unflatten(flat: dict) -> dict:
    root = _Branch()
    for key, value in flat.items():
        *parents, last = key.split(".")
        if "" in parents or not last:
            raise ValueError(f"empty segment in {key!r}")
        node = root
        for part in parents:
            node = node.setdefault(part, _Branch())
            if not isinstance(node, _Branch):
                raise ValueError(f"{key!r} conflicts with a value at one of its prefixes")
        if last in node:
            raise ValueError(f"{key!r} conflicts with a longer key")
        node[last] = value
    return {key: _build(child) for key, child in root.items()}   # the root is always a dict
'''

SHIPMENT = {
    "id": "SH-1001",
    "status": "in_transit",
    "origin": {"city": "Rotterdam", "geo": {"lat": 51.92, "lon": 4.48}},
    "tags": ["fragile", "cold-chain"],
    "items": [{"sku": "PAL-01", "qty": 2}, {"sku": "PAL-07", "qty": 1}],
    "carrier": None,
}
SHIPMENT_FLAT = [
    ["id", "SH-1001"], ["status", "in_transit"], ["origin.city", "Rotterdam"],
    ["origin.geo.lat", 51.92], ["origin.geo.lon", 4.48], ["tags", ["fragile", "cold-chain"]],
    ["items.0.sku", "PAL-01"], ["items.0.qty", 2], ["items.1.sku", "PAL-07"], ["items.1.qty", 1],
    ["carrier", None],
]
ODD_RECORD = {"a": [], "b": {}, "c": [[1, 2], [3]], "d": [1, {"x": None}], "e": {"f": {"g": {}}},
              "h": [True, None, 2.5]}

JSON_NORMALIZE = {
    "id": "rw-json-normalize",
    "title": "Normalize Nested API Records",
    "difficulty": "Medium",
    "category": "Real-world",
    "tags": ["JSON", "CSV", "recursion", "data cleaning"],
    "entry": "flatten",
    "mode": "script",
    "target_minutes": 40,
    "timeout": 25,
    "description": """
A freight-forwarding client tracks its shipments through a carrier's REST API. The
operations team lives in Excel and wants a nightly CSV of every shipment. The API returns
nested JSON, and different shipments carry different fields:

```python
{"id": "SH-1001", "status": "in_transit",
 "origin": {"city": "Rotterdam", "geo": {"lat": 51.92, "lon": 4.48}},
 "tags": ["fragile", "cold-chain"],
 "items": [{"sku": "PAL-01", "qty": 2}, {"sku": "PAL-07", "qty": 1}],
 "carrier": None}
```

Field names never contain a `.`. Values are dicts, lists, strings, numbers, booleans or `None`.
""",
    "parts": [
        {
            "title": "Flatten one record",
            "description": """
```python
def flatten(record: dict) -> dict: ...
# flatten(shipment above) ->
# {"id": "SH-1001", "status": "in_transit", "origin.city": "Rotterdam",
#  "origin.geo.lat": 51.92, "origin.geo.lon": 4.48, "tags": ["fragile", "cold-chain"],
#  "items.0.sku": "PAL-01", "items.0.qty": 2, "items.1.sku": "PAL-07", "items.1.qty": 1,
#  "carrier": None}
```

- Nested dicts become dotted keys (`"origin.geo.lat"`).
- A list whose elements are all scalars (not dict, not list) is kept **as a list** under its
  key. An empty list counts as a list of scalars.
- Any other list is indexed by position (`"items.0"`, `"items.1"`), and each element is
  flattened further (a list of scalars inside it is kept as a list, as above).
- An empty dict is kept as the value `{}` so the field doesn't disappear.
- Keys appear in depth-first order: the record's own order, children before the next key.
- Don't modify the input. A shipment can have tens of thousands of items.
""",
        },
        {
            "title": "Rows and CSV for Excel",
            "description": """
```python
def to_rows(records: list[dict], columns: list[str] | None = None) -> list[list]: ...
# to_rows([{"id": "A", "origin": {"city": "Rotterdam"}}, {"id": "B", "weight_kg": 410}])
# -> [["id", "origin.city", "weight_kg"], ["A", "Rotterdam", None], ["B", None, 410]]

def to_csv(records: list[dict], columns: list[str] | None = None) -> str: ...
# -> 'id,origin.city,weight_kg\\nA,Rotterdam,\\nB,,410\\n'
```

**`to_rows`**: flatten each record. The first row is the header.

- Without `columns`, the columns are the union of all flattened keys in **first-seen order**
  (record by record, key by key).
- With `columns`, use exactly those, in that order: other keys are dropped, and a column no
  record has is all `None`.
- A record missing a column gets `None` in that cell. Values are left as they are.

**`to_csv`**: the same table as CSV text, written with `csv.writer` (minimal quoting: a cell
with a comma, a quote or a newline gets quoted). Every line ends with `\\n`.

- `None` is an empty cell; a string is written as is.
- Anything else is written as `json.dumps(value)`: `True` → `true`, `2.5` → `2.5`,
  `["fragile", "cold-chain"]` → `["fragile", "cold-chain"]`, `{}` → `{}`.
""",
        },
        {
            "title": "Unflatten",
            "description": """
The client edits the CSV and wants it back as JSON for the API.

```python
def unflatten(flat: dict) -> dict: ...
# unflatten({"id": 7, "items.1.sku": "B", "items.0.sku": "A"})
# -> {"id": 7, "items": [{"sku": "A"}, {"sku": "B"}]}
```

- Split keys on `.` and rebuild the nesting. Values are placed as they are (a list or `{}`
  value stays a leaf).
- Below the root, a node whose child segments are **all** ASCII digits becomes a list, ordered
  by the integer value. The indexes must be exactly `0..n-1`. The root is always a dict, even
  if its keys are digits.
- Dict keys keep first-seen order.
- Raise `ValueError` for input that can't be rebuilt:
  - a key that is also a prefix of another key (`"a"` and `"a.b"`, in either order);
  - list indexes with a gap (`"x.0"`, `"x.2"`), or digits mixed with names under one node;
  - an empty segment (`"a..b"`, a leading or trailing `.`).
- `unflatten(flatten(r)) == r` for any record without digit-only field names.
""",
        },
    ],
    "discussion": [
        "A field is a dict in some records and a string in others (`\"origin\": \"RTM\"`). What does your CSV look like, and what would you tell the client?",
        "The digit rule means a dict keyed by years (`{\"2025\": ...}`) comes back as a list. How would you make the round trip lossless?",
        "The nightly export grows to 5 million shipments. How do you produce the CSV without holding everything in memory, given that you need the column union first?",
        "Excel mangles some cells (leading zeros, long IDs, dates). What would you do about it?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference) §6, §15, §19.

- `isinstance(v, dict)` / `isinstance(v, list)` decides how to recurse; `all(...)` over a list checks its elements.
- `dict.fromkeys(iterable)` keeps the first occurrence of each key in order: an ordered set.
- `csv.writer(io.StringIO(), lineterminator="\\n")` does the quoting for you; `writer.writerows(...)` takes any iterable of rows.
- `json.dumps(value)` turns `True` into `true` and lists into JSON text.
- `str.isdigit()`, `str.split(".")` and `*parents, last = parts` for rebuilding the nesting; `raise ValueError(...)` for bad input.
""",
    "starter": '''def flatten(record: dict) -> dict:
    pass
''',
    "solution": JSON_SOLUTION,
    "editorial": [
        """
**Idea:** a small recursive walk that carries the dotted path so far and decides, per value,
whether it is a leaf or something to descend into.

**Steps:** for each top-level key, call `walk(value, key)`. A non-empty dict recurses with
`f"{path}.{key}"`. A list recurses with `f"{path}.{i}"` only if some element is a dict or a
list; otherwise it is a leaf. Everything else (scalars, `[]`, `{}`) is stored at `path`.

**Complexity:** O(total size of the record), with one shared output dict.

**Pitfalls:** building results by merging dicts at every level (`{**out, **sub}`), which
copies the growing dict once per item and times out on 20,000 items; dropping `{}` and `[]`;
indexing a list of scalars; treating a list of lists as scalars.
""",
        """
**Idea:** flatten once per record, take an ordered union of keys, then read each row with
`.get`. Let the `csv` module do the quoting.

**Steps:** `flats = [flatten(r) for r in records]`. Columns are `columns` if given, else
`list(dict.fromkeys(k for f in flats for k in f))`. Rows are
`[f.get(c) for c in columns]`. For CSV, map each cell (`None` → `""`, `str` as is, anything
else `json.dumps`), then `csv.writer(buf, lineterminator="\\n")`.

**Complexity:** O(records × columns) for the table, plus O(total keys) for the union.

**Pitfalls:** `set()` for the union loses first-seen order; `",".join(...)` breaks on a comma,
a quote or a newline in a description; the default `\\r\\n` line ending; writing `True` and
`None` with `str()`.
""",
        """
**Idea:** build a tree of interior nodes from the key segments, then convert it: nodes whose
children are all digits become lists, everything else stays a dict.

**Steps:** mark interior nodes with their own type (e.g. a `dict` subclass) so a leaf value of
`{}` is never confused with one. For each key, walk the parents with `setdefault`; if you hit a
leaf, or the last segment already exists, raise. Afterwards convert recursively, checking that
indexes are exactly `0..n-1` and not mixed with names.

**Complexity:** O(total key length) plus sorting each list's indexes.

**Pitfalls:** detecting `"a"` versus `"a.b"` by comparing every pair of keys (quadratic: 40,000
keys time out); catching the conflict in only one input order; appending list items in input
order instead of by index; turning the root into a list.
""",
    ],
    "tests": [
        T(1, f"""
            result = list(flatten({SHIPMENT!r}).items())
        """, SHIPMENT_FLAT, label="the shipment from the description, in key order"),
        T(1, f"""
            result = flatten({ODD_RECORD!r})
        """, {"a": [], "b": {}, "c.0": [1, 2], "c.1": [3], "d.0": 1, "d.1.x": None, "e.f.g": {},
              "h": [True, None, 2.5]}, label="empty list and dict, lists of lists, mixed list"),
        T(1, "result = flatten({})", {}, label="empty record"),
        T(1, """
            rec = {"legs": [{"stops": [{"code": "RTM"}, {"code": "HAM", "eta": None}]}], "ref": "X"}
            before = repr(rec)
            flat = flatten(rec)
            result = [flat, repr(rec) == before]
        """, [{"legs.0.stops.0.code": "RTM", "legs.0.stops.1.code": "HAM", "legs.0.stops.1.eta": None,
               "ref": "X"}, True], label="lists of dicts inside lists of dicts; input unchanged"),
        T(1, """
            rec = {"manifest": "M-77",
                   "items": [{"sku": f"S{i}", "qty": i, "dims": {"w": 1, "h": 2}} for i in range(20_000)]}
            flat = flatten(rec)
            keys = list(flat)
            result = [len(flat), keys[:4], flat["items.19999.dims.h"], keys[-1]]
        """, [80_001, ["manifest", "items.0.sku", "items.0.qty", "items.0.dims.w"], 2, "items.19999.dims.h"],
          label="20,000 items: one output dict, not a merge per level", time_limit_ms=2000),
        T(2, f"""
            records = [{{"id": "A", "origin": {{"city": "Rotterdam"}}}}, {{"id": "B", "weight_kg": 410}},
                       {SHIPMENT!r}]
            result = to_rows(records)
        """, [
            ["id", "origin.city", "weight_kg", "status", "origin.geo.lat", "origin.geo.lon", "tags",
             "items.0.sku", "items.0.qty", "items.1.sku", "items.1.qty", "carrier"],
            ["A", "Rotterdam", None, None, None, None, None, None, None, None, None, None],
            ["B", None, 410, None, None, None, None, None, None, None, None, None],
            ["SH-1001", "Rotterdam", None, "in_transit", 51.92, 4.48, ["fragile", "cold-chain"],
             "PAL-01", 2, "PAL-07", 1, None],
        ], label="column union in first-seen order; missing is None"),
        T(2, f"""
            result = to_rows([{SHIPMENT!r}, {{"id": "SH-2", "status": "delivered"}}],
                             columns=["status", "id", "pod.signed_by"])
        """, [["status", "id", "pod.signed_by"], ["in_transit", "SH-1001", None], ["delivered", "SH-2", None]],
          label="explicit columns: order kept, others dropped"),
        T(2, """
            result = [to_rows([]), to_rows([], columns=["id"]), to_rows([{}, {"a": 1}])]
        """, [[[]], [["id"]], [["a"], [None], [1]]], label="no records; an empty record"),
        T(2, """
            records = [{"id": "SH-9", "note": 'Dock 4, ask for "Bram"', "tags": ["fragile", "cold-chain"],
                        "hazmat": True, "weight_kg": 2.5, "carrier": None, "extra": {}},
                       {"id": "SH-10", "note": "line one\\nline two"}]
            result = to_csv(records).split("\\n")
        """, [
            "id,note,tags,hazmat,weight_kg,carrier,extra",
            'SH-9,"Dock 4, ask for ""Bram""","[""fragile"", ""cold-chain""]",true,2.5,,{}',
            'SH-10,"line one',
            'line two",,,,,',
            "",
        ], label="quoting commas, quotes and newlines; JSON for non-strings"),
        T(2, """
            import csv, io
            records = [{"id": f"SH-{i}", "note": f'crate {i}, "keep dry"' if i % 3 else None,
                        "dims": {"w": i, "h": [i, i + 1]}} for i in range(200)]
            text = to_csv(records)
            parsed = list(csv.reader(io.StringIO(text)))
            result = [parsed[0], parsed[5], len(parsed), text.endswith("\\n"), "\\r" in text]
        """, [["id", "note", "dims.w", "dims.h"], ["SH-4", 'crate 4, "keep dry"', "4", "[4, 5]"], 201, True, False],
          label="csv.reader reads back exactly what was written"),
        T(2, """
            result = to_csv([{"id": "A"}], columns=["id", "eta"])
        """, "id,eta\nA,\n", label="explicit columns in CSV"),
        T(3, f"""
            flat = dict({SHIPMENT_FLAT!r})
            result = unflatten(flat)
        """, SHIPMENT, label="rebuild the shipment"),
        T(3, """
            result = list(unflatten({"id": 7, "items.1.sku": "B", "items.0.sku": "A", "items.0.qty": 3}).items())
        """, [["id", 7], ["items", [{"sku": "A", "qty": 3}, {"sku": "B"}]]], label="indexes out of order"),
        T(3, """
            cases = [{"a": 1, "a.b": 2}, {"a.b": 2, "a": 1}, {"a": {}, "a.b": 1}, {"items.0": 1, "items.2": 2},
                     {"x.0": 1, "x.y": 2}, {"a..b": 1}, {".a": 1}, {"ok.0": 1, "ok.1": [2]}]
            result = []
            for flat in cases:
                try:
                    unflatten(flat)
                    result.append("ok")
                except ValueError:
                    result.append("ValueError")
        """, ["ValueError"] * 7 + ["ok"], label="conflicts, gaps, mixed nodes, empty segments"),
        T(3, f"""
            rec = {ODD_RECORD!r}
            result = unflatten(flatten(rec)) == rec
        """, True, label="round trip with empty and nested lists"),
        T(3, """
            result = [unflatten({}), unflatten({"0": "a", "1": "b"}), unflatten({"m.0": {}, "m.1": []})]
        """, [{}, {"0": "a", "1": "b"}, {"m": [{}, []]}], label="root stays a dict; {} and [] values are leaves"),
        T(3, """
            flat = {}
            for i in reversed(range(20_000)):
                flat[f"shipments.{i}.id"] = f"SH-{i}"
                flat[f"shipments.{i}.legs.0.port"] = "RTM"
            rec = unflatten(flat)
            result = [len(rec["shipments"]), rec["shipments"][12345], flatten(rec) == flat]
        """, [20_000, {"id": "SH-12345", "legs": [{"port": "RTM"}]}, True],
          label="40,000 keys: no pairwise prefix checks", time_limit_ms=2000),
    ],
}


# ===================================================================== config diff
CONFIG_SOLUTION = r'''import copy
import json


def _text(value) -> str:
    return json.dumps(value, sort_keys=True)


def diff(old: dict, new: dict) -> list[str]:
    changes = []                                    # (path, line)

    def walk(a, b, prefix):
        for key in a.keys() | b.keys():
            path = prefix + key
            if key not in b:
                changes.append((path, f"- {path}: {_text(a[key])}"))
            elif key not in a:
                changes.append((path, f"+ {path}: {_text(b[key])}"))
            elif isinstance(a[key], dict) and isinstance(b[key], dict):
                walk(a[key], b[key], path + ".")
            elif _text(a[key]) != _text(b[key]):
                changes.append((path, f"~ {path}: {_text(a[key])} -> {_text(b[key])}"))

    walk(old, new, "")
    return [line for _, line in sorted(changes)]


def _merge_into(target: dict, override: dict) -> None:
    """Apply `override` to `target` in place. `target` must already be our own copy."""
    for key, value in override.items():
        if value is None:
            target.pop(key, None)
        elif isinstance(value, dict):
            if not isinstance(target.get(key), dict):
                target[key] = {}
            _merge_into(target[key], value)
        else:
            target[key] = copy.deepcopy(value)


def deep_merge(base: dict, override: dict) -> dict:
    result = copy.deepcopy(base)
    _merge_into(result, override)
    return result


def _apply(target: dict, origin: dict, override: dict, name: str) -> None:
    """Like _merge_into, but keeps `origin`, a tree of the same shape with layer names as leaves."""
    for key, value in override.items():
        if value is None:
            target.pop(key, None)
            origin.pop(key, None)
        elif isinstance(value, dict):
            if not isinstance(target.get(key), dict):
                target[key], origin[key] = {}, {}
            _apply(target[key], origin[key], value, name)
        else:
            target[key] = copy.deepcopy(value)
            origin[key] = name


def resolve(layers: list[tuple[str, dict]]) -> tuple[dict, dict]:
    merged, origin = {}, {}
    for name, layer in layers:
        _apply(merged, origin, layer, name)
    sources = {}

    def collect(node, prefix):
        for key, value in node.items():
            if isinstance(value, dict):
                collect(value, f"{prefix}{key}.")
            else:
                sources[prefix + key] = value

    collect(origin, "")
    return merged, sources
'''

HOSPITAL_OLD = {"site": "St Mary's", "alarms": {"spo2_low": 90, "hr_high": 130, "silence_s": 120},
                "escalation": ["nurse", "charge_nurse"], "pager": {"enabled": True}}
HOSPITAL_NEW = {"site": "St Mary's", "alarms": {"spo2_low": 88, "hr_high": 130, "rr_high": 30},
                "escalation": ["nurse", "charge_nurse", "rapid_response"], "pager": {"enabled": True},
                "ehr_sync": {"interval_s": 300}}
MERGE_BASE = {"alarms": {"spo2_low": 90, "hr_high": 130}, "escalation": ["nurse", "charge_nurse"],
              "pager": {"enabled": True, "vendor": "Spok"}, "night_mode": {"dim": True},
              "wards": {"ICU": {"beds": 12}}}
MERGE_OVERRIDE = {"alarms": {"spo2_low": 88}, "escalation": ["nurse"], "pager": {"vendor": None},
                  "night_mode": None, "ehr_sync": {"interval_s": 300}}
LAYERS = [
    ["defaults", {"alarms": {"spo2_low": 90, "hr_high": 130}, "escalation": ["nurse"], "pager": {"enabled": False}}],
    ["st-marys", {"alarms": {"hr_high": 125}, "pager": {"enabled": True, "vendor": "Spok"}}],
    ["icu", {"alarms": {"spo2_low": 92}, "escalation": ["nurse", "intensivist"]}],
]

CONFIG_DIFF = {
    "id": "rw-config-diff",
    "title": "Config Diff and Merge",
    "difficulty": "Medium",
    "category": "Real-world",
    "tags": ["nested dicts", "recursion", "immutability", "JSON"],
    "entry": "diff",
    "mode": "script",
    "target_minutes": 40,
    "timeout": 25,
    "description": """
A hospital runs its patient-monitoring system from layered config: vendor defaults, a
hospital-wide file, then per-ward overrides (ICU alarms are stricter than a general ward's).
Before any change goes live, clinical engineering must review exactly what changes. And when a
nurse asks why the SpO2 alarm fires at 92, someone has to say which file set it.

Configs are JSON-style dicts: keys are strings without `.`, values are dicts, lists, strings,
numbers, booleans or `None`. A **path** joins nested keys with dots: `alarms.spo2_low`.
""",
    "parts": [
        {
            "title": "Review the change",
            "description": """
```python
def diff(old: dict, new: dict) -> list[str]: ...
# -> ["+ alarms.rr_high: 30",
#     "- alarms.silence_s: 120",
#     "~ alarms.spo2_low: 90 -> 88",
#     '+ ehr_sync: {"interval_s": 300}',
#     '~ escalation: ["nurse", "charge_nurse"] -> ["nurse", "charge_nurse", "rapid_response"]']
```

- When a key holds a dict on **both** sides, compare inside it (paths get longer).
- Otherwise: a key only in `new` is `+ path: value`, only in `old` is `- path: value`, and in
  both with different values is `~ path: old -> new`. A whole added or removed dict is one line.
- Values are written as `json.dumps(value, sort_keys=True)` (so strings are quoted, `None` is
  `null`, `True` is `true`).
- Two values are the same when that JSON text is the same. So `1` → `true` and `1` → `1.0`
  are changes, even though Python says `1 == True == 1.0`.
- Sort lines by **path** (plain string order), not by the whole line. Configs can have tens
  of thousands of keys.
""",
        },
        {
            "title": "Deep merge",
            "description": """
```python
def deep_merge(base: dict, override: dict) -> dict: ...
# deep_merge({"alarms": {"spo2_low": 90, "hr_high": 130}, "escalation": ["nurse", "charge_nurse"],
#             "night_mode": {"dim": True}},
#            {"alarms": {"spo2_low": 88}, "escalation": ["nurse"], "night_mode": None})
# -> {"alarms": {"spo2_low": 88, "hr_high": 130}, "escalation": ["nurse"]}
```

- Where both sides hold a dict, merge them recursively.
- Any other override value **replaces** the base value. Lists are replaced, never concatenated.
- An override value of `None` **deletes** the key (no error if it isn't there).
- An override dict that has no base dict to merge into (the key is missing, or holds a scalar)
  is merged into an empty dict, so its `None` values are dropped too.
- Keys keep base order; new keys follow in override order.
- **Never mutate the inputs**, and share no dict or list with them: changing the result later
  must not change `base` or `override`.
""",
        },
        {
            "title": "Layers and provenance",
            "description": """
```python
def resolve(layers: list[tuple[str, dict]]) -> tuple[dict, dict]: ...
# resolve([("defaults", {"alarms": {"spo2_low": 90, "hr_high": 130}}),
#          ("st-marys", {"alarms": {"hr_high": 125}}),
#          ("icu", {"alarms": {"spo2_low": 92}})])
# -> ({"alarms": {"spo2_low": 92, "hr_high": 125}},
#     {"alarms.spo2_low": "icu", "alarms.hr_high": "st-marys"})
```

- `merged` is every layer merged in order, first to last, with Part 2's rules.
- `sources` has one entry per **non-dict value** in `merged` (lists count as one value; an
  empty dict has no entry): its path → the name of the **last layer that set it**, even if
  that layer set the same value again.
- A deleted key takes its sources with it. If a later layer sets it again, only that layer counts.
- Inputs are not mutated. A deployment can have hundreds of layers (one per ward and device
  class) and tens of thousands of values.
""",
        },
    ],
    "discussion": [
        "`None` means delete here. What if a ward genuinely needs a value of `null`? How do real tools (JSON Merge Patch, Helm, Kustomize) handle it?",
        "Lists are replaced wholesale. When would you want to merge lists of dicts by an `id` field instead, and how would the diff show that?",
        "How would you present the diff to a clinician who must sign off on alarm changes, and what would you block from going live automatically?",
        "Two people edit the ICU override at the same time. How do you detect and resolve that?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference) §4 (Copies), §6, §8.6, §15.

- `a.keys() | b.keys()` is the union of two dicts' keys; `key in d` is O(1).
- `json.dumps(v, sort_keys=True)` gives a stable text form, handy for both output and comparison.
- `copy.deepcopy(x)` copies all the way down; `dict(d)` and `d.copy()` are shallow and share nested dicts and lists.
- `d.pop(key, None)` deletes without raising.
- `collections.ChainMap` shows the idea of layered lookups, but only for flat dicts.
""",
    "starter": '''def diff(old: dict, new: dict) -> list[str]:
    pass
''',
    "solution": CONFIG_SOLUTION,
    "editorial": [
        """
**Idea:** walk both dicts together over the union of their keys, recurse only where both
sides are dicts, and collect `(path, line)` pairs to sort at the end.

**Steps:** for each key in `a.keys() | b.keys()`: missing from `new` → `-`; missing from `old`
→ `+`; both dicts → recurse with `path + "."`; otherwise compare `json.dumps(v, sort_keys=True)`
texts and emit `~` if they differ. Finally sort by path.

**Complexity:** O(n log n) for n keys; each key is visited once.

**Pitfalls:** sorting whole lines (all `+` first); comparing with `==`, which hides `1` →
`true`; recursing when only one side is a dict; looking keys up in lists instead of dicts;
writing values with `str()`, which gives `True` and `None` instead of JSON.
""",
        """
**Idea:** start from a deep copy of `base`, then apply `override` into it in place. The copy is
yours, so in-place changes are safe.

**Steps:** `result = copy.deepcopy(base)`. For each override key: `None` → `pop(key, None)`; a
dict → if `result[key]` isn't a dict, set it to `{}`, then recurse; anything else → store
`copy.deepcopy(value)` so the result doesn't share override's lists.

**Complexity:** O(size of base + size of override).

**Pitfalls:** `dict(base)` or `base.copy()` (nested dicts are still shared, so merging mutates
`base`); storing override's list or dict directly (later edits leak back); concatenating lists;
keeping `None` values inside an override dict that replaced a scalar.
""",
        """
**Idea:** keep a second tree with the same shape as the merged config, whose leaves are layer
names. Every set, replace or delete is applied to both trees at once.

**Steps:** start with `merged = {}` and `origin = {}`. For each `(name, layer)`, apply it
recursively: `None` pops the key from both; a dict ensures both sides hold dicts, then
recurses; a value is deep-copied into `merged` and `origin[key] = name`. At the end, walk
`origin` and emit dotted paths for its leaves.

**Complexity:** O(total size of all layers).

**Pitfalls:** calling a copying merge once per layer (re-copies everything, hundreds of times);
finding each value's source by scanning layers backwards per path; forgetting that a deletion
must clear the sources under that key.
""",
    ],
    "tests": [
        T(1, f"""
            result = diff({HOSPITAL_OLD!r}, {HOSPITAL_NEW!r})
        """, [
            "+ alarms.rr_high: 30",
            "- alarms.silence_s: 120",
            "~ alarms.spo2_low: 90 -> 88",
            '+ ehr_sync: {"interval_s": 300}',
            '~ escalation: ["nurse", "charge_nurse"] -> ["nurse", "charge_nurse", "rapid_response"]',
        ], label="the hospital change, sorted by path"),
        T(1, """
            result = diff({"a": 1, "b": 1, "c": {"x": 1}, "d": "5", "e": None, "f": [1, 2]},
                          {"a": True, "b": 1.0, "c": 7, "d": 5, "e": None, "f": [2, 1]})
        """, ['~ a: 1 -> true', '~ b: 1 -> 1.0', '~ c: {"x": 1} -> 7', '~ d: "5" -> 5', '~ f: [1, 2] -> [2, 1]'],
          label="type changes count; dict replaced by a scalar"),
        T(1, f"""
            result = [diff({HOSPITAL_OLD!r}, {HOSPITAL_OLD!r}), diff({{}}, {{}})]
        """, [[], []], label="no changes"),
        T(1, """
            old = {"wards": {"ICU": {"beds": 12}, "Ward-3": {}}, "x": {"y": 1}}
            new = {"wards": {"ICU": {"beds": 12, "vent": 4}, "NICU": {"monitors": "Philips", "beds": 8},
                             "Ward-3": {"beds": 20}}, "x": {}}
            result = diff(old, new)
        """, ['+ wards.ICU.vent: 4', '+ wards.NICU: {"beds": 8, "monitors": "Philips"}',
              '+ wards.Ward-3.beds: 20', '- x.y: 1'], label="deep adds and removes; dict values with sorted keys"),
        T(1, """
            old = {"beds": {f"B{i:05d}": {"spo2_low": 90, "hr_high": 130} for i in range(30_000)}}
            new = {"beds": {f"B{i:05d}": {"spo2_low": 88 if i % 1000 == 0 else 90, "hr_high": 130}
                            for i in range(30_000) if i != 7}}
            changes = diff(old, new)
            result = [len(changes), changes[:2], changes[-1]]
        """, [31, ["~ beds.B00000.spo2_low: 90 -> 88", '- beds.B00007: {"hr_high": 130, "spo2_low": 90}'],
              "~ beds.B29000.spo2_low: 90 -> 88"], label="30,000 beds", time_limit_ms=2000),
        T(2, f"""
            result = deep_merge({MERGE_BASE!r}, {MERGE_OVERRIDE!r})
        """, {"alarms": {"spo2_low": 88, "hr_high": 130}, "escalation": ["nurse"], "pager": {"enabled": True},
              "wards": {"ICU": {"beds": 12}}, "ehr_sync": {"interval_s": 300}},
          label="nested merge, list replaced, None deletes"),
        T(2, f"""
            import json
            base, override = {MERGE_BASE!r}, {MERGE_OVERRIDE!r}
            snapshot = json.dumps([base, override], sort_keys=True)
            merged = deep_merge(base, override)
            unchanged_by_merge = json.dumps([base, override], sort_keys=True) == snapshot
            merged["wards"]["ICU"]["beds"] = 0
            merged["escalation"].append("porter")
            merged["ehr_sync"]["interval_s"] = 1
            merged["alarms"]["hr_high"] = 1
            result = [unchanged_by_merge, json.dumps([base, override], sort_keys=True) == snapshot]
        """, [True, True], label="inputs never mutated, result shares nothing with them"),
        T(2, """
            result = deep_merge({"a": 5, "b": {"c": 1}, "k": [{"id": 1}]},
                                {"a": {"x": 1, "y": None}, "b": 3, "z": None, "k": [{"id": 2}]})
        """, {"a": {"x": 1}, "b": 3, "k": [{"id": 2}]},
          label="scalar replaced by a dict (its None dropped); deleting a missing key"),
        T(2, """
            result = list(deep_merge({"a": 1, "b": 2, "c": 3}, {"d": 4, "b": 20, "a": None}).items())
        """, [["b", 20], ["c", 3], ["d", 4]], label="key order: base first, then new keys"),
        T(2, """
            base = {"pager": {"enabled": True}}
            merged = deep_merge(base, {})
            result = [deep_merge({}, {}), merged == base, merged is not base, merged["pager"] is not base["pager"]]
        """, [{}, True, True, True], label="empty override still returns a copy"),
        T(3, f"""
            merged, sources = resolve([tuple(layer) for layer in {LAYERS!r}])
            result = [merged, sources]
        """, [{"alarms": {"spo2_low": 92, "hr_high": 125}, "escalation": ["nurse", "intensivist"],
               "pager": {"enabled": True, "vendor": "Spok"}},
              {"alarms.spo2_low": "icu", "alarms.hr_high": "st-marys", "escalation": "icu",
               "pager.enabled": "st-marys", "pager.vendor": "st-marys"}], label="defaults, hospital, ward"),
        T(3, """
            result = list(resolve([("a", {"pager": {"enabled": True, "vendor": "Spok"}, "site": "SM"}),
                                   ("b", {"pager": None}),
                                   ("c", {"pager": {"enabled": False}})]))
        """, [{"site": "SM", "pager": {"enabled": False}}, {"site": "a", "pager.enabled": "c"}],
          label="a deletion clears sources; a re-add counts from then"),
        T(3, """
            r1 = resolve([("a", {"x": 1}), ("b", {"x": 1})])
            r2 = resolve([("a", {"x": 1}), ("b", {"x": {"y": 2}}), ("c", {"x": {"z": 3}})])
            r3 = resolve([("a", {"x": {"y": 1}}), ("b", {"x": 5})])
            result = [list(r1), list(r2), list(r3)]
        """, [[{"x": 1}, {"x": "b"}], [{"x": {"y": 2, "z": 3}}, {"x.y": "b", "x.z": "c"}], [{"x": 5}, {"x": "b"}]],
          label="same value re-set; scalar to dict; dict to scalar"),
        T(3, """
            result = [list(resolve([])), list(resolve([("a", {"x": {}, "y": [1]})]))]
        """, [[{}, {}], [{"x": {}, "y": [1]}, {"y": "a"}]], label="no layers; an empty dict has no source"),
        T(3, f"""
            import json
            layers = [tuple(layer) for layer in {LAYERS!r}]
            snapshot = json.dumps(layers)
            merged, sources = resolve(layers)
            merged["escalation"].append("porter")
            merged["alarms"]["spo2_low"] = 0
            result = json.dumps(layers) == snapshot
        """, True, label="layers never mutated"),
        T(3, """
            layers = [("defaults", {"alarms": {"hr_high": 130}})]
            for i in range(400):
                layers.append((f"L{i}", {"alarms": {"hr_high": 100 + i}, "beds": {f"B{i}_{j}": i for j in range(100)}}))
            merged, sources = resolve(layers)
            result = [len(sources), sources["alarms.hr_high"], merged["alarms"]["hr_high"],
                      sources["beds.B0_0"], sources["beds.B399_99"], len(merged["beds"])]
        """, [40_001, "L399", 499, "L0", "L399", 40_000],
          label="400 layers, 40,000 values: don't re-copy per layer", time_limit_ms=2000),
    ],
}


# ===================================================================== sales report
SALES_SOLUTION = r'''import re
from collections import defaultdict
from datetime import date
from decimal import Decimal
from fractions import Fraction

DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
UNITS = re.compile(r"[0-9]+")
PRICE = re.compile(r"\$?(?:[0-9]+|[0-9]{1,3}(?:,[0-9]{3})+)(?:\.[0-9]{1,2})?")


def _parse_row(fields: list[str]) -> dict:
    if len(fields) != 5:
        raise ValueError("expected 5 fields")
    day, region, product, units, price = (field.strip() for field in fields)
    if not DATE.fullmatch(day):
        raise ValueError("bad date")
    date.fromisoformat(day)                         # raises for 2026-02-30
    if not region or not product:
        raise ValueError("missing region or product")
    if not UNITS.fullmatch(units) or int(units) == 0:
        raise ValueError("bad units")
    if not PRICE.fullmatch(price):
        raise ValueError("bad price")
    unit_cents = int(Decimal(price.lstrip("$").replace(",", "")) * 100)
    return {"date": day, "region": region, "product": product, "units": int(units),
            "unit_cents": unit_cents, "amount_cents": int(units) * unit_cents}


def parse_sales(rows: list[list[str]]) -> dict:
    parsed, bad = [], 0
    for fields in rows:
        try:
            parsed.append(_parse_row(fields))
        except ValueError:
            bad += 1
    return {"rows": parsed, "bad": bad}


def _month_range(first: str, last: str) -> list[str]:
    year, month = map(int, first.split("-"))
    months = []
    while (label := f"{year:04d}-{month:02d}") <= last:
        months.append(label)
        year, month = (year + 1, 1) if month == 12 else (year, month + 1)
    return months


def pivot(rows: list[dict]) -> dict:
    totals = defaultdict(int)                       # (region, month) -> cents
    for row in rows:
        totals[row["region"], row["date"][:7]] += row["amount_cents"]
    regions = sorted({region for region, _ in totals})
    seen = [month for _, month in totals]
    months = _month_range(min(seen), max(seen)) if seen else []
    cells = [[totals.get((region, month), 0) for month in months] for region in regions]
    return {
        "months": months,
        "regions": regions,
        "cells": cells,
        "row_totals": [sum(row) for row in cells],
        "col_totals": [sum(column) for column in zip(*cells)],
        "total": sum(map(sum, cells)),
    }


def _money(cents: int) -> str:
    return f"{Decimal(cents) / 100:,.2f}"


def render(report: dict) -> str:
    table = [["Region", *report["months"], "Total"]]
    for region, cells, total in zip(report["regions"], report["cells"], report["row_totals"]):
        table.append([region, *map(_money, cells), _money(total)])
    table.append(["Total", *map(_money, report["col_totals"]), _money(report["total"])])
    widths = [max(len(row[i]) for row in table) for i in range(len(table[0]))]
    lines = ["  ".join(cell.ljust(width) if i == 0 else cell.rjust(width)
                       for i, (cell, width) in enumerate(zip(row, widths)))
             for row in table]
    return "\n".join(lines) + "\n"


def top_movers(report: dict) -> list[dict]:
    movers = []
    for region, cells in zip(report["regions"], report["cells"]):
        best = None                                 # (exact change, month)
        for j in range(1, len(cells)):
            if cells[j - 1] == 0:
                continue
            change = Fraction(cells[j] - cells[j - 1], cells[j - 1])
            if best is None or abs(change) > abs(best[0]):
                best = (change, report["months"][j])
        if best:
            movers.append((-abs(best[0]), region, best[1], best[0]))
    movers.sort(key=lambda m: (m[0], m[1]))
    return [{"region": region, "month": month, "change_pct": round(float(change * 100), 1)}
            for _, region, month, change in movers]
'''


def _s(day, region, cents):
    return {"date": day, "region": region, "product": "x", "units": 1, "unit_cents": cents, "amount_cents": cents}


BASIC_ROWS = [_s("2026-02-01", "South", 7000), _s("2026-01-15", "North", 120000),
              _s("2026-01-31", "South", 5000)]
BASIC_REPORT = {"months": ["2026-01", "2026-02"], "regions": ["North", "South"],
                "cells": [[120000, 0], [5000, 7000]], "row_totals": [120000, 12000],
                "col_totals": [125000, 7000], "total": 132000}
MOVERS_REPORT = {"months": ["2026-01", "2026-02", "2026-03", "2026-04"],
                 "regions": ["East", "North", "South", "West"],
                 "cells": [[0, 0, 0, 700], [1000, 1500, 600, 600], [0, 800, 1000, 0], [500, 0, 0, 900]],
                 "row_totals": [700, 3700, 1800, 1400], "col_totals": [1500, 2300, 1600, 2200], "total": 7600}

SALES_REPORT = {
    "id": "rw-sales-report",
    "title": "Monthly Sales Report",
    "difficulty": "Medium",
    "category": "Real-world",
    "tags": ["Decimal", "aggregation", "pivot table", "formatting", "dates"],
    "entry": "parse_sales",
    "mode": "script",
    "target_minutes": 45,
    "timeout": 25,
    "description": """
A regional medical-supply distributor exports its order lines from an old order system as
text. Finance builds the monthly report by hand in a spreadsheet and wants it automated: a
region × month table, plus the regions whose sales moved most.

Each row arrives as five strings: `[date, region, product, units, unit_price]`, e.g.
`["2026-01-15", "North", "Glucose strips", "12", "19.99"]`. Money is **integer cents**
throughout; never use floats for it.
""",
    "parts": [
        {
            "title": "Parse the export",
            "description": """
```python
def parse_sales(rows: list[list[str]]) -> dict: ...
# -> {"rows": [{"date": "2026-01-15", "region": "North", "product": "Glucose strips",
#               "units": 12, "unit_cents": 1999, "amount_cents": 23988}, ...],
#     "bad": 3}
```

Strip whitespace around every field. A row is **bad** (skipped and counted) unless:

- it has exactly 5 fields;
- the date is exactly `YYYY-MM-DD` and a real calendar date;
- region and product are non-empty;
- units is a whole number of at least 1, digits only (`"12"`, not `"1.5"`, `"+3"`, `"0"`);
- unit_price is an optional `$`, then digits (optionally with thousands commas in groups of
  three, like `1,299`), then optionally `.` and 1 or 2 digits. So `"19.99"`, `"$1,299.00"`,
  `"4.5"` and `"0"` are fine; `"12.345"`, `"1,23.00"`, `"-1.00"`, `"NaN"` and `"1e3"` are not.

`unit_cents` is the price in cents, `amount_cents = units × unit_cents`. Keep valid rows in
input order.
""",
        },
        {
            "title": "Pivot by region and month",
            "description": """
```python
def pivot(rows: list[dict]) -> dict: ...
# -> {"months": ["2026-01", "2026-02"],
#     "regions": ["North", "South"],
#     "cells": [[120000, 0], [5000, 7000]],   # cells[i][j]: region i, month j, in cents
#     "row_totals": [120000, 12000],
#     "col_totals": [125000, 7000],
#     "total": 132000}
```

- Rows look like Part 1's output; only `date`, `region` and `amount_cents` matter. A row's
  month is `date[:7]`.
- `regions` is sorted (plain string order). `months` runs over **every calendar month** from
  the earliest to the latest present, inclusive, so a month with no sales shows as zeros.
- `cells` holds sums in cents, `0` when there were no sales. `row_totals` are per region,
  `col_totals` per month, and `total` is the grand total.
- No rows gives empty lists and a total of `0`.
- A year of orders is a few hundred thousand rows.
""",
        },
        {
            "title": "Render and top movers",
            "description": """
```python
def render(report: dict) -> str: ...
def top_movers(report: dict) -> list[dict]: ...
```

**`render`** turns Part 2's report into a fixed-width table:

```
Region   2026-01  2026-02     Total
North   1,200.00     0.00  1,200.00
South      50.00    70.00    120.00
Total   1,250.00    70.00  1,320.00
```

- Columns: `Region`, one per month, `Total`. One line per region, then a `Total` line with the
  month totals and the grand total.
- Money is dollars with thousands separators and exactly 2 decimals (`123456789` cents →
  `1,234,567.89`).
- Each column is as wide as its longest cell (header included). The first column is
  left-aligned, every other column right-aligned. Columns are separated by **two spaces**.
- Lines end with `\\n`, including the last.

**`top_movers`** finds each region's largest month-over-month move:

```python
# -> [{"region": "South", "month": "2026-04", "change_pct": -100.0},
#     {"region": "North", "month": "2026-03", "change_pct": -60.0}, ...]
```

- For each pair of consecutive months, the change is `(this − previous) / previous`. Skip the
  pair when the previous month is `0`.
- A region's mover is its change with the largest **absolute** value (a drop counts as much
  as a rise); on a tie, the earlier month. Regions with no usable pair are left out.
- `month` is the later month of the pair; `change_pct` is the change × 100, `round(..., 1)`.
- Sort by absolute change, largest first; ties by region name.
""",
        },
    ],
    "discussion": [
        "Finance wants returns (negative units) included. What changes in parsing, the pivot and the percentage-change rule?",
        "A region goes from $10 to $90: +800%, top of the list. Is that what finance wants? How would you rank movers more usefully?",
        "The bad-row count is 4% this month. How do you report which rows were rejected and why, so someone can fix the source?",
        "The report must be reproducible for an audit next year. What would you store and how?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference) §3 (Formatting), §16, §17, §18 (Money).

- `re.fullmatch(pattern, s)` checks a whole field; `[0-9]` matches ASCII digits only (`\\d` matches more).
- `date.fromisoformat("2026-02-30")` raises `ValueError`; `Decimal("19.99") * 100` is exact, `float` is not.
- `defaultdict(int)` keyed by `(region, month)` sums in one pass; `zip(*cells)` turns rows into columns.
- `f"{Decimal(cents) / 100:,.2f}"` formats money; `s.ljust(w)` / `s.rjust(w)` pad to a width.
- `fractions.Fraction(a, b)` compares ratios exactly, so ties really are ties.
""",
    "starter": '''def parse_sales(rows: list[list[str]]) -> dict:
    pass
''',
    "solution": SALES_SOLUTION,
    "editorial": [
        """
**Idea:** validate each field with a strict pattern first, then convert. Parse money with
`Decimal`, then go to integer cents.

**Steps:** wrap each row in `try/except ValueError` and count failures. Check the field count,
`fullmatch` the date with `[0-9]{4}-[0-9]{2}-[0-9]{2}` and confirm it with
`date.fromisoformat`. Units must match `[0-9]+` and be non-zero. Match the price against a
regex for `$`, comma groups and up to 2 decimals, then
`int(Decimal(price.lstrip("$").replace(",", "")) * 100)`.

**Pitfalls:** `int(float("19.99") * 100)` is `1998`; `Decimal("NaN")` and `Decimal("1e3")`
parse, so validate the text before converting; `date.fromisoformat` alone accepts `20260115` on
recent Pythons; `\\d` accepts non-ASCII digits.
""",
        """
**Idea:** one pass sums cents into a dict keyed by `(region, month)`; then lay the sums out
over sorted regions and a gap-free month range.

**Steps:** `totals[(row["region"], row["date"][:7])] += cents` with `defaultdict(int)`. Regions
are `sorted` over the keys. Months run from the smallest to the largest month label, stepping
the month and rolling the year after December. Cells read `totals.get(key, 0)`. Row totals are
`sum(row)`, column totals `sum(col) for col in zip(*cells)`.

**Complexity:** O(n + regions × months).

**Pitfalls:** summing the whole input once per cell (120,000 rows × 360 cells times out);
listing only months that have sales; `"2025-12"` + 1 must be `"2026-01"`.
""",
        """
**Idea:** build the table as strings first, measure each column, then pad. For movers, compare
exact ratios and only round for output.

**Steps:** rows are `[name, *money cells, total]`, with a header and a `Total` line. Width of
column i is the max `len` over all rows. `ljust` the first column, `rjust` the rest, join with
two spaces. For movers, scan consecutive pairs per region, skip zero bases, keep the change with
the largest `abs` (strictly larger, so the earlier month wins ties), then sort by
`(-abs(change), region)`.

**Pitfalls:** fixed widths that break on millions or long names; `cents / 100` and `round()`
on floats; ranking by signed change, which ignores drops; dividing by a zero base.
""",
    ],
    "tests": [
        T(1, """
            rows = [
                ["2026-01-15", "North", "Glucose strips", "12", "19.99"],
                [" 2026-01-20 ", " South ", "Syringes 5ml", " 3", "$1,299.00 "],
                ["2026-02-30", "North", "Gauze", "1", "1.00"],
                ["2026-02-03", "North", "Gauze", "1.5", "1.00"],
                ["2026-02-03", "North", "Gauze", "0", "1.00"],
                ["2026-02-03", "  ", "Gauze", "1", "1.00"],
                ["2026-02-03", "North", "Gauze", "1", "12.345"],
                ["2026-02-03", "North", "Gauze", "1"],
                ["2026-02-04", "East", "Gauze pads", "7", "0.29"],
            ]
            result = parse_sales(rows)
        """, {"rows": [
            {"date": "2026-01-15", "region": "North", "product": "Glucose strips", "units": 12,
             "unit_cents": 1999, "amount_cents": 23988},
            {"date": "2026-01-20", "region": "South", "product": "Syringes 5ml", "units": 3,
             "unit_cents": 129900, "amount_cents": 389700},
            {"date": "2026-02-04", "region": "East", "product": "Gauze pads", "units": 7,
             "unit_cents": 29, "amount_cents": 203},
        ], "bad": 6}, label="valid rows, padding, and six kinds of bad row"),
        T(1, """
            prices = ["NaN", "Infinity", "1e3", "1,23.00", "12.", ".5", "-1.00", "1.2.3", "$", "", "12,345.6.7", "$$5"]
            rows = [["2026-01-05", "North", "Gauze", "1", p] for p in prices]
            rows += [["2026-1-05", "North", "Gauze", "1", "1.00"], ["20260105", "North", "Gauze", "1", "1.00"],
                     ["2026-01-05", "North", "Gauze", "+3", "1.00"], ["2026-01-05", "North", "Gauze", "-3", "1.00"],
                     ["2026-01-05", "North", "", "1", "1.00"], ["2026-01-05", "North", "Gauze", "1", "1.00", "extra"]]
            out = parse_sales(rows)
            result = [out["rows"], out["bad"]]
        """, [[], 18], label="near misses are all bad"),
        T(1, """
            rows = [["2026-03-01", "West", "Oxygen mask", " 1000 ", "4.35"],
                    ["2026-03-02", "West", "Sample kit", "2", "0"],
                    ["2026-03-03", "West", "Bed", "1", "1,000,000"],
                    ["2026-03-04", "West", "Tape", "3", "$4.5"],
                    ["2024-02-29", "West", "Swabs", "007", "0.05"]]
            result = [(r["unit_cents"], r["amount_cents"]) for r in parse_sales(rows)["rows"]]
        """, [[435, 435000], [0, 0], [100000000, 100000000], [450, 1350], [5, 35]],
          label="exact cents: 4.35, free, millions, one decimal, leap day"),
        T(1, "result = parse_sales([])", {"rows": [], "bad": 0}, label="empty export"),
        T(1, """
            rows = [["2026-01-01", "North", "Strips", "3", "0.10"] for _ in range(10)]
            result = sum(r["amount_cents"] for r in parse_sales(rows)["rows"])
        """, 300, label="no float drift"),
        T(2, f"""
            result = pivot({BASIC_ROWS!r})
        """, BASIC_REPORT, label="two regions, two months, a zero cell"),
        T(2, f"""
            rows = [{_s("2025-11-03", "East", 100)!r}, {_s("2026-01-09", "East", 300)!r},
                    {_s("2026-01-10", "West", 50)!r}]
            result = pivot(rows)
        """, {"months": ["2025-11", "2025-12", "2026-01"], "regions": ["East", "West"],
              "cells": [[100, 0, 300], [0, 0, 50]], "row_totals": [400, 50], "col_totals": [100, 0, 350],
              "total": 450}, label="gap month and year rollover"),
        T(2, "result = pivot([])", {"months": [], "regions": [], "cells": [], "row_totals": [], "col_totals": [],
                                    "total": 0}, label="no rows"),
        T(2, f"""
            rows = [{_s("2026-05-01", "North-East", 10)!r}, {_s("2026-05-02", "North", 20)!r},
                    {_s("2026-05-03", "North", 30)!r}, {_s("2026-05-31", "Central", 1)!r},
                    {_s("2026-05-09", "North", 40)!r}]
            r = pivot(rows)
            result = [r["regions"], r["cells"], r["total"]]
        """, [["Central", "North", "North-East"], [[1], [90], [10]], 101], label="sorting and summing one cell"),
        T(2, """
            rows = []
            for i in range(120_000):
                m = i % 24
                rows.append({"date": f"{2025 + m // 12}-{m % 12 + 1:02d}-{1 + i % 28:02d}",
                             "region": f"R{i * 7 % 15:02d}", "amount_cents": i % 1000})
            rep = pivot(rows)
            result = [rep["months"][0], rep["months"][-1], len(rep["months"]), rep["regions"][:3], rep["cells"][0][0],
                      rep["total"], sum(rep["row_totals"]) == sum(rep["col_totals"]) == rep["total"]]
        """, ["2025-01", "2026-12", 24, ["R00", "R01", "R02"], 480_000, 59_940_000, True],
          label="120,000 rows: one pass, not a scan per cell", time_limit_ms=2000),
        T(3, f"""
            result = render({BASIC_REPORT!r}).split("\\n")
        """, ["Region   2026-01  2026-02     Total",
              "North   1,200.00     0.00  1,200.00",
              "South      50.00    70.00    120.00",
              "Total   1,250.00    70.00  1,320.00",
              ""], label="the table from the description"),
        T(3, f"""
            result = render(pivot([])).split("\\n")
        """, ["Region  Total", "Total    0.00", ""], label="empty report"),
        T(3, f"""
            rows = [{_s("2026-06-10", "North-East Logistics", 123456789)!r}, {_s("2026-06-11", "Hub", 5)!r}]
            result = render(pivot(rows)).split("\\n")
        """, ["Region                     2026-06         Total",
              "Hub                           0.05          0.05",
              "North-East Logistics  1,234,567.89  1,234,567.89",
              "Total                 1,234,567.94  1,234,567.94",
              ""], label="millions and a long region name"),
        T(3, f"""
            result = top_movers({MOVERS_REPORT!r})
        """, [{"region": "South", "month": "2026-04", "change_pct": -100.0},
              {"region": "West", "month": "2026-02", "change_pct": -100.0},
              {"region": "North", "month": "2026-03", "change_pct": -60.0}],
          label="drops count, zero bases skipped, ties by region"),
        T(3, """
            report = {"months": ["2026-01", "2026-02", "2026-03"], "regions": ["A", "B", "C", "D"],
                      "cells": [[100, 200, 400], [300, 400, 400], [3, 4, 4], [3, 1, 1]],
                      "row_totals": [700, 1100, 11, 5], "col_totals": [406, 605, 809], "total": 1820}
            result = top_movers(report)
        """, [{"region": "A", "month": "2026-02", "change_pct": 100.0},
              {"region": "D", "month": "2026-02", "change_pct": -66.7},
              {"region": "B", "month": "2026-02", "change_pct": 33.3},
              {"region": "C", "month": "2026-02", "change_pct": 33.3}],
          label="earliest month on a tie; rounding; exact ties"),
        T(3, f"""
            result = [top_movers(pivot([])), top_movers(pivot([{_s("2026-01-01", "North", 5)!r}]))]
        """, [[], []], label="nothing to compare"),
    ],
}


PROBLEMS = [JSON_NORMALIZE, CONFIG_DIFF, SALES_REPORT]
