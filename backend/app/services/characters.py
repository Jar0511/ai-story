import json
from datetime import UTC, datetime
from pathlib import Path

from fastapi import HTTPException, UploadFile, status
from pydantic import ValidationError
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.files import (
    build_public_upload_path,
    generate_upload_filename,
    get_character_upload_dir,
    validate_image_upload,
)
from app.models.character import Character, CharacterCustomField
from app.models.story import Story
from app.schemas.characters import (
    CharacterDeleteResponse,
    CharacterDetailResponse,
    CharacterExportData,
    CharacterExportEnvelope,
    CharacterListItemResponse,
    CharacterImportResponse,
    CharacterThumbnailUploadResponse,
    CharacterUpsertRequest,
)


def _normalize_optional_text(value: str | None) -> str | None:
    if value is None:
        return None
    stripped = value.strip()
    return stripped or None


def _serialize_detail(character: Character) -> CharacterDetailResponse:
    return CharacterDetailResponse(
        id=character.id,
        name=character.name,
        age=character.age,
        gender=character.gender,
        appearance=character.appearance,
        personality=character.personality,
        social_background=character.social_background,
        notes=character.notes,
        thumbnail_path=character.thumbnail_path,
        common_prompt=character.common_prompt,
        created_at=character.created_at,
        updated_at=character.updated_at,
        custom_fields=[
            {
                "id": field.id,
                "field_name": field.field_name,
                "field_value": field.field_value,
                "sort_order": field.sort_order,
            }
            for field in sorted(character.custom_fields, key=lambda item: (item.sort_order, item.id))
        ],
    )


async def _get_character_or_404(session: AsyncSession, character_id: int) -> Character:
    result = await session.execute(
        select(Character)
        .options(selectinload(Character.custom_fields))
        .where(Character.id == character_id)
    )
    character = result.scalar_one_or_none()
    if character is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Character not found.",
        )
    return character


def _replace_custom_fields(character: Character, payload: CharacterUpsertRequest) -> None:
    character.custom_fields.clear()
    for item in sorted(payload.custom_fields, key=lambda field: field.sort_order):
        character.custom_fields.append(
            CharacterCustomField(
                field_name=item.field_name.strip(),
                field_value=item.field_value,
                sort_order=item.sort_order,
            )
        )


def _delete_thumbnail_file(thumbnail_path: str) -> None:
    relative_path = thumbnail_path.replace("/media/", "", 1)
    file_path = Path(get_character_upload_dir().parent) / relative_path
    if file_path.exists():
        file_path.unlink()


async def list_characters(session: AsyncSession) -> list[CharacterListItemResponse]:
    result = await session.execute(
        select(
            Character,
            func.count(CharacterCustomField.id).label("custom_field_count"),
        )
        .outerjoin(CharacterCustomField, CharacterCustomField.character_id == Character.id)
        .group_by(Character.id)
        .order_by(Character.updated_at.desc(), Character.id.desc())
    )

    return [
        CharacterListItemResponse(
            id=character.id,
            name=character.name,
            age=character.age,
            gender=character.gender,
            thumbnail_path=character.thumbnail_path,
            custom_field_count=int(custom_field_count),
            updated_at=character.updated_at,
        )
        for character, custom_field_count in result.all()
    ]


async def create_character(
    session: AsyncSession,
    payload: CharacterUpsertRequest,
) -> CharacterDetailResponse:
    character = Character(
        name=payload.name.strip(),
        age=payload.age,
        gender=_normalize_optional_text(payload.gender),
        appearance=_normalize_optional_text(payload.appearance),
        personality=_normalize_optional_text(payload.personality),
        social_background=_normalize_optional_text(payload.social_background),
        notes=_normalize_optional_text(payload.notes),
        common_prompt=_normalize_optional_text(payload.common_prompt),
    )
    _replace_custom_fields(character, payload)
    session.add(character)
    await session.commit()
    await session.refresh(character)
    character = await _get_character_or_404(session, character.id)
    return _serialize_detail(character)


async def get_character_detail(session: AsyncSession, character_id: int) -> CharacterDetailResponse:
    character = await _get_character_or_404(session, character_id)
    return _serialize_detail(character)


