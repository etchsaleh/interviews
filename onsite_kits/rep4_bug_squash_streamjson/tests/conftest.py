"""Most reader and writer tests run against both implementations.

``reader_factory.new_reader(text)`` gives a reader over JSON text: the string
reader reads the text itself; the value reader reads ``json.loads(text)``.
``writer_factory.new_writer()`` gives a writer, and ``.result(writer)``
returns what it wrote as Python objects, so both can be compared.
"""
import json

import pytest

from streamjson import JsonReader, JsonWriter


class StringReaderFactory:
    name = "string"
    reads_text = True

    def new_reader(self, text):
        return JsonReader.of(text)

    def __repr__(self):
        return "string"


class ValueReaderFactory:
    name = "value"
    reads_text = False

    def new_reader(self, text):
        return JsonReader.of_value(json.loads(text))

    def __repr__(self):
        return "value"


class StringWriterFactory:
    name = "string"

    def new_writer(self):
        return JsonWriter.to_string()

    def result(self, writer):
        return json.loads(writer.getvalue())

    def __repr__(self):
        return "string"


class ValueWriterFactory:
    name = "value"

    def new_writer(self):
        return JsonWriter.to_value()

    def result(self, writer):
        return writer.root()

    def __repr__(self):
        return "value"


@pytest.fixture(params=[StringReaderFactory(), ValueReaderFactory()], ids=repr)
def reader_factory(request):
    return request.param


@pytest.fixture(params=[StringWriterFactory(), ValueWriterFactory()], ids=repr)
def writer_factory(request):
    return request.param
