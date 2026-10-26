## Chapter 9: Decorators and Closures

This chapter finally explains `@dataclass` from Chapter 5, which we used practically without understanding the mechanism. It's also where `*args`/`**kwargs` (functions topic) and the `Averager` callable class (Chapter 7) both get reused for a real purpose.

### Decorators 101: the core mechanical equivalence

A decorator is **not special syntax with hidden magic** — it's just a callable that takes a function and returns a callable to replace it. This:

```python
@my_decorator
def target():
    print("running target")
```

is **exactly** equivalent to this:

```python
def target():
    print("running target")

target = my_decorator(target)   # rebind the name `target` to whatever my_decorator returns
```

That's the entire mechanism. `@` is sugar for "call this function on the thing below it, and rebind the name to the result."

### Proof: a decorator can completely replace the function

```python
def deco(func):
    def inner():
        print("running inner()")
    return inner

@deco
def target():
    print("running target()")

target()   # prints "running inner()" -- NOT "running target()"!
```

After decoration, the name `target` no longer refers to the original function **at all** — it refers to `inner`. The original `target` function still technically exists in memory (captured inside `deco`'s scope), but nothing outside `deco` can reach it anymore by that name.

### When decorators actually run — a common misconception

Decorators execute **immediately when the module is loaded** (at the moment Python reads the `@decorator` line, i.e. "import time" / definition time) — not when the decorated function is later *called*. This matters: if a decorator prints something, that print happens once, when the file is first imported, regardless of whether the decorated function is ever actually called afterward.

### A realistic decorator: wrapping, not replacing

Most real decorators call the original function and add behavior around it, rather than discarding it entirely:

```python
import functools

def trace(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        print(f"Calling {func.__name__}{args!r}")
        result = func(*args, **kwargs)
        print(f"{func.__name__} returned {result!r}")
        return result
    return wrapper

@trace
def add(a, b):
    return a + b

add(2, 3)
# Calling add(2, 3)
# add returned 5
```

`*args, **kwargs` in `wrapper` — directly reusing the variadic-parameters concept from the functions topic — is what lets `wrapper` accept **any** signature, forwarding whatever it received straight through to `func`. This is why decorators can be written once and applied to functions with completely different parameter lists.

### `functools.wraps` — fixing an identity problem

Without `@functools.wraps(func)` on `wrapper`, the decorated `add` would end up with `add.__name__ == "wrapper"` and lose its original docstring — because `add` now literally *is* the `wrapper` function object, and `wrapper` has its own `__name__`/`__doc__`. `functools.wraps(func)` is itself a (parameterized) decorator that copies `func`'s identity metadata onto `wrapper`, so introspection, debugging, and `help()` still show `add`, not `wrapper`.

### Closures — the mechanism that makes stateful wrappers possible

A **closure** is a function that remembers values from the scope it was defined in, even after that enclosing scope has finished running. This is literally what made `wrapper` work above (it still has access to `func` after `trace` has returned), and it's an alternative to Chapter 7's `Averager` class:

```python
def make_averager():
    values = []

    def averager(new_value):
        values.append(new_value)
        return sum(values) / len(values)

    return averager

avg = make_averager()
avg(10)   # 10.0
avg(20)   # 15.0  -- `values` persisted across calls, even though make_averager() already returned!
```

Compare this directly to Chapter 7's `Averager.__call__` — same behavior, two different mechanisms: a class storing state in `self.values`, versus a closure keeping `values` alive as a *free variable* captured by the inner function. `values` here is referenced inside `averager` but defined in the enclosing `make_averager` — Python keeps it alive for as long as `averager` might still need it. **C# comparison:** this is the same underlying idea as a C# lambda capturing a local variable from its enclosing method — closures genuinely exist in both languages, just framed differently.

### `nonlocal` — needed to *rebind*, not just read, a captured variable

```python
def make_counter():
    count = 0
    def counter():
        nonlocal count
        count += 1
        return count
    return counter
```

**Why this is needed:** `count += 1` is really `count = count + 1` — an assignment. Python's rule: if a name is assigned *anywhere* inside a function body, Python treats it as local to that function throughout — unless you declare it `nonlocal` (or `global`). Without `nonlocal count`, the `count + 1` on the right-hand side would try to read a local `count` that hasn't been assigned yet (because the mere presence of `count = ...` below made Python treat it as local from the top), raising `UnboundLocalError: local variable 'count' referenced before assignment`. `nonlocal` tells Python "this name refers to the enclosing scope's variable, rebind that one, don't shadow it with a new local."

### Parameterized decorators — the `@dataclass(frozen=True)` payoff

A decorator that itself takes arguments needs one extra layer of nesting — it becomes a function that *returns* a decorator:

```python
def repeat(times):
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            result = None
            for _ in range(times):
                result = func(*args, **kwargs)
            return result
        return wrapper
    return decorator

@repeat(3)
def greet():
    print("Hi!")

greet()   # prints "Hi!" three times
```

`@repeat(3)` means: Python first calls `repeat(3)` (which returns `decorator`), **then** applies `@decorator` to `greet` — exactly the two-step process from "Decorators 101," just with an extra function call in front.

**This is precisely what `@dataclass(frozen=True)` was doing back in Chapter 5:** `@dataclass` alone is a plain decorator (`SomeClass = dataclass(SomeClass)`). `@dataclass(frozen=True)` is a *parameterized* decorator — `dataclass(frozen=True)` runs first and returns the real decorator, which then gets applied to the class. Same three-level structure as `repeat`, just decorating a class instead of a function — nothing stops a decorator from working on a class, since a class is just another kind of callable/object that can be passed around and replaced.
