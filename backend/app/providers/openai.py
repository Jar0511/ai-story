import httpx

from app.core.config import get_settings
from app.models.enums import ApiProvider
from app.providers.base import BaseProviderAdapter, ProviderGenerateResult, ProviderValidationResult
from app.providers.catalog import MODEL_CATALOG

settings = get_settings()


class OpenAIProviderAdapter(BaseProviderAdapter):
    provider = ApiProvider.OPENAI
    display_name = "OpenAI"
    models = MODEL_CATALOG[ApiProvider.OPENAI]

    async def validate_api_key(self, api_key: str) -> ProviderValidationResult:
        try:
            async with httpx.AsyncClient(timeout=settings.provider_validation_timeout_seconds) as client:
                response = await client.get(
                    "https://api.openai.com/v1/models",
                    headers={"Authorization": f"Bearer {api_key}"},
                )
        except httpx.HTTPError:
            return ProviderValidationResult(
                is_valid=False,
                detail="OpenAI validation request failed.",
            )

        if response.status_code == 200:
            return ProviderValidationResult(is_valid=True, detail="OpenAI API key is valid.")

        if response.status_code in {401, 403}:
            return ProviderValidationResult(
                is_valid=False,
                detail="OpenAI API key is invalid.",
                status_code=response.status_code,
            )

        return ProviderValidationResult(
            is_valid=False,
            detail="OpenAI validation could not be completed.",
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
                    "https://api.openai.com/v1/responses",
                    headers={
                        "Authorization": f"Bearer {api_key}",
                        "Content-Type": "application/json",
                    },
                    json={
                        "model": model,
                        "instructions": system_prompt,
                        "input": user_prompt,
                        "max_output_tokens": max_output_tokens,
                    },
                )
        except httpx.HTTPError as exc:
            raise RuntimeError("OpenAI generation request failed.") from exc

        if response.status_code != 200:
            raise RuntimeError("OpenAI generation failed.")

        payload = response.json()
        text = payload.get("output_text")
        if isinstance(text, str) and text.strip():
            return ProviderGenerateResult(text=text.strip())

        output_items = payload.get("output", [])
        for item in output_items:
            if item.get("type") != "message":
                continue
            for content_item in item.get("content", []):
                if content_item.get("type") == "output_text":
                    value = content_item.get("text", "").strip()
                    if value:
                        return ProviderGenerateResult(text=value)

        raise RuntimeError("OpenAI generation returned no text output.")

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
