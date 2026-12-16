"""The streaming writer API, shared by both implementations.

::

    writer = JsonWriter.to_string(indent="  ")
    writer.begin_object()
    writer.name("id").value("o_1")
    writer.name("coupon").null_value()      # left out unless serialize_nulls
    writer.end_object()
    print(writer.getvalue())

``JsonStringWriter`` (``JsonWriter.to_string()``) produces JSON text;
``JsonValueWriter`` (``JsonWriter.to_value()``) builds Python dicts and lists.

A property's name is *deferred*: ``name()`` only records it, and it is written
together with its value. That is what lets ``null_value()`` drop both the name
and the value when ``serialize_nulls`` is off (the default).
"""
import math
from decimal import Decimal

from . import scope
from .exceptions import JsonDataError, JsonStateError


class JsonWriter:
    def __init__(self):
        self._stack_size = 0
        self._scopes = [0] * 32
        self._path_names = [None] * 32
        self._path_indices = [0] * 32
        self._deferred_name = None
        self._promote_value_to_name = False
        self.indent = ""
        self.lenient = False
        self.serialize_nulls = False
        self._push_scope(scope.EMPTY_DOCUMENT)

    # ------------------------------------------------------------------ factories
    @staticmethod
    def to_string(indent=""):
        from .string_writer import JsonStringWriter
        writer = JsonStringWriter()
        writer.indent = indent
        return writer

    @staticmethod
    def to_value():
        from .value_writer import JsonValueWriter
        return JsonValueWriter()

    # ------------------------------------------------------------------ scopes
    def _push_scope(self, new_top):
        if self._stack_size == len(self._scopes):
            if self._stack_size == scope.MAX_DEPTH:
                raise JsonDataError(f"Nesting too deep at {self.path}: circular reference?")
            grow = len(self._scopes)
            self._scopes.extend([0] * grow)
            self._path_names.extend([None] * grow)
            self._path_indices.extend([0] * grow)
        self._scopes[self._stack_size] = new_top
        self._stack_size += 1

    def _peek_scope(self):
        if self._stack_size == 0:
            raise JsonStateError("JsonWriter is closed.")
        return self._scopes[self._stack_size - 1]

    def _replace_top(self, top):
        self._scopes[self._stack_size - 1] = top

    @property
    def path(self):
        """The JSONPath of the value being written, e.g. ``$.items[2]``."""
        return scope.json_path(self._stack_size, self._scopes, self._path_names, self._path_indices)

    # ------------------------------------------------------------------ API
    def begin_array(self):
        raise NotImplementedError

    def end_array(self):
        raise NotImplementedError

    def begin_object(self):
        raise NotImplementedError

    def end_object(self):
        raise NotImplementedError

    def name(self, name):
        """Record the name of the next property. It's written with its value."""
        if not isinstance(name, str):
            raise TypeError(f"name must be a str, not {type(name).__name__}")
        context = self._peek_scope()
        if context not in (scope.EMPTY_OBJECT, scope.NONEMPTY_OBJECT) or self._deferred_name is not None:
            raise JsonStateError("Nesting problem.")
        self._deferred_name = name
        self._path_names[self._stack_size - 1] = name
        self._promote_value_to_name = False
        return self

    def value(self, value):
        """Write a str, int, float, Decimal, bool or None."""
        if value is None:
            return self.null_value()
        if self._promote_value_to_name:
            self._promote_value_to_name = False
            return self.name(_key_text(value))
        if isinstance(value, bool):
            return self._write_bool(value)
        if isinstance(value, (int, float, Decimal)):
            if isinstance(value, float) and not self.lenient and (math.isnan(value) or math.isinf(value)):
                raise ValueError(f"Numeric values must be finite, but was {value}")
            return self._write_number(value)
        if isinstance(value, str):
            return self._write_string(value)
        raise TypeError(f"Cannot write {type(value).__name__} with value(); use json_value() for containers")

    def null_value(self):
        raise NotImplementedError

    def json_value(self, value):
        """Write any JSON-compatible Python value: dicts (str keys), lists,
        tuples and the scalars ``value()`` accepts."""
        if isinstance(value, dict):
            self.begin_object()
            for key, item in value.items():
                self.name(_key_text(key))
                self.json_value(item)
            self.end_object()
        elif isinstance(value, (list, tuple)):
            self.begin_array()
            for item in value:
                self.json_value(item)
            self.end_array()
        else:
            self.value(value)
        return self

    def promote_value_to_name(self):
        """The next value written is used as a property name (for maps whose
        keys are numbers or enums)."""
        context = self._peek_scope()
        if context not in (scope.EMPTY_OBJECT, scope.NONEMPTY_OBJECT):
            raise JsonStateError("Nesting problem.")
        self._promote_value_to_name = True
        return self

    def close(self):
        raise NotImplementedError

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        if exc[0] is None:
            self.close()
        return False


def _key_text(key):
    if isinstance(key, str):
        return key
    if isinstance(key, bool) or key is None:
        raise JsonDataError(f"Map keys must be strings or numbers, not {key!r}")
    if isinstance(key, (int, float, Decimal)):
        return str(key)
    if hasattr(key, "value") and isinstance(key.value, str):  # an Enum member
        return key.value
    raise JsonDataError(f"Map keys must be strings or numbers, not {key!r}")
