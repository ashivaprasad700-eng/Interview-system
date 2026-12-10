from datetime import datetime, timedelta, timezone
from jose import JWTError, jwt
from fastapi import HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from argon2 import PasswordHasher
from argon2.exceptions import VerificationError, InvalidHashError

from app.config import settings
from app.database import database

security = HTTPBearer(auto_error=False)
password_hasher = PasswordHasher()


def hash_password(password: str) -> str:
    return password_hasher.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        return password_hasher.verify(
            hashed_password, plain_password
        )
    except (VerificationError, InvalidHashError):
        return False


def create_access_token(data: dict) -> str:
    to_encode = data.copy()

    expire = datetime.now(timezone.utc) + timedelta(
        minutes=settings.JWT_EXPIRATION_MINUTES
    )

    to_encode.update({"exp": expire})

    return jwt.encode(
        to_encode,
        settings.JWT_SECRET,
        algorithm=settings.JWT_ALGORITHM
    )


def decode_access_token(token: str) -> dict:
    try:
        return jwt.decode(
            token,
            settings.JWT_SECRET,
            algorithms=[settings.JWT_ALGORITHM],
            options={"require_exp": True}
        )

    except JWTError:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> dict:

    if credentials is None:
        raise HTTPException(
            status_code=401,
            detail="Authentication required"
        )

    payload = decode_access_token(credentials.credentials)
    user_id = payload.get("user_id")

    try:
        user_id = int(user_id)
    except (ValueError, TypeError):
        raise HTTPException(
            status_code=401,
            detail="Invalid user ID"
        )

    db = database.get_db()

    cursor = await db.execute(
        "SELECT id, email FROM users WHERE id = ?",
        (user_id,)
    )

    user = await cursor.fetchone()

    if not user:
        raise HTTPException(
            status_code=401,
            detail="User does not exist"
        )

    return {
        "user_id": str(user["id"]),
        "email": user["email"]
    }


async def verify_interview_owner(
    interview_id: str,
    user_id: str
):
    db = database.get_db()

    cursor = await db.execute(
        """
        SELECT id FROM interviews
        WHERE id = ? AND user_id = ?
        """,
        (interview_id, user_id)
    )

    interview = await cursor.fetchone()

    if not interview:
        raise HTTPException(
            status_code=404,
            detail="Interview not found"
        )