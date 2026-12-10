from fastapi import APIRouter, Request
from pydantic import BaseModel, Field
from typing import Optional
from app.services.interview_service import interview_service
from app.services.auth_service import auth_service
from fastapi import APIRouter, Request, UploadFile, File
router = APIRouter(prefix="/api/v1/interview", tags=["Interview"])


def get_user_id(request: Request) -> str:
    auth_header = request.headers.get("Authorization", "")
    if not auth_header:
        return "1"
    try:
        return auth_service.get_user_id_from_token(auth_header)
    except Exception:
        return "1"


class StartInterviewRequest(BaseModel):
    mode: str = "interview"
    job_role: Optional[str] = None
    branch: Optional[str] = None
    semester: Optional[str] = None
    subject: Optional[str] = None
    difficulty: str = "medium"
    num_questions: int = Field(default=5, ge=3, le=15)


class SubmitAnswerRequest(BaseModel):
    interview_id: str
    question_number: int
    answer: str = Field(..., min_length=1)
    coding_language: Optional[str] = None


@router.post("/start")
async def start_interview(request: StartInterviewRequest, req: Request):
    try:
        user_id = get_user_id(req)
        result = await interview_service.start_interview(
            user_id=user_id,
            mode=request.mode,
            job_role=request.job_role,
            branch=request.branch,
            semester=request.semester,
            subject=request.subject,
            difficulty=request.difficulty,
            num_questions=request.num_questions
        )
        return {
            "message": "Session started! 🚀",
            "data": result
        }
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return {"error": str(e)}


@router.post("/answer")
async def submit_answer(request: SubmitAnswerRequest, req: Request):
    try:
        result = await interview_service.submit_answer(
            interview_id=request.interview_id,
            question_number=request.question_number,
            answer=request.answer,
            coding_language=request.coding_language
        )
        return {
            "message": "Answer evaluated! ✅",
            "data": result
        }
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return {"error": str(e)}


@router.post("/end")
async def end_interview(interview_id: str, req: Request):
    try:
        result = await interview_service.end_interview(interview_id)
        return {
            "message": "Session completed! 🎉",
            "data": result
        }
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return {"error": str(e)}


@router.get("/history")
async def get_history(mode: Optional[str] = None, req: Request = None):
    try:
        user_id = get_user_id(req) if req else "1"
        interviews = await interview_service.get_interview_history(user_id, mode=mode)
        return {
            "message": "History retrieved! 📋",
            "data": interviews
        }
    except Exception as e:
        import traceback
        traceback.print_exc()
        return {
            "error": str(e),
            "data": []
        }


@router.get("/{interview_id}")
async def get_interview(interview_id: str):
    try:
        result = await interview_service.get_interview_details(interview_id)
        return {
            "message": "Details retrieved! 📊",
            "data": result
        }
    except Exception as e:
        import traceback
        traceback.print_exc()
        return {"error": str(e)}

@router.post("/start-resume")
async def start_resume_interview(
    req: Request,
    file: UploadFile = File(...),
    difficulty: str = "medium",
    num_questions: int = 5
):
    try:
        user_id = get_user_id(req)
        file_bytes = await file.read()
        filename = file.filename or "resume.pdf"

        result = await interview_service.start_resume_interview(
            user_id=user_id,
            file_bytes=file_bytes,
            filename=filename,
            difficulty=difficulty,
            num_questions=int(num_questions)
        )

        return {
            "message": "Resume interview started! 🚀",
            "data": result
        }
    except Exception as e:
        print(f"❌ Resume interview error: {e}")
        import traceback
        traceback.print_exc()
        return {"error": str(e)}
    
@router.delete("/{interview_id}")
async def delete_interview(interview_id: str):
    try:
        result = await interview_service.delete_interview(interview_id)
        return {
            "message": "Deleted successfully! 🗑️",
            "data": result
        }
    except Exception as e:
        print(f"❌ Delete Error: {e}")
        import traceback
        traceback.print_exc()
        return {"error": str(e)}