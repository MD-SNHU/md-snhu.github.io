// Michael Daniel
// CS-499 Milestone Three: Enhancement Two: Algorithms and Data Structures
// Enhanced version of my CS-300 course planner
// The unordered_map is replaced by my custom hash table in HashTable.h
// Sorted printing now uses a cached key list instead of re-sorting every time

#include <algorithm>
#include <cctype>
#include <fstream>
#include <iostream>
#include <sstream>
#include <string>
#include <vector>

#include "HashTable.h"

using namespace std;

// Whitespace trim
string trim(const string& str) {
    size_t first = str.find_first_not_of(" \t\r\n");
    if (first == string::npos) return "";
    size_t last = str.find_last_not_of(" \t\r\n");
    return str.substr(first, (last - first + 1));
}

// Convert to Uppercase
string toUpperCase(string str) {
    for (char& c : str) {
        c = toupper(c);
    }
    return str;
}

// ENHANCEMENT: new class that holds the hash table and the sorted key
// cache together so they can't get out of sync. Also means there's no more
// fileDataRead flag. The menu just asks the catalog if it has data
class Catalog {
private:
    HashTable courseTable;
    vector<string> sortedKeys; // Course numbers in sorted order. This is rebuilt once per load

public:
    // True when no catalog has been loaded yet
    bool empty() const {
        return courseTable.empty();
    }

    // Look up one course by its number
    const Course* findCourse(const string& courseNumber) const {
        return courseTable.find(courseNumber);
    }

    // The sorted course numbers for ordered printing
    const vector<string>& getSortedKeys() const {
        return sortedKeys;
    }

    // Loads a new catalog from a CSV file
    bool loadFromFile(const string& filename);
};

// ENHANCEMENT: complete rewrite of the loading process.
// Records are built in a temporary table, and the existing catalog is
// replaced only if the file produces at least one usable course.
// Failed loads leave the current catalog unchanged.
bool Catalog::loadFromFile(const string& filename) {

    // Try to open the file
    ifstream file(filename);

    // Check to see if file opened
    if (!file.is_open()) {
        cout << "Error: File couldn't be opened! Please doublecheck file name" << endl;
        cout << "The current catalog was not changed." << endl;
        return false;
    }

    cout << "File opened successfully!" << endl;

    // Everything loads into a temporary table first
    // The real catalog is only replaced if this file turns out to be valid
    HashTable tempTable;

    int lineCount = 0;
    int skippedLines = 0;
    int duplicates = 0;
    string line;

    // Read each line in the file
    while (getline(file, line)) {
        lineCount++;

        // Skip empty lines
        if (trim(line).empty()) {
            continue;
        }

        // Split line by commas
        stringstream ss(line);
        vector<string> parts;
        string part;

        while (getline(ss, part, ',')) {
            parts.push_back(trim(part)); // Adds each part to the vector
        }

        // Check to see if we have both course number and course name
        if (parts.size() < 2 || parts[0].empty() || parts[1].empty()) {
            cout << "Warning: Skipping line " << lineCount
                 << ": Missing course number or name" << endl;
            skippedLines++;
            continue;
        }

        // New Course object
        // ENHANCEMENT: course numbers get uppercased here so they always
        // match the uppercased search input. The old version stored keys
        // exactly as written, so a lowercase key could never be found
        Course newCourse;
        newCourse.courseNumber = toUpperCase(parts[0]);
        newCourse.courseName = parts[1];

        // Prerequisites get the same normalization as the course numbers
        for (size_t i = 2; i < parts.size(); i++) {
            // Skip empty strings
            if (!parts[i].empty()) {
                newCourse.prerequisites.push_back(toUpperCase(parts[i]));
            }
        }

        // Insert returns false on a duplicate key. First one in the file wins
        if (!tempTable.insert(newCourse.courseNumber, newCourse)) {
            cout << "Warning: Duplicate course " << newCourse.courseNumber
                 << " on line " << lineCount << ". Keeping the first one" << endl;
            duplicates++;
        }
    }

    file.close();

    // A file with no usable courses is a hard failure. Keep the old catalog
    if (tempTable.empty()) {
        cout << "Error: No valid courses found in this file." << endl;
        cout << "The current catalog was not changed." << endl;
        return false;
    }

    // Warn about prerequisites that don't exist in this file
    // Same check as the original program. However, now it runs on the temp table before swapping
    vector<string> tempKeys = tempTable.getKeys();
    for (const string& key : tempKeys) {
        const Course* course = tempTable.find(key);
        for (const string& prereq : course->prerequisites) {
            if (tempTable.find(prereq) == nullptr) {
                cout << "Warning: " << course->courseNumber
                     << " has prerequisite " << prereq
                     << " which is missing in the file" << endl;
            }
        }
    }

    // File passed validation. Sort the keys once here so printing never has to
    sort(tempKeys.begin(), tempKeys.end());

    // Swap the temp catalog in. The old table ends up in tempTable
    // and gets cleaned up by its destructor when this function returns
    courseTable.swap(tempTable);
    sortedKeys.swap(tempKeys);

    // Report how many courses actually loaded and what got skipped.
    cout << "Course data loaded successfully: " << courseTable.size() << " courses";
    if (skippedLines > 0 || duplicates > 0) {
        cout << " (" << skippedLines << " lines skipped, " << duplicates << " duplicates ignored)";
    }
    cout << endl;

    return true;
}

