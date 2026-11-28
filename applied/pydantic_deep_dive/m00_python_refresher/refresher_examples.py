"""
Module 0 — Python refresher: the Python that Pydantic relies on.

Lesson: m00_python_refresher.md (read it alongside this file).

Run every example, in lesson order:

    uv run python applied/pydantic_deep_dive/m00_python_refresher/refresher_examples.py

Each function below matches one section of the lesson. The classes and helper
functions they use are defined at the top level, so test_refresher.py can
import and check them too.
"""

import json
import traceback
from collections.abc import Callable
from typing import Any


# ===========================================================================
# 1. The problem Pydantic solves
# ===========================================================================

def years_since(title: str, year: int) -> str:
    # The hint says `year` is an int. Nothing checks that when we're called.
    return f"{title} came out {2026 - year} years ago"


def the_problem_pydantic_solves() -> None:
    # Data from OUTSIDE your program arrives as text -- here, JSON from an API.
    # Someone sent the year as a string, "2021", not the number 2021.
    raw = '{"title": "Dune", "year": "2021"}'
    data = json.loads(raw)                       # text -> a Python dict
    print("data from outside:", data)
    print("type of data['year']:", type(data["year"]).__name__)

    # Python happily passes the string in, despite the `year: int` hint...
    try:
        print(years_since(data["title"], data["year"]))
    except TypeError as e:
        # ...and only fails deep inside the function, when it does 2026 - "2021".
        print("years_since() failed inside:", e)


# ===========================================================================
# 2. Classes and instances
# ===========================================================================

class Dog:
    # __init__ runs automatically when you create a Dog. `self` is the new
    # object being built; `self.name = name` stores a value ON that object.
    def __init__(self, name: str, age: int) -> None:
        self.name = name
        self.age = age

    # A method: a function that belongs to the class. Python passes the object
    # the method was called on as `self`.
    def describe(self) -> str:
        return f"{self.name} is {self.age} years old"


def classes_and_instances() -> None:
    rex = Dog("Rex", 3)        # one instance (object) of the class Dog
    fido = Dog("Fido", 5)      # another, with its own separate values
    print(rex.describe())
    print(fido.describe())

    print("rex.name:", rex.name)          # read an attribute
    rex.age = 4                           # change an attribute -- fido is unaffected
    print("after rex.age = 4:", rex.describe(), "|", fido.describe())

    print("type(rex):", type(rex).__name__, "| isinstance(rex, Dog):", isinstance(rex, Dog))


# ===========================================================================
# 3. Inheritance
# ===========================================================================

class Animal:
    def __init__(self, name: str) -> None:
        self.name = name

    def describe(self) -> str:
        return f"{self.name} is an animal"

    def speak(self) -> str:
        return "..."


# `class Cat(Animal)` = "Cat is a kind of Animal". Cat gets everything Animal
# has (its __init__ and describe), and can replace (override) what it needs to.
class Cat(Animal):
    def speak(self) -> str:      # overrides Animal.speak
        return "Meow"


def inheritance() -> None:
    tom = Cat("Tom")                      # uses Animal's __init__ -- Cat didn't write one
    print("tom.describe():", tom.describe())      # inherited from Animal
    print("tom.speak():   ", tom.speak())         # Cat's own version
    print("isinstance(tom, Cat):", isinstance(tom, Cat),
          "| isinstance(tom, Animal):", isinstance(tom, Animal))
    print("issubclass(Cat, Animal):", issubclass(Cat, Animal))


# ===========================================================================
# 4. Annotations in a class body
# ===========================================================================

class MovieShape:
    # Annotations with NO value: they describe the class's attributes, but by
    # themselves they don't create anything. This is exactly how a Pydantic
    # model lists its fields -- BaseModel then READS these annotations.
    title: str
    year: int


def annotations_in_a_class_body() -> None:
    recorded = {name: hint.__name__ for name, hint in MovieShape.__annotations__.items()}
    print("MovieShape.__annotations__:", recorded)
    print("hasattr(MovieShape, 'title'):", hasattr(MovieShape, "title"))

    shape = MovieShape()            # works, but the object has no title or year
    try:
        print(shape.title)
    except AttributeError as e:
        print("shape.title raises AttributeError:", e)


# ===========================================================================
# 5. Type hints
# ===========================================================================

def double(x: int) -> int:
    return x * 2


def find_rating(title: str) -> float | None:
    # `float | None` = "returns a float, or None when there's nothing to return".
    ratings = {"Dune": 8.0, "Up": 8.3}
    return ratings.get(title)       # dict.get returns None for a missing key


def type_hints() -> None:
    print("double(21):  ", double(21))
    # mypy would reject this call; Python runs it anyway. `"ab" * 2` is "abab":
    # no error at all, just a quietly wrong answer.
    print("double('ab'):", repr(double("ab")))  # type: ignore[arg-type]

    print("find_rating('Dune'):  ", find_rating("Dune"))
    print("find_rating('Cats 2'):", find_rating("Cats 2"))


# ===========================================================================
# 6. Keyword arguments and ** unpacking
# ===========================================================================

