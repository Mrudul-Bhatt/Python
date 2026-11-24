"""
Chapter 22 exercises — Dynamic Attributes and Properties (Fluent Python, Part V).

See ch22_dynamic_attributes_and_properties.md for the chapter lesson these
build on.
"""

import keyword
from collections import abc
from functools import cached_property


# ---------------------------------------------------------------------------
# Exercise 1 — FrozenJSON: JSON keys as attributes via __getattr__
# ---------------------------------------------------------------------------

class FrozenJSON:
    def __new__(cls, arg):
        if isinstance(arg, abc.Mapping):
            return super().__new__(cls)
        elif isinstance(arg, abc.MutableSequence):
            return [cls(item) for item in arg]
        else:
            return arg

    def __init__(self, mapping):
        self.__data = {}
        for key, value in mapping.items():
            if keyword.iskeyword(key):
                key += "_"
            self.__data[key] = value

    def __getattr__(self, name):
        if hasattr(self.__data, name):          # dict methods like .keys()
            return getattr(self.__data, name)
        if name not in self.__data:              # missing key -> AttributeError, so hasattr() works
            raise AttributeError(f"FrozenJSON has no attribute {name!r}")
        return FrozenJSON(self.__data[name])


def exercise_1():
    raw = {
        "Schedule": {
            "venue": "Hall A",
            "speakers": [
                {"name": "Ada", "class": "keynote"},
                {"name": "Grace", "class": "talk"},
            ],
        }
    }
    feed = FrozenJSON(raw)

    print("feed.Schedule.venue:", feed.Schedule.venue)
    print("feed.Schedule.speakers[0].name:", feed.Schedule.speakers[0].name)
    print("feed.Schedule.speakers[1].class_:", feed.Schedule.speakers[1].class_)
    print("type(feed.Schedule.speakers):", type(feed.Schedule.speakers).__name__)
    print("feed.Schedule.keys():", sorted(feed.Schedule.keys()))
    print('hasattr(feed, "missing"):', hasattr(feed, "missing"))


# ---------------------------------------------------------------------------
# Exercise 2 — __new__ vs. __init__: returning another type skips __init__
# ---------------------------------------------------------------------------

class Tracer:
    def __new__(cls, value, log):
        log.append(f"__new__ called with {value!r}")
        if value is None:
            return "not a Tracer"   # a different type -> Python skips __init__
        return super().__new__(cls)

    def __init__(self, value, log):
        log.append(f"__init__ called with {value!r}")
        self.value = value


def exercise_2():
    log = []
    t = Tracer(5, log)
    print("Tracer(5) ->", type(t).__name__, "| log:", log)

    log = []
    t = Tracer(None, log)
    print("Tracer(None) ->", repr(t), "| log:", log)


# ---------------------------------------------------------------------------
# Exercise 3 — property setters validate every assignment (two spellings)
# ---------------------------------------------------------------------------

class LineItem:
    def __init__(self, description, weight):
        self.description = description
        self.weight = weight   # goes through the setter

    @property
    def weight(self):
        return self.__weight

    @weight.setter
    def weight(self, value):
        if value <= 0:
            raise ValueError("weight must be > 0")
        self.__weight = value


class LineItemPlain:
    def __init__(self, description, weight):
        self.description = description
        self.weight = weight

    def get_weight(self):
        return self.__weight

    def set_weight(self, value):
        if value <= 0:
            raise ValueError("weight must be > 0")
        self.__weight = value

    weight = property(get_weight, set_weight)   # same result as the decorator form


def exercise_3():
    for cls in (LineItem, LineItemPlain):
        item = cls("apple", 3)
        print(f"{cls.__name__}: weight = {item.weight}")

        try:
            item.weight = -1
        except ValueError as e:
            print(f"  assigning -1 later raises: {e}")

        try:
            cls("pear", 0)
        except ValueError as e:
            print(f"  constructing with 0 raises: {e}")

        print(f"  type of class attribute 'weight': {type(vars(cls)['weight']).__name__}")


# ---------------------------------------------------------------------------
# Exercise 4 — a property factory removes duplicated validation
# ---------------------------------------------------------------------------

