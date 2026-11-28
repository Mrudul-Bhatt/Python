# 1. Variables, basic types, truthiness, and `None`

Part of the "0.5 Python Syntax Foundations" crash course in [03_PYTHON_PHASE_PLAN.md](../PLANNING_DOCS/03_PYTHON_PHASE_PLAN.md), done before Fluent Python Chapter 1 since that book assumes you already know basic Python syntax.

## Variables — no declarations, no static types

In C# you write `int x = 5;`. In Python you just write `x = 5`. There's no `int`/`var`/type keyword — the name `x` is just a label pointing at an object; it can point at an `int` now and a `str` later (Python won't stop you, though it's bad style to reuse a name for a different kind of thing).

```python
x = 5          # x is an int — but this isn't declared, it's just inferred at runtime
x = "hello"    # legal: x now refers to a string. No type was ever "locked in".
```

## Basic built-in types

The ones you'll see constantly:

| Python | C# rough equivalent | Notes |
|---|---|---|
| `int` | `int` / `long` | No overflow, arbitrary precision — `2**100` just works |
| `float` | `double` | No `float` vs `double` distinction |
| `str` | `string` | Always immutable, like C# strings |
| `bool` | `bool` | Values are `True`/`False` — capitalized, not lowercase |
| `None` | `null` | The "nothing here" value — see below |

## Truthiness

This one genuinely doesn't exist in C#. In an `if` condition, Python doesn't require a `bool`. It asks "is this value truthy or falsy?" Falsy values are: `False`, `None`, `0`, `0.0`, `""` (empty string), `[]`, `{}`, `()` — basically anything "empty" or zero-like. Everything else is truthy.

```python
name = ""
if name:
    print("has a name")
else:
    print("empty")        # this runs — "" is falsy

items = [1, 2, 3]
if items:
    print("non-empty list")   # this runs — non-empty list is truthy
```

This is why `__bool__` (from the `Vector` example in Fluent Python Ch. 1) matters — it hooks into exactly this truthiness mechanism for custom objects.

## `None` vs `null`

`None` is Python's only "no value" singleton (there's no separate "null reference" per type — one `None` for everything). Comparisons: always use `is None` / `is not None`, not `== None`.

```python
result = None
if result is None:
    print("nothing yet")
```

Why `is` and not `==`? `is` checks identity (same object in memory — like C#'s `ReferenceEquals`), `==` checks equality (calls `__eq__`). Since there's only ever one `None` object, `is None` is both correct and faster, and it's the idiomatic convention.

## Exercise

In a Python REPL (`python3`, or `uv run python` in the project) or a scratch `.py` file: assign a few variables of different types to the same name, print `type(x)` after each reassignment, and check truthiness of `0`, `""`, `[]`, and `None` with `if`/`else`.
