## Chapter 6: Object References, Mutability, and Recycling

This chapter is the formal explanation behind nearly every "gotcha" hit earlier — the aliased board in Chapter 2, the mutable class attribute in syntax foundations, and the mutable dataclass field in Chapter 5. It gives the actual underlying mechanism, and it's arguably the single most important mental-model shift coming from C#.

### Variables are labels, not boxes

Most languages (including how C# is often taught) encourage thinking of a variable as a box that *holds* a value. Python explicitly doesn't work this way. A variable is a **name/label attached to an object that exists independently** — assignment never copies a value into a box; it just points a name at an object that's already there.

```python
a = [1, 2, 3]
b = a            # b is now ANOTHER label on the SAME object -- nothing was copied
b.append(4)
print(a)          # [1, 2, 3, 4]  -- visible through `a` too, because it's the same object
```

**C# framing that'll click fastest for you:** this is *exactly* how C# reference types (any `class`) already behave — `var b = a;` on two `List<int>` variables also makes `b` reference the same list. The difference is Python has **no value types at all** — there's no `int`/`struct` split where assignment copies. Every single Python object, including small integers, follows this reference-label model. You just don't normally notice it with `int`/`str`/`tuple` because they're *immutable* — you can't mutate them in place to expose the sharing, so it looks like a copy even though it isn't.

### Identity vs. equality: `is` vs. `==`

```python
charles = {"name": "Charles L. Dodgson", "born": 1832}
lewis = charles                   # an ALIAS -- same object, two names

lewis is charles                   # True  -- same object (id() comparison)
lewis == charles                    # True  -- same object, so equal values too

lewis["balance"] = 950
charles                              # ALSO shows 'balance': 950 -- same dict!
```

`is` checks **identity** — are these literally the same object in memory (`id(a) == id(b)`)? `==` checks **equality** — do they have the same value, via `__eq__`? Two *different* dicts with identical contents are `==` but not `is`. This is also why `is None` (from syntax foundations topic 1) is both correct and faster than `== None` — there's only ever one `None` object, so identity is exactly what you want to check, and it skips calling `__eq__` entirely.

### Tuples are only *shallowly* immutable

```python
t1 = (1, 2, [30, 40])
t1[-1].append(99)        # LEGAL -- mutates the list living INSIDE the tuple
print(t1)                  # (1, 2, [30, 40, 99])
```

A tuple's immutability only protects *which objects it references* — you can never make `t1[0]` point at something else. It says nothing about whether those referenced objects are themselves mutable. If a tuple holds a list, that list can still change.

### Shallow copies — the formal name for the Chapter 2 aliasing trap

```python
l1 = [3, [55, 44], (7, 8, 9)]
l2 = list(l1)        # a shallow copy -- l1 is not l2, but...
l2[1].append(100)
print(l1)              # [3, [55, 44, 100], (7, 8, 9)]  -- l1 changed too!
```

`list(l1)`, `l1[:]`, and `l1.copy()` all create a **new outer container**, but every item *inside* it is still the exact same object as in the original — only one level deep is copied. This is precisely what went wrong with `[['_'] * 3] * 3` back in Chapter 2: the outer list was "new" in the sense of being three slots, but all three slots referenced the identical inner list.

### Deep copies — when you need full independence

```python
import copy
l2 = copy.deepcopy(l1)    # recursively copies EVERYTHING, at every nesting level
l2[1].append(100)
print(l1)                   # unaffected -- fully independent now
```

### Function arguments: "call by sharing" (not pass-by-value, not pass-by-reference)

```python
def add_item(basket, item):
    basket.append(item)       # mutates the SAME object the caller passed in

def replace_basket(basket):
    basket = ["new"]           # REBINDS the local name -- caller's variable is untouched

cart = ["apple"]
add_item(cart, "banana")
print(cart)                     # ['apple', 'banana']  -- mutation visible to caller

replace_basket(cart)
print(cart)                     # ['apple', 'banana']  -- unaffected! only the LOCAL name changed
```

Python's parameter passing is neither C#'s default-by-value nor its `ref`/`out`. The parameter becomes a *new alias* for whatever object was passed: mutating *through* it is visible to the caller (same object), but *rebinding* the parameter name to point at a different object only affects that local name, not the caller's variable. **C# framing:** identical to passing a `class` reference in C# without `ref`/`out` — mutate the object, caller sees it; reassign the local parameter variable, caller doesn't. Python just applies this uniformly to everything, since there's no value-type alternative.

### The payoff: mutable default arguments, mechanically explained

This bug has now shown up three separate times across this conversation — function defaults, class attributes, dataclass fields. Here's the actual mechanism: a default value like `basket=[]` in `def add_item(item, basket=[])` is evaluated **once**, when the `def` statement itself runs, and stored as an attribute on the function object (`add_item.__defaults__`). Every call that doesn't supply its own `basket` gets handed that *same* stored list — because a default isn't re-evaluated per call, it's just read off the function object, which was only ever built once.

```python
def add_item(item, basket=[]):
    basket.append(item)
    return basket

add_item.__defaults__    # ([],)  -- this tuple holds the ACTUAL shared list object
```

This is the formal version of the mechanism behind every "shared mutable reference" gotcha already debugged hands-on — this chapter is really just naming it.

### Brief notes: `del` and tuple caching

`del x` doesn't delete an object — it removes *the name `x`*. The underlying object is only reclaimed once nothing references it anymore (reference counting in CPython, plus a cycle collector for reference cycles — not going deep into GC internals here). Also worth knowing: CPython caches and reuses some small immutable objects (small ints, short strings) as a memory optimization, which is why `a is b` can sometimes surprisingly be `True` for two separately-written integer literals — an implementation detail, not something to rely on in real code.
