from flask import Flask, render_template, request, jsonify
import subprocess
import os

app = Flask(__name__)

# Absolute path to the cpp engine executable
ENGINE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cpp_core', 'engine.exe')

# Mock data for courses
COURSES = [
    {
        "id": 1,
        "title": "Introduction to Computer Science",
        "description": "Learn the basics of computer science using Python.",
        "instructor": "Dr. Alan Turing",
        "level": "Beginner",
        "tags": ["Python", "Algorithms"],
        "content": [
            {
                "module": "Python Basics & Variables",
                "video_url": "https://www.youtube.com/embed/kqtD5dpn9C8",
                "notes": [
                    "Python is an interpreted, high-level, general-purpose programming language.",
                    "Variables are dynamically typed, meaning you don't need to declare their type.",
                    "Common data types: int (integer), float (decimal), str (string), bool (boolean)."
                ],
                "qa": [
                    {"q": "What is Python?", "a": "Python is a high-level, dynamically typed programming language known for its readability."},
                    {"q": "How do you declare a variable in Python?", "a": "You simply assign a value to a name, e.g., 'x = 5'. No type declaration is needed."}
                ],
                "programs": [
                    {"name": "Hello World Program", "code": "print(\"Hello, World!\")"},
                    {"name": "Variables and Types", "code": "age = 25\nname = \"Alice\"\nprint(f\"{name} is {age} years old.\")"}
                ]
            },
            {
                "module": "Control Flow & Functions",
                "video_url": "https://www.youtube.com/embed/PqFKRqpHrjw",
                "notes": [
                    "Control flow statements like if, elif, and else allow programs to make decisions.",
                    "Loops (for, while) give you the ability to repeat actions without duplicating code.",
                    "Functions (defined using def) encapsulate reusable logic into accessible blocks."
                ],
                "qa": [
                    {"q": "What is a loop?", "a": "A loop is used to execute a block of code repeatedly. Python has 'for' and 'while' loops."},
                    {"q": "How do you define a function?", "a": "Using the 'def' keyword followed by the function name and parentheses."}
                ],
                "programs": [
                    {"name": "Fibonacci Sequence", "code": "def fibonacci(n):\n    a, b = 0, 1\n    for _ in range(n):\n        print(a, end=' ')\n        a, b = b, a + b\n\nfibonacci(5)"},
                    {"name": "Check Even or Odd", "code": "def check_even(num):\n    if num % 2 == 0:\n        return 'Even'\n    else:\n        return 'Odd'\n\nprint(check_even(10))"}
                ]
            }
        ],
        "exam": [
            {"id": "q1", "text": "What is the output of `type(lambda: None)`?", "options": [{"val": "A", "label": "<class 'function'>"}, {"val": "B", "label": "<type 'lambda'>"}, {"val": "C", "label": "<class 'NoneType'>"}, {"val": "D", "label": "<class 'method'>"}], "answer": "A"},
            {"id": "q2", "text": "Which built-in function can be used to iterate over a sequence of numbers?", "options": [{"val": "A", "label": "enumerate()"}, {"val": "B", "label": "range()"}, {"val": "C", "label": "sequence()"}, {"val": "D", "label": "xrange()"}], "answer": "B"},
            {"id": "q3", "text": "What is the key difference between a list and a tuple?", "options": [{"val": "A", "label": "Tuples can only store strings."}, {"val": "B", "label": "Lists cannot be nested."}, {"val": "C", "label": "Tuples are immutable, lists are mutable."}, {"val": "D", "label": "There is no difference."}], "answer": "C"},
            {"id": "q4", "text": "What does the `yield` keyword do in Python?", "options": [{"val": "A", "label": "Halts the program."}, {"val": "B", "label": "Returns a generator object."}, {"val": "C", "label": "Replaces the `return` statement permanently."}, {"val": "D", "label": "Imports a module."}], "answer": "B"},
            {"id": "q5", "text": "How can you trigger an exception manually in Python?", "options": [{"val": "A", "label": "throw Exception()"}, {"val": "B", "label": "raise Exception()"}, {"val": "C", "label": "catch Exception()"}, {"val": "D", "label": "error Exception()"}], "answer": "B"},
            {"id": "q6", "text": "What is a 'docstring' in Python?", "options": [{"val": "A", "label": "A string containing medical data."}, {"val": "B", "label": "A literal specified in source code used to document specific segments."}, {"val": "C", "label": "An encrypted password string."}, {"val": "D", "label": "A string that cannot be modified."}], "answer": "B"},
            {"id": "q7", "text": "What is the purpose of `__init__` in a Python class?", "options": [{"val": "A", "label": "It initializes the program memory."}, {"val": "B", "label": "It serves as the destructor."}, {"val": "C", "label": "It serves as the constructor."}, {"val": "D", "label": "It cleans up class variables."}], "answer": "C"},
            {"id": "q8", "text": "What does the `**` operator do in Python?", "options": [{"val": "A", "label": "Multiplication."}, {"val": "B", "label": "Modulo division."}, {"val": "C", "label": "Exponentiation."}, {"val": "D", "label": "Pointer dereferencing."}], "answer": "C"},
            {"id": "q9", "text": "How is memory managed in Python?", "options": [{"val": "A", "label": "Manually by the programmer using malloc."}, {"val": "B", "label": "By the operating system directly."}, {"val": "C", "label": "By a private heap space managed by the Python memory manager."}, {"val": "D", "label": "Python does not use memory."}], "answer": "C"},
            {"id": "q10", "text": "What is a decorator in Python?", "options": [{"val": "A", "label": "A function that extends the behavior of another function without modifying it."}, {"val": "B", "label": "A CSS tag mapped to a Python class."}, {"val": "C", "label": "A module for command-line UI."}, {"val": "D", "label": "A tool to compile code."}], "answer": "A"},
            {"id": "q11", "text": "Which collection is unordered, changeable, and indexed?", "options": [{"val": "A", "label": "List"}, {"val": "B", "label": "Dictionary"}, {"val": "C", "label": "Tuple"}, {"val": "D", "label": "Set"}], "answer": "B"},
            {"id": "q12", "text": "What does `zip()` do in Python?", "options": [{"val": "A", "label": "Compresses files into a .zip archive."}, {"val": "B", "label": "Returns an iterator of tuples pairing elements from given iterables."}, {"val": "C", "label": "Unzips an archive."}, {"val": "D", "label": "Closes a loop iterator."}], "answer": "B"},
            {"id": "q13", "text": "What is the result of `3 / 2` in Python 3?", "options": [{"val": "A", "label": "1"}, {"val": "B", "label": "1.5"}, {"val": "C", "label": "2"}, {"val": "D", "label": "1.0"}], "answer": "B"},
            {"id": "q14", "text": "What is a lambda function?", "options": [{"val": "A", "label": "A Greek mathematical constant."}, {"val": "B", "label": "A function that runs on AWS Lambda naturally."}, {"val": "C", "label": "An anonymous function expressed as a single statement."}, {"val": "D", "label": "A built-in GUI function."}], "answer": "C"},
            {"id": "q15", "text": "What does the `is` operator do?", "options": [{"val": "A", "label": "Tests if variables map to identical values."}, {"val": "B", "label": "Tests if two variables point to the same object in memory."}, {"val": "C", "label": "Assigns a value to a variable."}, {"val": "D", "label": "Checks if a class exists."}], "answer": "B"},
            {"id": "q16", "text": "How do you create a shallow copy of a list?", "options": [{"val": "A", "label": "list.copy()"}, {"val": "B", "label": "list.clone()"}, {"val": "C", "label": "list.duplicate()"}, {"val": "D", "label": "copy.deep(list)"}], "answer": "A"},
            {"id": "q17", "text": "What is pickling and unpickling?", "options": [{"val": "A", "label": "Preserving variables in a frozen state."}, {"val": "B", "label": "Serialization and deserialization of Python objects."}, {"val": "C", "label": "Extracting subsets of lists."}, {"val": "D", "label": "Removing unused modules."}], "answer": "B"},
            {"id": "q18", "text": "What does `*args` mean in a function definition?", "options": [{"val": "A", "label": "It acts as a pointer to the argument."}, {"val": "B", "label": "It multiplies the arguments."}, {"val": "C", "label": "It passes a variable number of keyword arguments."}, {"val": "D", "label": "It passes a variable number of positional arguments."}], "answer": "D"},
            {"id": "q19", "text": "What is the Global Interpreter Lock (GIL)?", "options": [{"val": "A", "label": "A security feature preventing unauthorized execution."}, {"val": "B", "label": "A mutex preventing multiple threads from executing Python bytecodes simultaneously."}, {"val": "C", "label": "A network license key mechanism."}, {"val": "D", "label": "A module installed via pip."}], "answer": "B"},
            {"id": "q20", "text": "Which of the following is NOT a built-in Python data type?", "options": [{"val": "A", "label": "list"}, {"val": "B", "label": "dict"}, {"val": "C", "label": "array"}, {"val": "D", "label": "tuple"}], "answer": "C"},
            {"id": "q21", "text": "What happens if you try to access a key in a dictionary that doesn't exist?", "options": [{"val": "A", "label": "It returns None."}, {"val": "B", "label": "A KeyError is raised."}, {"val": "C", "label": "It creates the key automatically."}, {"val": "D", "label": "It throws a SyntaxError."}], "answer": "B"},
            {"id": "q22", "text": "What does `pass` signify in a block of code?", "options": [{"val": "A", "label": "Skips the next iteration."}, {"val": "B", "label": "A null operation; nothing happens."}, {"val": "C", "label": "Exits the loop."}, {"val": "D", "label": "Fails the current test assertion."}], "answer": "B"},
            {"id": "q23", "text": "What does `enumerate()` do?", "options": [{"val": "A", "label": "Counts the letters in a string."}, {"val": "B", "label": "Evaluates a mathematical expression."}, {"val": "C", "label": "Finds prime numbers in a list."}, {"val": "D", "label": "Adds a counter to an iterable."}], "answer": "D"},
            {"id": "q24", "text": "Which mode is used to open a file for appending data?", "options": [{"val": "A", "label": "'r'"}, {"val": "B", "label": "'w'"}, {"val": "C", "label": "'a'"}, {"val": "D", "label": "'x'"}], "answer": "C"},
            {"id": "q25", "text": "What is a set in Python?", "options": [{"val": "A", "label": "An ordered list of items."}, {"val": "B", "label": "An unordered collection of unique elements."}, {"val": "C", "label": "A type of dictionary for single values."}, {"val": "D", "label": "A tuple that can be altered."}], "answer": "B"}
        ]
    },
    {
        "id": 2,
        "title": "Advanced Data Structures in C++",
        "description": "Deep dive into complex data structures and algorithms.",
        "instructor": "Bjarne Stroustrup",
        "level": "Advanced",
        "tags": ["C++", "Data Structures"],
        "content": [
            {
                "module": "Pointers and Memory",
                "video_url": "https://www.youtube.com/embed/zuegQmMdy8M",
                "notes": [
                    "C++ provides direct hardware memory manipulation through pointers.",
                    "A pointer holds the memory address of another variable.",
                    "Dynamic memory allocation requires manual management to prevent memory leaks."
                ],
                "qa": [
                    {"q": "What is a pointer?", "a": "A variable whose value is the address of another variable."},
                    {"q": "How do you allocate dynamic memory in C++?", "a": "Using the 'new' operator combined with data types, like 'new int'."}
                ],
                "programs": [
                    {"name": "Pointer Basics", "code": "int var = 20;\nint *ptr;\nptr = &var;\ncout << *ptr;"}
                ]
            }
        ],
        "exam": [
            {"id": "q1", "text": "What does a std::unique_ptr guarantee regarding object destruction?", "options": [{"val": "A", "label": "It guarantees destruction when the pointer goes out of scope."}, {"val": "B", "label": "It shares ownership with std::shared_ptr."}, {"val": "C", "label": "It never destroys the object."}, {"val": "D", "label": "It requires manual 'delete' calls."}], "answer": "A"},
            {"id": "q2", "text": "Which cast operator should be used for upcasting in an inheritance hierarchy?", "options": [{"val": "A", "label": "reinterpret_cast"}, {"val": "B", "label": "static_cast"}, {"val": "C", "label": "dynamic_cast"}, {"val": "D", "label": "const_cast"}], "answer": "B"},
            {"id": "q3", "text": "What is the primary role of a virtual destructor?", "options": [{"val": "A", "label": "To instantiate an abstract class."}, {"val": "B", "label": "To ensure derived class destructors are called when deleted via base pointer."}, {"val": "C", "label": "To prevent object destruction."}, {"val": "D", "label": "To allocate virtual memory."}], "answer": "B"},
            {"id": "q4", "text": "What does 'constexpr' signify in modern C++?", "options": [{"val": "A", "label": "A variable that cannot be changed after initialization during runtime."}, {"val": "B", "label": "An expression evaluated at compile time."}, {"val": "C", "label": "A function that throws exceptions."}, {"val": "D", "label": "A pointer to a constant."}], "answer": "B"},
            {"id": "q5", "text": "How do C++ templates achieve generic programming?", "options": [{"val": "A", "label": "Through dynamic typing at runtime."}, {"val": "B", "label": "By generating specialized code for specific types at compile time."}, {"val": "C", "label": "Using inheritance from a common root 'Object' class."}, {"val": "D", "label": "Via preprocessor text replacement."}], "answer": "B"},
            {"id": "q6", "text": "What is slicing in the context of C++ object passing?", "options": [{"val": "A", "label": "Splitting an array into smaller chunks."}, {"val": "B", "label": "Passing a derived class by value to a base class parameter, losing derived attributes."}, {"val": "C", "label": "Dividing program execution into threads."}, {"val": "D", "label": "Removing 'const' correctness using const_cast."}], "answer": "B"},
            {"id": "q7", "text": "In a multithreaded environment, what does std::mutex prevent?", "options": [{"val": "A", "label": "Memory leaks."}, {"val": "B", "label": "Dangling pointers."}, {"val": "C", "label": "Data races by ensuring mutual exclusion."}, {"val": "D", "label": "Compilation errors."}], "answer": "C"},
            {"id": "q8", "text": "What is 'RAII' an acronym for?", "options": [{"val": "A", "label": "Resource Acquisition Is Initialization."}, {"val": "B", "label": "Runtime Application Interface Integration."}, {"val": "C", "label": "Random Allocation Inside Instructions."}, {"val": "D", "label": "Read Access Is Isolated."}], "answer": "A"},
            {"id": "q9", "text": "Which STL container provides fastest random access and contiguous memory allocation?", "options": [{"val": "A", "label": "std::list"}, {"val": "B", "label": "std::deque"}, {"val": "C", "label": "std::vector"}, {"val": "D", "label": "std::map"}], "answer": "C"},
            {"id": "q10", "text": "What is the Big O complexity of searching in a std::unordered_map?", "options": [{"val": "A", "label": "O(log N)"}, {"val": "B", "label": "O(N)"}, {"val": "C", "label": "O(N log N)"}, {"val": "D", "label": "O(1) on average"}], "answer": "D"},
            {"id": "q11", "text": "When should you use std::move?", "options": [{"val": "A", "label": "When copying heavy objects."}, {"val": "B", "label": "When you want to transfer ownership of resources without copying."}, {"val": "C", "label": "When moving files on disk."}, {"val": "D", "label": "When iterating through a vector backwards."}], "answer": "B"},
            {"id": "q12", "text": "What is a 'dangling pointer'?", "options": [{"val": "A", "label": "A pointer to an unallocated memory block."}, {"val": "B", "label": "A smart pointer."}, {"val": "C", "label": "A pointer pointing to memory that has already been deallocated."}, {"val": "D", "label": "A NULL pointer."}], "answer": "C"},
            {"id": "q13", "text": "Which design pattern restricts object creation for a class to only one instance?", "options": [{"val": "A", "label": "Factory"}, {"val": "B", "label": "Observer"}, {"val": "C", "label": "Singleton"}, {"val": "D", "label": "Decorator"}], "answer": "C"},
            {"id": "q14", "text": "What is the purpose of 'std::bind'?", "options": [{"val": "A", "label": "To link a DLL."}, {"val": "B", "label": "To generate forwarding call wrappers, allowing partial argument application."}, {"val": "C", "label": "To bind a variable to memory."}, {"val": "D", "label": "To attach a thread to a specific CPU core."}], "answer": "B"},
            {"id": "q15", "text": "What problem does virtual inheritance solve?", "options": [{"val": "A", "label": "Memory fragmentation."}, {"val": "B", "label": "The Diamond Problem in multiple inheritance."}, {"val": "C", "label": "Polymorphic dispatch overhead."}, {"val": "D", "label": "Stack overflow exceptions."}], "answer": "B"},
            {"id": "q16", "text": "How do lambda expressions capture variables by reference?", "options": [{"val": "A", "label": "[=]"}, {"val": "B", "label": "[ref]"}, {"val": "C", "label": "[&]"}, {"val": "D", "label": "[*]"}], "answer": "C"},
            {"id": "q17", "text": "What is 'SFINAE'?", "options": [{"val": "A", "label": "Simple Function In Network Architecture Engine."}, {"val": "B", "label": "Substitution Failure Is Not An Error, a template metaprogramming concept."}, {"val": "C", "label": "A standard formatting library in C++20."}, {"val": "D", "label": "A compiler optimization technique."}], "answer": "B"},
            {"id": "q18", "text": "What is the advantage of 'override' keyword in C++11?", "options": [{"val": "A", "label": "It makes functions execute faster."}, {"val": "B", "label": "It ensures at compile time that the function genuinely overrides a base class virtual function."}, {"val": "C", "label": "It allocates memory dynamically."}, {"val": "D", "label": "It prevents a class from being inherited."}], "answer": "B"},
            {"id": "q19", "text": "How is a 'std::thread' detached from the main execution thread?", "options": [{"val": "A", "label": "Using thread.join()"}, {"val": "B", "label": "Using thread.unbind()"}, {"val": "C", "label": "Using thread.detach()"}, {"val": "D", "label": "Using thread.start()"}], "answer": "C"},
            {"id": "q20", "text": "Which exception is thrown by 'new' on memory allocation failure?", "options": [{"val": "A", "label": "std::bad_alloc"}, {"val": "B", "label": "std::out_of_range"}, {"val": "C", "label": "std::logic_error"}, {"val": "D", "label": "std::runtime_error"}], "answer": "A"},
            {"id": "q21", "text": "What characterizes an 'lvalue'?", "options": [{"val": "A", "label": "An expression that points to a specific memory location."}, {"val": "B", "label": "A temporary value without a memory location."}, {"val": "C", "label": "A constant expression."}, {"val": "D", "label": "A function that returns void."}], "answer": "A"},
            {"id": "q22", "text": "What does CRTP stand for in template metaprogramming?", "options": [{"val": "A", "label": "Current Runtime Thread Processor."}, {"val": "B", "label": "Curiously Recurring Template Pattern."}, {"val": "C", "label": "Constant Return Type Polymorphism."}, {"val": "D", "label": "Class Routine Type Parser."}], "answer": "B"},
            {"id": "q23", "text": "In C++, what happens if an exception leaves a destructor?", "options": [{"val": "A", "label": "It is safely caught by the main catch block."}, {"val": "B", "label": "It gets ignored completely."}, {"val": "C", "label": "The program calls std::terminate() and aborts."}, {"val": "D", "label": "The garbage collector handles it."}], "answer": "C"},
            {"id": "q24", "text": "What is type elision (e.g. Return Value Optimization)?", "options": [{"val": "A", "label": "Converting integers to floats."}, {"val": "B", "label": "Removing runtime type information (RTTI)."}, {"val": "C", "label": "A compiler optimization that eliminates unnecessary copying of return values."}, {"val": "D", "label": "Hiding base class members in derived classes."}], "answer": "C"},
            {"id": "q25", "text": "What is the primary characteristic of std::atomic types?", "options": [{"val": "A", "label": "They operate faster than normal variables."}, {"val": "B", "label": "They guarantee atomic operations without traditional mutex locking."}, {"val": "C", "label": "They are permanently stored in the CPU cache."}, {"val": "D", "label": "They cannot be used with floating point numbers."}], "answer": "B"}
        ]
    },
    {
        "id": 3,
        "title": "Modern Web Design with HTML & CSS",
        "description": "Create stunning, responsive websites from scratch.",
        "instructor": "Tim Berners-Lee",
        "level": "Intermediate",
        "tags": ["HTML", "CSS", "Design"],
        "content": [
            {
                "module": "HTML Fundamentals",
                "video_url": "https://www.youtube.com/embed/kUMe1FH4CGY",
                "notes": [
                    "HTML provides the skeletal structure of a web page.",
                    "Elements like headers, paragraphs, lists, and forms build the content hierarchy.",
                    "Semantic tags (like <article>, <section>) aid accessibility and SEO."
                ],
                "qa": [
                    {"q": "What does HTML stand for?", "a": "HyperText Markup Language."},
                    {"q": "What is the correct structure of an HTML document?", "a": "It starts with <!DOCTYPE html>, followed by <html>, containing <head> and <body> tags."}
                ],
                "programs": [
                    {"name": "Basic HTML Skeleton", "code": "<!DOCTYPE html>\n<html>\n<head>\n    <title>My Page</title>\n</head>\n<body>\n    <h1>Hello World</h1>\n    <p>This is a paragraph.</p>\n</body>\n</html>"},
                    {"name": "HTML Forms", "code": "<form action='/submit'>\n    <label for='name'>Name:</label>\n    <input type='text' id='name' name='name'>\n    <button type='submit'>Submit</button>\n</form>"}
                ]
            },
            {
                "module": "CSS Styling",
                "video_url": "https://www.youtube.com/embed/yfoY53QXEnI",
                "notes": [
                    "Cascading Style Sheets (CSS) dictate how HTML elements are displayed on screen.",
                    "Flexbox provides a one-dimensional layout model for aligning items within a container.",
                    "Colors can be specified using HEX, RGB, RGBA, HSL, or preset names."
                ],
                "qa": [
                    {"q": "How can you integrate CSS into HTML?", "a": "Using inline styles (style attribute), internal styles (<style> tag in head), or external stylesheets (<link> tag)."},
                    {"q": "What is Flexbox?", "a": "A layout model in CSS that allows responsive elements within a container to be automatically arranged depending upon screen size."}
                ],
                "programs": [
                    {"name": "Basic CSS Styling", "code": "body {\n    background-color: #f0f0f0;\n    font-family: Arial, sans-serif;\n}\n\nh1 {\n    color: blue;\n    text-align: center;\n}"},
                    {"name": "CSS Flexbox Layout", "code": ".container {\n    display: flex;\n    justify-content: center;\n    align-items: center;\n    height: 100vh;\n}\n\n.item {\n    background: red;\n    padding: 20px;\n}"}
                ]
            }
        ],
        "exam": [
            {"id": "q1", "text": "What does the `<canvas>` element do in HTML5?", "options": [{"val": "A", "label": "Draws scalable vector graphics."}, {"val": "B", "label": "Provides a scriptable area for rendering 2D shapes and bitmap images."}, {"val": "C", "label": "Renders audio streams."}, {"val": "D", "label": "Creates a 3D interface automatically."}], "answer": "B"},
            {"id": "q2", "text": "Which CSS property is used to change the background color?", "options": [{"val": "A", "label": "bgcolor"}, {"val": "B", "label": "color-background"}, {"val": "C", "label": "background-color"}, {"val": "D", "label": "bg-color"}], "answer": "C"},
            {"id": "q3", "text": "What is the purpose of the `z-index` property in CSS?", "options": [{"val": "A", "label": "Specifies the stack order of an element."}, {"val": "B", "label": "Rotates an element on the Z-axis."}, {"val": "C", "label": "Sets the zoom level."}, {"val": "D", "label": "Defines the font weight."}], "answer": "A"},
            {"id": "q4", "text": "How do you select an element with id='demo' in CSS?", "options": [{"val": "A", "label": ".demo"}, {"val": "B", "label": "demo"}, {"val": "C", "label": "*demo"}, {"val": "D", "label": "#demo"}], "answer": "D"},
            {"id": "q5", "text": "What does the `<meta name='viewport'>` tag do?", "options": [{"val": "A", "label": "Opens the camera app on mobile devices."}, {"val": "B", "label": "Gives the browser instructions on how to control the page's dimensions and scaling."}, {"val": "C", "label": "Creates a VR viewport."}, {"val": "D", "label": "Embeds a video player."}], "answer": "B"},
            {"id": "q6", "text": "What is CSS Specificity?", "options": [{"val": "A", "label": "A weight applied to a given CSS declaration based on matching selector types."}, {"val": "B", "label": "A method to load specific fonts."}, {"val": "C", "label": "The strictness of the browser parser."}, {"val": "D", "label": "Specifying absolute pixel values instead of percentages."}], "answer": "A"},
            {"id": "q7", "text": "In CSS Flexbox, which property aligns items vertically in the center?", "options": [{"val": "A", "label": "text-align: center"}, {"val": "B", "label": "justify-content: center"}, {"val": "C", "label": "vertical-align: middle"}, {"val": "D", "label": "align-items: center"}], "answer": "D"},
            {"id": "q8", "text": "What is the default `position` value of an HTML element?", "options": [{"val": "A", "label": "absolute"}, {"val": "B", "label": "relative"}, {"val": "C", "label": "static"}, {"val": "D", "label": "fixed"}], "answer": "C"},
            {"id": "q9", "text": "Which HTML tag is used to define an internal style sheet?", "options": [{"val": "A", "label": "<style>"}, {"val": "B", "label": "<css>"}, {"val": "C", "label": "<script>"}, {"val": "D", "label": "<link>"}], "answer": "A"},
            {"id": "q10", "text": "What does the `:hover` pseudo-class do?", "options": [{"val": "A", "label": "Makes an element float."}, {"val": "B", "label": "Applies a style when the user points an interacting device to an element."}, {"val": "C", "label": "Hides an element temporarily."}, {"val": "D", "label": "Animates movement."}], "answer": "B"},
            {"id": "q11", "text": "What is the correct HTML element for playing video files?", "options": [{"val": "A", "label": "<movie>"}, {"val": "B", "label": "<media>"}, {"val": "C", "label": "<video>"}, {"val": "D", "label": "<youtube>"}], "answer": "C"},
            {"id": "q12", "text": "In CSS Grid, what does `grid-template-columns: 1fr 2fr;` do?", "options": [{"val": "A", "label": "Creates a 3-column grid."}, {"val": "B", "label": "Creates two columns where the second is twice as wide as the first."}, {"val": "C", "label": "Makes rows proportional to columns."}, {"val": "D", "label": "Calculates font ratios."}], "answer": "B"},
            {"id": "q13", "text": "Which attribute is used in HTML to specify an alternate text for an image?", "options": [{"val": "A", "label": "title"}, {"val": "B", "label": "src"}, {"val": "C", "label": "alt"}, {"val": "D", "label": "caption"}], "answer": "C"},
            {"id": "q14", "text": "What is the CSS Box Model?", "options": [{"val": "A", "label": "A box that wraps around every HTML element, consisting of margins, borders, padding, and content."}, {"val": "B", "label": "A UI component library."}, {"val": "C", "label": "A 3D rendering engine."}, {"val": "D", "label": "A way to compress CSS files."}], "answer": "A"},
            {"id": "q15", "text": "How do you make text bold in CSS?", "options": [{"val": "A", "label": "font: bold;"}, {"val": "B", "label": "font-weight: bold;"}, {"val": "C", "label": "style: bold;"}, {"val": "D", "label": "text-decoration: bold;"}], "answer": "B"},
            {"id": "q16", "text": "What is the difference between `em` and `rem` units in CSS?", "options": [{"val": "A", "label": "`em` is for margins, `rem` is for padding."}, {"val": "B", "label": "`em` is relative to parent's font-size, `rem` is relative to the root element."}, {"val": "C", "label": "`em` requires JavaScript."}, {"val": "D", "label": "They are exactly the same."}], "answer": "B"},
            {"id": "q17", "text": "Which tag is used to create a hyperlink?", "options": [{"val": "A", "label": "<link>"}, {"val": "B", "label": "<a>"}, {"val": "C", "label": "<href>"}, {"val": "D", "label": "<url>"}], "answer": "B"},
            {"id": "q18", "text": "What does `display: none;` do?", "options": [{"val": "A", "label": "Makes the element transparent."}, {"val": "B", "label": "Removes the element from the document layout flow entirely."}, {"val": "C", "label": "Reduces the element's width and height to 0."}, {"val": "D", "label": "Hides text but keeps background."}], "answer": "B"},
            {"id": "q19", "text": "How do you add a comment in HTML?", "options": [{"val": "A", "label": "/* comment */"}, {"val": "B", "label": "// comment"}, {"val": "C", "label": "<!-- comment -->"}, {"val": "D", "label": "<comment>...</comment>"}], "answer": "C"},
            {"id": "q20", "text": "Which HTTP method is typically used to submit a form causing side-effects?", "options": [{"val": "A", "label": "GET"}, {"val": "B", "label": "HEAD"}, {"val": "C", "label": "POST"}, {"val": "D", "label": "FETCH"}], "answer": "C"},
            {"id": "q21", "text": "What is Responsive Web Design?", "options": [{"val": "A", "label": "Using JavaScript for all UI components."}, {"val": "B", "label": "Connecting databases directly to HTML."}, {"val": "C", "label": "Design that maps user emotions."}, {"val": "D", "label": "Design that makes your web page look good on all devices."}], "answer": "D"},
            {"id": "q22", "text": "Which HTML5 semantic tag is best suited to wrap a standalone piece of content?", "options": [{"val": "A", "label": "<div>"}, {"val": "B", "label": "<article>"}, {"val": "C", "label": "<span>"}, {"val": "D", "label": "<aside>"}], "answer": "B"},
            {"id": "q23", "text": "What is a CSS media query used for?", "options": [{"val": "A", "label": "Querying a MySQL server."}, {"val": "B", "label": "Applying CSS rules only if certain conditions, like device width, are met."}, {"val": "C", "label": "Playing MP3 files."}, {"val": "D", "label": "Selecting DOM elements with JS."}], "answer": "B"},
            {"id": "q24", "text": "How do you select all `<p>` elements inside a `<div>` element in CSS?", "options": [{"val": "A", "label": "div.p"}, {"val": "B", "label": "div, p"}, {"val": "C", "label": "div + p"}, {"val": "D", "label": "div p"}], "answer": "D"},
            {"id": "q25", "text": "Which property is used to create space between the element's border and inner content?", "options": [{"val": "A", "label": "margin"}, {"val": "B", "label": "spacing"}, {"val": "C", "label": "padding"}, {"val": "D", "label": "border-spacing"}], "answer": "C"}
        ]
    }
]

