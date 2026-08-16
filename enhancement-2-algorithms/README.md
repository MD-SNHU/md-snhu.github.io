# Course Planner - Custom Hash Table

This is a C++ course advising program that loads a course catalog from a CSV file and lets the user print the full sorted course list or look up a single course with its prerequisites.

I originally built this program for my CS-300 course at SNHU. This version is my Algorithms and Data Structures enhancement for the CS-499 Capstone.

## Enhancement Overview

The original version stored courses in a `std::unordered_map`. This enhanced version replaces that with a hash table I built myself, and changes how the sorted course list is produced.

The main changes:

- Replaced `std::unordered_map` with a custom hash table using separate chaining
- Added load-factor-based resizing with rehashing into prime-sized bucket arrays
- Course keys are now sorted once at load time and cached, instead of copying and re-sorting every course on every print
- Rewrote the CSV loader to validate a replacement catalog before swapping it in, so a failed load leaves the current catalog unchanged
- Normalized course numbers to uppercase on load so lookups match regardless of how the file or the user types them

## Files

- `HashTable.h` — This is my custom hash table. I kept all of the data structure code in this one file.
- `ProjectTwo.cpp` — This is the enhanced version of the course planner. I've marked changes with `ENHANCEMENT` comments.
- `Benchmark.cpp` — This is a separate program that I made to measure insertion, lookup, and sorted-print performance.
- `Advising_Program_Input.csv` — This is the original test data from CS-300.
- `testfiles/` — This folder contains the broken and messed-up versions of the CSV data that I used when developing the new file loader. Each one tests a different case, like duplicate courses, missing fields, lowercase keys, missing prerequisites, empty files, and so on.

## Building

I built everything with g++ 15.2 on WSL2 Ubuntu using C++17. Run these commands from the `enhancement-2-algorithms/` directory.

### Original program

```bash
g++ -std=c++17 -Wall -Wextra -Wpedantic -o original/original "original/Original - CS-300 - Project ProjectTwo.cpp"
```

### Enhanced program

Make sure `HashTable.h` is in the same folder as `ProjectTwo.cpp`:

```bash
g++ -std=c++17 -Wall -Wextra -Wpedantic -o enhanced/planner enhanced/ProjectTwo.cpp
```

### Benchmark

Build this one with `-O2` to match the benchmark results below:

```bash
g++ -std=c++17 -O2 -Wall -Wextra -Wpedantic -o enhanced/benchmark enhanced/Benchmark.cpp
```

## Running

Both versions work the same way. Run the program, pick option 1, and type in the full CSV filename. Options 2 and 3 print the full sorted list or list the prerequisites for a single course.

```bash
./original/original
./enhanced/planner
```

The benchmark generates its own testing data, tests three catalog sizes, and prints the timing results:

```bash
./enhanced/benchmark
```

## Benchmark Results

`Benchmark.cpp` generates test catalogs of 100, 1,000, and 10,000 courses. It measures insertion, random lookups, and the two approaches to sorted printing: the old way, which copied every course into a vector and re-sorted it on every print, and the new way, which sorts the keys once at load time and reuses that cached order.

These results are from my development environment (WSL2 Ubuntu, g++ 15.2, built with `-O2`):

| Catalog size | Insert | 10,000 lookups | 100 sorted prints, old way | 100 sorted prints, cached keys |
|---:|---:|---:|---:|---:|
| 100 | 7 µs | 50 µs | 880 µs | 51 µs |
| 1,000 | 64 µs | 73 µs | 11,831 µs | 596 µs |
| 10,000 | 675 µs | 111 µs | 154,905 µs | 8,846 µs |

The largest improvement came from avoiding repeated sorting. Caching the sorted keys made the print workload 17 to 20 times faster at every catalog size, since each print now just walks an already-sorted list instead of copying and sorting the whole catalog again.

The lookup timings also increased only slightly as the catalog grew from 100 to 10,000 courses, which lines up with the average constant-time lookups a hash table should give. The benchmark also prints the table's internal stats at each size. At 10,000 courses the load factor is 0.91 and the longest chain is only 4 nodes, which suggests the polynomial hash is distributing the generated keys reasonably well across the buckets.

## Testing

The `testfiles/` folder has the CSV files I used to test duplicate courses, missing fields, lowercase course IDs, missing prerequisites, and other malformed input. The enhanced loader builds a replacement catalog in a temporary table, validates it, and only swaps it in if the file produced at least one usable course. A failed load leaves the current catalog untouched.
