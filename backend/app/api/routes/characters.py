from typing import Annotated

from fastapi import APIRouter, Depends, File, UploadFile, status
from fastapi.responses import JSONResponse

from app.api.deps.auth import DbSession, require_current_user
from app.schemas.characters import (
    CharacterDeleteResponse,
    CharacterDetailResponse,
    CharacterExportEnvelope,
    CharacterImportResponse,
    CharacterListItemResponse,
    CharacterThumbnailUploadResponse,
    CharacterUpsertRequest,
)
from app.schemas.common import MessageResponse
from app.services.characters import (
    create_character,
    delete_character,
    export_character,
    get_character_detail,
    import_character_from_json,
    list_characters,
    save_character_thumbnail,
    update_character,
)

router = APIRouter(prefix="/characters", tags=["characters"])
CurrentUser = Annotated[object, Depends(require_current_user)]


@router.get("", response_model=list[CharacterListItemResponse])
async def get_characters(
    session: DbSession,
    _: CurrentUser,
) -> list[CharacterListItemResponse]:
    return await list_characters(session)


@router.post("", response_model=CharacterDetailResponse, status_code=status.HTTP_201_CREATED)
async def post_character(
    payload: CharacterUpsertRequest,
    session: DbSession,
    _: CurrentUser,
) -> CharacterDetailResponse:
    return await create_character(session, payload)


@router.post("/import", response_model=CharacterImportResponse, status_code=status.HTTP_201_CREATED)
async def import_character_profile(
    session: DbSession,
    _: CurrentUser,
    file: UploadFile = File(...),
) -> CharacterImportResponse:
    return await import_character_from_json(session, file)


@router.get("/{character_id}", response_model=CharacterDetailResponse)
async def get_character(
    character_id: int,
    session: DbSession,
    _: CurrentUser,
) -> CharacterDetailResponse:
    return await get_character_detail(session, character_id)


@router.patch("/{character_id}", response_model=CharacterDetailResponse)
async def patch_character(
    character_id: int,
    payload: CharacterUpsertRequest,
    session: DbSession,
    _: CurrentUser,
) -> CharacterDetailResponse:
    return await update_character(session, character_id, payload)


@router.delete("/{character_id}", response_model=CharacterDeleteResponse)
async def remove_character(
    character_id: int,
    session: DbSession,
    _: CurrentUser,
) -> CharacterDeleteResponse:
    return await delete_character(session, character_id)


@router.post("/{character_id}/thumbnail", response_model=CharacterThumbnailUploadResponse)
async def upload_character_thumbnail(
    character_id: int,
    session: DbSession,
    _: CurrentUser,
    file: UploadFile = File(...),
) -> CharacterThumbnailUploadResponse:
    return await save_character_thumbnail(session, character_id, file)


@router.get("/{character_id}/export", response_model=CharacterExportEnvelope)
async def export_character_profile(
    character_id: int,
    session: DbSession,
    _: CurrentUser,
) -> JSONResponse:
    exported = await export_character(session, character_id)
    return JSONResponse(
        content=exported.model_dump(mode="json"),
        headers={
            "Content-Disposition": f'attachment; filename="character-{character_id}.json"',
        },
    )
