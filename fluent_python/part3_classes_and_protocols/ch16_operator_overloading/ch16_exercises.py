"""
Chapter 16 exercises — Operator Overloading (Fluent Python, Part III).

See ch16_operator_overloading.md for the chapter lesson these build on.
"""

from functools import total_ordering


# ---------------------------------------------------------------------------
# Exercise 1 — unary operators
# ---------------------------------------------------------------------------

class VectorBasic:
    def __init__(self, components):
        self.components = list(components)

    def __repr__(self):
        return f"{type(self).__name__}({self.components!r})"

    def __neg__(self):
        return type(self)(-x for x in self.components)

    def __pos__(self):
        return type(self)(self.components)

    def __invert__(self):
        return type(self)(~x for x in self.components)


def exercise_1():
    v = VectorBasic([1, -2, 3])
    print("-v:", -v)
    print("+v:", +v)
    print("~v:", ~v)


# ---------------------------------------------------------------------------
# Exercise 2 — __mul__/__rmul__: the reflected-operator fallback
# ---------------------------------------------------------------------------

class VectorMulOnly:
    def __init__(self, components):
        self.components = list(components)

    def __repr__(self):
        return f"{type(self).__name__}({self.components!r})"

    def __mul__(self, scalar):
        return type(self)(n * scalar for n in self.components)


class VectorWithRMul(VectorMulOnly):
    def __rmul__(self, scalar):
        return self * scalar


def exercise_2():
    v = VectorMulOnly([1, 2, 3])
    print("v * 3:", v * 3)
    try:
        3 * v
    except TypeError as e:
        print("3 * v raises TypeError:", e)

    print()

    v2 = VectorWithRMul([1, 2, 3])
    print("v2 * 3:", v2 * 3)
    print("3 * v2 (via __rmul__):", 3 * v2)


# ---------------------------------------------------------------------------
# Exercise 3 — the NotImplemented protocol: compatible vs. incompatible operands
# ---------------------------------------------------------------------------

class VectorAdd:
    def __init__(self, components):
        self.components = list(components)

    def __repr__(self):
        return f"{type(self).__name__}({self.components!r})"

    def __add__(self, other):
        if not isinstance(other, VectorAdd):
            return NotImplemented
        return type(self)(a + b for a, b in zip(self.components, other.components))


def exercise_3():
    a = VectorAdd([1, 2, 3])
    b = VectorAdd([10, 20, 30])
    print("a + b:", a + b)

    try:
        a + "not a vector"
    except TypeError as e:
        print('a + "not a vector" raises TypeError:', e)


# ---------------------------------------------------------------------------
# Exercise 4 — __iadd__ (mutate in place) vs. falling back to __add__ (rebind)
# ---------------------------------------------------------------------------

class VectorMutating:
    def __init__(self, components):
        self.components = list(components)

    def __repr__(self):
        return f"{type(self).__name__}({self.components!r})"

    def __add__(self, other):
        return type(self)(a + b for a, b in zip(self.components, other.components))

    def __iadd__(self, other):
        self.components = [a + b for a, b in zip(self.components, other.components)]
        return self


class VectorNonMutating:
    def __init__(self, components):
        self.components = list(components)

    def __repr__(self):
        return f"{type(self).__name__}({self.components!r})"

    def __add__(self, other):
        return type(self)(a + b for a, b in zip(self.components, other.components))
    # no __iadd__ -- += falls back to __add__, creating a new object


def exercise_4():
    m = VectorMutating([1, 2, 3])
    m_id_before = id(m)
    m += VectorMutating([1, 1, 1])
    print("VectorMutating after +=:   ", m, "| same object:", id(m) == m_id_before)

    n = VectorNonMutating([1, 2, 3])
    n_id_before = id(n)
    n += VectorNonMutating([1, 1, 1])
    print("VectorNonMutating after +=:", n, "| same object:", id(n) == n_id_before)


# ---------------------------------------------------------------------------
# Exercise 5 — rich comparisons via @total_ordering
# ---------------------------------------------------------------------------

@total_ordering
class Money:
    def __init__(self, amount):
        self.amount = amount

    def __repr__(self):
        return f"Money({self.amount!r})"

    def __eq__(self, other):
        return self.amount == other.amount

    def __lt__(self, other):
        return self.amount < other.amount
    # __le__, __gt__, __ge__ are never written -- @total_ordering fills them in


def exercise_5():
    a = Money(10)
    b = Money(20)

    print("a == b:", a == b)
    print("a < b: ", a < b)
    print("a <= b (never written):", a <= b)
    print("a > b (never written): ", a > b)
    print("a >= b (never written):", a >= b)
    print("b >= a (never written):", b >= a)


def main():
    print("--- Exercise 1 ---")
    exercise_1()
    print()

    print("--- Exercise 2 ---")
    exercise_2()
    print()

    print("--- Exercise 3 ---")
    exercise_3()
    print()

    print("--- Exercise 4 ---")
    exercise_4()
    print()

    print("--- Exercise 5 ---")
    exercise_5()


if __name__ == "__main__":
    main()
