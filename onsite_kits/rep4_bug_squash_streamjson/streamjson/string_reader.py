"""``JsonStringReader``: a reader that tokenizes JSON text.

The reader looks ahead one token at a time. ``_do_peek()`` skips whitespace
(and, in lenient mode, comments), checks the separators the current scope
expects (``,`` between elements, ``:`` after a name) and records what comes
next in ``self._peeked``. The ``next_*`` methods then consume that token.

Strict by default: exactly RFC 8259 JSON. With ``lenient = True`` it also
accepts comments (``//``, ``#``, ``/* */``), single-quoted and unquoted strings
and names, ``=`` instead of ``:``, ``NaN`` and ``Infinity``, and several
top-level values in one document.
"""
import re

from . import scope
from .exceptions import JsonDataError, JsonEncodingError, JsonStateError
from .reader import JsonReader, parse_float, parse_int
from .token import Token

# What the reader has looked ahead at.
PEEKED_NONE = 0
PEEKED_BEGIN_OBJECT = 1
PEEKED_END_OBJECT = 2
PEEKED_BEGIN_ARRAY = 3
PEEKED_END_ARRAY = 4
PEEKED_TRUE = 5
PEEKED_FALSE = 6
PEEKED_NULL = 7
PEEKED_SINGLE_QUOTED = 8
PEEKED_DOUBLE_QUOTED = 9
PEEKED_UNQUOTED = 10
PEEKED_BUFFERED = 11        # a value already read into self._peeked_string
PEEKED_SINGLE_QUOTED_NAME = 12
PEEKED_DOUBLE_QUOTED_NAME = 13
PEEKED_UNQUOTED_NAME = 14
PEEKED_BUFFERED_NAME = 15   # a name already read into self._peeked_string
PEEKED_NUMBER = 16          # its text is in self._peeked_string
PEEKED_EOF = 17

NAME_KINDS = (PEEKED_SINGLE_QUOTED_NAME, PEEKED_DOUBLE_QUOTED_NAME, PEEKED_UNQUOTED_NAME, PEEKED_BUFFERED_NAME)
STRING_KINDS = (PEEKED_SINGLE_QUOTED, PEEKED_DOUBLE_QUOTED, PEEKED_UNQUOTED, PEEKED_BUFFERED)

TOKENS = {
    PEEKED_BEGIN_OBJECT: Token.BEGIN_OBJECT, PEEKED_END_OBJECT: Token.END_OBJECT,
    PEEKED_BEGIN_ARRAY: Token.BEGIN_ARRAY, PEEKED_END_ARRAY: Token.END_ARRAY,
    PEEKED_TRUE: Token.BOOLEAN, PEEKED_FALSE: Token.BOOLEAN, PEEKED_NULL: Token.NULL,
    PEEKED_SINGLE_QUOTED: Token.STRING, PEEKED_DOUBLE_QUOTED: Token.STRING,
    PEEKED_UNQUOTED: Token.STRING, PEEKED_BUFFERED: Token.STRING,
    PEEKED_SINGLE_QUOTED_NAME: Token.NAME, PEEKED_DOUBLE_QUOTED_NAME: Token.NAME,
    PEEKED_UNQUOTED_NAME: Token.NAME, PEEKED_BUFFERED_NAME: Token.NAME,
    PEEKED_NUMBER: Token.NUMBER, PEEKED_EOF: Token.END_DOCUMENT,
}

WHITESPACE = " \t\n\r"
# Characters that end an unquoted literal (a number, true/false/null, or a lenient string).
NOT_LITERAL = set("{}[]:,'\" \t\f\r\n/\\;#=")
NUMBER = re.compile(r"-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?")
STOP = {'"': re.compile(r'["\\]'), "'": re.compile(r"['\\]")}
ESCAPES = {'"': '"', "'": "'", "\\": "\\", "/": "/", "b": "\b", "f": "\f", "n": "\n", "r": "\r", "t": "\t"}
HEX = set("0123456789abcdefABCDEF")


