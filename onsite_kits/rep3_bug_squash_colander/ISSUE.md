# Reported problems

Three reports from teams that use this copy of Colander. They came in
separately. Each one has a minimal reproduction that uses only the public API;
save a snippet as a file and run it with `python snippet.py` (with the venv
active).

## Report 1

**Printing a validation error crashes instead of showing the error**

Our `Team` schema has a whole-object validator built from `colander.All`.
One of its checks, `has_owner`, raises `Invalid` without a message (its
details are reported elsewhere). When that check and another one fail on the
same input, we can't report the error at all: `asdict()` (and `str(e)`)
raise.

```python
import colander


def has_owner(node, value):
    if "owner" not in value:
        # No message of its own: the details are reported elsewhere.
        raise colander.Invalid(node)


class Team(colander.MappingSchema):
    name = colander.SchemaNode(colander.String())
    owner = colander.SchemaNode(colander.String(), missing=colander.drop)


schema = Team(
    validator=colander.All(
        has_owner,
        colander.Function(lambda v: v["name"].islower(), "name must be lowercase"),
    )
)

try:
    schema.deserialize({"name": "Core"})
except colander.Invalid as e:
    print(e.asdict())
```

Expected: `{'': 'name must be lowercase'}`

Actual: `TypeError: sequence item 0: expected str instance, NoneType found`

With an owner present (so only the name check fails), `asdict()` works.

## Report 2

**Errors for list items are lost and land under the wrong key**

A post with two tags that are too long should report both tags, keyed by
their position in the list. We get one error, under a key that doesn't name
the field at all.

```python
import colander


class Tags(colander.SequenceSchema):
    tag = colander.SchemaNode(colander.String(), validator=colander.Length(max=5))


class Post(colander.MappingSchema):
    title = colander.SchemaNode(colander.String())
    tags = Tags()


try:
    Post().deserialize({"title": "Hello", "tags": ["ok", "toolong", "waytoolong"]})
except colander.Invalid as e:
    print(e.asdict())
```

Expected:
`{'tags.1': 'Longer than maximum length 5', 'tags.2': 'Longer than maximum length 5'}`

Actual: `{'1.tag': 'Longer than maximum length 5'}`

Errors for plain mapping fields (for example a missing `title`) are reported
correctly.

## Report 3

**An empty list serializes as `null`**

Our API client serializes posts before sending them. A post with no tags
comes out with `tags` set to `colander.null` instead of an empty list, so the
payload has no tags list and the server rejects it. A non-empty list is fine.

```python
import colander


class Tags(colander.SequenceSchema):
    tag = colander.SchemaNode(colander.String())


class Post(colander.MappingSchema):
    title = colander.SchemaNode(colander.String())
    tags = Tags()


print(Post().serialize({"title": "Hello", "tags": ["a"]}))
print(Post().serialize({"title": "Hello", "tags": []}))
```

Expected, second line: `{'title': 'Hello', 'tags': []}`

Actual, second line: `{'title': 'Hello', 'tags': <colander.null>}`
