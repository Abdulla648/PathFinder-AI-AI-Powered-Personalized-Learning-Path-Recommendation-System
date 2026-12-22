"""
Idempotent database seeder for:
- All 14 engineering & CS courses
- Full Java course: 10 topics, 40 sub-concepts, learning materials, and 120 tagged questions (Easy/Medium/Hard)
"""

from sqlalchemy.orm import Session
from app.models import Course, LearningMaterial, Question, SubConcept, Topic

COURSES_DATA = [
    ("Java", "java", "Master core Java programming from variables and loops to OOP, exceptions, and collections.", "Programming Languages", "coffee", True, 1),
    ("Python", "python", "Learn Python syntax, data structures, functions, and scripting for engineering.", "Programming Languages", "terminal", True, 2),
    ("C", "c", "Build strong foundations in procedural programming, pointers, and memory management.", "Programming Languages", "cpu", True, 3),
    ("C++", "cpp", "Object-oriented and systems programming with STL and modern C++.", "Programming Languages", "code", True, 4),
    ("HTML", "html", "Semantic web structure, accessibility, and modern HTML5 elements.", "Web Development", "layout", True, 5),
    ("CSS", "css", "Responsive layouts, Flexbox, Grid, and modern UI styling.", "Web Development", "palette", True, 6),
    ("JavaScript", "javascript", "Interactive web programming, DOM manipulation, and asynchronous JS.", "Web Development", "zap", True, 7),
    ("SQL", "sql", "Relational querying, joins, aggregations, and database optimization.", "Databases", "database", True, 8),
    ("DBMS", "dbms", "Database architecture, normalization, ACID transactions, and indexing.", "Databases", "server", True, 9),
    ("Data Structures and Algorithms", "dsa", "Arrays, trees, graphs, dynamic programming, and algorithmic complexity.", "Core CS", "git-branch", True, 10),
    ("Operating Systems", "os", "Processes, threads, scheduling, deadlocks, and virtual memory.", "Core CS", "hard-drive", True, 11),
    ("Computer Networks", "cn", "OSI/TCP-IP layers, routing, HTTP, DNS, and socket fundamentals.", "Core CS", "globe", True, 12),
    ("Machine Learning", "ml", "Supervised and unsupervised learning, model evaluation, and Scikit-learn.", "AI & Data", "brain", True, 13),
    ("Data Science", "data-science", "Data wrangling, visualization, statistical analysis, and storytelling.", "AI & Data", "bar-chart-2", True, 14),
]


