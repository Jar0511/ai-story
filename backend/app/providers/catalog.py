from app.models.enums import ApiProvider
from app.providers.base import ProviderModel


MODEL_CATALOG: dict[ApiProvider, tuple[ProviderModel, ...]] = {
    ApiProvider.OPENAI: (
        ProviderModel(
            id="gpt-5.2",
            display_name="GPT-5.2",
            description="General-purpose frontier model for high-quality reasoning and coding.",
        ),
        ProviderModel(
            id="gpt-5-mini",
            display_name="GPT-5 mini",
            description="Lower-latency GPT-5 variant for everyday generation tasks.",
        ),
        ProviderModel(
            id="gpt-5-nano",
            display_name="GPT-5 nano",
            description="Cost-efficient lightweight GPT-5 model for small workloads.",
        ),
    ),
    ApiProvider.ANTHROPIC: (
        ProviderModel(
            id="claude-sonnet-4-20250514",
            display_name="Claude Sonnet 4",
            description="Balanced Anthropic model for strong reasoning and writing quality.",
        ),
        ProviderModel(
            id="claude-opus-4-20250514",
            display_name="Claude Opus 4",
            description="Higher-capability Anthropic model for more demanding tasks.",
        ),
    ),
    ApiProvider.GOOGLE: (
        ProviderModel(
            id="gemini-2.5-pro",
            display_name="Gemini 2.5 Pro",
            description="Higher-capability Gemini model for complex generation and analysis.",
        ),
        ProviderModel(
            id="gemini-2.5-flash",
            display_name="Gemini 2.5 Flash",
            description="Fast Gemini model for lower-latency interactive use.",
        ),
        ProviderModel(
            id="gemini-2.5-flash-lite",
            display_name="Gemini 2.5 Flash-Lite",
            description="Lightweight Gemini variant for economical workloads.",
        ),
    ),
}
