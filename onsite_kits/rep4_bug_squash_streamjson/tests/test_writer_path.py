"""Paths while writing, for both writers (ported from Moshi's JsonWriterPathTest)."""


def test_path(writer_factory):
    w = writer_factory.new_writer()
    assert w.path == "$"
    w.begin_object()
    assert w.path == "$."
    w.name("a")
    assert w.path == "$.a"
    w.begin_array()
    assert w.path == "$.a[0]"
    w.value(2)
    assert w.path == "$.a[1]"
    w.value(True)
    assert w.path == "$.a[2]"
    w.value(False)
    assert w.path == "$.a[3]"
    w.null_value()
    assert w.path == "$.a[4]"
    w.value("b")
    assert w.path == "$.a[5]"
    w.begin_object()
    assert w.path == "$.a[5]."
    w.name("c")
    assert w.path == "$.a[5].c"
    w.value("d")
    assert w.path == "$.a[5].c"
    w.end_object()
    assert w.path == "$.a[6]"
    w.begin_array()
    assert w.path == "$.a[6][0]"
    w.value(3)
    assert w.path == "$.a[6][1]"
    w.end_array()
    assert w.path == "$.a[7]"
    w.end_array()
    assert w.path == "$.a"
    w.end_object()
    assert w.path == "$"
    assert writer_factory.result(w) == {"a": [2, True, False, None, "b", {"c": "d"}, [3]]}


def test_array_of_objects(writer_factory):
    w = writer_factory.new_writer()
    w.begin_array()
    for i in range(3):
        assert w.path == f"$[{i}]"
        w.begin_object()
        w.name("n").value(i)
        w.end_object()
    assert w.path == "$[3]"
    w.end_array()
    assert writer_factory.result(w) == [{"n": 0}, {"n": 1}, {"n": 2}]


def test_nested_arrays(writer_factory):
    w = writer_factory.new_writer()
    w.begin_array()
    w.begin_array()
    w.end_array()
    assert w.path == "$[1]"
    w.begin_array()
    w.value(1)
    assert w.path == "$[1][1]"
    w.end_array()
    w.end_array()
    assert w.path == "$"


def test_object_path(writer_factory):
    w = writer_factory.new_writer()
    w.begin_object()
    w.name("a").value(1)
    assert w.path == "$.a"
    w.name("b")
    assert w.path == "$.b"
    w.value(2)
    w.end_object()
    assert w.path == "$"


def test_closed_object_name_is_forgotten(writer_factory):
    w = writer_factory.new_writer()
    w.begin_array()
    w.begin_object()
    w.name("a").value(1)
    w.end_object()
    w.begin_object()
    assert w.path == "$[1]."
