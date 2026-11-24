# Ch16 — Explanation of `ch16_exercises.py`

Companion notes to [ch16_exercises.py](ch16_exercises.py) (Fluent Python Part III, Chapter 16 exercises). See [ch16_operator_overloading.md](ch16_operator_overloading.md) for the chapter lesson these build on.

## Exercise 1 — unary operators

```python
def __neg__(self):
    return type(self)(-x for x in self.components)

def __pos__(self):
    return type(self)(self.components)

def __invert__(self):
    return type(self)(~x for x in self.components)
```

`-v`, `+v`, `~v` each call the corresponding dunder method — `__neg__`, `__pos__`, `__invert__` — exactly one hook per operator, same pattern as every dunder method since Chapter 1. `~x` on an integer is bitwise NOT (`~1` is `-2`, `~(-2)` is `1`, `~3` is `-4`), which is why `~v`'s output looks less intuitive than the negation/no-op results above it — that's ordinary integer bitwise behavior, not anything specific to this class.

## Exercise 2 — `__mul__`/`__rmul__`: the reflected-operator fallback

```python
class VectorMulOnly:
    def __mul__(self, scalar):
        return type(self)(n * scalar for n in self.components)
```

`v * 3` works directly — `v.__mul__(3)` runs, no issue. `3 * v` fails with `TypeError: unsupported operand type(s) for *: 'int' and 'VectorMulOnly'`, because Python's evaluation of `3 * v` starts by calling `(3).__mul__(v)`. `int.__mul__` has no idea what a `VectorMulOnly` is, so it returns `NotImplemented`. Since `VectorMulOnly` has no `__rmul__` for Python to fall back to, both sides have now declined, and Python raises the `TypeError` itself.

```python
class VectorWithRMul(VectorMulOnly):
    def __rmul__(self, scalar):
        return self * scalar
```

`VectorWithRMul` inherits `__mul__` unchanged and adds exactly one new method. Now `3 * v2` takes the same first step — `(3).__mul__(v2)` still returns `NotImplemented` — but this time Python has somewhere to fall back to: `v2.__rmul__(3)`, which simply delegates to `self * scalar` (i.e., `v2.__mul__(3)`, the method that already worked). One extra method, written purely to catch the "I'm on the right-hand side" case, makes both directions work.

## Exercise 3 — the `NotImplemented` protocol: compatible vs. incompatible operands

```python
def __add__(self, other):
    if not isinstance(other, VectorAdd):
        return NotImplemented
    return type(self)(a + b for a, b in zip(self.components, other.components))
```

`a + b`, two `VectorAdd` instances, passes the `isinstance` check and adds component-wise normally. `a + "not a vector"` fails the `isinstance` check, so `__add__` returns `NotImplemented` — not an exception, just a signal. Python then tries the reflected method on the other side: `"not a vector".__radd__(a)`. Plain `str` has no `__radd__` at all (strings only concatenate with other strings via `+`), so that attempt fails too. With both sides having declined, Python raises `TypeError: unsupported operand type(s) for +: 'VectorAdd' and 'str'` on its own — notice this is the *exact same kind* of error Exercise 2 produced, for the exact same underlying reason: two objects that both said "not my problem."

## Exercise 4 — `__iadd__` (mutate in place) vs. falling back to `__add__` (rebind)

```python
class VectorMutating:
    def __iadd__(self, other):
        self.components = [a + b for a, b in zip(self.components, other.components)]
        return self
```

`m += VectorMutating([1, 1, 1])` calls `m.__iadd__(...)`, which mutates `self.components` directly and returns `self` — the exact same object. `id(m) == m_id_before` is `True`: no new object was ever created, just like `list`'s `+=` behavior from Chapter 6.

```python
class VectorNonMutating:
    def __add__(self, other):
        return type(self)(a + b for a, b in zip(self.components, other.components))
    # no __iadd__
```

`VectorNonMutating` never defines `__iadd__`, so `n += VectorNonMutating([1, 1, 1])` falls back to Python's default `+=` behavior: compute `n + VectorNonMutating([1, 1, 1])` via `__add__` (which constructs and returns a *brand-new* instance), then rebind the name `n` to point at that new object. `id(n) == n_id_before` is `False` — exactly `tuple`'s behavior from Chapter 6, now reproduced deliberately by simply choosing *not* to implement `__iadd__`.

## Exercise 5 — rich comparisons via `@total_ordering`

```python
@total_ordering
class Money:
    def __eq__(self, other):
        return self.amount == other.amount

    def __lt__(self, other):
        return self.amount < other.amount
```

Only `__eq__` and `__lt__` are written. Yet `a <= b`, `a > b`, `a >= b`, and `b >= a` all return correct results. `@total_ordering` inspects the decorated class at decoration time (Chapter 9: decorators run immediately, at definition/import time), sees that `__eq__` and `__lt__` exist, and synthesizes the remaining three comparison methods by composing them — e.g., `a <= b` becomes equivalent to `a < b or a == b` under the hood. This is the practical reason the chapter frames `@total_ordering` as a genuine decorator payoff: it's a real-world library tool doing exactly what the Chapter 9 `repeat`/`trace` decorators did conceptually — wrapping/extending a class's behavior — just applied to filling in a predictable family of related methods instead of logging or repeating calls.

## `main()`

Calls the five exercise functions in order with separating headers/blank lines — nothing new syntactically.
