## Module 0 — Python refresher: the Python that Pydantic relies on

**Docs:** this module has no matching docs page. It prepares you for the Pydantic docs at [pydantic.dev/docs/validation/latest](https://pydantic.dev/docs/validation/latest/), which assume you already know the Python below. (Plan: [04_PYDANTIC_DEEP_DIVE_PLAN.md](../../../PLANNING_DOCS/04_PYDANTIC_DEEP_DIVE_PLAN.md).)

**What you'll learn**
- What problem Pydantic solves, and why plain Python doesn't solve it.
- The Python pieces that every Pydantic model is built from: classes, inheritance, annotations, type hints, keyword arguments, dicts and JSON, exceptions, classmethods, and decorators.
- How to run and read tests with pytest, which every later module uses.

**How to use this module.** Read a section, then find the function with the same number in [refresher_examples.py](refresher_examples.py). Every output shown below comes from actually running that file:

```powershell
uv run python applied/pydantic_deep_dive/m00_python_refresher/refresher_examples.py
```

### New words

| Word | Meaning |
|---|---|
| **class** | A blueprint that describes a kind of object, e.g. `Dog`. |
| **instance** (object) | One thing made from a class, e.g. `Dog("Rex", 3)`. |
| **attribute** | A value stored on an object, read with a dot: `rex.name`. |
| **method** | A function that belongs to a class, called with a dot: `rex.describe()`. |
| **inheritance** | Building a class on top of another, so it gets that class's attributes and methods. |
| **annotation** / **type hint** | A note written after a name, e.g. `year: int`, saying what type it should be. |
| **exception** | Python's way of signalling an error: it stops normal execution until something catches it. |
| **validation** | Checking that data has the shape and types you expect *before* you use it. |
| **test** | A small function that runs your code and checks the result automatically. |

### 1. The problem Pydantic solves

Data from **outside** your program — a JSON response from an API, a web form, an environment variable — arrives as text. You can't control what's in it. Here an API sends the year as the string `"2021"` instead of the number `2021`:

```python
def years_since(title: str, year: int) -> str:
    return f"{title} came out {2026 - year} years ago"

raw = '{"title": "Dune", "year": "2021"}'
data = json.loads(raw)
years_since(data["title"], data["year"])
```
```
data from outside: {'title': 'Dune', 'year': '2021'}
type of data['year']: str
years_since() failed inside: unsupported operand type(s) for -: 'int' and 'str'
```

The function says `year: int`, but **Python never checks type hints when the code runs.** The string gets in, and the program only fails later, deep inside the function, with a confusing message about `-`. In a real program that failure might happen far from where the bad data came in, or not happen at all and quietly produce a wrong result.

**This is the problem Pydantic solves.** You describe the shape of your data once, as a class with type hints. Pydantic checks incoming data against that description at the door, converting safe cases like `"2021"` to `2021` and rejecting bad ones with a clear error. After that, your code can trust the data.

**C# comparison:** in C#, the compiler enforces `int year`, and `JsonSerializer.Deserialize` throws if the JSON has the wrong type. Python has neither by default. Pydantic adds the runtime check that C# gives you for free.

### 2. Classes and instances

A **class** is a blueprint; an **instance** is one object built from it.

```python
class Dog:
    def __init__(self, name: str, age: int) -> None:
        self.name = name
        self.age = age

    def describe(self) -> str:
        return f"{self.name} is {self.age} years old"

rex = Dog("Rex", 3)
fido = Dog("Fido", 5)
```
```
Rex is 3 years old
Fido is 5 years old
rex.name: Rex
after rex.age = 4: Rex is 4 years old | Fido is 5 years old
type(rex): Dog | isinstance(rex, Dog): True
```

- **`__init__`** runs automatically when you write `Dog("Rex", 3)`. It's the constructor.
- **`self`** is the object being built, or the one a method was called on. `self.name = name` stores a value on that particular object.
- **Each instance has its own attributes.** Changing `rex.age` didn't touch `fido`.
- **`isinstance(rex, Dog)`** asks "is `rex` a `Dog`?"

**C# comparison:** `__init__` is the constructor and `self` is `this`. The difference is that Python makes `self` an explicit first parameter of every method, where C# hides `this`.

### 3. Inheritance

`class Cat(Animal)` means "a `Cat` is a kind of `Animal`". `Cat` automatically gets everything `Animal` has, and can replace (**override**) parts of it.

```python
class Animal:
    def __init__(self, name: str) -> None:
        self.name = name
    def describe(self) -> str:
        return f"{self.name} is an animal"
    def speak(self) -> str:
        return "..."

class Cat(Animal):
    def speak(self) -> str:
        return "Meow"
```
```
tom.describe(): Tom is an animal
tom.speak():    Meow
isinstance(tom, Cat): True | isinstance(tom, Animal): True
issubclass(Cat, Animal): True
```

`Cat` never wrote an `__init__` or a `describe`, yet `Cat("Tom")` and `tom.describe()` work. They come from `Animal`. Only `speak` was overridden.

**Where Pydantic uses this:** every Pydantic model starts with `class Movie(BaseModel):`. `BaseModel` is a class that Pydantic gives you. By inheriting from it, your class gets an `__init__` that validates its input, plus methods like `model_dump()`, without you writing any of that. Module 1 starts exactly there.

**C# comparison:** `class Cat(Animal)` is `class Cat : Animal`. Python methods can always be overridden; there's no `virtual`/`override` keyword pair.

### 4. Annotations in a class body

You can write annotations in a class body **without giving a value**:

```python
class MovieShape:
    title: str
    year: int
```
```
MovieShape.__annotations__: {'title': 'str', 'year': 'int'}
hasattr(MovieShape, 'title'): False
shape.title raises AttributeError: 'MovieShape' object has no attribute 'title'
```

On their own, these lines **create nothing**. `MovieShape` has no `title` attribute, and neither do its instances. Python only records them in a dict called `__annotations__`: field name to type.

**Why this matters:** this is exactly how a Pydantic model lists its fields. When you write `class Movie(BaseModel): title: str`, `BaseModel` **reads those annotations** and builds everything from them: the `__init__`, the validation, the output. The annotations are your instructions to Pydantic.

### 5. Type hints

A type hint says what type a value should be:

| Hint | Means |
|---|---|
| `int`, `float`, `str`, `bool` | a whole number, a decimal number, text, True/False |
| `list[str]` | a list whose items are strings, e.g. `["sci-fi", "drama"]` |
| `dict[str, int]` | a dict with string keys and int values, e.g. `{"Dune": 2021}` |
| `float \| None` | a float, **or** `None` (Python's "no value") |
| `-> str` (after a function's parameters) | what the function returns |

```python
def double(x: int) -> int:
    return x * 2

def find_rating(title: str) -> float | None:
    ratings = {"Dune": 8.0, "Up": 8.3}
    return ratings.get(title)
```
```
double(21):   42
double('ab'): 'abab'
find_rating('Dune'):   8.0
find_rating('Cats 2'): None
```

`double("ab")` should have been an error, but Python ran it: `"ab" * 2` is `"abab"`. **Type hints are not checked when the program runs.** A separate tool, `mypy`, reads them before you run anything and would flag that call. That's why the line carries a `# type: ignore[arg-type]` comment in the file. Pydantic is different from both: it checks the hints on its models **while the program runs**, on real data.

**C# comparison:** a C# type is enforced by the compiler; a Python type hint is closer to documentation that tools can check. `float | None` is like `double?`.

### 6. Keyword arguments and `**` unpacking

You can pass arguments by position, or **by name** (keyword arguments), in any order:

```python
def make_label(title: str, year: int, rating: float = 0.0) -> str:
    return f"{title} ({year}) rated {rating}"

make_label("Dune", 2021, 8.0)               # positional
make_label(year=2021, title="Dune")         # keywords; rating uses its default
data = {"title": "Dune", "year": 2021, "rating": 8.0}
make_label(**data)                          # ** turns the dict into keyword arguments
```
```
positional: Dune (2021) rated 8.0
keywords:   Dune (2021) rated 0.0
**data:     Dune (2021) rated 8.0
unknown key -> TypeError: make_label() got an unexpected keyword argument 'director'
```

- **`rating: float = 0.0`** has a default, so callers can leave it out.
- **`**data`** unpacks a dict: each key becomes `key=value` in the call. A key the function doesn't know (`director`) is an error.

**Where Pydantic uses this:** you create models with keyword arguments, `Movie(title="Dune", year=2021)`. Data that arrived as a dict can be passed with `Movie(**data)`, though Module 2 shows a better way.

**C# comparison:** keyword arguments are C#'s named arguments (`MakeLabel(year: 2021, title: "Dune")`), and defaults are optional parameters. C# has no `**dict` equivalent.

### 7. Dicts and JSON

JSON is the text format most outside data arrives in. `json.loads` turns JSON text into Python values; `json.dumps` turns them back into text.

```python
text = '{"title": "Dune", "year": 2021, "rating": 8.0, "tags": ["sci-fi"], "sequel": null, "released": true}'
data = json.loads(text)
```
```
json.loads turns each JSON value into a Python type:
   title     -> 'Dune'       (str)
   year      -> 2021         (int)
   rating    -> 8.0          (float)
   tags      -> ['sci-fi']   (list)
   sequel    -> None         (NoneType)
   released  -> True         (bool)
data['title']: Dune
data.get('director'): None
data['director'] raises KeyError: 'director'
json.dumps(data): {"title": "Dune", "year": 2021, "rating": 8.0, "tags": ["sci-fi"], "sequel": null, "released": true}
```

- **Type mapping:** a JSON object becomes a `dict`, an array becomes a `list`, `null` becomes `None`, and `true` becomes `True`.
- **Reading keys:** `data["key"]` raises `KeyError` if the key is missing; `data.get("key")` returns `None` instead.
- **A plain dict has no shape checking at all.** Nothing stops `"year"` from being missing, misspelled, or a string. A Pydantic model is, in effect, a dict with a guaranteed shape.

**C# comparison:** `json.loads`/`json.dumps` are like `JsonSerializer.Deserialize`/`Serialize`, but they produce plain dicts and lists, not typed objects. Pydantic is what gives you the typed object.

### 8. Exceptions

An **exception** is how Python reports an error. It stops the current code until a `try`/`except` catches it. If nothing catches it, the program stops and prints a traceback.

```python
def check_year(year: int) -> int:
    if year < 1888:
        raise ValueError(f"year {year} is too early")
    return year

try:
    check_year(1500)
except ValueError as e:
    print("check_year(1500) raised ValueError:", e)
```
```
int('nineteen') raised ValueError: invalid literal for int() with base 10: 'nineteen'
check_year(2021): 2021
check_year(1500) raised ValueError: year 1500 is too early
--- the traceback Python would show ---
Traceback (most recent call last):
  File "C:\Users\mrudu\OneDrive\Documents\IEC\Github\Python\applied\pydantic_deep_dive\m00_python_refresher\refresher_examples.py", line 228, in exceptions
    check_year(1500)
  File "C:\Users\mrudu\OneDrive\Documents\IEC\Github\Python\applied\pydantic_deep_dive\m00_python_refresher\refresher_examples.py", line 208, in check_year
    raise ValueError(f"year {year} is too early")
ValueError: year 1500 is too early
```

- **`raise ValueError("...")`** creates an exception and throws it. The function stops at that line.
- **`try:` ... `except ValueError as e:`** catches exceptions of that type. `e` is the exception object, and printing it shows its message.
- **Read a traceback from the bottom up.** The **last line** says what happened (`ValueError: year 1500 is too early`). The lines above show the chain of calls that led there, ending with the exact line that raised it.

**Where Pydantic uses this:** when data is invalid, Pydantic raises a `ValidationError`, which is an exception like these. You catch it with `try`/`except ValidationError`.

**C# comparison:** `raise` is `throw`, `try`/`except` is `try`/`catch`, and `ValueError` is roughly `ArgumentException`. Python has no checked exceptions and no `throws` clause.

### 9. Methods and classmethods

A normal **method** is called on an instance and receives it as `self`. A **classmethod**, marked with `@classmethod`, is called on the **class itself** and receives the class as `cls`. It's often used as a second way to create objects.

```python
class Temperature:
    def __init__(self, celsius: float) -> None:
        self.celsius = celsius

    def to_fahrenheit(self) -> float:
        return self.celsius * 9 / 5 + 32

    @classmethod
    def from_fahrenheit(cls, fahrenheit: float) -> "Temperature":
        return cls((fahrenheit - 32) * 5 / 9)
```
```
Temperature(100).to_fahrenheit(): 212.0
Temperature.from_fahrenheit(212).celsius: 100.0
```

`cls(...)` inside the classmethod means "build an instance of this class".

**Where Pydantic uses this:** you'll call both kinds on models. `Movie.model_validate(data)` is a classmethod: you call it on the class `Movie` and it builds a new movie from a dict. `movie.model_dump()` is a normal method: you call it on one movie.

**C# comparison:** a classmethod used like this is a static factory method, e.g. `Temperature.FromFahrenheit(212)`. A static method in C# doesn't receive the class, though; a Python classmethod does (`cls`), which is why it also works correctly for subclasses.

### 10. Decorators

A **decorator** is a function that takes a function and returns a changed version of it. Writing `@shout` on the line above a function applies it:

```python
def shout(func):
    def wrapper(name):
        return func(name).upper() + "!"
    return wrapper

@shout                       # same as writing: greet = shout(greet)
def greet(name: str) -> str:
    return f"hello, {name}"
```
```
greet('rex'): HELLO, REX!
quiet_greet('rex'): hello, rex
shout(quiet_greet)('rex'): HELLO, REX!
```

`@shout` is just shorthand: `greet = shout(greet)`. The last line does the same thing by hand.

**Where Pydantic uses this:** you've already seen `@classmethod`, which is a decorator. In Module 6, Pydantic's own decorators such as `@field_validator("year")` mark a method as "run this to check the `year` field".

**C# comparison:** `@decorator` looks like a C# attribute (`[Something]`), but it does more. An attribute is passive metadata; a decorator is code that runs and can change the function.

### 11. pytest from zero

A **test** is a small function that runs your code and checks the result, so you never have to re-check by eye. Every module from now on ends with a test file. pytest is the tool that finds and runs them.

**The rules pytest follows:**
- **File names:** test files are named `test_*.py`, e.g. `test_refresher.py`.
- **Test functions:** a test is a function whose name starts with `test_`. pytest finds and runs them automatically.
- **`assert`:** inside a test, `assert <something that should be true>` checks a result. If it's false, the test fails.
- **`pytest.raises`:** `with pytest.raises(ValueError):` checks that the code inside **does** raise that exception. If it doesn't, the test fails. `match="too early"` also checks the error message.

A tiny example, with one test that passes and one that's wrong on purpose:

```python
def add(a: int, b: int) -> int:
    return a + b

def test_add_small_numbers() -> None:
    assert add(2, 3) == 5

def test_add_this_one_is_wrong_on_purpose() -> None:
    assert add(2, 2) == 5
```

Running `pytest` on it prints:

```
collected 2 items

test_demo.py .F                                                          [100%]

================================== FAILURES ===================================
____________________ test_add_this_one_is_wrong_on_purpose ____________________

    def test_add_this_one_is_wrong_on_purpose() -> None:
>       assert add(2, 2) == 5
E       assert 4 == 5
E        +  where 4 = add(2, 2)

test_demo.py:10: AssertionError
=========================== short test summary info ===========================
FAILED test_demo.py::test_add_this_one_is_wrong_on_purpose - assert 4 == 5
========================= 1 failed, 1 passed in 0.06s =========================
```

**How to read this output:**
- **`.F`:** one character per test. `.` means passed and `F` means failed.
- **`>`:** marks the line that failed.
- **`E` lines:** explain why. `add(2, 2)` returned `4`, which isn't `5`.
- **The last line:** totals everything up, here `1 failed, 1 passed`.

Add `-v` (verbose) to print one line per test with `PASSED`/`FAILED`, which is how the module tests are usually run.

**C# comparison:** a `test_` function is an xUnit `[Fact]`, `assert x == y` is `Assert.Equal(y, x)`, and `pytest.raises` is `Assert.Throws<T>`.

### Check yourself

[test_refresher.py](test_refresher.py) has 13 small tests. The comment above each one names the section it checks. **Before running them, read each test and predict whether it passes.** Then run:

```powershell
uv run pytest applied/pydantic_deep_dive/m00_python_refresher -v
```

All 13 should pass. To practise reading failures, change one expected value, e.g. `assert double(21) == 42` to `== 41`. Run the tests again, read the `E` lines, then change it back.

### Recap

- Outside data can't be trusted, and Python doesn't check type hints at runtime. **Pydantic adds that check.**
- A Pydantic model is a **class** that **inherits from `BaseModel`** and lists its fields as **annotations** (`title: str`). `BaseModel` reads them and does the work.
- You'll create models with **keyword arguments** or from **dicts/JSON**, catch bad data as an **exception** (`ValidationError`), call **classmethods** on the model class, and use **decorators** for custom checks.
- **pytest** runs `test_` functions, and `assert` checks results.

**Next:** Module 1, Models part 1, which follows the docs' Models page: what `BaseModel` is, and how a model validates and converts data.
