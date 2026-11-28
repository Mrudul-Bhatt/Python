"""
Module 1 — check yourself.

Each test checks one idea from the lesson; the comment above it names the section.
Read each test and predict whether it passes before you run:

    uv run pytest applied/pydantic_deep_dive/m01_models_part1 -v
"""

import pytest
from pydantic import BaseModel, ValidationError

from models_part1_examples import (
    AllowExtraMovie,
    Film,
    ForbidExtraMovie,
    IgnoreExtraMovie,
    Movie,
    Person,
)


# Section 1: Validation -- a deliberate misnomer
def test_output_types_are_guaranteed_and_input_is_untouched() -> None:
    data = {"title": "Dune", "year": "2021"}
    movie = Movie.model_validate(data)
    assert movie.year == 2021 and isinstance(movie.year, int)   # output: a real int
    assert data["year"] == "2021"                               # input: unchanged


# Section 2: Basic model usage
def test_a_model_is_a_basemodel() -> None:
    assert issubclass(Movie, BaseModel)
    assert isinstance(Movie(title="Dune", year=2021), BaseModel)


# Section 2: Basic model usage
def test_defaults_are_used_for_fields_you_leave_out() -> None:
    movie = Movie(title="Dune", year=2021)
    assert movie.rating == 0.0
    assert movie.tags == []


# Section 2: Basic model usage
def test_a_missing_required_field_is_an_error() -> None:
    with pytest.raises(ValidationError) as exc_info:
        Movie(title="Dune")  # type: ignore[call-arg]
    # exc_info.value is the ValidationError; .errors() lists each problem.
    assert exc_info.value.errors()[0]["type"] == "missing"


# Section 2: Basic model usage
def test_positional_arguments_are_not_accepted() -> None:
    # A model needs keyword arguments: Movie(title=..., year=...).
    with pytest.raises(TypeError):
        Movie("Dune", 2021)  # type: ignore[call-arg]


# Section 2: Basic model usage
def test_model_fields_set_holds_only_the_fields_you_passed() -> None:
    assert Movie(title="Dune", year=2021).model_fields_set == {"title", "year"}
    assert Movie(title="Dune", year=2021, rating=8.0).model_fields_set == {"title", "year", "rating"}


# Section 2: Basic model usage
def test_assigning_a_field_adds_it_to_model_fields_set() -> None:
    movie = Movie(title="Dune", year=2021)
    movie.rating = 8.0
    assert movie.model_fields_set == {"title", "year", "rating"}


# Section 2: Basic model usage
def test_models_are_mutable_and_compare_by_value() -> None:
    movie = Movie(title="Up", year=2009)
    movie.rating = 8.3
    assert movie == Movie(title="Up", year=2009, rating=8.3)


# Section 2a: Model methods and properties
def test_model_dump_and_model_dump_json() -> None:
    movie = Movie(title="Up", year=2009)
    assert movie.model_dump() == {"title": "Up", "year": 2009, "rating": 0.0, "tags": []}
    assert movie.model_dump_json() == '{"title":"Up","year":2009,"rating":0.0,"tags":[]}'


# Section 2a: Model methods and properties
def test_model_fields_lists_the_fields_in_order() -> None:
    assert list(Movie.model_fields) == ["title", "year", "rating", "tags"]


# Section 3: Data conversion
@pytest.mark.parametrize(
    ("field", "raw", "expected"),
    [
        ("year", "2021", 2021),
        ("year", 2021.0, 2021),
        ("rating", "8.5", 8.5),
        ("tags", ("sci-fi", "epic"), ["sci-fi", "epic"]),
    ],
)
def test_safe_conversions_happen(field: str, raw: object, expected: object) -> None:
    # parametrize: this one test runs four times, once per row above.
    data = {"title": "Dune", "year": 2021, field: raw}
    assert getattr(Movie.model_validate(data), field) == expected


# Section 3: Data conversion
def test_a_conversion_can_lose_information() -> None:
    # The docs' warning: a huge whole number in a float field is rounded, silently.
    movie = Movie(title="Dune", year=2021, rating=2**53 + 1)
    assert movie.rating == 2**53          # not 2**53 + 1 -- the 1 was lost


# Section 3: Data conversion
@pytest.mark.parametrize(
    ("field", "raw", "error_type"),
    [
        ("year", 2021.5, "int_from_float"),
        ("year", "next year", "int_parsing"),
        ("title", 42, "string_type"),
    ],
)
def test_unsafe_conversions_are_refused(field: str, raw: object, error_type: str) -> None:
    data = {"title": "Dune", "year": 2021, field: raw}
    with pytest.raises(ValidationError) as exc_info:
        Movie.model_validate(data)
    assert exc_info.value.errors()[0]["type"] == error_type


# Section 4: Extra data
def test_extra_keys_are_ignored_by_default() -> None:
    movie = IgnoreExtraMovie.model_validate({"title": "Dune", "year": 2021, "director": "Villeneuve"})
    assert movie.model_dump() == {"title": "Dune", "year": 2021}


# Section 4: Extra data
def test_extra_keys_are_an_error_with_forbid() -> None:
    with pytest.raises(ValidationError) as exc_info:
        ForbidExtraMovie.model_validate({"title": "Dune", "year": 2021, "director": "Villeneuve"})
    error = exc_info.value.errors()[0]
    assert error["type"] == "extra_forbidden"
    assert error["loc"] == ("director",)


# Section 4: Extra data
def test_extra_keys_are_kept_with_allow() -> None:
    movie = AllowExtraMovie.model_validate({"title": "Dune", "year": 2021, "director": "Villeneuve"})
    assert movie.model_extra == {"director": "Villeneuve"}


# Section 5: Nested models
def test_nested_dicts_become_nested_models() -> None:
    film = Film.model_validate({"title": "Dune", "director": {"name": "Villeneuve", "born": "1967"}})
    assert isinstance(film.director, Person)
    assert film.director.born == 1967          # converted inside the nested model too


# Section 5: Nested models
def test_an_error_inside_a_list_reports_its_full_path() -> None:
    data = {"title": "Dune", "director": {"name": "Villeneuve"}, "cast": [{"name": "A"}, {"born": 1996}]}
    with pytest.raises(ValidationError) as exc_info:
        Film.model_validate(data)
    assert exc_info.value.errors()[0]["loc"] == ("cast", 1, "name")
