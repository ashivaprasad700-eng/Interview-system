import jwt
from app.config import settings


class AuthService:

    @staticmethod
    def get_user_id_from_token(token: str) -> str:
        try:
            if token.startswith("Bearer "):
                token = token.replace("Bearer ", "")

            payload = jwt.decode(
                token,
                settings.JWT_SECRET,
                algorithms=[settings.JWT_ALGORITHM]
            )

            user_id = payload.get("user_id") or payload.get("sub") or payload.get("id")

            if user_id:
                return str(user_id)

            raise Exception("No user_id found in token")

        except Exception as e:
            print(f"⚠️ Token decode error: {e}")
            raise Exception("Invalid or expired token")


auth_service = AuthService()