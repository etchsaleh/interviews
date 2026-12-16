"""The data model the example tests use: an online shop's orders feed."""
import enum
import typing
from dataclasses import dataclass, field
from decimal import Decimal

from streamjson import json_field


class Status(enum.Enum):
    PENDING = "pending"
    PAID = "paid"
    REFUNDED = "refunded"


@dataclass
class Customer:
    name: str
    email: str


@dataclass
class LineItem:
    sku: str
    qty: int
    unit_price: Decimal

    @property
    def total(self):
        return self.qty * self.unit_price


@dataclass
class Order:
    order_id: str = json_field(name="id")
    status: Status = Status.PENDING
    customer: typing.Optional[Customer] = None
    items: list[LineItem] = field(default_factory=list)
    coupon: typing.Optional[str] = None
    tags: list[str] = field(default_factory=list)
    metadata: dict[str, str] = field(default_factory=dict)

    @property
    def total(self):
        return sum((item.total for item in self.items), Decimal("0"))


@dataclass
class Feed:
    orders: list[Order]
    next_cursor: typing.Optional[str] = None
