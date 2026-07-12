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
                "Coding Question: Write a Python function to check whether a number is even or odd."
            ],
            "medium": [
                "Explain how decorators work in Python.",
                "Coding Question: Write a Python function to reverse a string."
            ],
            "hard": [
                "What is the GIL in Python?",
                "Coding Question: Write a Python function to return the first non-repeating character in a string."
            ]
        },
        "JavaScript Developer": {
            "easy": [
                "What is the difference between let, const, and var?",
                "Coding Question: Write a JavaScript function to find the maximum of two numbers."
            ],
            "medium": [
                "Explain how Promises and async/await work in JavaScript.",
                "Coding Question: Write a JavaScript function to check if a string is a palindrome."
            ],
            "hard": [
                "How does the JavaScript event loop work?",
                "Coding Question: Write a JavaScript function to flatten a nested array."
            ]
        },
        "Java Developer": {
            "easy": [
                "What is the difference between JDK, JRE, and JVM?",
                "Coding Question: Write a Java method to check whether a number is prime."
            ],
            "medium": [
                "What is the difference between abstract class and interface?",
                "Coding Question: Write a Java method to reverse a string."
            ],
            "hard": [
                "How does the JVM manage memory internally?",
                "Coding Question: Write a Java method to check whether a string is a palindrome."
            ]
        },
        "Frontend Developer": {
            "easy": [
                "What is the difference between CSS Grid and Flexbox?",
                "Coding Question: Write a JavaScript function to count vowels in a string."
            ],
            "medium": [
                "What is the Virtual DOM and how does React use it?",
                "Coding Question: Write a JavaScript function to debounce another function."
            ],
            "hard": [
                "How would you optimize a large React application's rendering performance?",
                "Coding Question: Write a React-friendly function to flatten deeply nested menu items."
            ]
        },
        "Backend Developer": {
            "easy": [
                "What is the difference between GET and POST requests?",
                "Coding Question: Write a Python function to count how many times each word appears in a sentence."
            ],
            "medium": [
                "What is the difference between REST and GraphQL?",
                "Coding Question: Write a Java function to group records by a given key."
            ],
            "hard": [
                "How would you design a highly scalable backend system?",
                "Coding Question: Write logic to paginate API results and return metadata."
            ]
        },
        "Full Stack Developer": {
            "easy": [
                "What is the difference between frontend and backend?",
                "Coding Question: Write a JavaScript function to merge two arrays into one."
            ],
            "medium": [
                "How do frontend and backend communicate in a web application?",
                "Coding Question: Write a JavaScript function to group users by role from an array of user objects."
            ],
            "hard": [
                "How would you design a scalable full stack architecture?",
                "Coding Question: Write a function to normalize nested user profile data into a flat structure."
            ]
        },
        "Data Scientist": {
            "easy": [
                "What is the difference between supervised and unsupervised learning?",
                "Coding Question: Write Python logic to find the average of numbers in a list."
            ],
            "medium": [
                "Explain the bias-variance tradeoff.",
                "Coding Question: Write Python logic to remove duplicates from a list while preserving order."
            ],
            "hard": [
                "How would you handle class imbalance in a machine learning problem?",
                "Coding Question: Write Python logic to find top K largest numbers in a list."
            ]
        },
        "Data Analyst": {
            "easy": [
                "What are SQL joins?",
                "Coding Question: Write SQL to count the total number of records in a table."
            ],
            "medium": [
                "How would you handle missing data in a dataset?",
                "Coding Question: Write SQL to find the second highest salary from an employee table."
            ],
            "hard": [
                "How would you optimize a slow SQL query?",
                "Coding Question: Write SQL to calculate a running total using a window function."
            ]
        }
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