# Each topic: (title, slug, summary, order, minutes, notes, simple_explanation, code_examples, video_url, video_title, sub_concepts_with_questions)
JAVA_TOPICS = [
    {
        "title": "Variables",
        "slug": "variables",
        "summary": "Learn how to declare, initialize, type, and name variables cleanly in Java.",
        "order": 1,
        "minutes": 25,
        "notes": "A variable in Java is a named container in memory that holds a value of a specific data type. Every variable must be declared with a type before use.",
        "simple": "Think of a variable like a labeled storage box: the label is the variable name, the box size/shape is the data type, and what you put inside is the value.",
        "code": 'int age = 20;\ndouble cgpa = 8.75;\nString studentName = "Aarav";\nfinal double PI = 3.14159;',
        "video_url": "https://www.youtube.com/embed/A74TOX803D0?start=530&end=1080",
        "video_title": "Java Variables (08:50 - 18:00, English)",
        "sub_concepts": {
            "Declaration": [
                ("Easy", "Which statement correctly declares an integer variable named count in Java?", "int count;", "integer count;", "var int count;", "declare count as int;", "A", "In Java, variables are declared as <data_type> <variable_name>; e.g., int count;."),
                ("Medium", "What happens if you try to use a local variable in Java before declaring it?", "It defaults to 0", "Compile-time error", "Runtime NullPointerException", "It creates a global variable", "B", "Java is statically typed; using an undeclared variable causes a compile-time error."),
                ("Hard", "Which of the following declares multiple int variables in a single valid Java statement?", "int a, b, c;", "int a; b; c;", "int a, int b, int c;", "int: a, b, c;", "A", "You can declare multiple variables of the same type separated by commas: int a, b, c;."),
            ],
            "Initialization": [
                ("Easy", "Which statement both declares and initializes a variable named score to 95?", "int score = 95;", "int score == 95;", "score = int 95;", "int 95 = score;", "A", "The assignment operator (=) assigns an initial value during declaration."),
                ("Medium", "What happens when you print a local variable inside main() that was declared but never initialized?", "Prints 0", "Prints null", "Compile-time error", "Prints garbage value", "C", "Java requires local variables to be explicitly initialized before being read."),
                ("Hard", "What does the keyword 'final' do when initializing a variable: final int MAX = 100;?", "Makes it accessible globally", "Prevents reassignment after initialization", "Deletes it after method exit", "Converts it to a double", "B", "The final keyword makes a variable a constant so its value cannot be reassigned."),
            ],
            "Data Types": [
                ("Easy", "Which variable declaration uses the correct type to store a decimal number like 9.5?", "int gpa = 9.5;", "double gpa = 9.5;", "boolean gpa = 9.5;", "char gpa = 9.5;", "B", "double (or float) is used for floating-point decimal numbers in Java."),
                ("Medium", "Which data type should be used to store a single character like 'A'?", "String", "char", "byte", "boolean", "B", "char stores a single 16-bit Unicode character enclosed in single quotes."),
                ("Hard", "Why does 'float rate = 4.5;' fail to compile in Java without a suffix?", "float is deprecated", "4.5 is treated as a double by default", "float only stores integers", "rate is a reserved keyword", "B", "Decimal literals default to double; use 4.5f for float literals."),
            ],
            "Naming Rules": [
                ("Easy", "Which of the following is a valid Java variable name?", "2ndValue", "student_age", "class", "my-var", "B", "Variable names can contain letters, digits, underscores, and $, cannot start with a digit, and cannot be keywords."),
                ("Medium", "Which naming convention is standard for Java local variables?", "PascalCase", "camelCase", "SNAKE_CASE", "kebab-case", "B", "Java convention uses camelCase (e.g., totalMarks) for variables and methods."),
                ("Hard", "Which of these identifiers will cause a compile-time error in Java?", "$price", "_total", "99bottles", "value99", "C", "Identifiers cannot start with a numeric digit (0-9)."),
            ],
        },
    },
    {
        "title": "Data Types",
        "slug": "data-types",
        "summary": "Understand primitive types, type casting, reference types, and default values.",
        "order": 2,
        "minutes": 30,
        "notes": "Java has 8 primitive data types (byte, short, int, long, float, double, char, boolean) and reference types (String, arrays, objects).",
        "simple": "Primitives hold the actual value directly in memory, while reference types hold a memory address pointing to an object.",
        "code": 'int num = 42;\ndouble d = num; // Widening casting\nint truncated = (int) 9.8; // Narrowing casting -> 9\nString greeting = "Hello Java";',
        "video_url": "https://www.youtube.com/embed/A74TOX803D0?start=1080&end=1920",
        "video_title": "Java Data Types & Casting (18:00 - 32:00, English)",
        "sub_concepts": {
            "Primitive Types": [
                ("Easy", "How many primitive data types exist in Java?", "6", "8", "10", "12", "B", "Java has 8 primitive types: byte, short, int, long, float, double, char, boolean."),
                ("Medium", "What is the size of an 'int' in Java?", "16 bits", "32 bits", "64 bits", "8 bits", "B", "An int in Java is always a 32-bit signed integer."),
                ("Hard", "Which primitive type has a range of -128 to 127?", "short", "byte", "char", "boolean", "B", "byte is an 8-bit signed integer with range -128 to 127."),
            ],
            "Type Casting": [
                ("Easy", "What is the result of (int) 7.9 in Java?", "8", "7", "7.9", "Compile error", "B", "Narrowing cast from double to int truncates the decimal part."),
                ("Medium", "Which conversion is performed automatically by Java (widening casting)?", "double to int", "int to double", "long to short", "float to byte", "B", "Converting a smaller type (int) to a larger type (double) happens automatically."),
                ("Hard", "What is printed by: int x = 5; double y = x / 2; System.out.println(y);?", "2.5", "2.0", "2", "2.50", "B", "x / 2 performs integer division first (giving 2), which is then widened to 2.0."),
            ],
            "Reference Types": [
                ("Easy", "Which of the following is a reference data type in Java?", "int", "boolean", "String", "double", "C", "String is a class in java.lang, making it a reference type."),
                ("Medium", "What does a reference variable store in memory?", "The raw binary value only", "A memory reference (address) to an object", "Always an integer", "A primitive copy", "B", "Reference variables hold references to objects allocated on the heap."),
                ("Hard", "What happens when two String variables are compared with == instead of .equals()?", "Compares character contents", "Compares object references", "Always returns true", "Throws an exception", "B", "== checks reference equality, whereas .equals() checks content equality."),
            ],
            "Default Values": [
                ("Easy", "What is the default value of an uninitialized boolean instance variable in a class?", "true", "false", "null", "0", "B", "Instance boolean fields default to false in Java."),
                ("Medium", "What is the default value of an uninitialized String instance field?", '""', '"null"', "null", "undefined", "C", "All reference-type instance fields default to null."),
                ("Hard", "Which statement about default values is TRUE in Java?", "Local variables get default values automatically", "Only instance/static fields get default values", "All variables default to 0", "Arrays never get default values", "B", "Class/instance fields and array elements receive default values; local variables do not."),
            ],
        },
    },
    {
        "title": "Operators",
        "slug": "operators",
        "summary": "Perform arithmetic, relational, logical, assignment, and unary operations.",
        "order": 3,
        "minutes": 25,
        "notes": "Operators manipulate variables and values. Understanding operator precedence and short-circuiting prevents subtle bugs.",
        "simple": "Operators are symbols like +, -, >, &&, and ++ that tell Java to perform math, comparisons, or logical checks.",
        "code": 'int a = 10, b = 3;\nint rem = a % b; // 1\nboolean ok = (a > 5) && (b < 5); // true\na += 5; // 15',
        "video_url": "https://www.youtube.com/embed/A74TOX803D0?start=1920&end=2580",
        "video_title": "Java Operators & Expressions (32:00 - 43:00, English)",
        "sub_concepts": {
            "Arithmetic": [
                ("Easy", "What does the % (modulus) operator return in 10 % 3?", "3", "1", "0", "3.33", "B", "The modulus operator returns the remainder of integer division: 10 % 3 = 1."),
                ("Medium", "What is the value of 15 / 4 in Java?", "3.75", "3", "4", "3.0", "B", "Dividing two integers performs integer division and discards the remainder."),
                ("Hard", "What is the result of 2 + 3 * 4 - 1?", "19", "13", "15", "20", "B", "Multiplication has higher precedence than addition/subtraction: 2 + 12 - 1 = 13."),
            ],
            "Relational": [
                ("Easy", "Which operator checks if two primitive values are equal?", "=", "==", "===", "!=", "B", "== tests equality, while = is the assignment operator."),
                ("Medium", "What data type does a relational expression like (5 >= 5) return?", "int", "String", "boolean", "char", "C", "Relational operators always evaluate to a boolean (true or false)."),
                ("Hard", "What is the output of: System.out.println(10 != 10);?", "true", "false", "10", "Compile error", "B", "!= checks inequality; since 10 equals 10, 10 != 10 is false."),
            ],
            "Logical": [
                ("Easy", "Which operator represents logical AND in Java?", "&", "&&", "||", "!", "B", "&& is the conditional logical AND operator."),
                ("Medium", "What is the result of (true || false) && !false?", "false", "true", "null", "Compile error", "B", "(true || false) is true, !false is true, and true && true is true."),
                ("Hard", "What is short-circuit evaluation in (a != 0 && 10 / a > 1)?", "Both sides always run", "Right side is skipped if left side is false", "Left side is skipped", "It throws ArithmeticException always", "B", "With &&, if the left operand is false, Java skips the right operand, preventing division by zero."),
            ],
            "Assignment & Unary": [
                ("Easy", "What does x += 4 mean?", "x = 4", "x = x + 4", "x == 4", "x = x * 4", "B", "+= is a compound assignment operator equivalent to x = x + 4."),
                ("Medium", "What is printed by: int x = 5; System.out.println(x++);?", "6", "5", "4", "Compile error", "B", "Post-increment (x++) returns the current value (5) first, then increments x to 6."),
                ("Hard", "If int a = 3; what is int b = ++a + a++;?", "6", "7", "8", "9", "C", "++a increments a to 4 (returns 4), then a++ returns 4 (then becomes 5): 4 + 4 = 8."),
            ],
        },
    },
    {
        "title": "Conditional Statements",
        "slug": "conditional-statements",
        "summary": "Control program flow using if-else, nested if, switch-case, and ternary operators.",
        "order": 4,
        "minutes": 30,
        "notes": "Conditionals allow your program to make decisions based on boolean expressions or discrete values.",
        "simple": "Conditionals act like forks in a road: depending on whether a condition is true or false, Java takes a different path.",
        "code": 'int marks = 82;\nif (marks >= 80) {\n    System.out.println("Strong");\n} else if (marks >= 50) {\n    System.out.println("Average");\n} else {\n    System.out.println("Weak");\n}',
        "video_url": "https://www.youtube.com/embed/A74TOX803D0?start=2580&end=3300",
        "video_title": "Java Conditional Statements (43:00 - 55:00, English)",
        "sub_concepts": {
            "If-Else": [
                ("Easy", "Which keyword is used when the 'if' condition is false?", "then", "else", "otherwise", "default", "B", "The else block executes when the if condition evaluates to false."),
                ("Medium", "What must the condition inside if(...) evaluate to in Java?", "An integer", "A boolean", "Any non-null object", "A String", "B", "Unlike C/C++, Java requires a strict boolean expression inside if()."),
                ("Hard", "What happens in an if - else if - else chain if the first 'if' is true and an 'else if' is also true?", "Both execute", "Only the first matching block executes", "Only the last executes", "Compile error", "B", "Once a matching branch executes, the rest of the if-else-if chain is skipped."),
            ],
            "Nested If": [
                ("Easy", "What is a nested if statement?", "An if inside a loop", "An if statement inside another if statement", "Two else blocks", "A switch inside main", "B", "Nesting places one conditional inside another for multi-level checks."),
                ("Medium", "In: if (a > 0) if (b > 0) System.out.print('Y'); else System.out.print('N'); which 'if' does 'else' belong to?", "The outer if (a > 0)", "The inner if (b > 0)", "Both ifs", "Compile error", "B", "Java pairs an else with the nearest preceding unmatched if."),
                ("Hard", "When is a nested if preferable to combining with &&?", "Never", "When the outer condition needs an independent else branch", "Only for Strings", "To avoid boolean types", "B", "Nested ifs are useful when you need distinct fallback logic for the outer condition."),
            ],
            "Switch Case": [
                ("Easy", "Which keyword prevents execution from falling through to the next case in a switch?", "stop", "exit", "break", "return0", "C", "break exits the switch block after a matching case runs."),
                ("Medium", "Which block runs in a switch if none of the cases match?", "else", "fallback", "default", "finally", "C", "The default case handles any value not matched by explicit case labels."),
                ("Hard", "Which type is NOT allowed in a classic Java switch statement?", "int", "String", "double", "char", "C", "Java switch supports byte, short, char, int, enum, and String—not floating-point double/float."),
            ],
            "Ternary Operator": [
                ("Easy", "Which symbols form the ternary operator in Java?", "? :", "::", "-> ?", "??", "A", "The ternary operator syntax is: condition ? valueIfTrue : valueIfFalse."),
                ("Medium", "What is the value of: int res = (10 > 20) ? 1 : 2;?", "10", "20", "1", "2", "D", "Since 10 > 20 is false, the expression after ':' (2) is returned."),
                ("Hard", "Can a ternary operator be used without assigning or returning its value as a standalone statement?", "Yes, always", "No, it must produce a value used in an expression", "Only with void methods", "Only inside switch", "B", "The ternary operator is an expression that evaluates to a value."),
            ],
        },
    },
    {
        "title": "Loops",
        "slug": "loops",
        "summary": "Repeat tasks efficiently using for, while, do-while, and break/continue.",
        "order": 5,
        "minutes": 35,
        "notes": "Loops execute a block of code repeatedly while a condition remains true. Choose for-loops when the iteration count is known, and while/do-while when condition-driven.",
        "simple": "A loop is like running laps on a track: you keep running until you hit your target lap count or a stop signal.",
        "code": 'for (int i = 1; i <= 5; i++) {\n    if (i == 3) continue;\n    System.out.println(i);\n}',
        "video_url": "https://www.youtube.com/embed/A74TOX803D0?start=3300&end=4200",
        "video_title": "Java Loops: For, While, Do-While (55:00 - 1:10:00, English)",
        "sub_concepts": {
            "For Loop": [
                ("Easy", "How many times does: for (int i = 0; i < 5; i++) execute?", "4", "5", "6", "Infinite", "B", "i takes values 0, 1, 2, 3, 4 — a total of 5 iterations."),
                ("Medium", "What are the three parts inside a standard for-loop header?", "start; check; update", "type; name; value", "try; catch; finally", "if; else; break", "A", "for(initialization; condition; update) controls loop setup, continuation, and step."),
                ("Hard", "What happens if you write for(;;) in Java?", "Compile error", "Executes 0 times", "Creates an infinite loop", "Executes once", "C", "Omitting the condition in for(;;) defaults it to true, creating an infinite loop."),
            ],
            "While Loop": [
                ("Easy", "When is the condition checked in a while loop?", "After each iteration", "Before each iteration", "Only at the end", "Never", "B", "A while loop is an entry-controlled loop; it checks the condition before entering."),
                ("Medium", "How many times does while(false) execute?", "1", "0", "Infinite", "Compile error (unless unreachable body)", "B", "If the condition is initially false, the while loop body executes zero times."),
                ("Hard", "What causes an infinite while loop most commonly?", "Using int instead of double", "Forgetting to update the loop control variable", "Using break inside", "Declaring a variable outside", "B", "If the loop variable never changes toward making the condition false, it runs forever."),
            ],
            "Do-While Loop": [
                ("Easy", "What is the minimum number of times a do-while loop body executes?", "0", "1", "2", "Depends on condition", "B", "do-while checks the condition after the body, guaranteeing at least 1 execution."),
                ("Medium", "Which punctuation is required at the end of a do-while loop: do { ... } while (cond)_?", "Colon :", "Semicolon ;", "Comma ,", "None", "B", "A do-while statement must end with a semicolon after while(condition);."),
                ("Hard", "When is do-while preferred over a while loop?", "When iterating arrays by index", "When a menu or input prompt must run at least once", "When iteration count is fixed", "Never in Java", "B", "Menu-driven or input-validation prompts naturally fit do-while."),
            ],
            "Break & Continue": [
                ("Easy", "What does the 'break' statement do inside a loop?", "Skips current iteration", "Exits the loop immediately", "Restarts from i = 0", "Pauses for 1 second", "B", "break terminates the innermost enclosing loop immediately."),
                ("Medium", "What does 'continue' do inside a for loop?", "Exits the loop", "Skips the rest of the current iteration and jumps to the update step", "Exits the program", "Throws an exception", "B", "continue skips remaining statements in the current iteration and proceeds to the next."),
                ("Hard", "In nested loops, what does a plain 'break;' exit?", "All loops", "Only the innermost loop", "Only the outer loop", "The entire method", "B", "An unlabeled break exits only the innermost loop containing it."),
            ],
        },
    },
    {
        "title": "Arrays",
        "slug": "arrays",
        "summary": "Store and process fixed-size collections of elements in 1D and 2D arrays.",
        "order": 6,
        "minutes": 35,
        "notes": "An array stores multiple values of the same type in contiguous memory, indexed starting at 0.",
        "simple": "An array is like a row of numbered lockers (starting at locker 0), all holding the same kind of item.",
        "code": 'int[] marks = {85, 90, 78, 92};\nfor (int m : marks) {\n    System.out.println(m);\n}',
        "video_url": "https://www.youtube.com/embed/xk4_1vDrzzo?start=4800&end=5700",
        "video_title": "Java 1D & 2D Arrays (1:20:00 - 1:35:00, English)",
        "sub_concepts": {
            "1D Arrays": [
                ("Easy", "What is the index of the first element in a Java array?", "1", "0", "-1", "null", "B", "Java arrays are zero-indexed, so the first element is at index 0."),
                ("Medium", "How do you get the number of elements in an array named arr?", "arr.size()", "arr.length", "arr.length()", "len(arr)", "B", "Arrays have a public final field named length (no parentheses)."),
                ("Hard", "What exception is thrown when accessing arr[arr.length]?", "NullPointerException", "ArrayIndexOutOfBoundsException", "IndexError", "IllegalArgumentException", "B", "Valid indices are 0 to arr.length - 1; accessing arr.length throws ArrayIndexOutOfBoundsException."),
            ],
            "2D Arrays": [
                ("Easy", "How do you declare a 2D integer array with 3 rows and 4 columns?", "int[][] grid = new int[3][4];", "int grid = new int[3,4];", "int[3][4] grid;", "array<int> grid[3][4];", "A", "2D arrays in Java are declared as int[][] name = new int[rows][cols];."),
                ("Medium", "In int[][] m = new int[3][5]; what is m.length?", "5", "15", "3", "8", "C", "m.length returns the number of rows (3), while m[0].length is the number of columns (5)."),
                ("Hard", "What is a jagged array in Java?", "An array with negative indices", "A 2D array where rows have different lengths", "An unsorted array", "An array of Strings", "B", "Java 2D arrays are arrays of arrays, so each row can have a different length."),
            ],
            "Array Traversal": [
                ("Easy", "Which loop syntax cleanly iterates through every element of int[] nums without an index?", "for (int n : nums)", "foreach (int n in nums)", "for (n of nums)", "while (int n : nums)", "A", "Java's enhanced for-each loop uses for(Type item : array)."),
                ("Medium", "When should you use a standard indexed for-loop instead of an enhanced for-each loop?", "When you only print values", "When you need the index or want to modify array elements", "Never", "Only for 2D arrays", "B", "Enhanced for-each gives a read-only copy of each element; indexed loops allow modifying arr[i]."),
                ("Hard", "What is the time complexity of traversing an array of size N once?", "O(1)", "O(log N)", "O(N)", "O(N^2)", "C", "Visiting each of N elements once takes linear time O(N)."),
            ],
            "Common Array Operations": [
                ("Easy", "To find the maximum value in an int array, what should max initially be set to?", "0 always", "arr[0]", "-1 always", "arr.length", "B", "Initializing max = arr[0] works correctly even when all numbers are negative."),
                ("Medium", "Which utility class provides Arrays.sort(arr)?", "java.lang.Arrays", "java.util.Arrays", "java.io.Arrays", "java.math.Arrays", "B", "java.util.Arrays contains static helpers like sort(), binarySearch(), and equals()."),
                ("Hard", "What happens if you write int[] b = a; and then modify b[0] = 99?", "Only b changes", "Both a[0] and b[0] become 99", "Compile error", "Runtime exception", "B", "b = a copies the array reference, so both variables point to the same array in memory."),
            ],
        },
    },
    {
        "title": "Methods",
        "slug": "methods",
        "summary": "Write reusable modular functions with parameters, return values, and overloading.",
        "order": 7,
        "minutes": 30,
        "notes": "Methods group reusable logic into named blocks. Method overloading lets multiple methods share a name with different parameter lists.",
        "simple": "A method is like a mini-machine: you feed it inputs (parameters), it does work, and optionally hands back an output (return value).",
        "code": 'static int add(int a, int b) {\n    return a + b;\n}\nstatic double add(double a, double b) {\n    return a + b;\n}',
        "video_url": "https://www.youtube.com/embed/xk4_1vDrzzo?start=6600&end=7500",
        "video_title": "Java Methods & Overloading (1:50:00 - 2:05:00, English)",
        "sub_concepts": {
            "Method Declaration": [
                ("Easy", "Which keyword indicates a method does not return any value?", "null", "empty", "void", "none", "C", "void specifies that a method performs an action without returning a value."),
                ("Medium", "Why is main() declared static in Java?", "To make it faster", "So the JVM can invoke it without creating an object", "To prevent overloading", "To return an int", "B", "static methods belong to the class, allowing the JVM to call main() directly."),
                ("Hard", "Which two components form a method's signature in Java?", "Return type and method name", "Method name and parameter list", "Access modifier and return type", "Body and parameters", "B", "In Java, method signature consists strictly of the method name and parameter types."),
            ],
            "Parameters & Arguments": [
                ("Easy", "In void greet(String name), what is 'name'?", "An argument", "A parameter", "A return type", "A class", "B", "Variables in the method definition are parameters; values passed at the call site are arguments."),
                ("Medium", "How does Java pass primitive arguments to methods?", "Pass by reference", "Pass by value", "Pass by pointer", "Pass by name", "B", "Java is strictly pass-by-value; primitives copy their value into the parameter."),
                ("Hard", "If a method modifies a primitive parameter x = x + 10 inside its body, what happens to the caller's variable?", "It increases by 10", "It remains unchanged", "Compile error", "It becomes 0", "B", "Because primitives are passed by value, reassigning the parameter does not affect the caller's variable."),
            ],
            "Return Types": [
                ("Easy", "Which statement sends a value back from a method to the caller?", "send", "output", "return", "break", "C", "The return statement exits the method and optionally passes back a value."),
                ("Medium", "What happens if a method declares return type 'int' but has a path without a return statement?", "Returns 0", "Compile-time error", "Returns null", "Runtime exception", "B", "Java requires every execution path in a non-void method to return a compatible value."),
                ("Hard", "Can a void method contain a 'return;' statement without a value?", "No", "Yes, to exit the method early", "Only in constructors", "Only if static", "B", "A bare return; exits a void method early."),
            ],
            "Method Overloading": [
                ("Easy", "What is method overloading?", "Writing a method in a subclass", "Defining multiple methods with the same name but different parameters", "Calling a method inside itself", "Deleting a method", "B", "Overloading allows same-named methods with different parameter counts or types."),
                ("Medium", "Can two methods be overloaded if they differ ONLY in return type?", "Yes", "No, compile-time error", "Only if static", "Only for primitives", "B", "Overloading requires different parameter lists; return type alone is insufficient."),
                ("Hard", "Which call resolves which overloaded method to execute?", "At runtime (dynamic dispatch)", "At compile time (static binding)", "Randomly", "By return type", "B", "Overload resolution is decided at compile time based on argument types."),
            ],
        },
    },
    {
        "title": "Object-Oriented Programming",
        "slug": "oop",
        "summary": "Master classes, objects, constructors, inheritance, polymorphism, and encapsulation.",
        "order": 8,
        "minutes": 45,
        "notes": "OOP models software around real-world entities (objects) combining state (fields) and behavior (methods).",
        "simple": "A Class is the blueprint of a house; an Object is an actual house built from that blueprint.",
        "code": 'class Student {\n    private String name;\n    Student(String name) { this.name = name; }\n    public String getName() { return name; }\n}',
        "video_url": "https://www.youtube.com/embed/xk4_1vDrzzo?start=8400&end=10800",
        "video_title": "Java Object-Oriented Programming (2:20:00 - 3:00:00, English)",
        "sub_concepts": {
            "Classes & Objects": [
                ("Easy", "Which keyword creates a new object instance of a class?", "create", "new", "make", "object", "B", "The new keyword allocates memory for an object and invokes its constructor."),
                ("Medium", "What is the relationship between a class and an object?", "They are identical", "A class is a blueprint; an object is an instance", "An object is a blueprint", "Classes cannot have methods", "B", "A class defines the structure and behavior; objects are concrete instances."),
                ("Hard", "What does the 'this' keyword refer to inside an instance method?", "The parent class", "The current object instance", "A static variable", "The main method", "B", "this refers to the current object on which the method or constructor was invoked."),
            ],
            "Constructors": [
                ("Easy", "What name must a constructor have?", "init", "The exact same name as the class", "construct", "main", "B", "Constructors must match the class name and have no return type (not even void)."),
                ("Medium", "What happens if you define a parameterized constructor and do NOT define a no-arg constructor?", "Java still generates a no-arg constructor", "Java does NOT generate the default no-arg constructor", "Compile error always", "The class becomes abstract", "B", "Java provides a default constructor only when no constructors are explicitly written."),
                ("Hard", "Which keyword is used inside a constructor to call another constructor in the same class?", "super()", "this()", "self()", "new()", "B", "this(...) invokes an overloaded constructor in the same class as the first statement."),
            ],
            "Inheritance": [
                ("Easy", "Which keyword is used for class inheritance in Java?", "implements", "extends", "inherits", "super", "B", "A subclass uses extends to inherit from a superclass."),
                ("Medium", "Does Java support multiple inheritance of classes (extending two classes at once)?", "Yes", "No", "Only for abstract classes", "Only in Java 17+", "B", "Java supports single class inheritance (to avoid the diamond problem) and multiple interface implementation."),
                ("Hard", "Which keyword invokes a superclass constructor or overridden method?", "this", "super", "parent", "base", "B", "super accesses members and constructors of the immediate parent class."),
            ],
            "Polymorphism & Encapsulation": [
                ("Easy", "Which access modifier hides fields from outside the class for encapsulation?", "public", "private", "static", "final", "B", "private fields combined with public getters/setters implement encapsulation."),
                ("Medium", "What is method overriding?", "Same method name, different parameters in same class", "Redefining a superclass method in a subclass with the same signature", "Making a method private", "Deleting a parent method", "B", "Overriding provides a subclass-specific implementation of an inherited method."),
                ("Hard", "In: Animal a = new Dog(); a.speak(); which version of speak() runs if Dog overrides it?", "Animal's speak()", "Dog's speak() (runtime polymorphism)", "Both", "Compile error", "B", "Dynamic method dispatch invokes the overridden method of the actual object type (Dog) at runtime."),
            ],
        },
    },
    {
        "title": "Exception Handling",
        "slug": "exception-handling",
        "summary": "Handle runtime errors gracefully with try-catch, finally, throw, throws, and custom exceptions.",
        "order": 9,
        "minutes": 30,
        "notes": "Exceptions are runtime events that disrupt normal program flow. Proper handling keeps applications resilient.",
        "simple": "try-catch is like a safety net under a trapeze artist: if something goes wrong in 'try', 'catch' catches it safely.",
        "code": 'try {\n    int x = 10 / 0;\n} catch (ArithmeticException e) {\n    System.out.println("Cannot divide by zero");\n} finally {\n    System.out.println("Cleanup done");\n}',
        "video_url": "https://www.youtube.com/embed/xk4_1vDrzzo?start=15600&end=16500",
        "video_title": "Java Exception Handling (4:20:00 - 4:35:00, English)",
        "sub_concepts": {
            "Try-Catch": [
                ("Easy", "Which block contains code that might throw an exception?", "catch", "try", "finally", "throw", "B", "Risky code is placed inside the try block."),
                ("Medium", "What happens when an exception is thrown inside try and caught by catch?", "Program crashes immediately", "Control jumps to the matching catch block", "The try block restarts", "finally is skipped", "B", "Execution transfers to the matching catch block, preventing an unhandled crash."),
                ("Hard", "Which exception is thrown by int x = 5 / 0;?", "NullPointerException", "ArithmeticException", "NumberFormatException", "IOException", "B", "Integer division by zero throws ArithmeticException."),
            ],
            "Multiple Catch & Finally": [
                ("Easy", "When does the 'finally' block execute?", "Only when an exception occurs", "Only when no exception occurs", "Always (whether an exception occurs or not)", "Never", "C", "finally always runs for cleanup like closing files or connections."),
                ("Medium", "In multiple catch blocks, in what order must exceptions be caught?", "Parent exception first, child second", "More specific (child) exceptions first, general (parent) last", "Alphabetical order", "Any order", "B", "Catching Exception before ArithmeticException causes a compile error (unreachable catch block)."),
                ("Hard", "Can a try block be followed directly by a finally block without any catch block?", "No", "Yes, try-finally is valid", "Only in Java 8", "Only for checked exceptions", "B", "try-finally is valid when you want guaranteed cleanup while letting exceptions propagate."),
            ],
            "Throw & Throws": [
                ("Easy", "Which keyword explicitly throws an exception object inside a method?", "throws", "throw", "catch", "raise", "B", "throw is used inside a method body to throw an exception instance."),
                ("Medium", "Where is the 'throws' keyword placed?", "Inside catch", "In the method signature", "Inside finally", "Before package", "B", "throws declares in the method signature which checked exceptions the method may propagate."),
                ("Hard", "What is the difference between checked and unchecked exceptions in Java?", "Checked are caught at compile time; unchecked extend RuntimeException", "Unchecked cannot be caught", "Checked never occur", "There is no difference", "A", "Checked exceptions (e.g., IOException) must be handled or declared with throws; RuntimeExceptions are unchecked."),
            ],
            "Custom Exceptions": [
                ("Easy", "Which class do you extend to create a custom checked exception?", "Error", "Exception", "ThrowableOnly", "System", "B", "Extending Exception creates a custom checked exception."),
                ("Medium", "How do you pass a custom error message to Exception's constructor?", "this(msg);", "super(msg);", "message = msg;", "throw(msg);", "B", "Calling super(msg) passes the message to the parent Exception class."),
                ("Hard", "When should you extend RuntimeException instead of Exception for a custom exception?", "For recoverable I/O errors", "For programming/validation bugs that callers aren't forced to catch", "Never", "Only in main()", "B", "Custom unchecked exceptions extend RuntimeException when callers shouldn't be forced to declare throws."),
            ],
        },
    },
    {
        "title": "Collections",
        "slug": "collections",
        "summary": "Work with dynamic data structures: ArrayList, HashSet, HashMap, and iterators.",
        "order": 10,
        "minutes": 35,
        "notes": "The Java Collections Framework provides resizable lists, unique sets, and key-value maps in java.util.",
        "simple": "Unlike fixed-size arrays, Collections grow and shrink automatically: ArrayList keeps order, HashSet removes duplicates, HashMap maps keys to values.",
        "code": 'ArrayList<String> list = new ArrayList<>();\nlist.add("Java");\nHashMap<String, Integer> scores = new HashMap<>();\nscores.put("Variables", 90);',
        "video_url": "https://www.youtube.com/embed/xk4_1vDrzzo?start=18900&end=20100",
        "video_title": "Java Collections: List, Set, Map (5:15:00 - 5:35:00, English)",
        "sub_concepts": {
            "ArrayList": [
                ("Easy", "Which method adds an element to an ArrayList?", "push()", "add()", "insert()", "append()", "B", "ArrayList uses add() to append elements."),
                ("Medium", "Why can't you declare ArrayList<int> in Java?", "ArrayList only stores Strings", "Generics require wrapper classes like Integer, not primitives", "int is too large", "ArrayList is deprecated", "B", "Java generics work with reference types, so use ArrayList<Integer>."),
                ("Hard", "What is the average time complexity of ArrayList.get(index)?", "O(N)", "O(log N)", "O(1)", "O(N^2)", "C", "ArrayList is backed by an array, so random access by index is O(1)."),
            ],
            "HashSet": [
                ("Easy", "What is the key property of a HashSet?", "Keeps elements sorted", "Does not allow duplicate elements", "Allows duplicate keys", "Has fixed size", "B", "Set implementations like HashSet store only unique elements."),
                ("Medium", "Does HashSet guarantee insertion order when iterating?", "Yes, always", "No, order is not guaranteed", "Reverse order", "Sorted alphabetically", "B", "HashSet uses hashing and does not preserve insertion order (use LinkedHashSet for that)."),
                ("Hard", "What does set.add(x) return if x is already present in the HashSet?", "Throws an exception", "false", "true", "null", "B", "add() returns false if the element already exists in the set."),
            ],
            "HashMap": [
                ("Easy", "How does a HashMap store data?", "As a sorted list", "As key-value pairs", "As a stack", "As a single String", "B", "HashMap maps unique keys to values."),
                ("Medium", "What happens when you call map.put(key, newValue) for an existing key?", "Throws DuplicateKeyException", "Overwrites the old value with newValue", "Ignores the call", "Creates two entries", "B", "Keys in a Map are unique; put() updates the value for an existing key."),
                ("Hard", "Which method safely retrieves a value or returns a fallback if the key is absent?", "map.fetch()", "map.getOrDefault(key, defaultVal)", "map.find()", "map.safeGet()", "B", "getOrDefault() avoids null checks when a key is not in the map."),
            ],
            "Iterating Collections": [
                ("Easy", "Which method returns the number of elements in a Collection (List, Set, Map)?", "length", "size()", "count()", "len()", "B", "All Java Collections use the size() method."),
                ("Medium", "How do you iterate over both keys and values of a HashMap?", "map.entrySet()", "map.all()", "map.pairs()", "map.rows()", "A", "for (Map.Entry<K, V> e : map.entrySet()) gives access to both getKey() and getValue()."),
                ("Hard", "What exception occurs if you remove elements from an ArrayList inside a for-each loop directly?", "NullPointerException", "ConcurrentModificationException", "IndexOutOfBoundsException", "IllegalStateException", "B", "Modifying a collection structurally during for-each iteration throws ConcurrentModificationException; use Iterator.remove()."),
            ],
        },
    },
]


