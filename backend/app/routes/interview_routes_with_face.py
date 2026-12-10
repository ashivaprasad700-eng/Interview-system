from fastapi import APIRouter
from pydantic import BaseModel, Field
from app.services.interview_service import interview_service
from app.services.face_analysis import face_service
from typing import Optional

router = APIRouter(prefix="/api/v1/interview", tags=["Interview"])


class StartInterviewRequest(BaseModel):
    job_role: str
    difficulty: str = "medium"
    num_questions: int = Field(default=5, ge=3, le=15)


class SubmitAnswerRequest(BaseModel):
    interview_id: str
    question_number: int
    answer: str = Field(..., min_length=10)
    face_image: Optional[str] = None  # ← NEW: Optional face image


router = APIRouter(prefix="/api/v1/interview", tags=["Interview"])


@router.post("/start")
async def start_interview(request: StartInterviewRequest):
    """Start a new interview"""
    try:
        result = await interview_service.start_interview(
            user_id="1",
            job_role=request.job_role,
            difficulty=request.difficulty,
            num_questions=request.num_questions
        )
        return {
            "message": "Interview started! 🚀",
            "data": result
        }
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return {"error": str(e)}


@router.post("/answer")
async def submit_answer(request: SubmitAnswerRequest):
    """Submit answer with optional face image"""
    try:
        # Analyze face if image provided
        if request.face_image:
            print(f"📸 Analyzing face for interview {request.interview_id}")
            face_result = await face_service.analyze_base64_frame(request.face_image)
            
            if face_result.get("face_detected"):
                await face_service.save_analysis(request.interview_id, face_result)
                print(f"✅ Face analysis saved!")
        
        # Evaluate answer
        result = await interview_service.submit_answer(
            interview_id=request.interview_id,
            question_number=request.question_number,
            answer=request.answer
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
async def end_interview(interview_id: str):
    """End interview and get final score with face analysis"""
    try:
        # Get interview results
        result = await interview_service.end_interview(interview_id)
        
        # Get face analysis results
        face_data = await face_service.get_interview_face_data(interview_id)
        
        # Add face data to result
        result["face_analysis"] = face_data

        return {
            "message": "Interview completed! 🎉",
            "data": result
        }

    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return {"error": str(e)}


@router.get("/history")
async def get_history():
    """Get interview history"""
    try:
        interviews = await interview_service.get_interview_history("1")
        return {
            "message": "Interview history retrieved! 📋",
            "data": interviews
        }
    except Exception as e:
        import traceback
        traceback.print_exc()
        return {"error": str(e)}


@router.get("/{interview_id}")
async def get_interview(interview_id: str):
    """Get interview details with face analysis"""
    try:
        result = await interview_service.get_interview_details(interview_id)
        
        # Add face analysis
        face_data = await face_service.get_interview_face_data(interview_id)
        result["face_analysis"] = face_data

        return {
            "message": "Interview details retrieved! 📊",
            "data": result
        }
    except Exception as e:
        import traceback
        traceback.print_exc()
        return {"error": str(e)}