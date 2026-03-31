from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class CharacterCustomFieldInput(BaseModel):
    field_name: str = Field(min_length=1, max_length=100)
    field_value: str = Field(min_length=1)
    sort_order: int = 0


class CharacterUpsertRequest(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    age: int | None = Field(default=None, ge=0, le=300)
    gender: str | None = Field(default=None, max_length=50)
    appearance: str | None = None
    personality: str | None = None
    social_background: str | None = None
    notes: str | None = None
    common_prompt: str | None = None
    custom_fields: list[CharacterCustomFieldInput] = []


class CharacterCustomFieldResponse(BaseModel):
    id: int
    field_name: str
    field_value: str
    sort_order: int


class CharacterListItemResponse(BaseModel):
    id: int
    name: str
    age: int | None
    gender: str | None
    thumbnail_path: str | None
    custom_field_count: int
    updated_at: datetime


class CharacterDetailResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    age: int | None
    gender: str | None
    appearance: str | None
    personality: str | None
    social_background: str | None
    notes: str | None
    thumbnail_path: str | None
    common_prompt: str | None
    created_at: datetime
    updated_at: datetime
    custom_fields: list[CharacterCustomFieldResponse]


class CharacterThumbnailUploadResponse(BaseModel):
    character_id: int
    thumbnail_path: str


class CharacterExportCustomField(BaseModel):
    field_name: str
    field_value: str
    sort_order: int


class CharacterExportData(BaseModel):
    name: str
    age: int | None = None
    gender: str | None = None
    appearance: str | None = None
    personality: str | None = None
    social_background: str | None = None
    notes: str | None = None
    common_prompt: str | None = None
    custom_fields: list[CharacterExportCustomField]


class CharacterExportEnvelope(BaseModel):
    format: str = "ai-story-character"
    version: int = 1
    exported_at: datetime
    character: CharacterExportData


class CharacterImportResponse(BaseModel):
    message: str
    character: CharacterDetailResponse


class CharacterDeleteResponse(BaseModel):
    message: str
    deleted_story_count: int
