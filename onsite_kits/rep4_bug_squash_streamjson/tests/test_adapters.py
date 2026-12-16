"""Built-in adapters and the Binder."""
import enum
import typing
from decimal import Decimal

import pytest

from streamjson import Binder, JsonAdapter, JsonDataError, JsonEncodingError, Token


class Color(enum.Enum):
    RED = "red"
    GREEN = "green"


class Level(enum.Enum):
    LOW = 1
    HIGH = 2


@pytest.fixture
def binder():
    return Binder()


@pytest.mark.parametrize("tp, text, value", [
    (str, '"hi"', "hi"), (int, "42", 42), (float, "2.5", 2.5), (bool, "true", True),
    (Decimal, "12.50", Decimal("12.50")), (Decimal, '"0.10"', Decimal("0.10")),
    (Color, '"green"', Color.GREEN), (Level, "2", Level.HIGH),
    (list[int], "[1,2,3]", [1, 2, 3]), (set[str], '["a","b","a"]', {"a", "b"}),
    (frozenset[int], "[1]", frozenset({1})), (tuple[int, ...], "[1,2]", (1, 2)),
    (dict[str, int], '{"a":1,"b":2}', {"a": 1, "b": 2}), (dict[int, str], '{"1":"x","20":"y"}', {1: "x", 20: "y"}),
    (dict[Color, int], '{"red":1}', {Color.RED: 1}), (typing.Optional[int], "null", None),
    (int | None, "7", 7), (list[int | None], "[1,null]", [1, None]), (typing.Any, '{"a":[1]}', {"a": [1]}),
    (object, "null", None), (list, '[1,"x"]', [1, "x"]), (dict, '{"a":[true]}', {"a": [True]}),
])
def test_round_trips(binder, tp, text, value):
    adapter = binder.adapter(tp)
    assert adapter.loads(text) == value
    assert adapter.from_json_value(adapter.to_json_value(value)) == value
    assert adapter.loads(adapter.dumps(value)) == value


@pytest.mark.parametrize("tp, value, text", [
    (dict[int, str], {1: "x"}, '{"1":"x"}'), (dict[Color, int], {Color.GREEN: 2}, '{"green":2}'),
    (Decimal, Decimal("1.10"), "1.10"), (float, 3, "3.0"), (list[int], [1, 2], "[1,2]"),
    (typing.Optional[str], None, "null"), (tuple[str, ...], ("a",), '["a"]'),
])
def test_dumps(binder, tp, value, text):
    assert binder.adapter(tp).dumps(value) == text


def test_adapters_are_cached(binder):
    assert binder.adapter(list[int]) is binder.adapter(list[int])


@pytest.mark.parametrize("tp", [int | str, tuple[int, str], dict[float, int], complex])
def test_unsupported_types(binder, tp):
    with pytest.raises(TypeError):
        binder.adapter(tp)


def test_enum_error_reports_the_element(binder):
    with pytest.raises(JsonDataError) as err:
        binder.adapter(list[Color]).loads('["red","blue"]')
    assert str(err.value) == "Expected one of ['red', 'green'] but was 'blue' at path $[1]"


def test_decimal_errors(binder):
    with pytest.raises(JsonDataError) as err:
        binder.adapter(dict[str, Decimal]).loads('{"amount":"ten"}')
    assert str(err.value) == "Expected a decimal but was ten at path $.amount"
    with pytest.raises(JsonDataError):
        binder.adapter(Decimal).loads('"NaN"')


def test_null_where_a_value_is_required(binder):
    with pytest.raises(JsonDataError) as err:
        binder.adapter(list[int]).loads("[1,null]")
    assert str(err.value) == "Expected an int but was NULL at path $[1]"


def test_dict_duplicate_keys(binder):
    with pytest.raises(JsonDataError) as err:
        binder.adapter(dict[int, str]).loads('{"1":"a","01":"b"}')
    assert str(err.value) == "Map key '1' has multiple values at path $.01"


