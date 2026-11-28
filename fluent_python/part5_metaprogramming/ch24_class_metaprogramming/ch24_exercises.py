"""
Chapter 24 exercises — Class Metaprogramming (Fluent Python, Part V).

See ch24_class_metaprogramming.md for the chapter lesson these build on.
"""

import abc
import enum
from typing import get_type_hints


# ---------------------------------------------------------------------------
# Exercise 1 — classes are objects, and type is the class of classes
# ---------------------------------------------------------------------------

def bark(self):
    return f"{self.name} says Woof"


def exercise_1():
    class Dog:
        legs = 4

        def __init__(self, name):
            self.name = name

        def bark(self):
            return f"{self.name} says Woof"

    # The same class, built by calling type(name, bases, namespace) directly.
    def init(self, name):
        self.name = name

    DogToo = type("DogToo", (object,), {"legs": 4, "__init__": init, "bark": bark})

    print("Dog('Rex').bark():   ", Dog("Rex").bark())
    print("DogToo('Rex').bark():", DogToo("Rex").bark(), "| DogToo.legs:", DogToo.legs)
    print("type(Dog), type(DogToo):", type(Dog).__name__, type(DogToo).__name__)
    print("isinstance(Dog, type):", isinstance(Dog, type))

    # Classes are ordinary values: store them, pass them, call them later.
    registry = {"dog": Dog, "dog_too": DogToo}
    print("registry['dog_too']('Fido').bark():", registry["dog_too"]("Fido").bark())

    print("type(type):", type(type).__name__, "| type.__bases__:", type.__bases__,
          "| type(object):", type(object).__name__)

    # You've used metaclasses already without noticing:
    print("type(abc.ABC):", type(abc.ABC).__name__, "| type(enum.Enum):", type(enum.Enum).__name__)


# ---------------------------------------------------------------------------
# Exercise 2 — a class factory: build a namedtuple-like class at runtime
# ---------------------------------------------------------------------------

def record_factory(cls_name, field_names):
    slots = tuple(field_names.replace(",", " ").split())
    for name in slots:
        if not name.isidentifier():
            raise ValueError(f"{name!r} is not a valid field name")

    def __init__(self, *args, **kwargs):
        attrs = dict(zip(self.__slots__, args))
        attrs.update(kwargs)
        for name, value in attrs.items():
            setattr(self, name, value)

    def __iter__(self):
        for name in self.__slots__:
            yield getattr(self, name)

    def __repr__(self):
        values = ", ".join(f"{name}={value!r}" for name, value in zip(self.__slots__, self))
        return f"{type(self).__name__}({values})"

    cls_attrs = {"__slots__": slots, "__init__": __init__, "__iter__": __iter__, "__repr__": __repr__}
    return type(cls_name, (object,), cls_attrs)


def exercise_2():
    Dog = record_factory("Dog", "name weight owner")
    rex = Dog("Rex", 30, owner="Bob")
    print("rex:", rex)

    name, weight, _ = rex          # unpacking works because of __iter__
    print("unpacked:", name, weight)

    rex.weight = 32
    print("after rex.weight = 32:", rex)

    try:
        rex.age = 3
    except AttributeError as e:
        print("rex.age = 3 raises AttributeError (__slots__):", e)

    try:
        record_factory("Bad", "name 2fast")
    except ValueError as e:
        print("record_factory('Bad', 'name 2fast') raises ValueError:", e)


# ---------------------------------------------------------------------------
# Exercise 3 — what runs when: import time vs. class creation vs. runtime
#
# Every hook writes to order_log, so the printed log shows the real order.
# ---------------------------------------------------------------------------

order_log: list[str] = []


class LoggingMeta(type):
    @classmethod
    def __prepare__(mcls, name, bases, **kwargs):
        order_log.append(f"LoggingMeta.__prepare__  ({name}): create the namespace dict")
        return super().__prepare__(name, bases, **kwargs)

    def __new__(mcls, name, bases, namespace, **kwargs):
        order_log.append(f"LoggingMeta.__new__      ({name}): about to call type.__new__")
        cls = super().__new__(mcls, name, bases, namespace, **kwargs)
        order_log.append(f"LoggingMeta.__new__      ({name}): type.__new__ returned the class")
        return cls

    def __init__(cls, name, bases, namespace, **kwargs):
        order_log.append(f"LoggingMeta.__init__     ({name})")
        super().__init__(name, bases, namespace, **kwargs)


