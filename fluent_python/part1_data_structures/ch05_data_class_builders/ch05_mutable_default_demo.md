# Ch05 — Why `members: list = []` is refused by `@dataclass`

Companion notes to [ch05_mutable_default_demo.py](ch05_mutable_default_demo.py). Answers: why does `@dataclass` refuse a plain mutable default like `members: list = []`, when a regular class with `def __init__(self, members=[]):` is at least allowed to run (even though it's buggy)?

## The short answer

`@dataclass` is protecting you from recreating the exact mutable-default-**argument** bug from the functions lesson ([syntax_foundations/03_functions.md](../../../syntax_foundations/03_functions.md)) — just in a new spot (a dataclass field instead of a function parameter).

## Step 1 — what `@dataclass` would effectively generate if it allowed `members: list = []`

```python
class HandWrittenTeam:
    def __init__(self, name, members=[]):
        self.name = name
        self.members = members
```

This is what a generated `__init__` for `members: list = []` would amount to. Running it:

```python
team_a = HandWrittenTeam("Team A")
team_b = HandWrittenTeam("Team B")
team_a.members.append("Alice")

print(team_a.members)   # ['Alice']
print(team_b.members)    # ['Alice']  <-- BUG: leaked into team_b too!
print(id(team_a.members) == id(team_b.members))   # True -- the SAME object
```

## Step 2 — why this happens

The list literal `[]` after `members=` is created **exactly once**, the moment Python reads the `def __init__` line — not fresh per call. Every `HandWrittenTeam` that doesn't pass its own `members` argument gets handed that one shared list object. This is the identical mechanism behind the mutable-default-argument gotcha covered back in the functions topic.

## Step 3 — `@dataclass` refuses to let this happen silently

```python
@dataclass
class BrokenTeam:
    name: str
    members: list = []
```

Trying to define this raises immediately, before the class even exists:

```
ValueError: mutable default <class 'list'> for field members is not allowed: use default_factory
```

(The demo script runs this via `exec()` on a string of source code, specifically so the `ValueError` can be caught — writing it as a real top-level class in the file would crash the whole script on import, before anything else could run.)

## Step 4 — this is a deliberate, specific check

Paraphrased from CPython's own `dataclasses.py` source:

```python
if isinstance(default, (list, dict, set)):
    raise ValueError(
        f'mutable default {type(default)} for field {name} is not allowed: '
        'use default_factory'
    )
```

It isn't a generic "that syntax is invalid" error — `dataclasses` specifically checks whether a field's default is a `list`, `dict`, or `set` (the common mutable culprits) and refuses outright, rather than silently generating `HandWrittenTeam`'s bug on your behalf. It would rather fail loudly at class-definition time than let you ship a landmine.

## Step 5 — why the fix works

```python
@dataclass
class FixedTeam:
    name: str
    members: list = field(default_factory=list)
```

`field(default_factory=list)` doesn't store a shared list at all — it stores the **function** `list` itself, and calls it fresh, once per instance, at construction time:

```python
fixed_a = FixedTeam("Team A")
fixed_b = FixedTeam("Team B")
fixed_a.members.append("Alice")

print(fixed_a.members)   # ['Alice']
print(fixed_b.members)    # []  -- correctly empty, independent list
print(id(fixed_a.members) == id(fixed_b.members))   # False -- genuinely different objects
```

## The recurring pattern

This is the third time this exact "one object accidentally shared across many places" bug has shown up: mutable default **function** arguments (functions topic), mutable **class** attributes (classes-basics topic), and now mutable **dataclass field** defaults. Same root cause every time — a default expressed as a literal is created once, not per-use. `@dataclass` is simply the one case where Python refuses to even let you write the buggy version.
