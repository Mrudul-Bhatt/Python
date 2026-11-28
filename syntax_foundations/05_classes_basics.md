# 5. Classes basics: class, __init__, self, instance vs class attributes, modules/imports

Part of the "0.5 Python Syntax Foundations" crash course in [03_PYTHON_PHASE_PLAN.md](../PLANNING_DOCS/03_PYTHON_PHASE_PLAN.md). This is the last syntax-foundations topic before returning to Fluent Python Chapter 1.

## Defining a class

```python
class Dog:
    def __init__(self, name, breed):
        self.name = name
        self.breed = breed

    def bark(self):
        return f"{self.name} says Woof!"
```

vs C#:
```csharp
public class Dog {
    public string Name;
    public string Breed;

    public Dog(string name, string breed) {
        Name = name;
        Breed = breed;
    }

    public string Bark() {
        return $"{Name} says Woof!";
    }
}
```

## `__init__` is the constructor

Called automatically when you do `Dog("Rex", "Labrador")` — like a C# constructor, but the method name is always literally `__init__`, not the class name. No overloading (topic 3 again) — only one `__init__` per class; default args/`*args` cover what constructor overloading does in C#.

## `self` — explicit, not implicit

The biggest syntactic difference from C#: every instance method's first parameter must explicitly be `self` (a convention, not a keyword — you could name it anything, but never do), representing the instance. It's the explicit version of C#'s implicit `this`. You don't pass it yourself when calling — `dog.bark()` — Python passes `dog` in as `self` automatically; it only shows up explicitly in the method *definition*.

```python
rex = Dog("Rex", "Labrador")
rex.bark()          # Python internally calls Dog.bark(rex)
```

## No access modifiers (`public`/`private`/`protected`)

Python doesn't enforce access control at all. Conventions, not rules:
- `self.name` — public (the default — no prefix needed)
- `self._name` — single underscore = "internal, please don't touch from outside" (convention only, not enforced by the language)
- `self.__name` — double underscore = triggers *name mangling* (becomes `_ClassName__name` internally), mostly used to avoid naming collisions in subclasses, not real privacy — still accessible if you know the mangled name.

## Instance attributes vs class attributes

```python
class Dog:
    species = "Canis familiaris"   # class attribute — shared by ALL instances

    def __init__(self, name):
        self.name = name            # instance attribute — unique per instance
```

Class attributes are similar to C#'s `static` fields, but accessed a bit differently — both `Dog.species` and `some_dog.species` work, because instance attribute lookup falls back to the class if the name isn't found on the instance itself. Gotcha: assigning to `some_dog.species = "x"` doesn't mutate the shared class attribute — it creates a *new* instance attribute that shadows it. This bites people especially with mutable class attributes like lists (similar spirit to the mutable-default-argument gotcha from topic 3).

## No field-declarations block

Unlike C# where you declare fields at class level (`private string name;`), Python classes don't pre-declare instance attributes anywhere — they're simply created the first time something is assigned to `self.whatever`, almost always inside `__init__`. Objects stay dynamic; attributes can technically even be added from outside the class after construction. We'll see the deeper mechanics of this in Fluent Python Part V (Metaprogramming).

## Modules & imports

A `.py` file is a module.

```python
import math
math.sqrt(16)

from math import sqrt
sqrt(16)

from math import sqrt as square_root
```

Closest to C#'s `using System;`, but Python modules are just files — no project/namespace ceremony required. A folder becomes a *package* when it (traditionally) contains an `__init__.py` — exactly like `src/phase1_python/__init__.py` from Topic 0's environment setup, which is what makes `phase1_python` importable as a package.

## `if __name__ == "__main__":`

A near-universal idiom with no direct C# equivalent (closest in spirit: `static void Main()`, though the mechanism differs). Every module has a `__name__` variable — it's `"__main__"` when the file is run directly, or the module's own name when it's imported by something else. This lets one file be both an importable module *and* a runnable script:

```python
def main():
    print("running")

if __name__ == "__main__":
    main()
```

---

That closes out the syntax foundations. With `class`, `self`, `__init__`, and dunder methods now in hand, you have everything needed to re-read Fluent Python's Chapter 1 `FrenchDeck` example fully — nothing in it should be unfamiliar syntax anymore, only the data-model *concepts*.

## Exercise

Write a `BankAccount` class with `__init__(self, owner, balance=0)`, methods `deposit(self, amount)` and `withdraw(self, amount)` (raise `ValueError` on insufficient funds), and a class attribute `bank_name` shared across all accounts. Add a small script at the bottom guarded by `if __name__ == "__main__":` that creates a couple of accounts and exercises the methods.
