from datetime import UTC, datetime

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.crypto import decrypt_api_key, encrypt_api_key
from app.models.api_provider_key import ApiProviderKey
from app.models.enums import ApiProvider
from app.providers import get_provider_adapter
from app.schemas.api_keys import (
    ApiKeyEntryResponse,
    ApiKeyValidationResponse,
    ProviderModelResponse,
    RegisteredProviderModelsEntry,
)


def _serialize_models(provider: ApiProvider, enabled: bool) -> list[ProviderModelResponse]:
    if not enabled:
        return []

    adapter = get_provider_adapter(provider)
    return [
        ProviderModelResponse(
            id=model.id,
            display_name=model.display_name,
            description=model.description,
        )
        for model in adapter.models
    ]


async def _get_provider_key_record(
    session: AsyncSession,
    provider: ApiProvider,
) -> ApiProviderKey | None:
    result = await session.execute(
        select(ApiProviderKey).where(ApiProviderKey.provider == provider)
    )
    return result.scalar_one_or_none()


async def list_provider_key_entries(session: AsyncSession) -> list[ApiKeyEntryResponse]:
    result = await session.execute(select(ApiProviderKey))
    records = {record.provider: record for record in result.scalars().all()}

    entries: list[ApiKeyEntryResponse] = []
    for provider in ApiProvider:
        adapter = get_provider_adapter(provider)
        record = records.get(provider)
        has_key = record is not None
        models_enabled = bool(record and record.is_valid)
        entries.append(
            ApiKeyEntryResponse(
                provider=provider,
                display_name=adapter.display_name,
                has_key=has_key,
                is_valid=bool(record.is_valid) if record else False,
                last_validated_at=record.last_validated_at if record else None,
                models=_serialize_models(provider, models_enabled),
            )
        )

    return entries


async def list_registered_provider_models(
    session: AsyncSession,
) -> list[RegisteredProviderModelsEntry]:
    entries = await list_provider_key_entries(session)
    return [
        RegisteredProviderModelsEntry(
            provider=entry.provider,
            display_name=entry.display_name,
            models=entry.models,
        )
        for entry in entries
        if entry.has_key and entry.is_valid
    ]


async def upsert_provider_key(
    session: AsyncSession,
    provider: ApiProvider,
    raw_api_key: str,
) -> ApiKeyEntryResponse:
    validation = await validate_provider_key(session, provider, raw_api_key)
    if not validation.is_valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=validation.detail,
        )

    record = await _get_provider_key_record(session, provider)
    encrypted_key = encrypt_api_key(raw_api_key)
    now = datetime.now(UTC)

    if record is None:
        record = ApiProviderKey(
            provider=provider,
            encrypted_key=encrypted_key,
            is_valid=True,
            last_validated_at=now,
        )
        session.add(record)
    else:
        record.encrypted_key = encrypted_key
        record.is_valid = True
        record.last_validated_at = now

    await session.commit()
    await session.refresh(record)

    adapter = get_provider_adapter(provider)
    return ApiKeyEntryResponse(
        provider=provider,
        display_name=adapter.display_name,
        has_key=True,
        is_valid=True,
        last_validated_at=record.last_validated_at,
        models=_serialize_models(provider, True),
    )


async def validate_provider_key(
    session: AsyncSession,
    provider: ApiProvider,
    raw_api_key: str | None = None,
) -> ApiKeyValidationResponse:
    record = await _get_provider_key_record(session, provider)
    key_to_validate = raw_api_key

    if key_to_validate is None:
        if record is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No API key is registered for this provider.",
            )
        key_to_validate = decrypt_api_key(record.encrypted_key)

    adapter = get_provider_adapter(provider)
    result = await adapter.validate_api_key(key_to_validate)

    if record is not None and raw_api_key is None:
        record.is_valid = result.is_valid
        record.last_validated_at = datetime.now(UTC)
        await session.commit()

    return ApiKeyValidationResponse(
        provider=provider,
        display_name=adapter.display_name,
        is_valid=result.is_valid,
        detail=result.detail,
        models=_serialize_models(provider, result.is_valid),
    )


async def delete_provider_key(session: AsyncSession, provider: ApiProvider) -> bool:
    record = await _get_provider_key_record(session, provider)
    if record is None:
        return False

    await session.delete(record)
    await session.commit()
    return True


async def get_decrypted_provider_key(
    session: AsyncSession,
    provider: ApiProvider,
) -> str:
    record = await _get_provider_key_record(session, provider)
    if record is None or not record.is_valid:
        adapter = get_provider_adapter(provider)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"{adapter.display_name} provider does not have a valid registered API key.",
        )

    return decrypt_api_key(record.encrypted_key)
