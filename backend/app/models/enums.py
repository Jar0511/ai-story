from enum import Enum


class ApiProvider(str, Enum):
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    GOOGLE = "google"


class StoryBlockType(str, Enum):
    USER_CONTENT = "user_content"
    USER_INSTRUCTION = "user_instruction"
    AI_CONTENT = "ai_content"
