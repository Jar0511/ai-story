from datetime import datetime

from pydantic import BaseModel, Field

from app.models.enums import ApiProvider


class ProviderModelResponse(BaseModel):
    id: str
    display_name: str
    description: str


class ApiKeyEntryResponse(BaseModel):
    provider: ApiProvider
    display_name: str
    has_key: bool
    is_valid: bool
    last_validated_at: datetime | None
    models: list[ProviderModelResponse]


class ApiKeyUpsertRequest(BaseModel):
    api_key: str = Field(min_length=8, max_length=512)


class ApiKeyValidationRequest(BaseModel):
    api_key: str | None = Field(default=None, min_length=8, max_length=512)


class ApiKeyValidationResponse(BaseModel):
    provider: ApiProvider
    display_name: str
    is_valid: bool
    detail: str
    models: list[ProviderModelResponse]


class ApiKeyDeleteResponse(BaseModel):
    message: str


class RegisteredProviderModelsEntry(BaseModel):
    provider: ApiProvider
    display_name: str
    models: list[ProviderModelResponse]


class ApiKeyCatalogResponse(BaseModel):
    providers: list[RegisteredProviderModelsEntry]
