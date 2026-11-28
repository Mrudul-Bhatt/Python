## Module 1 — Models, part 1

**Docs page:** [Concepts › Models](https://pydantic.dev/docs/validation/latest/concepts/models/). This module follows that page's first sections in order, using the docs' own section headings, so you can read them side by side. Module 2 continues the same page. (Plan: [04_PYDANTIC_DEEP_DIVE_PLAN.md](../../../PLANNING_DOCS/04_PYDANTIC_DEEP_DIVE_PLAN.md).)

**What you'll learn**
- What a Pydantic **model** is, and what you get by inheriting from **`BaseModel`**.
- What "validation" means in Pydantic.
- How to create a model, read its fields, and spot required versus optional fields.
- What Pydantic converts for you, and what it refuses.
- What happens to unexpected keys, and how models fit inside other models.

**How to use this module.** Read a section, then find the function with the same number in [models_part1_examples.py](models_part1_examples.py). Every output below comes from running it:

```powershell
uv run python applied/pydantic_deep_dive/m01_models_part1/models_part1_examples.py
```

### New words

| Word | Meaning |
|---|---|
| **`BaseModel`** | A class that Pydantic provides. You never use it directly. You **inherit** from it, and your class gets Pydantic's abilities. |
| **model** | A class you write that inherits from `BaseModel`, e.g. `class Movie(BaseModel)`. It describes the shape of some data. |
| **field** | One named piece of data in a model, declared as an annotation, e.g. `title: str`. |
| **instance** | One object made from a model, e.g. `Movie(title="Dune", year=2021)`. |
| **required field** | A field with **no default**. You must pass it, or you get an error. |
| **optional field** | A field **with a default**, e.g. `rating: float = 0.0`. If you leave it out, the default is used. |
| **validation** | Turning input data into a model instance whose fields are guaranteed to have the declared types. |
| **`ValidationError`** | The exception Pydantic raises when input can't be turned into a valid instance. |
| **`model_config`** | A special class attribute that holds a model's settings, written with `ConfigDict(...)`. Module 4 covers it fully. |

### The models in this module

All examples use these models (top of [models_part1_examples.py](models_part1_examples.py)):

```python
from pydantic import BaseModel

class Movie(BaseModel):
    title: str            # no default  -> REQUIRED
    year: int             # no default  -> REQUIRED
    rating: float = 0.0   # has a default -> OPTIONAL
    tags: list[str] = []  # optional too
```

That's a complete, working model. There's no `__init__`, no `self.title = title`, and no checking code. Module 0 explained why it works: `Movie` **inherits** from `BaseModel` (section 3), and `BaseModel` **reads the annotations** (section 4) to build all of that for you.

### 1. Validation — a deliberate misnomer

The docs open the Models page by defining their most important word. In Pydantic, **validation** means *creating a model instance that is guaranteed to match the declared types and constraints*. The docs admit the word is a "deliberate misnomer". In everyday English, validation just means *checking*, but Pydantic's process can also *convert* your data to the declared types (the docs say "coerce"), copying it rather than changing your original. What it guarantees is the **output**, not the input.

```python
data = {"title": "Dune", "year": "2021"}   # year arrived as a STRING
movie = Movie(**data)
```
```
movie.year: 2021 -> int
data['year'] is still: '2021' -> str
bad input -> ValidationError
```

- **The output is guaranteed.** `movie.year` is a real `int`, even though the input held the string `"2021"`.
- **The input is left alone.** The original dict still holds the string. Pydantic builds a new object; it doesn't edit your data.
- **Invalid input gives an exception, never a half-valid object.** If the input can't be made valid (`year="next year"`), you get a `ValidationError` and no `movie` at all. If no error is raised, the instance is valid. That's the whole promise.

(The docs also note they say "validate" rather than "parse", keeping "parse" for reading JSON text.)

**C# comparison:** think of a constructor that validates its arguments and throws if anything is wrong, so a constructed object is always valid. Pydantic writes that constructor for you from the annotations.

### 2. Basic model usage

The docs' definition: **"Models are simply classes which inherit from BaseModel and define fields as annotated attributes."** That's everything `Movie` above does. (The docs' example model is `User`, with `id: int` and `name: str = 'Jane Doe'`.)

**What does `BaseModel` give you?** By inheriting from it, your class gets:
- an `__init__` that validates every field;
- a readable `print()`/`repr()`;
- `==` that compares field values;
- a set of `model_*` methods (section 2a).

You write only the field list.

```python
movie = Movie(title="Dune", year=2021)
movie.title          # read a field like any attribute
movie.rating = 8.0   # change a field
```
```
movie.title: Dune
movie.rating: 0.0
print(movie): title='Dune' year=2021 rating=0.0 tags=[]
repr(movie):  Movie(title='Dune', year=2021, rating=0.0, tags=[])
model_fields_set: ['title', 'year']
after movie.rating = 8.0: title='Dune' year=2021 rating=8.0 tags=[]
model_fields_set now: ['rating', 'title', 'year']
Movie(...) == Movie(...): True
Movie(title='Dune') -> missing | Field required
Movie('Dune', 2021) -> TypeError: BaseModel.__init__() takes 1 positional argument but 3 were given
isinstance(movie, BaseModel): True
```

Line by line:
- **Reading fields:** use dot access (`movie.title`), like the `Dog` attributes in Module 0.
- **Defaults:** `rating` wasn't passed, so its default `0.0` was used. The same goes for `tags`.
- **`print(movie)` versus `repr(movie)`:** `print` shows just the fields; `repr` also shows the class name, the form you see when debugging.
- **`model_fields_set`:** the set of fields that were **explicitly set**. Straight after creation, that's the fields the caller passed, here `title` and `year`; defaults aren't included. **Assigning a field later adds it too:** after `movie.rating = 8.0`, the set is `['rating', 'title', 'year']`. It's useful for telling "the user set this to 0.0" apart from "the user didn't send it".
- **Mutability:** a model is mutable by default, so `movie.rating = 8.0` works. (Module 2 shows how to freeze one, and why reassignment isn't validated by default.)
- **Equality:** two movies with the same values are `==`, like C# records.
- **Missing required field:** leaving one out (`Movie(title="Dune")`) is a `ValidationError` with error type `missing`, "Field required".

**Common mistake — positional arguments.** `Movie("Dune", 2021)` fails with `TypeError: BaseModel.__init__() takes 1 positional argument but 3 were given`. (The "1 positional argument" is `self`.) Unlike Module 0's `Dog("Rex", 3)`, a model only accepts **keyword arguments**, so you always name the fields: `Movie(title="Dune", year=2021)`. The docs say it directly: "Field values must be provided using keyword arguments." This is a plain Python `TypeError`, not a `ValidationError`, because the call never got as far as validation.

**What about `Field()`?** You'll often see fields written like `year: int = Field(gt=1888)`. `Field()` attaches extra settings to a field, such as a constraint, a description, or an alias. None of this module needs it, and the Models-page sections covered here don't use it either. (It does appear further down that page, e.g. in the "Model signature" example.) It gets its own page in the docs, and its own module: **Module 3**.

**C# comparison:** `class Movie(BaseModel)` is like `class Movie : BaseModel`, where the base class's constructor reads your property declarations and validates them. The model with its fields resembles a C# `record` with init properties.

### 2a. Model methods and properties

Pydantic's methods and attributes all start with **`model_`**, which keeps them out of the way of your own field names. The docs list them all. You don't need to learn them now; this table shows where each one is covered in this course:

| Name | What it does (docs' wording, shortened) | Covered in |
|---|---|---|
| `model_validate()` | Validates the given object (e.g. a dict) against the model | Module 2 |
| `model_validate_json()` | Validates the given JSON data against the model | Module 2 |
| `model_construct()` | Creates a model **without** running validation | read later |
| `model_dump()` | Returns a dict of the model's fields and values | here, and Module 5 |
| `model_dump_json()` | Returns a JSON string of `model_dump()` | here, and Module 5 |
| `model_copy()` | Returns a copy (shallow by default) of the model | Module 2 |
| `model_json_schema()` | Returns the model's JSON Schema | out of scope (LLM phase) |
| `model_fields` | A mapping of field names to their definitions | here, and Module 3 |
| `model_computed_fields` | Same, for computed fields | Module 3 |
| `model_parametrized_name()` | Class name for generic models | read later |
| `model_post_init()` | Extra actions after the model is created and validated | read later |
| `model_rebuild()` | Rebuilds the model's schema | read later |
| `model_extra` *(instance)* | The extra fields set during validation | here (section 4) |
| `model_fields_set` *(instance)* | The fields explicitly provided at creation | here (section 2) |

Notice the split, which is Module 0 section 9 again. **`model_fields` is used on the class** (`Movie.model_fields`), because it describes the model. **`model_fields_set` and `model_extra` are used on an instance** (`movie.model_fields_set`), because they describe one particular object.

```python
movie = Movie(title="Dune", year=2021, tags=["sci-fi"])
movie.model_dump()
movie.model_dump_json()
Movie.model_fields
```
```
model_dump():      {'title': 'Dune', 'year': 2021, 'rating': 0.0, 'tags': ['sci-fi']}
model_dump_json(): {"title":"Dune","year":2021,"rating":0.0,"tags":["sci-fi"]}
Movie.model_fields keys: ['title', 'year', 'rating', 'tags']
Movie.model_fields['rating']: annotation=float required=False default=0.0
movie.model_fields_set: ['tags', 'title', 'year']
16 model_* names, e.g.: ['model_computed_fields', 'model_config', 'model_construct', 'model_copy', 'model_dump', 'model_dump_json']
old v1 names still on BaseModel: ['dict', 'json', 'copy']
```

- **`model_dump()`** turns the model back into a plain **dict**, and **`model_dump_json()`** into a **JSON string**. Compare its JSON output with Module 0's `json.dumps`. This is how a model goes back out to an API or a file.
- **`Movie.model_fields['rating']`** shows what Pydantic recorded about that field: its type (`annotation=float`), that it isn't required, and its default. Those are your annotations, read and stored by `BaseModel`.
- **`model_fields_set`** now includes `tags`, because it was passed this time.
- **Old names without the prefix:** `BaseModel` still has the method names from **Pydantic version 1**: `dict()`, `json()`, `copy()` and a few others. They're kept so old code still runs, but they're deprecated. You'll see them in older tutorials and on Stack Overflow; use the `model_` versions instead. They also mean a field called `json` or `copy` hides a `BaseModel` method, and Pydantic warns that the field name "shadows an attribute in parent "BaseModel"". Pick another name.

### 3. Data conversion

([docs section](https://pydantic.dev/docs/validation/latest/concepts/models/#data-conversion))

Pydantic may convert input so it fits the field's type; the docs say "cast". They call this "a deliberate decision of Pydantic" that "is frequently the most useful approach": numbers often arrive as strings in JSON, and tuples arrive where lists were expected. They also warn that "in some cases this may result in a loss of information". The output below includes one such case.

```python
Movie(title="Dune", year="2021", rating="8.5", tags=("sci-fi", "epic"))
```
```
year='2021'               -> 2021
rating='8.5'              -> 8.5
tags=('sci-fi', 'epic')   -> ['sci-fi', 'epic'] (a tuple became a list)
year=2021.0               -> 2021
rating=2**53 + 1          -> 9007199254740992.0 (input was 9007199254740993)
year=2021.5               -> refused: int_from_float
year='next year'          -> refused: int_parsing
title=42                  -> refused: string_type
```

- **Accepted:** `"2021"` → `2021`, `"8.5"` → `8.5`, `2021.0` → `2021`, and a tuple → a list.
- **Accepted, but information was lost:** a very large whole number given to a `float` field is **rounded without any error**. `9007199254740993` became `9007199254740992.0`, because a float can't store every big whole number exactly. That's the docs' "loss of information" warning in action. If precision like this matters, use strict mode (below) or a type that fits the data.
- **Refused:**
  - `2021.5` for an `int`, because converting would drop the `.5`;
  - `"next year"`, which isn't a number;
  - `42` for a `str` field. Pydantic does **not** turn numbers into text. This surprises people, so remember it.

Each refusal is a `ValidationError` whose error **type** (`int_from_float`, `int_parsing`, `string_type`) says exactly what went wrong. Module 2 covers reading these errors.

**Two notes from the docs:**
- **Strict mode** turns all of this off: values must already be exactly the declared type. Modules 3 and 4 show how to switch it on.
- **Use concrete types** like `list[str]` rather than abstract ones like `Sequence[str]`. Pydantic already converts a tuple to a list for you, so the abstract type rarely helps, and the docs note that abstract types can make validation slower.

The docs' own example: `a: int` given `3.000` becomes `3`, and `c: str` given `b'binary data'` (bytes) becomes the text `'binary data'`.

**C# comparison:** plain `System.Text.Json` throws on `"2021"` for an `int` property, unless you opt in to `JsonNumberHandling.AllowReadingFromString`. ASP.NET Core's "web defaults" switch that on for you, so in a web API quoted numbers are accepted. Pydantic's default is lenient like the web defaults, but it still refuses conversions like `2021.5` → `int` or `42` → `str`.

### 4. Extra data

([docs section](https://pydantic.dev/docs/validation/latest/concepts/models/#extra-data))

**Extra data** means keys in the input that don't match any field, like `director` below, which none of the movie models declare:

```python
data = {"title": "Dune", "year": 2021, "director": "Villeneuve"}
```

What happens depends on the model's **`extra`** setting, written in `model_config`:

```python
from pydantic import BaseModel, ConfigDict

class ForbidExtraMovie(BaseModel):
    model_config = ConfigDict(extra="forbid")   # the model's settings
    title: str
    year: int
```
```
extra='ignore' (default): {'title': 'Dune', 'year': 2021} | has .director? False
extra='forbid':           extra_forbidden at ('director',) | Extra inputs are not permitted
extra='allow':            {'title': 'Dune', 'year': 2021, 'director': 'Villeneuve'}
   allowed.model_extra:   {'director': 'Villeneuve'}
   allowed.director:      Villeneuve
```

| `extra=` | What happens to `director` |
|---|---|
| `"ignore"` **(default)** | Silently dropped. The model has no `director`. |
| `"forbid"` | A `ValidationError`, of type `extra_forbidden`, at location `('director',)`. |
| `"allow"` | Kept. It's readable as `allowed.director`, included in `model_dump()`, and listed in `model_extra`. |

- **`model_config = ConfigDict(...)`** is how you give a model settings. `model_config` is a special name Pydantic looks for, and `ConfigDict` is the type of its value. Module 4 covers the other settings.
- **Why "ignore" is a sensible default:** real API responses often carry fields you don't care about, and you usually don't want those to break your program. Use `"forbid"` when unexpected keys signal a bug, e.g. a typo in a config file. Compare Module 0 section 6: an unknown keyword to a plain function is an error, while a Pydantic model ignores it by default.
- **Per call:** the docs also note that the validation methods, e.g. `model_validate(data, extra="forbid")`, accept an `extra` argument that overrides the model's setting for that one call. Module 2 covers `model_validate`.
- **About `allowed.director`:** the code reads it with `getattr(allowed, "director")`. mypy only knows the declared fields, so `allowed.director` would be flagged as unknown, even though it works at runtime.

### 5. Nested models

A model can be the **type of another model's field**, which is how you describe data with structure inside it:

```python
class Person(BaseModel):
    name: str
    born: int | None = None

class Film(BaseModel):
    title: str
    director: Person          # one nested model
    cast: list[Person] = []   # a list of nested models
```

Give it nested input, such as dicts inside a dict from JSON:

```python
data = {
    "title": "Dune",
    "director": {"name": "Denis Villeneuve", "born": "1967"},
    "cast": [{"name": "Timothee Chalamet"}, {"name": "Zendaya", "born": 1996}],
}
film = Film.model_validate(data)
```
```
film.director: Person(name='Denis Villeneuve', born=1967)
type(film.cast[0]): Person | film.cast[1].born: 1996
film.model_dump(): {'title': 'Dune', 'director': {'name': 'Denis Villeneuve', 'born': 1967}, 'cast': [{'name': 'Timothee Chalamet', 'born': None}, {'name': 'Zendaya', 'born': 1996}]}
missing name in cast[1] -> missing at ('cast', 1, 'name')
```

- **Each inner dict became a real `Person`,** validated and converted by the same rules. `"1967"` became the int `1967` inside the nested model.
- **`model_dump()` goes all the way down,** turning the nested models back into nested dicts.
- **Errors carry their full location.** A missing name in the second cast member is reported at `('cast', 1, 'name')`: field `cast`, item `1` (counting from 0), field `name`. In a large JSON document, that path tells you exactly where the problem is.
- **About `model_validate(data)`:** it builds a model from a dict, as an alternative to `Film(**data)`. Module 2 compares the two.

(The docs' example uses models named `Foo`, `Bar` and `Spam`, where `Spam` has `foo: Foo` and `bars: list[Bar]`. It's the same idea.)

**C# comparison:** nested models are like a C# class with a property of another class type, or a `List<Person>`, deserialized from nested JSON. The difference is that every level is validated.

### Read later

These sections of the Models page are skipped for now:
- **Cyclic references** (under Nested models): models that refer to each other, e.g. `ModelA` with a `b: ModelB` field and `ModelB` with an `a: ModelA` field. [Models page](https://pydantic.dev/docs/validation/latest/concepts/models/)
- **Rebuilding model schema:** `model_rebuild()`, needed when a model refers to a type that isn't defined yet. [docs section](https://pydantic.dev/docs/validation/latest/concepts/models/#rebuilding-model-schema)

### Check yourself

[test_models_part1.py](test_models_part1.py) has 18 test functions. The comment above each names the section it checks. Predict each result, then run:

```powershell
uv run pytest applied/pydantic_deep_dive/m01_models_part1 -v
```

pytest reports **23 passed**, which is more than 18, because of one new pytest feature:

**`@pytest.mark.parametrize`** runs one test function several times with different data. In this example, the decorator (Module 0 section 10) lists four rows, so pytest runs the test four times and reports each run separately, e.g. `test_safe_conversions_happen[year-2021-2021]`:

```python
@pytest.mark.parametrize(
    ("field", "raw", "expected"),
    [
        ("year", "2021", 2021),
        ("year", 2021.0, 2021),
        ("rating", "8.5", 8.5),
        ("tags", ("sci-fi", "epic"), ["sci-fi", "epic"]),
    ],
)
def test_safe_conversions_happen(field, raw, expected): ...
```

**C# comparison:** this is xUnit's `[Theory]` with `[InlineData(...)]` rows.

The tests also use **`exc_info`** from `with pytest.raises(ValidationError) as exc_info:`. After the block, `exc_info.value` is the exception that was raised, so a test can check its details, e.g. `exc_info.value.errors()[0]["type"] == "missing"`.

### Recap

- A **model** is a class that **inherits from `BaseModel`** and lists its **fields as annotations**. `BaseModel` builds the validating `__init__`, the `repr`, `==`, and the `model_*` methods from them.
- **Validation** means: input goes in, and you get a guaranteed-valid instance or a `ValidationError`, never anything in between. The input itself isn't changed.
- Fields **without a default are required**; fields **with one are optional**. Models take **keyword arguments only**.
- Pydantic **converts** input where a conversion makes sense (`"2021"` → `2021`, a tuple → a list), and **refuses** others (`2021.5` → `int`, `42` → `str`). The docs warn that conversion can occasionally **lose information**, e.g. very large whole numbers rounded in a `float` field.
- Unknown keys are **ignored** by default. `model_config = ConfigDict(extra="forbid")` makes them an error, and `"allow"` keeps them.
- **Models nest.** Inner data is validated too, and errors report their full path.

**Next:** Module 2, Models part 2. It continues the same docs page: the three ways of validating data, reading `ValidationError` in detail, copying models, frozen models, and a few other sections.
