"""The text tokenizer: JsonReader.of(text)."""
import pytest

from streamjson import JsonDataError, JsonEncodingError, JsonReader, JsonStateError, Options, Token


def reader(text, lenient=False):
    r = JsonReader.of(text)
    r.lenient = lenient
    return r


def test_tokens_of_a_small_document():
    r = reader('{"a": [1, "two", true, false, null, {}]}')
    seen = []
    r.begin_object()
    seen.append(r.peek())
    r.next_name()
    r.begin_array()
    for _ in range(5):
        seen.append(r.peek())
        r.skip_value()
    seen.append(r.peek())
    r.begin_object()
    r.end_object()
    seen.append(r.peek())
    r.end_array()
    r.end_object()
    seen.append(r.peek())
    assert seen == [Token.NAME, Token.NUMBER, Token.STRING, Token.BOOLEAN, Token.BOOLEAN,
                    Token.NULL, Token.BEGIN_OBJECT, Token.END_ARRAY, Token.END_DOCUMENT]


def test_has_next():
    r = reader("[1]")
    r.begin_array()
    assert r.has_next()
    r.next_int()
    assert not r.has_next()
    r.end_array()
    assert not r.has_next()


def test_empty_containers():
    r = reader(" [ ] ")
    r.begin_array()
    assert not r.has_next()
    r.end_array()
    r = reader("{ }")
    r.begin_object()
    assert not r.has_next()
    r.end_object()
    assert r.peek() is Token.END_DOCUMENT


@pytest.mark.parametrize("text, expected", [
    ("0", 0), ("-0", 0), ("42", 42), ("-17", -17), ("2.0", 2), ("1e3", 1000), ("-2.5E1", -25),
    ("12345678901234567890", 12345678901234567890), ('"7"', 7),
])
def test_next_int(text, expected):
    value = reader(text).next_int()
    assert value == expected and type(value) is int


@pytest.mark.parametrize("text", ["1.5", '"7.25"', '"seven"', '" 7"', '"1_000"', '"0x10"'])
def test_next_int_refuses_what_is_not_a_whole_number(text):
    with pytest.raises(JsonDataError, match="Expected an int but was"):
        reader(text).next_int()


def test_next_int_failure_leaves_the_value_to_read_another_way():
    r = reader('["1.5"]')
    r.begin_array()
    with pytest.raises(JsonDataError):
        r.next_int()
    assert r.path == "$[0]"
    assert r.next_string() == "1.5"
    assert r.path == "$[1]"


@pytest.mark.parametrize("text, expected", [
    ("0.5", 0.5), ("-1.25e-2", -0.0125), ("3", 3.0), ('"2.75"', 2.75),
])
def test_next_float(text, expected):
    assert reader(text).next_float() == expected


def test_nan_and_infinity_need_lenient():
    with pytest.raises(JsonEncodingError, match="NaN"):
        reader('"NaN"').next_float()
    assert reader('"Infinity"', lenient=True).next_float() == float("inf")
    with pytest.raises(JsonEncodingError, match="lenient"):
        reader("NaN").next_float()


def test_next_string_reads_numbers_as_text():
    r = reader("[1.50, 1e2]")
    r.begin_array()
    assert r.next_string() == "1.50"
    assert r.next_string() == "1e2"


@pytest.mark.parametrize("escaped, decoded", [
    (r'"a\"b"', 'a"b'), (r'"a\\b"', "a\\b"), (r'"a\/b"', "a/b"), (r'"\b\f\n\r\t"', "\b\f\n\r\t"),
    (r'"\u00e9t\u00E9"', "été"), (r'"\ud83d\ude00"', "\U0001F600"), ('"plain €"', "plain €"),
])
def test_string_escapes(escaped, decoded):
    assert reader(escaped).next_string() == decoded


@pytest.mark.parametrize("text, message", [
    (r'"\x"', r"Invalid escape sequence: \x"),
    (r'"\u12"', r"Malformed \u escape"),
    (r'"\u12g4"', r"Malformed \u escape"),
    ('"abc', "Unterminated string"),
    ('"abc\\', "Unterminated escape sequence"),
])
def test_bad_strings(text, message):
    with pytest.raises(JsonEncodingError) as err:
        reader(text).next_string()
    assert message in str(err.value)


def test_booleans_and_null():
    r = reader("[true,false,null]")
    r.begin_array()
    assert r.next_bool() is True
    assert r.next_bool() is False
    assert r.next_null() is None
    r.end_array()


def test_type_mismatch_messages():
    r = reader('{"a":true}')
    r.begin_object()
    r.next_name()
    with pytest.raises(JsonDataError) as err:
        r.next_string()
    assert str(err.value) == "Expected a string but was BOOLEAN at path $.a"
    with pytest.raises(JsonDataError) as err:
        r.begin_array()
    assert str(err.value) == "Expected BEGIN_ARRAY but was BOOLEAN at path $.a"


@pytest.mark.parametrize("text, message", [
    ("[1 2]", "Unterminated array at path $[1]"),
    ('{"a":1 "b":2}', "Unterminated object at path $.a"),
    ('{"a" 1}', "Expected ':' at path $.a"),
    ("[1,]", "Expected value at path $[1]"),
    ('{"a":1,}', "Expected name at path $.a"),
    ("[", "End of input at path $[0]"),
])
def test_syntax_errors(text, message):
    r = reader(text)
    with pytest.raises(JsonEncodingError) as err:
        r.read_json_value()
    assert str(err.value) == message


