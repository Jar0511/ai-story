import httpx

from app.core.config import get_settings
from app.models.enums import ApiProvider
from app.providers.base import BaseProviderAdapter, ProviderGenerateResult, ProviderValidationResult
from app.providers.catalog import MODEL_CATALOG

settings = get_settings()


class GoogleProviderAdapter(BaseProviderAdapter):
    provider = ApiProvider.GOOGLE
    display_name = "Google"
    models = MODEL_CATALOG[ApiProvider.GOOGLE]

    async def validate_api_key(self, api_key: str) -> ProviderValidationResult:
        try:
            async with httpx.AsyncClient(timeout=settings.provider_validation_timeout_seconds) as client:
                response = await client.get(
                    "https://generativelanguage.googleapis.com/v1beta/models",
                    headers={"x-goog-api-key": api_key},
                )
        except httpx.HTTPError:
            return ProviderValidationResult(
                is_valid=False,
                detail="Google validation request failed.",
            )

        if response.status_code == 200:
            return ProviderValidationResult(is_valid=True, detail="Google API key is valid.")

        if response.status_code in {400, 401, 403}:
            return ProviderValidationResult(
                is_valid=False,
                detail="Google API key is invalid.",
                status_code=response.status_code,
            )

        return ProviderValidationResult(
            is_valid=False,
            detail="Google validation could not be completed.",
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
                    f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                    headers={
                        "x-goog-api-key": api_key,
                        "Content-Type": "application/json",
                    },
                    json={
                        "systemInstruction": {
                            "parts": [
                                {
                                    "text": system_prompt,
                                }
                            ]
                        },
                        "contents": [
                            {
                                "role": "user",
                                "parts": [
                                    {
                                        "text": user_prompt,
                                    }
                                ],
                            }
                        ],
                        "generationConfig": {
                            "maxOutputTokens": max_output_tokens,
                        },
                    },
                )
        except httpx.HTTPError as exc:
            raise RuntimeError("Google generation request failed.") from exc

        if response.status_code != 200:
            raise RuntimeError("Google generation failed.")

        payload = response.json()
        for candidate in payload.get("candidates", []):
            content = candidate.get("content", {})
            for part in content.get("parts", []):
                value = part.get("text", "").strip()
                if value:
                    return ProviderGenerateResult(text=value)

        raise RuntimeError("Google generation returned no text output.")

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
