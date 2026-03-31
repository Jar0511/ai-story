import json
import logging
from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.models.character import Character
from app.models.enums import StoryBlockType
from app.models.story import Story, StoryBlock
from app.providers import get_provider_adapter
from app.schemas.stories import (
    StoryBlockCreateRequest,
    StoryBlockResponse,
    StoryDetailResponse,
    StoryGenerateRequest,
    StoryListItemResponse,
    StoryRegenerateRequest,
    StorySuggestionRequest,
    StorySuggestionResponse,
    StoryUpsertRequest,
)
from app.services.api_keys import get_decrypted_provider_key, list_registered_provider_models
from app.core.config import get_settings

settings = get_settings()
logger = logging.getLogger(__name__)


def _serialize_story_detail(story: Story) -> StoryDetailResponse:
    return StoryDetailResponse(
        id=story.id,
        title=story.title,
        character_id=story.character_id,
        character_name=story.character.name,
        model_provider=story.model_provider,
        model_name=story.model_name,
        story_prompt=story.story_prompt,
        created_at=story.created_at,
        updated_at=story.updated_at,
    )


async def _get_character_or_404(session: AsyncSession, character_id: int) -> Character:
    result = await session.execute(select(Character).where(Character.id == character_id))
    character = result.scalar_one_or_none()
    if character is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Selected character does not exist.",
        )
    return character


async def _validate_registered_model(
    session: AsyncSession,
    model_provider,
    model_name: str,
) -> None:
    registered = await list_registered_provider_models(session)
    allowed_models = {
        entry.provider: {model.id for model in entry.models}
        for entry in registered
    }

    if model_provider not in allowed_models:
        adapter = get_provider_adapter(model_provider)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"{adapter.display_name} provider does not have a valid registered API key.",
        )

    if model_name not in allowed_models[model_provider]:
        adapter = get_provider_adapter(model_provider)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Model '{model_name}' is not available for {adapter.display_name}.",
        )


async def _get_story_or_404(session: AsyncSession, story_id: int) -> Story:
    result = await session.execute(
        select(Story)
        .options(joinedload(Story.character))
        .where(Story.id == story_id)
    )
    story = result.scalar_one_or_none()
    if story is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Story not found.",
        )
    return story


async def list_stories(session: AsyncSession) -> list[StoryListItemResponse]:
    result = await session.execute(
        select(Story)
        .options(joinedload(Story.character))
        .order_by(Story.updated_at.desc(), Story.id.desc())
    )
    stories = result.scalars().all()
    return [
        StoryListItemResponse(
            id=story.id,
            title=story.title,
            character_id=story.character_id,
            character_name=story.character.name,
            model_provider=story.model_provider,
            model_name=story.model_name,
            updated_at=story.updated_at,
        )
        for story in stories
    ]


async def create_story(
    session: AsyncSession,
    payload: StoryUpsertRequest,
) -> StoryDetailResponse:
    await _get_character_or_404(session, payload.character_id)
    await _validate_registered_model(session, payload.model_provider, payload.model_name)

    story = Story(
        title=payload.title.strip(),
        character_id=payload.character_id,
        story_prompt=payload.story_prompt.strip(),
        model_provider=payload.model_provider,
        model_name=payload.model_name.strip(),
    )
    session.add(story)
    await session.commit()
    await session.refresh(story)
    story = await _get_story_or_404(session, story.id)
    return _serialize_story_detail(story)


async def get_story_detail(session: AsyncSession, story_id: int) -> StoryDetailResponse:
    story = await _get_story_or_404(session, story_id)
    return _serialize_story_detail(story)


async def update_story(
    session: AsyncSession,
    story_id: int,
    payload: StoryUpsertRequest,
) -> StoryDetailResponse:
    story = await _get_story_or_404(session, story_id)
    await _get_character_or_404(session, payload.character_id)
    await _validate_registered_model(session, payload.model_provider, payload.model_name)

    story.title = payload.title.strip()
    story.character_id = payload.character_id
    story.story_prompt = payload.story_prompt.strip()
    story.model_provider = payload.model_provider
    story.model_name = payload.model_name.strip()

    await session.commit()
    await session.refresh(story)
    story = await _get_story_or_404(session, story.id)
    return _serialize_story_detail(story)


async def delete_story(session: AsyncSession, story_id: int) -> None:
    story = await _get_story_or_404(session, story_id)
    await session.delete(story)
    await session.commit()


