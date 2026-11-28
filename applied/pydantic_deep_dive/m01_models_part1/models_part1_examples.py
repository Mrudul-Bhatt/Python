"""
Module 1 — Models, part 1 (docs: Concepts > Models).

Lesson: m01_models_part1.md (read it alongside this file).

Run every example, in lesson order:

    uv run python applied/pydantic_deep_dive/m01_models_part1/models_part1_examples.py

Each function below matches one section of the lesson, which follows the
docs' Models page in order. The models are defined at the top level so that
test_models_part1.py can import and check them too.
"""

from pydantic import BaseModel, ConfigDict, ValidationError


# ===========================================================================
# The models used in this module
# ===========================================================================

# A model: a class that inherits from BaseModel and lists its fields as
# annotations (Module 0, sections 3 and 4). That's ALL you write -- BaseModel
# reads the annotations and builds the validating __init__ for you.
class Movie(BaseModel):
    title: str            # no default  -> REQUIRED: you must pass it
    year: int             # no default  -> REQUIRED
    rating: float = 0.0   # has a default -> OPTIONAL: 0.0 is used if you leave it out
    tags: list[str] = []  # optional too; every movie gets its own new empty list


# The next three models differ only in their `model_config` setting for
# EXTRA data -- keys in the input that don't match any field.
# `model_config` is a special class attribute holding the model's settings;
# ConfigDict(...) is how you write those settings. (Full story: Module 4.)

class IgnoreExtraMovie(BaseModel):
    model_config = ConfigDict(extra="ignore")   # the default -- writing it is optional
    title: str
    year: int


class ForbidExtraMovie(BaseModel):
    model_config = ConfigDict(extra="forbid")   # unknown keys are a validation error
    title: str
    year: int


class AllowExtraMovie(BaseModel):
    model_config = ConfigDict(extra="allow")    # unknown keys are kept
    title: str
    year: int


# Nested models: a model can be the TYPE of another model's field.
class Person(BaseModel):
    name: str
    born: int | None = None


class Film(BaseModel):
    title: str
    director: Person          # one nested model
    cast: list[Person] = []   # a list of nested models


# ===========================================================================
# 1. Validation -- a deliberate misnomer
# ===========================================================================

def validation_a_deliberate_misnomer() -> None:
    # Untrusted input, e.g. parsed JSON: year arrived as the STRING "2021".
    data = {"title": "Dune", "year": "2021"}
    movie = Movie(**data)                        # Module 0, section 6: ** unpacking

    # The OUTPUT is guaranteed: year is a real int now.
    print("movie.year:", repr(movie.year), "->", type(movie.year).__name__)
    # The INPUT is left alone: the dict still holds the string.
    print("data['year'] is still:", repr(data["year"]), "->", type(data["year"]).__name__)

    # If the input can't be turned into a valid Movie, you get ValidationError
    # and NO object at all -- never a half-valid one.
    try:
        Movie(title="Dune", year="next year")
    except ValidationError as e:
        print("bad input ->", type(e).__name__)


# ===========================================================================
# 2. Basic model usage
# ===========================================================================

def basic_model_usage() -> None:
    # Creating an instance runs validation. If no error is raised, it's valid.
    movie = Movie(title="Dune", year=2021)

    print("movie.title:", movie.title)      # read fields like normal attributes
    print("movie.rating:", movie.rating)    # not passed -> the default was used
    print("print(movie):", movie)           # print() shows the fields...
    print("repr(movie): ", repr(movie))     # ...repr() also shows the class name

    # Which fields were explicitly set? At creation, the ones the caller passed
    # (rating and tags came from defaults, so they're not in the set).
    print("model_fields_set:", sorted(movie.model_fields_set))

    # Models are mutable by default: you can change a field after creation.
    movie.rating = 8.0
    print("after movie.rating = 8.0:", movie)
    # Assigning a field also counts as setting it explicitly.
    print("model_fields_set now:", sorted(movie.model_fields_set))

    # Two models with the same field values are equal (==), like C# records.
    print("Movie(...) == Movie(...):", Movie(title="Up", year=2009) == Movie(title="Up", year=2009))

    # A required field missing -> ValidationError, with the error type 'missing'.
    try:
        Movie(title="Dune")   # type: ignore[call-arg]   # year is required
    except ValidationError as e:
        print("Movie(title='Dune') ->", e.errors()[0]["type"], "|", e.errors()[0]["msg"])

    # Common mistake: positional arguments. Unlike Module 0's Dog("Rex", 3),
    # a model only accepts KEYWORD arguments -- you must name every field.
    try:
        Movie("Dune", 2021)  # type: ignore[call-arg]
    except TypeError as e:
        print("Movie('Dune', 2021) -> TypeError:", e)

    print("isinstance(movie, BaseModel):", isinstance(movie, BaseModel))


# ===========================================================================
# 2a. Model methods and properties
# ===========================================================================

