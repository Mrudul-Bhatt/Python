# Ch02 — Explanation of `ch02_exercises.py`

Companion notes to [ch02_exercises.py](ch02_exercises.py) (Fluent Python Part I, Chapter 2 exercises). See [ch02_array_of_sequences.md](ch02_array_of_sequences.md) for the chapter lesson these build on.

## Exercise 1 — `exercise_1()`: records vs. lists (unpacking)

```python
people = [
    ("Alice", 30, "NYC"),
    ("Bob", 25, "LA"),
    ("Carol", 35, "Chicago"),
]

for name, _, city in people:
    print(f"{name} lives in {city}")
```

Each tuple in `people` is unpacked into three names per loop iteration: `name`, `_`, `city`. You *must* provide a name for every position — Python has no "skip this slot" syntax — so the convention is to name the one you don't care about `_`. It's a completely ordinary variable (you could technically do `print(_)` afterward and see `30`, then `25`, then `35`), but every Python reader recognizes `_` as "intentionally discarded."

```python
record = ("Dave", 88, 92, 79, 95)
student_name, *scores = record
average = sum(scores) / len(scores)
print(f"{student_name}'s average score: {average:.1f}")
```

`student_name, *scores = record` is starred unpacking: `student_name` takes the first item, `*scores` scoops up *everything else* into a list — here, `[88, 92, 79, 95]`. `sum(scores) / len(scores)` is total ÷ count. The `:.1f` inside the f-string is a format spec meaning "show as a fixed-point number with 1 decimal place."

## Exercise 2 — `mark()` and `exercise_2()`: the aliasing trap, live

```python
def mark(board, row, col, symbol):
    board[row][col] = symbol
    return board
```

Takes a board (a list of lists), mutates one cell in place via nested indexing, and returns it. The `return board` is a convenience — it's the *same* object that was passed in, already mutated by the time we return it (lists are passed by reference, not copied).

```python
broken_board = [[' '] * 3] * 3
fixed_board = [[' '] * 3 for _ in range(3)]
```

- `[' '] * 3` makes one list `[' ', ' ', ' ']`. Multiplying *that* by 3 (`[row] * 3`) doesn't create three independent rows — it creates a list containing **three references to that same one row object**.
- The comprehension version runs `[' '] * 3` **fresh, three separate times** (once per loop iteration), so each row is its own independent list.

```python
mark(broken_board, 0, 0, 'X')
mark(fixed_board, 0, 0, 'X')
```

Both calls only touch "row 0, column 0." But since `broken_board`'s three "rows" are really the same list wearing three names, mutating it through *any* row index changes all of them at once — which is exactly what the printed output showed: `'X'` appeared in every row of `broken_board`, but only row 0 of `fixed_board`.

## Exercise 3 — `get_score()` and `exercise_3()`: `sort()`/`sorted()` and the `+=` gotcha

```python
def get_score(student):
    return student["score"]
```

A small named function used as the `key=` argument to `sorted()` — it tells `sorted()` "when comparing two students, compare this value instead of the dict itself" (you can't directly compare two dicts with `<`).

```python
sorted_students = sorted(students, key=get_score, reverse=True)
```

`sorted()` always returns a **new** list — `students` itself is never touched, which the printed output confirms (`Original order` stayed `Alice, Bob, Carol`). `key=get_score` means "sort by each student's score," and `reverse=True` flips it to descending.

```python
scores_tuple = (85, 72, 91)
tuple_id_before = id(scores_tuple)
scores_tuple += (100,)
tuple_id_after = id(scores_tuple)
print("Tuple same object after +=:", tuple_id_before == tuple_id_after)  # False
```

`id(x)` returns a number that uniquely identifies *that specific object in memory* — two different objects always have different ids, even if their values are equal. Tuples have no `__iadd__`, so `scores_tuple += (100,)` falls back to `__add__`, which builds a brand-new tuple `(85, 72, 91, 100)` and rebinds the name `scores_tuple` to point at it. Old and new ids differ → `False`.

```python
scores_list = [85, 72, 91]
list_id_before = id(scores_list)
scores_list += [100]
list_id_after = id(scores_list)
print("List same object after +=: ", list_id_before == list_id_after)   # True
```

Lists *do* have `__iadd__`, so `+=` here mutates the existing list object directly — no new object is created, so the id before and after is identical → `True`. Same `+=` syntax, genuinely different mechanism underneath, purely because of what each type implements.

## `main()`

Just calls the three exercise functions in order with separating headers/blank lines — nothing new syntactically.
