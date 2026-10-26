## Chapter 8: Type Hints in Functions

### The single most important fact about Python type hints: they are not enforced

This is the biggest conceptual gap from C#. In C#, the compiler *rejects* code that violates its type system — you cannot ship a build where an `int` parameter receives a `string`. In Python, type hints are **purely advisory** — the interpreter reads them, ignores them, and runs your code regardless of whether you lied.

```python
def greet(name: str) -> str:
    return f"Hello, {name}"

greet(42)   # runs FINE at runtime, returns "Hello, 42" -- Python never checked the hint at all
```

Nothing crashes. Nothing warns you, at runtime. The hint `name: str` is a promise made to *tools* — your IDE, and a separate static-analysis program like `mypy` or Pylance — not to the Python interpreter itself. This is called **gradual typing**: you can add hints incrementally, file by file, and the language behaves identically whether they're there or not.

### Why bother, if nothing enforces it?

- **Documentation that can't silently rot.** A comment saying "`name` should be a string" can go stale forever with no warning. A type hint gets checked by a tool every time you run that tool — if the code changes and the hint becomes wrong, something (eventually) tells you.
- **Catching real bugs before runtime.** This is exactly what Pylance's `"strict"` mode was flagging back when we set up the project — `reportUnknownParameterType` was complaining precisely because none of your functions had type hints yet, so Pylance couldn't verify anything about them.
- **IDE autocomplete and navigation** — your editor can only suggest `.something` completions on a variable if it knows (or can infer) its type.
- **The real payoff for where you're headed:** Pydantic and FastAPI both read your type hints **at runtime** and build real validation and documentation from them. This is the one major exception to "hints are ignored at runtime" — those specific libraries deliberately inspect your annotations and act on them. Chapter 5's `@dataclass` syntax, and this chapter's function hints, are both direct rehearsals for that.

### Basic syntax

```python
def add(a: int, b: int) -> int:
    return a + b
```

`param: Type` annotates a parameter; `-> Type` after the parentheses annotates the return value. You already saw the `name: type` half of this syntax in Chapter 5's dataclass fields — functions use the identical annotation style for parameters, plus the `->` arrow specifically for the return type.

### Collection types — modern syntax (Python 3.9+)

```python
def total(numbers: list[int]) -> int:
    return sum(numbers)

def lookup(table: dict[str, float]) -> float:
    return table["key"]
```

`list[int]` means "a list, where every element is an `int`." `dict[str, float]` means "a dict mapping `str` keys to `float` values." This directly parallels C# generics — `list[int]` reads almost like `List<int>`, `dict[str, float]` like `Dictionary<string, float>`. (Older Python code/tutorials import `List`, `Dict` from the `typing` module instead — `list[int]` is the modern replacement; you'll likely still see the old style in code you read.)

### `Optional`/`| None` — formalizing something you already know

```python
def find_user(user_id: int) -> str | None:
    ...   # returns a username, or None if not found
```

`str | None` means "either a `str`, or `None`" — the type-hint spelling of the truthiness/`None` concept from the very first syntax-foundations topic. (`Optional[str]`, from `typing`, is the older equivalent — `str | None` is the modern Python 3.10+ syntax and reads more naturally.) **C# comparison:** this maps almost exactly to C#'s nullable reference types — `string?` in modern C# is conceptually the same promise as `str | None` in Python.

This connects directly to a pattern you already wrote by hand in the mutable-default-argument fix:

```python
def add_item(item: str, basket: list[str] | None = None) -> list[str]:
    if basket is None:
        basket = []
    basket.append(item)
    return basket
```

That's literally `add_item_fixed` from the Chapter 6 exercises, now with proper type hints — the annotation `list[str] | None = None` documents exactly *why* `None` is being used as a sentinel, which the earlier unannotated version left implicit.

### `Any` — the deliberate escape hatch

```python
def process(data: Any) -> Any:
    ...
```

`Any` tells the type checker "stop checking this — could be anything." Useful when you genuinely don't know/care about the type yet, or are interfacing with something too dynamic to annotate meaningfully — but overusing it defeats the entire purpose of adding hints in the first place.

### A brief heads-up: duck typing vs. structural typing

Python has always favored **duck typing** — "if it quacks like a duck" — over requiring explicit inheritance (unlike C#, where implementing an interface is usually required to satisfy it). The typing system has a tool for expressing this formally — `typing.Protocol`, which lets you describe "any object with *this shape*" without requiring inheritance from anything. We'll cover it properly in Chapter 13 (Interfaces, Protocols, and ABCs), which is its real home — just worth knowing the name now, since you'll see `Protocol` show up in type-hinted code before then.

### Putting this to practical use: `mypy`

Per the original plan, this chapter's real exercise is running `mypy` against earlier Part I code and making it pass cleanly — which also means it's time to flip the project's Pylance setting back from `"basic"` to `"strict"`, as planned back at Chapter 5, now that the tools exist to satisfy it.
