from __future__ import annotations

from typing import Literal, Union

import jwt
from fastapi import Depends, Header, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..core.config import settings
from ..db.session import get_db
from ..models.domain import User
from ..schemas.auth import AuthenticatedUser

oauth2_optional = OAuth2PasswordBearer(tokenUrl="/api/auth/token", auto_error=False)

LegalApiPrincipal = Union[AuthenticatedUser, Literal["service"]]


async def require_legal_api_access(
    x_voice_service_key: str | None = Header(None, alias="x-voice-service-key"),
    token: str | None = Depends(oauth2_optional),
    db: AsyncSession = Depends(get_db),
) -> LegalApiPrincipal:
    if settings.VOICE_LAYER_SERVICE_KEY and x_voice_service_key == settings.VOICE_LAYER_SERVICE_KEY:
        return "service"

    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Bearer token or valid x-voice-service-key required",
            headers={"WWW-Authenticate": "Bearer"},
        )

    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
        sub: str | None = payload.get("sub")  # type: ignore[assignment]
        if sub is None:
            raise credentials_exception
    except jwt.PyJWTError:
        raise credentials_exception

    result = await db.execute(select(User).where(User.email == sub))
    user = result.scalar_one_or_none()
    if user is None or not user.is_active:
        raise credentials_exception

    return AuthenticatedUser(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        is_superuser=user.is_superuser,
    )


def firm_namespace_for_legal(principal: LegalApiPrincipal, body_firm_id: str | None) -> str:
    if principal == "service":
        if body_firm_id:
            return f"firm-{body_firm_id}"
        return "public"
    return f"firm-{principal.id}"