@app.route('/')
def index():
    return render_template('index.html', courses=COURSES)

@app.route('/course/<int:course_id>')
def course_detail(course_id):
    course = next((c for c in COURSES if c['id'] == course_id), None)
    if not course:
        return "Course not found", 404
        
    # Check if the user just submitted the enrollment form
    enrolled = bool(request.args.get('fullName'))
    
    return render_template('course.html', course=course, enrolled=enrolled)

@app.route('/enroll/<int:course_id>')
def enroll_course(course_id):
    course = next((c for c in COURSES if c['id'] == course_id), None)
    if not course:
        return "Course not found", 404
    return render_template('enroll.html', course=course)

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/api/recommend', methods=['POST'])
def recommend_courses():
    """
    Python-based recommendation engine (replaced C++ for Vercel deployment compatibility).
    """
    data = request.json
    student_profile = data.get('profile', '').lower()
    
    recommendations = []
    
    if "beginner" in student_profile:
        recommendations.append("Introduction to Computer Science")
    if "algorithms" in student_profile or "c++" in student_profile:
        recommendations.append("Advanced Data Structures in C++")
    if "design" in student_profile or "css" in student_profile:
        recommendations.append("Modern Web Design with HTML & CSS")
        
    if not recommendations:
        recommendations = ["Introduction to Computer Science", "Modern Web Design with HTML & CSS"]
        
    recommendations_str = "Based on your profile, we recommend: " + " | ".join(recommendations)
    return jsonify({"recommendations": recommendations_str})


