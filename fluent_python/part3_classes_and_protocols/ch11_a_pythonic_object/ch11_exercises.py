"""
Chapter 11 exercises — A Pythonic Object (Fluent Python, Part III).

See ch11_a_pythonic_object.md for the chapter lesson these build on.
"""


class Vector2d:
    def __init__(self, x, y):
        self.__x = float(x)
        self.__y = float(y)

    @property
    def x(self):
        return self.__x

    @property
    def y(self):
        return self.__y

    def __repr__(self):
        return f"{type(self).__name__}({self.x!r}, {self.y!r})"

    def __eq__(self, other):
        return (self.x, self.y) == (other.x, other.y)

    def __hash__(self):
        return hash((self.x, self.y))

    def __format__(self, fmt_spec=""):
        components = (format(c, fmt_spec) for c in (self.x, self.y))
        return f"({', '.join(components)})"

    @classmethod
    def from_string(cls, s):
        x_str, y_str = s.split(",")
        return cls(float(x_str), float(y_str))   # cls(...), not Vector2d(...) -- respects subclasses

    @staticmethod
    def is_valid_coordinate(value):
        return isinstance(value, (int, float))


class LabeledVector2d(Vector2d):
    pass   # a trivial subclass for now -- real inheritance mechanics are Chapter 14


# ---------------------------------------------------------------------------
# Exercise 1 — classmethod alternate constructor, respecting subclasses
#
# Vector2d.from_string and LabeledVector2d.from_string should each return
# an instance of WHICHEVER class they were called on, even though
# from_string is only defined once, on the base class.
# ---------------------------------------------------------------------------

def exercise_1():
    v = Vector2d.from_string("3,4")
    print("Vector2d.from_string:      ", v, "| type:", type(v).__name__)

    lv = LabeledVector2d.from_string("5,6")
    print("LabeledVector2d.from_string:", lv, "| type:", type(lv).__name__)

    print("isinstance(lv, LabeledVector2d):", isinstance(lv, LabeledVector2d))
    print("type(lv) is LabeledVector2d (NOT Vector2d):", type(lv) is LabeledVector2d)


# ---------------------------------------------------------------------------
# Exercise 2 — staticmethod
#
# is_valid_coordinate receives neither self nor cls -- confirm it works
# identically whether called via the class or via an instance.
# ---------------------------------------------------------------------------

def exercise_2():
    print("Vector2d.is_valid_coordinate(5):     ", Vector2d.is_valid_coordinate(5))
    print('Vector2d.is_valid_coordinate("bad"): ', Vector2d.is_valid_coordinate("bad"))

    v = Vector2d(1, 2)
    print("v.is_valid_coordinate(3.0) (via instance):", v.is_valid_coordinate(3.0))


# ---------------------------------------------------------------------------
# Exercise 3 — read-only properties + hashability
#
# v.x can't be reassigned (AttributeError, no setter exists). Two Vector2d
# instances with equal coordinates are == and have equal hashes, so they
# behave correctly as set members / dict keys.
# ---------------------------------------------------------------------------

def exercise_3():
    v = Vector2d(3, 4)

    try:
        v.x = 10
    except AttributeError as e:
        print("Can't mutate v.x:", e)

    v2 = Vector2d(3, 4)
    print("v == v2:", v == v2)
    print("hash(v) == hash(v2):", hash(v) == hash(v2))

    vectors_set = {v, v2}
    print("{v, v2} collapses to 1 element:", len(vectors_set) == 1)

    lookup = {v: "first vector"}
    print("lookup[v2]:", lookup[v2])   # works -- v2 == v and hash(v2) == hash(v)


# ---------------------------------------------------------------------------
# Exercise 4 — __format__
#
# format(v), format(v, ".2f"), and the f-string spelling should all go
# through __format__.
# ---------------------------------------------------------------------------

def exercise_4():
    v = Vector2d(3, 4)
    print("format(v):       ", format(v))
    print('format(v, ".2f"):', format(v, ".2f"))
    print(f"f-string {{v:.2f}}: {v:.2f}")


# ---------------------------------------------------------------------------
# Exercise 5 — __slots__
#
# A class WITHOUT __slots__ accepts arbitrary new attributes. A class
# WITH __slots__ rejects anything not explicitly declared.
# ---------------------------------------------------------------------------

class FlexiblePoint:
    def __init__(self, x, y):
        self.x = x
        self.y = y


class SlottedPoint:
    __slots__ = ("x", "y")

    def __init__(self, x, y):
        self.x = x
        self.y = y


def exercise_5():
    flexible = FlexiblePoint(1, 2)
    flexible.z = 99   # fine -- FlexiblePoint has a normal, flexible __dict__
    print("FlexiblePoint allows a new attribute z:", flexible.z)

    slotted = SlottedPoint(1, 2)
    try:
        slotted.z = 99
    except AttributeError as e:
        print("SlottedPoint rejects a new attribute z:", e)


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
