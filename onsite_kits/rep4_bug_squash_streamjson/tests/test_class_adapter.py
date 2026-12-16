"""Dataclass binding: ClassJsonAdapter."""
import dataclasses
import enum
import itertools
import typing
from dataclasses import dataclass, field
from decimal import Decimal

import pytest

from streamjson import Binder, JsonDataError, JsonReader, JsonWriter, json_field


class Status(enum.Enum):
    PENDING = "pending"
    PAID = "paid"


@dataclass
class Address:
    city: str
    postcode: typing.Optional[str] = None


@dataclass
class Customer:
    name: str
    email: str = json_field(name="email_address")
    address: typing.Optional[Address] = None
    vip: bool = False


@dataclass
class Cart:
    id: str
    skus: list[str] = field(default_factory=list)
    quantities: dict[str, int] = field(default_factory=dict)
    note: str = ""


@dataclass
class Node:
    name: str
    children: list["Node"] = field(default_factory=list)


@pytest.fixture
def binder():
    return Binder()


def test_reads_a_dataclass(binder):
    customer = binder.adapter(Customer).loads(
        '{"name":"Ada","email_address":"ada@example.com","address":{"city":"London"},"vip":true}')
    assert customer == Customer("Ada", "ada@example.com", Address("London"), True)


def test_writes_a_dataclass(binder):
    customer = Customer("Ada", "ada@example.com", Address("London", "N1"))
    assert binder.adapter(Customer).dumps(customer) == (
        '{"name":"Ada","email_address":"ada@example.com","address":{"city":"London","postcode":"N1"},"vip":false}')


def test_property_order_does_not_matter(binder):
    customer = binder.adapter(Customer).loads('{"vip":true,"email_address":"e","name":"n"}')
    assert customer == Customer("n", "e", None, True)


def test_unknown_names_are_skipped(binder):
    customer = binder.adapter(Customer).loads(
        '{"name":"n","extra":{"deep":[1,{"x":2}]},"email_address":"e","more":null}')
    assert customer == Customer("n", "e")


def test_fail_on_unknown(binder):
    with pytest.raises(JsonDataError) as err:
        binder.adapter(Customer).fail_on_unknown().loads('{"name":"n","extra":1,"email_address":"e"}')
    assert str(err.value) == "Cannot skip unexpected NAME at $.name"


def test_missing_required_value(binder):
    with pytest.raises(JsonDataError) as err:
        binder.adapter(list[Customer]).loads('[{"name":"a","email_address":"e"},{"name":"b"}]')
    assert str(err.value) == "Required value 'email' (JSON name 'email_address') missing at $[1]"


def test_null_for_a_non_optional_field(binder):
    with pytest.raises(JsonDataError) as err:
        binder.adapter(Customer).loads('{"name":null,"email_address":"e"}')
    assert str(err.value) == "Non-null value 'name' was null at $.name"


def test_null_for_an_optional_field(binder):
    assert binder.adapter(Customer).loads('{"name":"n","email_address":"e","address":null}').address is None


def test_optional_field_without_a_default_is_none_when_absent(binder):
    @dataclass
    class Line:
        sku: str
        discount: typing.Optional[Decimal]

    assert binder.adapter(Line).loads('{"sku":"A"}') == Line("A", None)


def test_none_default_is_used(binder):
    @dataclass
    class Line:
        sku: typing.Optional[str] = None

    assert binder.adapter(Line).loads("{}") == Line(None)


def test_duplicate_property(binder):
    with pytest.raises(JsonDataError) as err:
        binder.adapter(Address).loads('{"city":"a","city":"b"}')
    assert str(err.value) == "Multiple values for 'city' at $.city"


def test_type_errors_carry_the_path(binder):
    with pytest.raises(JsonDataError) as err:
        binder.adapter(Cart).loads('{"id":"c1","quantities":{"A":1,"B":"many"}}')
    assert str(err.value) == "Expected an int but was many at path $.quantities.B"


def test_none_fields_are_left_out_when_writing(binder):
    assert binder.adapter(Customer).dumps(Customer("n", "e")) == '{"name":"n","email_address":"e","vip":false}'


def test_serialize_nulls_writes_none_fields(binder):
    assert binder.adapter(Customer).serialize_nulls().dumps(Customer("n", "e")) == (
        '{"name":"n","email_address":"e","address":null,"vip":false}')


def test_to_json_value(binder):
    value = binder.adapter(Customer).to_json_value(Customer("n", "e", Address("c")))
    assert value == {"name": "n", "email_address": "e", "address": {"city": "c"}, "vip": False}


def test_from_json_value(binder):
    value = {"name": "n", "email_address": "e", "address": {"city": "c", "postcode": None}}
    assert binder.adapter(Customer).from_json_value(value) == Customer("n", "e", Address("c"))


