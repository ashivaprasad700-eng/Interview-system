from fastapi import (
    APIRouter,
    Depends,
    UploadFile,
    File,
    Form,
    HTTPException
)

from pydantic import BaseModel, Field
from typing import Optional, Literal

from app.services.interview_service import interview_service

from app.utils.auth import (
    get_current_user,
    verify_interview_owner
)

router = APIRouter(
    prefix="/api/v1/interview",
    tags=["Interview"]
)


class StartInterviewRequest(BaseModel):
    mode: str = "interview"
    job_role: Optional[str] = None
    branch: Optional[str] = None
    semester: Optional[str] = None
    subject: Optional[str] = None
    difficulty: Literal["easy", "medium", "hard"] = "medium"
    num_questions: int = Field(default=5, ge=3, le=15)


class SubmitAnswerRequest(BaseModel):
    interview_id: str
    question_number: int = Field(ge=1)
    answer: str = Field(..., min_length=1)
    coding_language: Optional[str] = None


@router.post("/start")
async def start_interview(
    request: StartInterviewRequest,
    user: dict = Depends(get_current_user)
):
    result = await interview_service.start_interview(
        user_id=user["user_id"],
        mode=request.mode,
        job_role=request.job_role,
        branch=request.branch,
        semester=request.semester,
        subject=request.subject,
        difficulty=request.difficulty,
        num_questions=request.num_questions
    )

    return {
        "message": "Session started!",
        "data": result
    }


@router.post("/answer")
async def submit_answer(
    request: SubmitAnswerRequest,
    user: dict = Depends(get_current_user)
):
    await verify_interview_owner(
        request.interview_id,
        user["user_id"]
    )

    result = await interview_service.submit_answer(
        interview_id=request.interview_id,
        question_number=request.question_number,
        answer=request.answer,
        coding_language=request.coding_language
    )

    return {
        "message": "Answer evaluated!",
        "data": result
    }


@router.post("/end")
async def end_interview(
    interview_id: str,
    user: dict = Depends(get_current_user)
):
    await verify_interview_owner(
        interview_id,
        user["user_id"]
    )

    result = await interview_service.end_interview(
        interview_id
    )

    return {
        "message": "Session completed!",
        "data": result
    }


@router.get("/history")
async def get_history(
    mode: Optional[str] = None,
    user: dict = Depends(get_current_user)
):
    interviews = await interview_service.get_interview_history(
        user["user_id"],
        mode=mode
    )

    return {
        "message": "History retrieved!",
        "data": interviews
    }


@router.get("/{interview_id}")
async def get_interview(
    interview_id: str,
    user: dict = Depends(get_current_user)
):
    await verify_interview_owner(
        interview_id,
        user["user_id"]
    )

    result = await interview_service.get_interview_details(
        interview_id
    )

    return {
        "message": "Details retrieved!",
        "data": result
    }


@router.post("/start-resume")
async def start_resume_interview(
    file: UploadFile = File(...),
    difficulty: Literal["easy", "medium", "hard"] = Form("medium"),
    num_questions: int = Form(5, ge=3, le=15),
    user: dict = Depends(get_current_user)
):
    filename = file.filename or ""

    if not filename.lower().endswith((".pdf", ".docx")):
        raise HTTPException(
            status_code=400,
            detail="Only PDF and DOCX files are supported"
        )

    max_size = 5 * 1024 * 1024
    file_bytes = await file.read(max_size + 1)

    if len(file_bytes) > max_size:
        raise HTTPException(
            status_code=413,
            detail="Resume must be smaller than 5 MB"
        )

    result = await interview_service.start_resume_interview(
        user_id=user["user_id"],
        file_bytes=file_bytes,
        filename=filename,
        difficulty=difficulty,
        num_questions=num_questions
    )

    return {
        "message": "Resume interview started!",
        "data": result
    }


@router.delete("/{interview_id}")
async def delete_interview(
    interview_id: str,
    user: dict = Depends(get_current_user)
):
    await verify_interview_owner(
        interview_id,
        user["user_id"]
    )

    result = await interview_service.delete_interview(
        interview_id
    )

    return {
        "message": "Deleted successfully!",
        "data": result
    }