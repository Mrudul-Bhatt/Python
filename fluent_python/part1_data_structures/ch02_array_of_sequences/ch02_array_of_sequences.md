## Chapter 2: An Array of Sequences

### The big picture: two independent ways to categorize sequences

Python groups sequence types along two separate axes. Mixing these up is a common source of confusion, so let's keep them clearly separate:

**Axis 1 — container vs. flat:**
- **Container sequences** (`list`, `tuple`, `collections.deque`) hold *references* to the objects inside them — which can be of any, even mixed, types. Like a `List<object>` in C# holding pointers to heap objects.
- **Flat sequences** (`str`, `bytes`, `bytearray`, `array.array`) store the actual values packed directly in their own memory — more compact, but restricted to one primitive kind of value (characters, bytes, numbers). Closer to a C# `char[]` or `byte[]`.

**Axis 2 — mutable vs. immutable:**
- Mutable: `list`, `bytearray`, `array.array`, `collections.deque`
- Immutable: `tuple`, `str`, `bytes`

So `list` and `tuple` are both containers, but one's mutable and one isn't — same shape, different contract.

### List comprehensions, revisited — Cartesian products and feeding other constructors

You already know the basic form. Two extensions worth knowing:

```python
colors = ['black', 'white']
sizes = ['S', 'M', 'L']
tshirts = [(color, size) for color in colors for size in sizes]
# evaluates like nested loops, LEFT-to-right: outer loop is `color`, inner is `size`
```

A **generator expression** (same syntax, `()` instead of `[]`) can feed directly into another sequence's constructor without ever building an intermediate list in memory:

```python
tuple(ord(symbol) for symbol in 'ABC')      # (65, 66, 67) — no list built first
```

### Tuples are two different things wearing one name

This is the most important conceptual point in the chapter. The same `tuple` type is used for two genuinely different purposes:

1. **An immutable list** — a fixed, read-only sequence of similar items.
2. **A record** — a fixed number of fields where *position* carries meaning, e.g. `('Tokyo', 2003, 32_450)` meaning `(city, year, population)`.

Unpacking is how you read a tuple-as-record:

```python
city, year, pop = ('Tokyo', 2003, 32_450)

# nested unpacking — structure of the left side mirrors the right side
(lon, lat), name = ((139.6, 35.6), 'Tokyo')

# * grabs "everything else" into a list
a, b, *rest = range(5)     # a=0, b=1, rest=[2, 3, 4]
a, *middle, z = range(5)   # a=0, middle=[1, 2, 3], z=4
```

C#'s tuple deconstruction (`var (a, b) = tuple;`) only handles the fixed-arity case — the `*rest` capture-the-remainder trick has no real C# equivalent.

### Slicing, one level deeper

`s[a:b:c]` is actually sugar for `s[slice(a, b, c)]` — a `slice` is a real object. For mutable sequences, you can also **assign to a slice**, which can change the sequence's length:

```python
l = list(range(10))
l[2:5] = [20, 30]    # replaces 3 elements with 2 — l is now shorter!
del l[5:7]            # delete a slice entirely
```

### The aliasing trap with `*` on nested lists

```python
row = ['_'] * 3          # fine: ['_', '_', '_'] — three copies of an immutable string
board = [row] * 3         # DANGER: 3 references to the SAME list object
board[0][0] = 'X'         # mutates ALL three rows — not just the first!
```

This is the **exact same "shared reference" gotcha** as the mutable-default-argument trap (functions topic) and the mutable class-attribute trap (classes topic) — assignment in Python binds a name to an object, it never copies. It keeps showing up because it's one idea, not three unrelated ones. The fix:

```python
board = [['_'] * 3 for _ in range(3)]   # a comprehension builds 3 INDEPENDENT lists
```

### `+=` behaves differently depending on mutability

```python
l = [1, 2, 3]
l += [4, 5]        # calls l.__iadd__([4, 5]) — mutates l IN PLACE, same object

t = (1, 2, 3)
t += (4, 5)         # tuples have no __iadd__, so this falls back to __add__,
                     # creating a brand NEW tuple and rebinding t to it
```

Another dunder-method hook, same pattern as Chapter 1 — `+=` isn't one fixed behavior, it's `__iadd__` if present, else `__add__`.

### `sort()` vs `sorted()` — in place vs. new list

```python
fruits = ['grape', 'apple', 'banana']
sorted(fruits)       # returns a NEW sorted list; fruits is untouched
fruits.sort()          # sorts fruits IN PLACE; returns None
```

Classic bug: `fruits = fruits.sort()` sets `fruits` to `None`, because `.sort()`'s return value is `None` by design (a convention Python uses for "this function mutates and returns nothing," same as `list.append()`). Both accept `key=` for custom ordering and `reverse=True`.

### When `list` isn't the right tool (brief mention)

- `array.array` — for huge sequences of *numbers only*, far more memory-compact than `list`.
- `collections.deque` — a double-ended queue with O(1) appends/pops from *both* ends (`list` is O(n) to insert/remove from the front).

