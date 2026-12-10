from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


# Question & Answer Model
class QuestionAnswer(BaseModel):
    question_id: int
    question: str
    answer: Optional[str] = None
    answer_score: Optional[float] = None
    ai_feedback: Optional[str] = None
    time_taken: Optional[int] = None  # seconds


# Face Analysis Model
class FaceAnalysis(BaseModel):
    overall_score: float = 0.0
    confidence: float = 0.0
    eye_contact: float = 0.0
    calmness: float = 0.0
    positivity: float = 0.0
    emotions_timeline: List[dict] = []


# Vocabulary Analysis Model
class VocabularyAnalysis(BaseModel):
    overall_score: float = 0.0
    grammar_score: float = 0.0
    complexity_score: float = 0.0
    filler_words_count: int = 0
    vocabulary_diversity: float = 0.0
    total_words: int = 0
    filler_words_list: List[str] = []


# Speech Analysis Model
class SpeechAnalysis(BaseModel):
    words_per_minute: float = 0.0
    total_pauses: int = 0
    avg_pause_duration: float = 0.0
    clarity_score: float = 0.0


# Start Interview Request
class StartInterviewRequest(BaseModel):
    job_role: str
    difficulty: str = "medium"  # easy, medium, hard
    num_questions: int = Field(default=5, ge=3, le=15)


# Submit Answer Request
class SubmitAnswerRequest(BaseModel):
    interview_id: str
    question_id: int
    answer: str
    time_taken: Optional[int] = None


# Full Interview Model (Database)
class InterviewInDB(BaseModel):
    user_id: str
    job_role: str
    difficulty: str
    status: str = "in_progress"  # in_progress, completed, abandoned
    duration: int = 0
    total_questions: int = 5
    current_question: int = 0
    overall_score: float = 0.0

    questions: List[QuestionAnswer] = []
    face_analysis: FaceAnalysis = FaceAnalysis()
    vocabulary_analysis: VocabularyAnalysis = VocabularyAnalysis()
    speech_analysis: SpeechAnalysis = SpeechAnalysis()

    created_at: datetime = datetime.utcnow()
    completed_at: Optional[datetime] = None


# Interview Response
class InterviewResponse(BaseModel):
    id: str
    job_role: str
    difficulty: str
    status: str
    overall_score: float
    total_questions: int
    created_at: str