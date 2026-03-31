from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from app.api.deps.auth import DbSession, require_current_user
from app.models.enums import ApiProvider
from app.schemas.api_keys import (
    ApiKeyCatalogResponse,
    ApiKeyDeleteResponse,
    ApiKeyEntryResponse,
    ApiKeyUpsertRequest,
    ApiKeyValidationRequest,
    ApiKeyValidationResponse,
)
from app.services.api_keys import (
    delete_provider_key,
    list_provider_key_entries,
    list_registered_provider_models,
    upsert_provider_key,
    validate_provider_key,
)

router = APIRouter(prefix="/api-keys", tags=["api-keys"])
CurrentUser = Annotated[object, Depends(require_current_user)]


@router.get("", response_model=list[ApiKeyEntryResponse])
async def get_api_keys(
    session: DbSession,
    _: CurrentUser,
) -> list[ApiKeyEntryResponse]:
    return await list_provider_key_entries(session)


@router.get("/models", response_model=ApiKeyCatalogResponse)
async def get_registered_provider_models(
    session: DbSession,
    _: CurrentUser,
) -> ApiKeyCatalogResponse:
    return ApiKeyCatalogResponse(
        providers=await list_registered_provider_models(session),
    )


@router.put("/{provider}", response_model=ApiKeyEntryResponse)
async def save_api_key(
    provider: ApiProvider,
    payload: ApiKeyUpsertRequest,
    session: DbSession,
    _: CurrentUser,
) -> ApiKeyEntryResponse:
    return await upsert_provider_key(session, provider, payload.api_key)


@router.post("/{provider}/validate", response_model=ApiKeyValidationResponse)
async def validate_api_key(
    provider: ApiProvider,
    payload: ApiKeyValidationRequest,
    session: DbSession,
    _: CurrentUser,
) -> ApiKeyValidationResponse:
    return await validate_provider_key(
        session=session,
        provider=provider,
        raw_api_key=payload.api_key,
    )


@router.delete("/{provider}", response_model=ApiKeyDeleteResponse)
async def delete_api_key(
    provider: ApiProvider,
    session: DbSession,
    _: CurrentUser,
) -> ApiKeyDeleteResponse:
    deleted = await delete_provider_key(session, provider)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No API key is registered for this provider.",
        )

    return ApiKeyDeleteResponse(message="API key deleted successfully.")
