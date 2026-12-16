"""The writer that builds Python objects: JsonWriter.to_value()."""
from decimal import Decimal

import pytest

from streamjson import JsonDataError, JsonStateError, JsonWriter


def test_builds_dicts_and_lists():
    w = JsonWriter.to_value()
    w.begin_object()
    w.name("id").value("o_1")
    w.name("items").begin_array()
    w.begin_object().name("sku").value("A").name("price").value(Decimal("1.50")).end_object()
    w.end_array()
    w.name("coupon").null_value()
    w.name("paid").value(False)
    w.end_object()
    assert w.root() == {"id": "o_1", "items": [{"sku": "A", "price": Decimal("1.50")}], "paid": False}


def test_serialize_nulls():
    w = JsonWriter.to_value()
    w.serialize_nulls = True
    w.json_value({"a": None, "b": [None]})
    assert w.root() == {"a": None, "b": [None]}


def test_scalar_root():
    w = JsonWriter.to_value()
    w.value(3)
    assert w.root() == 3
    w = JsonWriter.to_value()
    w.null_value()
    assert w.root() is None


def test_incomplete_document():
    w = JsonWriter.to_value()
    with pytest.raises(JsonStateError, match="Incomplete document"):
        w.root()
    w.begin_array()
    with pytest.raises(JsonStateError, match="Incomplete document"):
        w.root()


def test_duplicate_names():
    w = JsonWriter.to_value()
    w.begin_object()
    w.name("a").value(1)
    with pytest.raises(JsonDataError) as err:
        w.name("a").value(2)
    assert str(err.value) == "Map key 'a' has multiple values at path $.a"


def test_errors_match_the_text_writer():
    for make in (JsonWriter.to_value, JsonWriter.to_string):
        with pytest.raises(JsonStateError, match="Dangling name: a"):
            make().begin_object().name("a").end_object()
        with pytest.raises(JsonStateError, match="Expected a name before the value at"):
            make().begin_object().value(1)
        with pytest.raises(JsonStateError, match="only one top-level value"):
            make().value(1).value(2)


def test_promote_value_to_name():
    w = JsonWriter.to_value()
    w.begin_object().promote_value_to_name().value(7).value("seven").end_object()
    assert w.root() == {"7": "seven"}
