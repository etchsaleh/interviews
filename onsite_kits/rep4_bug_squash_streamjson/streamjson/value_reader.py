"""``JsonValueReader``: the reader API over already-decoded Python objects.

Useful when JSON arrives as a dict (from a web framework, a message queue or
``json.loads``) and should go through the same adapters as JSON text::

    reader = JsonReader.of_value({"id": "o_1", "items": [{"sku": "A", "qty": 2}]})

Each open level keeps an iterator over its contents and the item it is
positioned on (``_heads``): a value for the document and for arrays, a
``(name, value)`` pair for objects. Once a name is read the object's scope is
``DANGLING_NAME`` and its head becomes the value.
"""
import math
from decimal import Decimal

from . import scope
from .exceptions import JsonDataError, JsonStateError
from .reader import JsonReader, parse_float, parse_int
from .token import Token

END = object()  # the head of a level whose contents are all consumed


class _Promoted:
    """An object property whose name is to be read as a value first."""
    __slots__ = ("name", "value")

    def __init__(self, name, value):
        self.name, self.value = name, value


def _token_of(value):
    if value is None:
        return Token.NULL
    if isinstance(value, bool):
        return Token.BOOLEAN
    if isinstance(value, (int, float, Decimal)):
        return Token.NUMBER
    if isinstance(value, str):
        return Token.STRING
    if isinstance(value, (list, tuple)):
        return Token.BEGIN_ARRAY
    if isinstance(value, dict):
        return Token.BEGIN_OBJECT
    raise JsonDataError(f"Unsupported value {value!r}, a {type(value).__name__}")


