"""
Chapter 21 exercises — Asynchronous Programming (Fluent Python, Part IV).

See ch21_asynchronous_programming.md for the chapter lesson these build on.
"""

import asyncio
import time


async def fetch(name, duration, log=None):
    if log is not None:
        log.append(f"start {name}")
    await asyncio.sleep(duration)   # pauses THIS coroutine only
    if log is not None:
        log.append(f"end {name}")
    return name


# ---------------------------------------------------------------------------
# Exercise 1 — calling an async def does NOT run its body
# ---------------------------------------------------------------------------

async def greet():
    print("  greet() body is running now")
    return 42


def exercise_1():
    coro = greet()   # nothing printed -- just a coroutine object
    print("type(coro):", type(coro).__name__)
    coro.close()     # discard it cleanly (avoids a "never awaited" warning)

    result = asyncio.run(greet())   # NOW the body actually runs
    print("asyncio.run(greet()) returned:", result)


# ---------------------------------------------------------------------------
# Exercise 2 — sequential awaits vs. asyncio.gather(), proven via timing
# ---------------------------------------------------------------------------

async def sequential():
    a = await fetch("a", 0.5)
    b = await fetch("b", 0.5)
    c = await fetch("c", 0.5)
    return [a, b, c]


async def concurrent():
    return await asyncio.gather(fetch("a", 0.5), fetch("b", 0.5), fetch("c", 0.5))


def exercise_2():
    start = time.perf_counter()
    seq_results = asyncio.run(sequential())
    seq_elapsed = time.perf_counter() - start

    start = time.perf_counter()
    gather_results = asyncio.run(concurrent())
    gather_elapsed = time.perf_counter() - start

    print(f"Sequential awaits: {seq_results} in {seq_elapsed:.2f}s")
    print(f"asyncio.gather():  {gather_results} in {gather_elapsed:.2f}s")
    print("gather() was faster:", gather_elapsed < seq_elapsed - 0.5)
    print("gather() kept input order:", gather_results == ["a", "b", "c"])


# ---------------------------------------------------------------------------
# Exercise 3 — create_task(): starts running immediately, awaited later
# ---------------------------------------------------------------------------

async def with_tasks(log):
    task1 = asyncio.create_task(fetch("task1", 0.5, log))
    task2 = asyncio.create_task(fetch("task2", 0.5, log))
    log.append("both tasks created, main() not awaiting yet")

    await asyncio.sleep(0)   # yield once so the loop can START both tasks
    log.append("main() about to await task1")

    result1 = await task1
    result2 = await task2
    return [result1, result2]


def exercise_3():
    log = []
    start = time.perf_counter()
    results = asyncio.run(with_tasks(log))
    elapsed = time.perf_counter() - start

    for entry in log:
        print(" ", entry)
    print("Results:", results)
    print(f"Elapsed: {elapsed:.2f}s (both 0.5s tasks overlapped)")


# ---------------------------------------------------------------------------
# Exercise 4 — the classic mistake: time.sleep() blocks the whole event loop
# ---------------------------------------------------------------------------

async def blocking_fetch(name, duration):
    time.sleep(duration)   # WRONG inside a coroutine -- blocks the entire thread
    return name


async def run_blocking():
    return await asyncio.gather(
        blocking_fetch("a", 0.5), blocking_fetch("b", 0.5), blocking_fetch("c", 0.5)
    )


def exercise_4():
    start = time.perf_counter()
    asyncio.run(run_blocking())
    blocking_elapsed = time.perf_counter() - start

    start = time.perf_counter()
    asyncio.run(concurrent())   # same shape, but uses asyncio.sleep
    async_elapsed = time.perf_counter() - start

    print(f"gather() with time.sleep():    {blocking_elapsed:.2f}s  <-- serialized, no concurrency")
    print(f"gather() with asyncio.sleep(): {async_elapsed:.2f}s  <-- genuinely overlapped")


# ---------------------------------------------------------------------------
# Exercise 5 — async with (__aenter__/__aexit__) and async for (async generator)
# ---------------------------------------------------------------------------

class AsyncSession:
    def __init__(self, log):
        self.log = log

    async def __aenter__(self):
        await asyncio.sleep(0.1)   # e.g. opening a network connection
        self.log.append("session opened")
        return self

    async def __aexit__(self, exc_type, exc_value, traceback):
        await asyncio.sleep(0.1)   # e.g. closing the connection
        self.log.append("session closed")
        return False


async def stream_tokens(text):
    for word in text.split():
        await asyncio.sleep(0.05)   # e.g. waiting on the next streamed chunk
        yield word


async def use_session(log):
    async with AsyncSession(log) as session:
        async for token in stream_tokens("hello from an async stream"):
            session.log.append(f"received {token!r}")


def exercise_5():
    log = []
    asyncio.run(use_session(log))
    for entry in log:
        print(" ", entry)


def main():
    print("--- Exercise 1 ---")
    exercise_1()
    print()

    print("--- Exercise 2 ---")
    exercise_2()
    print()

    print("--- Exercise 3 ---")
    exercise_3()
    print()

    print("--- Exercise 4 ---")
    exercise_4()
    print()

    print("--- Exercise 5 ---")
    exercise_5()


if __name__ == "__main__":
    main()