def _seed_course_topics(
    db: Session,
    course_id: int,
    topics_list: list,
    default_video_url: str | None = None,
    default_video_title: str | None = None,
) -> None:
    """Seed topics, learning materials, sub-concepts, and tagged questions for a course."""
    for t_data in topics_list:
        topic = Topic(
            course_id=course_id,
            title=t_data["title"],
            slug=t_data["slug"],
            summary=t_data["summary"],
            topic_order=t_data["order"],
            estimated_minutes=t_data["minutes"],
        )
        db.add(topic)
        db.flush()

        video_url = t_data.get("video_url") or default_video_url
        video_title = t_data.get("video_title") or default_video_title

        db.add(
            LearningMaterial(
                topic_id=topic.id,
                learning_notes=t_data["notes"],
                simple_explanation=t_data["simple"],
                code_examples=t_data["code"],
                video_url=video_url,
                video_title=video_title,
            )
        )

        for sc_name, q_list in t_data["sub_concepts"].items():
            sc = SubConcept(
                topic_id=topic.id,
                name=sc_name,
                description=f"{t_data['title']} — {sc_name}",
            )
            db.add(sc)
            db.flush()

            for diff, q_text, opt_a, opt_b, opt_c, opt_d, correct, expl in q_list:
                db.add(
                    Question(
                        course_id=course_id,
                        topic_id=topic.id,
                        sub_concept_id=sc.id,
                        difficulty=diff,
                        question_text=q_text,
                        option_a=opt_a,
                        option_b=opt_b,
                        option_c=opt_c,
                        option_d=opt_d,
                        correct_answer=correct,
                        explanation=expl,
                    )
                )


