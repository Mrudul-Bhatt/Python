"""
Chapter 20 exercises — Concurrent Executors (Fluent Python, Part IV).

See ch20_concurrent_executors.md for the chapter lesson these build on.
"""

import time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor, as_completed


def slow_task(duration):
    time.sleep(duration)
    return duration


# ---------------------------------------------------------------------------
# Exercise 1 — ThreadPoolExecutor + submit()/Future.result(), proven via timing
# ---------------------------------------------------------------------------

def exercise_1():
    durations = [1, 1, 1]   # three 1-second tasks

    start = time.perf_counter()
    with ThreadPoolExecutor(max_workers=3) as executor:
        futures = [executor.submit(slow_task, d) for d in durations]
        results = [f.result() for f in futures]
    elapsed = time.perf_counter() - start

    print("Results:", results)
    print(f"Elapsed: {elapsed:.2f}s (sequential would take ~{sum(durations)}s)")
    print("Ran concurrently, not sequentially:", elapsed < sum(durations) - 0.5)


# ---------------------------------------------------------------------------
# Exercise 2 — executor.map() preserves INPUT order, regardless of completion order
# ---------------------------------------------------------------------------

def exercise_2():
    durations = [1.5, 0.5, 1.0]   # durations[1] is the FASTEST, finishes first

    with ThreadPoolExecutor(max_workers=3) as executor:
        results = list(executor.map(slow_task, durations))

    print("Input durations:", durations)
    print("map() results:  ", results)
    print("Order preserved despite task[1] finishing first:", results == durations)


# ---------------------------------------------------------------------------
# Exercise 3 — as_completed() yields in COMPLETION order, not submission order
# ---------------------------------------------------------------------------

def exercise_3():
    durations = [1.5, 0.5, 1.0]   # same durations as exercise 2, submitted in this order

    with ThreadPoolExecutor(max_workers=3) as executor:
        futures = [executor.submit(slow_task, d) for d in durations]
        completion_order = [future.result() for future in as_completed(futures)]

    print("Submission order:", durations)
    print("Completion order:", completion_order)
    print("Fastest task (0.5) finished FIRST despite being submitted second:",
          completion_order[0] == 0.5)


# ---------------------------------------------------------------------------
# Exercise 4 — exceptions are raised at .result() time, not at submit() time
# ---------------------------------------------------------------------------

def failing_task():
    raise ValueError("task failed")


def exercise_4():
    with ThreadPoolExecutor(max_workers=1) as executor:
        future = executor.submit(failing_task)
        print("submit() returned successfully -- no exception raised yet")

        try:
            future.result()
        except ValueError as e:
            print("Exception raised only when .result() is called:", e)


# ---------------------------------------------------------------------------
# Exercise 5 — ThreadPoolExecutor vs. ProcessPoolExecutor: same interface
# ---------------------------------------------------------------------------

def square(n):
    return n * n


def exercise_5():
    numbers = [1, 2, 3, 4]

    with ThreadPoolExecutor(max_workers=2) as executor:
        thread_results = list(executor.map(square, numbers))

    with ProcessPoolExecutor(max_workers=2) as executor:
        process_results = list(executor.map(square, numbers))

    print("ThreadPoolExecutor results: ", thread_results)
    print("ProcessPoolExecutor results:", process_results)
    print("Identical results from the SAME code, different execution mechanism:",
          thread_results == process_results)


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
