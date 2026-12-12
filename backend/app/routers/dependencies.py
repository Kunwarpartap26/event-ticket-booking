import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import decode_access_token
from app.models.user import User
from app.repositories.user_repository import UserRepository

bearer = HTTPBearer(auto_error=False)


def get_user_repository(session: Session = Depends(get_db)) -> UserRepository:
    return UserRepository(session)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    users: UserRepository = Depends(get_user_repository),
) -> User:
    unauthorized = HTTPException(401, "Not authenticated", {"WWW-Authenticate": "Bearer"})
    if not credentials:
        raise unauthorized
    try:
        user_id = int(decode_access_token(credentials.credentials)["sub"])
    except (jwt.InvalidTokenError, KeyError, ValueError):
        raise unauthorized
    user = users.get_by_id(user_id)
    if not user:
        raise unauthorized
    return user


def require_admin(user: User = Depends(get_current_user)) -> User:
    if user.role != "admin":
        raise HTTPException(403, "Admin access required")
    return user
