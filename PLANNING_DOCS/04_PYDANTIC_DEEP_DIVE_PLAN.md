# Pydantic Deep Dive Plan (Applied capstone, part 1)

## Context

Fluent Python Ch1–24 is finished. The next open item in [03_PYTHON_PHASE_PLAN.md](03_PYTHON_PHASE_PLAN.md) is the Applied capstone:

> Pydantic deep dive: Models, Validators, Settings sections — build on the Ch 5 dataclass comparison

[02_Plan.txt](02_Plan.txt) says Pydantic is central to the LLM phase that follows. The FastAPI tutorial comes after this and reuses these models.

**Why this is the revised version.** The first version of this plan started straight in on features and edge cases. It never explained what `BaseModel` or `Field()` are, which doesn't work for someone new to Python. This version is written for a **Python beginner** coming from C#/.NET. It follows the **official Pydantic docs** ([pydantic.dev/docs/validation/latest](https://pydantic.dev/docs/validation/latest/)) page by page, so each module can be read side by side with the docs: same pages, same section headings, same order. Every term is explained before it's used.

## Decisions

- **Module 0 first:** a Python refresher covering the Python that Pydantic relies on, plus pytest from zero.
- **Pages:** Models, Fields, Configuration, Serialization, Validators, Settings Management, taught in the order of the docs sidebar.
- **Depth:** core sections only, in the docs' order. Each module ends with a "Read later" list of the advanced sections it skips, with links.
- **Exercises:** docs-style runnable examples for every section, with their real output shown in the lesson, then a short check-yourself pytest file at the end of the module.
- **Pace:** one module at a time, each reviewed before the next starts.

## Layout

```
applied/pydantic_deep_dive/
  m00_python_refresher/     m00_python_refresher.md, refresher_examples.py, test_refresher.py
  m01_models_part1/         m01_models_part1.md, models_part1_examples.py, test_models_part1.py
  m02_models_part2/         ...models_part2_examples.py, test_models_part2.py
  m03_fields/               ...fields_examples.py, test_fields.py
  m04_configuration/        ...configuration_examples.py, test_configuration.py
  m05_serialization/        ...serialization_examples.py, test_serialization.py
  m06_validators/           ...validators_examples.py, test_validators.py
  m07_settings/             ...settings_examples.py, test_settings.py
```

Folders have no `__init__.py`, and every `.py` file name is unique in the repo, because pytest's default import mode needs both.

## What every module looks like

**Lesson (`mNN_<name>.md`):**
1. **Header:** a link to the matching docs page, then "What you'll learn".
2. **New words:** a short glossary, with each new term explained in one plain sentence before it's used.
3. **Sections:** one per core docs section, using the **docs' heading text**. Each contains:
   - what it is and why it exists;
   - a minimal example;
   - the real printed output from running the examples file;
   - an explanation of anything new;
   - a common mistake where there is one.
4. **C# comparisons:** short callouts.
5. **Closing sections:** "Read later", "Check yourself", and a recap.

**Examples file (`<name>_examples.py`):** one function per docs section. `main()` runs them in order with a header for each. The code is type-hinted, mypy-clean, and commented for a beginner.

**Check-yourself tests (`test_<name>.py`):** about 8–15 small tests, each starting with a comment naming the lesson section it checks.

## Modules

### M0 — Python refresher (the Python that Pydantic relies on)
- **The problem Pydantic solves:** outside data can't be trusted, and type hints aren't checked at runtime.
- **Classes:** class versus instance, attributes, `__init__` and `self`.
- **Inheritance:** `class Movie(BaseModel)`, and class-level annotations without a value.
- **Type hints:** `int`, `str`, `list[str]`, `dict[str, int]`, `X | None`.
- **Function calls:** keyword arguments and `**data` unpacking. Plus dicts and JSON.
- **Exceptions:** `try`/`except`, raising, reading a traceback.
- **Calling styles:** methods versus classmethods, and what a decorator is.
- **pytest from zero.**

### M1 — Models, part 1 (docs: Models)
- **Intro ("Validation — a deliberate misnomer"):** what validation means in Pydantic.
- **Basic model usage:** what `BaseModel` is, plus **Model methods and properties**.
- **Data conversion:** lax conversion.
- **Extra data:** what happens to unknown keys.
- **Nested models.**
- **Read later:** Cyclic references, Rebuilding model schema.

