# Reported problems

Three reports from teams that use `streamjson` 1.4.0. They came in separately.
Each has a minimal reproduction that uses only the public API: save the snippet
as a file in the kit's folder (next to `README.md`) and run it with
`python snippet.py` (with the venv active).

## Report 1

**Error messages point at the wrong order**

Our nightly import reads a feed of orders. When one line item is bad, the
error message is supposed to tell the support team where it is. It names the
first item of the first order, which is fine; the bad value is in the second
item of the second order.

```python
from dataclasses import dataclass

import streamjson


@dataclass
class Item:
    sku: str
    qty: int


@dataclass
class Order:
    id: str
    items: list[Item]


@dataclass
class Feed:
    orders: list[Order]


text = """
{"orders": [
  {"id": "ord_1", "items": [{"sku": "MUG-01", "qty": 2}]},
  {"id": "ord_2", "items": [{"sku": "TEE-L", "qty": 1}, {"sku": "CAP-02", "qty": "two"}]}
]}
"""

adapter = streamjson.Binder().adapter(Feed)
try:
    adapter.loads(text)
except streamjson.JsonDataError as e:
    print(e)
```

Expected: `Expected an int but was two at path $.orders[1].items[1].qty`

Actual: `Expected an int but was two at path $.orders[0].items[0].qty`

Our webhook service decodes the same payload from a dict
(`adapter.from_json_value(json.loads(text))`) and its message is right. Only
feeds read from text are affected, and the path is wrong for every order and
item after the first.

## Report 2

**`dumps` fails for orders without a coupon**

Since we made `coupon` optional, serializing any order that has no coupon
raises. Orders with a coupon are fine.

```python
from dataclasses import dataclass
from typing import Optional

import streamjson


@dataclass
class Order:
    id: str
    coupon: Optional[str] = None
    total: int = 0


adapter = streamjson.Binder().adapter(Order)
print(adapter.dumps(Order("ord_1", "SPRING10", 4500)))
print(adapter.dumps(Order("ord_2", None, 2697)))
```

Expected:

```
{"id":"ord_1","coupon":"SPRING10","total":4500}
{"id":"ord_2","total":2697}
```

Actual: the first line prints, then

```
streamjson.exceptions.JsonStateError: Nesting problem.
```

A teammate reports `JsonStateError: Dangling name: coupon` instead, for a class
where `coupon` is the last field. With `adapter.serialize_nulls().dumps(...)`
both work (and write `"coupon":null`, which our API clients reject), and
`adapter.to_json_value(...)` gives the right dict.

## Report 3

**Tagging one order tags all of them**

Orders that arrive without `tags` share one list: tagging one tags every
other order decoded without tags, including orders decoded later by the same adapter.

```python
from dataclasses import dataclass, field

import streamjson


@dataclass
class Order:
    id: str
    tags: list[str] = field(default_factory=list)


adapter = streamjson.Binder().adapter(list[Order])
orders = adapter.loads('[{"id": "ord_1"}, {"id": "ord_2"}]')
orders[0].tags.append("fraud-review")
print([(o.id, o.tags) for o in orders])
```

Expected: `[('ord_1', ['fraud-review']), ('ord_2', [])]`

Actual: `[('ord_1', ['fraud-review']), ('ord_2', ['fraud-review'])]`

The same happens with `dict` fields that use `default_factory=dict`. Orders
created directly in Python (`Order("ord_3")`) are not affected.