class LoggingDescriptor:
    def __set_name__(self, owner, name):
        order_log.append(f"descriptor.__set_name__  ({owner.__name__}.{name})")


class Base(metaclass=LoggingMeta):
    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        order_log.append(f"Base.__init_subclass__   ({cls.__name__})")


# Base's class statement ran when this module was imported -- save that log.
import_time_log = list(order_log)


def logging_decorator(cls):
    order_log.append(f"class decorator          ({cls.__name__})")
    return cls


def exercise_3():
    print("Logged at IMPORT time, when the module defined Base:")
    for entry in import_time_log:
        print("   ", entry)

    order_log.clear()

    @logging_decorator
    class Demo(Base):
        order_log.append("class body               (Demo): runs top to bottom")
        attr = LoggingDescriptor()

        def method(self):
            order_log.append("Demo.method              -- only when CALLED")

    order_log.append("--- class statement finished ---")
    Demo().method()

    print("Defining and then using Demo:")
    for number, entry in enumerate(order_log, start=1):
        print(f"   {number}. {entry}")


# ---------------------------------------------------------------------------
# Exercise 4 — __init_subclass__: Checked turns type hints into descriptors
# ---------------------------------------------------------------------------

class Field:
    def __init__(self, name, constructor):
        if not callable(constructor) or constructor is type(None):
            raise TypeError(f"{name!r} type hint must be callable")
        self.name = name
        self.constructor = constructor

    # No __get__: reading falls through to the instance __dict__ (Chapter 23).
    def __set__(self, instance, value):
        if value is ...:                     # "not given": use the type's empty value
            value = self.constructor()
        else:
            try:
                value = self.constructor(value)
            except (TypeError, ValueError) as e:
                type_name = self.constructor.__name__
                raise TypeError(f"{value!r} is not compatible with {self.name}:{type_name}") from e
        instance.__dict__[self.name] = value


class Checked:
    @classmethod
    def _fields(cls):
        return get_type_hints(cls)

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        for name, constructor in cls._fields().items():
            setattr(cls, name, Field(name, constructor))

    def __init__(self, **kwargs):
        for name in self._fields():
            setattr(self, name, kwargs.pop(name, ...))
        if kwargs:
            raise AttributeError(f"{type(self).__name__} has no field(s): {', '.join(kwargs)}")

    def _asdict(self):
        return {name: getattr(self, name) for name in self._fields()}

    def __repr__(self):
        fields = ", ".join(f"{k}={v!r}" for k, v in self._asdict().items())
        return f"{type(self).__name__}({fields})"


class Movie(Checked):
    title: str
    year: int
    box_office: float


def exercise_4():
    movie = Movie(title="The Godfather", year=1972, box_office=137)
    print("movie:", movie, "<- box_office 137 became 137.0")

    print("Movie(title='Up'):", Movie(title="Up"), "<- missing fields get str()/int()/float()")

    movie.year = "1999"
    print("after movie.year = '1999':", repr(movie.year), type(movie.year).__name__)

    try:
        Movie(title="Oops", year="nineteen")
    except TypeError as e:
        print("year='nineteen' raises TypeError:", e)

    try:
        Movie(title="Oops", director="Coppola")
    except AttributeError as e:
        print("director=... raises AttributeError:", e)

    print("vars(Movie)['year'] is a", type(vars(Movie)["year"]).__name__, "installed by __init_subclass__")
    print("Movie(title=42).title:", repr(Movie(title=42).title), "<- converted, not rejected")


# ---------------------------------------------------------------------------
# Exercise 5 — the same idea as a class decorator, and why subclasses differ
# ---------------------------------------------------------------------------

def _checked_init(self, **kwargs):
    for name in get_type_hints(type(self)):
        setattr(self, name, kwargs.pop(name, ...))
    if kwargs:
        raise AttributeError(f"{type(self).__name__} has no field(s): {', '.join(kwargs)}")


def _checked_repr(self):
    fields = ", ".join(f"{name}={getattr(self, name)!r}" for name in get_type_hints(type(self)))
    return f"{type(self).__name__}({fields})"


def checked(cls):
    for name, constructor in get_type_hints(cls).items():
        setattr(cls, name, Field(name, constructor))
    cls.__init__ = _checked_init
    cls.__repr__ = _checked_repr
    return cls


