"""``Binder``: finds the ``JsonAdapter`` for a type.

::

    binder = Binder()
    orders = binder.adapter(list[Order]).loads(text)

Adapters are built once per type and cached. A type is resolved by asking
each factory in turn: your own factories first, then the built-in types
(str, int, float, bool, Decimal, Enum, Any, Optional, list, tuple, set,
dict), then dataclasses.
"""
import dataclasses
import types
import typing
from decimal import Decimal

from . import adapters as a
from .class_adapter import ClassJsonAdapter


class _Lazy(a.JsonAdapter):
    """Stands in for an adapter that is still being built (a recursive type)."""

    def __init__(self, tp):
        self.tp = tp
        self.delegate = None

    def from_json(self, reader):
        return self.delegate.from_json(reader)

    def to_json(self, writer, value):
        self.delegate.to_json(writer, value)

    def __repr__(self):
        return f"JsonAdapter(<{self.tp!r}>)"


SCALARS = {str: a.StrAdapter, int: a.IntAdapter, float: a.FloatAdapter, bool: a.BoolAdapter,
           Decimal: a.DecimalAdapter}


def standard_factory(tp, binder):
    if tp in SCALARS:
        return SCALARS[tp]()
    if tp is typing.Any or tp is object:
        return a.AnyAdapter().nullsafe()
    if a.is_enum(tp):
        return a.EnumAdapter(tp)
    origin, args = typing.get_origin(tp), typing.get_args(tp)
    if origin is typing.Union or origin is types.UnionType:
        options = [arg for arg in args if arg is not type(None)]
        if len(options) == 1 and len(args) == 2:
            return binder.adapter(options[0]).nullsafe()
        raise TypeError(f"Only Optional unions are supported, not {tp!r}")
    if tp in (list, tuple, set, frozenset):
        origin, args = tp, (typing.Any,)
    if tp is dict:
        origin, args = dict, (str, typing.Any)
    if origin in (list, set, frozenset) or (origin is tuple and len(args) == 2 and args[1] is Ellipsis):
        return a.ListAdapter(binder.adapter(args[0]), container=origin)
    if origin is tuple:
        raise TypeError(f"Only variable-length tuples (tuple[X, ...]) are supported, not {tp!r}")
    if origin is dict:
        key, value = args
        if key not in (str, int) and not a.is_enum(key):
            raise TypeError(f"Map keys must be str, int or an Enum, not {key!r}")
        return a.DictAdapter(binder.adapter(key), binder.adapter(value))
    return None


def dataclass_factory(tp, binder):
    if isinstance(tp, type) and dataclasses.is_dataclass(tp):
        return ClassJsonAdapter(tp, binder)
    return None


class Binder:
    def __init__(self, factories=(), adapters=None):
        """``factories``: callables ``(type, binder) -> JsonAdapter or None``,
        tried before the built-in ones. ``adapters``: ``{type: adapter}`` for
        exact types."""
        self._factories = list(factories) + [standard_factory, dataclass_factory]
        self._cache = dict(adapters or {})
        self._building = {}

    def adapter(self, tp):
        """The adapter for ``tp`` (built once, then cached)."""
        cached = self._cache.get(tp)
        if cached is not None:
            return cached
        if tp in self._building:
            return self._building[tp]
        lazy = self._building[tp] = _Lazy(tp)
        try:
            for factory in self._factories:
                adapter = factory(tp, self)
                if adapter is not None:
                    break
            else:
                raise TypeError(f"No JsonAdapter for {tp!r}")
        finally:
            del self._building[tp]
        lazy.delegate = adapter
        self._cache[tp] = adapter
        return adapter