def make_label(title: str, year: int, rating: float = 0.0) -> str:
    # `rating: float = 0.0` has a default, so callers may leave it out.
    return f"{title} ({year}) rated {rating}"


def keyword_arguments_and_unpacking() -> None:
    print("positional:", make_label("Dune", 2021, 8.0))
    print("keywords:  ", make_label(year=2021, title="Dune"))   # any order; rating uses its default

    # `**data` unpacks a dict into keyword arguments: each key becomes a name=.
    data: dict[str, Any] = {"title": "Dune", "year": 2021, "rating": 8.0}
    print("**data:    ", make_label(**data))   # same as make_label(title="Dune", year=2021, rating=8.0)

    extra: dict[str, Any] = {"title": "Dune", "year": 2021, "director": "Villeneuve"}
    try:
        make_label(**extra)
    except TypeError as e:
        print("unknown key -> TypeError:", e)


# ===========================================================================
# 7. Dicts and JSON
# ===========================================================================

def dicts_and_json() -> None:
    text = '{"title": "Dune", "year": 2021, "rating": 8.0, "tags": ["sci-fi"], "sequel": null, "released": true}'
    data = json.loads(text)          # JSON text -> Python dict

    print("json.loads turns each JSON value into a Python type:")
    for key, value in data.items():
        print(f"   {key:9} -> {value!r:12} ({type(value).__name__})")

    print("data['title']:", data["title"])               # read a key
    print("data.get('director'):", data.get("director")) # .get: None if missing
    try:
        data["director"]                                  # [...]: error if missing
    except KeyError as e:
        print("data['director'] raises KeyError:", e)

    print("json.dumps(data):", json.dumps(data))          # Python dict -> JSON text


# ===========================================================================
# 8. Exceptions
# ===========================================================================

def check_year(year: int) -> int:
    if year < 1888:
        # `raise` creates and throws an exception -- the function stops here.
        raise ValueError(f"year {year} is too early")
    return year


def exceptions() -> None:
    # Built-in functions raise exceptions too:
    try:
        int("nineteen")
    except ValueError as e:              # `as e` gives you the exception object
        print("int('nineteen') raised ValueError:", e)

    print("check_year(2021):", check_year(2021))
    try:
        check_year(1500)
    except ValueError as e:
        print("check_year(1500) raised ValueError:", e)

    # A traceback is Python's report of WHERE an exception happened.
    # Read it from the bottom up: the last line says what went wrong.
    try:
        check_year(1500)
    except ValueError:
        print("--- the traceback Python would show ---")
        print(traceback.format_exc().rstrip())


# ===========================================================================
# 9. Methods and classmethods
# ===========================================================================

class Temperature:
    def __init__(self, celsius: float) -> None:
        self.celsius = celsius

    # A normal method: called on an INSTANCE, receives it as `self`.
    def to_fahrenheit(self) -> float:
        return self.celsius * 9 / 5 + 32

    # A classmethod: called on the CLASS itself, receives the class as `cls`.
    # Commonly used as a second way to create an object -- `cls(...)` builds one.
    @classmethod
    def from_fahrenheit(cls, fahrenheit: float) -> "Temperature":
        return cls((fahrenheit - 32) * 5 / 9)


def methods_and_classmethods() -> None:
    boiling = Temperature(100)                         # create normally...
    print("Temperature(100).to_fahrenheit():", boiling.to_fahrenheit())

    also_boiling = Temperature.from_fahrenheit(212)    # ...or via the classmethod
    print("Temperature.from_fahrenheit(212).celsius:", also_boiling.celsius)


# ===========================================================================
# 10. Decorators
# ===========================================================================

def shout(func: Callable[[str], str]) -> Callable[[str], str]:
    # A decorator is a function that takes a function and returns a new one.
    def wrapper(name: str) -> str:
        return func(name).upper() + "!"
    return wrapper


@shout                      # means: greet = shout(greet)
def greet(name: str) -> str:
    return f"hello, {name}"


def quiet_greet(name: str) -> str:
    return f"hello, {name}"


def decorators() -> None:
    print("greet('rex'):", greet("rex"))                       # decorated with @shout
    print("quiet_greet('rex'):", quiet_greet("rex"))           # not decorated
    print("shout(quiet_greet)('rex'):", shout(quiet_greet)("rex"))   # what @shout does by hand


def main() -> None:
    sections = [
        ("1. The problem Pydantic solves", the_problem_pydantic_solves),
        ("2. Classes and instances", classes_and_instances),
        ("3. Inheritance", inheritance),
        ("4. Annotations in a class body", annotations_in_a_class_body),
        ("5. Type hints", type_hints),
        ("6. Keyword arguments and ** unpacking", keyword_arguments_and_unpacking),
        ("7. Dicts and JSON", dicts_and_json),
        ("8. Exceptions", exceptions),
        ("9. Methods and classmethods", methods_and_classmethods),
        ("10. Decorators", decorators),
    ]
    for title, example in sections:
        print(f"=== {title} ===")
        example()
        print()


if __name__ == "__main__":
    main()
