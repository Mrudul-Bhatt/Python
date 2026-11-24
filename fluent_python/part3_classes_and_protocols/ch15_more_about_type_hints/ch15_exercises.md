# Ch15 — Explanation of `ch15_exercises.py`

Companion notes to [ch15_exercises.py](ch15_exercises.py) (Fluent Python Part III, Chapter 15 exercises). See [ch15_more_about_type_hints.md](ch15_more_about_type_hints.md) for the chapter lesson these build on. As the file's own docstring notes: every exercise here demonstrates *runtime* behavior — the actual type-safety payoff of these hints only shows up when a static checker like mypy reads the code, not from anything Python itself enforces while running.

## Exercise 1 — `TypeVar`: same type in, same type out

```python
T = TypeVar("T")

def first(items: list[T]) -> T:
    return items[0]
```

`first(ints)` returns `10` (an `int`); `first(strs)` returns `"a"` (a `str`) — unsurprising at runtime, since `items[0]` just returns whatever's actually there regardless of any hint. The real point `TypeVar` makes is for a *type checker reading the source*: without `T`, the signature would have to say `list -> Any`, losing the fact that the return type always matches whatever was inside the input list. With `T`, mypy knows `first(ints)` specifically returns `int` and `first(strs)` specifically returns `str`, from one single function definition — the *relationship* between input and output is what's being expressed, not just "some object."

## Exercise 2 — `Generic[T]`: a reusable, type-parameterized `Stack`

```python
class Stack(Generic[T]):
    def __init__(self) -> None:
        self.items: list[T] = []
```

```python
int_stack: Stack[int] = Stack()
str_stack: Stack[str] = Stack()
```

Both stacks are built from the exact same `Stack` class — `Stack[int]` and `Stack[str]` are not two different classes, they're the same class annotated two different ways for the type checker's benefit. At runtime, `Stack()` behaves identically regardless of what (if anything) was written in brackets beforehand.

```python
also_int_stack = Stack[int]()
```

This line proves `Stack[int]` is actually a real, usable value at runtime too — not just hint-only syntax. Subscripting a `Generic` class produces a "generic alias" object that remains callable; calling it constructs a perfectly ordinary `Stack` instance, with the `[int]` portion having zero effect on what actually happens — it's informational only, for tools, same as every hint since Chapter 8.

## Exercise 3 — bounded `TypeVar`

```python
NumT = TypeVar("NumT", bound=Number)

def largest(items: list[NumT]) -> NumT:
    return max(items)
```

`largest([3, 1, 4, 1, 5])` and `largest([2.5, 9.9, 1.1])` both work exactly as expected — `max()` doesn't care about the hint at all, it just compares whatever's actually in the list. The deliberately "wrong" call, `largest(["a", "b"])`, **also runs successfully** and returns `"b"` — because `str` objects support `<` comparison (alphabetical ordering) just fine, so `max()` has no problem with it at runtime. This is exactly the gap the `bound=Number` hint is meant to close *statically*: mypy would flag `largest(["a", "b"])` as invalid, since `str` isn't a `Number`, even though nothing about running the code actually fails. The hint exists to catch a *semantic* mistake (this function was meant for numbers) that Python's own runtime has no way to know or care about.

## Exercise 4 — `typing.Self`: chainable builder methods

```python
class Builder:
    def add(self, part: str) -> Self:
        self.parts.append(part)
        return self

class LoudBuilder(Builder):
    def add(self, part: str) -> Self:
        return super().add(part.upper())
```

`Builder().add("hello").add("world").build()` chains correctly because every `.add()` call returns `self`, letting the next `.add()` be called right on the result — ordinary method chaining, nothing `Self`-specific about *that* part. `LoudBuilder().add(...)` calls its own overridden `add`, which uppercases the text and delegates to `Builder.add` via `super()` (Chapter 14) — the returned object actually *is* a `LoudBuilder` instance at runtime regardless of any hint, which is why the chain keeps working. What `-> Self` specifically adds is for the type checker: it tells mypy "whatever class actually called this method is what gets returned," so a checker analyzing `LoudBuilder().add("x")` knows the result is a `LoudBuilder` (with `LoudBuilder`'s own methods available for further chaining), not narrowly just a `Builder`.

## Exercise 5 — `@overload`: one real implementation, multiple type-checked shapes

```python
@overload
def process(value: int) -> str: ...
@overload
def process(value: str) -> list[str]: ...
def process(value):
    if isinstance(value, int):
        return str(value)
    return list(value)
```

`process(5)` returns `"5"` (a `str`); `process("abc")` returns `['a', 'b', 'c']` (a `list`). Both calls run the *same* final, undecorated `process` function — the two `@overload`-decorated stub versions above it are never actually executed at all; Python essentially discards them at runtime, keeping only the last definition of the name `process`. Their entire purpose is to tell a type checker "here are the only valid (argument type, return type) pairings for this function" — something a single signature like `def process(value: int | str) -> str | list[str]` could only express loosely (it wouldn't know that an `int` input specifically guarantees a `str` output, not `str | list[str]`).

## `main()`

Calls the five exercise functions in order with separating headers/blank lines — nothing new syntactically.