async def list_story_blocks(
    session: AsyncSession,
    story_id: int,
) -> list[StoryBlockResponse]:
    await _get_story_or_404(session, story_id)
    result = await session.execute(
        select(StoryBlock)
        .where(StoryBlock.story_id == story_id)
        .order_by(StoryBlock.order_index.asc(), StoryBlock.id.asc())
    )
    blocks = result.scalars().all()
    return [
        StoryBlockResponse(
            id=block.id,
            story_id=block.story_id,
            block_type=block.block_type,
            content=block.content,
            order_index=block.order_index,
            created_at=block.created_at,
            updated_at=block.updated_at,
        )
        for block in blocks
    ]


async def create_user_content_block(
    session: AsyncSession,
    story_id: int,
    payload: StoryBlockCreateRequest,
) -> StoryBlockResponse:
    await _get_story_or_404(session, story_id)

    result = await session.execute(
        select(func.max(StoryBlock.order_index)).where(StoryBlock.story_id == story_id)
    )
    max_order_index = result.scalar_one()
    next_order_index = 0 if max_order_index is None else int(max_order_index) + 1

    block = StoryBlock(
        story_id=story_id,
        block_type=StoryBlockType.USER_CONTENT,
        content=payload.content.strip(),
        order_index=next_order_index,
    )
    session.add(block)
    await session.flush()
    await _maybe_refresh_story_summary(session, story_id)
    await session.commit()
    await session.refresh(block)

    return StoryBlockResponse(
        id=block.id,
        story_id=block.story_id,
        block_type=block.block_type,
        content=block.content,
        order_index=block.order_index,
        created_at=block.created_at,
        updated_at=block.updated_at,
    )


async def _get_story_with_context_or_404(session: AsyncSession, story_id: int) -> Story:
    result = await session.execute(
        select(Story)
        .options(
            joinedload(Story.character),
            joinedload(Story.blocks),
        )
        .where(Story.id == story_id)
    )
    story = result.unique().scalar_one_or_none()
    if story is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Story not found.",
        )
    return story


def _serialize_block(block: StoryBlock) -> StoryBlockResponse:
    return StoryBlockResponse(
        id=block.id,
        story_id=block.story_id,
        block_type=block.block_type,
        content=block.content,
        order_index=block.order_index,
        created_at=block.created_at,
        updated_at=block.updated_at,
    )


def _get_sorted_confirmed_blocks(story: Story) -> list[StoryBlock]:
    return sorted(story.blocks, key=lambda item: (item.order_index, item.id))


def _get_unsummarized_blocks(story: Story) -> list[StoryBlock]:
    cursor = story.summary_block_cursor
    return [
        block
        for block in _get_sorted_confirmed_blocks(story)
        if cursor is None or block.order_index > cursor
    ]


def _render_recent_blocks(story: Story) -> str:
    recent_blocks = _get_sorted_confirmed_blocks(story)
    recent_blocks = recent_blocks[-settings.story_generation_max_context_blocks :]
    if not recent_blocks:
        return "No prior story blocks yet."

    label_map = {
        StoryBlockType.USER_CONTENT: "USER_CONTENT",
        StoryBlockType.USER_INSTRUCTION: "USER_INSTRUCTION",
        StoryBlockType.AI_CONTENT: "AI_CONTENT",
    }
    return "\n\n".join(
        f"[{label_map[block.block_type]} #{block.order_index}]\n{block.content}"
        for block in recent_blocks
    )


def _render_blocks_for_summary(blocks: list[StoryBlock]) -> str:
    if not blocks:
        return "No new confirmed blocks."

    label_map = {
        StoryBlockType.USER_CONTENT: "USER_CONTENT",
        StoryBlockType.USER_INSTRUCTION: "USER_INSTRUCTION",
        StoryBlockType.AI_CONTENT: "AI_CONTENT",
    }
    return "\n\n".join(
        f"[{label_map[block.block_type]} #{block.order_index}]\n{block.content}"
        for block in blocks
    )


def _build_prompt_layers(story: Story, generation_instruction: str | None) -> tuple[str, str]:
    layered_system_prompt = "\n\n".join(
        part
        for part in [
            settings.story_service_prompt.strip(),
            f"Character common prompt:\n{story.character.common_prompt.strip()}" if story.character.common_prompt else None,
            f"Story system prompt:\n{story.story_prompt.strip()}",
        ]
        if part
    )

    user_prompt_parts = [
        f"Character name: {story.character.name}",
        f"Story summary:\n{story.summary_text.strip()}" if story.summary_text else None,
        f"Recent confirmed blocks:\n{_render_recent_blocks(story)}",
        "Write only the next piece of story prose.",
    ]
    if generation_instruction:
        user_prompt_parts.append(f"Additional instruction:\n{generation_instruction.strip()}")

    return layered_system_prompt, "\n\n".join(user_prompt_parts)


