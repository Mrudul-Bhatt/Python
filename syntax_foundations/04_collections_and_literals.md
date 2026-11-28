# 4. Core collections & literals: list, tuple, dict, set, slicing, comprehensions

Part of the "0.5 Python Syntax Foundations" crash course in [03_PYTHON_PHASE_PLAN.md](../PLANNING_DOCS/03_PYTHON_PHASE_PLAN.md).

## Quick comparison

| Python | C# rough equivalent | Mutable? | Ordered? | Duplicates? |
|---|---|---|---|---|
| `list` | `List<T>` | Yes | Yes | Yes |
| `tuple` | `ValueTuple` | No | Yes | Yes |
| `dict` | `Dictionary<TKey,TValue>` | Yes | Yes (insertion order, since 3.7) | Keys unique |
| `set` | `HashSet<T>` | Yes | No | No |

## `list` — the default general-purpose sequence

```python
numbers = [1, 2, 3]       # literal syntax
numbers.append(4)         # mutable
numbers[0] = 10           # index assignment
```

Unlike a C# array (fixed size) or even `List<T>` (homogeneous by generic type), a Python list can hold mixed types — `[1, "two", 3.0]` is legal, though mixing types isn't idiomatic unless intentional.

## `tuple` — immutable, fixed-size, "a record of related values"

```python
point = (3, 4)
x, y = point            # unpacking
point[0] = 10            # TypeError: tuples don't support item assignment
```

Closest C# equivalent: `(int x, int y) point = (3, 4);` — a `ValueTuple`. Tuples are commonly used for multiple return values (see topic 3) and as dict keys, since they're hashable and lists aren't.

Watch out: a single-element tuple needs a trailing comma — `(1,)`. Without the comma, `(1)` is just the int `1` in parentheses.

## `dict` — key/value mapping

```python
person = {"name": "Alice", "age": 30}
person["age"]             # 30
person["city"] = "NYC"    # add/update
for key, value in person.items():
    print(key, value)
```

Like `Dictionary<string, object>`, but with built-in literal syntax `{}`. Keys must be hashable (strings, numbers, tuples — not lists/dicts).

## `set` — unordered, unique elements

```python
tags = {"python", "csharp", "python"}   # duplicates collapse -> {"python", "csharp"}
tags.add("ai")
"python" in tags                          # O(1) membership check, like HashSet<T>.Contains
```

Watch out: `{}` is an empty **dict**, not an empty set. An empty set must be written `set()`.

## Indexing and slicing

Works on `list`, `tuple`, `str` — any sequence.

```python
s = [10, 20, 30, 40, 50]
s[0]       # 10   (first)
s[-1]      # 50   (last — negative indices count from the end)
s[1:3]     # [20, 30]        (stop is exclusive)
s[:2]      # [10, 20]        (from the start)
s[2:]      # [30, 40, 50]    (to the end)
s[::2]     # [10, 30, 50]    (step of 2)
s[::-1]    # [50, 40, 30, 20, 10]   (reversed)
```

No real C# equivalent syntax — closest is `list.GetRange()` or LINQ `Skip()/Take()`. This is exactly the mechanism `FrenchDeck.__getitem__` was delegating to back in Chapter 1.

## Comprehensions — build a collection in one expression

One of the most idiomatic "Pythonic" constructs. Roughly LINQ-flavored, but built into the syntax rather than method chaining.

```python
squares = [n**2 for n in range(10)]                             # list comprehension
evens = [n for n in range(20) if n % 2 == 0]                     # with a filter
lookup = {n: n**2 for n in range(5)}                             # dict comprehension
unique_lengths = {len(word) for word in ["hi", "bye", "ok"]}     # set comprehension
```

Equivalent LINQ, for comparison:
```csharp
var squares = Enumerable.Range(0, 10).Select(n => n * n).ToList();
var evens = Enumerable.Range(0, 20).Where(n => n % 2 == 0).ToList();
```

A comprehension is sugar for a for-loop that builds a collection, but it's considered more idiomatic than writing the explicit loop. This exact pattern already appeared in `FrenchDeck.ranks`/`suits` in Chapter 1.

There's also a *generator expression* — same syntax, but with `()` instead of `[]` — which produces values lazily instead of building the whole collection in memory: `(n**2 for n in range(10))`. We'll cover this properly under iterators/generators in Fluent Python Part IV; for now just recognize the syntax.

## Unpacking

```python
a, b = [1, 2]
a, b = b, a                    # swap — no temp variable needed!
first, *rest = [1, 2, 3, 4]    # first=1, rest=[2, 3, 4]
```

The swap idiom (`a, b = b, a`) has no clean C# equivalent — you'd normally need a temp variable.

## Exercise

Given a list of `(name, score)` tuples, write a list comprehension that extracts names where `score >= 60`, a dict comprehension mapping `name -> score`, and a set comprehension of unique score values. Then practice slicing: reverse the list, grab every other element, and grab the last 3 elements using negative indices.
