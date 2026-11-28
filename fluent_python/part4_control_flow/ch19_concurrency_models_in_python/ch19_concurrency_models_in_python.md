## Chapter 19: Concurrency Models in Python

This chapter is conceptual — it sets up the mental model before Chapter 20 (`concurrent.futures`) and Chapter 21 (`asyncio`) get into actual code. The central fact here is one of the biggest surprises coming from C#, so it gets the most emphasis.

### The GIL — the single most important fact distinguishing Python's concurrency from C#'s

**CPython has a Global Interpreter Lock (GIL):** only **one thread** can execute Python bytecode at any given instant, no matter how many CPU cores the machine has. This is categorically different from C#/.NET, which has no GIL equivalent at all — multiple C# threads genuinely run Python-equivalent-computation simultaneously across multiple cores.

**What this means in practice:**
- For **CPU-bound** work (heavy computation — number crunching, image processing), Python threads give you **no real parallelism** — two threads doing math don't run at the same time on separate cores; they take turns under the GIL, exactly as if they were cooperating on one core even on an 8-core machine.
- For **I/O-bound** work (waiting on a network call, a disk read, an API response), threads *do* still help — while one thread is blocked waiting (the GIL is released during the actual OS-level wait), another thread can run. This is the one case where Python threading genuinely buys you something.

### Three different tools for three different problems

- **`threading`** — multiple threads inside one process, sharing memory. Useful specifically for I/O-bound concurrency (the GIL isn't a bottleneck here, since threads spend most of their time blocked, not executing bytecode). Shared memory means real race-condition risk still exists (see below).
- **`multiprocessing`** — multiple separate OS *processes*, each with its own Python interpreter and its own GIL. This is how Python achieves genuine CPU-bound parallelism — sidestepping the GIL entirely by not sharing one interpreter at all. The cost: processes don't share memory directly, so passing data between them requires explicit serialization.
- **`asyncio`/`async`-`await`** — a *single* thread running many coroutines cooperatively, voluntarily switching between them at `await` points. No OS-level thread-switching overhead, no shared-memory race conditions from true parallelism (only one coroutine runs at a time, ever) — and can comfortably handle thousands of concurrent I/O-bound operations (like many simultaneous API calls) far more cheaply than thousands of OS threads could.

### Picking the right tool

- **I/O-bound** (exactly what calling the Anthropic/OpenAI APIs will be, later in your plan): `asyncio` is the modern, preferred choice; plain `threading` also technically works since the GIL isn't the bottleneck for I/O waits.
- **CPU-bound** (heavy local computation): only `multiprocessing` gives genuine parallelism. Neither `threading` nor `asyncio` helps here — the GIL serializes actual computation regardless of which of those two you pick.

### The GIL does *not* make threaded code automatically safe

A common misconception: since only one thread runs Python bytecode at a time, surely shared variables are safe from race conditions? **Not necessarily.** An operation like `counter += 1` compiles to *multiple* bytecode steps (read, add, write) — a thread switch can happen *between* those steps, so two threads incrementing the same counter can still lose updates. The GIL prevents one specific class of low-level corruption; it does not replace the need for proper locking around shared mutable state when threads genuinely share memory.

### Why this matters for your plan specifically

Your original plan (`PLANNING_DOCS/02_Plan.txt`) explicitly asks to "compare async/await and event loops to .NET's Task model" — here's the nuance behind that comparison: C#'s `async`/`await` exists mainly to avoid *blocking a thread pool thread* while waiting (freeing it for other work), and true CPU parallelism is already freely available via ordinary multithreading, since C# has no GIL. In Python, `async`/`await` plays a similar "don't block while waiting" role, but is *more essential* for high-concurrency I/O scenarios specifically because the GIL means raw threading never buys you compute parallelism anyway, and OS threads carry more overhead than coroutines — `asyncio` becomes the clearly correct default for I/O concurrency in Python in a way it's more of an optional nicety (good practice, but not the only viable path) in C#. This is exactly the model you'll be using once you get to calling LLM APIs.
