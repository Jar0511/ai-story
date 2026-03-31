from abc import ABC, abstractmethod
from dataclasses import dataclass

from app.models.enums import ApiProvider


@dataclass(frozen=True)
class ProviderModel:
    id: str
    display_name: str
    description: str


@dataclass(frozen=True)
class ProviderValidationResult:
    is_valid: bool
    detail: str
    status_code: int | None = None


@dataclass(frozen=True)
class ProviderGenerateResult:
    text: str


class BaseProviderAdapter(ABC):
    provider: ApiProvider
    display_name: str
    models: tuple[ProviderModel, ...]

    @abstractmethod
    async def validate_api_key(self, api_key: str) -> ProviderValidationResult:
        raise NotImplementedError

    @abstractmethod
    async def generate(
        self,
        *,
        api_key: str,
        model: str,
        system_prompt: str,
        user_prompt: str,
        max_output_tokens: int,
    ) -> ProviderGenerateResult:
        raise NotImplementedError

    @abstractmethod
    async def summarize(
        self,
        *,
        api_key: str,
        model: str,
        system_prompt: str,
        user_prompt: str,
        max_output_tokens: int,
    ) -> ProviderGenerateResult:
        raise NotImplementedError
