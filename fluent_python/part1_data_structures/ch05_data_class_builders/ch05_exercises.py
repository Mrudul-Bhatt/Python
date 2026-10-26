"""
Chapter 5 exercises — Data Class Builders (Fluent Python, Part I).

See ch05_data_class_builders.md for the chapter lesson these build on.
"""

from collections import namedtuple
from dataclasses import FrozenInstanceError, dataclass, field
from typing import NamedTuple

# ---------------------------------------------------------------------------
# Exercise 1 — namedtuple vs typing.NamedTuple vs dataclass, side by side
#
# Build the same "Point" three ways. Confirm all three print via __repr__.
# Confirm unpacking and indexing work on the two tuple-based versions, and
# that BOTH fail on the dataclass version.
# ---------------------------------------------------------------------------

PointNT = namedtuple("PointNT", ["x", "y"])


class PointTyped(NamedTuple):
    x: float
    y: float


@dataclass
class PointData:
    x: float
    y: float


def exercise_1():
    p1 = PointNT(1, 2)
    p2 = PointTyped(1, 2)
    p3 = PointData(1, 2)

    print("namedtuple repr:       ", p1)
    print("typing.NamedTuple repr:", p2)
    print("dataclass repr:        ", p3)
    print()

    # Unpacking works for both tuple-based versions -- they ARE tuples.
    x1, y1 = p1
    x2, y2 = p2
    print("Unpacked namedtuple:   ", x1, y1)
    print("Unpacked NamedTuple:   ", x2, y2)

    # Indexing works for both tuple-based versions too.
    print("p1[0]:", p1[0], "| p2[0]:", p2[0])

    # The dataclass version is a plain object -- NEITHER works on it.
    try:
        x3, y3 = p3
    except TypeError as e:
        print("Unpacking the dataclass fails:", e)

    try:
        p3[0]
    except TypeError as e:
        print("Indexing the dataclass fails: ", e)


# ---------------------------------------------------------------------------
# Exercise 2 — frozen dataclass immutability + auto value-equality
#
# Build a frozen Coordinate. Confirm two separately-constructed instances
# with the same values compare equal (auto-generated __eq__). Confirm
# mutating a field after construction raises FrozenInstanceError.
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Coordinate:
    lat: float
    lon: float


def exercise_2():
    c1 = Coordinate(41.5, -8.6)
    c2 = Coordinate(41.5, -8.6)

    print("c1 == c2 (value-based equality, auto-generated):", c1 == c2)

    try:
        c1.lat = 0.0
    except FrozenInstanceError as e:
        print("Mutating a frozen dataclass raises FrozenInstanceError:", e)


# ---------------------------------------------------------------------------
# Exercise 3 — the mutable-default gotcha, demonstrated and fixed
#
# Show that `members: list = []` is refused outright at class-definition
# time. Fix it with field(default_factory=list) and confirm each instance
# gets its OWN independent list -- same theme as the Ch2 aliasing trap.
# ---------------------------------------------------------------------------

BROKEN_DATACLASS_SOURCE = """
@dataclass
class BrokenTeam:
    name: str
    members: list = []
"""


@dataclass
class Team:
    name: str
    members: list = field(default_factory=list)  # fresh list() per instance


def exercise_3():
    try:
        exec(BROKEN_DATACLASS_SOURCE, {"dataclass": dataclass})
    except ValueError as e:
        print("Defining `members: list = []` raises immediately:", e)

    print()

    team_a = Team("Team A")
    team_b = Team("Team B")
    team_a.members.append("Alice")

    print("team_a.members:", team_a.members)
    print("team_b.members:", team_b.members, "-- independent, NOT shared with team_a")


def main():
    print("--- Exercise 1 ---")
    exercise_1()
    print()

    print("--- Exercise 2 ---")
    exercise_2()
    print()

    print("--- Exercise 3 ---")
    exercise_3()


if __name__ == "__main__":
    main()
