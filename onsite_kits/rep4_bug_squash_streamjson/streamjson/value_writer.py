"""``JsonValueWriter``: the writer API, building Python dicts and lists."""
from . import scope
from .exceptions import JsonDataError, JsonStateError
from .writer import JsonWriter

_NOTHING = object()


class JsonValueWriter(JsonWriter):
    def __init__(self):
        self._containers = [None] * 32   # the open dict or list at each level
        self._root = _NOTHING
        super().__init__()

    def _push_scope(self, new_top):
        super()._push_scope(new_top)
        if len(self._containers) < len(self._scopes):
            self._containers.extend([None] * (len(self._scopes) - len(self._containers)))

    def root(self):
        """The value written. Only once the document is complete."""
        if self._stack_size > 1 or self._root is _NOTHING:
            raise JsonStateError("Incomplete document")
        return self._root

    # ------------------------------------------------------------------ structure
    def begin_array(self):
        container = []
        self._add(container)
        self._push_scope(scope.EMPTY_ARRAY)
        self._containers[self._stack_size - 1] = container
        self._path_indices[self._stack_size - 1] = 0
        return self

    def end_array(self):
        return self._close(scope.EMPTY_ARRAY, scope.NONEMPTY_ARRAY)

    def begin_object(self):
        container = {}
        self._add(container)
        self._push_scope(scope.EMPTY_OBJECT)
        self._containers[self._stack_size - 1] = container
        return self

    def end_object(self):
        self._promote_value_to_name = False
        return self._close(scope.EMPTY_OBJECT, scope.NONEMPTY_OBJECT)

    def _close(self, empty, nonempty):
        context = self._peek_scope()
        if context not in (empty, nonempty):
            raise JsonStateError("Nesting problem.")
        if self._deferred_name is not None:
            raise JsonStateError(f"Dangling name: {self._deferred_name}")
        self._containers[self._stack_size - 1] = None
        self._stack_size -= 1
        self._path_names[self._stack_size] = None
        self._path_indices[self._stack_size - 1] += 1
        return self

    # ------------------------------------------------------------------ values
    def null_value(self):
        if self._deferred_name is not None and not self.serialize_nulls:
            self._deferred_name = None  # leave the property out
            return self
        self._add(None)
        self._path_indices[self._stack_size - 1] += 1
        return self

    def _write_bool(self, value):
        self._add(value)
        self._path_indices[self._stack_size - 1] += 1
        return self

    def _write_number(self, value):
        self._add(value)
        self._path_indices[self._stack_size - 1] += 1
        return self

    def _write_string(self, value):
        self._add(value)
        self._path_indices[self._stack_size - 1] += 1
        return self

    def _add(self, value):
        """Put ``value`` where the next value goes."""
        context = self._peek_scope()
        i = self._stack_size - 1
        if context == scope.EMPTY_DOCUMENT:
            self._replace_top(scope.NONEMPTY_DOCUMENT)
            self._root = value
        elif context == scope.NONEMPTY_DOCUMENT:
            raise JsonStateError("JSON must have only one top-level value.")
        elif context in scope.ARRAY_SCOPES:
            self._containers[i].append(value)
            self._replace_top(scope.NONEMPTY_ARRAY)
        elif context in (scope.EMPTY_OBJECT, scope.NONEMPTY_OBJECT):
            if self._deferred_name is None:
                raise JsonStateError(f"Expected a name before the value at {self.path}")
            name, self._deferred_name = self._deferred_name, None
            container = self._containers[i]
            if name in container:
                raise JsonDataError(f"Map key '{name}' has multiple values at path {self.path}")
            container[name] = value
            self._replace_top(scope.NONEMPTY_OBJECT)
        else:
            raise JsonStateError("Nesting problem.")

    def close(self):
        if self._stack_size > 1 or self._root is _NOTHING:
            raise JsonStateError("Incomplete document")
        self._stack_size = 0
