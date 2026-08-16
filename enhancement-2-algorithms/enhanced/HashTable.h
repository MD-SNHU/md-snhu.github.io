// Michael Daniel
// CS-499 Milestone Three: Enhancement Two: Algorithms and Data Structures
// I'm making a custom hash table with separate chaining. This is replacing the unordered_map
// from CS-300 original project

#ifndef HASHTABLE_H
#define HASHTABLE_H

#include <cstddef>
#include <string>
#include <utility>
#include <vector>

// Struct to hold the course data. Same as original project since the table stores Courses
struct Course
{
    std::string courseNumber; // Ex. MATH201
    std::string courseName; // Ex. Discrete Mathematics
    std::vector<std::string> prerequisites; // List of prereq course numbers

    // Constructor to run when making new Course
    Course() {
        courseNumber = "";
        courseName = "";
    }
};

// Hash table that maps course numbers to Course objects
// Uses separate chaining: each bucket holds a linked list of nodes
class HashTable {
private:
    // Node for the chain in each bucket
    struct Node {
        std::string key; // Course number
        Course value; // The full course record
        Node* next; // Next node in this bucket's chain

        Node(const std::string& k, const Course& v) {
            key = k;
            value = v;
            next = nullptr;
        }
    };

    // Bucket array. Each slot points to the head of a chain (or nullptr if empty)
    std::vector<Node*> buckets;

    // Number of key/value pairs that are currently stored
    std::size_t numEntries;

    // Prime sizes for the bucket array, roughly doubling each step
    // Same strategy as GCC's unordered_map, which grows to the next prime
    static constexpr std::size_t NUM_PRIMES = 10;
    static constexpr std::size_t PRIME_SIZES[NUM_PRIMES] = {
        17, 37, 79, 163, 331, 673, 1361, 2729, 5471, 10949
    };

    std::size_t primeIndex;

    // Polynomial string hash using a multiplier of 31
    // This is the same approach as Java's String.hashCode()
    // size_t is unsigned so overflow just wraps around safely
    std::size_t hashKey(const std::string& key) const {
        std::size_t hash = 0;
        for (char c : key) {
            hash = hash * 31 + c;
        }
        return hash % buckets.size();
    }

    // Grow the bucket array to the next prime and rehash every node into it
    void resize() {
        // Hold onto the old bucket array. This copies just the pointers and not the full nodes
        std::vector<Node*> oldBuckets = buckets;

        primeIndex++;
        buckets.clear();
        buckets.resize(PRIME_SIZES[primeIndex], nullptr);

        // Walk every chain in the old array and relink each node into the new one
        // No new nodes are created, only the existing nodes are reused
        for (std::size_t i = 0; i < oldBuckets.size(); i++) {
            Node* current = oldBuckets[i];
            while (current != nullptr) {
                // Have to save next before we relink. Relinking overwrites current->next
                Node* nextNode = current->next;

                // hashKey uses buckets.size(), which is now the new size
                std::size_t newIndex = hashKey(current->key);

                current->next = buckets[newIndex];
                buckets[newIndex] = current;

                current = nextNode;
            }
        }
    }


public:
    HashTable() {
        primeIndex = 0;
        numEntries = 0;
        buckets.resize(PRIME_SIZES[primeIndex], nullptr);
    }

    // Destructor: Free every node
    ~HashTable() {
        clear();
    }

    // Delete all nodes. The bucket array keeps its current size, like standard containers do
    // Keeps the memory freeing logic all in one spot
    void clear() {
        for (std::size_t i = 0; i < buckets.size(); i++) {
            Node* current = buckets[i];
            while (current != nullptr) {
                Node* toDelete = current;
                current = current->next;
                delete toDelete;
            }
            buckets[i] = nullptr;
        }
        numEntries = 0;
    }

    // No copying. This will prevent a double free scenario
    HashTable(const HashTable&) = delete;
    HashTable& operator=(const HashTable&) = delete;

    // Swap the contents of two tables. The loader will use this to swap in a validated catalog
    void swap(HashTable& other) {
        buckets.swap(other.buckets);
        std::swap(numEntries, other.numEntries);
        std::swap(primeIndex, other.primeIndex);
    }

    // Insert a course. Returns false if the key already exists
    // First entry will be kept
    bool insert(const std::string& key, const Course& course) {
        std::size_t index = hashKey(key);

        // Walk the bucket's chain to check for a duplicate key
        Node* current = buckets[index];
        while (current != nullptr) {
            if (current->key == key) {
                return false; // Key already exists
            }
            current = current->next;
        }

        // Not found. Insert at the head of the chain
        Node* newNode = new Node(key, course);
        newNode->next = buckets[index];
        buckets[index] = newNode;
        numEntries++;

        // Resize when the load factor goes past 1.0, same threshold as unordered_map
        // Have to check that we're not already at the largest prime
        if ((double)numEntries / buckets.size() > 1.0 && primeIndex < NUM_PRIMES - 1) {
            resize();
        }

        return true;
    }

    // Find a course by key. Returns a pointer to the Course or nullptr if not found
    Course* find(const std::string& key) {
        std::size_t index = hashKey(key);

        // Walk the chain in this bucket looking for the key
        Node* current = buckets[index];
        while (current != nullptr) {
            if (current->key == key) {
                return &(current->value);
            }
            current = current->next;
        }

        return nullptr; // Not in the table
    }

    // Read-only version of find. This is so functions taking a const HashTable& can still search
    const Course* find(const std::string& key) const {
        std::size_t index = hashKey(key);

        Node* current = buckets[index];
        while (current != nullptr) {
            if (current->key == key) {
                return &(current->value);
            }
            current = current->next;
        }

        return nullptr;
    }

    // Remove a course by key. Returns true if course was removed
    bool remove(const std::string& key) {
        std::size_t index = hashKey(key);

        Node* current = buckets[index];
        Node* previous = nullptr;

        // Walk the chain and keep track of the node behind
        while (current != nullptr) {
            if (current->key == key) {
                if (previous == nullptr) {
                    // Removing the head. The bucket itself points to this node
                    buckets[index] = current->next;
                }
                else {
                    // Removing mid-chain. This will route the previous node around this one
                    previous->next = current->next;
                }
                delete current;
                numEntries--;
                return true;
            }
            previous = current;
            current = current->next;
        }

        return false; // Key not in the table
    }


    std::size_t size() const {
        return numEntries;
    }

    bool empty() const {
        return numEntries == 0;
    }

    // Collect every key in the table. These are in whatever order the buckets are holding them
    // The caller sorts these since the hash table itself has no sorted order
    std::vector<std::string> getKeys() const {
        std::vector<std::string> keys;
        keys.reserve(numEntries);

        for (std::size_t i = 0; i < buckets.size(); i++) {
            Node* current = buckets[i];
            while (current != nullptr) {
                keys.push_back(current->key);
                current = current->next;
            }
        }

        return keys;
    }

    // Diagnostics for testing and benchmarking

    std::size_t bucketCount() const {
        return buckets.size();
    }

    double loadFactor() const {
        return (double)numEntries / buckets.size();
    }

    // Length of the longest chain. This shows how well the hash is distributing keys
    std::size_t maxChainLength() const {
        std::size_t maxLength = 0;

        for (std::size_t i = 0; i < buckets.size(); i++) {
            std::size_t length = 0;
            Node* current = buckets[i];
            while (current != nullptr) {
                length++;
                current = current->next;
            }
            if (length > maxLength) {
                maxLength = length;
            }
        }

        return maxLength;
    }

};

#endif