"""Paths while reading, for both readers (ported from Moshi's JsonReaderPathTest)."""
import pytest

from streamjson import JsonReader


def test_path(reader_factory):
    reader = reader_factory.new_reader('{"a":[2,true,false,null,"b",{"c":"d"},[3]]}')
    assert reader.path == "$"
    reader.begin_object()
    assert reader.path == "$."
    reader.next_name()
    assert reader.path == "$.a"
    reader.begin_array()
    assert reader.path == "$.a[0]"
    reader.next_int()
    assert reader.path == "$.a[1]"
    reader.next_bool()
    assert reader.path == "$.a[2]"
    reader.next_bool()
    assert reader.path == "$.a[3]"
    reader.next_null()
    assert reader.path == "$.a[4]"
    reader.next_string()
    assert reader.path == "$.a[5]"
    reader.begin_object()
    assert reader.path == "$.a[5]."
    reader.next_name()
    assert reader.path == "$.a[5].c"
    reader.next_string()
    assert reader.path == "$.a[5].c"
    reader.end_object()
    assert reader.path == "$.a[6]"
    reader.begin_array()
    assert reader.path == "$.a[6][0]"
    reader.next_int()
    assert reader.path == "$.a[6][1]"
    reader.end_array()
    assert reader.path == "$.a[7]"
    reader.end_array()
    assert reader.path == "$.a"
    reader.end_object()
    assert reader.path == "$"


def test_array_of_objects(reader_factory):
    reader = reader_factory.new_reader("[{},{},{}]")
    reader.begin_array()
    assert reader.path == "$[0]"
    for i in range(3):
        reader.begin_object()
        assert reader.path == f"$[{i}]."
        reader.end_object()
        assert reader.path == f"$[{i + 1}]"
    reader.end_array()
    assert reader.path == "$"


def test_array_of_arrays(reader_factory):
    reader = reader_factory.new_reader("[[],[],[]]")
    reader.begin_array()
    assert reader.path == "$[0]"
    for i in range(3):
        reader.begin_array()
        assert reader.path == f"$[{i}][0]"
        reader.end_array()
        assert reader.path == f"$[{i + 1}]"
    reader.end_array()
    assert reader.path == "$"


def test_object_path(reader_factory):
    reader = reader_factory.new_reader('{"a":1,"b":2}')
    assert reader.path == "$"
    reader.peek()
    assert reader.path == "$"
    reader.begin_object()
    assert reader.path == "$."
    reader.peek()
    assert reader.path == "$."
    reader.next_name()
    assert reader.path == "$.a"
    reader.peek()
    assert reader.path == "$.a"
    reader.next_int()
    assert reader.path == "$.a"
    reader.peek()
    assert reader.path == "$.a"
    reader.next_name()
    assert reader.path == "$.b"
    reader.next_int()
    assert reader.path == "$.b"
    reader.peek()
    assert reader.path == "$.b"
    reader.end_object()
    assert reader.path == "$"
    reader.peek()
    assert reader.path == "$"
    reader.close()
    assert reader.path == "$"


def test_array_path(reader_factory):
    reader = reader_factory.new_reader("[1,2]")
    assert reader.path == "$"
    reader.peek()
    assert reader.path == "$"
    reader.begin_array()
    assert reader.path == "$[0]"
    reader.peek()
    assert reader.path == "$[0]"
    reader.next_int()
    assert reader.path == "$[1]"
    reader.peek()
    assert reader.path == "$[1]"
    reader.next_int()
    assert reader.path == "$[2]"
    reader.peek()
    assert reader.path == "$[2]"
    reader.end_array()
    assert reader.path == "$"
    reader.close()
    assert reader.path == "$"


