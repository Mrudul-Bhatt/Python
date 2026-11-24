"""
Chapter 23 exercises — Attribute Descriptors (Fluent Python, Part V).

See ch23_attribute_descriptors.md for the chapter lesson these build on.
"""

import abc
from functools import cached_property


# ---------------------------------------------------------------------------
# Exercise 1 — a Quantity descriptor using __set_name__
# ---------------------------------------------------------------------------

class Quantity:
    def __set_name__(self, owner, name):
        self.storage_name = name

    def __set__(self, instance, value):
        if value <= 0:
            raise ValueError(f"{self.storage_name} must be > 0")
        instance.__dict__[self.storage_name] = value
    # no __get__: reads find the value in the instance __dict__ directly


class LineItem:
    weight = Quantity()
    price = Quantity()

    def __init__(self, description, weight, price):
        self.description = description
        self.weight = weight   # calls Quantity.__set__
        self.price = price

    def subtotal(self):
        return self.weight * self.price


def exercise_1():
    item = LineItem("apple", 2, 10)
    print("item.subtotal():", item.subtotal())
    print("vars(item):", vars(item))
    print("type(LineItem.weight):", type(LineItem.weight).__name__)
    print("LineItem.weight.storage_name:", LineItem.weight.storage_name)
    print("LineItem.price.storage_name: ", LineItem.price.storage_name)

    try:
        item.weight = 0
    except ValueError as e:
        print("item.weight = 0 raises:", e)

    try:
        LineItem("pear", 1, -3)
    except ValueError as e:
        print('LineItem("pear", 1, -3) raises:', e)


# ---------------------------------------------------------------------------
# Exercise 2 — data vs. non-data descriptors: who wins against the instance __dict__
# ---------------------------------------------------------------------------

class DataDescriptor:
    def __set_name__(self, owner, name):
        self.name = name

    def __get__(self, instance, owner):
        return "from DataDescriptor.__get__"

    def __set__(self, instance, value):
        instance.log.append(f"__set__ called for {self.name!r} with {value!r}")


class NonDataDescriptor:
    def __get__(self, instance, owner):
        return "from NonDataDescriptor.__get__"


class Demo:
    data = DataDescriptor()
    nondata = NonDataDescriptor()

    def __init__(self):
        self.log = []


def exercise_2():
    d = Demo()
    print("Before any instance entries:")
    print("  d.data:   ", d.data)
    print("  d.nondata:", d.nondata)

    d.__dict__["data"] = "instance value"
    d.__dict__["nondata"] = "instance value"
    print("After writing same-named entries into d.__dict__:")
    print("  d.data:   ", d.data, " <- data descriptor still wins")
    print("  d.nondata:", d.nondata, "          <- instance __dict__ wins")

    d.data = 42
    d.nondata = 42
    print("After assigning 42 to both:")
    print("  d.log:", d.log)
    print('  d.__dict__["data"]:   ', repr(d.__dict__["data"]), " <- untouched; __set__ ran instead")
    print('  d.__dict__["nondata"]:', repr(d.__dict__["nondata"]), "                <- stored directly")


# ---------------------------------------------------------------------------
# Exercise 3 — methods are non-data descriptors: how self gets bound
# ---------------------------------------------------------------------------

class Dog:
    def __init__(self, name):
        self.name = name

    def bark(self):
        return f"{self.name} says woof"

    def __repr__(self):
        return f"Dog({self.name!r})"


def exercise_3():
    rex = Dog("Rex")

    print("type(Dog.bark):", type(Dog.bark).__name__)
    print("type(rex.bark):", type(rex.bark).__name__)
    print("rex.bark.__self__ is rex:", rex.bark.__self__ is rex)
    print("rex.bark.__func__ is Dog.bark:", rex.bark.__func__ is Dog.bark)
    print("Dog.bark.__get__(rex, Dog)():", Dog.bark.__get__(rex, Dog)())
    print("Dog.bark(rex):", Dog.bark(rex))

    rex.bark = lambda: "Rex is quiet"   # an instance attribute hides the method
    print("rex.bark() after shadowing:", rex.bark())
    print('Dog("Fido").bark():', Dog("Fido").bark(), " <- other instances unaffected")

    rex.__repr__ = lambda: "custom repr"
    print("repr(rex) after setting rex.__repr__:", repr(rex), " <- special methods come from the class")


