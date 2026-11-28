# Python Phase Plan (Phase-1)

Topic-wise checklist for the Python half of Phase-1 (see [02_Plan.txt](02_Plan.txt)). Restructured around Fluent Python (2nd ed.)'s 5 parts as the backbone, going deep rather than skimming — this extends the original 1.5-week budget for the Python phase; LLM APIs phase starts once this is done, not on a fixed date. Chapter numbers/titles are from memory of the 2nd edition; double-check against your copy if a title looks off.

## 0. Environment setup — DONE
- [x] Install `uv`, init project (`uv init`)
- [x] Add pytest as a dependency, confirm a trivial test runs
- [x] Decide on project layout (src/ vs flat) for throwaway scripts — went with `src/phase1_python/`

## 0.5 Python Syntax Foundations (crash course, pre-Fluent-Python)
Fluent Python assumes you already read/write basic Python — it's written for intermediate-to-advanced developers, not as a first-syntax book. This short pass covers baseline syntax (mapped to C# equivalents) before Chapter 1's dunder-method concepts.
- [ ] Variables, basic types, truthiness, and `None` vs C#'s `null`
- [ ] Control flow: `if`/`elif`/`else`, `for`, `while`, indentation-based blocks (no braces)
- [ ] Functions: `def`, default args, `*args`/`**kwargs`, return values, no method overloading
- [ ] Core collections & literals: `list`, `tuple`, `dict`, `set`, slicing, comprehensions
- [ ] Classes basics: `class`, `__init__`, `self`, instance vs class attributes, modules/imports

## Part I — Data Structures
- [ ] Ch 1: The Python Data Model — dunder methods; exercise: a custom sequence-like class, tested with `pytest.mark.parametrize`
- [ ] Ch 2: An Array of Sequences
- [ ] Ch 3: Dictionaries and Sets
- [ ] Ch 4: Unicode Text Versus Bytes
- [ ] Ch 5: Data Class Builders — compare `dataclasses` vs Pydantic models (foreshadows structured LLM output later); exercise with tests
- [ ] Ch 6: Object References, Mutability, and Recycling
- [ ] Applied: pytest deep dive (fixtures, parametrize) — foundational, since every exercise from here on is test-first

## Part II — Functions as Objects
- [ ] Ch 7: Functions as First-Class Objects
- [ ] Ch 8: Type Hints in Functions — + mypy "Getting started" / cheat sheet; exercise: add type hints across Part I exercises, get mypy clean
- [ ] Ch 9: Decorators and Closures — exercise: a timing decorator
- [ ] Ch 10: Design Patterns with First-Class Functions

## Part III — Classes and Protocols
- [ ] Ch 11: A Pythonic Object
- [ ] Ch 12: Special Methods for Sequences
- [ ] Ch 13: Interfaces, Protocols, and ABCs
- [ ] Ch 14: Inheritance: For Better or for Worse
- [ ] Ch 15: More About Type Hints
- [ ] Ch 16: Operator Overloading

## Part IV — Control Flow
- [ ] Ch 17: Iterators, Generators, and Classic Coroutines
- [ ] Ch 18: with, match, and else Blocks — covers the context manager protocol
- [ ] Ch 19: Concurrency Models in Python
- [ ] Ch 20: Concurrent Executors
- [ ] Ch 21: Asynchronous Programming — + asyncio docs + Real Python's asyncio guide; map to .NET (`await` vs Task, `asyncio.gather` vs `Task.WhenAll`); exercise: async script with concurrent mocked I/O, tested with pytest-asyncio

## Part V — Metaprogramming
- [ ] Ch 22: Dynamic Attributes and Properties
- [ ] Ch 23: Attribute Descriptors
- [ ] Ch 24: Class Metaprogramming

## Applied capstone (after Fluent Python)
- [ ] Pydantic deep dive: Models, Validators, Settings sections — build on the Ch 5 dataclass comparison
- [ ] FastAPI tutorial end-to-end (path/query params, request bodies, dependency injection, async endpoints); exercise: tiny FastAPI service using the Pydantic models above, tested with `TestClient`, test-first

---

Next up after this: LLM APIs phase (raw Anthropic + OpenAI SDK usage — see 02_Plan.txt). No LangChain in Phase-1.