def test_dict_errors_name_the_key(binder):
    with pytest.raises(JsonDataError) as err:
        binder.adapter(dict[str, int]).loads('{"a":1,"b":"x"}')
    assert str(err.value) == "Expected an int but was x at path $.b"


def test_loads_reads_exactly_one_document(binder):
    with pytest.raises(JsonEncodingError, match="lenient"):
        binder.adapter(int).loads("1 2")


def test_loads_is_strict_unless_lenient(binder):
    with pytest.raises(JsonEncodingError, match="lenient"):
        binder.adapter(dict[str, int]).loads("{a:1}")
    assert binder.adapter(dict[str, int]).lenient().loads("{a:1}") == {"a": 1}


def test_lenient_restores_the_reader_setting(binder):
    from streamjson import JsonReader
    reader = JsonReader.of("[{a:1}]")
    reader.begin_array()
    assert binder.adapter(dict[str, int]).lenient().from_json(reader) == {"a": 1}
    assert reader.lenient is False


def test_nullsafe_and_non_null(binder):
    adapter = binder.adapter(int)
    nullsafe = adapter.nullsafe()
    assert nullsafe.loads("null") is None
    assert nullsafe.loads("3") == 3
    assert nullsafe.nullsafe() is nullsafe
    assert nullsafe.dumps(None) == "null"
    with pytest.raises(JsonDataError) as err:
        binder.adapter(typing.Any).non_null().loads("null")
    assert str(err.value) == "Unexpected null at $"
    with pytest.raises(JsonDataError, match="Unexpected null at"):
        adapter.non_null().dumps(None)


def test_serialize_nulls(binder):
    adapter = binder.adapter(dict[str, typing.Optional[int]])
    assert adapter.dumps({"a": None, "b": 1}) == '{"b":1}'
    assert adapter.serialize_nulls().dumps({"a": None, "b": 1}) == '{"a":null,"b":1}'


def test_dumps_indent(binder):
    assert binder.adapter(dict[str, list[int]]).dumps({"a": [1]}, indent="  ") == '{\n  "a": [\n    1\n  ]\n}'


def test_custom_factory():
    class Cents(JsonAdapter):
        """Money as integer cents in JSON, Decimal dollars in Python."""

        def from_json(self, reader):
            return Decimal(reader.next_int()) / 100

        def to_json(self, writer, value):
            writer.value(int(value * 100))

    binder = Binder(adapters={Decimal: Cents()})
    assert binder.adapter(list[Decimal]).loads("[1250, 5]") == [Decimal("12.5"), Decimal("0.05")]
    assert binder.adapter(list[Decimal]).dumps([Decimal("1.99")]) == "[199]"


def test_factory_function():
    def upper_strings(tp, binder):
        if tp is str:
            class Upper(JsonAdapter):
                def from_json(self, reader):
                    return reader.next_string().upper()

                def to_json(self, writer, value):
                    writer.value(value.lower())
            return Upper()
        return None

    adapter = Binder(factories=[upper_strings]).adapter(list[str])
    assert adapter.loads('["a","b"]') == ["A", "B"]
    assert adapter.dumps(["A"]) == '["a"]'


def test_module_level_loads_and_dumps():
    import streamjson
    assert streamjson.loads('{"a":[1,2.5,null]}') == {"a": [1, 2.5, None]}
    assert streamjson.dumps({"a": [1, None]}) == '{"a":[1,null]}'
    assert streamjson.dumps({"a": None, "b": 1}) == '{"b":1}'
    with pytest.raises(JsonEncodingError):
        streamjson.loads("[1,]")


def test_streaming_adapters_work_mid_document(binder):
    from streamjson import JsonReader
    reader = JsonReader.of('{"skip":[1,2],"items":[3,4],"after":true}')
    reader.begin_object()
    reader.next_name()
    reader.skip_value()
    reader.next_name()
    assert binder.adapter(list[int]).from_json(reader) == [3, 4]
    assert reader.next_name() == "after"
    assert reader.peek() is Token.BOOLEAN
