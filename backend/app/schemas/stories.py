from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import ApiProvider
from app.models.enums import StoryBlockType


class StoryUpsertRequest(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    character_id: int = Field(gt=0)
    model_provider: ApiProvider
    model_name: str = Field(min_length=1, max_length=100)
    story_prompt: str = Field(min_length=1)


class StoryListItemResponse(BaseModel):
    id: int
    title: str
    character_id: int
    character_name: str
    model_provider: ApiProvider
    model_name: str
    updated_at: datetime


class StoryDetailResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    character_id: int
    character_name: str
    model_provider: ApiProvider
    model_name: str
    story_prompt: str
    created_at: datetime
    updated_at: datetime


class StoryBlockResponse(BaseModel):
    id: int
    story_id: int
    block_type: StoryBlockType
    content: str
    order_index: int
    created_at: datetime
    updated_at: datetime


class StoryBlockCreateRequest(BaseModel):
    content: str = Field(min_length=1)


class StoryGenerateRequest(BaseModel):
    instruction: str | None = None


class StoryRegenerateRequest(BaseModel):
    feedback: str = Field(min_length=1)


class StorySuggestionRequest(BaseModel):
    keywords: str = Field(min_length=1)


class StorySuggestionResponse(BaseModel):
    suggestions: list[str]
