"""Per-part solutions for the real-world, multi-level, multi-part, applied AI and product problems."""

STEPS = {
    'rw-log-triage': [
        ('''import calendar
import re
import time

LINE = re.compile(r"(\\S+) (GET|POST|PUT|PATCH|DELETE) (\\S+) (\\d{3}) (\\d+)ms(?:\\s.*)?")


def parse_log(lines: list[str]) -> dict:
    entries, skipped = [], 0
    for line in lines:
        line = line.strip()
        if not line:
            continue
        match = LINE.fullmatch(line)
        try:
            ts = calendar.timegm(time.strptime(match.group(1), "%Y-%m-%dT%H:%M:%SZ")) if match else None
        except ValueError:
            ts = None
        if ts is None:
            skipped += 1
            continue
        entries.append({"ts": ts, "method": match.group(2), "path": match.group(3),
                        "status": int(match.group(4)), "ms": int(match.group(5))})
    return {"entries": entries, "skipped": skipped}
''',
         "One anchored regex per line pulls out the five fields; calendar.timegm with strptime converts the UTC timestamp (time.mktime would use local time). A line that doesn't match, or has an impossible date, is counted as skipped rather than crashing."),
        ('''import calendar
import math
import re
import time
from collections import defaultdict

LINE = re.compile(r"(\\S+) (GET|POST|PUT|PATCH|DELETE) (\\S+) (\\d{3}) (\\d+)ms(?:\\s.*)?")


def parse_log(lines: list[str]) -> dict:
    entries, skipped = [], 0
    for line in lines:
        line = line.strip()
        if not line:
            continue
        match = LINE.fullmatch(line)
        try:
            ts = calendar.timegm(time.strptime(match.group(1), "%Y-%m-%dT%H:%M:%SZ")) if match else None
        except ValueError:
            ts = None
        if ts is None:
            skipped += 1
            continue
        entries.append({"ts": ts, "method": match.group(2), "path": match.group(3),
                        "status": int(match.group(4)), "ms": int(match.group(5))})
    return {"entries": entries, "skipped": skipped}


def _template(path: str) -> str:
    path = path.split("?", 1)[0]
    return "/".join(":id" if part.isdigit() else part for part in path.split("/"))


def endpoint_stats(entries: list[dict]) -> dict:
    groups = defaultdict(list)
    for e in entries:
        groups[f"{e['method']} {_template(e['path'])}"].append(e)
    stats = {}
    for key, group in groups.items():
        durations = sorted(e["ms"] for e in group)
        errors = sum(e["status"] >= 500 for e in group)
        stats[key] = {
            "count": len(group),
            "errors": errors,
            "error_rate": round(errors / len(group), 3),
            "p95_ms": durations[math.ceil(0.95 * len(durations)) - 1],
        }
    return stats
''',
         'Normalise paths into templates (drop the query string, digits-only segments become :id) and group by method plus template. Per group: count, 5xx errors, the rounded rate, and nearest-rank p95 (index ceil(0.95 n) - 1 in the sorted durations).'),
        (None,
         "Bucket entries into aligned windows (ts - ts % window_s) with request and error totals; out-of-order input doesn't matter because buckets are keyed by time. Then walk the windows in order and merge consecutive bad ones into incidents. O(n + windows log windows)."),
    ],
    'rw-reconcile': [
        ('''import csv
import io
from datetime import datetime
from decimal import Decimal, InvalidOperation


def _cents(text: str) -> int:
    text = text.strip().replace(",", "")
    negative = text.startswith("(") and text.endswith(")")
    if negative:
        text = text[1:-1]
    value = Decimal(text) * 100            # raises InvalidOperation for junk
    if value != value.to_integral_value():
        raise ValueError("more than 2 decimals")
    return -int(value) if negative else int(value)


def parse_bank(csv_text: str) -> dict:
    records, errors = [], []
    for row_number, row in enumerate(csv.DictReader(io.StringIO(csv_text)), start=2):
        try:
            day = datetime.strptime(row["Date"].strip(), "%d/%m/%Y").date()
            cents = _cents(row["Amount"])
        except (ValueError, InvalidOperation, AttributeError):
            errors.append(row_number)
            continue
        records.append({"date": day.isoformat(), "description": row["Description"].strip(), "amount_cents": cents})
    return {"records": records, "errors": errors}


def parse_ledger(csv_text: str) -> list[dict]:
    return [{"id": row["id"], "date": row["date"], "amount_cents": _cents(row["amount"]),
             "reference": row["reference"]}
            for row in csv.DictReader(io.StringIO(csv_text))]
''',
         "Money in integer cents from the start: Decimal parses the text exactly, accounting-style parentheses mean negative, and anything that isn't a whole number of cents is an error. csv.DictReader handles quoting; row numbers start at 2 because of the header."),
        ('''import csv
import io
from datetime import datetime
from decimal import Decimal, InvalidOperation


def _cents(text: str) -> int:
    text = text.strip().replace(",", "")
    negative = text.startswith("(") and text.endswith(")")
    if negative:
        text = text[1:-1]
    value = Decimal(text) * 100            # raises InvalidOperation for junk
    if value != value.to_integral_value():
        raise ValueError("more than 2 decimals")
    return -int(value) if negative else int(value)


def parse_bank(csv_text: str) -> dict:
    records, errors = [], []
    for row_number, row in enumerate(csv.DictReader(io.StringIO(csv_text)), start=2):
        try:
            day = datetime.strptime(row["Date"].strip(), "%d/%m/%Y").date()
            cents = _cents(row["Amount"])
        except (ValueError, InvalidOperation, AttributeError):
            errors.append(row_number)
            continue
        records.append({"date": day.isoformat(), "description": row["Description"].strip(), "amount_cents": cents})
    return {"records": records, "errors": errors}


def parse_ledger(csv_text: str) -> list[dict]:
    return [{"id": row["id"], "date": row["date"], "amount_cents": _cents(row["amount"]),
             "reference": row["reference"]}
            for row in csv.DictReader(io.StringIO(csv_text))]


def reconcile(bank: list[dict], ledger: list[dict]) -> dict:
    # Index ledger entries by (date, amount), in ledger order.
    by_key = {}
    for entry in ledger:
        by_key.setdefault((entry["date"], entry["amount_cents"]), []).append(entry)
    used = set()
    matched, unmatched_bank = [], []
    for i, record in enumerate(bank):
        candidates = by_key.get((record["date"], record["amount_cents"]), [])
        if candidates:
            entry = candidates.pop(0)          # the earliest in ledger order
            used.add(entry["id"])
            matched.append([i, entry["id"]])
        else:
            unmatched_bank.append(i)
    return {
        "matched": matched,
        "unmatched_bank": unmatched_bank,
        "unmatched_ledger": [e["id"] for e in ledger if e["id"] not in used],
    }
''',
         "Index the ledger by (date, amount) once, so each bank record finds its candidates in O(1); popping from the front of each list gives 'earliest in ledger order' and stops an entry being used twice."),
        (None,
         'Run the exact pass over everything first, unchanged. Then a second pass over the leftovers: index unused ledger entries by amount, filter by date gap, and rank candidates with a tuple (no reference match, gap, ledger order), so min() picks the preferred one.'),
    ],
    'rw-clinic-scheduler': [
        ('''SLOT = 15  # candidate start times are on 15-minute marks


def _minutes(hhmm: str) -> int:
    hours, minutes = hhmm.split(":")
    return int(hours) * 60 + int(minutes)


def _hhmm(minutes: int) -> str:
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


def _overlaps(start, end, intervals):
    return any(start < b_end and b_start < end for b_start, b_end in intervals)


def _free(hours, busy, duration):
    """Aligned start minutes where [start, start + duration) fits a block and avoids `busy`."""
    starts = []
    for block_start, block_end in hours:
        start = -(-block_start // SLOT) * SLOT          # round up to the next 15-minute mark
        while start + duration <= block_end:
            if not _overlaps(start, start + duration, busy):
                starts.append(start)
            start += SLOT
    return starts


def free_slots(hours: list[list[str]], bookings: list[list[str]], duration: int) -> list[str]:
    blocks = sorted((_minutes(a), _minutes(b)) for a, b in hours)
    busy = [(_minutes(a), _minutes(b)) for a, b in bookings]
    return [_hhmm(m) for m in _free(blocks, busy, duration)]
''',
         'Work in minutes since midnight internally and format only at the edges. Candidate starts are 15-minute marks inside each working block (round the block start up), keeping those whose [start, start + duration) overlaps no booking. Half-open ranges make back-to-back bookings fine.'),
        ('''from itertools import count

SLOT = 15  # candidate start times are on 15-minute marks


def _minutes(hhmm: str) -> int:
    hours, minutes = hhmm.split(":")
    return int(hours) * 60 + int(minutes)


def _hhmm(minutes: int) -> str:
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


def _overlaps(start, end, intervals):
    return any(start < b_end and b_start < end for b_start, b_end in intervals)


def _free(hours, busy, duration):
    """Aligned start minutes where [start, start + duration) fits a block and avoids `busy`."""
    starts = []
    for block_start, block_end in hours:
        start = -(-block_start // SLOT) * SLOT          # round up to the next 15-minute mark
        while start + duration <= block_end:
            if not _overlaps(start, start + duration, busy):
                starts.append(start)
            start += SLOT
    return starts


def free_slots(hours: list[list[str]], bookings: list[list[str]], duration: int) -> list[str]:
    blocks = sorted((_minutes(a), _minutes(b)) for a, b in hours)
    busy = [(_minutes(a), _minutes(b)) for a, b in bookings]
    return [_hhmm(m) for m in _free(blocks, busy, duration)]


class Clinic:
    def __init__(self):
        self.hours = {}          # doctor -> [(start, end)]
        self.bookings = {}       # booking id -> (doctor, start, end)
        self._ids = count(1)

    def add_doctor(self, name: str, hours: list[list[str]]) -> None:
        self.hours[name] = sorted((_minutes(a), _minutes(b)) for a, b in hours)

    def _busy(self, doctor):
        return [(s, e) for d, s, e in self.bookings.values() if d == doctor]

    def book(self, name: str, start: str, duration: int) -> str | None:
        if name not in self.hours:
            return None
        begin = _minutes(start)
        end = begin + duration
        inside = any(a <= begin and end <= b for a, b in self.hours[name])
        if not inside or _overlaps(begin, end, self._busy(name)):
            return None
        booking_id = f"B{next(self._ids)}"
        self.bookings[booking_id] = (name, begin, end)
        return booking_id

    def cancel(self, booking_id: str) -> bool:
        return self.bookings.pop(booking_id, None) is not None

    def _earliest(self, duration, after):
        best = None
        for name in sorted(self.hours):
            for start in _free(self.hours[name], self._busy(name), duration):
                if start >= after:
                    if best is None or start < best[1]:
                        best = (name, start)
                    break
        return best

    def earliest(self, duration: int, after: str = "00:00") -> list | None:
        best = self._earliest(duration, _minutes(after))
        return [best[0], _hhmm(best[1])] if best else None
''',
         "The clinic reuses the part 1 helpers per doctor. book() checks the appointment fits inside one block and overlaps none of that doctor's bookings; ids come from a counter. earliest() takes each doctor's first free slot after the time and keeps the best, visiting doctors alphabetically so ties go to the first name."),
        (None,
         "A patient can't be in two places, so a booking also records its patient, and the search adds that patient's existing bookings to each doctor's busy list. _earliest() gains an extra_busy argument; book_patient() finds the slot and books it through book()."),
    ],
    'rw-inventory-reorder': [
        ('''def stock(events: list[dict]) -> dict:
    on_hand = {}
    for event in events:
        sku, qty, kind = event["sku"], event["qty"], event["type"]
        current = on_hand.get(sku, 0)
        if kind == "receive":
            on_hand[sku] = current + qty
        elif kind == "issue":
            on_hand[sku] = current - qty
        elif kind == "adjust":
            on_hand[sku] = current + qty
        elif kind == "count":
            on_hand[sku] = qty
        else:
            raise ValueError(f"unknown event type: {kind!r}")
    return {"on_hand": on_hand, "negative": sorted(s for s, q in on_hand.items() if q < 0)}
''',
         'Replay the events in order into a dict of on-hand quantities: receive and adjust add, issue subtracts, a count sets the value outright. Unknown event types raise instead of being silently ignored, and negative balances are reported for the planners.'),
        ('''import math
from fractions import Fraction


def stock(events: list[dict]) -> dict:
    on_hand = {}
    for event in events:
        sku, qty, kind = event["sku"], event["qty"], event["type"]
        current = on_hand.get(sku, 0)
        if kind == "receive":
            on_hand[sku] = current + qty
        elif kind == "issue":
            on_hand[sku] = current - qty
        elif kind == "adjust":
            on_hand[sku] = current + qty
        elif kind == "count":
            on_hand[sku] = qty
        else:
            raise ValueError(f"unknown event type: {kind!r}")
    return {"on_hand": on_hand, "negative": sorted(s for s, q in on_hand.items() if q < 0)}


def reorder(on_hand: dict, usage: dict, lead_time_days: int, safety_days: int,
            pack_size: int = 1) -> list[list]:
    plan = []
    for sku in sorted(usage):
        history = usage[sku][-30:]
        if not history:
            continue
        average = Fraction(sum(history), len(history))           # exact: no float surprises
        position = on_hand.get(sku, 0)
        if position > average * (lead_time_days + safety_days):
            continue
        qty = math.ceil(average * (lead_time_days + safety_days + 30) - position)
        qty = -(-qty // pack_size) * pack_size                    # round up to whole packs
        if qty > 0:
            plan.append([sku, qty])
    return plan
''',
         "Follow the planners' rules literally, one SKU at a time in sorted order. The average is a Fraction so 'at or below the reorder point' is exact (a float average can land a hair off). Ceil the quantity, then round up to whole packs with the -(-q // pack) idiom."),
        (None,
         'Two small changes in the same loop: the stock position adds open orders wherever on hand was used, and the quantity is raised to the supplier minimum before pack rounding, which the prompt says happens last.'),
    ],
    'rw-json-normalize': [
        ('''def _is_scalar(value) -> bool:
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
''',
         'A recursive walk that builds dotted paths: dicts recurse by key, lists of non-scalars recurse by index, and everything else (scalars, lists of scalars, empty dicts) is a leaf value.'),
        ('''import csv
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
    writer = csv.writer(out, lineterminator="\\n")
    writer.writerow(header)
    writer.writerows([_cell(value) for value in row] for row in rows)
    return out.getvalue()
''',
         'Rows: flatten every record, take the header from first-seen keys with dict.fromkeys (an ordered set), and look each column up with .get() so missing cells are None. CSV: reuse to_rows(), convert cells (None empty, strings as is, the rest json.dumps) and let csv.writer handle quoting.'),
        (None,
         "Unflattening builds a tree of _Branch nodes (a dict subclass, so a real {} leaf value can't be confused with an interior node) and detects prefix conflicts while inserting. A second pass turns branches whose keys are all digits into lists, checking the indexes are exactly 0..n-1, and rejects digits mixed with names."),
    ],
    'rw-config-diff': [
        ('''import json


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
''',
         "Walk both dicts together: a key only in old is a removal, only in new an addition, dicts on both sides recurse, and other values compare by their JSON text (so 1 and True, or 1 and 1.0, aren't mixed up). Sort by path so the review reads top to bottom."),
        ('''import copy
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
''',
         "Deep-copy the base once, then apply the override in place on that copy: None deletes, dicts recurse (into a fresh {} when there's no dict to merge into), anything else is a deep copy. Copying every value that goes in means the result shares nothing with the inputs."),
        (None,
         "Provenance mirrors the merge: _apply() is _merge_into() with a second tree of the same shape holding layer names at the leaves, updated in the same branches (deleting a key deletes its origin too). Collect the origin tree's leaves into dotted paths at the end. Merging layer by layer in place keeps it linear in the total size."),
    ],
    'rw-sales-report': [
        ('''import re
from datetime import date
from decimal import Decimal

DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
UNITS = re.compile(r"[0-9]+")
PRICE = re.compile(r"\\$?(?:[0-9]+|[0-9]{1,3}(?:,[0-9]{3})+)(?:\\.[0-9]{1,2})?")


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
''',
         'Validate each field with full-match regexes and date.fromisoformat (which catches 2026-02-30), then convert the price to integer cents with Decimal so no float ever touches money. A bad row raises inside _parse_row(), and parse_sales() counts it.'),
        ('''import re
from collections import defaultdict
from datetime import date
from decimal import Decimal

DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
UNITS = re.compile(r"[0-9]+")
PRICE = re.compile(r"\\$?(?:[0-9]+|[0-9]{1,3}(?:,[0-9]{3})+)(?:\\.[0-9]{1,2})?")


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
''',
         'Sum cents per (region, month) in one pass, then lay out the table: sorted regions, every calendar month from the first to the last (stepping month by month so gaps show as zeros), and totals with sum() and zip(*cells) for the columns.'),
        (None,
         "Rendering: build every cell as a string first, then each column's width is the longest cell, and ljust or rjust pads it. Movers: exact month-over-month changes as Fractions (skipping a zero previous month), each region's largest by absolute value, sorted, and rounded only for output."),
    ],
    'ml-inmemory-db': [
        ('''class InMemoryDB:
    """A key -> field -> value store."""

    def __init__(self) -> None:
        self._records: dict[str, dict[str, str]] = {}

    # ------------------------------------------------------------- level 1
    def set(self, timestamp: int, key: str, field: str, value: str) -> None:
        self._records.setdefault(key, {})[field] = value

    def get(self, timestamp: int, key: str, field: str) -> str | None:
        return self._records.get(key, {}).get(field)

    def delete(self, timestamp: int, key: str, field: str) -> bool:
        record = self._records.get(key)
        if record is None or field not in record:
            return False
        del record[field]
        if not record:                         # the last field: the record disappears
            del self._records[key]
        return True
''',
         'A dict of dicts is the whole model. The one rule to get right is that a record exists only while it has fields: delete removes the record when its last field goes, so later levels never see empty records.'),
        ('''class InMemoryDB:
    """A key -> field -> value store."""

    def __init__(self) -> None:
        self._records: dict[str, dict[str, str]] = {}

    # ------------------------------------------------------------- level 1
    def set(self, timestamp: int, key: str, field: str, value: str) -> None:
        self._records.setdefault(key, {})[field] = value

    def get(self, timestamp: int, key: str, field: str) -> str | None:
        return self._records.get(key, {}).get(field)

    def delete(self, timestamp: int, key: str, field: str) -> bool:
        record = self._records.get(key)
        if record is None or field not in record:
            return False
        del record[field]
        if not record:                         # the last field: the record disappears
            del self._records[key]
        return True

    # ------------------------------------------------------------- level 2
    def scan(self, timestamp: int, key: str) -> list[str]:
        return self.scan_by_prefix(timestamp, key, "")

    def scan_by_prefix(self, timestamp: int, key: str, prefix: str) -> list[str]:
        record = self._records.get(key, {})
        matches = sorted((field, value) for field, value in record.items() if field.startswith(prefix))
        return [f"{field}({value})" for field, value in matches]   # sort by field, then format
''',
         "Scans touch only the requested record. Sort (field, value) tuples and format afterwards, because sorting the formatted strings would put 'user id(...)' before 'user(...)'. scan() is scan_by_prefix() with an empty prefix."),
        ('''Entry = tuple[str, int | None]  # (value, expires_at or None for "never")


class InMemoryDB:
    """A key -> field -> value store with TTLs."""

    def __init__(self) -> None:
        self._records: dict[str, dict[str, Entry]] = {}

    @staticmethod
    def _alive(expires_at: int | None, timestamp: int) -> bool:
        return expires_at is None or timestamp < expires_at

    # ------------------------------------------------------------- level 1
    def set(self, timestamp: int, key: str, field: str, value: str) -> None:
        self._records.setdefault(key, {})[field] = (value, None)

    def get(self, timestamp: int, key: str, field: str) -> str | None:
        entry = self._records.get(key, {}).get(field)
        if entry is None or not self._alive(entry[1], timestamp):
            return None
        return entry[0]

    def delete(self, timestamp: int, key: str, field: str) -> bool:
        if self.get(timestamp, key, field) is None:
            return False
        record = self._records[key]
        del record[field]
        if not record:
            del self._records[key]
        return True

    # ------------------------------------------------------------- level 2
    def scan(self, timestamp: int, key: str) -> list[str]:
        return self.scan_by_prefix(timestamp, key, "")

    def scan_by_prefix(self, timestamp: int, key: str, prefix: str) -> list[str]:
        record = self._records.get(key, {})
        matches = sorted(
            (field, value)
            for field, (value, expires_at) in record.items()
            if field.startswith(prefix) and self._alive(expires_at, timestamp)
        )
        return [f"{field}({value})" for field, value in matches]

    # ------------------------------------------------------------- level 3
    def set_with_ttl(self, timestamp: int, key: str, field: str, value: str, ttl: int) -> None:
        self._records.setdefault(key, {})[field] = (value, timestamp + ttl)
''',
         "TTL changes the stored value, so every entry becomes (value, expires_at or None), and one _alive() check is applied wherever a field is read. Expired fields are filtered lazily on read instead of swept, so there's no background work. delete() reuses get(), so it inherits the expiry rule; a plain set() stores None, which removes any TTL."),
        (None,
         "A backup copies the visible fields with their remaining lifetime (expires_at - now). Backups are appended in time order, so restore() finds the latest one at or before the requested time with bisect, then rebuilds the records with fresh dicts (so later writes can't touch the stored backup) and expiries relative to the restore time."),
    ],
    'ml-bank-system': [
        ('''class Bank:
    """Accounts, deposits and transfers."""

    def __init__(self) -> None:
        self._balances: dict[str, int] = {}

    # ------------------------------------------------------------- level 1
    def create_account(self, timestamp: int, account_id: str) -> bool:
        if account_id in self._balances:
            return False
        self._balances[account_id] = 0
        return True

    def deposit(self, timestamp: int, account_id: str, amount: int) -> int | None:
        if account_id not in self._balances:
            return None
        self._balances[account_id] += amount
        return self._balances[account_id]

    def transfer(self, timestamp: int, source: str, target: str, amount: int) -> int | None:
        if (source == target or source not in self._balances or target not in self._balances
                or self._balances[source] < amount):
            return None                          # validate everything before changing anything
        self._balances[source] -= amount
        self._balances[target] += amount
        return self._balances[source]
''',
         "A balances dict. Every method validates first and only then changes state, which is what 'invalid requests change nothing' requires: a transfer checks both accounts, a distinct source and target, and the balance before moving money."),
        ('''from heapq import nsmallest


class Bank:
    """Accounts, deposits, transfers and top spenders."""

    def __init__(self) -> None:
        self._balances: dict[str, int] = {}
        self._outgoing: dict[str, int] = {}     # successful outgoing money per account

    # ------------------------------------------------------------- level 1
    def create_account(self, timestamp: int, account_id: str) -> bool:
        if account_id in self._balances:
            return False
        self._balances[account_id] = 0
        self._outgoing[account_id] = 0
        return True

    def deposit(self, timestamp: int, account_id: str, amount: int) -> int | None:
        if account_id not in self._balances:
            return None
        self._balances[account_id] += amount
        return self._balances[account_id]

    def transfer(self, timestamp: int, source: str, target: str, amount: int) -> int | None:
        if (source == target or source not in self._balances or target not in self._balances
                or self._balances[source] < amount):
            return None
        self._balances[source] -= amount
        self._balances[target] += amount
        self._outgoing[source] += amount
        return self._balances[source]

    # ------------------------------------------------------------- level 2
    def top_spenders(self, timestamp: int, n: int) -> list[str]:
        top = nsmallest(n, self._outgoing.items(), key=lambda item: (-item[1], item[0]))
        return [f"{account}({total})" for account, total in top]
''',
         'Keep a running outgoing total per account, updated where money leaves (transfers now, payments later). top_spenders() is nsmallest with key (-total, id), which gives the required order in O(accounts log n).'),
        ('''from collections import deque
from dataclasses import dataclass
from heapq import nsmallest
from itertools import count

DAY_MS = 86_400_000


@dataclass
class Payment:
    account: str
    amount: int
    due: int
    status: str = "pending"


class Bank:
    """Accounts, transfers and delayed payments."""

    def __init__(self) -> None:
        self._balances: dict[str, int] = {}
        self._outgoing: dict[str, int] = {}
        self._payments: dict[str, Payment] = {}
        self._pending: deque[Payment] = deque()  # creation order == due order
        self._ids = count(1)

    def _process_payments(self, timestamp: int) -> None:
        while self._pending and self._pending[0].due <= timestamp:
            payment = self._pending.popleft()
            if self._balances[payment.account] >= payment.amount:
                self._balances[payment.account] -= payment.amount
                self._outgoing[payment.account] += payment.amount
                payment.status = "executed"
            else:
                payment.status = "skipped"

    # ------------------------------------------------------------- level 1
    def create_account(self, timestamp: int, account_id: str) -> bool:
        self._process_payments(timestamp)
        if account_id in self._balances:
            return False
        self._balances[account_id] = 0
        self._outgoing[account_id] = 0
        return True

    def deposit(self, timestamp: int, account_id: str, amount: int) -> int | None:
        self._process_payments(timestamp)
        if account_id not in self._balances:
            return None
        self._balances[account_id] += amount
        return self._balances[account_id]

    def transfer(self, timestamp: int, source: str, target: str, amount: int) -> int | None:
        self._process_payments(timestamp)
        if (source == target or source not in self._balances or target not in self._balances
                or self._balances[source] < amount):
            return None
        self._balances[source] -= amount
        self._balances[target] += amount
        self._outgoing[source] += amount
        return self._balances[source]

    # ------------------------------------------------------------- level 2
    def top_spenders(self, timestamp: int, n: int) -> list[str]:
        self._process_payments(timestamp)
        top = nsmallest(n, self._outgoing.items(), key=lambda item: (-item[1], item[0]))
        return [f"{account}({total})" for account, total in top]

    # ------------------------------------------------------------- level 3
    def pay(self, timestamp: int, account_id: str, amount: int) -> str | None:
        self._process_payments(timestamp)
        if account_id not in self._balances:
            return None
        payment_id = f"payment{next(self._ids)}"
        payment = Payment(account_id, amount, timestamp + DAY_MS)
        self._payments[payment_id] = payment
        self._pending.append(payment)
        return payment_id

    def get_payment_status(self, timestamp: int, account_id: str, payment_id: str) -> str | None:
        self._process_payments(timestamp)
        payment = self._payments.get(payment_id)
        if account_id not in self._balances or payment is None or payment.account != account_id:
            return None
        return payment.status
''',
         "Delayed payments need a notion of time. Keep pending payments in a deque: they're created in timestamp order and all due exactly one day later, so creation order is due order. Every public method first calls _process_payments(timestamp), which runs everything due by then. A Payment dataclass holds the status, and ids come from a global counter."),
        (None,
         "Merging moves b's balance, outgoing total and payments to a. Payments store their account, so reassigning it makes pending ones charge a when due. Balance history needs every change recorded: _record() appends (time, balance) per account on every change, including a payment at its due time and None when an account is merged away. get_balance() is a bisect into that history."),
    ],
}