def _build_summary_prompt(story: Story, blocks: list[StoryBlock]) -> tuple[str, str]:
    user_prompt_parts = [
        f"Story title: {story.title}",
        f"Character name: {story.character.name}",
        f"Character common prompt:\n{story.character.common_prompt.strip()}" if story.character.common_prompt else None,
        f"Story system prompt:\n{story.story_prompt.strip()}" if story.story_prompt else None,
        f"Existing summary:\n{story.summary_text.strip()}" if story.summary_text else "Existing summary:\nNone yet.",
        f"New confirmed blocks to merge:\n{_render_blocks_for_summary(blocks)}",
        "Rewrite the rolling internal summary so it fully replaces the previous one.",
    ]
    return settings.story_summary_prompt.strip(), "\n\n".join(
        part for part in user_prompt_parts if part
    )


def _build_suggestion_prompt(
    story: Story,
    *,
    keywords: str,
    include_context: bool,
) -> tuple[str, str]:
    system_prompt = "\n\n".join(
        [
            "You are a fiction ideation engine for a private writing workspace.",
            "Return exactly three concise suggestion strings as a JSON array.",
            "Do not include markdown, numbering, labels, commentary, or any text outside the JSON array.",
            "Each suggestion must be immediately usable as a creative prose direction or opening material.",
        ]
    )

    prompt_parts = [
        f"Character name: {story.character.name}",
        f"Character common prompt:\n{story.character.common_prompt.strip()}" if story.character.common_prompt else None,
        f"Story system prompt:\n{story.story_prompt.strip()}",
        f"Keywords:\n{keywords.strip()}",
    ]
    if include_context:
        prompt_parts.append(f"Recent confirmed blocks:\n{_render_recent_blocks(story)}")
        prompt_parts.append("Recommend three possible next developments.")
    else:
        prompt_parts.append("Recommend three possible opening materials for starting this story.")

    return system_prompt, "\n\n".join(part for part in prompt_parts if part)


def _parse_suggestions(raw_text: str) -> list[str]:
    text = raw_text.strip()
    start = text.find("[")
    end = text.rfind("]")
    candidate = text[start : end + 1] if start != -1 and end != -1 and end > start else text

    try:
        payload = json.loads(candidate)
    except json.JSONDecodeError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Suggestion response could not be parsed.",
        ) from exc

    if not isinstance(payload, list):
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Suggestion response format is invalid.",
        )

    suggestions = [str(item).strip() for item in payload if str(item).strip()]
    if len(suggestions) < 3:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Suggestion response did not contain three valid suggestions.",
        )

    return suggestions[:3]


async def _maybe_refresh_story_summary(session: AsyncSession, story_id: int) -> None:
    story = await _get_story_with_context_or_404(session, story_id)
    unsummarized_blocks = _get_unsummarized_blocks(story)

    if len(unsummarized_blocks) < settings.story_summary_trigger_block_count:
        return

    if story.model_provider is None or story.model_name is None:
        logger.warning("Skipping summary refresh for story %s because no model is configured.", story.id)
        return

    try:
        api_key = await get_decrypted_provider_key(session, story.model_provider)
        adapter = get_provider_adapter(story.model_provider)
        system_prompt, user_prompt = _build_summary_prompt(story, unsummarized_blocks)
        result = await adapter.summarize(
            api_key=api_key,
            model=story.model_name,
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            max_output_tokens=settings.story_summary_max_output_tokens,
        )
    except Exception:
        logger.exception("Failed to refresh summary for story %s.", story.id)
        return

    story.summary_text = result.text.strip()
    story.summary_block_cursor = unsummarized_blocks[-1].order_index
    await session.flush()


async def _invalidate_summary_if_needed(
    session: AsyncSession,
    story_id: int,
    changed_order_index: int,
) -> None:
    story = await _get_story_with_context_or_404(session, story_id)
    if story.summary_block_cursor is None or changed_order_index > story.summary_block_cursor:
        return

    story.summary_text = None
    story.summary_block_cursor = None
    await session.flush()


async def _create_instruction_block(
    session: AsyncSession,
    story_id: int,
    content: str,
) -> StoryBlock:
    result = await session.execute(
        select(func.max(StoryBlock.order_index)).where(StoryBlock.story_id == story_id)
    )
    max_order_index = result.scalar_one()
    next_order_index = 0 if max_order_index is None else int(max_order_index) + 1

    block = StoryBlock(
        story_id=story_id,
        block_type=StoryBlockType.USER_INSTRUCTION,
        content=content.strip(),
        order_index=next_order_index,
    )
    session.add(block)
    await session.flush()
    return block


