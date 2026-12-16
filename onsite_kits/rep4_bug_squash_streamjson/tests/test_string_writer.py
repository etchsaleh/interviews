"""The text writer: JsonWriter.to_string()."""
import math
from decimal import Decimal

import pytest

from streamjson import JsonDataError, JsonStateError, JsonWriter


def write(build, indent="", **settings):
    w = JsonWriter.to_string(indent)
    for key, value in settings.items():
        setattr(w, key, value)
    build(w)
    return w.getvalue()


def test_object():
    def build(w):
        w.begin_object()
        w.name("id").value("o_1")
        w.name("qty").value(2)
        w.name("paid").value(True)
        w.end_object()
    assert write(build) == '{"id":"o_1","qty":2,"paid":true}'


def test_array():
    def build(w):
        w.begin_array()
        w.value(1).value(2.5).value("x").value(False).null_value()
        w.end_array()
    assert write(build) == '[1,2.5,"x",false,null]'


def test_empty_containers():
    def build(w):
        w.begin_object()
        w.name("a").begin_array().end_array()
        w.name("o").begin_object().end_object()
        w.end_object()
    assert write(build) == '{"a":[],"o":{}}'
    assert write(build, indent="  ") == '{\n  "a": [],\n  "o": {}\n}'


def test_indent():
    def build(w):
        w.begin_object()
        w.name("id").value("o_1")
        w.name("items").begin_array()
        w.begin_object().name("sku").value("A").end_object()
        w.value(3)
        w.end_array()
        w.end_object()
    assert write(build, indent="  ") == (
        '{\n'
        '  "id": "o_1",\n'
        '  "items": [\n'
        '    {\n'
        '      "sku": "A"\n'
        '    },\n'
        '    3\n'
        '  ]\n'
        '}'
    )


@pytest.mark.parametrize("value, text", [
    (0, "0"), (-12, "-12"), (10 ** 20, "100000000000000000000"), (1.5, "1.5"), (1.0, "1.0"),
    (1e-7, "1e-07"), (Decimal("12.50"), "12.50"), (True, "true"), (False, "false"),
])
def test_numbers_and_booleans(value, text):
    assert write(lambda w: w.value(value)) == text


def test_nan_and_infinity_need_lenient():
    with pytest.raises(ValueError, match="Numeric values must be finite, but was nan"):
        write(lambda w: w.value(float("nan")))
    with pytest.raises(ValueError, match="inf"):
        write(lambda w: w.value(float("-inf")))
    assert write(lambda w: w.begin_array().value(float("nan")).value(float("inf")).end_array(),
                 lenient=True) == "[NaN,Infinity]"


@pytest.mark.parametrize("value, text", [
    ('say "hi"', r'"say \"hi\""'), ("back\\slash", r'"back\\slash"'), ("tab\tnew\nline", r'"tab\tnew\nline"'),
    ("\b\f\r", r'"\b\f\r"'), ("\x00\x1f", r'"\u0000\u001f"'), ("\u2028\u2029", r'"\u2028\u2029"'),
    ("é €", '"é €"'), ("<a href='x'>&", "\"<a href='x'>&\""), ("/", '"/"'),
])
def test_string_escaping(value, text):
    assert write(lambda w: w.value(value)) == text


def test_html_safe_escaping():
    def build(w):
        w.html_safe = True
        w.value("<a href='x'>&=")
    assert write(build) == r'"\u003ca href\u003d\u0027x\u0027\u003e\u0026\u003d"'


def test_names_are_escaped():
    assert write(lambda w: w.begin_object().name('a"b').value(1).end_object()) == r'{"a\"b":1}'


def test_null_properties_are_left_out_by_default():
    def build(w):
        w.begin_object()
        w.name("a").value(1)
        w.name("b").null_value()
        w.name("c").value(3)
        w.end_object()
    assert write(build) == '{"a":1,"c":3}'


