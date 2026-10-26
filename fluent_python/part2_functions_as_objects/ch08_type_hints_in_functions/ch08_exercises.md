# Ch08 — Explanation of `ch08_exercises.py`

Companion notes to [ch08_exercises.py](ch08_exercises.py) (Fluent Python Part II, Chapter 8 exercises). See [ch08_type_hints_in_functions.md](ch08_type_hints_in_functions.md) for the chapter lesson these build on.

## Exercise 1 — proving hints aren't enforced at runtime

```python
def add(a: int, b: int) -> int:
    return a + b

add(2, 3)         # 5 -- used as intended
add("2", "3")      # "23"
```

`+` on two strings means concatenation, not addition — `"2" + "3"` is `"23"`. Python never looked at the `a: int, b: int` hints before running `a + b`; it just ran whatever operation `+` means for the actual objects it was given at that moment. The function's `-> int` promise is also broken here — the real return value is a `str` — and still nothing raises. This is the concrete proof that type hints are read by tools, not enforced by the interpreter.

## Exercise 2 — basic annotation syntax practice

```python
def square(n: int) -> int:
    return n * n

def shout(text: str) -> str:
    return text.upper() + "!"
```

Nothing new mechanically — these are ordinary functions that happen to be annotated, called with values that actually match their hints, which is why both behave exactly as expected.

## Exercise 3 — collection type hints

```python
def total(numbers: list[int]) -> int:
    return sum(numbers)

def lookup(table: dict[str, float], key: str) -> float:
    return table[key]
```

`list[int]` and `dict[str, float]` describe the *shape* of the expected argument — a list of ints, a dict from strings to floats — the same subscription syntax used for Chapter 5's dataclass-style annotations, just applied to function parameters here. `sum(numbers)` and `table[key]` are themselves nothing new — plain built-in operations — the hints just document what's expected to flow into them.

## Exercise 4 — `Optional`/`| None`, and the typed mutable-default fix

```python
def find_user(user_id: int, users: dict[int, str]) -> str | None:
    return users.get(user_id)
```

`.get(user_id)` returns the matching value, or `None` automatically if `user_id` isn't a key — no `try`/`except KeyError` needed (this is `dict.get`'s own built-in default-to-`None` behavior from the dictionaries chapter). The return hint `str | None` documents that `None` is a legitimate, expected outcome here, not a bug.

```python
def add_item(item: str, basket: list[str] | None = None) -> list[str]:
    if basket is None:
        basket = []
    basket.append(item)
    return basket
```

This is word-for-word the `None`-sentinel fix from the Chapter 6 exercises (`add_item_fixed`), with hints added. `basket: list[str] | None = None` now makes explicit, right in the signature, exactly what the earlier unannotated version left for a reader to infer: the parameter accepts either a real list of strings or `None`, and `None` specifically signals "no caller-supplied list, make a fresh one." Calling it twice still produces two independent lists (`['apple']` and `['banana']`) for the same reason it did back in Chapter 6 — the fix itself hasn't changed, only its documentation has.

## Exercise 5 — `Any` as a deliberate escape hatch

```python
def process(data: Any) -> Any:
    return data
```

`Any` is why `process(42)`, `process("hello")`, and `process([1, 2, 3])` all "work" without complaint from a type checker's perspective — `Any` explicitly tells the checker "don't verify this parameter or return value at all." At runtime this makes no difference whatsoever (nothing was ever enforced anyway, per Exercise 1) — the entire effect of `Any` is on static analysis tools like `mypy`/Pylance, telling them to stay silent here rather than flag a real type mismatch.

## `main()`

Calls the five exercise functions in order with separating headers/blank lines — nothing new syntactically.
