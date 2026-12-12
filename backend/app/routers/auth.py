from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.routers.dependencies import get_current_user
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse, UserResponse
from app.services.auth_service import AuthService, EmailAlreadyRegistered, InvalidCredentials

router = APIRouter(prefix="/api/auth", tags=["auth"])


def get_auth_service(session: Session = Depends(get_db)) -> AuthService:
    return AuthService(UserRepository(session))


@router.post("/register", response_model=UserResponse, status_code=201)
def register(data: RegisterRequest, service: AuthService = Depends(get_auth_service)):
    try:
        return service.register(data.name, data.email, data.password)
    except EmailAlreadyRegistered:
        raise HTTPException(409, "Email is already registered")


@router.post("/login", response_model=TokenResponse)
def login(data: LoginRequest, service: AuthService = Depends(get_auth_service)):
    try:
        return TokenResponse(access_token=service.login(data.email, data.password))
    except InvalidCredentials:
        raise HTTPException(401, "Invalid email or password")


@router.get("/me", response_model=UserResponse)
def me(user: User = Depends(get_current_user)):
    return user
