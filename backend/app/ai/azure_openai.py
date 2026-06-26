from openai import AzureOpenAI

from app.ai.base import LLMClient, build_messages
from app.config import Settings
from app.models import LLMExtraction, VisitDocumentation


def _make_client(settings: Settings) -> AzureOpenAI:
    return AzureOpenAI(
        azure_endpoint=settings.azure_openai_endpoint,
        api_key=settings.azure_openai_api_key,
        api_version=settings.azure_openai_api_version,
    )


class AzureOpenAIClient:
    def __init__(self, settings: Settings):
        self._settings = settings
        self._client = _make_client(settings)

    def extract(self, transcripts: dict[str, str]) -> VisitDocumentation:
        completion = self._client.beta.chat.completions.parse(
            model=self._settings.azure_openai_deployment,
            messages=build_messages(transcripts),
            response_format=LLMExtraction,
            temperature=0,
        )
        parsed = completion.choices[0].message.parsed
        if parsed is None:
            raise RuntimeError("Azure OpenAI returned no parsed content")
        data = parsed.model_dump()
        data.pop("raw_transcripts", None)  # transcripts are authoritative on our side
        return VisitDocumentation(**data, raw_transcripts=transcripts)


def get_llm_client(settings: Settings) -> LLMClient:
    if not settings.openai_configured:
        raise RuntimeError("Azure OpenAI is not configured")
    return AzureOpenAIClient(settings)
