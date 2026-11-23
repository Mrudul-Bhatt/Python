## Chapter 16: Operator Overloading

This chapter formalizes something you've already used piecemeal — `__add__`/`__mul__`/`__bool__` previewed in Chapter 1, `__eq__`/`NotImplemented` in the Money exercise, `__iadd__` behavior observed in Chapter 6. The one genuinely new mechanic here is **reflected operators**, which solve a real problem the earlier chapters never had to confront.

### Unary operators — the simple case

```python
class Vector:
    def __neg__(self):
        return Vector(-x for x in self)   # hook for -v

    def __pos__(self):
        return Vector(self)                 # hook for +v

    def __invert__(self):
        return Vector(~x for x in self)     # hook for ~v (bitwise NOT)
```

Same pattern as every dunder method since Chapter 1 — `-v` calls `v.__neg__()`, nothing more exotic than that.

### The problem reflected operators solve

```python
class Vector:
    def __mul__(self, scalar):
        return Vector(n * scalar for n in self)

v = Vector([1, 2, 3])
v * 3     # works -- calls v.__mul__(3)
3 * v     # FAILS without more -- Python tries (3).__mul__(v) first, which int doesn't understand
```

When Python evaluates `3 * v`, it calls `(3).__mul__(v)` — and `int` has no idea what to do with a `Vector`, so it returns `NotImplemented`. Only then does Python check whether `v`'s class offers a **reflected** version — `v.__rmul__(3)` — to handle the situation from the other side:

```python
class Vector:
    def __mul__(self, scalar):
        return Vector(n * scalar for n in self)

    def __rmul__(self, scalar):
        return self * scalar   # just delegate -- multiplication here is commutative
```

Now both `v * 3` and `3 * v` work. Every binary operator has this reflected counterpart: `__add__`/`__radd__`, `__sub__`/`__rsub__`, `__mul__`/`__rmul__`, and so on.

**C# comparison — genuinely different mechanics here, worth noting clearly.** C# operator overloads are `static` methods taking *both* operands explicitly: `public static Vector operator *(Vector v, int scalar)`. If you also wanted `int * Vector` to work in C#, you'd write a **second, explicit overload** with the parameter order reversed — the compiler picks whichever overload's parameter types match. Python instead does this via *runtime dispatch*: try the left operand's method, and only if it declines (`NotImplemented`), try the right operand's reflected method. Same end goal, structurally different mechanism — C#'s is resolved at compile time by matching overloads, Python's is resolved at runtime by a two-step fallback.

### The `NotImplemented` protocol, now fully formalized

Every arithmetic/comparison dunder method should return the special value `NotImplemented` (not raise, not return `False`) when it doesn't know how to handle the other operand — exactly the pattern used once for `__eq__` back in the Chapter 1 `Money` exercise, now understood as the general rule for *every* operator:

```python
def __add__(self, other):
    if not isinstance(other, Vector):
        return NotImplemented   # let Python try other.__radd__(self) next
    return Vector(a + b for a, b in zip(self, other))
```

If *both* sides eventually return `NotImplemented` (neither object understands the other), Python then raises a real `TypeError` itself — your code never needs to raise that error manually; returning `NotImplemented` twice is what *causes* Python to raise it.

### `__iadd__` — revisiting Chapter 6 from the implementer's side

Chapter 6 showed that `+=` mutates a `list` in place (via `__iadd__`) but rebinds a `tuple` to a new object (falling back to `__add__`, since tuples have no `__iadd__`). Now you get to choose that behavior for your own class:

```python
class Vector:
    def __iadd__(self, other):
        self._components = [a + b for a, b in zip(self, other)]
        return self   # mutate in place, return self -- same object, matching list's behavior
```

Implement `__iadd__` → `+=` mutates in place, like `list`. Don't implement it → Python automatically falls back to `__add__`, creating a new object and rebinding the name, like `tuple`. Nothing forces either choice; it's a deliberate design decision per class.

### Rich comparisons, and `functools.total_ordering`

`__lt__`, `__le__`, `__gt__`, `__ge__` are *not* automatically derived from each other or from `__eq__` — Python won't infer `__gt__` just because you wrote `__lt__`. Writing all four by hand is repetitive, so the standard library offers a decorator (Chapter 9's mechanism, genuinely useful payoff here) that fills in the rest:

```python
from functools import total_ordering

@total_ordering
class Money:
    def __eq__(self, other):
        return self.amount == other.amount

    def __lt__(self, other):
        return self.amount < other.amount
    # __le__, __gt__, __ge__ are all generated automatically from just these two
```

`@total_ordering` inspects which comparison methods you *did* define and synthesizes the rest from them — one concrete, practical use of exactly the decorator mechanics from Chapter 9.
