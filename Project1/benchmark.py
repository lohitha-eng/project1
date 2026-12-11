import random
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # Save graphs without requiring a GUI window.
import matplotlib.pyplot as plt
import pandas as pd

RESULTS_DIR = Path(__file__).parent / "results"
RESULTS_DIR.mkdir(exist_ok=True)

# Includes the full range specified in the project brief.
SIZES = [1_000, 5_000, 10_000, 50_000, 100_000, 500_000, 1_000_000]
DATA_TYPES = ["random", "sorted", "reversed"]

# Quadratic sorts are measured only up to this size for random/reversed data.
# Larger cases are recorded as skipped instead of making the program appear frozen.
QUADRATIC_LIMIT = 10_000


# -------------------- SORTING ALGORITHMS --------------------
def bubble_sort(arr):
    n = len(arr)
    for i in range(n):
        swapped = False
        for j in range(0, n - i - 1):
            if arr[j] > arr[j + 1]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
                swapped = True
        if not swapped:
            break
    return arr


def insertion_sort(arr):
    for i in range(1, len(arr)):
        key = arr[i]
        j = i - 1
        while j >= 0 and arr[j] > key:
            arr[j + 1] = arr[j]
            j -= 1
        arr[j + 1] = key
    return arr


def merge_sort(arr):
    if len(arr) <= 1:
        return arr

    mid = len(arr) // 2
    left = merge_sort(arr[:mid])
    right = merge_sort(arr[mid:])

    i = j = k = 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            arr[k] = left[i]
            i += 1
        else:
            arr[k] = right[j]
            j += 1
        k += 1

    while i < len(left):
        arr[k] = left[i]
        i += 1
        k += 1

    while j < len(right):
        arr[k] = right[j]
        j += 1
        k += 1

    return arr


