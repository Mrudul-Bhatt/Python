# Ch21 — Explanation of `ch21_exercises.py`

Companion notes to [ch21_exercises.py](ch21_exercises.py) (Fluent Python Part IV, Chapter 21 exercises). See [ch21_asynchronous_programming.md](ch21_asynchronous_programming.md) for the chapter lesson these build on.

## Shared helper — `fetch()`

```python
async def fetch(name, duration, log=None):
    if log is not None:
        log.append(f"start {name}")
    await asyncio.sleep(duration)
    if log is not None:
        log.append(f"end {name}")
    return name
```

A stand-in for "call an API and wait for the response." `await asyncio.sleep(duration)` pauses only this one coroutine and hands control back to the event loop, which is exactly what a real network call does while it waits. The optional `log` list records when each fetch starts and ends, so later exercises can show the order things actually happened in.

## Exercise 1 — calling an `async def` does not run its body

```python
coro = greet()
print(type(coro).__name__)   # coroutine
coro.close()

result = asyncio.run(greet())   # prints the body's message, returns 42
```

`greet()` on its own printed nothing. It only built a `coroutine` object, the same way calling a generator function in Chapter 17 only built a generator object. The body ran only when `asyncio.run()` started an event loop and drove the coroutine to completion, and that's when the message printed and `42` came back.

`coro.close()` throws away the first, never-run coroutine. Without it, Python prints a `RuntimeWarning: coroutine 'greet' was never awaited` when the object is garbage-collected. That warning is useful in real code because it usually means you forgot an `await` somewhere.

## Exercise 2 — sequential `await`s vs. `asyncio.gather()`

```python
async def sequential():
    a = await fetch("a", 0.5)
    b = await fetch("b", 0.5)
    c = await fetch("c", 0.5)
    return [a, b, c]

async def concurrent():
    return await asyncio.gather(fetch("a", 0.5), fetch("b", 0.5), fetch("c", 0.5))
```

The two functions do the same three half-second fetches, but the timings differ a lot:

- **Sequential: 1.50s.** Each `await` waits for its fetch to finish completely before the next line runs. Using `async def` doesn't make code concurrent by itself.
- **`gather()`: 0.50s.** All three coroutines start together and their sleeps overlap on the event loop, so the total is about the length of the slowest one.

`gather()` also returned `['a', 'b', 'c']` in the order the coroutines were passed in. `Task.WhenAll()` in C# behaves the same way on both counts: concurrent waiting, results in input order.

## Exercise 3 — `create_task()` starts work immediately

```python
task1 = asyncio.create_task(fetch("task1", 0.5, log))
task2 = asyncio.create_task(fetch("task2", 0.5, log))
log.append("both tasks created, main() not awaiting yet")

await asyncio.sleep(0)
log.append("main() about to await task1")
```

The log shows the order of events:

```
both tasks created, main() not awaiting yet
start task1
start task2
main() about to await task1
end task1
end task2
```

`create_task()` puts each coroutine on the event loop's schedule right away. They don't run at the exact instant of creation, though. The event loop is single-threaded, so the scheduled tasks only get a turn when `main()` gives up control. `await asyncio.sleep(0)` does exactly that: it pauses `main()` for zero seconds, which lets the loop start `task1` and `task2` (`start task1`, `start task2`) before `main()` continues.

By the time `main()` reaches `await task1`, both tasks are already waiting in their sleeps at the same time. That's why the total was 0.50s and not 1.0s. This is the "start the work now, collect the result later" pattern, close to calling `Task.Run()` in C# and awaiting the returned `Task` afterward.

## Exercise 4 — the classic mistake: `time.sleep()` inside a coroutine

```python
async def blocking_fetch(name, duration):
    time.sleep(duration)   # wrong inside a coroutine
    return name
```

Both runs use `gather()` on three half-second fetches. The only difference is the kind of sleep:

- **`time.sleep()`: 1.51s.** No overlap at all.
- **`asyncio.sleep()`: 0.50s.** Fully overlapped.

`time.sleep()` blocks the whole thread. The event loop runs on that same single thread, so while one coroutine is inside `time.sleep()`, the loop can't switch to any other coroutine. The three fetches end up running one after another even though `gather()` was used. `gather()` can't help if the coroutines never give control back to the loop.

When you call LLM APIs, the same rule applies: inside `async def` code, use the async client (`AsyncAnthropic`), not the blocking one. A blocking HTTP call inside a coroutine stalls everything else on the loop, just like `time.sleep()` does here.

## Exercise 5 — `async with` and `async for`

```python
class AsyncSession:
    async def __aenter__(self):
        await asyncio.sleep(0.1)
        self.log.append("session opened")
        return self

    async def __aexit__(self, exc_type, exc_value, traceback):
        await asyncio.sleep(0.1)
        self.log.append("session closed")
        return False
```

This is Chapter 18's context manager protocol in async form. `async with` calls `__aenter__` and `__aexit__`, and both of them are coroutines, so each can `await` work such as opening or closing a network connection. Cleanup is still guaranteed, and `return False` still means "don't suppress exceptions," exactly as in Chapter 18.

```python
async def stream_tokens(text):
    for word in text.split():
        await asyncio.sleep(0.05)
        yield word
```

An `async def` that contains `yield` is an **async generator**. It combines Chapter 17's generators with this chapter's `await`, so it can pause between items while it waits for the next chunk. `async for token in stream_tokens(...)` consumes it one item at a time, awaiting each one.

Put together, the log shows the session opening, each word arriving one by one, and the session closing. Streaming a response from an LLM API has the same shape: an async client used inside `async with`, with chunks consumed through `async for`.

## `main()`

Calls the five exercise functions in order with separating headers and blank lines. Each exercise calls `asyncio.run()` itself, so `main()` stays a regular synchronous function.
