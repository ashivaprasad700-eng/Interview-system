from fastapi import APIRouter, HTTPException, status, Depends
from app.database import database
from app.models.user_model import UserRegister, UserLogin
from app.utils.auth import (
    hash_password,
    verify_password,
    create_access_token,
    get_current_user
)
import traceback

router = APIRouter(prefix="/api/v1/auth", tags=["Authentication"])


@router.post("/register")
async def register(user: UserRegister):
    """Register a new user"""

    try:
        db = database.get_db()
        print(f"📌 DB object: {db}")
        print(f"📌 Registering user: {user.name}, {user.email}")

        # Check if email already exists
        cursor = await db.execute(
            "SELECT * FROM users WHERE email = ?",
            (user.email,)
        )
        existing_user = await cursor.fetchone()
        print(f"📌 Existing user check done: {existing_user}")

        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )

        # Hash password
        hashed_password = hash_password(user.password)
        print(f"📌 Password hashed successfully")

        # Insert user
        cursor = await db.execute(
            "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
            (user.name, user.email, hashed_password)
        )
        await db.commit()
        print(f"📌 User inserted successfully")

        user_id = cursor.lastrowid
        print(f"📌 User ID: {user_id}")

        # Create JWT token
        token = create_access_token({
            "user_id": str(user_id),
            "email": user.email
        })
        print(f"📌 Token created successfully")

        return {
            "message": "Registration successful! ✅",
            "token": token,
            "user": {
                "id": str(user_id),
                "name": user.name,
                "email": user.email
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ ERROR: {str(e)}")
        print(f"❌ TRACEBACK: {traceback.format_exc()}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Server error: {str(e)}"
        )


@router.post("/login")
async def login(user: UserLogin):
    """Login user"""

    try:
        db = database.get_db()

        cursor = await db.execute(
            "SELECT * FROM users WHERE email = ?",
            (user.email,)
        )
        db_user = await cursor.fetchone()

        if not db_user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password"
            )

        user_dict = dict(db_user)

        if not verify_password(user.password, user_dict["password"]):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password"
            )

        token = create_access_token({
            "user_id": str(user_dict["id"]),
            "email": user_dict["email"]
        })

        return {
            "message": "Login successful! ✅",
            "token": token,
            "user": {
                "id": str(user_dict["id"]),
                "name": user_dict["name"],
                "email": user_dict["email"]
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ ERROR: {str(e)}")
        print(f"❌ TRACEBACK: {traceback.format_exc()}")
        raise HTTPException(
            status_code=500,
            detail=f"Server error: {str(e)}"
        )


@router.get("/profile")
async def get_profile(current_user: dict = Depends(get_current_user)):
    """Get current user profile"""

    try:
        db = database.get_db()

        cursor = await db.execute(
            "SELECT * FROM users WHERE id = ?",
            (int(current_user["user_id"]),)
        )
        user = await cursor.fetchone()

        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )

        user_dict = dict(user)

        return {
            "id": str(user_dict["id"]),
            "name": user_dict["name"],
            "email": user_dict["email"],
            "interviews_count": user_dict.get("interviews_count", 0),
            "average_score": user_dict.get("average_score", 0.0),
            "created_at": str(user_dict.get("created_at", ""))
        }

    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ ERROR: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Server error: {str(e)}"
        )