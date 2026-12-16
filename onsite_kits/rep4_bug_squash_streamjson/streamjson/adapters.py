"""``JsonAdapter``: converts one Python type to and from JSON.

Adapters stream: ``from_json(reader)`` reads exactly one value from a
``JsonReader`` and ``to_json(writer, value)`` writes exactly one value. The
convenience methods (``loads``/``dumps`` for text, ``from_json_value`` /
``to_json_value`` for Python objects) set up the reader or writer for you.

Get adapters from a ``Binder`` (see ``binder.py``) rather than building them,
so nested types are resolved and adapters are shared.
"""
import enum
from decimal import Decimal, InvalidOperation

from .exceptions import JsonDataError
from .reader import JsonReader
from .token import Token
from .writer import JsonWriter


class JsonAdapter:
    """Base class. Subclasses implement ``from_json`` and ``to_json``."""

    def from_json(self, reader):
        raise NotImplementedError

    def to_json(self, writer, value):
        raise NotImplementedError

    # ------------------------------------------------------------------ conveniences
    def loads(self, text):
        """Decode JSON text. The whole document must be one value."""
        reader = JsonReader.of(text)
        result = self.from_json(reader)
        if reader.peek() is not Token.END_DOCUMENT:
            raise JsonDataError("JSON document was not fully consumed.")
        return result

    def dumps(self, value, indent=""):
        writer = JsonWriter.to_string(indent)
        self.to_json(writer, value)
        return writer.getvalue()

    def from_json_value(self, obj):
        """Decode already-parsed JSON (dicts, lists, ...)."""
        reader = JsonReader.of_value(obj)
        result = self.from_json(reader)
        if reader.peek() is not Token.END_DOCUMENT:
            raise JsonDataError("JSON document was not fully consumed.")
        return result

    def to_json_value(self, value):
        writer = JsonWriter.to_value()
        self.to_json(writer, value)
        return writer.root()

    # ------------------------------------------------------------------ variants
    def nullsafe(self):
        """This adapter, plus ``null`` <-> ``None``."""
        return self if isinstance(self, NullSafeAdapter) else NullSafeAdapter(self)

    def non_null(self):
        """This adapter, refusing ``null`` and ``None``."""
        return NonNullAdapter(self)

    def lenient(self):
        """This adapter, reading and writing leniently."""
        return _Configured(self, lenient=True)

    def fail_on_unknown(self):
        """This adapter, raising instead of skipping unknown names."""
        return _Configured(self, fail_on_unknown=True)

    def serialize_nulls(self):
        """This adapter, writing ``null`` properties instead of leaving them out."""
        return _Configured(self, serialize_nulls=True)


class NullSafeAdapter(JsonAdapter):
    def __init__(self, delegate):
        self.delegate = delegate

    def from_json(self, reader):
        if reader.peek() is Token.NULL:
            return reader.next_null()
        return self.delegate.from_json(reader)

    def to_json(self, writer, value):
        if value is None:
            writer.null_value()
        else:
            self.delegate.to_json(writer, value)

    def __repr__(self):
        return f"{self.delegate!r}.nullsafe()"


class NonNullAdapter(JsonAdapter):
    def __init__(self, delegate):
        self.delegate = delegate

    def from_json(self, reader):
        if reader.peek() is Token.NULL:
            raise JsonDataError(f"Unexpected null at {reader.path}")
        return self.delegate.from_json(reader)

    def to_json(self, writer, value):
        if value is None:
            raise JsonDataError(f"Unexpected null at {writer.path}")
        self.delegate.to_json(writer, value)

    def __repr__(self):
        return f"{self.delegate!r}.non_null()"


class _Configured(JsonAdapter):
    """Applies reader/writer settings for the duration of one call."""

    def __init__(self, delegate, **settings):
        self.delegate = delegate
        self.settings = settings

    def _apply(self, target, call):
        keys = [k for k in self.settings if hasattr(target, k)]
        saved = {k: getattr(target, k) for k in keys}
        for k in keys:
            setattr(target, k, self.settings[k])
        try:
            return call()
        finally:
            for k, v in saved.items():
                setattr(target, k, v)

    def from_json(self, reader):
        return self._apply(reader, lambda: self.delegate.from_json(reader))

    def to_json(self, writer, value):
        return self._apply(writer, lambda: self.delegate.to_json(writer, value))

    def __repr__(self):
        return f"{self.delegate!r} with {self.settings}"


