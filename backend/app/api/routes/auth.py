from __future__ import annotations

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel, EmailStr
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from ...core.security import create_access_token, get_password_hash, verify_password, get_current_user as get_current_user_dep
from ...db.session import get_db
from ...models.domain import LawFirm, User
from ...schemas.auth import Token


router = APIRouter(prefix="/auth", tags=["auth"])


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str
    firm_name: str
    practice_areas: Optional[List[str]] = None


class UserResponse(BaseModel):
    id: int
    email: EmailStr
    role: str = "lawyer"
    firm_id: int
    is_verified: bool = True


class RegisterResponse(BaseModel):
    user: UserResponse
    access_token: str
    refresh_token: Optional[str] = None


@router.post("/register", response_model=RegisterResponse, summary="Register new user and law firm")
async def register(
    request: RegisterRequest,
    db: AsyncSession = Depends(get_db),
) -> RegisterResponse:
    # Check if user already exists
    result = await db.execute(select(User).where(User.email == request.email))
    existing_user = result.scalar_one_or_none()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )

    # Create or get law firm
    result = await db.execute(select(LawFirm).where(LawFirm.name == request.firm_name))
    law_firm = result.scalar_one_or_none()
    
    if not law_firm:
        law_firm = LawFirm(
            name=request.firm_name,
            practice_areas=request.practice_areas or [],
        )
        db.add(law_firm)
        await db.flush()  # Get the ID

    # Create user
    user = User(
        email=request.email,
        hashed_password=get_password_hash(request.password),
        law_firm_id=law_firm.id,
        is_active=True,
        is_superuser=False,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)

    # Generate token
    token = create_access_token(subject=user.email)
    
    return RegisterResponse(
        user=UserResponse(
            id=user.id,
            email=user.email,
            role="lawyer",
            firm_id=law_firm.id,
            is_verified=True,
        ),
        access_token=token.access_token,
        refresh_token=None,  # TODO: Implement refresh tokens
    )


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class LoginResponse(BaseModel):
    user: UserResponse
    access_token: str
    refresh_token: Optional[str] = None


@router.post("/login", response_model=LoginResponse, summary="Login user")
async def login(
    request: LoginRequest,
    db: AsyncSession = Depends(get_db),
) -> LoginResponse:
    result = await db.execute(select(User).where(User.email == request.email))
    user = result.scalar_one_or_none()
    if user is None or not verify_password(request.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
        )

    token = create_access_token(subject=user.email)
    
    return LoginResponse(
        user=UserResponse(
            id=user.id,
            email=user.email,
            role="lawyer",
            firm_id=user.law_firm_id or 0,
            is_verified=True,
        ),
        access_token=token.access_token,
        refresh_token=None,  # TODO: Implement refresh tokens
    )


@router.get("/me", response_model=UserResponse, summary="Get current user")
async def get_current_user_info(
    user: AuthenticatedUser = Depends(get_current_user_dep),
    db: AsyncSession = Depends(get_db),
) -> UserResponse:
    result = await db.execute(select(User).where(User.email == user.email))
    db_user = result.scalar_one_or_none()
    if not db_user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    
    return UserResponse(
        id=db_user.id,
        email=db_user.email,
        role="lawyer",
        firm_id=db_user.law_firm_id or 0,
        is_verified=True,
    )


@router.post("/token", response_model=Token, summary="Obtain JWT access token (OAuth2)")
async def login_for_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db),
) -> Token:
    result = await db.execute(select(User).where(User.email == form_data.username))
    user = result.scalar_one_or_none()
    if user is None or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = create_access_token(subject=user.email)
    return token

