// Michael Daniel
// CS-300 Project 2
// Used Hash Table - unordered_map

#include <cctype>
#include <string>
#include <vector>
#include <iostream>
#include <fstream>
#include <sstream>
#include <unordered_map>
#include <algorithm>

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

// Struct to hold the course data
struct Course
{
    string courseNumber; // Ex. MATH201
    string courseName; // Ex. Discrete Mathematics
    vector<string> prerequisites; // List of prereq course number

    // Constructor to run when making new Course
Course() {
    courseNumber = "";
    courseName = "";
    }
};

// Function to load course data
bool loadCourseData(unordered_map<string, Course>& courseTable) {
    string filename;

    // Prompt user for filename
    cout << "Enter filename for course data: ";
    getline(cin, filename);
    filename = trim(filename);

    // Try to open the file
    ifstream file(filename);
    
    // Check to see if file opened
    if (!file.is_open()) {
        cout << "Error: File couldn't be opened! Please doublecheck file name" << endl;
        return false;  // Exit back to menu
    }

    cout << "File opened successfully!" << endl;

    // Parse the file

    int lineCount = 0;
    string line;

    // Read each line in the file
    while (getline(file, line)) {
        lineCount++;

        // Skip empty lines
        if (line.empty()) {
            continue;
        }

        // Split line byu commas
        stringstream ss(line);
        vector<string> parts;
        string part;

        while (getline(ss, part, ',')) {
            parts.push_back(trim(part)); // Adds each part to the vector
        }

        // Check to see if we have both course name and course number
        
        if (parts.size() < 2) {
        cout << "Error reading data on line " << lineCount 
             << ": Missing course number or name" << endl;
        continue;
        }

        // New Course object
        Course newCourse;
        newCourse.courseNumber = parts[0];
        newCourse.courseName = parts[1];

        // Prerequisites parts
        for (size_t i = 2; i < parts.size(); i++) {
            //Skip empty strings
            if(!parts[i].empty()) {
                newCourse.prerequisites.push_back(parts[i]);
            }
        }

        courseTable[newCourse.courseNumber] = newCourse;

        // CSV debugging
        //cout << "Line " << lineCount << " loaded: " << parts[0] << endl;

    }

    //Validate that prereq actually exist in hash table
    for (auto& pair: courseTable) {
        Course& course = pair.second;

            for (const string& prereq : course.prerequisites) {
                //Search for the prereq in hash table
                if (courseTable.find(prereq) == courseTable.end()) {
                    // Prereq not found
                    cout << "Error: " << course.courseNumber 
                     << " has prerequisite " << prereq 
                     << " which is missing in the file" << endl;
                }
            }
    }

    file.close();
    cout << "Course data loaded successfully!" << endl;
    return true;
}

// Function to compare course numbers for sorting
bool compareCourses(const Course& a, const Course& b) {
    return a.courseNumber < b.courseNumber; 
}


// Function to print course list - Menu 2
void printCourseList(const unordered_map<string, Course>& courseTable) {
    // Check to see if hash table is empty
    if (courseTable.empty()) {
        cout << "No courses to display" << endl;
        return;
    }

    // Make temporary vector to hold all the courses
    vector<Course> courseList;

    //Copy all of the courses from has table to temp vector
    for (const auto& pair : courseTable) {
        courseList.push_back(pair.second);
    }

    // Sort by course number
    sort(courseList.begin(), courseList.end(), compareCourses);

    // Display sorted courses
    cout << "Here is a sample schedule:" << endl;
    for (const Course& course : courseList) {
        cout << course.courseNumber << ", " << course.courseName << endl;
    }

}

// Function to print single course - Menu 3

void printCourse(const unordered_map<string, Course>& courseTable) {
    string courseNumber;
    cout << "What course do you want to know about? ";
    getline(cin, courseNumber);

    // Convert user intput to uppercase
    courseNumber = toUpperCase(trim(courseNumber));

    // Search for the course in the hash table
    auto it = courseTable.find(courseNumber);

    if (it == courseTable.end()) {
        cout << "Error: Course not found!" << endl;
        return;
    }

    // Course found - get object
    const Course& course = it->second;

    // Display the course name and number
    cout << course.courseNumber << ", " << course.courseName << endl;

    // Display prereq
    if (course.prerequisites.empty()) {
        cout << "Prerequisites: None" << endl;
    }
    else {
        cout << "Prerequisites: ";
        for (size_t i = 0; i < course.prerequisites.size(); i++) {
            cout << course.prerequisites[i];
            if (i < course.prerequisites.size() - 1) {
                cout << ", "; //Adds comma between the prereq
            }
        }
        cout << endl;
    }

}



int main() {

    // Hash table to store all the courses 
    unordered_map<string, Course> courseTable;

    // Track if we've loaded the csv file yet
    bool fileDataRead = false;

    // Menu choice int
    int choice = 0;

    // Menu choice input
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

        // Convert user string input to int
        try {
            choice = stoi(choiceInput);
        }
        catch (...) {
            choice = 0; // If conversion fails, default to invalid number
        }


        if (choice == 1) {
            fileDataRead = loadCourseData(courseTable);
        }
        else if (choice == 2) {

            // Check to see if course data is loaded
            if (fileDataRead == false) {
                cout << "Error: Please load course data first (Option 1)" << endl;
            }
            else{
                printCourseList(courseTable);
            }
        }
        else if (choice == 3) {
            // check to see if course data is loaded
            if (fileDataRead == false) {
                cout << "Error: Please load course data first (Option 1)" << endl;
            }
            else{
                printCourse(courseTable);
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