# ---------------------------------------------------------------------------
# Exercise 4 — read-only descriptors need __set__
# ---------------------------------------------------------------------------

class Constant:
    def __init__(self, value):
        self.value = value

    def __get__(self, instance, owner):
        if instance is None:
            return self          # accessed on the class itself: return the descriptor
        return self.value


class ReadOnlyConstant(Constant):
    def __set__(self, instance, value):
        raise AttributeError("read-only attribute")


class Settings:
    loose_version = Constant("1.0")
    strict_version = ReadOnlyConstant("1.0")


def exercise_4():
    s = Settings()

    s.loose_version = "hacked"   # no __set__: silently stored in the instance __dict__
    print("s.loose_version after assignment:", s.loose_version)
    print("vars(s):", vars(s))

    try:
        s.strict_version = "hacked"
    except AttributeError as e:
        print("s.strict_version = ... raises:", e)
    print("s.strict_version is still:", s.strict_version)

    print("type(Settings.strict_version):", type(Settings.strict_version).__name__)


# ---------------------------------------------------------------------------
# Exercise 5 — a reusable validation hierarchy (ABC + template method)
# ---------------------------------------------------------------------------

class Validated(abc.ABC):
    def __set_name__(self, owner, name):
        self.storage_name = name

    def __set__(self, instance, value):
        value = self.validate(self.storage_name, value)
        instance.__dict__[self.storage_name] = value

    @abc.abstractmethod
    def validate(self, name, value):
        """Return the validated value or raise ValueError."""


class Positive(Validated):
    def validate(self, name, value):
        if value <= 0:
            raise ValueError(f"{name} must be > 0")
        return value


class NonBlank(Validated):
    def validate(self, name, value):
        value = value.strip()
        if not value:
            raise ValueError(f"{name} cannot be blank")
        return value


class Product:
    description = NonBlank()
    weight = Positive()
    price = Positive()

    def __init__(self, description, weight, price):
        self.description = description
        self.weight = weight
        self.price = price


class Broken(Validated):
    pass   # forgot to implement validate()


def exercise_5():
    product = Product("  coffee beans  ", 1, 12)
    print("stored description:", repr(product.description), " <- validate() stripped it")

    for args in [("   ", 1, 12), ("tea", 1, 0)]:
        try:
            Product(*args)
        except ValueError as e:
            print(f"Product{args} raises:", e)

    try:
        Broken()
    except TypeError as e:
        print("Broken() raises:", e)


# ---------------------------------------------------------------------------
# Exercise 6 — classify the class attributes you've used all book
# ---------------------------------------------------------------------------

def descriptor_kind(obj):
    cls = type(obj)
    if hasattr(cls, "__set__") or hasattr(cls, "__delete__"):
        return "data descriptor"
    if hasattr(cls, "__get__"):
        return "non-data descriptor"
    return "not a descriptor"


class Sample:
    plain_value = 42
    weight = Quantity()

    @property
    def prop(self):
        return 1

    @cached_property
    def cached(self):
        return 2

    def method(self):
        return 3

    @classmethod
    def cmethod(cls):
        return 4

    @staticmethod
    def smethod():
        return 5


def exercise_6():
    names = ["plain_value", "weight", "prop", "cached", "method", "cmethod", "smethod"]
    for name in names:
        attr = vars(Sample)[name]   # the raw class attribute, before any __get__ runs
        print(f"{name:12} {type(attr).__name__:16} -> {descriptor_kind(attr)}")


def main():
    exercises = [exercise_1, exercise_2, exercise_3, exercise_4, exercise_5, exercise_6]
    for number, exercise in enumerate(exercises, start=1):
        print(f"--- Exercise {number} ---")
        exercise()
        print()


if __name__ == "__main__":
    main()
