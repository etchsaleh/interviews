"""Exceptions raised while reading or writing JSON."""


class JsonError(Exception):
    """Base class for every error this library raises on purpose."""


class JsonEncodingError(JsonError):
    """The text is not valid JSON (or not valid for the reader's leniency).

    Raised by readers for malformed input: an unterminated string, a missing
    comma, a value where a name was expected, and so on.
    """


class JsonDataError(JsonError):
    """The JSON is well formed, but not what the caller asked for.

    For example ``next_int()`` on a string that isn't a number, a missing
    required property, or an unknown name when ``fail_on_unknown`` is set.
    """


class JsonStateError(JsonError):
    """A reader or writer was used out of order (closing an object that isn't
    open, writing a second top-level value, writing a name inside an array...)."""
