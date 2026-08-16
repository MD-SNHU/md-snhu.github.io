// Michael Daniel
// CS-499 Milestone Three: Enhancement Two
// Benchmark for the custom hash table and the cached sorted key list
// Measures insert, lookup, and the old vs new way of printing in sorted order
// This is a separate program from the course planner. Build with -O2

#include <algorithm>
#include <chrono>
#include <cstdlib>
#include <iostream>
#include <string>
#include <unordered_map> // Only used to reproduce the original implementation
#include <vector>

#include "HashTable.h"

using namespace std;

// Make n fake courses with keys like CSCI101, MATH205, etc
// Same generated list gets used for every test so the comparison is fair
vector<Course> makeCourses(int n) {
    // A few department prefixes so the keys aren't all identical up front
    vector<string> prefixes = { "CSCI", "MATH", "ENGL", "BIOL", "HIST" };

    vector<Course> courses;
    courses.reserve(n);

    for (int i = 0; i < n; i++) {
        Course c;
        c.courseNumber = prefixes[i % prefixes.size()] + to_string(100 + i);
        c.courseName = "Generated Course " + to_string(i);

        // Real CSV course records have 0-2 prereqs, so the generated ones do too
        // This matters for the old way, which copies whole Course objects
        if (i % 3 == 1 && i >= 1) {
            c.prerequisites.push_back(courses[i - 1].courseNumber);
        }
        else if (i % 3 == 2 && i >= 2) {
            c.prerequisites.push_back(courses[i - 1].courseNumber);
            c.prerequisites.push_back(courses[i - 2].courseNumber);
        }

        courses.push_back(c);
    }

    return courses;
}

// Stopwatch helper. Returns microseconds between start and now
long long elapsedMicro(chrono::steady_clock::time_point start) {
    auto end = chrono::steady_clock::now();
    return chrono::duration_cast<chrono::microseconds>(end - start).count();
}

// Compare course numbers for sorting. Same idea as compareCourses in the original program
bool compareCourses(const Course& a, const Course& b) {
    return a.courseNumber < b.courseNumber;
}

int main() {
    // Sizes to test. 10000 stays under the hash table's largest prime (10949)
    vector<int> sizes = { 100, 1000, 10000 };

    const int RUNS = 5; // I went with 5 runs to help average out the noise
    const int LOOKUP_COUNT = 10000; // Lookups per test
    const int PRINT_REPEATS = 100; // Sorted prints per test

    // Checksum keeps the compiler from optimizing the benchmark work away
    // If nothing ever reads the results, -O2 is allowed to delete the whole loop
    long long checksum = 0;

    for (int n : sizes) {
        cout << "==== Catalog size: " << n << " courses ====" << endl;

        vector<Course> courses = makeCourses(n);

        // Test 1: Insert all courses
        {
            long long insertTotal = 0;

            for (int run = 0; run < RUNS; run++) {
                HashTable table;
                auto start = chrono::steady_clock::now();
                for (const Course& c : courses) {
                    table.insert(c.courseNumber, c);
                }
                insertTotal += elapsedMicro(start);
                checksum += table.size();
            }

            cout << "Insert " << n << " courses: " << (insertTotal / RUNS) << " microseconds" << endl;
        }

        // Build one table for the rest of the tests
        HashTable table;
        for (const Course& c : courses) {
            table.insert(c.courseNumber, c);
        }

        // Show how well the hash spread the keys out
        cout << "Table stats: " << table.bucketCount() << " buckets, "
             << "load factor " << table.loadFactor() << ", "
             << "longest chain " << table.maxChainLength() << endl;

        // Test 2: Random lookups
        // If lookups average O(1) this total should stay fairly flat as the
        // catalog grows instead of growing along with it
        {
            // Build the key sequence first so timing only covers the lookups
            // Fixed seed so every benchmark run uses the same "random" order
            srand(42);
            vector<string> lookupKeys;
            lookupKeys.reserve(LOOKUP_COUNT);
            for (int i = 0; i < LOOKUP_COUNT; i++) {
                lookupKeys.push_back(courses[rand() % courses.size()].courseNumber);
            }

            long long lookupTotal = 0;

            for (int run = 0; run < RUNS; run++) {
                auto start = chrono::steady_clock::now();
                for (const string& key : lookupKeys) {
                    const Course* found = table.find(key);
                    if (found != nullptr) {
                        checksum += found->courseName.length();
                    }
                }
                lookupTotal += elapsedMicro(start);
            }

            cout << LOOKUP_COUNT << " random lookups: " << (lookupTotal / RUNS) << " microseconds" << endl;
        }

        // Test 3: Sorted output the old way
        // This is the original program sorting method. It iterated the unordered_map, copied
        // every full Course into a vector, and sorted the copies on every print
        {
            // Original style table built once
            unordered_map<string, Course> originalTable;
            for (const Course& c : courses) {
                originalTable[c.courseNumber] = c;
            }

            long long oldWay = 0;

            for (int run = 0; run < RUNS; run++) {
                auto start = chrono::steady_clock::now();
                for (int rep = 0; rep < PRINT_REPEATS; rep++) {
                    // Same copy and sort logic as printCourseList in the original program
                    vector<Course> courseList;
                    for (const auto& pair : originalTable) {
                        courseList.push_back(pair.second);
                    }
                    sort(courseList.begin(), courseList.end(), compareCourses);

                    // Walk the sorted result like a print would
                    for (const Course& c : courseList) {
                        checksum += c.courseName.length();
                    }
                }
                oldWay += elapsedMicro(start);
            }

            cout << PRINT_REPEATS << " sorted prints, old way (copy and sort every time): "
                 << (oldWay / RUNS) << " microseconds" << endl;
        }

        // Test 4: Sorted output the new way
        // Sort the keys once like the loader does, then every print just walks the
        // cached keys and looks each course up. Same number of prints as the old way
        {
            long long newWay = 0;

            for (int run = 0; run < RUNS; run++) {
                auto start = chrono::steady_clock::now();

                // The one time sort counts as part of the time cost. It happens once per load
                vector<string> sortedKeys = table.getKeys();
                sort(sortedKeys.begin(), sortedKeys.end());

                for (int rep = 0; rep < PRINT_REPEATS; rep++) {
                    for (const string& key : sortedKeys) {
                        const Course* found = table.find(key);
                        if (found != nullptr) {
                            checksum += found->courseName.length();
                        }
                    }
                }
                newWay += elapsedMicro(start);
            }

            cout << PRINT_REPEATS << " sorted prints, new way (sort once and reuse cached keys): "
                 << (newWay / RUNS) << " microseconds" << endl;
        }

        cout << endl;
    }

    // Print the checksum so the compiler can't throw the work away
    cout << "(checksum: " << checksum << ")" << endl;

    return 0;
}