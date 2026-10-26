## Chapter 3: Dictionaries and Sets

### Modern dict syntax — merging

You already know dict comprehensions (`{k: v for ...}`) and `**kwargs` in function definitions. The same `**` syntax also *unpacks* a dict into a new dict literal:

```python
defaults = {"color": "blue", "size": "M"}
overrides = {"size": "L"}
merged = {**defaults, **overrides}   # {"color": "blue", "size": "L"} — later keys win
```

Since Python 3.9, there's dedicated syntax for this: `|` merges two dicts into a *new* one, `|=` merges in place:

```python
merged = defaults | overrides     # new dict, same result as the ** version above
defaults |= overrides              # mutates `defaults` in place
```

### Hashability — what's actually allowed as a dict key or set member

Not every value can be a dict key or live inside a set — it must be **hashable**. Immutable types (`str`, `int`, `float`, `tuple` of hashables, `frozenset`) are hashable. Mutable types (`list`, `dict`, `set`) are **not**:

```python
d = {}
d[[1, 2]] = "x"     # TypeError: unhashable type: 'list'
```

**Why:** a hash table (which is what `dict`/`set` are, internally) finds your key by computing `hash(key)` once, at insertion time, and using that to decide where to store it. If the key's value — and therefore its hash — could change *after* insertion, the table would no longer know where to look for it. Python prevents this entire class of bug by refusing mutable types as keys outright, rather than letting you corrupt a dict silently.

### Handling missing keys without `try`/`except` everywhere

```python
d = {"a": 1}
d["b"]                    # KeyError: 'b'
d.get("b")                  # None — no error
d.get("b", 0)                # 0 — your own default
d.setdefault("b", 0)          # inserts "b": 0 if missing, THEN returns the value
```

`setdefault` is the idiomatic way to build up grouped data in one pass:

```python
groups = {}
for word in ["cat", "car", "dog", "do"]:
    groups.setdefault(word[0], []).append(word)
# {'c': ['cat', 'car'], 'd': ['dog', 'do']}
```

`collections.defaultdict` automates this exact pattern — you give it a *factory function* to call whenever a missing key is accessed:

```python
from collections import defaultdict

groups = defaultdict(list)     # list() is the factory — called automatically on a miss
for word in ["cat", "car", "dog", "do"]:
    groups[word[0]].append(word)   # no setdefault needed — missing key auto-creates []
```

Under the hood, `defaultdict` works by implementing yet another dunder hook: `__missing__`. When `dict.__getitem__` can't find a key, it checks whether the object defines `__missing__` and calls that instead of raising `KeyError`. Same theme as Chapter 1 — "magic" behavior is always a specific method hook, and now you've seen it apply to a built-in type's own subclassing mechanism, not just your own classes.

### A few practical `dict` variations from `collections`

- **`Counter`** — a dict subclass built for counting:
  ```python
  from collections import Counter
  Counter("mississippi")          # Counter({'i': 4, 's': 4, 'p': 2, 'm': 1})
  Counter("mississippi").most_common(2)   # [('i', 4), ('s', 4)]
  ```
- **`ChainMap`** — views several dicts as one, *without* copying/merging them — useful for "defaults + overrides" layering where you want changes to the underlying dicts to stay visible.
- **`OrderedDict`** — mostly historical now that plain `dict` preserves insertion order (guaranteed since 3.7). One real difference remains: `OrderedDict`'s `==` cares about order; plain `dict`'s doesn't (`{"a":1,"b":2} == {"b":2,"a":1}` is `True` for plain dicts).

No single C# equivalent for `Counter`/`ChainMap` — closest is composing LINQ (`GroupBy().ToDictionary(...)` for counting).

### Dictionary views are live, not snapshots

```python
d = {"a": 1, "b": 2}
keys = d.keys()
d["c"] = 3
print(keys)    # dict_keys(['a', 'b', 'c']) — the view updated automatically!
```

`.keys()`, `.values()`, `.items()` return **view objects**, not copies. They stay in sync with the dict even after you've captured them in a variable. `dict_keys` and `dict_items` also support set-style operations: `d1.keys() & d2.keys()` gives keys common to both.

### Immutable dicts

```python
from types import MappingProxyType

internal = {"a": 1}
public_view = MappingProxyType(internal)
public_view["a"] = 2     # TypeError: 'mappingproxy' object does not support item assignment
```

A read-only *view* over a real dict — like C#'s `ReadOnlyDictionary<TKey, TValue>`. Useful for exposing internal state to callers without letting them mutate it; mutating the original `internal` dict still shows up through `public_view`, since it's a view, not a copy.

### Sets — real set-theory operations

```python
a = {1, 2, 3}
b = {2, 3, 4}

a | b    # {1, 2, 3, 4}   — union
a & b    # {2, 3}          — intersection
a - b    # {1}             — difference (in a, not in b)
a ^ b    # {1, 4}          — symmetric difference (in one or the other, not both)
```

The most common real-world idiom: fast membership/overlap checking.

```python
list1 = [1, 2, 3, 4, 5]
list2 = [4, 5, 6, 7, 8]
common = set(list1) & set(list2)   # {4, 5} — far more idiomatic than nested loops
```

C# equivalent: `HashSet<T>` with `UnionWith`/`IntersectWith`/`ExceptWith` (mutating) or LINQ's `Union`/`Intersect`/`Except` (non-mutating).

### `frozenset` — the hashable, immutable set

```python
frozenset([1, 2, 3])
```

A `set` is mutable, therefore unhashable — you can't put a `set` inside another `set`, or use it as a dict key, for exactly the same reason a `list` can't be a dict key. `frozenset` is set's immutable counterpart, and *is* hashable — so it can be nested inside another set, or used as a dict key. No direct equivalent in the C# base class library (closest: `ImmutableHashSet<T>` from `System.Collections.Immutable`).

### Why all of this is fast: O(1) lookups

Internally, `dict`/`set` are hash tables — a key's `hash()` value determines roughly where it's stored, so checking membership or looking up a value doesn't require scanning every item like a `list` does. That's *why* `x in some_set` is dramatically faster than `x in some_list` for large collections, and *why* "convert to a set first" is such a common performance idiom.
