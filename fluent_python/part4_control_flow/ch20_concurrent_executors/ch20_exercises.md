# Ch20 — Explanation of `ch20_exercises.py`

Companion notes to [ch20_exercises.py](ch20_exercises.py) (Fluent Python Part IV, Chapter 20 exercises). See [ch20_concurrent_executors.md](ch20_concurrent_executors.md) for the chapter lesson these build on.

## Exercise 1 — proving concurrency with a timer, not just trusting it

```python
start = time.perf_counter()
with ThreadPoolExecutor(max_workers=3) as executor:
    futures = [executor.submit(slow_task, d) for d in durations]
    results = [f.result() for f in futures]
elapsed = time.perf_counter() - start
```

Three tasks, each sleeping for 1 second, submitted to a pool with `max_workers=3`. If they ran one after another, the total would be roughly 3 seconds; the measured `elapsed` was **1.01s** — proof all three `time.sleep(1)` calls were genuinely overlapping, not queued up sequentially. This is why Chapter 19 called threading useful specifically for I/O-bound waits: `time.sleep()` here stands in for "waiting on a network response," and three threads can all be *waiting* at once without the GIL getting in the way, since none of them are executing Python bytecode during the sleep itself.

## Exercise 2 — `executor.map()` always returns results in input order

```python
durations = [1.5, 0.5, 1.0]
results = list(executor.map(slow_task, durations))
# results == [1.5, 0.5, 1.0]
```

`durations[1]` (`0.5`) is the shortest sleep, so that task actually *finishes* before the other two. Despite that, `executor.map()`'s results come back in the exact order the inputs were given — `results == durations` is `True`. `map()` is tracking "which result belongs to which input position," not "which one happened to complete first" — same ordering guarantee as the built-in `map()` from Chapter 7, just now computed concurrently behind the scenes.

## Exercise 3 — `as_completed()` yields in actual completion order

```python
futures = [executor.submit(slow_task, d) for d in durations]
completion_order = [future.result() for future in as_completed(futures)]
# completion_order == [0.5, 1.0, 1.5]
```

Same three tasks, same submission order (`[1.5, 0.5, 1.0]`) — but this time, iterating over `as_completed(futures)` hands back each future *the moment it finishes*. The 0.5-second task (submitted second) finishes first chronologically, so it's the first one `as_completed` yields — `completion_order[0] == 0.5` confirms this directly. This is the opposite ordering guarantee from Exercise 2's `map()`: `as_completed` cares about *when* work finished, not *where* it was submitted.

## Exercise 4 — exceptions surface at `.result()`, not at `submit()`

```python
future = executor.submit(failing_task)
print("submit() returned successfully -- no exception raised yet")

try:
    future.result()
except ValueError as e:
    print("Exception raised only when .result() is called:", e)
```

`executor.submit(failing_task)` returns a `Future` immediately and does **not** raise, even though `failing_task` is guaranteed to raise a `ValueError` the moment it actually runs — `submit()` only *schedules* the work, it doesn't wait for it. The `ValueError` gets captured inside the `Future` and only re-raised when something actually asks for the result via `.result()`, which is why the `try`/`except` needs to wrap that call specifically, not the `submit()` line.

## Exercise 5 — `ThreadPoolExecutor` and `ProcessPoolExecutor` are interchangeable here

```python
with ThreadPoolExecutor(max_workers=2) as executor:
    thread_results = list(executor.map(square, numbers))

with ProcessPoolExecutor(max_workers=2) as executor:
    process_results = list(executor.map(square, numbers))
```

The exact same call — `executor.map(square, numbers)` — runs against both executor types, with zero changes to `square` itself. `thread_results == process_results` is `True`: identical correct output, despite one running `square` across worker *threads* (sharing memory, GIL-limited for CPU work per Chapter 19) and the other across separate worker *processes* (true parallelism, no shared memory). This is the practical payoff of the uniform `Executor` interface — the choice of mechanism is swappable because the code that *uses* the executor never needs to know which one is underneath.

## `main()`

Calls the five exercise functions in order with separating headers/blank lines — nothing new syntactically.
