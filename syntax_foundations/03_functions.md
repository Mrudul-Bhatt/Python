# 3. Functions: def, defaults, *args/**kwargs, return, no overloading

Part of the "0.5 Python Syntax Foundations" crash course in [03_PYTHON_PHASE_PLAN.md](../PLANNING_DOCS/03_PYTHON_PHASE_PLAN.md).

## Defining a function

```python
def greet(name):
    return f"Hello, {name}!"
```

vs C#:
```csharp
string Greet(string name) {
    return $"Hello, {name}!";
}
```

No return-type annotation is required (optional type hints come in Fluent Python Ch. 8). No access modifiers either — a module-level function is just... there. Convention: a leading underscore like `_helper()` signals "internal use only," but it's not enforced by the language, just a convention.

## Default argument values

```python
def greet(name, greeting="Hello"):
    return f"{greeting}, {name}!"

greet("Alice")                  # "Hello, Alice!"
greet("Alice", greeting="Hi")   # "Hi, Alice!"
```

Similar to C#'s optional parameters, but Python's defaults are evaluated **once**, at function-definition time — not per call. That's a classic gotcha with mutable defaults:

```python
def add_item(item, basket=[]):   # DON'T DO THIS
    basket.append(item)
    return basket
```

The same list object gets reused across every call, since the default was created once, not fresh each time. Fix with a `None` sentinel:

```python
def add_item(item, basket=None):
    if basket is None:
        basket = []
    basket.append(item)
    return basket
```

## No method overloading

C# lets you define multiple methods with the same name and different parameter signatures. Python doesn't — defining `def foo(a, b)` and later `def foo(a, b, c)` in the same scope just **replaces** the first one. Default args and `*args`/`**kwargs` are how Python covers what overloading does in C#.

## `*args` — variadic positional arguments

Closest C# equivalent: the `params` keyword.

```python
def total(*numbers):
    return sum(numbers)

total(1, 2, 3)     # 6 — numbers is the tuple (1, 2, 3)
```

## `**kwargs` — variadic keyword arguments

No real C# equivalent (closest: passing a `Dictionary<string, object>`).

```python
def describe(**attributes):
    for key, value in attributes.items():
        print(f"{key}: {value}")

describe(name="Alice", age=30)   # name: Alice \n age: 30
```

## Combining them — order matters

```python
def example(a, b, *args, c=10, **kwargs):
    ...
```
Order is: positional params → `*args` → keyword-only params (can have defaults) → `**kwargs`.

## Returning values — tuples give "multiple return values" for free

C# needs `out` params or a tuple type for multiple returns. Python just returns a tuple implicitly:

```python
def divide(a, b):
    return a // b, a % b     # returns the tuple (quotient, remainder)

q, r = divide(17, 5)          # unpacking — q=3, r=2
```

## No explicit `return` → returns `None`

If a function falls off the end without hitting `return`, it returns `None` implicitly — similar in spirit to a C# `void` method, except Python always "returns something," even if that something is `None`.

## Docstrings vs XML doc comments

```python
def greet(name):
    """Return a greeting for the given name."""
    return f"Hello, {name}!"
```

A triple-quoted string right after `def` — accessible at runtime via `greet.__doc__`, and shown by `help(greet)`. Loosely like C#'s `/// <summary>`, except it's a real string object at runtime, not just a comment stripped at compile time.

## Exercise

Write `summarize(*numbers, **options)` that computes the sum and average of the positional numbers, optionally accepting a keyword `precision` to round the average. Then deliberately write a function with a mutable default argument to see the gotcha happen, and fix it with the `None`-sentinel pattern.
