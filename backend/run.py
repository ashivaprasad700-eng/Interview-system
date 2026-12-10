import uvicorn
from app.config import settings

print("🚀 Starting AI Interview Simulator Backend...")
print(f"🌐 Host: {settings.HOST}")
print(f"🔌 Port: {settings.PORT}")
print(f"🐞 Debug: {settings.DEBUG}")

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level="debug"
    )