async def update_character(
    session: AsyncSession,
    character_id: int,
    payload: CharacterUpsertRequest,
) -> CharacterDetailResponse:
    character = await _get_character_or_404(session, character_id)
    character.name = payload.name.strip()
    character.age = payload.age
    character.gender = _normalize_optional_text(payload.gender)
    character.appearance = _normalize_optional_text(payload.appearance)
    character.personality = _normalize_optional_text(payload.personality)
    character.social_background = _normalize_optional_text(payload.social_background)
    character.notes = _normalize_optional_text(payload.notes)
    character.common_prompt = _normalize_optional_text(payload.common_prompt)
    _replace_custom_fields(character, payload)

    await session.commit()
    await session.refresh(character)
    character = await _get_character_or_404(session, character.id)
    return _serialize_detail(character)


async def delete_character(session: AsyncSession, character_id: int) -> CharacterDeleteResponse:
    character = await _get_character_or_404(session, character_id)
    thumbnail_path = character.thumbnail_path
    stories_result = await session.execute(select(Story).where(Story.character_id == character_id))
    linked_stories = stories_result.scalars().all()
    deleted_story_count = len(linked_stories)

    for story in linked_stories:
        await session.delete(story)

    await session.delete(character)
    await session.commit()

    if thumbnail_path:
        _delete_thumbnail_file(thumbnail_path)

    return CharacterDeleteResponse(
        message="Character deleted permanently. Linked stories were also deleted permanently.",
        deleted_story_count=deleted_story_count,
    )


async def save_character_thumbnail(
    session: AsyncSession,
    character_id: int,
    file: UploadFile,
) -> CharacterThumbnailUploadResponse:
    character = await _get_character_or_404(session, character_id)
    content, suffix = await validate_image_upload(file)
    filename = generate_upload_filename(suffix)
    upload_dir = get_character_upload_dir()
    file_path = upload_dir / filename
    file_path.write_bytes(content)

    if character.thumbnail_path:
        _delete_thumbnail_file(character.thumbnail_path)

    character.thumbnail_path = build_public_upload_path(filename)
    await session.commit()

    return CharacterThumbnailUploadResponse(
        character_id=character.id,
        thumbnail_path=character.thumbnail_path,
    )


async def export_character(
    session: AsyncSession,
    character_id: int,
) -> CharacterExportEnvelope:
    character = await _get_character_or_404(session, character_id)
    return CharacterExportEnvelope(
        exported_at=datetime.now(UTC),
        character=CharacterExportData(
            name=character.name,
            age=character.age,
            gender=character.gender,
            appearance=character.appearance,
            personality=character.personality,
            social_background=character.social_background,
            notes=character.notes,
            common_prompt=character.common_prompt,
            custom_fields=[
                {
                    "field_name": field.field_name,
                    "field_value": field.field_value,
                    "sort_order": field.sort_order,
                }
                for field in sorted(character.custom_fields, key=lambda item: (item.sort_order, item.id))
            ],
        ),
    )


async def import_character_from_json(
    session: AsyncSession,
    file: UploadFile,
) -> CharacterImportResponse:
    if file.content_type not in {"application/json", "text/json", "application/octet-stream", None}:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Import file must be a JSON file.",
        )

    raw_content = await file.read()
    if not raw_content:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Import file is empty.",
        )

    try:
        payload = json.loads(raw_content.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Import file is not valid UTF-8 JSON.",
        )

    try:
        envelope = CharacterExportEnvelope.model_validate(payload)
    except ValidationError as exc:
        errors = "; ".join(
            f"{'.'.join(str(part) for part in error['loc'])}: {error['msg']}"
            for error in exc.errors()
        )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Character import validation failed. {errors}",
        )

    if envelope.format != "ai-story-character":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported import format.",
        )

    if envelope.version != 1:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported import version: {envelope.version}.",
        )

    imported_character = await create_character(
        session,
        CharacterUpsertRequest(
            name=envelope.character.name,
            age=envelope.character.age,
            gender=envelope.character.gender,
            appearance=envelope.character.appearance,
            personality=envelope.character.personality,
            social_background=envelope.character.social_background,
            notes=envelope.character.notes,
            common_prompt=envelope.character.common_prompt,
            custom_fields=[
                {
                    "field_name": field.field_name,
                    "field_value": field.field_value,
                    "sort_order": field.sort_order,
                }
                for field in envelope.character.custom_fields
            ],
        ),
    )

    return CharacterImportResponse(
        message="Character imported successfully as a new record.",
        character=imported_character,
    )
