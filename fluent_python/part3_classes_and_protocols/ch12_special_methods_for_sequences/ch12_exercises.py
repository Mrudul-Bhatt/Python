"""
Chapter 12 exercises — Special Methods for Sequences (Fluent Python, Part III).

See ch12_special_methods_for_sequences.md for the chapter lesson these
build on.
"""

import functools
import operator


class Vector:
    shortcut_names = "xyzt"

    def __init__(self, components):
        self._components = list(components)
        self._contains_calls = 0  # just to prove __contains__ is actually invoked below

    def __len__(self):
        return len(self._components)

    def __getitem__(self, key):
        if isinstance(key, slice):
            cls = type(self)
            return cls(self._components[key])  # a slice returns ANOTHER Vector
        index = operator.index(key)  # robust int-or-TypeError conversion
        return self._components[index]

    def __contains__(self, item):
        self._contains_calls += 1
        return item in self._components

    def __getattr__(self, name):
        cls = type(self)
        if len(name) == 1:
            pos = cls.shortcut_names.find(name)
            if 0 <= pos < len(self._components):
                return self._components[pos]
        raise AttributeError(f"{cls.__name__!r} object has no attribute {name!r}")

    def __setattr__(self, name, value):
        cls = type(self)
        if len(name) == 1 and name in cls.shortcut_names:
            raise AttributeError(f"readonly attribute {name!r}")
        super().__setattr__(name, value)

    def __eq__(self, other):
        return len(self) == len(other) and all(a == b for a, b in zip(self, other))

    def __hash__(self):
        hashes = (hash(x) for x in self._components)
        return functools.reduce(operator.xor, hashes, 0)

    def __repr__(self):
        return f"Vector({self._components!r})"


class VectorNoDefense:
    """Same as Vector, but WITHOUT the __setattr__ defense -- for Exercise 3."""

    shortcut_names = "xyzt"

    def __init__(self, components):
        self._components = list(components)

    def __len__(self):
        return len(self._components)

    def __getitem__(self, key):
        if isinstance(key, slice):
            cls = type(self)
            return cls(self._components[key])
        index = operator.index(key)
        return self._components[index]

    def __getattr__(self, name):
        cls = type(self)
        if len(name) == 1:
            pos = cls.shortcut_names.find(name)
            if 0 <= pos < len(self._components):
                return self._components[pos]
        raise AttributeError(f"{cls.__name__!r} object has no attribute {name!r}")


# ---------------------------------------------------------------------------
# Exercise 1 — __getitem__: slice returns a Vector, plain index returns an
# element, and a non-integer key raises TypeError via operator.index.
# ---------------------------------------------------------------------------


def exercise_1():
    v = Vector([1, 2, 3, 4, 5])

    print("v[2]:", v[2], "| type:", type(v[2]).__name__)

    sliced = v[1:3]
    print("v[1:3]:", sliced, "| type:", type(sliced).__name__)  # Vector, NOT list

    try:
        v[1.5]
    except TypeError as e:
        print("v[1.5] raises TypeError:", e)


# ---------------------------------------------------------------------------
# Exercise 2 — __contains__ overriding the generic fallback
# ---------------------------------------------------------------------------


def exercise_2():
    v = Vector([1, 2, 3])

    print("3 in v:", 3 in v)
    print("99 in v:", 99 in v)
    print("__contains__ was called this many times:", v._contains_calls)


# ---------------------------------------------------------------------------
# Exercise 3 — __getattr__ shortcuts, the gotcha, and the __setattr__ defense
# ---------------------------------------------------------------------------


def exercise_3():
    nd = VectorNoDefense([1, 2, 3])
    print("nd.x (via __getattr__ fallback):", nd.x)  # 1

    nd.x = 99  # creates a NEW shadow instance attribute -- __getattr__ is bypassed next time
    print("nd.x after assignment:         ", nd.x)  # 99 -- reads the shadow attribute
    print("nd[0] (the REAL underlying value):", nd[0])  # still 1 -- inconsistent!

    # nd.x uses __getattr__ and nd[0] uses __getitem__
    print("Inconsistency -- nd.x != nd[0]:", nd.x != nd[0])

    print()

    v = Vector([1, 2, 3])
    print("v.x (via __getattr__ fallback):", v.x)
    try:
        v.x = 99
    except AttributeError as e:
        print("Vector blocks the assignment:", e)
    print("v.x still consistent with v[0]:", v.x == v[0])


# ---------------------------------------------------------------------------
# Exercise 4 — efficient equality via zip()/all()
# ---------------------------------------------------------------------------


def exercise_4():
    a = Vector([1, 2, 3])
    b = Vector([1, 2, 3])
    c = Vector([1, 2, 3, 4])
    d = Vector([1, 2, 99])

    print("a == b (same values):           ", a == b)
    print("a == c (different length):      ", a == c)
    print("a == d (same length, diff value):", a == d)


# ---------------------------------------------------------------------------
# Exercise 5 — hashing via functools.reduce + operator.xor
# ---------------------------------------------------------------------------


def exercise_5():
    a = Vector([1, 2, 3])
    b = Vector([1, 2, 3])

    print("hash(a) == hash(b):", hash(a) == hash(b))

    vector_set = {a, b}
    print("{a, b} collapses to 1 element:", len(vector_set) == 1)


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
