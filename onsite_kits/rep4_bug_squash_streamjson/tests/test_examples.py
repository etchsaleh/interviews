"""End to end: the orders feed in data/orders.json, read and written the way
the shop's services use the library."""
import json
from decimal import Decimal
from pathlib import Path

import pytest

from shop import Customer, Feed, LineItem, Order, Status
from streamjson import Binder, JsonDataError, JsonReader

FEED_FILE = Path(__file__).resolve().parent.parent / "data" / "orders.json"


@pytest.fixture
def binder():
    return Binder()


@pytest.fixture
def feed_text():
    return FEED_FILE.read_text(encoding="utf-8")


@pytest.fixture(params=["text", "value"])
def load_feed(request, binder):
    """Load a feed from JSON text, or from the dict a web framework would hand over."""
    adapter = binder.adapter(Feed)
    if request.param == "text":
        return adapter.loads
    return lambda text: adapter.from_json_value(json.loads(text))


def test_loads_the_feed(load_feed, feed_text):
    feed = load_feed(feed_text)
    assert [o.order_id for o in feed.orders] == ["ord_1001", "ord_1002", "ord_1003", "ord_1004"]
    assert feed.next_cursor == "ord_1004"
    first = feed.orders[0]
    assert first.status is Status.PAID
    assert first.customer == Customer("Ada Lovelace", "ada@example.com")
    assert first.items == [LineItem("MUG-01", 2, Decimal("12.50")), LineItem("TEE-L", 1, Decimal("20.00"))]
    assert first.total == Decimal("45.00")
    assert first.coupon == "SPRING10"
    assert feed.orders[2].metadata == {"refund_reason": "damaged"}


def test_absent_and_null_properties(load_feed, feed_text):
    feed = load_feed(feed_text)
    second, third = feed.orders[1], feed.orders[2]
    assert second.coupon is None and third.coupon is None
    assert second.tags == [] and second.metadata == {}


def test_orders_without_tags_do_not_share_them(load_feed, feed_text):
    feed = load_feed(feed_text)
    second, third = feed.orders[1], feed.orders[2]
    second.tags.append("priority")
    assert third.tags == []


def test_tagging_one_order_after_a_reload(binder, feed_text):
    adapter = binder.adapter(Feed)
    adapter.loads(feed_text).orders[1].tags.append("fraud-review")
    reloaded = adapter.loads(feed_text)
    assert reloaded.orders[1].tags == []
    assert reloaded.orders[2].tags == []


def test_metadata_is_per_order(binder):
    orders = binder.adapter(list[Order]).loads('[{"id":"a"},{"id":"b"}]')
    orders[0].metadata["note"] = "leave at door"
    assert orders[1].metadata == {}


def test_round_trip_through_text(binder, feed_text):
    adapter = binder.adapter(Feed)
    feed = adapter.loads(feed_text)
    assert adapter.loads(adapter.dumps(feed)) == feed
    assert adapter.loads(adapter.dumps(feed, indent="  ")) == feed


def test_round_trip_through_values(binder, feed_text):
    adapter = binder.adapter(Feed)
    feed = adapter.loads(feed_text)
    assert adapter.from_json_value(adapter.to_json_value(feed)) == feed


def test_dumps_an_order_without_a_coupon(binder):
    order = Order("ord_9", Status.PAID, Customer("Ann", "ann@example.com"),
                  [LineItem("MUG-01", 1, Decimal("12.50"))])
    text = binder.adapter(Order).dumps(order)
    assert '"unit_price":12.50' in text  # an exact decimal, written as a JSON number
    assert json.loads(text, parse_float=Decimal) == {
        "id": "ord_9", "status": "paid", "customer": {"name": "Ann", "email": "ann@example.com"},
        "items": [{"sku": "MUG-01", "qty": 1, "unit_price": Decimal("12.50")}], "tags": [], "metadata": {},
    }


def test_dumps_an_order_with_no_customer_and_no_coupon(binder):
    text = binder.adapter(Order).dumps(Order("ord_9"))
    assert text == '{"id":"ord_9","status":"pending","items":[],"tags":[],"metadata":{}}'


def test_dumps_with_serialize_nulls(binder):
    text = binder.adapter(Order).serialize_nulls().dumps(Order("ord_9"))
    assert json.loads(text) == {"id": "ord_9", "status": "pending", "customer": None, "items": [],
                                "coupon": None, "tags": [], "metadata": {}}


def test_text_and_value_writers_agree(binder, feed_text):
    adapter = binder.adapter(Feed)
    feed = adapter.loads(feed_text)
    feed.orders[0].coupon = None
    assert json.loads(adapter.dumps(feed), parse_float=Decimal) == adapter.to_json_value(feed)


def bad_feed(feed_text, order, item, qty):
    doc = json.loads(feed_text)
    doc["orders"][order]["items"][item]["qty"] = qty
    return json.dumps(doc)


@pytest.mark.parametrize("order, item", [(0, 1), (2, 0), (2, 1), (3, 0)])
def test_bad_quantity_is_reported_with_its_path(load_feed, feed_text, order, item):
    with pytest.raises(JsonDataError) as err:
        load_feed(bad_feed(feed_text, order, item, "two"))
    assert str(err.value) == f"Expected an int but was two at path $.orders[{order}].items[{item}].qty"


def test_bad_status_is_reported_with_its_path(load_feed, feed_text):
    doc = json.loads(feed_text)
    doc["orders"][3]["status"] = "shipped"
    with pytest.raises(JsonDataError) as err:
        load_feed(json.dumps(doc))
    assert str(err.value) == ("Expected one of ['pending', 'paid', 'refunded'] but was 'shipped' "
                              "at path $.orders[3].status")


def test_missing_sku_is_reported_with_its_path(load_feed, feed_text):
    doc = json.loads(feed_text)
    del doc["orders"][2]["items"][1]["sku"]
    with pytest.raises(JsonDataError) as err:
        load_feed(json.dumps(doc))
    assert str(err.value) == "Required value 'sku' missing at $.orders[2].items[1]"


def test_streaming_a_large_feed_order_by_order(binder, feed_text):
    """Read one order at a time, without building the whole feed in memory."""
    order_adapter = binder.adapter(Order)
    reader = JsonReader.of(feed_text)
    seen = []
    reader.begin_object()
    while reader.has_next():
        if reader.next_name() != "orders":
            reader.skip_value()
            continue
        reader.begin_array()
        while reader.has_next():
            path = reader.path
            order = order_adapter.from_json(reader)
            seen.append((path, order.order_id, str(order.total)))
        reader.end_array()
    reader.end_object()
    assert seen == [
        ("$.orders[0]", "ord_1001", "45.00"),
        ("$.orders[1]", "ord_1002", "26.97"),
        ("$.orders[2]", "ord_1003", "48.50"),
        ("$.orders[3]", "ord_1004", "40.00"),
    ]
