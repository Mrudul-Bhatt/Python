## Chapter 20: Concurrent Executors

This chapter puts Chapter 19's conceptual framework into actual code — `concurrent.futures` provides one uniform, high-level API over both `threading` and `multiprocessing`, so the choice between them (made per Chapter 19's GIL-driven reasoning) often becomes a one-line swap.

### `ThreadPoolExecutor` and `ProcessPoolExecutor` — same interface, different underlying mechanism

```python
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor

with ThreadPoolExecutor(max_workers=5) as executor:
    ...   # a pool of THREADS -- good for I/O-bound work (Chapter 19)

with ProcessPoolExecutor(max_workers=4) as executor:
    ...   # a pool of PROCESSES -- good for CPU-bound work (Chapter 19)
```

Both expose the *exact same* methods (`submit`, `map`, etc.) — the decision of which one to use is purely the Chapter 19 I/O-bound vs. CPU-bound question, and switching between them is often just changing the class name.

**Why Python needs this choice at all, and C# mostly doesn't:** this two-executor split exists specifically *because* of the GIL (Chapter 19) — Python needs a separate process-based pool to get real parallelism for CPU-bound work, since threads can't provide it. C#'s thread pool has no such split to worry about, since ordinary C# threads already give genuine multi-core parallelism without needing a process-based alternative.

### `Executor` is itself a context manager (Chapter 18 payoff)

```python
with ThreadPoolExecutor(max_workers=3) as executor:
    ...
```

`Executor` implements `__enter__`/`__exit__` directly — exiting the `with` block waits for all submitted work to finish and properly shuts the pool down, the same guaranteed-cleanup pattern from Chapter 18, now seen in a real standard-library class instead of a toy example.

### `submit()` and `Future` — a pending result you can collect later

```python
future = executor.submit(some_function, arg1, arg2)
result = future.result()   # BLOCKS until the work finishes, then returns (or re-raises)
```

`submit()` returns immediately with a `Future` object representing work that may still be running. `future.result()` is where the actual blocking happens — call it whenever you're ready to wait for that specific piece of work. If the submitted function raised an exception, that exception is re-raised **at the `.result()` call**, not at `submit()` time — exception handling needs to wrap `.result()`, not the submission itself.

**C# comparison — close to `Task.Run()`/`Task<T>`:** `executor.submit(func, *args)` returning a `Future` plays the same role as `Task.Run(() => func(args))` returning a `Task<T>`; `future.result()` is the blocking equivalent of reading `task.Result` (or `await task` in an async context).

### `Executor.map()` — Chapter 7's `map()`, now running concurrently

```python
with ThreadPoolExecutor(max_workers=5) as executor:
    results = list(executor.map(download_one, urls))
```

Same conceptual shape as the built-in `map()` from Chapter 7 — apply one function across many inputs — except each call now runs *concurrently* across the pool's workers instead of one at a time. Results come back **in the same order as the inputs**, regardless of which call actually finished first.

### `as_completed()` — processing results as they finish, not in submission order

```python
from concurrent.futures import as_completed

futures = [executor.submit(download_one, url) for url in urls]
for future in as_completed(futures):
    result = future.result()
    print(result)
```

Unlike `executor.map()`'s fixed input-order results, `as_completed(futures)` yields each future **the moment it finishes**, whichever order that happens to be — useful when you want to react to results as soon as they're available (e.g., showing progress), rather than waiting on results you don't need yet just because they were submitted earlier.
