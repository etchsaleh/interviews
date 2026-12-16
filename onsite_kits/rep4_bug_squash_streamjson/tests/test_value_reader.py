"""The reader over Python objects: JsonReader.of_value(obj)."""
import copy
from decimal import Decimal

import pytest

from streamjson import JsonDataError, JsonReader, JsonStateError, Options, Token


def test_walks_a_document():
    doc = {"id": "o_1", "items": [{"sku": "A", "qty": 2}, {"sku": "B", "qty": 1}], "paid": True, "note": None}
    r = JsonReader.of_value(doc)
    r.begin_object()
    assert r.next_name() == "id"
    assert r.next_string() == "o_1"
    assert r.next_name() == "items"
    r.begin_array()
    skus = []
    while r.has_next():
        r.begin_object()
        while r.has_next():
            name = r.next_name()
            if name == "sku":
                skus.append(r.next_string())
            else:
                r.next_int()
        r.end_object()
    r.end_array()
    assert r.next_name() == "paid"
    assert r.next_bool() is True
    assert r.next_name() == "note"
    assert r.next_null() is None
    r.end_object()
    assert r.peek() is Token.END_DOCUMENT
    assert skus == ["A", "B"]


def test_does_not_change_its_input():
    doc = {"a": [1, {"b": [2, 3]}], "c": "d"}
    before = copy.deepcopy(doc)
    JsonReader.of_value(doc).read_json_value()
    r = JsonReader.of_value(doc)
    r.skip_value()
    assert doc == before


def test_read_json_value_round_trips():
    doc = {"a": [1, 2.5, "x", None, True, {"b": []}], "c": {}}
    assert JsonReader.of_value(doc).read_json_value() == doc


def test_tuples_are_arrays():
    r = JsonReader.of_value((1, 2))
    assert r.peek() is Token.BEGIN_ARRAY
    assert r.read_json_value() == [1, 2]


@pytest.mark.parametrize("value, token", [
    (None, Token.NULL), (True, Token.BOOLEAN), (0, Token.NUMBER), (1.5, Token.NUMBER),
    (Decimal("2.50"), Token.NUMBER), ("s", Token.STRING), ([], Token.BEGIN_ARRAY), ({}, Token.BEGIN_OBJECT),
])
def test_peek(value, token):
    assert JsonReader.of_value(value).peek() is token


def test_numbers():
    r = JsonReader.of_value([7, 2.0, "12", Decimal("3"), 1.5, "1.5"])
    r.begin_array()
    assert r.next_int() == 7
    assert r.next_int() == 2
    assert r.next_int() == 12
    assert r.next_int() == 3
    assert r.next_float() == 1.5
    assert r.next_float() == 1.5
    r.end_array()


def test_numbers_as_strings():
    r = JsonReader.of_value([7, 2.5, Decimal("12.50")])
    r.begin_array()
    assert r.next_string() == "7"
    assert r.next_string() == "2.5"
    assert r.next_string() == "12.50"


def test_bool_is_not_a_number():
    r = JsonReader.of_value([True])
    r.begin_array()
    with pytest.raises(JsonDataError) as err:
        r.next_int()
    assert str(err.value) == "Expected an int but was BOOLEAN at path $[0]"


def test_fractional_int_is_an_error():
    r = JsonReader.of_value({"qty": 1.5})
    r.begin_object()
    r.next_name()
    with pytest.raises(JsonDataError) as err:
        r.next_int()
    assert str(err.value) == "Expected an int but was 1.5 at path $.qty"


def test_nan_needs_lenient():
    r = JsonReader.of_value([float("nan")])
    r.begin_array()
    with pytest.raises(Exception, match="NaN"):
        r.next_float()


def test_non_string_keys_are_rejected():
    r = JsonReader.of_value({1: "one"})
    r.begin_object()
    with pytest.raises(JsonDataError, match="Expected a name but was 1, a int"):
        r.next_name()


def test_unsupported_values_are_rejected():
    r = JsonReader.of_value([object()])
    r.begin_array()
    with pytest.raises(JsonDataError, match="Unsupported value"):
        r.peek()


def test_select_name_and_skip():
    options = Options.of("keep")
    r = JsonReader.of_value({"drop": [1, 2], "keep": 3})
    r.begin_object()
    assert r.select_name(options) == -1
    r.skip_name()
    assert r.path == "$.null"
    r.skip_value()
    assert r.select_name(options) == 0
    assert r.path == "$.keep"
    assert r.next_int() == 3
    r.end_object()


def test_select_string():
    r = JsonReader.of_value(["a", "z"])
    r.begin_array()
    options = Options.of("a", "b")
    assert r.select_string(options) == 0
    assert r.select_string(options) == -1
    assert r.next_string() == "z"


def test_promote_name_to_value():
    r = JsonReader.of_value({"10": "ten"})
    r.begin_object()
    r.promote_name_to_value()
    assert r.peek() is Token.STRING
    assert r.next_int() == 10
    assert r.path == "$.10"
    assert r.next_string() == "ten"
    r.end_object()


def test_closed_reader():
    r = JsonReader.of_value([1])
    r.close()
    with pytest.raises(JsonStateError, match="closed"):
        r.peek()


def test_wrong_structure_calls():
    r = JsonReader.of_value({"a": 1})
    with pytest.raises(JsonDataError) as err:
        r.begin_array()
    assert str(err.value) == "Expected BEGIN_ARRAY but was BEGIN_OBJECT at path $"
    r.begin_object()
    with pytest.raises(JsonDataError) as err:
        r.end_object()
    assert str(err.value) == "Expected END_OBJECT but was NAME at path $."