def quick_sort(arr):
    """In-place iterative Quick Sort using Hoare-style partitioning."""
    if len(arr) < 2:
        return arr

    stack = [(0, len(arr) - 1)]
    while stack:
        low, high = stack.pop()
        while low < high:
            pivot = arr[(low + high) // 2]
            i, j = low, high

            while i <= j:
                while arr[i] < pivot:
                    i += 1
                while arr[j] > pivot:
                    j -= 1
                if i <= j:
                    arr[i], arr[j] = arr[j], arr[i]
                    i += 1
                    j -= 1

            # Process the smaller partition immediately to limit stack growth.
            left_size = j - low
            right_size = high - i
            if left_size < right_size:
                if i < high:
                    stack.append((i, high))
                high = j
            else:
                if low < j:
                    stack.append((low, j))
                low = i

    return arr


def heapify(arr, size, root):
    largest = root
    left = 2 * root + 1
    right = 2 * root + 2

    if left < size and arr[left] > arr[largest]:
        largest = left
    if right < size and arr[right] > arr[largest]:
        largest = right

    if largest != root:
        arr[root], arr[largest] = arr[largest], arr[root]
        heapify(arr, size, largest)


def heap_sort(arr):
    size = len(arr)

    for i in range(size // 2 - 1, -1, -1):
        heapify(arr, size, i)

    for end in range(size - 1, 0, -1):
        arr[0], arr[end] = arr[end], arr[0]
        heapify(arr, end, 0)

    return arr


# -------------------- SEARCHING ALGORITHMS --------------------
def linear_search(arr, target):
    for index, value in enumerate(arr):
        if value == target:
            return index
    return -1


def binary_search(arr, target):
    low, high = 0, len(arr) - 1

    while low <= high:
        mid = (low + high) // 2

        if arr[mid] < target:
            low = mid + 1
        elif arr[mid] > target:
            high = mid - 1
        else:
            return mid

    return -1


# -------------------- DATA GENERATION --------------------
def generate_data(size, data_type):
    if data_type == "random":
        return [random.randint(1, 1_000_000) for _ in range(size)]
    if data_type == "sorted":
        return list(range(1, size + 1))
    if data_type == "reversed":
        return list(range(size, 0, -1))
    raise ValueError(f"Unknown data type: {data_type}")


# -------------------- BENCHMARKING --------------------
def run_sort_benchmark():
    algorithms = {
        "Bubble Sort": bubble_sort,
        "Insertion Sort": insertion_sort,
        "Merge Sort": merge_sort,
        "Quick Sort": quick_sort,
        "Heap Sort": heap_sort,
    }
    rows = []

    for size in SIZES:
        for data_type in DATA_TYPES:
            original = generate_data(size, data_type)

            for name, algorithm in algorithms.items():
                # Bubble and Insertion Sort are adaptive: sorted input is
                # practical to test at larger sizes, but random/reversed input
                # becomes prohibitively expensive due to quadratic work.
                should_skip = (
                    name in ("Bubble Sort", "Insertion Sort")
                    and size > QUADRATIC_LIMIT
                    and data_type != "sorted"
                )

                if should_skip:
                    rows.append({
                        "Size": size,
                        "Data Type": data_type,
                        "Algorithm": name,
                        "Time (s)": None,
                        "Status": f"Skipped above {QUADRATIC_LIMIT} for runtime safety",
                    })
                    print(f"Skipped: {name} | N={size:,} | {data_type}")
                    continue

                values = original.copy()
                start = time.perf_counter()
                algorithm(values)
                elapsed = time.perf_counter() - start

                # Validate correctness outside the timed section.
                if values != sorted(original):
                    raise RuntimeError(f"{name} produced incorrect output.")

                rows.append({
                    "Size": size,
                    "Data Type": data_type,
                    "Algorithm": name,
                    "Time (s)": elapsed,
                    "Status": "Measured",
                })
                print(
                    f"Sort: {name:14} | N={size:>9,} | "
                    f"{data_type:8} | {elapsed:.6f}s"
                )

    frame = pd.DataFrame(rows)
    frame.to_csv(RESULTS_DIR / "sort_results.csv", index=False)
    return frame


def run_search_benchmark():
    algorithms = {
        "Linear Search": linear_search,
        "Binary Search": binary_search,
    }
    rows = []

    for size in SIZES:
        data = list(range(1, size + 1))  # Binary Search requires sorted input.
        target = size  # Same target for both; this is Linear Search's worst case.

        for name, algorithm in algorithms.items():
            start = time.perf_counter()
            found_index = algorithm(data, target)
            elapsed = time.perf_counter() - start

            if found_index != size - 1:
                raise RuntimeError(f"{name} failed to find the target.")

            rows.append({
                "Size": size,
                "Algorithm": name,
                "Target Position": "Last element",
                "Time (s)": elapsed,
            })
            print(
                f"Search: {name:14} | N={size:>9,} | {elapsed:.8f}s"
            )

    frame = pd.DataFrame(rows)
    frame.to_csv(RESULTS_DIR / "search_results.csv", index=False)
    return frame


# -------------------- GRAPHS --------------------
def create_sort_graphs(sort_df):
    for data_type in DATA_TYPES:
        subset_type = sort_df[sort_df["Data Type"] == data_type]

        plt.figure(figsize=(10, 6))
        for algorithm in [
            "Bubble Sort", "Insertion Sort", "Merge Sort",
            "Quick Sort", "Heap Sort"
        ]:
            subset = subset_type[
                (subset_type["Algorithm"] == algorithm)
                & (subset_type["Status"] == "Measured")
            ].sort_values("Size")

            if not subset.empty:
                plt.plot(
                    subset["Size"], subset["Time (s)"],
                    marker="o", label=algorithm
                )

        plt.title(f"Sorting Performance - {data_type.title()} Data")
        plt.xlabel("Number of Elements (N)")
        plt.ylabel("Execution Time (seconds)")
        plt.grid(True)
        plt.legend()
        plt.tight_layout()
        plt.savefig(RESULTS_DIR / f"sort_{data_type}_graph.png", dpi=150)
        plt.close()


def create_search_graph(search_df):
    plt.figure(figsize=(10, 6))
    for algorithm in ["Linear Search", "Binary Search"]:
        subset = search_df[
            search_df["Algorithm"] == algorithm
        ].sort_values("Size")
        plt.plot(
            subset["Size"], subset["Time (s)"],
            marker="s", label=algorithm
        )

    plt.title("Searching Performance - Sorted Data (Target at Last Position)")
    plt.xlabel("Number of Elements (N)")
    plt.ylabel("Execution Time (seconds)")
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.savefig(RESULTS_DIR / "search_graph.png", dpi=150)
    plt.close()


if __name__ == "__main__":
    random.seed(42)  # Reproducible random datasets.

    print("=== SORTING BENCHMARK ===")
    sorting_results = run_sort_benchmark()

    print("\\n=== SEARCHING BENCHMARK ===")
    searching_results = run_search_benchmark()

    print("\\n=== CREATING GRAPHS ===")
    create_sort_graphs(sorting_results)
    create_search_graph(searching_results)

    print("\\nCompleted. CSV tables and graphs are saved in the results folder.")
