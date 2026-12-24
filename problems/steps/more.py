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
    'ml-cloud-storage': [
        ('''class CloudStorage:
    def __init__(self) -> None:
        self.sizes: dict[str, int] = {}               # name -> size

    # ---------------------------------------------------------------- level 1
    def add_file(self, name: str, size: int) -> bool:
        if name in self.sizes:
            return False
        self.sizes[name] = size
        return True

    def get_file_size(self, name: str) -> int | None:
        return self.sizes.get(name)

    def delete_file(self, name: str) -> int | None:
        return self.sizes.pop(name, None)
''',
         "A dict from name to size covers level 1 in O(1) per call. dict.pop(name, None) returns the size or None, which is exactly delete_file's contract."),
        ('''import heapq


class CloudStorage:
    def __init__(self) -> None:
        self.sizes: dict[str, int] = {}               # name -> size

    # ---------------------------------------------------------------- level 1
    def add_file(self, name: str, size: int) -> bool:
        if name in self.sizes:
            return False
        self.sizes[name] = size
        return True

    def get_file_size(self, name: str) -> int | None:
        return self.sizes.get(name)

    def delete_file(self, name: str) -> int | None:
        return self.sizes.pop(name, None)

    # ---------------------------------------------------------------- level 2
    def get_n_largest(self, prefix: str, n: int) -> list[str]:
        matching = ((-size, name) for name, size in self.sizes.items() if name.startswith(prefix))
        return [f"{name}({-neg_size})" for neg_size, name in heapq.nsmallest(n, matching)]
''',
         'Filter by prefix and use heapq.nsmallest on (-size, name) tuples: largest size first, ties by name, and only O(matches log n) instead of sorting everything.'),
        ('''import heapq
from dataclasses import dataclass, field

ADMIN = "admin"


@dataclass
class User:
    capacity: int
    used: int = 0
    files: set[str] = field(default_factory=set)

    @property
    def remaining(self) -> int:
        return self.capacity - self.used


class CloudStorage:
    def __init__(self) -> None:
        self.sizes: dict[str, int] = {}               # name -> size, for every file
        self.owners: dict[str, str] = {}              # name -> owning user id ("admin" for level 1)
        self.users: dict[str, User] = {}              # regular users only; "admin" has no record

    # ---------------------------------------------------------------- level 1
    def add_file(self, name: str, size: int) -> bool:
        if name in self.sizes:
            return False
        self._store(ADMIN, name, size)
        return True

    def get_file_size(self, name: str) -> int | None:
        return self.sizes.get(name)

    def delete_file(self, name: str) -> int | None:
        if name not in self.sizes:
            return None
        size = self.sizes.pop(name)
        if user := self.users.get(self.owners.pop(name)):
            user.used -= size
            user.files.discard(name)
        return size

    def _store(self, owner: str, name: str, size: int) -> None:
        self.sizes[name] = size
        self.owners[name] = owner
        if user := self.users.get(owner):
            user.used += size
            user.files.add(name)

    # ---------------------------------------------------------------- level 2
    def get_n_largest(self, prefix: str, n: int) -> list[str]:
        matching = ((-size, name) for name, size in self.sizes.items() if name.startswith(prefix))
        return [f"{name}({-neg_size})" for neg_size, name in heapq.nsmallest(n, matching)]

    # ---------------------------------------------------------------- level 3
    def add_user(self, user_id: str, capacity: int) -> bool:
        if user_id == ADMIN or user_id in self.users:
            return False
        self.users[user_id] = User(capacity)
        return True

    def add_file_by(self, user_id: str, name: str, size: int) -> int | None:
        user = self.users.get(user_id)
        if user is None or name in self.sizes or size > user.remaining:
            return None
        self._store(user_id, name, size)
        return user.remaining

    def merge_user(self, user_id_1: str, user_id_2: str) -> int | None:
        if user_id_1 == user_id_2 or user_id_1 not in self.users or user_id_2 not in self.users:
            return None
        target, merged = self.users[user_id_1], self.users.pop(user_id_2)
        for name in merged.files:
            self.owners[name] = user_id_1
        target.files |= merged.files
        target.used += merged.used
        target.capacity += merged.capacity
        return target.remaining
''',
         "Ownership arrives, so add an owners map and a User dataclass (capacity, used, file set) with a remaining property. Funnel every insert through _store() and keep delete_file() updating the owner's usage, so the bookkeeping lives in two places only. 'admin' owns level 1 files and has no User record, which makes it unlimited for free."),
        (None,
         "A backup is a plain {name: size} copy of the user's files (a new dict, so later changes don't leak into it). Restoring deletes the user's current files through delete_file() and re-adds the backed-up ones through _store(), skipping names someone else now owns. merge_user() also drops the merged user's backup."),
    ],
    'ml-job-queue': [
        ('''import heapq
import itertools
from dataclasses import dataclass


@dataclass
class Job:
    job_id: str
    priority: int
    state: str = "queued"  # queued | running | cancelled
    seq: int = 0


class JobQueue:
    def __init__(self) -> None:
        self.jobs: dict[str, Job] = {}
        self.queue: list = []                # heap of (-priority, seq, job_id)
        self.seq = itertools.count()

    def submit(self, timestamp: int, job_id: str, priority: int) -> bool:
        if job_id in self.jobs:
            return False
        job = self.jobs[job_id] = Job(job_id, priority, seq=next(self.seq))
        heapq.heappush(self.queue, (-priority, job.seq, job_id))
        return True

    def next_job(self, timestamp: int) -> str | None:
        while self.queue:
            _, _, job_id = heapq.heappop(self.queue)
            job = self.jobs[job_id]
            if job.state == "queued":           # cancelled jobs are skipped lazily
                job.state = "running"
                return job_id
        return None

    def cancel(self, timestamp: int, job_id: str) -> bool:
        job = self.jobs.get(job_id)
        if job is None or job.state != "queued":
            return False
        job.state = "cancelled"                 # its heap entry is dropped when popped
        return True
''',
         'A heap of (-priority, seq, id) gives highest priority first and earliest submission among ties. Cancel just marks the job; its heap entry is discarded when it surfaces (lazy deletion), so nothing scans the queue.'),
        ('''import heapq
import itertools
from dataclasses import dataclass


@dataclass
class Job:
    job_id: str
    priority: int
    state: str = "queued"  # queued | running | done | dead | cancelled
    seq: int = 0           # enqueue order; a retry gets a fresh one (the back of its priority)
    failures: int = 0


class JobQueue:
    def __init__(self, max_retries: int = 2) -> None:
        self.max_retries = max_retries
        self.jobs: dict[str, Job] = {}
        self.queue: list = []                # heap of (-priority, seq, job_id)
        self.dead: list[str] = []
        self.seq = itertools.count()

    def _enqueue(self, job: Job) -> None:
        job.seq = next(self.seq)
        heapq.heappush(self.queue, (-job.priority, job.seq, job.job_id))

    def submit(self, timestamp: int, job_id: str, priority: int) -> bool:
        if job_id in self.jobs:
            return False
        job = self.jobs[job_id] = Job(job_id, priority)
        self._enqueue(job)
        return True

    def next_job(self, timestamp: int) -> str | None:
        while self.queue:
            _, seq, job_id = heapq.heappop(self.queue)
            job = self.jobs[job_id]
            if job.state == "queued" and job.seq == seq:   # skip stale entries
                job.state = "running"
                return job_id
        return None

    def cancel(self, timestamp: int, job_id: str) -> bool:
        job = self.jobs.get(job_id)
        if job is None or job.state != "queued":
            return False
        job.state = "cancelled"
        return True

    def complete(self, timestamp: int, job_id: str, ok: bool) -> bool:
        job = self.jobs.get(job_id)
        if job is None or job.state != "running":
            return False
        if ok:
            job.state = "done"
        else:
            job.failures += 1
            if job.failures <= self.max_retries:
                job.state = "queued"
                self._enqueue(job)              # a fresh seq: the back of its priority
            else:
                job.state = "dead"
                self.dead.append(job_id)
        return True

    def get_dead_letters(self, timestamp: int) -> list[str]:
        return list(self.dead)
''',
         "A retry goes to the back of its priority, which is the same as re-submitting it: give it a fresh seq and push again. The old heap entry becomes stale, so next_job() checks that the popped seq matches the job's current one. Dead jobs go to a list in order."),
        ('''import heapq
import itertools
from collections import Counter, defaultdict
from dataclasses import dataclass

NO_LIMIT = float("inf")


@dataclass
class Job:
    job_id: str
    priority: int
    tenant: str
    state: str = "queued"  # queued | running | done | dead | cancelled
    seq: int = 0           # enqueue order; a retry gets a fresh one (the back of its priority)
    failures: int = 0


class JobQueue:
    def __init__(self, max_retries: int = 2) -> None:
        self.max_retries = max_retries
        self.jobs: dict[str, Job] = {}
        self.queues: defaultdict[str, list] = defaultdict(list)  # tenant -> heap of (-priority, seq, job_id)
        self.ready: list = []                # heap of (-priority, seq, job_id, tenant): heads of tenants with room
        self.listed: dict[str, tuple] = {}   # tenant -> its head that is currently in self.ready
        self.limits: dict[str, int] = {}
        self.running: Counter[str] = Counter()
        self.dead: list[str] = []
        self.seq = itertools.count()

    # ---------------------------------------------------------------- public API
    def submit(self, timestamp: int, job_id: str, priority: int, tenant: str = "default") -> bool:
        if job_id in self.jobs:
            return False
        job = self.jobs[job_id] = Job(job_id, priority, tenant)
        self._enqueue(job)
        return True

    def next_job(self, timestamp: int) -> str | None:
        while self.ready:
            neg_priority, seq, job_id, tenant = heapq.heappop(self.ready)
            if self.listed.get(tenant) != (neg_priority, seq, job_id):
                continue  # stale: the tenant's head changed or it ran out of room
            del self.listed[tenant]
            heapq.heappop(self.queues[tenant])  # the listed entry is always the tenant's head
            job = self.jobs[job_id]
            self._set_state(job, "running")
            self.running[tenant] += 1
            self._refresh(tenant)
            return job_id
        return None

    def cancel(self, timestamp: int, job_id: str) -> bool:
        job = self.jobs.get(job_id)
        if job is None or job.state != "queued":
            return False
        self._set_state(job, "cancelled")
        self._refresh(job.tenant)
        return True

    def complete(self, timestamp: int, job_id: str, ok: bool) -> bool:
        job = self.jobs.get(job_id)
        if job is None or job.state != "running":
            return False
        self._finish(job, ok)
        return True

    def get_dead_letters(self, timestamp: int) -> list[str]:
        return list(self.dead)

    def set_limit(self, timestamp: int, tenant: str, n: int) -> None:
        self.limits[tenant] = n
        self._refresh(tenant)

    # ---------------------------------------------------------------- internals
    def _set_state(self, job: Job, state: str) -> None:
        job.state = state

    def _enqueue(self, job: Job) -> None:
        job.seq = next(self.seq)
        heapq.heappush(self.queues[job.tenant], (-job.priority, job.seq, job.job_id))
        self._refresh(job.tenant)

    def _finish(self, job: Job, ok: bool) -> None:
        self.running[job.tenant] -= 1
        if ok:
            self._set_state(job, "done")
        else:
            job.failures += 1
            if job.failures <= self.max_retries:
                self._set_state(job, "queued")
                self._enqueue(job)
            else:
                self._set_state(job, "dead")
                self.dead.append(job.job_id)
        self._refresh(job.tenant)

    def _is_live(self, entry: tuple) -> bool:
        job = self.jobs[entry[2]]
        return job.state == "queued" and job.seq == entry[1]

    def _refresh(self, tenant: str) -> None:
        """Keep the tenant's live head in self.ready exactly when the tenant has room."""
        queue = self.queues[tenant]
        while queue and not self._is_live(queue[0]):
            heapq.heappop(queue)
        if queue and self.running[tenant] < self.limits.get(tenant, NO_LIMIT):
            if self.listed.get(tenant) != queue[0]:
                self.listed[tenant] = queue[0]
                heapq.heappush(self.ready, (*queue[0], tenant))
        else:
            self.listed.pop(tenant, None)
''',
         "Per-tenant limits mean the best job overall may be ineligible. Keep one heap per tenant, plus a 'ready' heap holding only the head of each tenant that has room. _refresh(tenant) is the single place that keeps this true; it's called whenever a tenant's queue, running count or limit changes. Blocked tenants' jobs keep their order because they stay in their own heap."),
        (None,
         "Timeouts are another lazy heap: (deadline, start, job_id) pushed when a job starts. Every public method first calls _expire(timestamp), which fails the jobs whose deadline has passed through the same _finish() path as complete(ok=False), in deadline order. Stats come from a Counter maintained in _set_state(), so they're O(1)."),
    ],
    'mp-durable-cache': [
        ('''import json
from collections import OrderedDict


class LRUCache:
    """Memoizes func(*args, **kwargs) results, evicting the least recently used entry."""

    def __init__(self, capacity: int):
        self.capacity = capacity
        self.cache = OrderedDict()

    def generate_key(self, func, *args, **kwargs):
        # JSON with sorted keys: hashable, independent of kwarg order, works for lists/dicts,
        # and keeps positional and keyword arguments apart.
        return (
            func.__name__,
            json.dumps(args, sort_keys=True, default=repr),
            json.dumps(kwargs, sort_keys=True, default=repr),
        )

    def call(self, func, *args, **kwargs):
        key = self.generate_key(func, *args, **kwargs)
        if key in self.cache:
            self.cache.move_to_end(key)
            return self.cache[key]
        value = func(*args, **kwargs)
        self.cache[key] = value
        if len(self.cache) > self.capacity:
            self.cache.popitem(last=False)
        return value
''',
         'The starter key has three bugs: kwargs values without their names (f(a=1) and f(b=1) collide), positional and keyword arguments mixed together (f(1) and f(a=1) collide), and unhashable lists or dicts crash the dict lookup. Serialising args and kwargs separately with json.dumps(sort_keys=True) fixes all three and ignores kwarg order.'),
        ('''import json
import os
from collections import OrderedDict


class LRUCache:
    """Memoizes func(*args, **kwargs) results, evicting the least recently used entry.

    With a log_path, every access is appended to a JSON-lines log so the cache (values and
    LRU order) survives a crash.
    """

    def __init__(self, capacity: int, log_path: str | None = None):
        self.capacity = capacity
        self.cache = OrderedDict()
        self.log_path = log_path
        self._log = None
        if log_path:
            self._replay()
            self._log = open(log_path, "a", encoding="utf-8")

    def generate_key(self, func, *args, **kwargs):
        # JSON with sorted keys: hashable, independent of kwarg order, works for lists/dicts,
        # and keeps positional and keyword arguments apart.
        return (
            func.__name__,
            json.dumps(args, sort_keys=True, default=repr),
            json.dumps(kwargs, sort_keys=True, default=repr),
        )

    def call(self, func, *args, **kwargs):
        key = self.generate_key(func, *args, **kwargs)
        if key in self.cache:
            self.cache.move_to_end(key)
            self._append({"k": list(key)})  # a hit only needs to record recency
            return self.cache[key]
        value = func(*args, **kwargs)
        self._store(key, value)
        self._append({"k": list(key), "v": value})
        return value

    # -- internals ---------------------------------------------------------------
    def _store(self, key, value):
        self.cache[key] = value
        self.cache.move_to_end(key)
        if len(self.cache) > self.capacity:
            self.cache.popitem(last=False)

    def _append(self, record):
        if self._log:
            self._log.write(json.dumps(record) + "\\n")
            self._log.flush()
            os.fsync(self._log.fileno())

    def _replay(self):
        if not os.path.exists(self.log_path):
            return
        with open(self.log_path, encoding="utf-8") as f:
            for line in f:
                try:
                    record = json.loads(line)
                    key = tuple(record["k"])
                except (ValueError, KeyError, TypeError):
                    continue  # torn write from a crash
                if "v" in record:
                    self._store(key, record["v"])
                elif key in self.cache:
                    self.cache.move_to_end(key)
''',
         "Durability with O(1) cost per call is an append-only log: one JSON line per access, flushed and fsynced before returning. A miss logs the value; a hit logs only the key, because recency is all that changed. Recovery replays the log through the same _store() and move_to_end() logic, so LRU order comes back exactly; a line that doesn't parse is a torn write and is skipped."),
        (None,
         'Compaction rewrites the log as one line per live entry in LRU-to-MRU order, which replays to the same state. Write it to a temp file, fsync, then os.replace() it over the log: the swap is atomic, so a crash leaves either the old log or the new one, never half of each.'),
    ],
    'mp-ip-iterator': [
        ('''def ip_to_int(ip: str) -> int:
    a, b, c, d = (int(x) for x in ip.split("."))
    return (a << 24) | (b << 16) | (c << 8) | d


def int_to_ip(n: int) -> str:
    return ".".join(str((n >> shift) & 255) for shift in (24, 16, 8, 0))


class IPV4Iterator:
    def __init__(self, ip: str) -> None:
        self.current = ip_to_int(ip)           # work with a 32-bit integer, not 4 octets

    def __iter__(self) -> "IPV4Iterator":
        return self

    def __next__(self) -> str:
        if self.current > 0xFFFFFFFF:
            raise StopIteration
        ip = int_to_ip(self.current)
        self.current += 1
        return ip
''',
         'Convert the dotted quad to a 32-bit integer once; incrementing an integer is trivial, while carrying across octets by hand is where bugs live. __next__ formats the current value and stops past 255.255.255.255.'),
        ('''def ip_to_int(ip: str) -> int:
    a, b, c, d = (int(x) for x in ip.split("."))
    return (a << 24) | (b << 16) | (c << 8) | d


def int_to_ip(n: int) -> str:
    return ".".join(str((n >> shift) & 255) for shift in (24, 16, 8, 0))


class IPV4Iterator:
    def __init__(self, ip: str, reverse: bool = False) -> None:
        self.current = ip_to_int(ip)
        self.low, self.high = 0, 0xFFFFFFFF
        self.delta = -1 if reverse else 1

    def __iter__(self) -> "IPV4Iterator":
        return self

    def __next__(self) -> str:
        if not self.low <= self.current <= self.high:   # one check covers both directions
            raise StopIteration
        ip = int_to_ip(self.current)
        self.current += self.delta
        return ip
''',
         "Generalise to a direction and bounds: delta is +1 or -1, and one 'low <= current <= high' check stops both ways. That shape is what the next parts plug into."),
        ('''def ip_to_int(ip: str) -> int:
    a, b, c, d = (int(x) for x in ip.split("."))
    return (a << 24) | (b << 16) | (c << 8) | d


def int_to_ip(n: int) -> str:
    return ".".join(str((n >> shift) & 255) for shift in (24, 16, 8, 0))


class IPV4Iterator:
    def __init__(self, ip_or_cidr: str, reverse: bool = False) -> None:
        ip, _, prefix = ip_or_cidr.partition("/")
        self.current = ip_to_int(ip)
        if prefix:
            host_bits = 32 - int(prefix)
            network = self.current & ((0xFFFFFFFF << host_bits) & 0xFFFFFFFF)
            self.low, self.high = network, network + (1 << host_bits) - 1
        else:
            self.low, self.high = 0, 0xFFFFFFFF
        self.delta = -1 if reverse else 1

    def __iter__(self) -> "IPV4Iterator":
        return self

    def __next__(self) -> str:
        if not self.low <= self.current <= self.high:
            raise StopIteration
        ip = int_to_ip(self.current)
        self.current += self.delta
        return ip
''',
         "A CIDR block only changes the bounds: mask off the host bits for the network address, and the broadcast is network + 2^host_bits - 1. The iteration code doesn't change."),
        ('''def ip_to_int(ip: str) -> int:
    a, b, c, d = (int(x) for x in ip.split("."))
    return (a << 24) | (b << 16) | (c << 8) | d


def int_to_ip(n: int) -> str:
    return ".".join(str((n >> shift) & 255) for shift in (24, 16, 8, 0))


class IPV4Iterator:
    def __init__(self, ip_or_cidr: str, reverse: bool = False, step: int = 1) -> None:
        if step <= 0:
            raise ValueError("step must be positive")
        ip, _, prefix = ip_or_cidr.partition("/")
        self.current = ip_to_int(ip)
        if prefix:
            host_bits = 32 - int(prefix)
            network = self.current & ((0xFFFFFFFF << host_bits) & 0xFFFFFFFF)
            self.low, self.high = network, network + (1 << host_bits) - 1
        else:
            self.low, self.high = 0, 0xFFFFFFFF
        self.delta = -step if reverse else step

    def __iter__(self) -> "IPV4Iterator":
        return self

    def __next__(self) -> str:
        if not self.low <= self.current <= self.high:
            raise StopIteration
        ip = int_to_ip(self.current)
        self.current += self.delta
        return ip

    def next_batch(self, size: int) -> list[str]:
        batch = []
        for _ in range(size):
            try:
                batch.append(next(self))
            except StopIteration:
                break
        return batch
''',
         'Step is the size of delta, and the same bounds check stops before overshooting. next_batch() just calls next() up to size times and stops early at StopIteration.'),
        (None,
         "Greedy from the low end: the largest block that can start at low is limited by low's alignment (its lowest set bit, low & -low) and by how many addresses are left. Halve until it fits, emit it, and move on. The prefix length is 33 minus the size's bit length."),
    ],
    'mp-monster-battle': [
        ('''class Monster:
    def __init__(self, name: str, health: int, attack: int):
        self.name = name
        self.health = health
        self.attack = attack

    def is_alive(self) -> bool:
        return self.health > 0

    def take_damage(self, damage: int) -> None:
        self.health -= damage


class Team:
    def __init__(self, name: str, monsters: list[Monster]):
        self.name = name
        self.monsters = monsters

    def get_first_alive(self) -> Monster | None:
        return next((m for m in self.monsters if m.is_alive()), None)

    def is_defeated(self) -> bool:
        return not any(m.is_alive() for m in self.monsters)


def battle(team_a: Team, team_b: Team) -> list[str]:
    events = [f"Battle begins: {team_a.name} vs {team_b.name}"]
    attacking, defending = team_a, team_b
    while not team_a.is_defeated() and not team_b.is_defeated():
        attacker, defender = attacking.get_first_alive(), defending.get_first_alive()
        defender.take_damage(attacker.attack)
        outcome = (f"{defender.name} has {defender.health} HP remaining." if defender.is_alive()
                   else f"{defender.name} is eliminated!")
        events.append(f"{attacker.name} attacks {defender.name} for {attacker.attack} damage. {outcome}")
        attacking, defending = defending, attacking    # alternate turns

    winner = team_a if team_b.is_defeated() else team_b
    events.append(f"Battle ends: {winner.name} wins!")
    return events
''',
         "Small classes with one job each: Monster holds its own health, Team answers who's next and whether it's beaten, and battle() just alternates turns and writes the log. Swapping attacking and defending each turn avoids duplicating the turn logic."),
        ('''from enum import Enum


class MonsterType(Enum):
    FIRE = "Fire"
    WATER = "Water"
    GRASS = "Grass"
    ELECTRIC = "Electric"


# (attacker type, defender type) -> damage multiplier; anything missing is 1x
TYPE_CHART = {
    (MonsterType.FIRE, MonsterType.GRASS): 2.0,
    (MonsterType.FIRE, MonsterType.WATER): 0.5,
    (MonsterType.WATER, MonsterType.FIRE): 2.0,
    (MonsterType.WATER, MonsterType.GRASS): 0.5,
    (MonsterType.GRASS, MonsterType.WATER): 2.0,
    (MonsterType.GRASS, MonsterType.FIRE): 0.5,
    (MonsterType.ELECTRIC, MonsterType.WATER): 2.0,
}


class Monster:
    def __init__(self, name: str, health: int, attack: int, monster_type: MonsterType | None = None):
        self.name = name
        self.health = health
        self.attack = attack
        self.monster_type = monster_type

    def is_alive(self) -> bool:
        return self.health > 0

    def take_damage(self, damage: int) -> None:
        self.health -= damage

    def calculate_damage(self, defender: "Monster") -> int:
        multiplier = TYPE_CHART.get((self.monster_type, defender.monster_type), 1.0)
        return int(self.attack * multiplier)


class Team:
    def __init__(self, name: str, monsters: list[Monster]):
        self.name = name
        self.monsters = monsters

    def get_first_alive(self) -> Monster | None:
        return next((m for m in self.monsters if m.is_alive()), None)

    def is_defeated(self) -> bool:
        return not any(m.is_alive() for m in self.monsters)


def battle(team_a: Team, team_b: Team) -> list[str]:
    events = [f"Battle begins: {team_a.name} vs {team_b.name}"]
    attacking, defending = team_a, team_b
    while not team_a.is_defeated() and not team_b.is_defeated():
        attacker, defender = attacking.get_first_alive(), defending.get_first_alive()
        damage = attacker.calculate_damage(defender)
        defender.take_damage(damage)

        note = ""
        if damage > attacker.attack:
            note = " (Super effective!)"
        elif damage < attacker.attack:
            note = " (Not very effective...)"
        outcome = (f"{defender.name} has {defender.health} HP remaining." if defender.is_alive()
                   else f"{defender.name} is eliminated!")
        events.append(f"{attacker.name} attacks {defender.name} for {damage} damage{note}. {outcome}")
        attacking, defending = defending, attacking

    winner = team_a if team_b.is_defeated() else team_b
    events.append(f"Battle ends: {winner.name} wins!")
    return events
''',
         'Damage now depends on both monsters, so it moves onto Monster as calculate_damage(), driven by a TYPE_CHART dict keyed by (attacker type, defender type) with 1x as the default. An enum keeps the types closed. The note in the log compares the damage with the base attack.'),
        (None,
         'Smart targeting is a choice of attacker, so it belongs on Team: get_best_attacker() is max() over the living monsters by damage to the defender, and max() keeps the first of equal values, which is the required tie-break. battle() picks one or the other attacker based on the flag.'),
    ],
    'mp-file-dedup': [
        ('''import hashlib
import os
from collections import defaultdict


def _digest(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(1 << 16):        # stream: files can be larger than memory
            h.update(chunk)
    return h.hexdigest()


def find_duplicate_files(root_path: str) -> list[list[str]]:
    groups = defaultdict(list)
    for dirpath, _dirnames, filenames in os.walk(root_path):
        for name in filenames:
            path = os.path.join(dirpath, name)
            groups[_digest(path)].append(path)
    return [paths for paths in groups.values() if len(paths) > 1]
''',
         "Walk with os.walk, hash every file's contents (streamed in chunks so big files don't fill memory) and group paths by digest. Groups of two or more are the duplicates."),
        ('''import hashlib
import os
from collections import defaultdict


def _digest(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(1 << 16):
            h.update(chunk)
    return h.hexdigest()


def find_duplicate_files(root_path: str) -> list[list[str]]:
    groups = defaultdict(list)
    for dirpath, _dirnames, filenames in os.walk(root_path):   # os.walk doesn't follow dir links
        for name in filenames:
            path = os.path.join(dirpath, name)
            if os.path.islink(path):
                continue                       # file links, broken links: never reported
            try:
                groups[_digest(path)].append(path)
            except OSError:
                continue                       # unreadable: skip it
    return [paths for paths in groups.values() if len(paths) > 1]
''',
         "os.walk doesn't descend into directory symlinks by default, which handles links to directories and loops. Links to files and broken links still show up as names, so skip them with islink(). Any OSError while reading means unreadable: skip, don't crash."),
        (None,
         'Filter cheaply before reading: group by size first (a unique size is never opened), then by a hash of the first 1 KB, and only hash whole files that still collide. _split() runs one grouping step and drops singletons and unreadable files, so the pipeline is size -> prefix -> full content. Empty files of equal size are equal without reading.'),
    ],
    'mp-cluster-messages': [
        ('''class Node:
    def __init__(self, node_id: str, children: list[str], parent: str | None):
        self.node_id = node_id
        self.children = children
        self.parent = parent
        self._runs = 0
        self._pending = {}     # request id -> [children still to answer, total so far]

    def sendAsyncMessage(self, node_id: str, message: str) -> None:
        """Provided by the cluster (the tests replace it)."""

    def receiveMessage(self, fromNodeId: str | None, message: str) -> None:
        if fromNodeId is None:                      # "count" from outside, to the root
            self._runs += 1
            self._start(f"count-{self._runs}")      # a fresh id per job: jobs can repeat
            return
        kind, rid, *rest = message.split("|")
        if kind == "REQ":
            self._start(rid)
            return
        state = self._pending[rid]
        state[0] -= 1
        state[1] += int(rest[0])
        if state[0] == 0:
            del self._pending[rid]
            self._finish(rid, state[1])

    def _start(self, rid: str) -> None:
        if not self.children:
            self._finish(rid, 0)
            return
        self._pending[rid] = [len(self.children), 0]
        for child in self.children:
            self.sendAsyncMessage(child, f"REQ|{rid}")

    def _finish(self, rid: str, below: int) -> None:
        count = 1 + below                           # this node plus its subtree
        if self.parent is None:
            print(count)
        else:
            self.sendAsyncMessage(self.parent, f"RES|{rid}|{count}")
''',
         "Fan out and aggregate: a request goes down to every child, each node waits for all its children's replies and sends 1 + their sum up. Replies are asynchronous, so keep pending state per request id; a fresh id per job keeps repeated jobs apart. Leaves answer immediately, and only the root prints."),
        ('''class Node:
    def __init__(self, node_id: str, children: list[str], parent: str | None):
        self.node_id = node_id
        self.children = children
        self.parent = parent
        self._runs = 0
        self._pending = {}     # request id -> {"waiting": count, "results": {child: payload}}

    def sendAsyncMessage(self, node_id: str, message: str) -> None:
        """Provided by the cluster (the tests replace it)."""

    def receiveMessage(self, fromNodeId: str | None, message: str) -> None:
        if fromNodeId is None:                      # a request from outside, to the root
            self._runs += 1
            self._start(message, f"{message}-{self._runs}")
            return
        parts = message.split("|", 3)
        if parts[0] == "REQ":
            self._start(parts[1], parts[2])
            return
        _, kind, rid, payload = parts
        state = self._pending[rid]
        state["waiting"] -= 1
        state["results"][fromNodeId] = payload      # keyed by child: replies arrive in any order
        if not state["waiting"]:
            del self._pending[rid]
            self._finish(kind, rid, state["results"])

    def _start(self, kind: str, rid: str) -> None:
        if not self.children:
            self._finish(kind, rid, {})
            return
        self._pending[rid] = {"waiting": len(self.children), "results": {}}
        for child in self.children:
            self.sendAsyncMessage(child, f"REQ|{kind}|{rid}")

    def _finish(self, kind: str, rid: str, results: dict) -> None:
        if kind == "count":
            answer = str(1 + sum(int(v) for v in results.values()))
        else:
            inner = ",".join(results[c] for c in self.children)   # children's order, not arrival
            answer = f"{self.node_id}({inner})" if self.children else self.node_id
        if self.parent is None:
            print(answer)
        else:
            self.sendAsyncMessage(self.parent, f"RES|{kind}|{rid}|{answer}")
''',
         "A second job type uses the same fan-out, so the message carries the kind and _finish() decides how to combine results. Topology needs the children's answers in the children list's order, not arrival order, so replies are stored by child id."),
        (None,
         'Duplicates break counters: a repeated reply would be counted twice and a repeated request would start the job again. So track waiting children as a set (a reply from a child that already answered, or for a finished request, is ignored) and remember which request ids each node has already started.'),
    ],
    'mp-gpu-credits': [
        ('''class GPUCredit:
    def __init__(self):
        self._grants = []                  # (start, end) inclusive, amount

    def add_credit(self, credit_id: str, amount: int, timestamp: int, expiration: int) -> None:
        self._grants.append((timestamp, timestamp + expiration, amount))

    def get_balance(self, timestamp: int) -> int | None:
        active = [amount for start, end, amount in self._grants if start <= timestamp <= end]
        return sum(active) if active else None   # order of recording doesn't matter
''',
         "Without usage, the balance at t is just the sum of the grants active at t (inclusive at both ends), so out-of-order recording doesn't matter at all."),
        ('''import heapq


class GPUCredit:
    def __init__(self):
        self._events = []                 # (timestamp, kind, payload), in recording order

    def add_credit(self, credit_id: str, amount: int, timestamp: int, expiration: int) -> None:
        self._events.append((timestamp, "add", (amount, timestamp + expiration)))

    def subtract(self, amount: int, timestamp: int) -> None:
        self._events.append((timestamp, "sub", amount))

    def get_balance(self, timestamp: int) -> int | None:
        """Replay every event up to `timestamp` in time order, from scratch."""
        heap, debt, max_end = [], 0, float("-inf")   # heap: [expires_at, seq, remaining]
        for seq, (t, kind, payload) in enumerate(sorted(self._events, key=lambda e: e[0])):
            if t > timestamp:
                break
            while heap and heap[0][0] < t:            # drop grants expired before t
                heapq.heappop(heap)
            if kind == "add":
                amount, expires_at = payload
                max_end = max(max_end, expires_at)
                paid = min(debt, amount)              # new credit pays off old debt first
                debt -= paid
                heapq.heappush(heap, [expires_at, seq, amount - paid])
            else:
                amount = payload
                while amount and heap:                # soonest-expiring grant first
                    used = min(heap[0][2], amount)
                    heap[0][2] -= used
                    amount -= used
                    if heap[0][2] == 0:
                        heapq.heappop(heap)
                debt += amount                        # the shortfall becomes debt
        while heap and heap[0][0] < timestamp:
            heapq.heappop(heap)
        balance = sum(g[2] for g in heap) - debt
        if max_end < timestamp or balance < 0:
            return None
        return balance
''',
         'Usage makes history matter: which grants are burned depends on what happened before. The simplest correct approach is to replay every event up to t in time order on each query: a heap of live grants by expiry (burn the soonest first), expiry before each event, and a debt counter that later grants pay off first.'),
        (None,
         'Replaying from scratch on every query is O(events) per call, too slow for 12,000 calls. Keep the replay state between calls and only apply new events: events stay in a sorted list (insort), and a query at or after the last one advances incrementally. An event or query in the past resets the state, which keeps the out-of-order behaviour correct and costs nothing when calls arrive in time order. A running total avoids re-summing the heap.'),
    ],
    'ai-llm-client': [
        ('''import requests

MODEL = "claude-opus-5-5"


def _post(base_url: str, api_key: str, body: dict) -> dict:
    headers = {"x-api-key": api_key, "anthropic-version": "2023-06-01", "content-type": "application/json"}
    resp = requests.post(f"{base_url}/llm/v1/messages", headers=headers, json=body, timeout=30)
    if resp.status_code != 200:
        error = resp.json().get("error", {})
        raise RuntimeError(f"LLM API error {resp.status_code} {error.get('type')}: {error.get('message')}")
    return resp.json()


def _text(message: dict) -> str:
    return "".join(b["text"] for b in message["content"] if b["type"] == "text")   # skip non-text blocks


def complete(base_url: str, api_key: str, prompt: str, system: str | None = None) -> str:
    body = {"model": MODEL, "max_tokens": 1024, "messages": [{"role": "user", "content": prompt}]}
    if system:
        body["system"] = system
    return _text(_post(base_url, api_key, body))
''',
         'One POST with the three headers and a messages body; add system only when given. A reply can hold several content blocks, so join the text blocks and skip the rest. Turn a non-200 into an exception that names the error type and message.'),
        ('''import time

import requests

MODEL = "claude-opus-5-5"
RETRYABLE = {429, 500, 502, 503, 504, 529}
MAX_RETRIES = 4


def _post(base_url: str, api_key: str, body: dict) -> dict:
    headers = {"x-api-key": api_key, "anthropic-version": "2023-06-01", "content-type": "application/json"}
    for attempt in range(MAX_RETRIES + 1):
        resp = requests.post(f"{base_url}/llm/v1/messages", headers=headers, json=body, timeout=30)
        if resp.status_code not in RETRYABLE or attempt == MAX_RETRIES:
            break
        retry_after = resp.headers.get("retry-after")
        time.sleep(float(retry_after) if retry_after else 0.05 * 2 ** attempt)
    if resp.status_code != 200:
        error = resp.json().get("error", {})
        raise RuntimeError(f"LLM API error {resp.status_code} {error.get('type')}: {error.get('message')}")
    return resp.json()


def _text(message: dict) -> str:
    return "".join(b["text"] for b in message["content"] if b["type"] == "text")


def complete(base_url: str, api_key: str, prompt: str, system: str | None = None) -> str:
    body = {"model": MODEL, "max_tokens": 1024, "messages": [{"role": "user", "content": prompt}]}
    if system:
        body["system"] = system
    return _text(_post(base_url, api_key, body))
''',
         'Retry inside _post() so every caller gets it: loop up to 5 attempts, retry only the retryable statuses, sleep for retry-after when the server sends it and exponential backoff otherwise. Anything else breaks out of the loop at once and raises.'),
        ('''import json
import re
import time
from datetime import date

import requests

MODEL = "claude-opus-5-5"
RETRYABLE = {429, 500, 502, 503, 504, 529}
MAX_RETRIES = 4


def _post(base_url: str, api_key: str, body: dict) -> dict:
    headers = {"x-api-key": api_key, "anthropic-version": "2023-06-01", "content-type": "application/json"}
    for attempt in range(MAX_RETRIES + 1):
        resp = requests.post(f"{base_url}/llm/v1/messages", headers=headers, json=body, timeout=30)
        if resp.status_code not in RETRYABLE or attempt == MAX_RETRIES:
            break
        retry_after = resp.headers.get("retry-after")
        time.sleep(float(retry_after) if retry_after else 0.05 * 2 ** attempt)
    if resp.status_code != 200:
        error = resp.json().get("error", {})
        raise RuntimeError(f"LLM API error {resp.status_code} {error.get('type')}: {error.get('message')}")
    return resp.json()


def _text(message: dict) -> str:
    return "".join(b["text"] for b in message["content"] if b["type"] == "text")


def complete(base_url: str, api_key: str, prompt: str, system: str | None = None) -> str:
    body = {"model": MODEL, "max_tokens": 1024, "messages": [{"role": "user", "content": prompt}]}
    if system:
        body["system"] = system
    return _text(_post(base_url, api_key, body))


def _parse_invoice(reply: str) -> tuple[dict | None, str]:
    """Return (invoice, "") if the reply holds a valid invoice, else (None, what's wrong)."""
    match = re.search(r"\\{.*\\}", reply, re.DOTALL)
    if not match:
        return None, "no JSON object found"
    try:
        data = json.loads(match.group())
    except ValueError as exc:
        return None, f"invalid JSON: {exc}"
    problems = []
    if not isinstance(data.get("vendor"), str) or not data["vendor"]:
        problems.append("vendor must be a non-empty string")
    total = data.get("total")
    if isinstance(total, bool) or not isinstance(total, (int, float)) or total < 0:
        problems.append("total must be a non-negative number")
    try:
        date.fromisoformat(data.get("due_date"))
        if not re.fullmatch(r"\\d{4}-\\d{2}-\\d{2}", data["due_date"]):
            raise ValueError
    except (TypeError, ValueError):
        problems.append("due_date must be a YYYY-MM-DD date")
    if problems:
        return None, "; ".join(problems)
    return {"vendor": data["vendor"], "total": float(total), "due_date": data["due_date"]}, ""


def extract_invoice(base_url: str, api_key: str, document: str) -> dict:
    messages = [{"role": "user", "content": (
        "Extract the invoice fields from the document below. Reply with only a JSON object with keys "
        '"vendor" (string), "total" (number) and "due_date" (YYYY-MM-DD).\\n\\n' + document)}]
    for _attempt in range(3):
        reply = _text(_post(base_url, api_key, {"model": MODEL, "max_tokens": 1024, "messages": messages}))
        invoice, problem = _parse_invoice(reply)
        if invoice:
            return invoice
        messages += [{"role": "assistant", "content": reply},
                     {"role": "user", "content": f"That wasn't valid: {problem}. Reply with only the corrected JSON object."}]
    raise ValueError(f"model never produced a valid invoice: {problem}")
''',
         "Validation and repair: pull the first {...} span out of the reply (handles code fences and surrounding prose), parse it, check each field, and collect what's wrong. If invalid, append the model's reply and a correction message to the same conversation and ask again, at most 3 requests in total."),
        (None,
         'Concurrency with a cap is exactly a thread pool with max_workers=max_concurrency, and pool.map() returns results in input order. Threads suit this because the work is waiting on HTTP; retries still happen per request inside complete().'),
    ],
    'ai-agent-loop': [
        ('''import requests

MODEL = "claude-opus-5-5"


def _call(base_url, api_key, messages, tool_specs):
    resp = requests.post(
        f"{base_url}/llm/v1/messages",
        headers={"x-api-key": api_key, "anthropic-version": "2023-06-01"},
        json={"model": MODEL, "max_tokens": 4096, "tools": tool_specs, "messages": messages},
        timeout=30,
    )
    if resp.status_code != 200:
        raise RuntimeError(f"LLM API error {resp.status_code}: {resp.text}")
    return resp.json()


def _text(reply):
    return "".join(b["text"] for b in reply["content"] if b["type"] == "text")


def run_agent(base_url: str, api_key: str, task: str, tool_specs: list[dict],
              handlers: dict, max_steps: int = 8) -> str:
    messages = [{"role": "user", "content": task}]
    reply = _call(base_url, api_key, messages, tool_specs)
    if reply["stop_reason"] != "tool_use":
        return _text(reply)                    # no tool needed
    block = next(b for b in reply["content"] if b["type"] == "tool_use")
    output = handlers[block["name"]](**block["input"])
    messages.append({"role": "assistant", "content": reply["content"]})   # echo the request back
    messages.append({"role": "user", "content": [
        {"type": "tool_result", "tool_use_id": block["id"], "content": str(output)}]})
    return _text(_call(base_url, api_key, messages, tool_specs))
''',
         "The tool-use round trip once: if the reply asks for a tool, run its handler, then send back the assistant message unchanged followed by a user message with a tool_result carrying the same tool_use_id, and return the next reply's text."),
        ('''import json

import requests

MODEL = "claude-opus-5-5"


def _call(base_url, api_key, messages, tool_specs):
    resp = requests.post(
        f"{base_url}/llm/v1/messages",
        headers={"x-api-key": api_key, "anthropic-version": "2023-06-01"},
        json={"model": MODEL, "max_tokens": 4096, "tools": tool_specs, "messages": messages},
        timeout=30,
    )
    if resp.status_code != 200:
        raise RuntimeError(f"LLM API error {resp.status_code}: {resp.text}")
    return resp.json()


def _run_tool(handlers, block):
    output = handlers[block["name"]](**block["input"])
    content = output if isinstance(output, str) else json.dumps(output)   # dicts go back as JSON
    return {"type": "tool_result", "tool_use_id": block["id"], "content": content}


def run_agent(base_url: str, api_key: str, task: str, tool_specs: list[dict],
              handlers: dict, max_steps: int = 8) -> str:
    messages = [{"role": "user", "content": task}]
    while True:
        reply = _call(base_url, api_key, messages, tool_specs)
        tool_uses = [b for b in reply["content"] if b["type"] == "tool_use"]
        if reply["stop_reason"] != "tool_use" or not tool_uses:
            return "".join(b["text"] for b in reply["content"] if b["type"] == "text")
        messages.append({"role": "assistant", "content": reply["content"]})
        # every tool_use in the reply gets a result, all in the same user message
        messages.append({"role": "user", "content": [_run_tool(handlers, b) for b in tool_uses]})
''',
         'Generalise to the real loop: keep calling while the model asks for tools, run every tool_use block in the reply and send all results together in one user message (the API requires calls and results to line up). Dict outputs are sent as JSON.'),
        (None,
         "Hardening: catch any exception from a handler and send it back as the tool's result with is_error true, so the model can recover instead of the agent crashing. Replace 'while True' with a loop of at most max_steps model calls and raise if it never finishes."),
    ],
    'ai-rag-retrieval': [
        ('''def chunk_text(text: str, max_words: int, overlap: int) -> list[str]:
    if max_words <= 0 or overlap < 0 or overlap >= max_words:
        raise ValueError("need max_words > 0 and 0 <= overlap < max_words")
    words = text.split()
    chunks, start = [], 0
    while start < len(words):
        chunks.append(" ".join(words[start:start + max_words]))
        if start + max_words >= len(words):
            break
        start += max_words - overlap
    return chunks
''',
         'A window of max_words that advances by max_words - overlap. Stop as soon as a chunk reaches the end, otherwise the last chunk would just repeat the tail of the previous one. Validate the parameters first: overlap >= max_words would never advance.'),
        ('''import math
import re
from collections import Counter


def chunk_text(text: str, max_words: int, overlap: int) -> list[str]:
    if max_words <= 0 or overlap < 0 or overlap >= max_words:
        raise ValueError("need max_words > 0 and 0 <= overlap < max_words")
    words = text.split()
    chunks, start = [], 0
    while start < len(words):
        chunks.append(" ".join(words[start:start + max_words]))
        if start + max_words >= len(words):
            break
        start += max_words - overlap
    return chunks


def _tokens(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


class Retriever:
    """TF-IDF ranking: tf * log(N / df), so a term found in every document weighs nothing."""

    def __init__(self, docs: dict[str, str]):
        self.ids = list(docs)
        self.tf = {doc_id: Counter(_tokens(text)) for doc_id, text in docs.items()}
        df = Counter(term for counts in self.tf.values() for term in counts)
        self.idf = {term: math.log(len(docs) / n) for term, n in df.items()}

    def search(self, query: str, k: int = 3) -> list[str]:
        terms = set(_tokens(query))
        scored = []
        for order, doc_id in enumerate(self.ids):
            score = sum(self.tf[doc_id][t] * self.idf.get(t, 0.0) for t in terms)
            if score > 0:
                scored.append((-score, order, doc_id))
        return [doc_id for _, _, doc_id in sorted(scored)[:k]]
''',
         "TF-IDF from scratch: tokenize to lower-case alphanumeric runs, count term frequency per document, and weight each term by log(N / df), which is exactly 0 for a term in every document. Score = sum of tf x idf over the query's distinct terms; sort by (-score, original order) for the tie-break and drop zero scores."),
        (None,
         'Evaluation is independent of the ranker: it takes any search function. Per query, recall@k is the share of relevant ids in the top k, and reciprocal rank is 1 / the rank of the first relevant hit (0 if none). Average both and round only at the end.'),
    ],
    'ai-sensor-pipeline': [
        ('''import calendar
import math
import time

METRICS = {"temp_c", "humidity", "pressure_kpa"}
HEADER = "timestamp,sensor_id,metric,value"


def _parse_line(line: str):
    """Return (reading, None) or (None, reason), checking reasons in the required order."""
    fields = [f.strip() for f in line.split(",")]
    if len(fields) != 4 or not fields[1]:
        return None, "fields"
    stamp, sensor, metric, raw = fields
    try:
        ts = calendar.timegm(time.strptime(stamp, "%Y-%m-%dT%H:%M:%SZ"))   # UTC, not local time
    except ValueError:
        return None, "timestamp"
    if metric not in METRICS:
        return None, "metric"
    try:
        value = float(raw)
    except ValueError:
        return None, "value"
    if not math.isfinite(value):                # float() accepts "nan" and "inf"
        return None, "value"
    return {"ts": ts, "sensor": sensor, "metric": metric, "value": value}, None


def parse_readings(lines: list[str]) -> dict:
    readings, errors = [], []
    for number, line in enumerate(lines, start=1):
        line = line.strip()
        if not line or line.startswith("#") or line == HEADER:
            continue
        reading, reason = _parse_line(line)
        if reason:
            errors.append([number, reason])
        else:
            readings.append(reading)
    readings.sort(key=lambda r: (r["ts"], r["sensor"], r["metric"]))
    return {"readings": readings, "errors": errors}
''',
         "One function per line returning (reading, None) or (None, reason), with the checks in the required order, so the first applicable reason wins. calendar.timegm treats the parsed time as UTC; math.isfinite rejects the 'nan' and 'inf' that float() accepts."),
        ('''import calendar
import math
import time

RANGES = {"temp_c": (-50, 60), "humidity": (0, 100), "pressure_kpa": (80, 110)}
HEADER = "timestamp,sensor_id,metric,value"


def _parse_line(line: str):
    """Return (reading, None) or (None, reason)."""
    fields = [f.strip() for f in line.split(",")]
    if len(fields) != 4 or not fields[1]:
        return None, "fields"
    stamp, sensor, metric, raw = fields
    try:
        ts = calendar.timegm(time.strptime(stamp, "%Y-%m-%dT%H:%M:%SZ"))
    except ValueError:
        return None, "timestamp"
    if metric not in RANGES and metric != "temp_f":
        return None, "metric"
    try:
        value = float(raw)
    except ValueError:
        return None, "value"
    if not math.isfinite(value):
        return None, "value"
    if metric == "temp_f":
        metric, value = "temp_c", round((value - 32) * 5 / 9, 2)
    low, high = RANGES[metric]
    if not low <= value <= high:
        return None, "range"
    return {"ts": ts, "sensor": sensor, "metric": metric, "value": value}, None


def parse_readings(lines: list[str]) -> dict:
    latest, errors = {}, []
    for number, line in enumerate(lines, start=1):
        line = line.strip()
        if not line or line.startswith("#") or line == HEADER:
            continue
        reading, reason = _parse_line(line)
        if reason:
            errors.append([number, reason])
        else:
            latest[(reading["ts"], reading["sensor"], reading["metric"])] = reading  # last one wins
    readings = [latest[k] for k in sorted(latest)]
    return {"readings": readings, "errors": errors}
''',
         "Deduplicate by keeping a dict keyed by (ts, sensor, metric): later lines overwrite earlier ones, which is 'last one wins', and sorting the keys gives the output order. Fahrenheit converts to temp_c before the range check, and the valid ranges live in one table."),
        (None,
         "Both are group-by jobs on clean data: summarize() groups values by (sensor, metric, window start) and computes the stats per group; find_gaps() collects each sensor's distinct timestamps across metrics, sorts them, and reports neighbours more than max_gap_s apart."),
    ],
    'product-permit-tracker': [
        ('''from itertools import count

from flask import Flask, jsonify, request

TYPES = {"residential", "commercial", "solar"}


def create_app(db_path: str) -> Flask:
    app = Flask(__name__)
    applications: dict[int, dict] = {}       # state lives inside this app, not in the module
    ids = count(1)

    def error(status: int, message: str, **extra):
        return jsonify({"error": message, **extra}), status

    @app.post("/applications")
    def create_application():
        body = request.get_json(silent=True)
        if not isinstance(body, dict):
            return error(400, "body must be a JSON object", fields=[])
        bad = [f for f in ("applicant", "address") if not isinstance(body.get(f), str) or not body[f].strip()]
        if not isinstance(body.get("type"), str) or body["type"] not in TYPES:
            bad.append("type")
        if not isinstance(body.get("description", ""), str):
            bad.append("description")
        if bad:
            return error(400, "invalid fields", fields=sorted(bad))
        app_id = next(ids)
        applications[app_id] = {"id": app_id, "applicant": body["applicant"], "address": body["address"],
                                "type": body["type"], "description": body.get("description", ""),
                                "status": "submitted"}
        return jsonify(applications[app_id]), 201

    @app.get("/applications/<int:app_id>")
    def get_application(app_id):
        application = applications.get(app_id)
        return jsonify(application) if application else error(404, "application not found")

    return app
''',
         'Start with an in-memory dict, created inside create_app() so each app (and each test) gets its own state. Validate every field and collect all the bad ones before creating anything; an error helper keeps the JSON error shape consistent.'),
        ('''from itertools import count

from flask import Flask, jsonify, request

TYPES = {"residential", "commercial", "solar"}
TRANSITIONS = {
    "submitted": {"under_review"},
    "under_review": {"approved", "rejected", "needs_info"},
    "needs_info": {"under_review"},
    "approved": set(),
    "rejected": set(),
}


def create_app(db_path: str) -> Flask:
    app = Flask(__name__)
    applications: dict[int, dict] = {}       # state lives inside this app, not in the module
    history: dict[int, list[dict]] = {}      # id -> status changes, oldest first
    ids = count(1)

    def error(status: int, message: str, **extra):
        return jsonify({"error": message, **extra}), status

    @app.post("/applications")
    def create_application():
        body = request.get_json(silent=True)
        if not isinstance(body, dict):
            return error(400, "body must be a JSON object", fields=[])
        bad = [f for f in ("applicant", "address") if not isinstance(body.get(f), str) or not body[f].strip()]
        if not isinstance(body.get("type"), str) or body["type"] not in TYPES:
            bad.append("type")
        if not isinstance(body.get("description", ""), str):
            bad.append("description")
        if bad:
            return error(400, "invalid fields", fields=sorted(bad))
        app_id = next(ids)
        applications[app_id] = {"id": app_id, "applicant": body["applicant"], "address": body["address"],
                                "type": body["type"], "description": body.get("description", ""),
                                "status": "submitted"}
        history[app_id] = [{"from": None, "to": "submitted", "actor": body["applicant"], "note": ""}]
        return jsonify(applications[app_id]), 201

    @app.get("/applications/<int:app_id>")
    def get_application(app_id):
        application = applications.get(app_id)
        return jsonify(application) if application else error(404, "application not found")

    @app.post("/applications/<int:app_id>/transitions")
    def transition(app_id):
        application = applications.get(app_id)
        if not application:
            return error(404, "application not found")
        body = request.get_json(silent=True) or {}
        target, actor, note = body.get("to"), body.get("actor"), body.get("note", "")
        if target not in TRANSITIONS or not isinstance(actor, str) or not actor or not isinstance(note, str):
            return error(400, "need a known status in 'to' and a non-empty 'actor'")
        if target not in TRANSITIONS[application["status"]]:
            return error(409, f"can't move from {application['status']} to {target}")
        history[app_id].append({"from": application["status"], "to": target, "actor": actor, "note": note})
        application["status"] = target
        return jsonify(application)

    @app.get("/applications/<int:app_id>/history")
    def get_history(app_id):
        if app_id not in applications:
            return error(404, "application not found")
        return jsonify(history[app_id])

    return app
''',
         'The workflow is data: a TRANSITIONS dict from each status to the statuses it may move to. Validate the request shape (400) before the workflow rule (409), and record every change, including creation, in a per-application history list.'),
        ('''from itertools import count

from flask import Flask, jsonify, request

TYPES = {"residential", "commercial", "solar"}
TRANSITIONS = {
    "submitted": {"under_review"},
    "under_review": {"approved", "rejected", "needs_info"},
    "needs_info": {"under_review"},
    "approved": set(),
    "rejected": set(),
}


def create_app(db_path: str) -> Flask:
    app = Flask(__name__)
    applications: dict[int, dict] = {}       # state lives inside this app, not in the module
    history: dict[int, list[dict]] = {}      # id -> status changes, oldest first
    ids = count(1)

    def error(status: int, message: str, **extra):
        return jsonify({"error": message, **extra}), status

    @app.post("/applications")
    def create_application():
        body = request.get_json(silent=True)
        if not isinstance(body, dict):
            return error(400, "body must be a JSON object", fields=[])
        bad = [f for f in ("applicant", "address") if not isinstance(body.get(f), str) or not body[f].strip()]
        if not isinstance(body.get("type"), str) or body["type"] not in TYPES:
            bad.append("type")
        if not isinstance(body.get("description", ""), str):
            bad.append("description")
        if bad:
            return error(400, "invalid fields", fields=sorted(bad))
        app_id = next(ids)
        applications[app_id] = {"id": app_id, "applicant": body["applicant"], "address": body["address"],
                                "type": body["type"], "description": body.get("description", ""),
                                "status": "submitted"}
        history[app_id] = [{"from": None, "to": "submitted", "actor": body["applicant"], "note": ""}]
        return jsonify(applications[app_id]), 201

    @app.get("/applications/<int:app_id>")
    def get_application(app_id):
        application = applications.get(app_id)
        return jsonify(application) if application else error(404, "application not found")

    @app.post("/applications/<int:app_id>/transitions")
    def transition(app_id):
        application = applications.get(app_id)
        if not application:
            return error(404, "application not found")
        body = request.get_json(silent=True) or {}
        target, actor, note = body.get("to"), body.get("actor"), body.get("note", "")
        if target not in TRANSITIONS or not isinstance(actor, str) or not actor or not isinstance(note, str):
            return error(400, "need a known status in 'to' and a non-empty 'actor'")
        if target not in TRANSITIONS[application["status"]]:
            return error(409, f"can't move from {application['status']} to {target}")
        history[app_id].append({"from": application["status"], "to": target, "actor": actor, "note": note})
        application["status"] = target
        return jsonify(application)

    @app.get("/applications/<int:app_id>/history")
    def get_history(app_id):
        if app_id not in applications:
            return error(404, "application not found")
        return jsonify(history[app_id])

    @app.get("/applications")
    def list_applications():
        try:
            limit = int(request.args.get("limit", 20))
            offset = int(request.args.get("offset", 0))
        except ValueError:
            return error(400, "limit and offset must be integers")
        if not 1 <= limit <= 100 or offset < 0:
            return error(400, "limit must be 1-100 and offset >= 0")
        status, kind, q = request.args.get("status"), request.args.get("type"), request.args.get("q", "").lower()
        matches = [a for _, a in sorted(applications.items())          # ordered by id
                   if (not status or a["status"] == status)
                   and (not kind or a["type"] == kind)
                   and (not q or q in a["applicant"].lower() or q in a["address"].lower())]
        return jsonify({"items": matches[offset:offset + limit], "total": len(matches)})

    return app
''',
         'Filtering and pagination over the in-memory data: build the full match list in id order, count it for total, then slice for the page. Validate limit and offset first (non-numbers and out-of-range values are 400s).'),
        ('''import sqlite3

from flask import Flask, g, jsonify, request

TYPES = {"residential", "commercial", "solar"}
TRANSITIONS = {
    "submitted": {"under_review"},
    "under_review": {"approved", "rejected", "needs_info"},
    "needs_info": {"under_review"},
    "approved": set(),
    "rejected": set(),
}
FIELDS = "id, applicant, address, type, description, status"
SCHEMA = """
CREATE TABLE IF NOT EXISTS applications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    applicant TEXT NOT NULL,
    address TEXT NOT NULL,
    type TEXT NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    application_id INTEGER NOT NULL REFERENCES applications(id),
    from_status TEXT,
    to_status TEXT NOT NULL,
    actor TEXT NOT NULL,
    note TEXT NOT NULL DEFAULT ''
);
"""


def create_app(db_path: str) -> Flask:
    app = Flask(__name__)
    with sqlite3.connect(db_path) as conn:
        conn.executescript(SCHEMA)

    def db() -> sqlite3.Connection:
        if "db" not in g:
            g.db = sqlite3.connect(db_path)
            g.db.row_factory = sqlite3.Row
        return g.db

    @app.teardown_appcontext
    def close_db(_exc):
        conn = g.pop("db", None)
        if conn is not None:
            conn.close()

    def error(status: int, message: str, **extra):
        return jsonify({"error": message, **extra}), status

    def load(app_id: int) -> dict | None:
        row = db().execute(f"SELECT {FIELDS} FROM applications WHERE id = ?", (app_id,)).fetchone()
        return dict(row) if row else None

    @app.post("/applications")
    def create_application():
        body = request.get_json(silent=True)
        if not isinstance(body, dict):
            return error(400, "body must be a JSON object", fields=[])
        bad = [f for f in ("applicant", "address") if not isinstance(body.get(f), str) or not body[f].strip()]
        if not isinstance(body.get("type"), str) or body["type"] not in TYPES:
            bad.append("type")
        if not isinstance(body.get("description", ""), str):
            bad.append("description")
        if bad:
            return error(400, "invalid fields", fields=sorted(bad))
        conn = db()
        cur = conn.execute(
            "INSERT INTO applications (applicant, address, type, description, status) VALUES (?, ?, ?, ?, 'submitted')",
            (body["applicant"], body["address"], body["type"], body.get("description", "")),
        )
        conn.execute(
            "INSERT INTO history (application_id, from_status, to_status, actor) VALUES (?, NULL, 'submitted', ?)",
            (cur.lastrowid, body["applicant"]),
        )
        conn.commit()
        return jsonify(load(cur.lastrowid)), 201

    @app.get("/applications/<int:app_id>")
    def get_application(app_id):
        application = load(app_id)
        return jsonify(application) if application else error(404, "application not found")

    @app.post("/applications/<int:app_id>/transitions")
    def transition(app_id):
        application = load(app_id)
        if not application:
            return error(404, "application not found")
        body = request.get_json(silent=True) or {}
        target, actor, note = body.get("to"), body.get("actor"), body.get("note", "")
        if target not in TRANSITIONS or not isinstance(actor, str) or not actor or not isinstance(note, str):
            return error(400, "need a known status in 'to' and a non-empty 'actor'")
        if target not in TRANSITIONS[application["status"]]:
            return error(409, f"can't move from {application['status']} to {target}")
        conn = db()
        conn.execute("UPDATE applications SET status = ? WHERE id = ?", (target, app_id))
        conn.execute(
            "INSERT INTO history (application_id, from_status, to_status, actor, note) VALUES (?, ?, ?, ?, ?)",
            (app_id, application["status"], target, actor, note),
        )
        conn.commit()
        return jsonify(load(app_id))

    @app.get("/applications/<int:app_id>/history")
    def history(app_id):
        if not load(app_id):
            return error(404, "application not found")
        rows = db().execute(
            'SELECT from_status AS "from", to_status AS "to", actor, note FROM history '
            "WHERE application_id = ? ORDER BY id",
            (app_id,),
        ).fetchall()
        return jsonify([dict(r) for r in rows])

    @app.get("/applications")
    def list_applications():
        try:
            limit = int(request.args.get("limit", 20))
            offset = int(request.args.get("offset", 0))
        except ValueError:
            return error(400, "limit and offset must be integers")
        if not 1 <= limit <= 100 or offset < 0:
            return error(400, "limit must be 1-100 and offset >= 0")
        where, params = [], []
        for field in ("status", "type"):
            if request.args.get(field):
                where.append(f"{field} = ?")
                params.append(request.args[field])
        if request.args.get("q"):
            where.append("(LOWER(applicant) LIKE ? OR LOWER(address) LIKE ?)")
            params += [f"%{request.args['q'].lower()}%"] * 2
        clause = f"WHERE {' AND '.join(where)}" if where else ""
        total = db().execute(f"SELECT COUNT(*) FROM applications {clause}", params).fetchone()[0]
        rows = db().execute(
            f"SELECT {FIELDS} FROM applications {clause} ORDER BY id LIMIT ? OFFSET ?", params + [limit, offset]
        ).fetchall()
        return jsonify({"items": [dict(r) for r in rows], "total": total})

    return app
''',
         'Persistence and multi-process access mean a real database: SQLite with an applications table and a history table, AUTOINCREMENT ids so they continue after a restart, and one connection per request in flask.g, closed on teardown. Every endpoint keeps its behaviour; the search becomes SQL with ? parameters (never string-formatted values), and total is a COUNT over the same WHERE clause.'),
        (None,
         'The summary is cached in a table keyed by (application, status), so a status change misses the cache and repeats survive restarts. Look up the application first (404 without calling the LLM), then the cache, then call the Messages API; on any request error or non-200, return 503 and store nothing.'),
    ],
}
