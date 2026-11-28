# 2. Control flow: if/elif/else, for, while, indentation

Part of the "0.5 Python Syntax Foundations" crash course in [03_PYTHON_PHASE_PLAN.md](../PLANNING_DOCS/03_PYTHON_PHASE_PLAN.md).

## Indentation defines blocks — no braces

In C#, blocks are delimited by `{ }`; indentation is just style. In Python, indentation **is** the block structure. A colon `:` opens a block, and consistent indentation (4 spaces, by convention) is what the interpreter uses to know what's inside it.

```python
if x > 0:
    print("positive")      # indented → inside the if-block
    print("still inside")
print("outside the if")    # not indented → outside the if-block
```

## `if` / `elif` / `else`

`elif` replaces "else if". No parentheses required around the condition.

```python
if score >= 90:
    grade = "A"
elif score >= 80:
    grade = "B"
else:
    grade = "C"
```

## Ternary expression — order is reversed from C#

C#: `cond ? x : y`. Python: `x if cond else y`.

```python
status = "pass" if score >= 60 else "fail"
```

## No block scoping — a real gotcha coming from C#

In C#, a variable declared inside an `if`/`for` block doesn't exist outside it. Python has **no block scope** for `if`/`for`/`while` — only function scope. A name assigned inside an `if` or `for` leaks into the surrounding scope.

```python
if True:
    message = "hello"
print(message)   # works — prints "hello". Would NOT compile in C# (out of scope there).
```

This matters most for loops — the loop variable still exists after the loop ends.

## `for` loops — iterate over things, not count things

Python's `for` is really "for each" — like C#'s `foreach`, not C#'s counting `for (int i=0; i<n; i++)`. That counting syntax doesn't exist in Python at all.

```python
for card in deck:          # like: foreach (var card in deck)
    print(card)

for i in range(5):          # 0,1,2,3,4 — like for (int i=0; i<5; i++)
    print(i)

for i in range(2, 10, 2):   # start, stop (exclusive), step → 2,4,6,8
    print(i)

for index, card in enumerate(deck):   # idiomatic way to get index + value together
    print(index, card)
```

## `while` loops — same concept as C#, but no `++`/`--`

```python
n = 5
while n > 0:
    print(n)
    n -= 1          # Python has NO ++ or -- operators at all. Always n -= 1 / n += 1.
```

## `break` / `continue` — same as C#

```python
for n in range(10):
    if n == 5:
        break
    if n % 2 == 0:
        continue
    print(n)
```

## A Python-only quirk: `for`/`while` ... `else`

Doesn't exist in C#. The `else` after a loop runs only if the loop finished **without** hitting `break` — a clean way to express "search found nothing."

```python
for card in deck:
    if card.rank == 'A':
        print("found an ace")
        break
else:
    print("no ace in this deck")   # runs only if the loop never broke
```

## Heads-up on `switch`

C# has `switch`. Python 3.10+ has `match`/`case` — covered properly later in Fluent Python Ch. 18. `if`/`elif`/`else` covers everything you need for now.

## Exercise

Write FizzBuzz using `for`/`range`/`if`/`elif`/`else`. Then write a second small script that searches a list for a target value using `for...else` to print either `"found"` or `"not found"`.
