# Ch03 — Explanation of `ch03_exercises.py`

Companion notes to [ch03_exercises.py](ch03_exercises.py) (Fluent Python Part I, Chapter 3 exercises). See [ch03_dictionaries_and_sets.md](ch03_dictionaries_and_sets.md) for the chapter lesson these build on.

## Exercise 1 — merging dicts & `setdefault` vs. `defaultdict`

```python
config = defaults | user_prefs
```

`|` merges two dicts into a brand-new one. When both have the same key, the **right-hand operand wins** — here `defaults` has `retries: 3` and `user_prefs` has `retries: 5`, and the merged result keeps `5`. Think of it as "apply `user_prefs` on top of `defaults`."

```python
def group_by_first_letter_setdefault(words):
    groups = {}
    for word in words:
        groups.setdefault(word[0], []).append(word)
    return groups
```

`word[0]` is the first character of the string (plain indexing, same as a list). `groups.setdefault(word[0], [])` does two things depending on whether that letter has been seen before:
- **Not seen yet:** inserts `word[0]: []` into `groups`, then returns that new empty list.
- **Already seen:** does nothing to `groups`, just returns the existing list for that letter.

Either way, `.append(word)` then runs on whatever list `setdefault` handed back — so the very first word for a letter creates the list, and every word after that just appends to it.

```python
def group_by_first_letter_defaultdict(words):
    groups = defaultdict(list)
    for word in words:
        groups[word[0]].append(word)
    return dict(groups)
```

`defaultdict(list)` takes a **factory function** (`list`, not `list()` — we pass the function itself, not a call to it) and remembers it. Every time `groups[word[0]]` is accessed and that key doesn't exist yet, the `defaultdict` automatically calls `list()` to create an empty list, inserts it under that key, and returns it — all before `.append(word)` even runs. This is the automated version of the exact `setdefault` dance above. `dict(groups)` at the end converts it back to a plain `dict` purely so the two results print identically and compare equal with `==`.

## Exercise 2 — hashability, and why `frozenset` exists

```python
cache = {}
try:
    cache[[1, 2]] = "x"
except TypeError as e:
    print("TypeError using a list as a key:", e)
```

A `list` is mutable, so Python refuses to hash it — trying to use one as a dict key raises `TypeError: unhashable type: 'list'` immediately, before anything is stored.

```python
def price_for_toppings(toppings, price_cache):
    key = frozenset(toppings)
    if key not in price_cache:
        print(f"  (computing price for {sorted(toppings)}...)")
        price_cache[key] = 8 + len(toppings) * 1.5
    return price_cache[key]
```

`frozenset(toppings)` converts whatever set of toppings you pass in into an immutable, hashable key — two different `set` objects with the same members produce *equal* frozensets (`frozenset({"cheese","olives"}) == frozenset({"olives","cheese"})` is `True`, since sets are unordered to begin with). The `if key not in price_cache` guard means the "computing price..." message only prints the first time a given combination is seen — calling it again with the same toppings (even as a differently-ordered/different `set` object) hits the cache instead.

```python
price_a = price_for_toppings({"cheese", "olives"}, price_cache)
price_b = price_for_toppings({"olives", "cheese"}, price_cache)
```

Two separate `set` literals, written with members in different order — but since they produce equal `frozenset` keys, the second call is a cache hit, which is why the "computing price..." line only printed once and `len(price_cache) == 1`.

```python
try:
    price_cache[{"cheese", "olives"}] = 10
except TypeError as e:
    print("TypeError using a set as a key:", e)
```

Same failure as the list earlier, same reason: a plain `set` is mutable, so it's unhashable too — only its immutable cousin `frozenset` is allowed as a key.

## Exercise 3 — set operations + live dict views

```python
subscribed & active_today    # {'bob', 'carol'}  -- in both
subscribed - active_today    # {'alice'}          -- in subscribed only
subscribed | active_today    # {'alice','bob','carol','dave'} -- in either
```

Direct set-theory operators, no loops needed — exactly the operations from the chapter lesson applied to a realistic "which users match this condition" question.

```python
scores = {"alice": 10, "bob": 20}
live_keys = scores.keys()
print("Keys before adding carol:", live_keys)
scores["carol"] = 30
print("Keys after adding carol: ", live_keys, "<- same view object, updated live")
```

`live_keys` is not a copy of the keys at the moment `.keys()` was called — it's a **view** that stays attached to `scores`. Mutating `scores` afterward (adding `"carol"`) is immediately reflected the next time `live_keys` is printed, even though `live_keys` itself was never reassigned. This is the practical proof of "views are live, not snapshots" from the chapter lesson.

## `main()`

Calls the three exercise functions in order with separating headers/blank lines — nothing new syntactically.
