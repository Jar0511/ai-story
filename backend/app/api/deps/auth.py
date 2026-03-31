from typing import Annotated

from fastapi import Cookie, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.db import get_db_session
from app.models.user_profile import UserProfile
from app.services.auth import get_current_user_from_session_token

DbSession = Annotated[AsyncSession, Depends(get_db_session)]
settings = get_settings()
SessionCookie = Annotated[str | None, Cookie(alias=settings.session_cookie_name)]


async def require_current_user(
    session: DbSession,
    session_token: SessionCookie = None,
) -> UserProfile:
    if not session_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required.",
        )

    user = await get_current_user_from_session_token(session, session_token)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired session.",
        )

    return user


async def get_optional_current_user(
    session: DbSession,
    session_token: SessionCookie = None,
) -> UserProfile | None:
    if not session_token:
        return None

    return await get_current_user_from_session_token(session, session_token)