### M2 — Models, part 2 (docs: Models, continued)
- **Validating data:** `model_validate`, `model_validate_json`, `model_validate_strings`.
- **Error handling:** `ValidationError` and `.errors()`.
- **Model copy:** `model_copy`.
- **Faux immutability:** `frozen=True`.
- **Automatically excluded attributes:** class variables, private attributes.
- **Field ordering.**
- **Read later:** models without validation, custom `__init__`, arbitrary class instances, generic models, dynamic model creation, RootModel, abstract base classes, model signature, structural pattern matching.

### M3 — Fields (docs: Fields)
- **Overview:** what `Field()` is.
- **The annotated pattern.**
- **Inspecting model fields.**
- **Default values.**
- **Validate default values**, and **Mutable default values**.
- **Field aliases.**
- **Field constraints.**
- **Strict fields.**
- **Field Representation.**
- **Immutability.**
- **Excluding fields.**
- **Customizing JSON Schema:** `description`, `title` and `examples` only.
- **The computed_field decorator.**
- **Read later:** Dataclass fields, Discriminator, Deprecated fields.

### M4 — Configuration (docs: Configuration)
- **Configuration on Pydantic models:** `model_config = ConfigDict(...)`, and the most-used options: `extra`, `frozen`, `strict`, `validate_assignment`, `str_strip_whitespace`, `alias_generator`, populate-by-name.
- **Change behaviour globally.**
- **Configuration propagation.**
- **Read later:** configuration on dataclasses, `TypeAdapter`, other types, `@validate_call`, and plugin settings.

### M5 — Serialization (docs: Serialization)
- **Serializing data:** Python mode and JSON mode.
- **Iterating over models.**
- **Serializers:** field and model serializers.
- **Field inclusion and exclusion.**
- **Read later:** pickling, serialization info and context, serializing subclasses, `SerializeAsAny`.

### M6 — Validators (docs: Validators)
- **Field validators:** after and before, and which validator pattern to use.
- **Model validators.**
- **Raising validation errors.**
- **Validation info:** validation data.
- **Ordering of validators.**
- **Read later:** validation context, special types, JSON Schema and field validators, plain and wrap validators in depth.

### M7 — Settings Management (docs: Settings Management)
- **Installation and usage.**
- **Validation of default values.**
- **Environment variable names.**
- **Parsing environment variable values.**
- **Dotenv (.env) support.**
- **Field value priority.**
- **`SecretStr` for API keys.**
- **Read later:** CLI support, secrets directories, cloud secret stores, custom sources, reloading, caching, async.

## Setup (done)

- **Pydantic:** 2.14.4 was installed with `uv add pydantic --system-certs`. `--system-certs` is needed on networks with TLS inspection; without it uv fails with `UnknownIssuer`.
- **`pyproject.toml`:** has `[tool.mypy] plugins = ["pydantic.mypy"]` and `[tool.pytest.ini_options] testpaths = ["tests", "applied"]`.
- **pydantic-settings:** installed in M7.

## Verification (per module)

- **Examples:** the examples file runs, and every output block in the lesson matches that run.
- **pytest:** `uv run pytest applied/pydantic_deep_dive/<module> -v` and `uv run pytest` both pass.
- **mypy:** `uv run mypy --warn-unused-ignores applied/pydantic_deep_dive/<module>` reports no issues.
- **Docs match:** each lesson heading matches the docs page's heading text.

## Out of scope

- **Other docs pages:** JSON Schema, JSON, Types (except `SecretStr`), Unions, Alias (beyond Fields' aliases), Dataclasses, the Strict Mode page, Type Adapter. Structured LLM output waits for the LLM phase.
- **FastAPI:** the next capstone item.

## Planning-docs housekeeping (done when this plan was adopted)

The files in `PLANNING_DOCS/` were numbered broad to specific:

| Old name | New name |
|---|---|
| `AI_Engineer_Career_Switch_Plan.md` | `01_AI_Engineer_Career_Switch_Plan.md` |
| `Plan.txt` | `02_Plan.txt` |
| `PYTHON_PHASE_PLAN.md` | `03_PYTHON_PHASE_PLAN.md` |
| *(new)* | `04_PYDANTIC_DEEP_DIVE_PLAN.md` |

Links in `03_PYTHON_PHASE_PLAN.md`, `syntax_foundations/*.md`, `ch01_exercises.py` and the Ch19 and Ch21 lessons were updated to the new names.
