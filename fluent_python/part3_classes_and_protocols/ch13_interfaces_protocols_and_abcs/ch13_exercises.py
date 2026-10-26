"""
Chapter 13 exercises — Interfaces, Protocols, and ABCs (Fluent Python, Part III).

See ch13_interfaces_protocols_and_abcs.md for the chapter lesson these
build on.
"""

from abc import ABC, abstractmethod
from collections import abc as cabc
from typing import Protocol, runtime_checkable

# ---------------------------------------------------------------------------
# Exercise 1 — ABC enforcement: can't instantiate without the abstractmethod
# ---------------------------------------------------------------------------


class Fillable(ABC):
    @abstractmethod
    def fill(self, amount): ...


class Tank(Fillable):
    def fill(self, amount):
        return f"Tank filled with {amount}"


class BrokenTank(Fillable):
    pass  # forgot to implement fill()


def exercise_1():
    tank = Tank()
    print("Tank().fill(50):", tank.fill(50))

    try:
        Fillable()
    except TypeError as e:
        print("Fillable() raises TypeError:", e)

    try:
        BrokenTank()
    except TypeError as e:
        print("BrokenTank() raises TypeError:", e)


# ---------------------------------------------------------------------------
# Exercise 2 — collections.abc.Sequence: free methods from just two
#
# Implement only __getitem__ and __len__. __contains__, __iter__, index(),
# and count() should all work without ever being written.
# ---------------------------------------------------------------------------


class SimpleSequence(cabc.Sequence):
    def __init__(self, data):
        self._data = list(data)

    def __getitem__(self, index):
        return self._data[index]

    def __len__(self):
        return len(self._data)


def exercise_2():
    seq = SimpleSequence([10, 20, 30, 40])

    print("len(seq):", len(seq))
    print("seq[1]:", seq[1])
    print("20 in seq (inherited __contains__):", 20 in seq)
    print("list(seq) (inherited __iter__):      ", list(seq))
    print("seq.index(30) (inherited index()):    ", seq.index(30))
    print("seq.count(20) (inherited count()):    ", seq.count(20))
    print("isinstance(seq, collections.abc.Sequence):", isinstance(seq, cabc.Sequence))


# ---------------------------------------------------------------------------
# Exercise 3 — virtual subclass registration
#
# Honker never inherits from Duck at all, yet Duck.register(Honker) makes
# isinstance()/issubclass() treat it as one.
# ---------------------------------------------------------------------------


class Duck(ABC):
    @abstractmethod
    def quack(self): ...


class Honker:  # completely unrelated class -- NO inheritance from Duck
    def quack(self):
        return "HONK (close enough)"


Duck.register(Honker)


def exercise_3():
    honker = Honker()
    print("honker.quack():", honker.quack())
    print(
        "isinstance(honker, Duck):", isinstance(honker, Duck)
    )  # True, via registration
    print("issubclass(Honker, Duck):", issubclass(Honker, Duck))  # True too
    print("Honker.__bases__ (real inheritance, unaffected):", Honker.__bases__)


# ---------------------------------------------------------------------------
# Exercise 4 — typing.Protocol: structural typing, zero inheritance
#
# Circle and Square share no base class with each other or with HasArea,
# yet both satisfy it -- for a type checker statically, AND (thanks to
# @runtime_checkable) for isinstance() at runtime too.
# ---------------------------------------------------------------------------


@runtime_checkable
class HasArea(Protocol):
    def area(self) -> float: ...


class Circle:
    def __init__(self, radius):
        self.radius = radius

    def area(self):
        return 3.14159 * self.radius**2


class Square:
    def __init__(self, side):
        self.side = side

    def area(self):
        return self.side**2


def total_area(shapes):
    return sum(shape.area() for shape in shapes)


def exercise_4():
    shapes = [Circle(2), Square(3)]
    print("total_area(shapes):", round(total_area(shapes), 2))

    print("isinstance(Circle(2), HasArea):", isinstance(Circle(2), HasArea))
    print("isinstance(Square(3), HasArea):", isinstance(Square(3), HasArea))
    print("isinstance(42, HasArea):        ", isinstance(42, HasArea))
    print("Circle.__bases__ (no real inheritance from HasArea):", Circle.__bases__)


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


if __name__ == "__main__":
    main()
