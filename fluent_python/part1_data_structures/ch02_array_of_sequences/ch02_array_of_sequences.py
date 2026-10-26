"""
Chapter 2 — An Array of Sequences (Fluent Python, Part I).

Worked examples backing up the Chapter 2 lesson notes.
"""

# --- Comprehensions: Cartesian product ------------------------------------
colors = ["black", "white"]
sizes = ["S", "M", "L"]

# Nested for-clauses in a list comprehension behave like nested loops,
# evaluated left to right: outer loop is `color`, inner loop is `size`.
tshirts = [(color, size) for color in colors for size in sizes]


# --- Generator expression feeding another constructor directly -----------
symbols = "ABC"
# No intermediate list is built here -- values are produced one at a time.
codes = tuple(ord(symbol) for symbol in symbols)


# --- Tuples as records: unpacking -----------------------------------------
city, year, population = ("Tokyo", 2003, 32_450)

# Nested unpacking: the shape of the left side mirrors the right side.
(lon, lat), name = ((139.6, 35.6), "Tokyo")

# * grabs "everything else" into a list.
a, b, *rest = range(5)  # a=0, b=1, rest=[2, 3, 4]
first, *middle, last = range(5)  # first=0, middle=[1, 2, 3], last=4


# --- Slicing: assigning to a slice mutates in place -----------------------
numbers = list(range(10))
numbers[2:5] = [20, 30]  # replaces 3 elements with 2 -- length changes
del numbers[5:7]  # deletes a slice entirely


# --- The aliasing trap with * on nested lists ------------------------------
# DANGER: this creates 3 references to the SAME inner list.
broken_board = [["_"] * 3] * 3
broken_board[0][0] = "X"  # mutates every row, not just the first

# FIX: a comprehension builds 3 INDEPENDENT inner lists.
board = [["_"] * 3 for _ in range(3)]
board[0][0] = "X"  # only mutates the first row


# --- += behaves differently for mutable vs immutable sequences ------------
mutable_list = [1, 2, 3]
list_id_before = id(mutable_list)
mutable_list += [4, 5]  # calls __iadd__ -- mutates IN PLACE
list_same_object = id(mutable_list) == list_id_before  # True

immutable_tuple = (1, 2, 3)
tuple_id_before = id(immutable_tuple)
immutable_tuple += (4, 5)  # no __iadd__ on tuple -- falls back to __add__,
# creating a brand NEW tuple
tuple_same_object = id(immutable_tuple) == tuple_id_before  # False


# --- sort() (in place) vs sorted() (new list) ------------------------------
fruits = ["grape", "apple", "banana"]
fruits_sorted = sorted(fruits)  # new list; `fruits` itself is untouched
sort_return_value = fruits.sort()  # sorts `fruits` IN PLACE; returns None


def main():
    print("Cartesian product tshirts:", tshirts)
    print("Generator-built codes:", codes)
    print()

    print(f"city={city!r} year={year!r} population={population!r}")
    print(f"lon={lon} lat={lat} name={name!r}")
    print(f"a={a} b={b} rest={rest}")
    print(f"first={first} middle={middle} last={last}")
    print()

    print("numbers after slice assignment + deletion:", numbers)
    print()

    print("broken_board after mutating [0][0]:", broken_board)
    print("board (fixed) after mutating [0][0]:   ", board)
    print()

    print("mutable_list after +=:  ", mutable_list, "| same object:", list_same_object)
    print(
        "immutable_tuple after +=:",
        immutable_tuple,
        "| same object:",
        tuple_same_object,
    )
    print()

    print("fruits_sorted:", fruits_sorted)
    print("fruits after .sort():", fruits)
    print("fruits.sort() return value:", sort_return_value)


if __name__ == "__main__":
    main()
