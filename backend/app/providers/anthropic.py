import httpx

from app.core.config import get_settings
from app.models.enums import ApiProvider
from app.providers.base import BaseProviderAdapter, ProviderGenerateResult, ProviderValidationResult
from app.providers.catalog import MODEL_CATALOG

settings = get_settings()


class AnthropicProviderAdapter(BaseProviderAdapter):
    provider = ApiProvider.ANTHROPIC
    display_name = "Anthropic"
    models = MODEL_CATALOG[ApiProvider.ANTHROPIC]

    async def validate_api_key(self, api_key: str) -> ProviderValidationResult:
        try:
            async with httpx.AsyncClient(timeout=settings.provider_validation_timeout_seconds) as client:
                response = await client.get(
                    "https://api.anthropic.com/v1/models",
                    headers={
                        "x-api-key": api_key,
                        "anthropic-version": "2023-06-01",
                    },
                )
        except httpx.HTTPError:
            return ProviderValidationResult(
                is_valid=False,
                detail="Anthropic validation request failed.",
            )

        if response.status_code == 200:
            return ProviderValidationResult(is_valid=True, detail="Anthropic API key is valid.")

        if response.status_code in {401, 403}:
            return ProviderValidationResult(
                is_valid=False,
                detail="Anthropic API key is invalid.",
                status_code=response.status_code,
            )

        return ProviderValidationResult(
            is_valid=False,
            detail="Anthropic validation could not be completed.",
            status_code=response.status_code,
        )

    async def generate(
        self,
        *,
        api_key: str,
        model: str,
        system_prompt: str,
        user_prompt: str,
        max_output_tokens: int,
    ) -> ProviderGenerateResult:
        try:
            async with httpx.AsyncClient(timeout=settings.provider_validation_timeout_seconds * 6) as client:
                response = await client.post(
                    "https://api.anthropic.com/v1/messages",
                    headers={
                        "x-api-key": api_key,
                        "anthropic-version": "2023-06-01",
                        "content-type": "application/json",
                    },
                    json={
                        "model": model,
                        "system": system_prompt,
                        "max_tokens": max_output_tokens,
                        "messages": [
                            {
                                "role": "user",
                                "content": user_prompt,
                            }
                        ],
                    },
                )
        except httpx.HTTPError as exc:
            raise RuntimeError("Anthropic generation request failed.") from exc

        if response.status_code != 200:
            raise RuntimeError("Anthropic generation failed.")

        payload = response.json()
        for item in payload.get("content", []):
            if item.get("type") == "text":
                value = item.get("text", "").strip()
                if value:
                    return ProviderGenerateResult(text=value)

        raise RuntimeError("Anthropic generation returned no text output.")

    async def summarize(
        self,
        *,
        api_key: str,
        model: str,
        system_prompt: str,
        user_prompt: str,
        max_output_tokens: int,
    ) -> ProviderGenerateResult:
        return await self.generate(
            api_key=api_key,
            model=model,
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            max_output_tokens=max_output_tokens,
        )