def test_writing_the_wrong_type(binder):
    with pytest.raises(JsonDataError, match="Expected a Address but was"):
        binder.adapter(list[Address]).dumps(["London"])


def test_defaults_from_default_factory(binder):
    cart = binder.adapter(Cart).loads('{"id":"c1"}')
    assert cart == Cart("c1", [], {}, "")


def test_each_object_gets_its_own_default_list(binder):
    adapter = binder.adapter(Cart)
    first = adapter.loads('{"id":"c1"}')
    second = adapter.loads('{"id":"c2"}')
    first.skus.append("A")
    assert second.skus == []
    assert first.skus is not second.skus


def test_default_factory_is_called_for_each_object(binder):
    counter = itertools.count(1)

    @dataclass
    class Ticket:
        number: int = field(default_factory=lambda: next(counter))

    tickets = binder.adapter(list[Ticket]).loads("[{},{},{\"number\":10},{}]")
    assert [t.number for t in tickets] == [1, 2, 10, 3]


def test_defaults_inside_a_list(binder):
    carts = binder.adapter(list[Cart]).loads('[{"id":"a"},{"id":"b"}]')
    carts[0].quantities["A"] = 1
    assert carts[1].quantities == {}


def test_json_value_given_overrides_the_default(binder):
    cart = binder.adapter(Cart).loads('{"id":"c1","skus":["A","B"],"note":"gift"}')
    assert cart.skus == ["A", "B"] and cart.note == "gift"


def test_ignored_fields(binder):
    @dataclass
    class Account:
        id: str
        secret: str = json_field(ignore=True, default="hidden")

    adapter = binder.adapter(Account)
    assert adapter.loads('{"id":"a","secret":"leak"}') == Account("a", "hidden")
    assert adapter.dumps(Account("a", "s3cret")) == '{"id":"a"}'


def test_ignored_field_needs_a_default(binder):
    @dataclass
    class Account:
        id: str
        secret: str = json_field(ignore=True)

    with pytest.raises(TypeError, match="needs a default"):
        binder.adapter(Account)


def test_init_false_fields_are_not_bound(binder):
    @dataclass
    class Total:
        amount: int
        doubled: int = field(init=False)

        def __post_init__(self):
            self.doubled = self.amount * 2

    total = binder.adapter(Total).loads('{"amount":2,"doubled":99}')
    assert total.doubled == 4
    assert binder.adapter(Total).dumps(total) == '{"amount":2}'


def test_two_fields_with_one_json_name(binder):
    @dataclass
    class Clash:
        a: str = json_field(name="x")
        b: str = json_field(name="x")

    with pytest.raises(TypeError, match="more than one field named"):
        binder.adapter(Clash)


def test_recursive_dataclass(binder):
    tree = binder.adapter(Node).loads('{"name":"root","children":[{"name":"a"},{"name":"b","children":[{"name":"c"}]}]}')
    assert tree == Node("root", [Node("a"), Node("b", [Node("c")])])
    assert binder.adapter(Node).dumps(Node("r", [Node("x")])) == '{"name":"r","children":[{"name":"x","children":[]}]}'


def test_enum_fields(binder):
    @dataclass
    class Payment:
        status: Status

    assert binder.adapter(Payment).loads('{"status":"paid"}') == Payment(Status.PAID)
    with pytest.raises(JsonDataError) as err:
        binder.adapter(Payment).loads('{"status":"lost"}')
    assert str(err.value) == "Expected one of ['pending', 'paid'] but was 'lost' at path $.status"


def test_streams_from_a_reader(binder):
    reader = JsonReader.of('{"page":1,"data":[{"city":"a"},{"city":"b"}]}')
    reader.begin_object()
    reader.next_name()
    reader.next_int()
    reader.next_name()
    assert binder.adapter(list[Address]).from_json(reader) == [Address("a"), Address("b")]
    reader.end_object()


def test_streams_to_a_writer(binder):
    writer = JsonWriter.to_string()
    writer.begin_object()
    writer.name("data")
    binder.adapter(list[Address]).to_json(writer, [Address("a", None), Address("b", "B1")])
    writer.name("page").value(1)
    writer.end_object()
    assert writer.getvalue() == '{"data":[{"city":"a"},{"city":"b","postcode":"B1"}],"page":1}'


def test_works_with_frozen_and_slotted_dataclasses(binder):
    @dataclass(frozen=True, slots=True)
    class Point:
        x: int
        y: int = 0

    assert binder.adapter(list[Point]).loads('[{"x":1},{"x":2,"y":3}]') == [Point(1), Point(2, 3)]
    assert dataclasses.is_dataclass(Point)
