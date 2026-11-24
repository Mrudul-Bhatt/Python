## Chapter 15: More About Type Hints

This chapter covers generics — and this is the chapter where your C# background maps almost perfectly onto a Python concept, since C#'s `List<T>`/`Stack<T>`/`class Box<T>` generics are essentially the same idea as what's covered here. The big asterisk, as always since Chapter 8: Python's version is still just a hint, checked by tools, never enforced by the interpreter.

### `TypeVar` — expressing "same type in, same type out"

```python
from typing import TypeVar

T = TypeVar("T")

def first(items: list[T]) -> T:
    return items[0]
```

Plain hints like `def first(items: list) -> Any` would lose the *relationship* between input and output — a type checker would have no idea what `first([1, 2, 3])` returns, beyond "something." `TypeVar` fixes this: `T` is a placeholder that gets "filled in" per call-site. A checker seeing `first([1, 2, 3])` infers `T = int`, so the return type is known to be `int`; `first(["a", "b"])` infers `T = str`. The letter `T` is just a convention (short for "type"), not special syntax.

**C# comparison — this is a near 1:1 mapping:** `TypeVar` plays exactly the role of a C# generic type parameter: `def first(items: list[T]) -> T` is conceptually identical to `T First<T>(List<T> items)`. The difference, as always, is enforcement — C#'s compiler *requires* this to hold; Python's version is purely advisory to `mypy`/Pyright.

### `Generic[T]` — building your own generic class

```python
from typing import Generic, TypeVar

T = TypeVar("T")

class Stack(Generic[T]):
    def __init__(self) -> None:
        self.items: list[T] = []

    def push(self, item: T) -> None:
        self.items.append(item)

    def pop(self) -> T:
        return self.items.pop()
```

`Stack(Generic[T])` declares `Stack` as parameterized over some type `T`. `Stack[int]()` and `Stack[str]()` are then understood by a type checker as "a stack that only holds `int`s" vs. "only `str`s" — directly parallel to C#'s `Stack<int>` vs. `Stack<string>`. (Python 3.12+ has newer, more concise native syntax for this — `class Stack[T]:` directly, no `Generic`/`TypeVar` import needed — but the `Generic`/`TypeVar` form shown here remains extremely common and is what you'll see in most existing code.)

### Bounded and constrained `TypeVar`s — restricting what `T` can be

```python
from numbers import Number

NumT = TypeVar("NumT", bound=Number)     # T must be a Number OR a subclass of it

StrOrInt = TypeVar("StrOrInt", str, int)  # T must be EXACTLY str or EXACTLY int, nothing else
```

`bound=` is the more common form — "any type, as long as it's this class or a subclass" (C# equivalent: `where T : SomeBaseClass`). A constrained `TypeVar` (listing specific types directly) is narrower — only those exact types qualify, no subclassing relationship implied.

### `typing.Self` — tying back to Chapter 11's `cls` pattern

```python
from typing import Self

class Builder:
    def set_name(self, name: str) -> Self:
        self.name = name
        return self
```

`Self` means "returns an instance of whatever class this method is actually called on" — the type-hint-level version of the same idea behind `@classmethod` + `cls` from Chapter 11 (and `cls(...)` in `__getitem__`/`from_string` from Chapters 11-12). If `Builder` is subclassed, a type checker understands the subclass's `set_name` still returns *that subclass*, not hardcoded `Builder`.

### Brief mentions: `@overload` and variance

`@typing.overload` lets you describe a function whose return type depends on which *type* of argument was passed (e.g., returning `int` for an `int` input but `str` for a `str` input) — written as multiple stub signatures followed by one real implementation. You'll see this in library code (including parts of the standard library and Pydantic) more often than you'll write it yourself early on.

**Variance** (`covariant=True`/`contravariant=True` on a `TypeVar`) governs whether `Container[Dog]` can be safely treated as a `Container[Animal]` — a genuinely advanced topic mostly relevant when designing generic library APIs. Worth recognizing the terms if you see them; not essential to produce yourself at this stage.