def test_nested_objects(reader_factory):
    reader = reader_factory.new_reader('{"a":{"b":{"c":null}}}')
    reader.begin_object()
    reader.next_name()
    reader.begin_object()
    assert reader.path == "$.a."
    reader.next_name()
    reader.begin_object()
    assert reader.path == "$.a.b."
    reader.next_name()
    assert reader.path == "$.a.b.c"
    reader.next_null()
    reader.end_object()
    assert reader.path == "$.a.b"
    reader.end_object()
    assert reader.path == "$.a"
    reader.end_object()
    assert reader.path == "$"


def test_closed_object_name_is_forgotten(reader_factory):
    reader = reader_factory.new_reader('[{"a":1},{}]')
    reader.begin_array()
    reader.begin_object()
    reader.next_name()
    reader.next_int()
    reader.end_object()
    reader.begin_object()
    assert reader.path == "$[1]."


def test_deeply_nested_arrays(reader_factory):
    reader = reader_factory.new_reader("[[[1],[2,3]],[[4]]]")
    reader.begin_array()
    reader.begin_array()
    reader.begin_array()
    reader.next_int()
    reader.end_array()
    assert reader.path == "$[0][1]"
    reader.begin_array()
    reader.next_int()
    assert reader.path == "$[0][1][1]"
    reader.next_int()
    reader.end_array()
    reader.end_array()
    assert reader.path == "$[1]"
    reader.begin_array()
    reader.begin_array()
    assert reader.path == "$[1][0][0]"


def test_multiple_top_level_values_in_one_document():
    reader = JsonReader.of("[][]")
    reader.lenient = True
    reader.begin_array()
    reader.end_array()
    assert reader.path == "$"
    reader.begin_array()
    reader.end_array()
    assert reader.path == "$"


def test_skip_array_elements(reader_factory):
    reader = reader_factory.new_reader("[1,2,3]")
    reader.begin_array()
    reader.skip_value()
    reader.skip_value()
    assert reader.path == "$[2]"


def test_skip_object_names(reader_factory):
    reader = reader_factory.new_reader('{"a":1}')
    reader.begin_object()
    reader.skip_value()
    assert reader.path == "$.null"


def test_skip_object_values(reader_factory):
    reader = reader_factory.new_reader('{"a":1,"b":2}')
    reader.begin_object()
    reader.next_name()
    reader.skip_value()
    assert reader.path == "$.null"
    reader.next_name()
    assert reader.path == "$.b"


def test_skip_nested_structures(reader_factory):
    reader = reader_factory.new_reader("[[1,2,3],4]")
    reader.begin_array()
    reader.skip_value()
    assert reader.path == "$[1]"


def test_skip_nested_object_in_array(reader_factory):
    reader = reader_factory.new_reader('[{"a":[1,{"b":2}]},5]')
    reader.begin_array()
    reader.skip_value()
    assert reader.path == "$[1]"
    assert reader.next_int() == 5


@pytest.mark.parametrize("text, expected", [
    ('{"a":"x"}', "Expected an int but was x at path $.a"),
    ('[1,2,"x"]', "Expected an int but was x at path $[2]"),
])
def test_error_messages_carry_the_path(reader_factory, text, expected):
    from streamjson import JsonDataError
    reader = reader_factory.new_reader(text)
    reader.begin_object() if text.startswith("{") else reader.begin_array()
    if text.startswith("{"):
        reader.next_name()
    else:
        reader.next_int()
        reader.next_int()
    with pytest.raises(JsonDataError) as err:
        reader.next_int()
    assert str(err.value) == expected


def test_error_after_nested_values_points_at_the_right_element(reader_factory):
    from streamjson import JsonDataError
    reader = reader_factory.new_reader('[{"n":1},[2],{"n":"three"}]')
    reader.begin_array()
    reader.begin_object()
    reader.next_name()
    reader.next_int()
    reader.end_object()
    reader.begin_array()
    reader.next_int()
    reader.end_array()
    reader.begin_object()
    reader.next_name()
    with pytest.raises(JsonDataError) as err:
        reader.next_int()
    assert str(err.value) == "Expected an int but was three at path $[2].n"