async def _create_ai_block(
    session: AsyncSession,
    story_id: int,
    content: str,
) -> StoryBlock:
    result = await session.execute(
        select(func.max(StoryBlock.order_index)).where(StoryBlock.story_id == story_id)
    )
    max_order_index = result.scalar_one()
    next_order_index = 0 if max_order_index is None else int(max_order_index) + 1

    block = StoryBlock(
        story_id=story_id,
        block_type=StoryBlockType.AI_CONTENT,
        content=content.strip(),
        order_index=next_order_index,
    )
    session.add(block)
    await session.flush()
    return block


async def generate_story_continuation(
    session: AsyncSession,
    story_id: int,
    payload: StoryGenerateRequest,
) -> StoryBlockResponse:
    story = await _get_story_with_context_or_404(session, story_id)

    if payload.instruction and payload.instruction.strip():
        await _create_instruction_block(session, story.id, payload.instruction)
        await session.flush()
        story = await _get_story_with_context_or_404(session, story_id)

    api_key = await get_decrypted_provider_key(session, story.model_provider)
    system_prompt, user_prompt = _build_prompt_layers(story, payload.instruction)
    adapter = get_provider_adapter(story.model_provider)
    result = await adapter.generate(
        api_key=api_key,
        model=story.model_name,
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        max_output_tokens=settings.story_generation_max_output_tokens,
    )

    ai_block = await _create_ai_block(session, story.id, result.text)
    await _maybe_refresh_story_summary(session, story.id)
    await session.commit()
    await session.refresh(ai_block)
    return _serialize_block(ai_block)


async def regenerate_last_ai_block(
    session: AsyncSession,
    story_id: int,
    payload: StoryRegenerateRequest,
) -> StoryBlockResponse:
    story = await _get_story_with_context_or_404(session, story_id)
    latest_ai_block = next(
        (block for block in sorted(story.blocks, key=lambda item: (item.order_index, item.id), reverse=True) if block.block_type == StoryBlockType.AI_CONTENT),
        None,
    )
    if latest_ai_block is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="There is no previous AI block to regenerate.",
        )

    await _create_instruction_block(session, story.id, payload.feedback)
    await session.flush()
    story = await _get_story_with_context_or_404(session, story_id)

    api_key = await get_decrypted_provider_key(session, story.model_provider)
    system_prompt, user_prompt = _build_prompt_layers(
        story,
        f"Regenerate the most recent AI block using this feedback:\n{payload.feedback.strip()}",
    )
    adapter = get_provider_adapter(story.model_provider)
    result = await adapter.generate(
        api_key=api_key,
        model=story.model_name,
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        max_output_tokens=settings.story_generation_max_output_tokens,
    )

    latest_ai_block.content = result.text.strip()
    await _invalidate_summary_if_needed(session, story.id, latest_ai_block.order_index)
    await _maybe_refresh_story_summary(session, story.id)
    await session.commit()
    await session.refresh(latest_ai_block)
    return _serialize_block(latest_ai_block)


async def suggest_opening(
    session: AsyncSession,
    story_id: int,
    payload: StorySuggestionRequest,
) -> StorySuggestionResponse:
    story = await _get_story_with_context_or_404(session, story_id)
    api_key = await get_decrypted_provider_key(session, story.model_provider)
    system_prompt, user_prompt = _build_suggestion_prompt(
        story,
        keywords=payload.keywords,
        include_context=False,
    )
    adapter = get_provider_adapter(story.model_provider)
    result = await adapter.generate(
        api_key=api_key,
        model=story.model_name,
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        max_output_tokens=600,
    )
    return StorySuggestionResponse(suggestions=_parse_suggestions(result.text))


async def suggest_next(
    session: AsyncSession,
    story_id: int,
    payload: StorySuggestionRequest,
) -> StorySuggestionResponse:
    story = await _get_story_with_context_or_404(session, story_id)
    api_key = await get_decrypted_provider_key(session, story.model_provider)
    system_prompt, user_prompt = _build_suggestion_prompt(
        story,
        keywords=payload.keywords,
        include_context=True,
    )
    adapter = get_provider_adapter(story.model_provider)
    result = await adapter.generate(
        api_key=api_key,
        model=story.model_name,
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        max_output_tokens=600,
    )
    return StorySuggestionResponse(suggestions=_parse_suggestions(result.text))
