# Ch09 — Explanation of `ch09_exercises.py`

Companion notes to [ch09_exercises.py](ch09_exercises.py) (Fluent Python Part II, Chapter 9 exercises). See [ch09_decorators_and_closures.md](ch09_decorators_and_closures.md) for the chapter lesson these build on.

## Exercise 1 — the core mechanical equivalence

```python
def deco(func):
    def inner():
        return f"inner() replacing {func.__name__}()"
    return inner

@deco
def target_decorated():
    return "original target_decorated()"

def target_manual():
    return "original target_manual()"
target_manual = deco(target_manual)
```

`@deco` above `target_decorated` and the explicit `target_manual = deco(target_manual)` line do the *exact same thing* — both end up with the name pointing at `inner`, not at the original function body. Calling either one returns `inner`'s message, never the original function's own return value, which is why both prints show `"inner() replacing ..."` rather than `"original ..."`.

## Exercise 2 — decorators run at definition time, not call time

```python
def announce(func):
    print(f"  (decorating {func.__name__} now, at definition time)")

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        print(f"  (calling {func.__name__} now, at call time)")
        return func(*args, **kwargs)

    return wrapper

@announce
def alpha():
    return "alpha ran"
```

The `print(...)` directly inside `announce` (outside `wrapper`) runs the moment Python reads the `@announce` line — which happens while the *module itself* is being loaded, long before `main()` or `exercise_2()` ever starts. That's exactly why `"(decorating alpha now...)"` and `"(decorating beta now...)"` appeared at the very top of the program's output, ahead of even `--- Exercise 1 ---`. The *other* print, inside `wrapper`, only runs when `alpha()`/`beta()` are actually called later — which is why those two messages appear only once `exercise_2()` calls them.

## Exercise 3 — `*args`/`**kwargs` + `functools.wraps`

```python
def trace(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)
        print(f"  Calling {func.__name__}{args!r} -> {result!r}")
        return result
    return wrapper
```

The same `trace` decorator was applied to `add(a, b)` and `shout(text)` — two functions with genuinely different signatures. `wrapper(*args, **kwargs)` doesn't care what they are; it just collects whatever was passed and forwards it straight through via `func(*args, **kwargs)`. This is why one decorator definition works on both without modification.

```python
print(add.__name__)       # 'add'
print(whisper.__name__)    # 'wrapper'  -- no functools.wraps was used here
```

`add` was decorated with `@trace` (which uses `functools.wraps`), so `add.__name__` correctly still reads `"add"`. `whisper` was decorated with `@trace_no_wraps`, which has no such copying step — so `whisper` is, as far as introspection is concerned, indistinguishable from a generic function named `wrapper`. Concrete proof of exactly what `functools.wraps` is protecting against.

## Exercise 4 — closures vs. a stateful class, same behavior two ways

```python
def make_averager():
    values = []
    def averager(new_value):
        values.append(new_value)
        return sum(values) / len(values)
    return averager
```

```python
class Averager:
    def __init__(self):
        self.values = []
    def __call__(self, new_value):
        self.values.append(new_value)
        return sum(self.values) / len(self.values)
```

Feeding both the identical sequence `[10, 20, 30, 40]` produces identical running averages at every step (`10.0, 15.0, 20.0, 25.0`), confirmed by the `match: True` on every line. The closure's `values` list and the class's `self.values` list are solving the exact same problem — "remember accumulated state across repeated calls" — through two different mechanisms: a captured free variable vs. an instance attribute.

## Exercise 5 — the `nonlocal` gotcha, demonstrated

```python
def make_broken_counter():
    count = 0
    def counter():
        count += 1   # no `nonlocal`
        return count
    return counter
```

```
cannot access local variable 'count' where it is not associated with a value
```

Because `count += 1` assigns to `count`, Python treats `count` as local to `counter()` for its *entire* body — including the read of `count` on the right-hand side of `+=`, which happens *before* any local `count` has ever been given a value inside this function. Adding `nonlocal count` tells Python "don't treat this as a new local — this name belongs to the enclosing `make_counter` scope," which is exactly what `make_counter`'s working version does, correctly producing `1, 2, 3` on successive calls.

## Exercise 6 — parameterized decorators, and the `@dataclass(frozen=True)` payoff

```python
def repeat(times):
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            results = []
            for _ in range(times):
                results.append(func(*args, **kwargs))
            return results
        return wrapper
    return decorator

@repeat(3)
def greet():
    call_log.append("greet ran")
    return "Hi!"
```

`@repeat(3)` first calls `repeat(3)`, which returns `decorator` — *then* `decorator` gets applied to `greet`, following the exact two-step process from Exercise 1, just with an extra function call up front. `call_log` ending up with three `"greet ran"` entries (instead of inspecting the return value, which would only show the *last* call if you weren't careful) is direct proof `greet` really executed three separate times, not once with a tripled return value.

```python
maybe_decorator = dataclass(frozen=True)
print(type(maybe_decorator))       # <class 'function'>
print(callable(maybe_decorator))    # True
```

This empirically confirms the Chapter 5 connection: `dataclass(frozen=True)` is nothing more than an ordinary function call, and what it *returns* is itself a plain callable (a function) — a decorator, built on the fly, ready to be applied to whatever class sits below it. Mechanically identical to what `repeat(3)` just demonstrated, only decorating a class instead of a function.

## `main()`

Calls the six exercise functions in order with separating headers/blank lines — nothing new syntactically.