def _sync_or_seed_course_topics(
    db: Session,
    course_id: int,
    topics_list: list,
    default_video_url: str | None = None,
    default_video_title: str | None = None,
) -> None:
    """Seed missing topics for a course and update video timestamps on existing ones."""
    existing_by_slug = {
        t.slug: t for t in db.query(Topic).filter(Topic.course_id == course_id).all()
    }
    missing = [t for t in topics_list if t["slug"] not in existing_by_slug]
    if missing:
        _seed_course_topics(db, course_id, missing, default_video_url, default_video_title)

    # Ensure existing topics also have the exact timestamped English video URL/title
    for t_data in topics_list:
        existing_topic = existing_by_slug.get(t_data["slug"])
        if existing_topic:
            existing_topic.topic_order = t_data["order"]
            mat = db.query(LearningMaterial).filter(LearningMaterial.topic_id == existing_topic.id).first()
            if mat and t_data.get("video_url"):
                mat.video_url = t_data["video_url"]
                mat.video_title = t_data.get("video_title") or default_video_title


def seed_database(db: Session) -> None:
    """Seeds all 14 active courses, English timestamped videos, topics, and tagged questions."""
    from app.extra_courses_seed import EXTRA_COURSES_PART_1
    from app.extra_courses_seed_2 import EXTRA_COURSES_PART_2

    extra_curriculum = {**EXTRA_COURSES_PART_1, **EXTRA_COURSES_PART_2}

    existing_courses = db.query(Course).count()
    if existing_courses == 0:
        for title, slug, desc, cat, icon, is_active, order in COURSES_DATA:
            db.add(
                Course(
                    title=title,
                    slug=slug,
                    description=desc,
                    category=cat,
                    icon=icon,
                    is_active=is_active,
                    display_order=order,
                )
            )
        db.commit()
    else:
        db.query(Course).filter(Course.is_active == False).update({"is_active": True})  # noqa: E712
        db.commit()

    java_course = db.query(Course).filter(Course.slug == "java").first()
    if java_course:
        _sync_or_seed_course_topics(
            db,
            java_course.id,
            JAVA_TOPICS,
            default_video_url="https://www.youtube.com/embed/A74TOX803D0",
            default_video_title="Java Programming for Beginners (English)",
        )
        db.commit()

    for slug, curriculum in extra_curriculum.items():
        course = db.query(Course).filter(Course.slug == slug).first()
        if not course:
            continue
        _sync_or_seed_course_topics(
            db,
            course.id,
            curriculum["topics"],
            default_video_url=curriculum["video_url"],
            default_video_title=curriculum["video_title"],
        )
        db.commit()
