"""The streaming reader API, shared by both implementations.

A ``JsonReader`` walks a JSON document one token at a time::

    reader = JsonReader.of('{"id": "o_1", "items": [{"sku": "A", "qty": 2}]}')
    reader.begin_object()
    while reader.has_next():
        name = reader.next_name()
        ...
    reader.end_object()

Two implementations share this interface:

* ``JsonStringReader`` (``JsonReader.of(text)``) tokenizes JSON text;
* ``JsonValueReader`` (``JsonReader.of_value(obj)``) walks Python objects that
  are already decoded (dicts, lists, strings, numbers, booleans and ``None``).

Both keep the same position bookkeeping (see ``scope.py``), so ``path`` and the
paths in error messages are identical whichever one is used.
"""
import math
import re

from . import scope
from .exceptions import JsonDataError, JsonEncodingError, JsonStateError
from .token import Token


class Options:
    """A fixed list of names (or string values) to match with ``select_name``
    or ``select_string``. Build it once and reuse it::

        OPTIONS = Options.of("id", "items", "total")
    """

    __slots__ = ("strings", "_index")

    def __init__(self, strings):
        self.strings = tuple(strings)
        if len(set(self.strings)) != len(self.strings):
            raise ValueError(f"Options contain duplicates: {list(self.strings)}")
        self._index = {s: i for i, s in enumerate(self.strings)}

    @classmethod
    def of(cls, *strings):
        return cls(strings)

    def index_of(self, string):
        """The position of ``string`` in the options, or -1."""
        return self._index.get(string, -1)

    def __len__(self):
        return len(self.strings)

    def __repr__(self):
        return f"Options.of({', '.join(map(repr, self.strings))})"