# ---------------------------------------------------------------------- built-in adapters
class StrAdapter(JsonAdapter):
    def from_json(self, reader):
        return reader.next_string()

    def to_json(self, writer, value):
        writer.value(value)

    def __repr__(self):
        return "JsonAdapter(str)"


class IntAdapter(JsonAdapter):
    def from_json(self, reader):
        return reader.next_int()

    def to_json(self, writer, value):
        writer.value(int(value))

    def __repr__(self):
        return "JsonAdapter(int)"


class FloatAdapter(JsonAdapter):
    def from_json(self, reader):
        return reader.next_float()

    def to_json(self, writer, value):
        writer.value(float(value))

    def __repr__(self):
        return "JsonAdapter(float)"


class BoolAdapter(JsonAdapter):
    def from_json(self, reader):
        return reader.next_bool()

    def to_json(self, writer, value):
        writer.value(bool(value))

    def __repr__(self):
        return "JsonAdapter(bool)"


class DecimalAdapter(JsonAdapter):
    """Exact decimals, from a JSON number or a numeric string (``"12.50"``)."""

    def from_json(self, reader):
        text = reader.next_string()
        try:
            value = Decimal(text)
        except InvalidOperation:
            raise JsonDataError(f"Expected a decimal but was {text} at path {reader.path}") from None
        if not value.is_finite():
            raise JsonDataError(f"Expected a decimal but was {text} at path {reader.path}")
        return value

    def to_json(self, writer, value):
        writer.value(value)

    def __repr__(self):
        return "JsonAdapter(Decimal)"


class AnyAdapter(JsonAdapter):
    """Plain Python objects: dict, list, str, int, float, bool, None."""

    def from_json(self, reader):
        return reader.read_json_value()

    def to_json(self, writer, value):
        writer.json_value(value)

    def __repr__(self):
        return "JsonAdapter(Any)"


class ListAdapter(JsonAdapter):
    def __init__(self, element, container=list):
        self.element = element
        self.container = container

    def from_json(self, reader):
        values = []
        reader.begin_array()
        while reader.has_next():
            values.append(self.element.from_json(reader))
        reader.end_array()
        return values if self.container is list else self.container(values)

    def to_json(self, writer, value):
        writer.begin_array()
        for item in value:
            self.element.to_json(writer, item)
        writer.end_array()

    def __repr__(self):
        return f"JsonAdapter({self.container.__name__}[{self.element!r}])"


class DictAdapter(JsonAdapter):
    """``dict[K, V]``. Keys are JSON names; for non-str keys (ints, enums) the
    name is read with the key adapter via ``promote_name_to_value``."""

    def __init__(self, key, value):
        self.key = key
        self.value = value

    def from_json(self, reader):
        result = {}
        reader.begin_object()
        while reader.has_next():
            reader.promote_name_to_value()
            key = self.key.from_json(reader)
            item = self.value.from_json(reader)
            if key in result:
                raise JsonDataError(f"Map key '{key}' has multiple values at path {reader.path}")
            result[key] = item
        reader.end_object()
        return result

    def to_json(self, writer, value):
        writer.begin_object()
        for key, item in value.items():
            if key is None:
                raise JsonDataError(f"Map key is null at {writer.path}")
            writer.promote_value_to_name()
            self.key.to_json(writer, key)
            self.value.to_json(writer, item)
        writer.end_object()

    def __repr__(self):
        return f"JsonAdapter(dict[{self.key!r}, {self.value!r}])"


class EnumAdapter(JsonAdapter):
    """An ``Enum`` by value (str or int values)."""

    def __init__(self, enum_type):
        self.enum_type = enum_type
        self.by_value = {member.value: member for member in enum_type}

    def from_json(self, reader):
        path = reader.path  # reading the value moves the path on to the next element
        token = reader.peek()
        raw = reader.next_int() if token is Token.NUMBER else reader.next_string()
        try:
            return self.by_value[raw]
        except (KeyError, TypeError):
            choices = [m.value for m in self.enum_type]
            raise JsonDataError(f"Expected one of {choices} but was {raw!r} at path {path}") from None

    def to_json(self, writer, value):
        if not isinstance(value, self.enum_type):
            raise JsonDataError(f"Expected a {self.enum_type.__name__} but was {value!r} at {writer.path}")
        writer.value(value.value)

    def __repr__(self):
        return f"JsonAdapter({self.enum_type.__name__})"


def is_enum(tp):
    return isinstance(tp, type) and issubclass(tp, enum.Enum)
