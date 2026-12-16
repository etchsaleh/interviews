"""``ClassJsonAdapter``: dataclasses to and from JSON objects.

Each dataclass field is a *binding*: its JSON name (``json_field(name=...)``
or the attribute name) and the adapter for its type. When decoding:

* names that match no binding are skipped (or rejected with ``fail_on_unknown``);
* a ``null`` for a field whose type isn't ``Optional`` is an error;
* a property that is absent takes the field's default: ``default``,
  ``default_factory()``, or ``None`` for an ``Optional`` field without one.
  Without any of those it is required, and missing it is an error.

When encoding, fields are written in declaration order. ``None`` values are
left out unless the writer has ``serialize_nulls`` set.
"""
import dataclasses
import types
import typing

from .adapters import JsonAdapter
from .exceptions import JsonDataError
from .reader import Options
from .token import Token


def _nullable(tp):
    if tp is typing.Any or tp is object:
        return True
    origin = typing.get_origin(tp)
    return (origin is typing.Union or origin is types.UnionType) and type(None) in typing.get_args(tp)


class _Binding:
    __slots__ = ("name", "json_name", "adapter", "nullable")

    def __init__(self, name, json_name, adapter, nullable):
        self.name = name
        self.json_name = json_name
        self.adapter = adapter
        self.nullable = nullable

    def describe(self):
        if self.json_name == self.name:
            return f"'{self.name}'"
        return f"'{self.name}' (JSON name '{self.json_name}')"


class ClassJsonAdapter(JsonAdapter):
    def __init__(self, cls, binder):
        self.cls = cls
        hints = typing.get_type_hints(cls)
        self.bindings = []
        self._defaults = {}  # field name -> its default value
        for f in dataclasses.fields(cls):
            has_default = f.default is not dataclasses.MISSING or f.default_factory is not dataclasses.MISSING
            if f.metadata.get("json_ignore") or not f.init:
                if f.init and not has_default:
                    raise TypeError(f"{cls.__name__}.{f.name} is ignored by JSON, so it needs a default")
                continue
            tp = hints[f.name]
            binding = _Binding(f.name, f.metadata.get("json_name") or f.name, binder.adapter(tp), _nullable(tp))
            self.bindings.append(binding)
            if f.default is not dataclasses.MISSING:
                self._defaults[f.name] = f.default
            elif f.default_factory is not dataclasses.MISSING:
                self._defaults[f.name] = f.default_factory()
            elif binding.nullable:
                self._defaults[f.name] = None
        names = [b.json_name for b in self.bindings]
        duplicates = sorted({n for n in names if names.count(n) > 1})
        if duplicates:
            raise TypeError(f"{cls.__name__} has more than one field named {duplicates} in JSON")
        self.options = Options(names)

    def from_json(self, reader):
        path = reader.path  # where this object starts, for messages about the whole object
        reader.begin_object()
        values = {}
        while reader.has_next():
            index = reader.select_name(self.options)
            if index == -1:
                reader.skip_name()
                reader.skip_value()
                continue
            binding = self.bindings[index]
            if binding.name in values:
                raise JsonDataError(f"Multiple values for {binding.describe()} at {reader.path}")
            if reader.peek() is Token.NULL and not binding.nullable:
                raise JsonDataError(f"Non-null value {binding.describe()} was null at {reader.path}")
            values[binding.name] = binding.adapter.from_json(reader)
        reader.end_object()
        for binding in self.bindings:
            if binding.name in values:
                continue
            if binding.name not in self._defaults:
                raise JsonDataError(f"Required value {binding.describe()} missing at {path}")
            values[binding.name] = self._defaults[binding.name]
        return self.cls(**values)

    def to_json(self, writer, value):
        if not isinstance(value, self.cls):
            raise JsonDataError(f"Expected a {self.cls.__name__} but was {value!r} at {writer.path}")
        writer.begin_object()
        for binding in self.bindings:
            item = getattr(value, binding.name)
            writer.name(binding.json_name)
            if item is None:
                writer.null_value()
            else:
                binding.adapter.to_json(writer, item)
        writer.end_object()

    def __repr__(self):
        return f"JsonAdapter({self.cls.__name__})"