// Print the full course list in sorted order - Menu 2
// ENHANCEMENT: this just walks the cached sorted keys now. The old version
// copied every course into a vector and re-sorted it on every single print
void printCourseList(const Catalog& catalog) {
    cout << "Here is a sample schedule:" << endl;

    for (const string& key : catalog.getSortedKeys()) {
        const Course* course = catalog.findCourse(key);
        if (course != nullptr) {
            cout << course->courseNumber << ", " << course->courseName << endl;
        }
    }
}

// Print a single course with its prerequisites - Menu 3
void printCourse(const Catalog& catalog) {
    string courseNumber;
    cout << "What course do you want to know about? ";
    getline(cin, courseNumber);

    courseNumber = toUpperCase(trim(courseNumber));

    const Course* course = catalog.findCourse(courseNumber);

    if (course == nullptr) {
        cout << "Error: Course not found!" << endl;
        return;
    }

    cout << course->courseNumber << ", " << course->courseName << endl;

    if (course->prerequisites.empty()) {
        cout << "Prerequisites: None" << endl;
    }
    else {
        cout << "Prerequisites: ";
        for (size_t i = 0; i < course->prerequisites.size(); i++) {
            cout << course->prerequisites[i];
            if (i < course->prerequisites.size() - 1) {
                cout << ", "; //Adds comma between the prereq
            }
        }
        cout << endl;
    }
}

int main() {

    // The catalog owns the hash table and the sorted key cache
    Catalog catalog;

    int choice = 0;
    string choiceInput;

    cout << "Welcome to the course planner." << endl;

    while (choice != 9) {
        cout << endl;
        cout << "1. Load Data Structure." << endl;
        cout << "2. Print Course List." << endl;
        cout << "3. Print Course." << endl;
        cout << "9. Exit" << endl;
        cout << "What would you like to do? ";

        getline(cin, choiceInput);
        choiceInput = trim(choiceInput);

        // Convert user string input to int
        // ENHANCEMENT: stoi tells us how many characters it used, so
        // input like 2abc gets rejected instead of being treated as 2
        try {
            size_t charsUsed = 0;
            choice = stoi(choiceInput, &charsUsed);
            if (charsUsed != choiceInput.length()) {
                choice = 0; // Extra junk after the number means invalid input
            }
        }
        catch (...) {
            choice = 0; // If conversion fails default to invalid number
        }

        if (choice == 1) {
            string filename;
            cout << "Enter filename for course data: ";
            getline(cin, filename);
            filename = trim(filename);

            catalog.loadFromFile(filename);
        }
        else if (choice == 2) {
            if (catalog.empty()) {
                cout << "Error: Please load course data first (Option 1)" << endl;
            }
            else {
                printCourseList(catalog);
            }
        }
        else if (choice == 3) {
            if (catalog.empty()) {
                cout << "Error: Please load course data first (Option 1)" << endl;
            }
            else {
                printCourse(catalog);
            }
        }
        else if (choice == 9) {
            cout << "Thank you for using the course planner!" << endl;
        }
        else {
            cout << choice << " is not a valid option." << endl;
        }
    }

    return 0;
}