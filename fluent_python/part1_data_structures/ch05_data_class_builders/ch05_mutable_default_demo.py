"""
Ch05 — why `members: list = []` is refused by @dataclass.

Companion demo to ch05_mutable_default_demo.md. Proves that @dataclass
rejecting a mutable default isn't arbitrary -- it's specifically guarding
against the same shared-reference bug as the mutable-default-ARGUMENT
gotcha from functions (syntax_foundations/03_functions.md).
"""

from dataclasses import dataclass, field


class HandWrittenTeam:
    def __init__(self, name, members=[]):   # the exact same shape of bug as function defaults
        self.name = name
        self.members = members


@dataclass
class FixedTeam:
    name: str
    members: list = field(default_factory=list)   # calls list() FRESH per instance


def demo_the_bug():
    print("--- What IF dataclass just let you write members: list = []? ---")
    print("It would generate an __init__ roughly equivalent to HandWrittenTeam below.")
    print()

    team_a = HandWrittenTeam("Team A")
    team_b = HandWrittenTeam("Team B")

    team_a.members.append("Alice")

    print("team_a.members:", team_a.members)
    print("team_b.members:", team_b.members, "  <-- BUG: Alice leaked into team_b too!")
    print("id(team_a.members) == id(team_b.members):", id(team_a.members) == id(team_b.members))

    print()
    print("WHY: the list literal `[]` after `members=` is created exactly ONCE, the")
    print("moment Python reads the `def __init__` line -- NOT once per call. Every")
    print("HandWrittenTeam that doesn't pass its own `members` argument gets handed")
    print("that SAME list object.")


def demo_dataclass_refusing():
    print("--- dataclasses.py refuses to let this happen silently ---")
    try:
        exec(
            "@dataclass\nclass BrokenTeam:\n    name: str\n    members: list = []\n",
            {"dataclass": dataclass},
        )
    except ValueError as e:
        print("ValueError:", e)

    print()
    print("Paraphrased from cpython's dataclasses.py (the real check, simplified):")
    print()
    print("    if isinstance(default, (list, dict, set)):")
    print("        raise ValueError(")
    print("            f'mutable default {type(default)} for field {name} is not allowed: '")
    print("            'use default_factory'")
    print("        )")
    print()
    print("It specifically detects list/dict/set defaults and refuses, rather than")
    print("silently generating the same shared-reference bug as HandWrittenTeam.")


def demo_the_fix():
    print("--- The fix avoids the bug entirely ---")
    fixed_a = FixedTeam("Team A")
    fixed_b = FixedTeam("Team B")
    fixed_a.members.append("Alice")

    print("fixed_a.members:", fixed_a.members)
    print("fixed_b.members:", fixed_b.members, "  <-- correctly empty, independent list")
    print("id(fixed_a.members) == id(fixed_b.members):", id(fixed_a.members) == id(fixed_b.members))


def main():
    demo_the_bug()
    print()
    demo_dataclass_refusing()
    print()
    demo_the_fix()


if __name__ == "__main__":
    main()
