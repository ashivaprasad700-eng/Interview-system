from fastapi import APIRouter
from pydantic import BaseModel
from app.services.face_analysis import face_service
import traceback

router = APIRouter(prefix="/api/v1/face", tags=["Face Analysis"])


class FaceFrameRequest(BaseModel):
    interview_id: str
    image: str


@router.post("/analyze")
async def analyze_face_frame(request: FaceFrameRequest):
    """Analyze a single face frame"""
    try:
        print(f"📸 Received image for interview {request.interview_id}")
        print(f"📏 Image length: {len(request.image)} chars")

        result = await face_service.analyze_base64_frame(request.image)

        if result.get("face_detected"):
            await face_service.save_analysis(request.interview_id, result)

        return {
            "message": "Frame analyzed! 🎭",
            "data": result
        }

    except Exception as e:
        print(f"❌ Error: {e}")
        traceback.print_exc()
        return {
            "message": "Error analyzing frame",
            "error": str(e)
        }


@router.get("/results/{interview_id}")
async def get_face_results(interview_id: str):
    """Get face analysis results"""
    try:
        results = await face_service.get_interview_face_data(interview_id)
        return {
            "message": "Face analysis results! 📊",
            "data": results
        }
    except Exception as e:
        return {"error": str(e)}