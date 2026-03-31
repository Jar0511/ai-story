from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "AI Story Backend"
    environment: str = "development"
    database_url: str = "postgresql+asyncpg://ai_story_user:ai_story_password@db:5432/ai_story"
    upload_dir: str = "/app/storage/uploads"
    sqlalchemy_echo: bool = False
    session_cookie_name: str = "ai_story_session"
    session_cookie_secure: bool = False
    api_key_encryption_key: str = "MDEyMzQ1Njc4OWFiY2RlZjAxMjM0NTY3ODlhYmNkZWY="
    provider_validation_timeout_seconds: float = 10.0
    thumbnail_max_size_bytes: int = 5 * 1024 * 1024
    story_service_prompt: str = (
        "You are a fiction-writing engine for a private novel-writing workspace. "
        "Output only the next clean piece of creative prose. "
        "Do not include acknowledgements, explanations, bullet points, labels, or meta commentary. "
        "Do not say things like 'Okay', 'Understood', or 'Here is the continuation'. "
        "Return only the story text itself."
    )
    story_generation_max_context_blocks: int = 12
    story_generation_max_output_tokens: int = 1200
    story_summary_trigger_block_count: int = 6
    story_summary_max_output_tokens: int = 700
    story_summary_prompt: str = (
        "You maintain an internal rolling summary for a long-form fiction workspace. "
        "Update the summary using the previous summary and newly confirmed story blocks. "
        "Preserve key facts, current relationships, unresolved tensions, important scene outcomes, "
        "and the latest narrative state needed for future continuation. "
        "Output only plain summary text with no headings, bullets, labels, or meta commentary."
    )

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
