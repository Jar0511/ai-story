from fastapi import HTTPException, Response, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.security import (
    generate_session_token,
    hash_password,
    hash_session_token,
    verify_password,
)
from app.models.auth_session import AuthSession
from app.models.user_profile import UserProfile

settings = get_settings()


async def count_user_profiles(session: AsyncSession) -> int:
    result = await session.execute(select(func.count()).select_from(UserProfile))
    return int(result.scalar_one())


async def get_single_user_profile(session: AsyncSession) -> UserProfile | None:
    result = await session.execute(select(UserProfile).limit(1))
    return result.scalar_one_or_none()


async def create_single_user_profile(
    session: AsyncSession,
    nickname: str,
    password: str,
) -> UserProfile:
    user = UserProfile(
        nickname=nickname.strip(),
        password_hash=hash_password(password),
    )
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return user


async def authenticate_user(session: AsyncSession, password: str) -> UserProfile | None:
    user = await get_single_user_profile(session)
    if user is None:
        return None

    if not verify_password(password, user.password_hash):
        return None

    return user


async def create_session(session: AsyncSession, user_id: int) -> str:
    session_token = generate_session_token()
    auth_session = AuthSession(
        user_profile_id=user_id,
        session_token_hash=hash_session_token(session_token),
    )
    session.add(auth_session)
    await session.commit()
    return session_token


async def get_current_user_from_session_token(
    session: AsyncSession,
    session_token: str,
) -> UserProfile | None:
    result = await session.execute(
        select(UserProfile)
        .join(AuthSession, AuthSession.user_profile_id == UserProfile.id)
        .where(AuthSession.session_token_hash == hash_session_token(session_token))
    )
    return result.scalar_one_or_none()


async def delete_session(session: AsyncSession, session_token: str) -> None:
    result = await session.execute(
        select(AuthSession).where(AuthSession.session_token_hash == hash_session_token(session_token))
    )
    auth_session = result.scalar_one_or_none()
    if auth_session is not None:
        await session.delete(auth_session)
        await session.commit()


async def update_user_nickname(
    session: AsyncSession,
    user: UserProfile,
    nickname: str,
) -> UserProfile:
    user.nickname = nickname.strip()
    await session.commit()
    await session.refresh(user)
    return user


async def update_user_password(
    session: AsyncSession,
    user: UserProfile,
    current_password: str,
    new_password: str,
) -> None:
    if not verify_password(current_password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect.",
        )

    user.password_hash = hash_password(new_password)
    await session.commit()


def set_session_cookie(response: Response, session_token: str) -> None:
    response.set_cookie(
        key=settings.session_cookie_name,
        value=session_token,
        httponly=True,
        samesite="lax",
        secure=settings.session_cookie_secure,
        path="/",
    )
