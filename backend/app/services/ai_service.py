import random
import re
import json
from app.config import settings

try:
    import google.generativeai as genai
except ImportError:
    genai = None


class AIService:
    """AI Service with dynamic Gemini generation + minimal fallback"""

    ROLE_ALLOWED_LANGUAGES = {
        "Frontend Developer": ["JavaScript", "TypeScript"],
        "Backend Developer": ["Python", "Java", "JavaScript", "Go", "C#"],
        "Full Stack Developer": ["JavaScript", "TypeScript", "Python", "Java"],
        "Data Analyst": ["SQL", "Python"],
        "Data Scientist": ["Python", "R", "SQL"],
        "Java Developer": ["Java", "Pseudocode"],
        "Python Developer": ["Python", "SQL"],
        "JavaScript Developer": ["JavaScript", "TypeScript"]
    }
    SUBJECT_ALLOWED_LANGUAGES = {
        "C Programming Lab": ["C"],
        "Python Programming Lab": ["Python"],
        "Data Structures Lab": ["C", "Python"],
        "Object Oriented Programming Lab": ["Java", "C++"],
        "DBMS Lab": ["SQL"],
        "ADA Lab": ["C", "Python"],
        "Web Technology Lab": ["JavaScript", "HTML", "CSS"],
        "AI/ML Lab": ["Python"],
        "Software Engineering Lab": ["Python", "Java"],
        "Machine Learning Lab": ["Python"],
        "DevOps Lab": ["Python", "Bash"],
        "Cloud Computing Lab": ["Python"],
        "Generative AI Lab": ["Python"],
        "Major Project Viva": ["Python", "JavaScript", "Java"],
        "Digital Logic Design Lab": ["Pseudocode"],
        "Analog and Digital Electronics Lab": ["Pseudocode"],
        "Microprocessor and Microcontroller Lab": ["Assembly", "C"],
        "Computer Networks Lab": ["Python", "C"],
        "Communication Lab": ["Python", "Pseudocode"],
        "VLSI Design Lab": ["Pseudocode"],
        "IoT Lab": ["Python", "C"],
        "Basic Electrical Engineering Lab": ["Pseudocode"],
    }

    MINIMAL_FALLBACK_QUESTIONS = {
        "Python Developer": {
            "easy": [
                "What is the difference between a list and a tuple in Python?",
                "What are Python's built-in data types?",
                "What is the difference between == and is in Python?",
                "What is a Python dictionary and when would you use one?",
                "What is the purpose of the __init__ method in a class?",
                "Coding Question: Write a Python function to check whether a number is even or odd.",
                "Coding Question: Write a Python function to find the largest number in a list.",
                "Coding Question: Write a Python function to count the vowels in a string.",
                "Coding Question: Write a Python function to check if a string is a palindrome.",
                "Coding Question: Write a Python function to sum all elements in a list."
            ],
            "medium": [
                "Explain how decorators work in Python.",
                "What is the difference between deep copy and shallow copy?",
                "What are Python generators and why are they useful?",
                "Explain list comprehensions and give an example use case.",
                "What is the difference between args and kwargs?",
                "Coding Question: Write a Python function to reverse a string.",
                "Coding Question: Write a Python function to remove duplicates from a list while preserving order.",
                "Coding Question: Write a Python function to count word frequency in a sentence.",
                "Coding Question: Write a Python function to merge two sorted lists.",
                "Coding Question: Write a Python function to find the second largest number in a list."
            ],
            "hard": [
                "What is the GIL in Python and how does it affect multithreading?",
                "Explain how Python's garbage collection works.",
                "What are metaclasses in Python?",
                "How does Python handle memory management for large objects?",
                "Explain the difference between multiprocessing and multithreading in Python.",
                "Coding Question: Write a Python function to return the first non-repeating character in a string.",
                "Coding Question: Write a Python function to detect a cycle in a linked list.",
                "Coding Question: Write a Python function to find all pairs in a list that sum to a target value.",
                "Coding Question: Write a Python function to implement a basic LRU cache.",
                "Coding Question: Write a Python function to flatten a deeply nested list."
            ]
        },
        "JavaScript Developer": {
            "easy": [
                "What is the difference between let, const, and var?",
                "What are JavaScript data types?",
                "What is the difference between == and === in JavaScript?",
                "What is an array in JavaScript and how do you loop through it?",
                "What is the purpose of the DOM?",
                "Coding Question: Write a JavaScript function to find the maximum of two numbers.",
                "Coding Question: Write a JavaScript function to check if a number is even or odd.",
                "Coding Question: Write a JavaScript function to reverse an array.",
                "Coding Question: Write a JavaScript function to count vowels in a string.",
                "Coding Question: Write a JavaScript function to sum all numbers in an array."
            ],
            "medium": [
                "Explain how Promises and async/await work in JavaScript.",
                "What is closures in JavaScript and why are they useful?",
                "What is the difference between call, apply, and bind?",
                "Explain event bubbling and event capturing.",
                "What is the difference between synchronous and asynchronous code?",
                "Coding Question: Write a JavaScript function to check if a string is a palindrome.",
                "Coding Question: Write a JavaScript function to remove duplicates from an array.",
                "Coding Question: Write a JavaScript function to debounce another function.",
                "Coding Question: Write a JavaScript function to find the frequency of characters in a string.",
                "Coding Question: Write a JavaScript function to merge two objects."
            ],
            "hard": [
                "How does the JavaScript event loop work?",
                "Explain prototypal inheritance in JavaScript.",
                "What are the differences between microtasks and macrotasks?",
                "How would you prevent memory leaks in a JavaScript application?",
                "Explain how the 'this' keyword behaves in different contexts.",
                "Coding Question: Write a JavaScript function to flatten a nested array.",
                "Coding Question: Write a JavaScript function to implement a simple deep clone.",
                "Coding Question: Write a JavaScript function to detect the longest substring without repeating characters.",
                "Coding Question: Write a JavaScript function to implement a throttle function.",
                "Coding Question: Write a JavaScript function to group array items by a given key."
            ]
        },
        "Java Developer": {
            "easy": [
                "What is the difference between JDK, JRE, and JVM?",
                "What are the main principles of OOP?",
                "What is the difference between an array and an ArrayList in Java?",
                "What is the purpose of a constructor in Java?",
                "What is the difference between public, private, and protected access modifiers?",
                "Coding Question: Write a Java method to check whether a number is prime.",
                "Coding Question: Write a Java method to find the maximum of two numbers.",
                "Coding Question: Write a Java method to count vowels in a string.",
                "Coding Question: Write a Java method to reverse a string.",
                "Coding Question: Write a Java method to sum all elements in an array."
            ],
            "medium": [
                "What is the difference between abstract class and interface?",
                "Explain method overloading vs method overriding.",
                "What is exception handling and how does try-catch-finally work?",
                "What is the difference between HashMap and TreeMap?",
                "What is the purpose of the 'static' keyword in Java?",
                "Coding Question: Write a Java method to reverse a string without using built-in functions.",
                "Coding Question: Write a Java method to check if a string is a palindrome.",
                "Coding Question: Write a Java method to remove duplicates from an array.",
                "Coding Question: Write a Java method to find the second largest number in an array.",
                "Coding Question: Write a Java method to count the frequency of each character in a string."
            ],
            "hard": [
                "How does the JVM manage memory internally?",
                "Explain the Java memory model and how garbage collection works.",
                "What are Java's concurrency utilities and how do they help with multithreading?",
                "What is the difference between synchronized methods and locks?",
                "How would you design a thread-safe singleton in Java?",
                "Coding Question: Write a Java method to check whether a string is a palindrome using recursion.",
                "Coding Question: Write a Java method to detect a cycle in a linked list.",
                "Coding Question: Write a Java method to find all pairs in an array that sum to a target value.",
                "Coding Question: Write a Java method to implement a basic LRU cache.",
                "Coding Question: Write a Java method to flatten a nested list structure."
            ]
        },
        "Frontend Developer": {
            "easy": [
                "What is the difference between CSS Grid and Flexbox?",
                "What is the box model in CSS?",
                "What is the difference between inline, block, and inline-block elements?",
                "What is semantic HTML and why is it important?",
                "What is responsive design?",
                "Coding Question: Write a JavaScript function to count vowels in a string.",
                "Coding Question: Write a JavaScript function to toggle a class on an element.",
                "Coding Question: Write a JavaScript function to validate an email format.",
                "Coding Question: Write a JavaScript function to reverse a string.",
                "Coding Question: Write a JavaScript function to find duplicate values in an array."
            ],
            "medium": [
                "What is the Virtual DOM and how does React use it?",
                "What is the difference between props and state in React?",
                "Explain how React's useEffect hook works.",
                "What is CSS specificity and how is it calculated?",
                "What is the difference between server-side rendering and client-side rendering?",
                "Coding Question: Write a JavaScript function to debounce another function.",
                "Coding Question: Write a JavaScript function to implement a simple modal toggle.",
                "Coding Question: Write a JavaScript function to filter an array of objects by a property.",
                "Coding Question: Write a JavaScript function to deep merge two objects.",
                "Coding Question: Write a JavaScript function to implement infinite scroll pagination logic."
            ],
            "hard": [
                "How would you optimize a large React application's rendering performance?",
                "Explain how React's reconciliation algorithm works.",
                "How would you implement code-splitting in a large frontend application?",
                "What are Web Vitals and how would you optimize for them?",
                "How would you architect state management in a large-scale application?",
                "Coding Question: Write a React-friendly function to flatten deeply nested menu items.",
                "Coding Question: Write a JavaScript function to implement a custom memoization utility.",
                "Coding Question: Write a JavaScript function to implement a virtualized list rendering helper.",
                "Coding Question: Write a JavaScript function to detect and prevent an infinite render loop scenario.",
                "Coding Question: Write a JavaScript function to implement a simple pub-sub event system."
            ]
        },
        "Backend Developer": {
            "easy": [
                "What is the difference between GET and POST requests?",
                "What is an API and how does it work?",
                "What is the purpose of a database index?",
                "What is the difference between SQL and NoSQL databases?",
                "What is middleware in a web framework?",
                "Coding Question: Write a Python function to count how many times each word appears in a sentence.",
                "Coding Question: Write a Python function to validate if a given string is a valid email.",
                "Coding Question: Write a Python function to check if two strings are anagrams.",
                "Coding Question: Write a Python function to sum values in a list of dictionaries by key.",
                "Coding Question: Write a Python function to reverse the words in a sentence."
            ],
            "medium": [
                "What is the difference between REST and GraphQL?",
                "Explain how authentication differs from authorization.",
                "What is database normalization and why is it important?",
                "What are database transactions and the ACID properties?",
                "How does caching improve backend performance?",
                "Coding Question: Write a Java function to group records by a given key.",
                "Coding Question: Write a Python function to implement basic rate limiting logic.",
                "Coding Question: Write a Python function to paginate a list of results.",
                "Coding Question: Write a Python function to merge two dictionaries with conflict resolution.",
                "Coding Question: Write a Python function to validate JSON schema fields."
            ],
            "hard": [
                "How would you design a highly scalable backend system?",
                "How would you design a system to handle millions of concurrent requests?",
                "Explain how you would design a distributed rate limiter.",
                "How would you handle database sharding for a large-scale application?",
                "What strategies would you use to ensure high availability in a backend service?",
                "Coding Question: Write logic to paginate API results and return metadata.",
                "Coding Question: Write logic to implement an idempotent API request handler.",
                "Coding Question: Write logic to implement a basic distributed lock.",
                "Coding Question: Write logic to design a retry mechanism with exponential backoff.",
                "Coding Question: Write logic to implement a basic LRU cache for API responses."
            ]
        },
        "Full Stack Developer": {
            "easy": [
                "What is the difference between frontend and backend?",
                "What is the role of an API in a full stack application?",
                "What is the difference between a relational and non-relational database?",
                "What is version control and why is Git important?",
                "What is the purpose of environment variables in an application?",
                "Coding Question: Write a JavaScript function to merge two arrays into one.",
                "Coding Question: Write a JavaScript function to validate a form field is not empty.",
                "Coding Question: Write a JavaScript function to check if a string contains only numbers.",
                "Coding Question: Write a JavaScript function to remove duplicate objects from an array.",
                "Coding Question: Write a JavaScript function to count occurrences of each item in an array."
            ],
            "medium": [
                "How do frontend and backend communicate in a web application?",
                "What is the difference between session-based and token-based authentication?",
                "How would you structure a full stack application for scalability?",
                "What is CORS and why does it matter in full stack apps?",
                "How do you manage state across frontend and backend effectively?",
                "Coding Question: Write a JavaScript function to group users by role from an array of user objects.",
                "Coding Question: Write a Python function to build a simple REST endpoint handler logic.",
                "Coding Question: Write a JavaScript function to implement client-side form validation logic.",
                "Coding Question: Write a Python function to sanitize user input before database insertion.",
                "Coding Question: Write a JavaScript function to sync local state with a backend response."
            ],
            "hard": [
                "How would you design a scalable full stack architecture?",
                "How would you handle real-time updates across frontend and backend (e.g., websockets)?",
                "How would you design authentication and authorization across microservices?",
                "How would you approach deploying and scaling a full stack app with CI/CD?",
                "How would you design a system with offline-first frontend capabilities?",
                "Coding Question: Write a function to normalize nested user profile data into a flat structure.",
                "Coding Question: Write logic to implement optimistic UI updates with rollback on failure.",
                "Coding Question: Write logic to implement a websocket-based real-time notification handler.",
                "Coding Question: Write logic to implement request deduplication for concurrent API calls.",
                "Coding Question: Write logic to implement a basic feature-flag evaluation system."
            ]
        },
        "Data Scientist": {
            "easy": [
                "What is the difference between supervised and unsupervised learning?",
                "What is overfitting in machine learning?",
                "What is the difference between classification and regression?",
                "What is a confusion matrix?",
                "What is feature scaling and why is it needed?",
                "Coding Question: Write Python logic to find the average of numbers in a list.",
                "Coding Question: Write Python logic to compute the standard deviation of a list of numbers.",
                "Coding Question: Write Python logic to normalize a list of numbers between 0 and 1.",
                "Coding Question: Write Python logic to count missing values in a dataset column.",
                "Coding Question: Write Python logic to split a dataset into train and test sets."
            ],
            "medium": [
                "Explain the bias-variance tradeoff.",
                "What is cross-validation and why is it used?",
                "What is regularization and how does it help prevent overfitting?",
                "Explain the difference between bagging and boosting.",
                "What is the curse of dimensionality?",
                "Coding Question: Write Python logic to remove duplicates from a list while preserving order.",
                "Coding Question: Write Python logic to compute correlation between two variables.",
                "Coding Question: Write Python logic to implement min-max scaling manually.",
                "Coding Question: Write Python logic to compute precision and recall from predictions.",
                "Coding Question: Write Python logic to one-hot encode a categorical column."
            ],
            "hard": [
                "How would you handle class imbalance in a machine learning problem?",
                "How would you design an end-to-end ML pipeline for production?",
                "Explain how you would detect and handle data drift in a deployed model.",
                "How would you approach hyperparameter tuning at scale?",
                "How would you explain model predictions to non-technical stakeholders?",
                "Coding Question: Write Python logic to find top K largest numbers in a list.",
                "Coding Question: Write Python logic to implement a basic k-means clustering step.",
                "Coding Question: Write Python logic to implement gradient descent for linear regression.",
                "Coding Question: Write Python logic to detect outliers using the IQR method.",
                "Coding Question: Write Python logic to implement a simple k-nearest neighbors classifier."
            ]
        },
        "Data Analyst": {
            "easy": [
                "What are SQL joins?",
                "What is the difference between WHERE and HAVING in SQL?",
                "What is a primary key vs a foreign key?",
                "What is data cleaning and why is it important?",
                "What is the difference between a bar chart and a histogram?",
                "Coding Question: Write SQL to count the total number of records in a table.",
                "Coding Question: Write SQL to find all employees earning above a given salary.",
                "Coding Question: Write SQL to list distinct values in a column.",
                "Coding Question: Write SQL to filter records within a specific date range.",
                "Coding Question: Write SQL to sort records by a column in descending order."
            ],
            "medium": [
                "How would you handle missing data in a dataset?",
                "What is the difference between INNER JOIN and LEFT JOIN?",
                "How would you identify outliers in a dataset?",
                "What is a pivot table and when would you use one?",
                "How do you validate the accuracy of a report or dashboard?",
                "Coding Question: Write SQL to find the second highest salary from an employee table.",
                "Coding Question: Write SQL to calculate average sales per region.",
                "Coding Question: Write SQL to find duplicate records in a table.",
                "Coding Question: Write SQL to count records grouped by category.",
                "Coding Question: Write SQL to join three tables and filter results by a condition."
            ],
            "hard": [
                "How would you optimize a slow SQL query?",
                "How would you design a data model for a large-scale reporting system?",
                "How would you detect and correct for bias in a dataset before analysis?",
                "How would you approach A/B test analysis and significance testing?",
                "How would you build a data pipeline to keep dashboards updated in near real-time?",
                "Coding Question: Write SQL to calculate a running total using a window function.",
                "Coding Question: Write SQL to rank employees within each department by salary.",
                "Coding Question: Write SQL to calculate month-over-month growth percentage.",
                "Coding Question: Write SQL to find the top 3 products by revenue per category.",
                "Coding Question: Write SQL to detect gaps in a sequential date range per user."
            ]
        }
    }

    DEFAULT_FALLBACK = {
        "easy": [
            "Tell me about yourself.",
            "What are your strengths and weaknesses?",
            "Why are you interested in this role?",
            "What technologies are you most comfortable working with?",
            "Describe a simple project you have built.",
            "Coding Question: Write a function to check whether a number is positive.",
            "Coding Question: Write a function to find the largest of three numbers.",
            "Coding Question: Write a function to count the number of characters in a string.",
            "Coding Question: Write a function to check if a number is a multiple of 5.",
            "Coding Question: Write a function to reverse a list of numbers."
        ],
        "medium": [
            "Describe a challenging project you worked on and how you solved it.",
            "How do you approach debugging a difficult issue?",
            "How do you keep your technical skills up to date?",
            "Describe a time you had to learn a new technology quickly.",
            "How do you handle tight deadlines on a project?",
            "Coding Question: Write a function to count vowels in a string.",
            "Coding Question: Write a function to check if two strings are anagrams.",
            "Coding Question: Write a function to remove duplicates from a list.",
            "Coding Question: Write a function to find the sum of digits of a number.",
            "Coding Question: Write a function to merge two sorted lists."
        ],
        "hard": [
            "How do you evaluate trade-offs between speed and quality?",
            "Describe a system you designed and the trade-offs you made.",
            "How would you approach scaling an application under heavy load?",
            "How do you handle disagreements with teammates about technical decisions?",
            "Describe the most complex bug you've had to fix and how you approached it.",
            "Coding Question: Write a function to find the first non-repeating character in a string.",
            "Coding Question: Write a function to detect a cycle in a linked list.",
            "Coding Question: Write a function to find all pairs in a list that sum to a target value.",
            "Coding Question: Write a function to implement a basic LRU cache.",
            "Coding Question: Write a function to flatten a deeply nested list."
        ]
    }

    DEFAULT_FALLBACK = {
        "easy": [
            "Tell me about yourself.",
            "Coding Question: Write a function to check whether a number is positive."
        ],
        "medium": [
            "Describe a challenging project you worked on and how you solved it.",
            "Coding Question: Write a function to count vowels in a string."
        ],
        "hard": [
            "How do you evaluate trade-offs between speed and quality?",
            "Coding Question: Write a function to find the first non-repeating character in a string."
        ]
    }

    SKIP_PHRASES = [
        "i am not sure about this question",
        "i am not sure about this question.",
        "i don't know",
        "i dont know",
        "skip",
        "no idea",
        "not sure",
        "i am not sure",
        "i do not know"
    ]

    @staticmethod
    def is_coding_question(question: str) -> bool:
        return question.strip().lower().startswith("coding question:")

    @staticmethod
    def _normalize_text(text):
        return re.sub(r"\s+", " ", text.strip().lower())

    @staticmethod
    def _is_skipped_answer(answer):
        normalized = AIService._normalize_text(answer)
        return normalized in AIService.SKIP_PHRASES

    @staticmethod
    def _split_questions_by_type(questions):
        coding_questions = [q for q in questions if q.lower().startswith("coding question:")]
        non_coding_questions = [q for q in questions if not q.lower().startswith("coding question:")]
        return coding_questions, non_coding_questions

    @staticmethod
    def _coding_question_positions(total_questions):
        if total_questions == 3:
            return [2]
        if total_questions == 5:
            return [3]
        if total_questions == 7:
            return [3, 6]
        if total_questions == 10:
            return [4, 8]
        return [3]

    @staticmethod
    def _question_type_for_position(question_number, total_questions, mode="interview"):
        if mode == "viva":
            if question_number == 1:
                return "theory"
            if question_number % 4 == 0:
                return "project"
            if question_number % 5 == 0:
                return "behavioral"
            return "theory"

        coding_positions = []
        if total_questions == 3:
            coding_positions = [2]
        elif total_questions == 5:
            coding_positions = [3]
        elif total_questions == 7:
            coding_positions = [3, 6]
        elif total_questions == 10:
            coding_positions = [4, 8]
        else:
            coding_positions = [3]

        if question_number in coding_positions:
            return "coding"

        if question_number == 1:
            return "theory"
        if question_number % 4 == 0:
            return "project"
        if question_number % 5 == 0:
            return "behavioral"
        return "theory"
    @staticmethod
    def _normalize_question_for_comparison(question: str) -> str:
        q = question.lower().strip()

        prefixes = [
            "coding question:",
            "question:"
        ]
        for prefix in prefixes:
            if q.startswith(prefix):
                q = q[len(prefix):].strip()

        q = re.sub(r'[^a-z0-9\s]', '', q)
        q = re.sub(r'\s+', ' ', q).strip()
        return q

    @staticmethod
    def _question_similarity(q1: str, q2: str) -> float:
        words1 = set(AIService._normalize_question_for_comparison(q1).split())
        words2 = set(AIService._normalize_question_for_comparison(q2).split())

        if not words1 or not words2:
            return 0.0

        intersection = len(words1.intersection(words2))
        union = len(words1.union(words2))

        return intersection / union if union > 0 else 0.0

    @staticmethod
    def _is_too_similar_to_previous(question: str, previous_questions: list, threshold: float = 0.75) -> bool:
        for prev in previous_questions:
            similarity = AIService._question_similarity(question, prev)
            if similarity >= threshold:
                return True
        return False
    @staticmethod
    def _get_minimal_fallback(job_role, difficulty, question_type, previous_questions=None):
        """Pick a fallback question from the static bank, avoiding repeats where possible."""
        if previous_questions is None:
            previous_questions = []

        difficulty = (difficulty or "easy").lower()
        if difficulty not in ("easy", "medium", "hard"):
            difficulty = "easy"

        role_bank = AIService.MINIMAL_FALLBACK_QUESTIONS.get(job_role)
        if role_bank and difficulty in role_bank:
            candidates = list(role_bank[difficulty])
        else:
            candidates = list(AIService.DEFAULT_FALLBACK[difficulty])

        # Filter by whether we want a coding question or not
        if question_type == "coding":
            filtered = [q for q in candidates if q.lower().startswith("coding question:")]
        else:
            filtered = [q for q in candidates if not q.lower().startswith("coding question:")]

        # Fall back to the full candidate list if filtering removed everything
        pool = filtered if filtered else candidates

        # Prefer one not already asked
        unused = [q for q in pool if q not in previous_questions]
        if unused:
            return random.choice(unused)

        
        return random.choice(pool) if pool else random.choice(
            AIService.DEFAULT_FALLBACK[difficulty]
        )
    @staticmethod
    async def generate_question_with_gemini(
        job_role,
        difficulty,
        question_type,
        previous_questions=None,
        mode="interview"
    ):
        if previous_questions is None:
            previous_questions = []

        if not genai:
            raise Exception("google-generativeai package is not installed")

        if not settings.GOOGLE_GEMINI_API_KEY:
            raise Exception("GOOGLE_GEMINI_API_KEY is missing")

        genai.configure(api_key=settings.GOOGLE_GEMINI_API_KEY)
        model = genai.GenerativeModel("models/gemini-2.5-flash")

        previous_text = "\n".join(previous_questions) if previous_questions else "None"

        if mode == "viva":
            context_label = f"Lab/Subject: {job_role}"
            context_type = "lab viva exam"
        elif mode == "resume":
            context_label = f"Candidate Skills: {job_role}"
            context_type = "technical interview covering these skills. Ask questions mixing different skills from the list"
        else:
            context_label = f"Job Role: {job_role}"
            context_type = "technical job interview"

        if question_type == "coding":
            if mode == "viva":
                allowed_languages = AIService.SUBJECT_ALLOWED_LANGUAGES.get(job_role, ["Python"])
            elif mode == "resume":
                allowed_languages = [lang.strip() for lang in job_role.split(",")]
            else:
                allowed_languages = AIService.ROLE_ALLOWED_LANGUAGES.get(job_role, ["Python"])

            allowed_languages_text = ", ".join(allowed_languages)

            prompt = f"""
Generate exactly ONE {context_type} coding question.

{context_label}
Difficulty: {difficulty}
Allowed Languages: {allowed_languages_text}
Previous Questions:
{previous_text}

STRICT RULES:
- Return only one single-line question
- Prefix exactly with: Coding Question:
- Only use allowed languages: {allowed_languages_text}
- Do not include explanation or answer
- Do not include markdown or numbering
- Keep concise and interview-ready
- Do not repeat or closely mirror previous questions

Return only the question text.
"""

        elif question_type == "behavioral":
            prompt = f"""
Generate exactly ONE {context_type} behavioral question.

{context_label}
Difficulty: {difficulty}
Previous Questions:
{previous_text}

STRICT RULES:
- Return only one single-line question
- Do not include explanation
- Do not include markdown or numbering
- Ask about teamwork, ownership, communication, or problem-solving
- Do not repeat or closely mirror previous questions
- Return only the question text
"""

        elif question_type == "project":
            prompt = f"""
Generate exactly ONE {context_type} project-based question.

{context_label}
Difficulty: {difficulty}
Previous Questions:
{previous_text}

STRICT RULES:
- Return only one single-line question
- Do not include explanation
- Do not include markdown or numbering
- Ask about project work, implementation, or design choices
- Do not repeat or closely mirror previous questions
- Return only the question text
"""

        else:
            prompt = f"""
Generate exactly ONE {context_type} theory question.

{context_label}
Difficulty: {difficulty}
Previous Questions:
{previous_text}

STRICT RULES:
- Return only one single-line question
- Do not include explanation
- Do not include markdown or numbering
- Ask a technical conceptual question
- Do not repeat or closely mirror previous questions
- Return only the question text
"""

        response = model.generate_content(prompt)

        if not response or not hasattr(response, "text"):
            raise Exception("Gemini returned empty response")

        raw_text = response.text.strip().replace("```", "").strip()
        lines = [line.strip() for line in raw_text.splitlines() if line.strip()]

        question = None
        for line in lines:
            cleaned = line.strip("-*# ").strip()

            if (
                "why this is a good question" in cleaned.lower()
                or "details & requirements" in cleaned.lower()
                or "discussion points" in cleaned.lower()
                or cleaned.lower().startswith("question:")
                or cleaned.lower().startswith("details")
            ):
                continue

            if "?" in cleaned or cleaned.lower().startswith("coding question:"):
                question = cleaned
                break

        if not question:
            question = lines[0] if lines else raw_text

        question = question.replace('"', '').strip()

        if question_type == "coding" and not question.lower().startswith("coding question:"):
            question = f"Coding Question: {question}"

        print(f"✅ Gemini {mode} question generated: {question}")
        return question
    @staticmethod
    async def generate_question(
        job_role,
        difficulty,
        question_number,
        total_questions,
        previous_questions=None,
        mode="interview"
    ):
        if previous_questions is None:
            previous_questions = []

        question_type = AIService._question_type_for_position(
            question_number, total_questions
        )

        for attempt in range(4):
            try:
                question = await AIService.generate_question_with_gemini(
                    job_role=job_role,
                    difficulty=difficulty,
                    question_type=question_type,
                    previous_questions=previous_questions,
                    mode=mode
                )

                if (
                    question not in previous_questions
                    and not AIService._is_too_similar_to_previous(question, previous_questions)
                ):
                    return question

                print(f"⚠️ Similar question detected, retrying... Attempt {attempt + 1}")

            except Exception as e:
                print(f"⚠️ Gemini failed on attempt {attempt + 1}: {e}")

        print("⚠️ Falling back to minimal fallback question")

        for _ in range(5):
            fallback = AIService._get_minimal_fallback(
                job_role=job_role,
                difficulty=difficulty,
                question_type=question_type,
                previous_questions=previous_questions
            )
            if (
                fallback not in previous_questions
                and not AIService._is_too_similar_to_previous(fallback, previous_questions)
            ):
                return fallback

        return AIService._get_minimal_fallback(
            job_role=job_role,
            difficulty=difficulty,
            question_type=question_type,
            previous_questions=[]
        )
       
    @staticmethod
    async def evaluate_answer_with_gemini(question, answer, job_role, difficulty):
        if not genai:
            raise Exception("google-generativeai package is not installed")

        if not settings.GOOGLE_GEMINI_API_KEY:
            raise Exception("GOOGLE_GEMINI_API_KEY is missing")

        genai.configure(api_key=settings.GOOGLE_GEMINI_API_KEY)
        model = genai.GenerativeModel("models/gemini-2.5-flash")

        prompt = f"""
You are an expert technical interviewer.

Evaluate the candidate's answer for correctness, completeness, clarity, and technical depth.

Job Role: {job_role}
Difficulty: {difficulty}
Interview Question: {question}
Candidate Answer: {answer}

Return ONLY valid JSON in this exact format:
{{
  "score": 0-10 integer,
  "feedback": "short detailed feedback",
  "strengths": ["point1", "point2", "point3"],
  "improvements": ["point1", "point2", "point3"]
}}

Rules:
- Score must be between 0 and 10
- Judge whether the answer is actually correct and relevant to the question
- Do not reward long but incorrect answers
- Reward technically correct, complete, and clear answers
- If answer is partially correct, reflect that in score and feedback
- Return only JSON, no markdown
"""

        response = model.generate_content(prompt)

        if not response or not hasattr(response, "text"):
            raise Exception("Gemini evaluation returned empty response")

        raw_text = response.text.strip()
        cleaned = raw_text.replace("```json", "").replace("```", "").strip()
        parsed = json.loads(cleaned)

        score = int(parsed.get("score", 0))
        score = max(0, min(10, score))

        print("✅ Gemini real evaluation used")

        return {
            "score": score,
            "feedback": parsed.get("feedback", "Answer evaluated."),
            "strengths": parsed.get("strengths", []),
            "improvements": parsed.get("improvements", [])
        }

    @staticmethod
    async def fallback_heuristic_evaluation(answer, difficulty):
        cleaned_answer = answer.strip()
        word_count = len(cleaned_answer.split())
        answer_lower = cleaned_answer.lower()

        technical_words = [
            "function", "class", "object", "method", "variable", "algorithm",
            "data", "structure", "performance", "memory", "database", "api",
            "framework", "library", "component", "state", "props", "query",
            "optimization", "security", "scalability", "inheritance", "polymorphism",
            "async", "await", "promise", "exception", "module", "package",
            "array", "stack", "queue", "tree", "graph", "hashmap",
            "recursion", "loop", "binary search", "sorting"
        ]

        explanation_words = [
            "because", "for example", "for instance", "therefore", "however",
            "in other words", "such as", "which means", "so that"
        ]

        structure_words = [
            "first", "second", "third", "then", "finally", "also", "additionally",
            "moreover", "on the other hand", "in conclusion"
        ]

        technical_matches = sum(1 for word in technical_words if word in answer_lower)
        explanation_matches = sum(1 for word in explanation_words if word in answer_lower)
        structure_matches = sum(1 for word in structure_words if word in answer_lower)

        score = 0

        if word_count < 5:
            score += 1
        elif word_count < 15:
            score += 3
        elif word_count < 30:
            score += 5
        elif word_count < 60:
            score += 6
        else:
            score += 7

        if technical_matches >= 1:
            score += 1
        if technical_matches >= 3:
            score += 1
        if technical_matches >= 5:
            score += 1

        if explanation_matches >= 1:
            score += 1

        if structure_matches >= 1:
            score += 1

        if difficulty == "hard":
            score -= 1
        elif difficulty == "easy":
            score += 1

        score = max(0, min(10, score))

        return {
            "score": score,
            "feedback": "Fallback evaluation used. The answer was assessed based on structure, clarity, and technical content.",
            "strengths": ["Attempted the question"],
            "improvements": ["Add more depth", "Use clearer examples", "Improve completeness"]
        }

    @staticmethod
    async def evaluate_answer(question, answer, job_role, difficulty, coding_language=None, execution_result=None):
        if not answer or not answer.strip():
            return {
                "score": 0,
                "feedback": "No answer was provided for this question.",
                "strengths": [],
                "improvements": [
                    "Try to provide at least a short answer",
                    "Speak clearly and explain your thinking"
                ]
            }

        if AIService._is_skipped_answer(answer):
            return {
                "score": 0,
                "feedback": "This question was skipped, so the score is 0/10.",
                "strengths": [],
                "improvements": [
                    "Try attempting every question, even if you are unsure",
                    "Share partial knowledge or related concepts",
                    "Use examples to explain whatever you know"
                ]
            }

        if AIService.is_coding_question(question):
            return await AIService.evaluate_coding_answer(
                question=question,
                answer=answer,
                difficulty=difficulty,
                coding_language=coding_language,
                execution_result=execution_result
            )

        try:
            return await AIService.evaluate_answer_with_gemini(
                question=question,
                answer=answer,
                job_role=job_role,
                difficulty=difficulty
            )
        except Exception as e:
            print(f"⚠️ Gemini evaluation failed, using fallback heuristic: {e}")
            return await AIService.fallback_heuristic_evaluation(answer, difficulty)

    @staticmethod
    async def generate_follow_up(question, answer, job_role):
        follow_ups = [
            "Can you provide a specific real-world example of this?",
            "How would you handle edge cases in this scenario?",
            "What are the performance implications of your approach?",
            "Can you compare this with alternative approaches?",
            "How would you test this in a production environment?"
        ]
        return random.choice(follow_ups)

    @staticmethod
    async def generate_feedback(job_role, questions_data, average_score):
        try:
            if not genai:
                raise Exception("google-generativeai package is not installed")

            if not settings.GOOGLE_GEMINI_API_KEY:
                raise Exception("GOOGLE_GEMINI_API_KEY is missing")

            genai.configure(api_key=settings.GOOGLE_GEMINI_API_KEY)
            model = genai.GenerativeModel("models/gemini-2.5-flash")

            questions_summary = []
            for q in questions_data:
                questions_summary.append({
                    "question": q.get("question", ""),
                    "answer": q.get("answer", ""),
                    "score": q.get("score", 0),
                    "feedback": q.get("feedback", "")
                })

            prompt = f"""
You are an expert technical interviewer.
Generate final interview feedback.

Job Role: {job_role}
Average Score: {average_score}

Interview Data:
{json.dumps(questions_summary, indent=2)}

Return ONLY valid JSON in this exact format:
{{
  "summary": "overall summary",
  "strengths": ["point1", "point2", "point3"],
  "areas_to_improve": ["point1", "point2", "point3"],
  "recommendations": "final recommendation paragraph"
}}
"""

            response = model.generate_content(prompt)

            if not response or not hasattr(response, "text"):
                raise Exception("Gemini feedback returned empty response")

            raw_text = response.text.strip()
            cleaned = raw_text.replace("```json", "").replace("```", "").strip()
            parsed = json.loads(cleaned)

            return {
                "summary": parsed.get("summary", f"Interview completed with score {average_score}/10"),
                "strengths": parsed.get("strengths", []),
                "areas_to_improve": parsed.get("areas_to_improve", []),
                "recommendations": parsed.get("recommendations", "Keep practicing and improving your technical depth.")
            }

        except Exception as e:
            print(f"⚠️ Gemini feedback generation failed: {e}")

            if average_score >= 8:
                summary = f"Outstanding performance! You scored {average_score:.1f}/10. You demonstrated excellent knowledge of {job_role} concepts."
                strengths = ["Strong technical knowledge", "Clear communication", "Good use of examples"]
                improvements = ["Explore more advanced topics", "Practice system design questions"]
                recommendations = "You're well-prepared. Keep sharpening advanced concepts."
            elif average_score >= 5:
                summary = f"Good performance! You scored {average_score:.1f}/10. You have solid fundamentals for {job_role}."
                strengths = ["Good understanding of basics", "Reasonable approach", "Willingness to explain concepts"]
                improvements = ["Deepen technical knowledge", "Add more practical examples", "Practice clearer explanations"]
                recommendations = "Study core concepts more deeply and practice with real projects."
            else:
                summary = f"Your score was {average_score:.1f}/10. More preparation is needed for the {job_role} role."
                strengths = ["Completed the interview", "Attempted the questions", "Showed willingness to learn"]
                improvements = ["Study fundamentals thoroughly", "Practice regularly", "Build practical projects"]
                recommendations = "Focus on building strong fundamentals and gaining practical experience."

            return {
                "summary": summary,
                "strengths": strengths,
                "areas_to_improve": improvements,
                "recommendations": recommendations
            }


ai_service = AIService()