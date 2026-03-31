from app.models.enums import ApiProvider
from app.providers.anthropic import AnthropicProviderAdapter
from app.providers.base import BaseProviderAdapter
from app.providers.google import GoogleProviderAdapter
from app.providers.openai import OpenAIProviderAdapter

PROVIDER_ADAPTERS: dict[ApiProvider, BaseProviderAdapter] = {
    ApiProvider.OPENAI: OpenAIProviderAdapter(),
    ApiProvider.ANTHROPIC: AnthropicProviderAdapter(),
    ApiProvider.GOOGLE: GoogleProviderAdapter(),
}


def get_provider_adapter(provider: ApiProvider) -> BaseProviderAdapter:
    return PROVIDER_ADAPTERS[provider]
