"""
Chapter 2 exercises — An Array of Sequences (Fluent Python, Part I).

See ch02_array_of_sequences.py for the worked examples these exercises
build on.
"""


# ---------------------------------------------------------------------------
# Exercise 1 — records vs. lists (unpacking)
#
# Given a list of (name, age, city) tuples, loop over it using unpacking to
# print just name and city (ignore age). Separately, take a single
# (name, *scores) record and unpack it with *, then print the name along
# with the average of scores.
# ---------------------------------------------------------------------------

def exercise_1():
    people = [
        ("Alice", 30, "NYC"),
        ("Bob", 25, "LA"),
        ("Carol", 35, "Chicago"),
    ]

    # `_` is the conventional name for "a value I'm unpacking but don't need".
    # It's just a regular variable name, nothing magic, but every Python
    # reader recognizes it as "intentionally ignored".
    for name, _, city in people:
        print(f"{name} lives in {city}")

    print()

    record = ("Dave", 88, 92, 79, 95)
    student_name, *scores = record
    average = sum(scores) / len(scores)
    print(f"{student_name}'s average score: {average:.1f}")


# ---------------------------------------------------------------------------
# Exercise 2 — the aliasing trap, live
#
# Build a 3x3 board two ways: the broken [[' '] * 3] * 3 version and the
# fixed [[' '] * 3 for _ in range(3)] version. Write one function
# mark(board, row, col, symbol) and call it with the same (row, col) on
# both boards. Confirm the broken board marks every row; the fixed board
# marks only one.
# ---------------------------------------------------------------------------

def mark(board, row, col, symbol):
    board[row][col] = symbol
    return board


def exercise_2():
    broken_board = [[' '] * 3] * 3            # 3 references to the SAME row
    fixed_board = [[' '] * 3 for _ in range(3)]  # 3 INDEPENDENT rows

    mark(broken_board, 0, 0, 'X')
    mark(fixed_board, 0, 0, 'X')

    print("Broken board (every row changed):")
    for row in broken_board:
        print(row)

    print("Fixed board (only row 0 changed):")
    for row in fixed_board:
        print(row)


# ---------------------------------------------------------------------------
# Exercise 3 — sort()/sorted() and the += gotcha, together
#
# Given a list of dicts, use sorted() with a key function to produce a new
# list ordered by score descending, and confirm the original is untouched.
# Then += a new score onto a tuple and a list of scores, and use id()
# before/after on both to show the tuple gets rebound to a new object
# while the list stays the same object.
# ---------------------------------------------------------------------------

def get_score(student):
    return student["score"]


def exercise_3():
    students = [
        {"name": "Alice", "score": 85},
        {"name": "Bob", "score": 72},
        {"name": "Carol", "score": 91},
    ]

    sorted_students = sorted(students, key=get_score, reverse=True)

    print("Original order:       ", [s["name"] for s in students])
    print("Sorted by score desc: ", [s["name"] for s in sorted_students])

    print()

    scores_tuple = (85, 72, 91)
    tuple_id_before = id(scores_tuple)
    scores_tuple += (100,)   # no __iadd__ on tuple -> falls back to __add__,
                               # creating a brand NEW tuple
    tuple_id_after = id(scores_tuple)
    print("Tuple same object after +=:", tuple_id_before == tuple_id_after)  # False

    scores_list = [85, 72, 91]
    list_id_before = id(scores_list)
    scores_list += [100]      # calls __iadd__ -> mutates IN PLACE
    list_id_after = id(scores_list)
    print("List same object after +=: ", list_id_before == list_id_after)   # True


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