def test_null_property_at_the_end_is_left_out():
    def build(w):
        w.begin_object()
        w.name("a").value(1)
        w.name("b").null_value()
        w.end_object()
    assert write(build) == '{"a":1}'


def test_object_of_only_nulls():
    def build(w):
        w.begin_object()
        w.name("a").null_value()
        w.name("b").value(None)
        w.end_object()
    assert write(build) == "{}"
    assert write(build, indent="  ") == "{}"


def test_serialize_nulls():
    def build(w):
        w.begin_object()
        w.name("a").null_value()
        w.name("b").value(2)
        w.end_object()
    assert write(build, serialize_nulls=True) == '{"a":null,"b":2}'


def test_nulls_in_arrays_are_always_written():
    assert write(lambda w: w.begin_array().null_value().null_value().end_array()) == "[null,null]"


def test_top_level_null():
    assert write(lambda w: w.null_value()) == "null"


def test_json_value():
    value = {"a": [1, {"b": None}, (2, 3)], "c": "d", "e": None}
    assert write(lambda w: w.json_value(value)) == '{"a":[1,{},[2,3]],"c":"d"}'
    assert write(lambda w: w.json_value(value), serialize_nulls=True) == \
        '{"a":[1,{"b":null},[2,3]],"c":"d","e":null}'


def test_json_value_with_number_keys():
    assert write(lambda w: w.json_value({1: "one", 2.5: "x"})) == '{"1":"one","2.5":"x"}'


@pytest.mark.parametrize("key", [None, True, ("t",)])
def test_json_value_with_bad_keys(key):
    with pytest.raises(JsonDataError, match="Map keys must be strings or numbers"):
        write(lambda w: w.json_value({key: 1}))


def test_promote_value_to_name():
    def build(w):
        w.begin_object()
        w.promote_value_to_name()
        w.value(5)
        w.value("five")
        w.end_object()
    assert write(build) == '{"5":"five"}'


def test_value_refuses_containers():
    with pytest.raises(TypeError, match="use json_value"):
        write(lambda w: w.value([1]))


def test_name_outside_an_object():
    with pytest.raises(JsonStateError, match="Nesting problem."):
        write(lambda w: w.begin_array().name("a"))


def test_two_names_in_a_row():
    with pytest.raises(JsonStateError, match="Nesting problem."):
        write(lambda w: w.begin_object().name("a").name("b"))


def test_value_without_a_name():
    with pytest.raises(JsonStateError) as err:
        write(lambda w: w.begin_object().value(1))
    assert str(err.value) == "Expected a name before the value at $."


def test_dangling_name():
    with pytest.raises(JsonStateError) as err:
        write(lambda w: w.begin_object().name("a").end_object())
    assert str(err.value) == "Dangling name: a"


def test_mismatched_close():
    with pytest.raises(JsonStateError, match="Nesting problem."):
        write(lambda w: w.begin_array().end_object())


def test_only_one_top_level_value():
    with pytest.raises(JsonStateError, match="only one top-level value"):
        write(lambda w: w.value(1).value(2))
    assert write(lambda w: w.value(1).value(2), lenient=True) == "1\n2"


def test_close():
    w = JsonWriter.to_string()
    w.begin_array()
    with pytest.raises(JsonStateError, match="Incomplete document"):
        w.close()
    w.end_array()
    w.close()
    with pytest.raises(JsonStateError, match="closed"):
        w.value(1)


def test_context_manager():
    with JsonWriter.to_string() as w:
        w.begin_object().name("a").value(1).end_object()
    assert w.getvalue() == '{"a":1}'


def test_name_must_be_a_string():
    with pytest.raises(TypeError):
        write(lambda w: w.begin_object().name(1))


def test_deep_nesting_limit():
    def build(w):
        for _ in range(300):
            w.begin_array()
    with pytest.raises(JsonDataError, match="Nesting too deep"):
        write(build)
