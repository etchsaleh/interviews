"""``JsonStringWriter``: a writer that produces JSON text."""
import math
from decimal import Decimal

from . import scope
from .exceptions import JsonStateError
from .writer import JsonWriter

# Control characters, quotes and backslashes; U+2028 and U+2029 too, because
# they end a line in JavaScript.
REPLACEMENTS = {chr(i): f"\\u{i:04x}" for i in range(0x20)}
REPLACEMENTS.update({'"': '\\"', "\\": "\\\\", "\t": "\\t", "\b": "\\b", "\n": "\\n", "\r": "\\r", "\f": "\\f",
                     "\u2028": "\\u2028", "\u2029": "\\u2029"})
HTML_SAFE = dict(REPLACEMENTS, **{"<": "\\u003c", ">": "\\u003e", "&": "\\u0026", "=": "\\u003d", "'": "\\u0027"})


class JsonStringWriter(JsonWriter):
    def __init__(self):
        super().__init__()
        self._out = []
        self.html_safe = False

    def getvalue(self):
        """The JSON written so far."""
        return "".join(self._out)

    # ------------------------------------------------------------------ structure
    def begin_array(self):
        self._write_deferred_name()
        return self._open(scope.EMPTY_ARRAY, "[")

    def end_array(self):
        return self._close(scope.EMPTY_ARRAY, scope.NONEMPTY_ARRAY, "]")

    def begin_object(self):
        self._write_deferred_name()
        return self._open(scope.EMPTY_OBJECT, "{")

    def end_object(self):
        self._promote_value_to_name = False
        return self._close(scope.EMPTY_OBJECT, scope.NONEMPTY_OBJECT, "}")

    def _open(self, empty, bracket):
        self._before_value()
        self._push_scope(empty)
        self._path_indices[self._stack_size - 1] = 0
        self._out.append(bracket)
        return self

    def _close(self, empty, nonempty, bracket):
        context = self._peek_scope()
        if context not in (empty, nonempty):
            raise JsonStateError("Nesting problem.")
        if self._deferred_name is not None:
            raise JsonStateError(f"Dangling name: {self._deferred_name}")
        self._stack_size -= 1
        self._path_names[self._stack_size] = None
        self._path_indices[self._stack_size - 1] += 1
        if context == nonempty:
            self._newline()
        self._out.append(bracket)
        return self

    # ------------------------------------------------------------------ values
    def null_value(self):
        if self._deferred_name is not None:
            if not self.serialize_nulls:
                # Leave the property out altogether.
                return self
            self._write_deferred_name()
        self._before_value()
        self._out.append("null")
        self._path_indices[self._stack_size - 1] += 1
        return self

    def _write_bool(self, value):
        self._write_deferred_name()
        self._before_value()
        self._out.append("true" if value else "false")
        self._path_indices[self._stack_size - 1] += 1
        return self

    def _write_number(self, value):
        self._write_deferred_name()
        self._before_value()
        if isinstance(value, float):
            if math.isnan(value):
                text = "NaN"
            elif math.isinf(value):
                text = "Infinity" if value > 0 else "-Infinity"
            else:
                text = repr(value)
        elif isinstance(value, Decimal):
            text = str(value)
        else:
            text = str(value)
        self._out.append(text)
        self._path_indices[self._stack_size - 1] += 1
        return self

    def _write_string(self, value):
        self._write_deferred_name()
        self._before_value()
        self._string(value)
        self._path_indices[self._stack_size - 1] += 1
        return self

    def _string(self, value):
        table = HTML_SAFE if self.html_safe else REPLACEMENTS
        self._out.append('"')
        start = 0
        for i, c in enumerate(value):
            replacement = table.get(c)
            if replacement is None:
                continue
            if start < i:
                self._out.append(value[start:i])
            self._out.append(replacement)
            start = i + 1
        if start < len(value):
            self._out.append(value[start:])
        self._out.append('"')

    # ------------------------------------------------------------------ separators
    def _write_deferred_name(self):
        if self._deferred_name is not None:
            self._before_name()
            self._string(self._deferred_name)
            self._deferred_name = None

    def _newline(self):
        if not self.indent:
            return
        self._out.append("\n")
        self._out.append(self.indent * (self._stack_size - 1))

    def _before_name(self):
        """Write what goes before a property name: a comma if the object
        already has a property, and the line break and indentation."""
        context = self._peek_scope()
        if context == scope.NONEMPTY_OBJECT:
            self._out.append(",")
        elif context != scope.EMPTY_OBJECT:
            raise JsonStateError("Nesting problem.")
        self._newline()
        self._replace_top(scope.DANGLING_NAME)

    def _before_value(self):
        """Write what goes before a value (a comma, a colon, a line break) and
        update the current scope."""
        context = self._peek_scope()
        if context == scope.NONEMPTY_DOCUMENT:
            if not self.lenient:
                raise JsonStateError("JSON must have only one top-level value.")
            self._out.append("\n")
        elif context == scope.EMPTY_DOCUMENT:
            self._replace_top(scope.NONEMPTY_DOCUMENT)
        elif context == scope.EMPTY_ARRAY:
            self._replace_top(scope.NONEMPTY_ARRAY)
            self._newline()
        elif context == scope.NONEMPTY_ARRAY:
            self._out.append(",")
            self._newline()
        elif context == scope.DANGLING_NAME:
            self._out.append(": " if self.indent else ":")
            self._replace_top(scope.NONEMPTY_OBJECT)
        elif context in (scope.EMPTY_OBJECT, scope.NONEMPTY_OBJECT):
            raise JsonStateError(f"Expected a name before the value at {self.path}")
        else:
            raise JsonStateError("Nesting problem.")
        if context in (scope.EMPTY_DOCUMENT, scope.NONEMPTY_DOCUMENT):
            self._replace_top(scope.NONEMPTY_DOCUMENT)

    def close(self):
        size = self._stack_size
        if size > 1 or (size == 1 and self._scopes[0] != scope.NONEMPTY_DOCUMENT):
            raise JsonStateError("Incomplete document")
        self._stack_size = 0