@checked
class Book:
    title: str
    pages: int


class Ebook(Book):        # NOT decorated -- the decorator ran once, on Book
    size_mb: float


class Remake(Movie):      # __init_subclass__ runs again, for every subclass
    director: str


def exercise_5():
    print("Book(title='Dune', pages='412'):", Book(title="Dune", pages="412"))
    try:
        Book(title="Dune", pages="many")
    except TypeError as e:
        print("pages='many' raises TypeError:", e)

    print("'size_mb' has a Field on Ebook: ", "size_mb" in vars(Ebook))
    ebook = Ebook(title="Dune", pages=412, size_mb="big")
    print("Ebook(..., size_mb='big').size_mb:", repr(ebook.size_mb), "<- NOT checked")

    print("'director' has a Field on Remake:", "director" in vars(Remake))
    remake = Remake(title="Dune", year=2021, box_office=402, director=7)
    print("Remake(..., director=7).director:", repr(remake.director), "<- checked (converted to str)")


# ---------------------------------------------------------------------------
# Exercise 6 — a metaclass can do what __init_subclass__ can't: __slots__
# ---------------------------------------------------------------------------

class SlotsMeta(type):
    def __new__(mcls, name, bases, namespace, **kwargs):
        # Runs BEFORE the class exists, so __slots__ can still take effect.
        namespace["__slots__"] = tuple(namespace.get("__annotations__", {}))
        return super().__new__(mcls, name, bases, namespace, **kwargs)


class Point(metaclass=SlotsMeta):
    x: float
    y: float

    def __init__(self, x, y):
        self.x, self.y = x, y


class TriesSlots:
    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        cls.__slots__ = tuple(cls.__annotations__)   # too late: the class already exists


class Point2(TriesSlots):
    x: float
    y: float


def exercise_6():
    p = Point(1, 2)
    print("Point.__slots__:", Point.__slots__, "| instance has __dict__:", hasattr(p, "__dict__"))
    try:
        p.z = 3
    except AttributeError as e:
        print("p.z = 3 raises AttributeError:", e)

    p2 = Point2()
    print("Point2.__slots__:", Point2.__slots__, "| instance has __dict__:", hasattr(p2, "__dict__"))
    p2.z = 3
    print("p2.z = 3 works anyway:", p2.z, "<- setting __slots__ in __init_subclass__ did nothing")


# ---------------------------------------------------------------------------
# Exercise 7 — __prepare__: control the class body's namespace itself;
# and the one-metaclass-per-class limit
# ---------------------------------------------------------------------------

class NoDuplicatesDict(dict):
    def __setitem__(self, key, value):
        if key in self and not key.startswith("__"):
            raise AttributeError(f"duplicate attribute {key!r} in class body")
        super().__setitem__(key, value)


class NoDuplicatesMeta(type):
    @classmethod
    def __prepare__(mcls, name, bases, **kwargs):
        return NoDuplicatesDict()     # the class body runs with THIS as its namespace

    def __new__(mcls, name, bases, namespace, **kwargs):
        return super().__new__(mcls, name, bases, dict(namespace), **kwargs)


class MetaA(type):
    pass


class MetaB(type):
    pass


def exercise_7():
    class Normal:
        def speak(self):
            return "first"

        def speak(self):         # silently replaces the first one
            return "second"

    print("plain class with two speak() methods:", Normal().speak(), "<- no warning at all")

    try:
        class Strict(metaclass=NoDuplicatesMeta):
            def speak(self):
                return "first"

            def speak(self):     # the same duplicate -- now caught
                return "second"
    except AttributeError as e:
        print("same body under NoDuplicatesMeta raises AttributeError:", e)

    class A(metaclass=MetaA):
        pass

    class B(metaclass=MetaB):
        pass

    try:
        class C(A, B):  # type: ignore[metaclass]  # deliberate: mypy spots the conflict too
            pass
    except TypeError as e:
        print("class C(A, B) with two unrelated metaclasses raises TypeError:", e)


def main():
    exercises = [exercise_1, exercise_2, exercise_3, exercise_4, exercise_5, exercise_6, exercise_7]
    for number, exercise in enumerate(exercises, start=1):
        print(f"--- Exercise {number} ---")
        exercise()
        print()


if __name__ == "__main__":
    main()
