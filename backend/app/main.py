from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes.auth_routes import router as auth_router
from app.routes.interview_routes import router as interview_router
from app.routes.face_routes import router as face_router
from app.database import database

app = FastAPI(title="AI Interview Simulator API")

origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(interview_router)
app.include_router(face_router)


@app.on_event("startup")
async def startup():
    await database.connect()
    print("🚀 App startup complete")


@app.on_event("shutdown")
async def shutdown():
    await database.disconnect()
    print("🛑 App shutdown complete")


@app.get("/")
async def root():
    return {"message": "AI Interview Simulator API is running"}