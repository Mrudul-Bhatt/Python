"""
Module 0 — check yourself.

Each test checks one idea from the lesson; the comment above it names the section.
Before running, read each test and predict whether it passes. Then:

    uv run pytest applied/pydantic_deep_dive/m00_python_refresher -v
"""

import json

import pytest

from refresher_examples import (
    Animal,
    Cat,
    Dog,
    MovieShape,
    Temperature,
    check_year,
    double,
    find_rating,
    greet,
    make_label,
)


# Section 2: Classes and instances
def test_each_instance_has_its_own_attributes() -> None:
    rex = Dog("Rex", 3)
    fido = Dog("Fido", 5)
    rex.age = 4
    assert rex.age == 4
    assert fido.age == 5          # changing rex didn't touch fido


# Section 3: Inheritance
def test_cat_inherits_describe_and_overrides_speak() -> None:
    tom = Cat("Tom")
    assert tom.describe() == "Tom is an animal"   # inherited from Animal
    assert tom.speak() == "Meow"                  # Cat's own version


# Section 3: Inheritance
def test_a_cat_is_also_an_animal() -> None:
    assert isinstance(Cat("Tom"), Animal)


# Section 4: Annotations in a class body
def test_annotations_are_recorded_but_create_no_attributes() -> None:
    assert MovieShape.__annotations__ == {"title": str, "year": int}
    assert not hasattr(MovieShape(), "title")


# Section 5: Type hints
def test_type_hints_are_not_checked_when_the_code_runs() -> None:
    assert double(21) == 42
    assert double("ab") == "abab"  # type: ignore[arg-type]  # wrong type, no error


# Section 5: Type hints
def test_optional_return_can_be_none() -> None:
    assert find_rating("Dune") == 8.0
    assert find_rating("Cats 2") is None


# Section 6: Keyword arguments and ** unpacking
def test_keywords_and_unpacked_dict_give_the_same_call() -> None:
    data = {"title": "Dune", "year": 2021}
    assert make_label(**data) == make_label(title="Dune", year=2021)  # type: ignore[arg-type]


# Section 6: Keyword arguments and ** unpacking
def test_an_unknown_keyword_is_a_type_error() -> None:
    with pytest.raises(TypeError, match="unexpected keyword argument 'director'"):
        make_label(title="Dune", year=2021, director="Villeneuve")  # type: ignore[call-arg]


# Section 7: Dicts and JSON
def test_json_values_become_python_types() -> None:
    data = json.loads('{"year": 2021, "sequel": null, "released": true}')
    assert data == {"year": 2021, "sequel": None, "released": True}


# Section 8: Exceptions
def test_int_of_a_word_raises_value_error() -> None:
    with pytest.raises(ValueError):
        int("nineteen")


# Section 8: Exceptions
def test_check_year_raises_for_an_early_year() -> None:
    assert check_year(2021) == 2021
    with pytest.raises(ValueError, match="too early"):
        check_year(1500)


# Section 9: Methods and classmethods
def test_classmethod_creates_an_instance() -> None:
    temperature = Temperature.from_fahrenheit(212)   # called on the class
    assert isinstance(temperature, Temperature)
    assert temperature.celsius == 100.0


# Section 10: Decorators
def test_decorator_changes_what_the_function_returns() -> None:
    assert greet("rex") == "HELLO, REX!"