class JsonValueReader(JsonReader):
    def __init__(self, value):
        super().__init__()
        self._iters = [None] * 32
        self._heads = [None] * 32
        self._push_scope(scope.NONEMPTY_DOCUMENT)
        self._heads[0] = value

    def _push_scope(self, new_top):
        super()._push_scope(new_top)
        if len(self._iters) < len(self._scopes):
            grow = len(self._scopes) - len(self._iters)
            self._iters.extend([None] * grow)
            self._heads.extend([None] * grow)

    # ------------------------------------------------------------------ position
    def _top(self):
        self._check_open()
        return self._stack_size - 1

    def _head(self):
        i = self._top()
        head = self._heads[i]
        if isinstance(head, _Promoted):
            return head.name
        return head

    def _advance(self, i):
        """Move level i past the item it is positioned on."""
        it = self._iters[i]
        self._heads[i] = END if it is None else next(it, END)

    def _consumed(self):
        """The current value has been read: move on, and count it."""
        i = self._top()
        head = self._heads[i]
        if isinstance(head, _Promoted):
            self._heads[i] = head.value  # the name was read as a value; its value comes next
            return
        if self._scopes[i] == scope.DANGLING_NAME:
            self._scopes[i] = scope.NONEMPTY_OBJECT
        elif self._scopes[i] == scope.EMPTY_ARRAY:
            self._scopes[i] = scope.NONEMPTY_ARRAY
        self._advance(i)
        self._path_indices[i] += 1

    def _in_object_at_name(self, i):
        return self._scopes[i] in (scope.EMPTY_OBJECT, scope.NONEMPTY_OBJECT) and self._heads[i] is not END

    def peek(self):
        i = self._top()
        s, head = self._scopes[i], self._heads[i]
        if head is END:
            if s in scope.ARRAY_SCOPES:
                return Token.END_ARRAY
            if s in scope.OBJECT_SCOPES:
                return Token.END_OBJECT
            return Token.END_DOCUMENT
        if self._in_object_at_name(i):
            return Token.NAME
        if isinstance(head, _Promoted):
            return Token.STRING
        return _token_of(head)

    def has_next(self):
        return self.peek() not in (Token.END_ARRAY, Token.END_OBJECT, Token.END_DOCUMENT)

    # ------------------------------------------------------------------ structure
    def begin_array(self):
        if self.peek() is not Token.BEGIN_ARRAY:
            raise self._unexpected("BEGIN_ARRAY")
        values = self._head()
        self._push_scope(scope.EMPTY_ARRAY)
        i = self._stack_size - 1
        self._iters[i] = iter(values)
        self._path_indices[i] = 0
        self._advance(i)

    def end_array(self):
        if self.peek() is not Token.END_ARRAY:
            raise self._unexpected("END_ARRAY")
        self._pop()

    def begin_object(self):
        if self.peek() is not Token.BEGIN_OBJECT:
            raise self._unexpected("BEGIN_OBJECT")
        mapping = self._head()
        self._push_scope(scope.EMPTY_OBJECT)
        i = self._stack_size - 1
        self._iters[i] = iter(mapping.items())
        self._path_names[i] = None
        self._advance(i)

    def end_object(self):
        if self.peek() is not Token.END_OBJECT:
            raise self._unexpected("END_OBJECT")
        self._pop()

    def _pop(self):
        i = self._stack_size - 1
        self._iters[i] = self._heads[i] = None
        self._path_names[i] = None
        self._stack_size -= 1
        self._consumed()  # the array or object was one value of its parent

    # ------------------------------------------------------------------ names
    def _name_pair(self, expected="a name"):
        i = self._top()
        if not self._in_object_at_name(i):
            raise self._unexpected(expected)
        name, value = self._heads[i]
        if not isinstance(name, str):
            raise JsonDataError(f"Expected a name but was {name!r}, a {type(name).__name__}, at path {self.path}")
        return i, name, value

    def next_name(self):
        i, name, value = self._name_pair()
        self._scopes[i] = scope.DANGLING_NAME
        self._heads[i] = value
        self._path_names[i] = name
        return name

    def select_name(self, options):
        i = self._top()
        if not self._in_object_at_name(i):
            return -1
        _, name, _ = self._name_pair()
        index = options.index_of(name)
        if index != -1:
            self.next_name()
        return index

    def skip_name(self):
        if self.fail_on_unknown:
            raise JsonDataError(f"Cannot skip unexpected {self.peek()} at {self.path}")
        i, _, value = self._name_pair()
        self._scopes[i] = scope.DANGLING_NAME
        self._heads[i] = value
        self._path_names[i] = "null"

    def promote_name_to_value(self):
        if self.peek() is Token.NAME:
            i, name, value = self._name_pair()
            self._scopes[i] = scope.DANGLING_NAME
            self._heads[i] = _Promoted(name, value)
            self._path_names[i] = name

    # ------------------------------------------------------------------ values
    def next_string(self):
        token = self.peek()
        value = self._head()
        if token is Token.STRING:
            result = value
        elif token is Token.NUMBER:
            result = _number_text(value)
        else:
            raise self._unexpected("a string")
        self._consumed()
        return result

    def select_string(self, options):
        if self.peek() is not Token.STRING:
            return -1
        index = options.index_of(self._head())
        if index != -1:
            self._consumed()
        return index

    def next_bool(self):
        if self.peek() is not Token.BOOLEAN:
            raise self._unexpected("a boolean")
        value = self._head()
        self._consumed()
        return value

    def next_null(self):
        if self.peek() is not Token.NULL:
            raise self._unexpected("null")
        self._consumed()
        return None

    def next_float(self):
        token = self.peek()
        value = self._head()
        if token is Token.NUMBER:
            result = float(value)
        elif token is Token.STRING:
            result = parse_float(value, self)
        else:
            raise self._unexpected("a float")
        self._check_finite(result)
        self._consumed()
        return result

    def next_int(self):
        token = self.peek()
        value = self._head()
        if token is Token.NUMBER:
            if isinstance(value, int):
                result = value
            else:
                result = parse_int(_number_text(value), self)
        elif token is Token.STRING:
            result = parse_int(value, self)
        else:
            raise self._unexpected("an int")
        self._consumed()
        return result

    def skip_value(self):
        if self.fail_on_unknown:
            raise JsonDataError(f"Cannot skip unexpected {self.peek()} at {self.path}")
        token = self.peek()
        if token in (Token.END_ARRAY, Token.END_OBJECT, Token.END_DOCUMENT):
            raise self._unexpected("a value")
        i = self._top()
        if token is Token.NAME:
            _, _, value = self._name_pair()
            self._scopes[i] = scope.DANGLING_NAME
            self._heads[i] = value
        else:
            self._consumed()
        self._path_names[i] = "null"

    def close(self):
        for i in range(self._stack_size):
            self._iters[i] = self._heads[i] = None
        self._scopes[0] = scope.CLOSED
        self._stack_size = 1

    def __repr__(self):
        return f"JsonValueReader(at {self.path})"


def _number_text(value):
    if isinstance(value, float):
        if math.isnan(value):
            return "NaN"
        if math.isinf(value):
            return "Infinity" if value > 0 else "-Infinity"
        return repr(value)
    return str(value)
