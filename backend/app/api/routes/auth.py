from typing import Annotated

from fastapi import APIRouter, Cookie, Depends, HTTPException, Response, status

from app.api.deps.auth import DbSession, get_optional_current_user, require_current_user
from app.core.config import get_settings
from app.models.user_profile import UserProfile
from app.schemas.auth import (
    AccountSetupRequest,
    AuthStateResponse,
    ChangeNicknameRequest,
    ChangePasswordRequest,
    LoginRequest,
    UserProfileResponse,
)
from app.schemas.common import MessageResponse
from app.services.auth import (
    authenticate_user,
    count_user_profiles,
    create_session,
    create_single_user_profile,
    delete_session,
    set_session_cookie,
    update_user_nickname,
    update_user_password,
)

router = APIRouter(prefix="/auth", tags=["auth"])
settings = get_settings()
CurrentUser = Annotated[UserProfile, Depends(require_current_user)]


@router.get("/state", response_model=AuthStateResponse)
async def auth_state(
    session: DbSession,
    current_user: Annotated[UserProfile | None, Depends(get_optional_current_user)],
) -> AuthStateResponse:
    user_count = await count_user_profiles(session)
    needs_setup = user_count == 0

    return AuthStateResponse(
        needs_setup=needs_setup,
        is_authenticated=current_user is not None,
        nickname=current_user.nickname if current_user else None,
    )


@router.post("/setup", response_model=UserProfileResponse, status_code=status.HTTP_201_CREATED)
async def setup_account(
    payload: AccountSetupRequest,
    response: Response,
    session: DbSession,
) -> UserProfileResponse:
    if await count_user_profiles(session) > 0:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Initial setup has already been completed.",
        )

    user = await create_single_user_profile(
        session=session,
        nickname=payload.nickname,
        password=payload.password,
    )
    session_token = await create_session(session, user.id)
    set_session_cookie(response, session_token)

    return UserProfileResponse.model_validate(user)


@router.post("/login", response_model=UserProfileResponse)
async def login(
    payload: LoginRequest,
    response: Response,
    session: DbSession,
) -> UserProfileResponse:
    if await count_user_profiles(session) == 0:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Initial setup is required before login.",
        )

    user = await authenticate_user(session, payload.password)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid password.",
        )

    session_token = await create_session(session, user.id)
    set_session_cookie(response, session_token)

    return UserProfileResponse.model_validate(user)


@router.post("/logout", response_model=MessageResponse)
async def logout(
    response: Response,
    session: DbSession,
    session_token: str | None = Cookie(default=None, alias=settings.session_cookie_name),
) -> MessageResponse:
    if session_token:
        await delete_session(session, session_token)

    response.delete_cookie(
        key=settings.session_cookie_name,
        httponly=True,
        samesite="lax",
        secure=settings.session_cookie_secure,
        path="/",
    )
    return MessageResponse(message="Logged out successfully.")


@router.get("/me", response_model=UserProfileResponse)
async def me(current_user: CurrentUser) -> UserProfileResponse:
    return UserProfileResponse.model_validate(current_user)


@router.patch("/nickname", response_model=UserProfileResponse)
async def change_nickname(
    payload: ChangeNicknameRequest,
    session: DbSession,
    current_user: CurrentUser,
) -> UserProfileResponse:
    user = await update_user_nickname(session, current_user, payload.nickname)
    return UserProfileResponse.model_validate(user)


@router.patch("/password", response_model=MessageResponse)
async def change_password(
    payload: ChangePasswordRequest,
    session: DbSession,
    current_user: CurrentUser,
) -> MessageResponse:
    await update_user_password(
        session=session,
        user=current_user,
        current_password=payload.current_password,
        new_password=payload.new_password,
    )
    return MessageResponse(message="Password updated successfully.")
