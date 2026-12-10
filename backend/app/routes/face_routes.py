from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from app.services.face_analysis import face_service

from app.utils.auth import (
    get_current_user,
    verify_interview_owner
)

router = APIRouter(
    prefix="/api/v1/face",
    tags=["Face Analysis"]
)


class FaceFrameRequest(BaseModel):
    interview_id: str
    image: str = Field(
        ...,
        min_length=1,
        max_length=2000000
    )


@router.post("/analyze")
async def analyze_face_frame(
    request: FaceFrameRequest,
    user: dict = Depends(get_current_user)
):
    await verify_interview_owner(
        request.interview_id,
        user["user_id"]
    )

    result = await face_service.analyze_base64_frame(
        request.image
    )

    if result.get("face_detected"):
        await face_service.save_analysis(
            request.interview_id,
            result
        )

    return {
        "message": "Frame analyzed!",
        "data": result
    }


@router.get("/results/{interview_id}")
async def get_face_results(
    interview_id: str,
    user: dict = Depends(get_current_user)
):
    await verify_interview_owner(
        interview_id,
        user["user_id"]
    )

    results = await face_service.get_interview_face_data(
        interview_id
    )

    return {
        "message": "Results retrieved!",
        "data": results
    }