class JsonStringReader(JsonReader):
    def __init__(self, text):
        super().__init__()
        if not isinstance(text, str):
            raise TypeError(f"JsonStringReader reads str, not {type(text).__name__}")
        self._buf = text
        self._pos = 0
        self._peeked = PEEKED_NONE
        self._peeked_string = None
        self._push_scope(scope.EMPTY_DOCUMENT)

    # ------------------------------------------------------------------ structure
    def begin_array(self):
        p = self._peeked or self._do_peek()
        if p != PEEKED_BEGIN_ARRAY:
            raise self._unexpected("BEGIN_ARRAY")
        self._push_scope(scope.EMPTY_ARRAY)
        self._path_indices[self._stack_size - 1] = 0
        self._peeked = PEEKED_NONE

    def end_array(self):
        p = self._peeked or self._do_peek()
        if p != PEEKED_END_ARRAY:
            raise self._unexpected("END_ARRAY")
        self._close_scope()
        self._peeked = PEEKED_NONE

    def begin_object(self):
        p = self._peeked or self._do_peek()
        if p != PEEKED_BEGIN_OBJECT:
            raise self._unexpected("BEGIN_OBJECT")
        self._push_scope(scope.EMPTY_OBJECT)
        self._peeked = PEEKED_NONE

    def end_object(self):
        p = self._peeked or self._do_peek()
        if p != PEEKED_END_OBJECT:
            raise self._unexpected("END_OBJECT")
        self._close_scope()
        self._peeked = PEEKED_NONE

    def _close_scope(self):
        """Leave the current array or object. The array or object was one
        element of its parent, so the parent moves on to its next element."""
        self._path_indices[self._stack_size - 1] += 1
        self._stack_size -= 1
        self._path_names[self._stack_size] = None  # don't leak a closed object's last name

    def has_next(self):
        p = self._peeked or self._do_peek()
        return p not in (PEEKED_END_OBJECT, PEEKED_END_ARRAY, PEEKED_EOF)

    def peek(self):
        p = self._peeked or self._do_peek()
        return TOKENS[p]

    # ------------------------------------------------------------------ names
    def next_name(self):
        p = self._peeked or self._do_peek()
        if p not in NAME_KINDS:
            raise self._unexpected("a name")
        name = self._read_name(p)
        self._peeked = PEEKED_NONE
        self._path_names[self._stack_size - 1] = name
        return name

    def select_name(self, options):
        p = self._peeked or self._do_peek()
        if p not in NAME_KINDS:
            return -1
        name = self._read_name(p)
        index = options.index_of(name)
        if index == -1:
            # Keep the name so that next_name() or skip_name() can still consume it.
            self._peeked = PEEKED_BUFFERED_NAME
            self._peeked_string = name
        else:
            self._peeked = PEEKED_NONE
            self._path_names[self._stack_size - 1] = name
        return index

    def skip_name(self):
        if self.fail_on_unknown:
            raise JsonDataError(f"Cannot skip unexpected {self.peek()} at {self.path}")
        p = self._peeked or self._do_peek()
        if p not in NAME_KINDS:
            raise self._unexpected("a name")
        self._read_name(p)
        self._peeked = PEEKED_NONE
        self._path_names[self._stack_size - 1] = "null"

    def promote_name_to_value(self):
        if self.peek() is Token.NAME:
            self._peeked_string = self.next_name()
            self._peeked = PEEKED_BUFFERED

    def _read_name(self, p):
        if p == PEEKED_DOUBLE_QUOTED_NAME:
            return self._next_quoted('"')
        if p == PEEKED_SINGLE_QUOTED_NAME:
            return self._next_quoted("'")
        if p == PEEKED_UNQUOTED_NAME:
            return self._next_unquoted()
        name, self._peeked_string = self._peeked_string, None  # PEEKED_BUFFERED_NAME
        return name

    # ------------------------------------------------------------------ values
    def _take_text(self, p):
        """Read the text of a string or number token (it is not consumed yet)."""
        if p == PEEKED_DOUBLE_QUOTED:
            text = self._next_quoted('"')
        elif p == PEEKED_SINGLE_QUOTED:
            text = self._next_quoted("'")
        elif p == PEEKED_UNQUOTED:
            text = self._next_unquoted()
        else:  # PEEKED_BUFFERED or PEEKED_NUMBER
            text = self._peeked_string
        # Buffer it, so a failed conversion leaves the value to be read another way.
        self._peeked = PEEKED_BUFFERED if p != PEEKED_NUMBER else PEEKED_NUMBER
        self._peeked_string = text
        return text

    def _consumed(self):
        self._peeked = PEEKED_NONE
        self._peeked_string = None
        self._path_indices[self._stack_size - 1] += 1

    def next_string(self):
        p = self._peeked or self._do_peek()
        if p not in STRING_KINDS and p != PEEKED_NUMBER:
            raise self._unexpected("a string")
        text = self._take_text(p)
        self._consumed()
        return text

    def select_string(self, options):
        p = self._peeked or self._do_peek()
        if p not in STRING_KINDS:
            return -1
        index = options.index_of(self._take_text(p))
        if index != -1:
            self._consumed()
        return index

    def next_bool(self):
        p = self._peeked or self._do_peek()
        if p not in (PEEKED_TRUE, PEEKED_FALSE):
            raise self._unexpected("a boolean")
        self._consumed()
        return p == PEEKED_TRUE

    def next_null(self):
        p = self._peeked or self._do_peek()
        if p != PEEKED_NULL:
            raise self._unexpected("null")
        self._consumed()
        return None

    def next_float(self):
        p = self._peeked or self._do_peek()
        if p not in STRING_KINDS and p != PEEKED_NUMBER:
            raise self._unexpected("a float")
        value = self._check_finite(parse_float(self._take_text(p), self))
        self._consumed()
        return value

    def next_int(self):
        p = self._peeked or self._do_peek()
        if p not in STRING_KINDS and p != PEEKED_NUMBER:
            raise self._unexpected("an int")
        value = parse_int(self._take_text(p), self)
        self._consumed()
        return value

    def skip_value(self):
        if self.fail_on_unknown:
            raise JsonDataError(f"Cannot skip unexpected {self.peek()} at {self.path}")
        depth = 0
        while True:
            p = self._peeked or self._do_peek()
            if p == PEEKED_BEGIN_ARRAY:
                self._push_scope(scope.EMPTY_ARRAY)
                depth += 1
            elif p == PEEKED_BEGIN_OBJECT:
                self._push_scope(scope.EMPTY_OBJECT)
                depth += 1
            elif p in (PEEKED_END_ARRAY, PEEKED_END_OBJECT):
                if depth == 0:
                    raise self._unexpected("a value")
                self._stack_size -= 1
                depth -= 1
            elif p == PEEKED_EOF:
                raise self._syntax_error("End of input")
            elif p in (PEEKED_DOUBLE_QUOTED, PEEKED_DOUBLE_QUOTED_NAME):
                self._next_quoted('"')
            elif p in (PEEKED_SINGLE_QUOTED, PEEKED_SINGLE_QUOTED_NAME):
                self._next_quoted("'")
            elif p in (PEEKED_UNQUOTED, PEEKED_UNQUOTED_NAME):
                self._next_unquoted()
            # true, false, null, numbers and buffered text need nothing more
            self._peeked = PEEKED_NONE
            self._peeked_string = None
            if depth == 0:
                break
        self._path_indices[self._stack_size - 1] += 1
        self._path_names[self._stack_size - 1] = "null"

    def close(self):
        self._peeked = PEEKED_NONE
        self._peeked_string = None
        self._scopes[0] = scope.CLOSED
        self._stack_size = 1

    # ------------------------------------------------------------------ the tokenizer
    def _do_peek(self):
        top = self._scopes[self._stack_size - 1]
        i = self._stack_size - 1
        if top == scope.EMPTY_ARRAY:
            self._scopes[i] = scope.NONEMPTY_ARRAY
        elif top == scope.NONEMPTY_ARRAY:
            c = self._next_non_whitespace()
            if c == "]":
                return self._set(PEEKED_END_ARRAY)
            if c != ",":
                raise self._syntax_error("Unterminated array")
        elif top in (scope.EMPTY_OBJECT, scope.NONEMPTY_OBJECT):
            self._scopes[i] = scope.DANGLING_NAME
            if top == scope.NONEMPTY_OBJECT:
                c = self._next_non_whitespace()
                if c == "}":
                    return self._set(PEEKED_END_OBJECT)
                if c != ",":
                    raise self._syntax_error("Unterminated object")
            c = self._next_non_whitespace()
            if c == '"':
                return self._set(PEEKED_DOUBLE_QUOTED_NAME)
            if c == "'":
                self._check_lenient()
                return self._set(PEEKED_SINGLE_QUOTED_NAME)
            if c == "}":
                if top != scope.NONEMPTY_OBJECT:
                    return self._set(PEEKED_END_OBJECT)
                raise self._syntax_error("Expected name")
            if c in NOT_LITERAL:
                raise self._syntax_error("Expected name")
            self._check_lenient()
            self._pos -= 1
            return self._set(PEEKED_UNQUOTED_NAME)
        elif top == scope.DANGLING_NAME:
            self._scopes[i] = scope.NONEMPTY_OBJECT
            c = self._next_non_whitespace()
            if c == "=":
                self._check_lenient()
                if self._buf.startswith(">", self._pos):
                    self._pos += 1
            elif c != ":":
                raise self._syntax_error("Expected ':'")
        elif top == scope.EMPTY_DOCUMENT:
            self._scopes[i] = scope.NONEMPTY_DOCUMENT
        elif top == scope.NONEMPTY_DOCUMENT:
            c = self._next_non_whitespace(throw_on_eof=False)
            if c is None:
                return self._set(PEEKED_EOF)
            self._check_lenient()
            self._pos -= 1
        elif top == scope.CLOSED:
            raise JsonStateError("JsonReader is closed")

        c = self._next_non_whitespace()
        if c == "]":
            if top == scope.EMPTY_ARRAY:
                return self._set(PEEKED_END_ARRAY)
            raise self._syntax_error("Expected value")
        if c == "{":
            return self._set(PEEKED_BEGIN_OBJECT)
        if c == "[":
            return self._set(PEEKED_BEGIN_ARRAY)
        if c == '"':
            return self._set(PEEKED_DOUBLE_QUOTED)
        if c == "'":
            self._check_lenient()
            return self._set(PEEKED_SINGLE_QUOTED)
        self._pos -= 1
        p = self._peek_keyword() or self._peek_number()
        if p:
            return p
        if c in NOT_LITERAL:
            raise self._syntax_error("Expected value")
        self._check_lenient()
        return self._set(PEEKED_UNQUOTED)

    def _set(self, p):
        self._peeked = p
        return p

    def _peek_keyword(self):
        for word, p in (("true", PEEKED_TRUE), ("false", PEEKED_FALSE), ("null", PEEKED_NULL)):
            end = self._pos + len(word)
            if self._buf.startswith(word, self._pos) and (end == len(self._buf) or self._buf[end] in NOT_LITERAL):
                self._pos = end
                return self._set(p)
        return PEEKED_NONE

    def _peek_number(self):
        m = NUMBER.match(self._buf, self._pos)
        if not m:
            return PEEKED_NONE
        end = m.end()
        if end < len(self._buf) and self._buf[end] not in NOT_LITERAL:
            return PEEKED_NONE  # e.g. 01 or 12abc: not a number (a lenient unquoted string)
        self._peeked_string = m.group()
        self._pos = end
        return self._set(PEEKED_NUMBER)

    def _next_non_whitespace(self, throw_on_eof=True):
        buf, n = self._buf, len(self._buf)
        while self._pos < n:
            c = buf[self._pos]
            self._pos += 1
            if c in WHITESPACE:
                continue
            if c == "/" and self._pos < n and buf[self._pos] in "/*":
                self._check_lenient()
                if buf[self._pos] == "*":
                    end = buf.find("*/", self._pos + 1)
                    if end < 0:
                        raise self._syntax_error("Unterminated comment")
                    self._pos = end + 2
                else:
                    self._skip_to_end_of_line()
                continue
            if c == "#":
                self._check_lenient()
                self._skip_to_end_of_line()
                continue
            return c
        if throw_on_eof:
            raise self._syntax_error("End of input")
        return None

    def _skip_to_end_of_line(self):
        end = self._buf.find("\n", self._pos)
        self._pos = len(self._buf) if end < 0 else end + 1

    def _check_lenient(self):
        if not self.lenient:
            raise self._syntax_error("Use lenient mode to accept malformed JSON")

    def _next_unquoted(self):
        start = self._pos
        buf, n = self._buf, len(self._buf)
        while self._pos < n and buf[self._pos] not in NOT_LITERAL:
            self._pos += 1
        return buf[start:self._pos]

    def _next_quoted(self, quote):
        """Read a string whose opening quote has been consumed, up to and
        including the closing quote, decoding escapes."""
        buf, n = self._buf, len(self._buf)
        stop = STOP[quote]
        parts = []
        i = self._pos
        while True:
            m = stop.search(buf, i)
            if m is None:
                self._pos = n
                raise self._syntax_error("Unterminated string")
            k = m.start()
            parts.append(buf[i:k])
            if buf[k] == quote:
                self._pos = k + 1
                return "".join(parts)
            # a backslash escape
            if k + 1 >= n:
                self._pos = n
                raise self._syntax_error("Unterminated escape sequence")
            e = buf[k + 1]
            i = k + 2
            if e == "u":
                code = self._hex4(i)
                i += 4
                if 0xD800 <= code <= 0xDBFF and buf.startswith("\\u", i):
                    low = self._hex4(i + 2)
                    if 0xDC00 <= low <= 0xDFFF:
                        code = 0x10000 + ((code - 0xD800) << 10) + (low - 0xDC00)
                        i += 6
                parts.append(chr(code))
            elif e in ESCAPES:
                parts.append(ESCAPES[e])
            else:
                self._pos = k
                raise self._syntax_error(f"Invalid escape sequence: \\{e}")

    def _hex4(self, i):
        digits = self._buf[i:i + 4]
        if len(digits) < 4 or not set(digits) <= HEX:
            self._pos = i
            raise self._syntax_error(f"Malformed \\u escape: \\u{digits}")
        return int(digits, 16)

    def __repr__(self):
        return f"JsonStringReader(at {self.path})"
