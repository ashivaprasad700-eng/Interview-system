from datetime import datetime, timedelta
from jose import JWTError, jwt
from fastapi import HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import hashlib

JWT_SECRET = "my_super_secret_key_12345"
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_MINUTES = 1440

# Use HTTPBearer for automatic handling
security = HTTPBearer()


def hash_password(password: str) -> str:
    """Hash password using SHA256"""
    salted = password + JWT_SECRET
    return hashlib.sha256(salted.encode()).hexdigest()


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify password"""
    salted = plain_password + JWT_SECRET
    return hashlib.sha256(salted.encode()).hexdigest() == hashed_password


def create_access_token(data: dict) -> str:
    """Create JWT access token"""
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=JWT_EXPIRATION_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, JWT_SECRET, algorithm=JWT_ALGORITHM)
    print(f"✅ Token created: {encoded_jwt[:50]}...")
    return encoded_jwt


def decode_access_token(token: str) -> dict:
    """Decode JWT access token"""
    try:
        print(f"🔍 Decoding token: {token[:50]}...")
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        print(f"✅ Token decoded successfully")
        return payload
    except JWTError as e:
        print(f"❌ JWT Error: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        )


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> dict:
    """Get current authenticated user from JWT token"""
    print(f"🔍 Credentials received")
    
    token = credentials.credentials
    print(f"🔍 Extracted token: {token[:50]}...")
    
    payload = decode_access_token(token)

    user_id = payload.get("user_id")
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload"
        )

    print(f"✅ User authenticated: {user_id}")
    return {"user_id": user_id, "email": payload.get("email")}