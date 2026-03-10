#include <iostream>
#include <string>
#include <vector>
#include <algorithm>

using namespace std;

// A simple recommendation engine
void recommendCourses(const string& profile) {
    vector<string> recommendations;
    
    // Naive keyword matching for demonstration
    if (profile.find("beginner") != string::npos) {
        recommendations.push_back("Introduction to Computer Science");
    }
    if (profile.find("algorithms") != string::npos || profile.find("c++") != string::npos) {
        recommendations.push_back("Advanced Data Structures in C++");
    }
    if (profile.find("design") != string::npos || profile.find("css") != string::npos) {
        recommendations.push_back("Modern Web Design with HTML & CSS");
    }

    // Default recommendation if nothing matches
    if (recommendations.empty()) {
        recommendations.push_back("Introduction to Computer Science");
        recommendations.push_back("Modern Web Design with HTML & CSS");
    }

    cout << "Based on your profile, we recommend: ";
    for (size_t i = 0; i < recommendations.size(); ++i) {
        cout << recommendations[i];
        if (i < recommendations.size() - 1) {
            cout << " | ";
        }
    }
    cout << endl;
}

int main(int argc, char* argv[]) {
    // Expect exactly one argument besides the program name
    if (argc < 2) {
        cout << "Error: No profile provided." << endl;
        return 1;
    }

    // Combine all arguments into a single profile string
    string profile = "";
    for (int i = 1; i < argc; ++i) {
        profile += argv[i];
        if (i < argc - 1) profile += " ";
    }
    
    // Convert to lowercase for easier matching
    transform(profile.begin(), profile.end(), profile.begin(), ::tolower);

    recommendCourses(profile);

    return 0;
}
