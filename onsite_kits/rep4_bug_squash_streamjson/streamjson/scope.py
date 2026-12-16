"""Nesting scopes shared by readers and writers, and the JSONPath they describe.

Every reader and writer keeps three parallel stacks, one entry per open level
(the document itself is level 0):

``scopes``
    what kind of level it is and where we are in it (the constants below);
``path_names``
    in an object, the name of the current property (``None`` before the first);
``path_indices``
    in an array, the index of the current element.

``json_path()`` turns them into a path such as ``$.orders[2].items[0].sku``,
used in error messages so a problem can be found in a large document.
"""

EMPTY_ARRAY = 1        # an array with no elements yet
NONEMPTY_ARRAY = 2     # an array with at least one element
EMPTY_OBJECT = 3       # an object with no properties yet
DANGLING_NAME = 4      # an object whose last name has been read but not its value
NONEMPTY_OBJECT = 5    # an object with at least one property
EMPTY_DOCUMENT = 6     # nothing read or written yet
NONEMPTY_DOCUMENT = 7  # the top-level value has been read or written
CLOSED = 8             # the reader or writer has been closed

ARRAY_SCOPES = (EMPTY_ARRAY, NONEMPTY_ARRAY)
OBJECT_SCOPES = (EMPTY_OBJECT, DANGLING_NAME, NONEMPTY_OBJECT)

MAX_DEPTH = 256  # open arrays and objects, counting the document itself


def json_path(stack_size, scopes, path_names, path_indices):
    """The JSONPath of the current position, e.g. ``$.a[5].c``.

    In an array the index is the element being read (or about to be read); in
    an object, the name of the current property. ``$.`` means "inside an
    object, before its first name".
    """
    parts = ["$"]
    for i in range(stack_size):
        scope = scopes[i]
        if scope in ARRAY_SCOPES:
            parts.append(f"[{path_indices[i]}]")
        elif scope in OBJECT_SCOPES:
            parts.append(".")
            if path_names[i] is not None:
                parts.append(path_names[i])
    return "".join(parts)
