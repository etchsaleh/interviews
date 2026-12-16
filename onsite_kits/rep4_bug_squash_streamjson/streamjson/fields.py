"""``json_field``: dataclass fields with JSON options."""
import dataclasses


def json_field(*, name=None, ignore=False, **kwargs):
    """A ``dataclasses.field`` with JSON options.

    ``name``
        the property name in JSON, when it differs from the attribute
        (``order_id: str = json_field(name="id")``);
    ``ignore``
        never read or written; the field must have a default.

    Other keyword arguments (``default``, ``default_factory``, ``repr``...) go
    to ``dataclasses.field``.
    """
    metadata = dict(kwargs.pop("metadata", None) or {})
    metadata["json_name"] = name
    metadata["json_ignore"] = ignore
    return dataclasses.field(metadata=metadata, **kwargs)