def quantity(storage_name):
    def getter(instance):
        return instance.__dict__[storage_name]

    def setter(instance, value):
        if value <= 0:
            raise ValueError(f"{storage_name} must be > 0")
        instance.__dict__[storage_name] = value

    return property(getter, setter)


class Order:
    weight = quantity("weight")
    price = quantity("price")

    def __init__(self, weight, price):
        self.weight = weight
        self.price = price


def exercise_4():
    order = Order(2, 10)
    print("order.weight, order.price:", order.weight, order.price)
    print("vars(order):", vars(order))

    for weight, price in [(2, -1), (0, 10)]:
        try:
            Order(weight, price)
        except ValueError as e:
            print(f"Order({weight}, {price}) raises: {e}")


# ---------------------------------------------------------------------------
# Exercise 5 — cached_property: compute once, reuse, invalidate with del
# ---------------------------------------------------------------------------

class Report:
    def __init__(self, numbers):
        self.numbers = numbers
        self.computations = 0

    @cached_property
    def total(self):
        self.computations += 1
        return sum(self.numbers)


def exercise_5():
    report = Report([1, 2, 3])
    print("first read: ", report.total)
    print("second read:", report.total)
    print("computations so far:", report.computations)
    print("'total' stored in vars(report):", "total" in vars(report))

    report.numbers.append(10)
    print("after appending 10, cached value is stale:", report.total)

    del report.total   # drop the cached value
    print("after del, recomputed:", report.total, "| computations:", report.computations)


# ---------------------------------------------------------------------------
# Exercise 6 — a property wins over the instance __dict__; cached_property doesn't
# ---------------------------------------------------------------------------

def exercise_6():
    item = LineItem("apple", 3)
    item.__dict__["weight"] = -5   # bypass the setter entirely
    print("item.weight:", item.weight, "  <- the property still wins")
    print("vars(item):", vars(item))

    print()

    report = Report([1, 2, 3])
    report.__dict__["total"] = 999
    print("report.total:", report.total, "  <- the instance __dict__ wins")
    print("computations:", report.computations, "  <- the method never ran")


# ---------------------------------------------------------------------------
# Exercise 7 — the built-in attribute toolkit, driven by string names
# ---------------------------------------------------------------------------

class Config:
    pass


def exercise_7():
    settings = {"model": "claude", "max_tokens": 1024, "stream": True}

    config = Config()
    for name, value in settings.items():
        setattr(config, name, value)

    print("vars(config):", vars(config))
    print('getattr(config, "model"):', getattr(config, "model"))
    print('getattr(config, "temperature", 0.7):', getattr(config, "temperature", 0.7))
    print('hasattr(config, "stream"):', hasattr(config, "stream"))

    delattr(config, "stream")
    print('hasattr(config, "stream") after delattr:', hasattr(config, "stream"))
    print("public names from dir():", [n for n in dir(config) if not n.startswith("_")])


# ---------------------------------------------------------------------------
# Exercise 8 — __getattribute__ (every lookup) vs. __getattr__ (failed lookups only)
# ---------------------------------------------------------------------------

class Spy:
    def __init__(self, log):
        self.log = log
        self.name = "spy"

    def __getattribute__(self, name):
        if name != "log":
            object.__getattribute__(self, "log").append(f"__getattribute__({name!r})")
        return object.__getattribute__(self, name)   # the real lookup; avoids recursion

    def __getattr__(self, name):
        self.log.append(f"__getattr__({name!r})")
        return f"<default for {name}>"


def exercise_8():
    log = []
    spy = Spy(log)

    existing = spy.name
    missing = spy.missing

    print("spy.name ->", existing)
    print("spy.missing ->", missing)
    print("log of what ran:")
    for entry in log:
        print(" ", entry)


def main():
    exercises = [
        exercise_1, exercise_2, exercise_3, exercise_4,
        exercise_5, exercise_6, exercise_7, exercise_8,
    ]
    for number, exercise in enumerate(exercises, start=1):
        print(f"--- Exercise {number} ---")
        exercise()
        print()


if __name__ == "__main__":
    main()