def model_methods_and_properties() -> None:
    movie = Movie(title="Dune", year=2021, tags=["sci-fi"])

    # model_dump(): the model as a plain Python dict.
    print("model_dump():     ", movie.model_dump())
    # model_dump_json(): the model as a JSON string.
    print("model_dump_json():", movie.model_dump_json())

    # model_fields: called on the CLASS; describes every field.
    print("Movie.model_fields keys:", list(Movie.model_fields))
    print("Movie.model_fields['rating']:", Movie.model_fields["rating"])

    # model_fields_set: on an INSTANCE; the fields the caller passed in.
    print("movie.model_fields_set:", sorted(movie.model_fields_set))

    # Pydantic's current methods all start with "model_", which keeps them out
    # of the way of your own field names.
    model_names = sorted(name for name in dir(Movie) if name.startswith("model_"))
    print(f"{len(model_names)} model_* names, e.g.:", model_names[:6])

    # But the old Pydantic v1 names are still there (deprecated), without the
    # prefix -- so a field called `json` or `copy` would hide one of them.
    print("old v1 names still on BaseModel:", [n for n in ("dict", "json", "copy") if hasattr(BaseModel, n)])


# ===========================================================================
# 3. Data conversion
# ===========================================================================

def data_conversion() -> None:
    # Pydantic converts input to the field's type where a conversion makes sense.
    movie = Movie(title="Dune", year="2021", rating="8.5", tags=("sci-fi", "epic"))
    print("year='2021'               ->", repr(movie.year))
    print("rating='8.5'              ->", repr(movie.rating))
    print("tags=('sci-fi', 'epic')   ->", repr(movie.tags), "(a tuple became a list)")
    print("year=2021.0               ->", repr(Movie(title="Dune", year=2021.0).year))

    # The docs warn a conversion can sometimes LOSE information. Example: a
    # float can't hold every very large whole number exactly, so it's rounded.
    big = 2**53 + 1
    print("rating=2**53 + 1          ->", repr(Movie(title="Dune", year=2021, rating=big).rating), f"(input was {big})")

    # Some conversions are refused outright.
    refused: list[tuple[str, dict[str, object]]] = [
        ("year=2021.5", {"title": "Dune", "year": 2021.5}),       # would drop the .5
        ("year='next year'", {"title": "Dune", "year": "next year"}),
        ("title=42", {"title": 42, "year": 2021}),                # no number -> text
    ]
    for label, data in refused:
        try:
            Movie.model_validate(data)   # build a model from a dict (Module 2)
        except ValidationError as e:
            print(f"{label:25} -> refused:", e.errors()[0]["type"])


# ===========================================================================
# 4. Extra data
# ===========================================================================

def extra_data() -> None:
    data = {"title": "Dune", "year": 2021, "director": "Villeneuve"}   # 'director' isn't a field

    ignored = IgnoreExtraMovie.model_validate(data)
    print("extra='ignore' (default):", ignored.model_dump(), "| has .director?", hasattr(ignored, "director"))

    try:
        ForbidExtraMovie.model_validate(data)
    except ValidationError as e:
        err = e.errors()[0]
        print("extra='forbid':          ", err["type"], "at", err["loc"], "|", err["msg"])

    allowed = AllowExtraMovie.model_validate(data)
    print("extra='allow':           ", allowed.model_dump())
    print("   allowed.model_extra:  ", allowed.model_extra)
    print("   allowed.director:     ", getattr(allowed, "director"))


# ===========================================================================
# 5. Nested models
# ===========================================================================

def nested_models() -> None:
    # Nested input -- e.g. JSON from an API -- with dicts inside dicts.
    data = {
        "title": "Dune",
        "director": {"name": "Denis Villeneuve", "born": "1967"},
        "cast": [{"name": "Timothee Chalamet"}, {"name": "Zendaya", "born": 1996}],
    }
    film = Film.model_validate(data)

    # Each inner dict became a real Person, validated (and converted) too.
    print("film.director:", repr(film.director))
    print("type(film.cast[0]):", type(film.cast[0]).__name__, "| film.cast[1].born:", film.cast[1].born)

    # model_dump() turns the whole tree back into nested dicts.
    print("film.model_dump():", film.model_dump())

    # An error deep inside is reported with its full path ('loc').
    bad = {"title": "Dune", "director": {"name": "Villeneuve"}, "cast": [{"name": "A"}, {"born": 1996}]}
    try:
        Film.model_validate(bad)
    except ValidationError as e:
        err = e.errors()[0]
        print("missing name in cast[1] ->", err["type"], "at", err["loc"])


def main() -> None:
    sections = [
        ("1. Validation -- a deliberate misnomer", validation_a_deliberate_misnomer),
        ("2. Basic model usage", basic_model_usage),
        ("2a. Model methods and properties", model_methods_and_properties),
        ("3. Data conversion", data_conversion),
        ("4. Extra data", extra_data),
        ("5. Nested models", nested_models),
    ]
    for title, example in sections:
        print(f"=== {title} ===")
        example()
        print()


if __name__ == "__main__":
    main()
