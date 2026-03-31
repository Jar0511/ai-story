from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.api.deps.auth import DbSession, require_current_user
from app.schemas.common import MessageResponse
from app.schemas.stories import (
    StoryBlockCreateRequest,
    StoryGenerateRequest,
    StoryRegenerateRequest,
    StorySuggestionRequest,
    StorySuggestionResponse,
    StoryBlockResponse,
    StoryDetailResponse,
    StoryListItemResponse,
    StoryUpsertRequest,
)
from app.services.stories import (
    create_story,
    create_user_content_block,
    delete_story,
    generate_story_continuation,
    get_story_detail,
    list_stories,
    list_story_blocks,
    regenerate_last_ai_block,
    suggest_next,
    suggest_opening,
    update_story,
)

router = APIRouter(prefix="/stories", tags=["stories"])
CurrentUser = Annotated[object, Depends(require_current_user)]


@router.get("", response_model=list[StoryListItemResponse])
async def get_stories(
    session: DbSession,
    _: CurrentUser,
) -> list[StoryListItemResponse]:
    return await list_stories(session)


@router.post("", response_model=StoryDetailResponse, status_code=status.HTTP_201_CREATED)
async def post_story(
    payload: StoryUpsertRequest,
    session: DbSession,
    _: CurrentUser,
) -> StoryDetailResponse:
    return await create_story(session, payload)


@router.get("/{story_id}", response_model=StoryDetailResponse)
async def get_story(
    story_id: int,
    session: DbSession,
    _: CurrentUser,
) -> StoryDetailResponse:
    return await get_story_detail(session, story_id)


@router.patch("/{story_id}", response_model=StoryDetailResponse)
async def patch_story(
    story_id: int,
    payload: StoryUpsertRequest,
    session: DbSession,
    _: CurrentUser,
) -> StoryDetailResponse:
    return await update_story(session, story_id, payload)


@router.delete("/{story_id}", response_model=MessageResponse)
async def remove_story(
    story_id: int,
    session: DbSession,
    _: CurrentUser,
) -> MessageResponse:
    await delete_story(session, story_id)
    return MessageResponse(message="Story deleted successfully.")


@router.get("/{story_id}/blocks", response_model=list[StoryBlockResponse])
async def get_story_blocks(
    story_id: int,
    session: DbSession,
    _: CurrentUser,
) -> list[StoryBlockResponse]:
    return await list_story_blocks(session, story_id)


@router.post("/{story_id}/blocks", response_model=StoryBlockResponse, status_code=status.HTTP_201_CREATED)
async def post_user_content_block(
    story_id: int,
    payload: StoryBlockCreateRequest,
    session: DbSession,
    _: CurrentUser,
) -> StoryBlockResponse:
    return await create_user_content_block(session, story_id, payload)


@router.post("/{story_id}/generate", response_model=StoryBlockResponse, status_code=status.HTTP_201_CREATED)
async def generate_story(
    story_id: int,
    payload: StoryGenerateRequest,
    session: DbSession,
    _: CurrentUser,
) -> StoryBlockResponse:
    return await generate_story_continuation(session, story_id, payload)


@router.post("/{story_id}/regenerate", response_model=StoryBlockResponse)
async def regenerate_story(
    story_id: int,
    payload: StoryRegenerateRequest,
    session: DbSession,
    _: CurrentUser,
) -> StoryBlockResponse:
    return await regenerate_last_ai_block(session, story_id, payload)


@router.post("/{story_id}/suggest-opening", response_model=StorySuggestionResponse)
async def suggest_story_opening(
    story_id: int,
    payload: StorySuggestionRequest,
    session: DbSession,
    _: CurrentUser,
) -> StorySuggestionResponse:
    return await suggest_opening(session, story_id, payload)


@router.post("/{story_id}/suggest-next", response_model=StorySuggestionResponse)
async def suggest_story_next(
    story_id: int,
    payload: StorySuggestionRequest,
    session: DbSession,
    _: CurrentUser,
) -> StorySuggestionResponse:
    return await suggest_next(session, story_id, payload)
