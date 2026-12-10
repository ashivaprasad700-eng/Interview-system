from datetime import datetime
from app.database import database
from app.services.ai_service import ai_service
from app.services.vocabulary_analysis import vocab_service
from app.services.face_analysis import face_service
from app.services.resume_service import resume_service
try:
    from app.services.code_execution_service import code_execution_service
except ImportError:
    code_execution_service = None


class InterviewService:

    SKIP_PHRASES = [
        "i am not sure about this question.",
        "i am not sure about this question",
        "i don't know",
        "i dont know",
        "skip",
        "no idea",
        "not sure",
        "i am not sure",
        "i do not know"
    ]
    @staticmethod
    async def start_resume_interview(
        user_id: str,
        file_bytes: bytes,
        filename: str,
        difficulty: str = "medium",
        num_questions: int = 5
    ) -> dict:
        db = database.get_db()

        text = resume_service.extract_text_from_file(file_bytes, filename)
        skills = await resume_service.extract_skills_from_text(text)

        job_role = f"Resume Based ({skills})"

        cursor = await db.execute(
            """INSERT INTO interviews
            (user_id, mode, job_role, difficulty, status, total_questions)
            VALUES (?, ?, ?, ?, ?, ?)""",
            (user_id, "interview", job_role, difficulty, "in_progress", num_questions)
        )
        await db.commit()

        interview_id = cursor.lastrowid

        question = await ai_service.generate_question(
            job_role=skills,
            difficulty=difficulty,
            question_number=1,
            total_questions=num_questions,
            mode="resume"
        )

        await db.execute(
            """INSERT INTO questions_answers
            (interview_id, question_number, question)
            VALUES (?, ?, ?)""",
            (interview_id, 1, question)
        )
        await db.commit()

        return {
            "interview_id": str(interview_id),
            "mode": "interview",
            "job_role": job_role,
            "difficulty": difficulty,
            "total_questions": num_questions,
            "current_question": 1,
            "question": question,
            "detected_skills": skills
        }
    @staticmethod
    def is_skipped_answer(answer: str) -> bool:
        if not answer:
            return True
        return answer.strip().lower() in InterviewService.SKIP_PHRASES

    @staticmethod
    def get_zero_vocab_analysis() -> dict:
        return {
            "overall_score": 0,
            "grammar_score": 0,
            "complexity_score": 0,
            "vocabulary_diversity": 0,
            "filler_words_count": 0,
            "filler_words_list": [],
            "total_words": 0
        }

    @staticmethod
    async def start_interview(
        user_id: str,
        mode: str = "interview",
        job_role: str = None,
        branch: str = None,
        semester: str = None,
        subject: str = None,
        difficulty: str = "medium",
        num_questions: int = 5
    ) -> dict:
        db = database.get_db()

        topic = job_role if mode == "interview" else subject

        cursor = await db.execute(
            """INSERT INTO interviews
            (user_id, mode, job_role, branch, semester, subject, difficulty, status, total_questions)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                user_id, mode, job_role, branch,
                semester, subject, difficulty,
                "in_progress", num_questions
            )
        )
        await db.commit()

        interview_id = cursor.lastrowid

        question = await ai_service.generate_question(
            job_role=topic,
            difficulty=difficulty,
            question_number=1,
            total_questions=num_questions,
            mode=mode
        )

        await db.execute(
            """INSERT INTO questions_answers
            (interview_id, question_number, question)
            VALUES (?, ?, ?)""",
            (interview_id, 1, question)
        )
        await db.commit()

        return {
            "interview_id": str(interview_id),
            "mode": mode,
            "job_role": job_role,
            "branch": branch,
            "semester": semester,
            "subject": subject,
            "difficulty": difficulty,
            "total_questions": num_questions,
            "current_question": 1,
            "question": question
        }

    @staticmethod
    async def submit_answer(
        interview_id: str,
        question_number: int,
        answer: str,
        coding_language: str = None
    ) -> dict:
        db = database.get_db()
        interview_id = int(interview_id)

        cursor = await db.execute(
            "SELECT * FROM interviews WHERE id = ?",
            (interview_id,)
        )
        interview = await cursor.fetchone()

        if not interview:
            return {
                "score": 0,
                "feedback": "Interview not found",
                "has_next_question": False
            }

        interview_dict = dict(interview)

        cursor = await db.execute(
            "SELECT * FROM questions_answers WHERE interview_id = ? AND question_number = ?",
            (interview_id, question_number)
        )
        question_row = await cursor.fetchone()

        if not question_row:
            return {
                "score": 0,
                "feedback": "Question not found",
                "has_next_question": False
            }

        question_dict = dict(question_row)
        question = question_dict["question"]

        mode = interview_dict.get("mode", "interview")

        if mode == "interview":
            topic = interview_dict.get("job_role") or "General"
        else:
            topic = interview_dict.get("subject") or "General"

        difficulty = interview_dict.get("difficulty", "medium")
        total_questions = interview_dict.get("total_questions", 5)

        is_skipped = InterviewService.is_skipped_answer(answer)
        is_coding = ai_service.is_coding_question(question)

        if is_skipped or is_coding:
            vocab_analysis = InterviewService.get_zero_vocab_analysis()
        else:
            try:
                vocab_analysis = vocab_service.analyze_text(
                    answer,
                    job_role=topic
                )
            except Exception as e:
                print(f"⚠️ Vocab analysis error: {e}")
                vocab_analysis = InterviewService.get_zero_vocab_analysis()

        try:
            await vocab_service.save_analysis(
                interview_id,
                question_number,
                vocab_analysis
            )
        except Exception as e:
            print(f"⚠️ Vocab save error: {e}")

        execution_result = None
        if is_coding and coding_language and code_execution_service:
            try:
                execution_result = await code_execution_service.execute_code(
                    source_code=answer,
                    language=coding_language
                )
            except Exception as e:
                print(f"⚠️ Code execution error: {e}")

        try:
            evaluation = await ai_service.evaluate_answer(
                question=question,
                answer=answer,
                job_role=topic,
                difficulty=difficulty,
                coding_language=coding_language,
                execution_result=execution_result
            )
        except Exception as e:
            print(f"⚠️ Evaluation error: {e}")
            evaluation = {
                "score": 0,
                "feedback": "Evaluation failed, please continue.",
                "strengths": [],
                "improvements": []
            }

        # Save the answer + evaluation onto the existing question row
        await db.execute(
            """UPDATE questions_answers
            SET answer = ?, score = ?, feedback = ?
            WHERE interview_id = ? AND question_number = ?""",
            (
                answer,
                evaluation.get("score", 0),
                evaluation.get("feedback", ""),
                interview_id,
                question_number
            )
        )
        await db.commit()

        # Figure out if there's a next question
        has_next_question = question_number < total_questions
        next_question = None
        next_question_number = None

        if has_next_question:
            cursor = await db.execute(
                "SELECT question FROM questions_answers WHERE interview_id = ? ORDER BY question_number",
                (interview_id,)
            )
            prev_rows = await cursor.fetchall()
            previous_questions = [row["question"] for row in prev_rows]

            next_question_number = question_number + 1

            next_question = await ai_service.generate_question(
                job_role=topic,
                difficulty=difficulty,
                question_number=next_question_number,
                total_questions=total_questions,
                previous_questions=previous_questions,
                mode=mode
            )

            await db.execute(
                """INSERT INTO questions_answers
                (interview_id, question_number, question)
                VALUES (?, ?, ?)""",
                (interview_id, next_question_number, next_question)
            )
            await db.commit()

        return {
            "score": evaluation.get("score", 0),
            "feedback": evaluation.get("feedback", ""),
            "strengths": evaluation.get("strengths", []),
            "improvements": evaluation.get("improvements", []),
            "vocabulary_score": vocab_analysis.get("overall_score", 0),
            "filler_words": vocab_analysis.get("filler_words_count", 0),
            "has_next_question": has_next_question,
            "next_question": next_question,
            "next_question_number": next_question_number
        }
        

    @staticmethod
    async def end_interview(interview_id: str) -> dict:
        db = database.get_db()
        interview_id = int(interview_id)

        cursor = await db.execute(
            "SELECT * FROM questions_answers WHERE interview_id = ? ORDER BY question_number",
            (interview_id,)
        )
        answers = await cursor.fetchall()

        if not answers:
            return {
                "interview_id": str(interview_id),
                "overall_score": 0,
                "total_questions": 0,
                "feedback": {
                    "summary": "No answers submitted",
                    "strengths": [],
                    "areas_to_improve": [],
                    "recommendations": "Complete the session"
                },
                "vocabulary_analysis": {"overall_score": 0, "total_words": 0},
                "face_analysis": {}
            }

        answers_list = [dict(row) for row in answers]

        scores = []
        for answer in answers_list:
            score = answer.get("score")
            if score is not None:
                try:
                    scores.append(float(score))
                except Exception:
                    pass

        average_score = round(sum(scores) / len(scores), 2) if scores else 0.0

        cursor = await db.execute(
            "SELECT * FROM interviews WHERE id = ?",
            (interview_id,)
        )
        interview_row = await cursor.fetchone()
        interview = dict(interview_row)

        mode = interview.get("mode", "interview")
        topic = (
            interview.get("job_role")
            if mode == "interview"
            else interview.get("subject")
        )

        try:
            vocab_data = await vocab_service.get_interview_vocabulary_data(interview_id)
            if vocab_data is None:
                vocab_data = {"overall_score": 0, "total_words": 0}
        except Exception:
            vocab_data = {"overall_score": 0, "total_words": 0}

        try:
            face_data = await face_service.get_interview_face_data(interview_id)
            if face_data is None:
                face_data = {}
        except Exception:
            face_data = {}

        try:
            feedback = await ai_service.generate_feedback(
                job_role=topic or "",
                questions_data=answers_list,
                average_score=average_score
            )
        except Exception:
            feedback = {
                "summary": f"Session completed with score {average_score}/10",
                "strengths": ["Completed"],
                "areas_to_improve": ["Continue learning"],
                "recommendations": "Keep practicing!"
            }

        await db.execute(
            """UPDATE interviews
            SET status = ?, overall_score = ?, vocabulary_score = ?, completed_at = ?
            WHERE id = ?""",
            (
                "completed",
                average_score,
                vocab_data.get("overall_score", 0),
                datetime.utcnow(),
                interview_id
            )
        )
        await db.commit()

        return {
            "interview_id": str(interview_id),
            "mode": mode,
            "job_role": interview.get("job_role"),
            "subject": interview.get("subject"),
            "branch": interview.get("branch"),
            "semester": interview.get("semester"),
            "overall_score": average_score,
            "total_questions": len(answers_list),
            "feedback": feedback,
            "answers": answers_list,
            "vocabulary_analysis": vocab_data,
            "face_analysis": face_data
        }

    @staticmethod
    async def get_interview_history(user_id: str, mode: str = None) -> list:
        db = database.get_db()

        try:
            if mode:
                cursor = await db.execute(
                    """SELECT id, mode, job_role, branch, semester, subject,
                    difficulty, overall_score, vocabulary_score,
                    status, created_at, completed_at
                    FROM interviews
                    WHERE user_id = ? AND mode = ?
                    ORDER BY created_at DESC""",
                    (int(user_id), mode)
                )
            else:
                cursor = await db.execute(
                    """SELECT id, mode, job_role, branch, semester, subject,
                    difficulty, overall_score, vocabulary_score,
                    status, created_at, completed_at
                    FROM interviews
                    WHERE user_id = ?
                    ORDER BY created_at DESC""",
                    (int(user_id),)
                )

            interviews = await cursor.fetchall()
            return [dict(interview) for interview in interviews]

        except Exception as e:
            print(f"❌ History fetch error: {e}")
            return []

    @staticmethod
    async def get_interview_details(interview_id: str) -> dict:
        db = database.get_db()
        interview_id = int(interview_id)

        cursor = await db.execute(
            "SELECT * FROM interviews WHERE id = ?",
            (interview_id,)
        )
        interview_row = await cursor.fetchone()
        interview = dict(interview_row) if interview_row else {}

        cursor = await db.execute(
            "SELECT * FROM questions_answers WHERE interview_id = ? ORDER BY question_number",
            (interview_id,)
        )
        questions_answers = [dict(row) for row in await cursor.fetchall()]

        try:
            vocab_data = await vocab_service.get_interview_vocabulary_data(interview_id)
            if vocab_data is None:
                vocab_data = {}
        except Exception:
            vocab_data = {}

        try:
            face_data = await face_service.get_interview_face_data(interview_id)
            if face_data is None:
                face_data = {}
        except Exception:
            face_data = {}

        return {
            "interview": interview,
            "questions_answers": questions_answers,
            "vocabulary_analysis": vocab_data,
            "face_analysis": face_data
        }

    @staticmethod
    async def delete_interview(interview_id: str) -> dict:
        db = database.get_db()
        interview_id = int(interview_id)

        cursor = await db.execute(
            "SELECT id FROM interviews WHERE id = ?",
            (interview_id,)
        )
        interview = await cursor.fetchone()

        if not interview:
            raise Exception("Session not found")

        try:
            await db.execute(
                "DELETE FROM questions_answers WHERE interview_id = ?",
                (interview_id,)
            )
        except Exception as e:
            print(f"questions_answers delete skipped: {e}")

        try:
            await db.execute(
                "DELETE FROM vocabulary_analysis WHERE interview_id = ?",
                (interview_id,)
            )
        except Exception as e:
            print(f"vocabulary_analysis delete skipped: {e}")

        try:
            await db.execute(
                "DELETE FROM face_analysis WHERE interview_id = ?",
                (interview_id,)
            )
        except Exception as e:
            print(f"face_analysis delete skipped: {e}")

        await db.execute(
            "DELETE FROM interviews WHERE id = ?",
            (interview_id,)
        )
        await db.commit()

        return {"deleted_interview_id": str(interview_id)}


interview_service = InterviewService()