# Project 1: Sorting and Searching Performance Study

## Project brief

This project benchmarks five sorting algorithms and two searching algorithms using generated datasets. It covers input sizes from 1,000 through 1,000,000 elements and compares random, sorted, and reversed sorting inputs.

## Project structure

```text
Project1_Sorting_Searching/
├── benchmark.py
├── requirements.txt
├── README.md
└── results/
```

The `results/` folder is populated automatically when the program runs.

## Algorithms

**Sorting:** Bubble Sort, Insertion Sort, Merge Sort, Quick Sort, Heap Sort.

**Searching:** Linear Search, Binary Search.

## Setup and execution

Requires Python 3.9 or later.

1. Extract the ZIP.
2. Open a terminal in the extracted `Project1_Sorting_Searching` folder.
3. Install dependencies:

   ```bash
   python -m pip install -r requirements.txt
   ```

4. Run:

   ```bash
   python benchmark.py
   ```

5. Open `results/` to view the generated CSV files and PNG graphs.

## Generated outputs

- `sort_results.csv` — sorting measurements, including skipped cases and their reasons.
- `search_results.csv` — linear and binary search measurements.
- `sort_random_graph.png`
- `sort_sorted_graph.png`
- `sort_reversed_graph.png`
- `search_graph.png`

## Benchmark methodology and interpretation

The tested sizes are 1,000, 5,000, 10,000, 50,000, 100,000, 500,000, and 1,000,000 elements. Sorting uses random, sorted, and reversed input. Execution time is measured with `time.perf_counter()`. Sorting output is checked for correctness after timing.

Bubble Sort and Insertion Sort are quadratic on average and in the worst case. To avoid an impractically long demonstration, random and reversed inputs for these two algorithms are measured only up to 10,000 elements. Larger cases are explicitly recorded as skipped in the CSV. Because these algorithms can finish quickly on already sorted input, their sorted-data cases are tested at every configured size. The skip policy is a runtime safeguard, not a claim that the algorithms were benchmarked at one million elements for every input type.

Searching uses a sorted list and searches for the last element for both algorithms. This gives Linear Search its worst-case scan and allows a direct comparison with Binary Search. Binary Search requires sorted input.

## Big-O comparison

| Algorithm | Best case | Average case | Worst case | Extra space |
|---|---:|---:|---:|---:|
| Bubble Sort (with early exit) | O(n) | O(n²) | O(n²) | O(1) |
| Insertion Sort | O(n) | O(n²) | O(n²) | O(1) |
| Merge Sort | O(n log n) | O(n log n) | O(n log n) | O(n) |
| Quick Sort (this implementation) | O(n log n) | O(n log n) | O(n²) | O(log n) average stack |
| Heap Sort | O(n log n) | O(n log n) | O(n log n) | O(1) |
| Linear Search | O(1) | O(n) | O(n) | O(1) |
| Binary Search | O(1) | O(log n) | O(log n) | O(1) |

## Conclusions to discuss

- Bubble Sort and Insertion Sort are mainly suitable for small inputs; Insertion Sort can perform well on nearly sorted data.
- Merge Sort guarantees O(n log n) time but needs additional memory.
- Quick Sort is often fast in practice, but its worst case is O(n²).
- Heap Sort guarantees O(n log n) time and uses constant auxiliary space in this implementation.
- Linear Search works on unsorted data, while Binary Search is much faster on large datasets but requires sorted data.

Measured times depend on the computer, Python version, and system load. Use the generated results as experimental observations, not as exact proofs of Big-O complexity.
