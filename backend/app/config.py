import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    APP_NAME: str = os.getenv("APP_NAME", "AI Interviewer")
    APP_VERSION: str = os.getenv("APP_VERSION", "1.0.0")
    DEBUG: bool = os.getenv("DEBUG", "True") == "True"
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", 8000))

    JWT_SECRET: str = os.getenv("JWT_SECRET", "")
    JWT_ALGORITHM: str = os.getenv("JWT_ALGORITHM", "HS256")
    JWT_EXPIRATION_MINUTES: int = int(os.getenv("JWT_EXPIRATION_MINUTES", 1440))

    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    GOOGLE_GEMINI_API_KEY: str = os.getenv("GOOGLE_GEMINI_API_KEY", "")
    AI_PROVIDER: str = os.getenv("AI_PROVIDER", "gemini")

    JUDGE0_API_URL: str = os.getenv("JUDGE0_API_URL", "")
    JUDGE0_API_KEY: str = os.getenv("JUDGE0_API_KEY", "")


settings = Settings()
if len(settings.JWT_SECRET) < 32:
    raise RuntimeError(
        "Set a secure JWT_SECRET in the .env file"
    )
print(f"🔐 JWT_SECRET loaded: {settings.JWT_SECRET[:10]}...")
print(f"🔐 JWT_ALGORITHM: {settings.JWT_ALGORITHM}")