@app.route('/api/exam', methods=['POST'])
def submit_exam():
    """
    Mock endpoint to handle exam submission.
    Expects a JSON payload like {"course_id": 1, "student_name": "John Doe", "score": 85}.
    """
    data = request.json
    student_name = data.get('student_name')
    course_id = data.get('course_id')
    score = data.get('score', 0)

    if not student_name or not course_id:
        return jsonify({"error": "Missing name or course ID"}), 400

    course = next((c for c in COURSES if c['id'] == int(course_id)), None)
    if not course:
        return jsonify({"error": "Invalid course."}), 404

    # Dummy passing score check
    if int(score) >= 70:
        # In a real app, generate a unique ID and save to DB
        cert_data = {
            "name": student_name,
            "course": course['title'],
            "status": "Passed"
        }
        return jsonify({"success": True, "certificate": cert_data})
    else:
        return jsonify({"success": False, "message": "Score too low to pass. Need at least 70%."})

@app.route('/certificate')
def view_certificate():
    """
    Renders the certificate template.
    Expects query params: ?name=John&course=Python
    """
    name = request.args.get('name')
    course = request.args.get('course')
    
    if not name or not course:
        return "Invalid certificate request", 400
        
    return render_template('certificate.html', name=name, course=course)


if __name__ == '__main__':
    app.run(debug=True, port=5000)