@pytest.mark.parametrize("text", [
    "[01]", "[12abc]", "{a:1}", "['x']", "[1] // note", "[1] # note", "[1] /* note */", '{"a"=1}',
    "[1][2]", "[NaN]", "[hello]",
])
def test_strict_mode_rejects_extensions(text):
    with pytest.raises(JsonEncodingError, match="Use lenient mode to accept malformed JSON"):
        r = reader(text)
        r.read_json_value()
        r.peek()


def test_lenient_mode_accepts_extensions():
    r = reader("""
        // orders exported by hand
        {
          id: o_1,              # unquoted name and value
          'note': 'single',     /* single quotes */
          "qty" = 2,
          "total" => 12.5,
          "flag": NaN
        }
        [2]
    """, lenient=True)
    assert r.read_json_value() == {"id": "o_1", "note": "single", "qty": 2, "total": 12.5,
                                   "flag": "NaN"}
    assert r.read_json_value() == [2]
    assert r.peek() is Token.END_DOCUMENT


def test_lenient_unquoted_nan_reads_as_a_float():
    import math
    r = reader("[NaN, -Infinity]", lenient=True)
    r.begin_array()
    assert math.isnan(r.next_float())
    assert r.next_float() == float("-inf")


def test_unterminated_comment():
    with pytest.raises(JsonEncodingError, match="Unterminated comment"):
        reader("[1 /* never closed", lenient=True).read_json_value()


def test_trailing_value_needs_lenient():
    r = reader("1 2")
    assert r.next_int() == 1
    with pytest.raises(JsonEncodingError, match="lenient"):
        r.peek()


def test_read_json_value():
    r = reader('{"n":1,"f":1.5,"e":1e2,"s":"x","b":false,"z":null,"l":[{"k":[]}]}')
    value = r.read_json_value()
    assert value == {"n": 1, "f": 1.5, "e": 100.0, "s": "x", "b": False, "z": None, "l": [{"k": []}]}
    assert type(value["n"]) is int and type(value["e"]) is float


def test_read_json_value_rejects_duplicate_keys():
    with pytest.raises(JsonDataError) as err:
        reader('{"a":1,"a":2}').read_json_value()
    assert str(err.value) == "Map key 'a' has multiple values at path $.a: 1 and 2"


def test_select_name():
    options = Options.of("id", "qty")
    r = reader('{"qty":2,"other":3,"id":"x"}')
    r.begin_object()
    assert r.select_name(options) == 1
    assert r.path == "$.qty"
    assert r.next_int() == 2
    assert r.select_name(options) == -1
    assert r.path == "$.qty"            # an unmatched name is not consumed...
    assert r.next_name() == "other"     # ...so it can still be read
    assert r.next_int() == 3
    assert r.select_name(options) == 0
    assert r.next_string() == "x"
    r.end_object()


def test_select_name_on_a_value_returns_minus_one():
    r = reader('{"a":1}')
    r.begin_object()
    r.next_name()
    assert r.select_name(Options.of("a")) == -1
    assert r.next_int() == 1


def test_select_string():
    options = Options.of("card", "bank")
    r = reader('["bank","cash"]')
    r.begin_array()
    assert r.select_string(options) == 1
    assert r.path == "$[1]"
    assert r.select_string(options) == -1
    assert r.path == "$[1]"
    assert r.next_string() == "cash"


def test_skip_name_then_value():
    r = reader('{"a":{"x":[1,2]},"b":2}')
    r.begin_object()
    r.skip_name()
    assert r.path == "$.null"
    r.skip_value()
    assert r.next_name() == "b"
    assert r.next_int() == 2


def test_skip_value_skips_strings_with_brackets_inside():
    r = reader('[{"s":"]}[{"}, 7]')
    r.begin_array()
    r.skip_value()
    assert r.next_int() == 7


def test_skip_value_of_a_top_level_document():
    r = reader('{"a":[1,{"b":null}]}')
    r.skip_value()
    assert r.peek() is Token.END_DOCUMENT
    assert r.path == "$"


def test_skip_value_at_the_end_of_an_array_is_an_error():
    r = reader("[]")
    r.begin_array()
    with pytest.raises(JsonDataError, match="Expected a value but was END_ARRAY"):
        r.skip_value()


def test_fail_on_unknown_refuses_to_skip():
    r = reader('{"a":1}')
    r.fail_on_unknown = True
    r.begin_object()
    with pytest.raises(JsonDataError) as err:
        r.skip_name()
    assert str(err.value) == "Cannot skip unexpected NAME at $."
    r.next_name()
    with pytest.raises(JsonDataError) as err:
        r.skip_value()
    assert str(err.value) == "Cannot skip unexpected NUMBER at $.a"


def test_promote_name_to_value():
    r = reader('{"5":"five","true":1}')
    r.begin_object()
    r.promote_name_to_value()
    assert r.peek() is Token.STRING
    assert r.next_int() == 5
    assert r.path == "$.5"
    assert r.next_string() == "five"
    r.promote_name_to_value()
    assert r.next_string() == "true"
    assert r.next_int() == 1
    r.end_object()


def test_closed_reader():
    r = reader("[1]")
    r.close()
    with pytest.raises(JsonStateError, match="closed"):
        r.peek()


def test_context_manager_closes():
    with reader("[1]") as r:
        r.begin_array()
    with pytest.raises(JsonStateError):
        r.next_int()


def test_reads_only_str():
    with pytest.raises(TypeError):
        JsonReader.of(b"[1]")


def test_deep_nesting_limit():
    with pytest.raises(JsonDataError, match="Nesting too deep"):
        reader("[" * 256 + "]" * 256).read_json_value()


def test_nesting_just_under_the_limit():
    depth = 255  # the document itself is the 256th level
    assert reader("[" * depth + "]" * depth).read_json_value() is not None
