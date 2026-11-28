## Chapter 21: Asynchronous Programming

This is the chapter your original plan (`PLANNING_DOCS/02_Plan.txt`) specifically called out — "compare async/await and event loops to .NET's Task model, because the similarities will speed you up." It's also where Chapter 17's generator mechanics and Chapter 19's GIL discussion directly converge, and it's the pattern you'll actually use once you start calling LLM APIs.

### `async def` — a coroutine function, closely related to a generator function

```python
async def greet():
    print("hello")
    return 42

coro = greet()   # does NOT print "hello" yet! Just builds a coroutine object.
```

Calling an `async def` function **does not run its body** — exactly like calling a generator function (Chapter 17) doesn't run *its* body either. It returns a **coroutine object** that needs to actually be driven (via `await`, or the event loop) before anything inside it executes. This isn't a coincidence: Python's async/await was historically built directly on top of the generator machinery, before gaining its own dedicated syntax — the "pause and resume" mechanics you learned in Chapter 17 are the same underlying mechanics here.

### `await` — pause *this* coroutine, not the thread

```python
import asyncio

async def fetch_data():
    print("start fetching")
    await asyncio.sleep(2)   # pauses THIS coroutine; the event loop runs other work meanwhile
    print("done fetching")
    return "data"
```

`await` pauses the current coroutine until whatever it's awaiting completes, and crucially **yields control back to the event loop** while paused — other coroutines can run *during* that wait. This is the entire point: nothing about the thread itself is blocked.

**The single most common beginner mistake:** using `time.sleep()` (blocking, Chapter 19) instead of `await asyncio.sleep()` inside a coroutine. `time.sleep()` blocks the *entire thread* — since asyncio's event loop is itself running on one thread, a blocking call inside any coroutine freezes *every other coroutine* too, completely defeating the purpose. `asyncio.sleep()` is specifically designed to only pause the current coroutine, handing control back to the loop.

### The event loop and `asyncio.run()`

```python
async def main():
    result = await fetch_data()
    print(result)

asyncio.run(main())   # creates the event loop, runs main() to completion, cleans up
```

The event loop is what actually decides which paused coroutine to resume next, whenever one yields control at an `await`. You rarely manage it directly — `asyncio.run(coro)` is the standard entry point: it creates a loop, drives the given coroutine through to completion, then shuts the loop down.

### `asyncio.gather()` — running multiple coroutines concurrently

```python
async def main():
    results = await asyncio.gather(
        fetch_data("url1"),
        fetch_data("url2"),
        fetch_data("url3"),
    )
    print(results)   # all three results, as a list, IN ORDER
```

This is the part that actually produces concurrency. Writing three separate `await fetch_data(...)` lines in sequence would run them fully one after another — zero concurrency benefit, since each `await` fully completes before the next line even starts. `asyncio.gather(...)` instead starts all three coroutines and lets the event loop interleave them, so their `await asyncio.sleep(...)` waits overlap — three 2-second fetches via `gather()` take roughly 2 seconds total, not 6.

**C# comparison — this is `Task.WhenAll()`, almost exactly.**

### `asyncio.create_task()` — start now, await later

```python
async def main():
    task1 = asyncio.create_task(fetch_data("url1"))   # starts running immediately
    task2 = asyncio.create_task(fetch_data("url2"))   # also starts running immediately
    result1 = await task1   # wait for it -- but it's already been running
    result2 = await task2
```

`create_task()` schedules a coroutine to start executing on the event loop *right away*, returning a `Task` object (conceptually close to Chapter 20's `Future`) you can `await` whenever you're actually ready for its result. **C# comparison:** this is closer to `Task.Run()` — fire the work off now, hold onto the handle, await it later — whereas `gather()` is closer to `Task.WhenAll()`, bundling several awaitables into one combined wait.

### The crucial nuance C# developers should not gloss over

`async`/`await` **feels** nearly identical between the two languages, but the underlying execution model genuinely differs, tying straight back to Chapter 19's GIL discussion:

- **Python's asyncio event loop is single-threaded by design.** Every coroutine in a given event loop runs on the *same* thread; `await` achieves concurrency purely through cooperative interleaving — never true parallelism. Two coroutines are never literally executing at the same instant.
- **C#'s `async`/`await`** can involve genuine multi-threading under the hood — a continuation after an `await` can resume on a *different* thread-pool thread, even though the code visually reads top-to-bottom as if on one thread.

So: in both languages, `async`/`await` is fundamentally about *not blocking while waiting*. In C#, it can *additionally* leverage multiple OS threads behind the scenes. In Python, it never does — asyncio concurrency is entirely single-threaded cooperation, which is precisely *why* it works so well specifically for I/O-bound work (per Chapter 19) and doesn't need to fight the GIL at all, since there's only ever one thread involved in the first place.

### Brief mention: `async with` and `async for`

The async counterparts to Chapter 18's `with` (`__aenter__`/`__aexit__` instead of `__enter__`/`__exit__`) and Chapter 17's `for` (`__anext__` instead of `__next__`). You'll meet these directly and soon: async HTTP clients — including the Anthropic Python SDK's `AsyncAnthropic` client — use `async with` for connection management, which is exactly the pattern coming up in your LLM APIs phase.