class JsonReader:
    """Base class of the readers. See the module docstring."""

    def __init__(self):
        self._stack_size = 0
        self._scopes = [0] * 32
        self._path_names = [None] * 32
        self._path_indices = [0] * 32
        self.lenient = False
        self.fail_on_unknown = False

    # ------------------------------------------------------------------ factories
    @staticmethod
    def of(text):
        """A reader over JSON text."""
        from .string_reader import JsonStringReader
        return JsonStringReader(text)

    @staticmethod
    def of_value(value):
        """A reader over already-decoded Python objects."""
        from .value_reader import JsonValueReader
        return JsonValueReader(value)

    # ------------------------------------------------------------------ scopes
    def _push_scope(self, new_top):
        if self._stack_size == len(self._scopes):
            if self._stack_size == scope.MAX_DEPTH:
                raise JsonDataError(f"Nesting too deep at {self.path}")
            grow = len(self._scopes)
            self._scopes.extend([0] * grow)
            self._path_names.extend([None] * grow)
            self._path_indices.extend([0] * grow)
        self._scopes[self._stack_size] = new_top
        self._stack_size += 1

    @property
    def path(self):
        """The JSONPath of the current position, e.g. ``$.items[2].sku``."""
        return scope.json_path(self._stack_size, self._scopes, self._path_names, self._path_indices)

    # ------------------------------------------------------------------ errors
    def _syntax_error(self, message):
        return JsonEncodingError(f"{message} at path {self.path}")

    def _type_mismatch(self, value, expected):
        if value is None:
            return JsonDataError(f"Expected {expected} but was null at path {self.path}")
        return JsonDataError(f"Expected {expected} but was {value}, a {type(value).__name__}, at path {self.path}")

    def _unexpected(self, expected):
        return JsonDataError(f"Expected {expected} but was {self.peek()} at path {self.path}")

    # ------------------------------------------------------------------ API (implemented by subclasses)
    def begin_array(self):
        """Consume ``[``. The next tokens are the array's elements."""
        raise NotImplementedError

    def end_array(self):
        """Consume ``]``, closing the current array."""
        raise NotImplementedError

    def begin_object(self):
        """Consume ``{``. The next tokens are names and values."""
        raise NotImplementedError

    def end_object(self):
        """Consume ``}``, closing the current object."""
        raise NotImplementedError

    def has_next(self):
        """True if the current array or object has another element."""
        raise NotImplementedError

    def peek(self):
        """The type of the next token, without consuming it."""
        raise NotImplementedError

    def next_name(self):
        """Consume a property name and return it."""
        raise NotImplementedError

    def select_name(self, options):
        """If the next name is one of ``options``, consume it and return its
        index. Otherwise return -1 and leave the name to be read or skipped."""
        raise NotImplementedError

    def skip_name(self):
        """Skip the next property name (its value still has to be consumed)."""
        raise NotImplementedError

    def next_string(self):
        """Consume a string (or a number, as text) and return it."""
        raise NotImplementedError

    def select_string(self, options):
        """Like ``select_name``, for a string value."""
        raise NotImplementedError

    def next_bool(self):
        """Consume ``true`` or ``false``."""
        raise NotImplementedError

    def next_null(self):
        """Consume ``null`` and return ``None``."""
        raise NotImplementedError

    def next_float(self):
        """Consume a number (or a numeric string) as a float."""
        raise NotImplementedError

    def next_int(self):
        """Consume a number (or a numeric string) that is a whole number, as an int.

        ``1.0`` is accepted as 1; ``1.5`` is an error, never truncated.
        """
        raise NotImplementedError

    def skip_value(self):
        """Skip the next value, however deeply nested."""
        raise NotImplementedError

    def promote_name_to_value(self):
        """Make the next property name readable as a value, e.g. with
        ``next_int()`` for a map whose keys are numbers."""
        raise NotImplementedError

    def close(self):
        """Close the reader; any further reading is an error."""
        raise NotImplementedError

    # ------------------------------------------------------------------ shared helpers
    def _check_finite(self, value):
        if not self.lenient and (math.isnan(value) or math.isinf(value)):
            raise JsonEncodingError(f"JSON forbids NaN and infinities: {value} at path {self.path}")
        return value

    def _check_open(self):
        if self._stack_size and self._scopes[self._stack_size - 1] == scope.CLOSED:
            raise JsonStateError("JsonReader is closed")

    def read_json_value(self):
        """Read the next value as Python objects: dict, list, str, int or
        float, bool, or None. Numbers without a fraction or exponent are ints."""
        token = self.peek()
        if token is Token.BEGIN_ARRAY:
            values = []
            self.begin_array()
            while self.has_next():
                values.append(self.read_json_value())
            self.end_array()
            return values
        if token is Token.BEGIN_OBJECT:
            result = {}
            self.begin_object()
            while self.has_next():
                name = self.next_name()
                value = self.read_json_value()
                if name in result:
                    raise JsonDataError(
                        f"Map key '{name}' has multiple values at path {self.path}: {result[name]!r} and {value!r}")
                result[name] = value
            self.end_object()
            return result
        if token is Token.STRING:
            return self.next_string()
        if token is Token.NUMBER:
            text = self.next_string()
            return _number(text)
        if token is Token.BOOLEAN:
            return self.next_bool()
        if token is Token.NULL:
            return self.next_null()
        raise JsonStateError(f"Expected a value but was {token} at path {self.path}")

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
        return False


def _number(text):
    """JSON number text to int (no fraction or exponent) or float."""
    if any(c in text for c in ".eE") or text in ("NaN", "Infinity", "-Infinity"):
        return float(text)
    return int(text)


_INT = re.compile(r"-?[0-9]+")
_NUMBER = re.compile(r"-?[0-9]+(\.[0-9]+)?([eE][+-]?[0-9]+)?|NaN|-?Infinity")


def parse_int(text, reader):
    """Shared by both readers: ``text`` as an exact int, or a JsonDataError.

    Accepts JSON number syntax only (Python's ``int()`` would also take
    ``" 7"`` or ``"1_000"``). ``"2.0"`` and ``"2e3"`` are whole numbers.
    """
    if _INT.fullmatch(text):
        return int(text)
    if _NUMBER.fullmatch(text):
        value = float(text)
        if not (math.isnan(value) or math.isinf(value)) and value.is_integer():
            return int(value)
    raise JsonDataError(f"Expected an int but was {text} at path {reader.path}")


def parse_float(text, reader):
    """Shared by both readers: ``text`` as a float, or a JsonDataError."""
    if not _NUMBER.fullmatch(text):
        raise JsonDataError(f"Expected a float but was {text} at path {reader.path}")
    return float(text)
