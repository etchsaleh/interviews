"""streamjson: streaming JSON with paths, and dataclass binding.

A pure-Python take on the design of Square's Moshi library for Java and
Kotlin: a pull-based ``JsonReader`` and push-based ``JsonWriter`` that always
know where they are (``$.orders[2].items[0].sku``), and ``JsonAdapter``s that
bind JSON to Python types on top of them.
"""
from .adapters import JsonAdapter
from .binder import Binder
from .exceptions import JsonDataError, JsonEncodingError, JsonError, JsonStateError
from .fields import json_field
from .reader import JsonReader, Options
from .string_reader import JsonStringReader
from .string_writer import JsonStringWriter
from .token import Token
from .value_reader import JsonValueReader
from .value_writer import JsonValueWriter
from .writer import JsonWriter

__version__ = "1.4.0"

_ANY = Binder().adapter(object)


def loads(text):
    """JSON text to plain Python objects (dict, list, str, int, float, bool, None)."""
    return _ANY.loads(text)


def dumps(value, indent=""):
    """Plain Python objects to JSON text."""
    return _ANY.dumps(value, indent)


__all__ = [
    "Binder", "JsonAdapter", "JsonDataError", "JsonEncodingError", "JsonError", "JsonReader",
    "JsonStateError", "JsonStringReader", "JsonStringWriter", "JsonValueReader", "JsonValueWriter",
    "JsonWriter", "Options", "Token", "dumps", "json_field", "loads",
]
