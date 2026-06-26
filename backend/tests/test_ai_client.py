from unittest.mock import MagicMock

import pytest

from app.ai import azure_openai
from app.ai.base import build_messages
from app.config import Settings
from app.models import Attendee, LLMExtraction


def test_build_messages_includes_transcripts():
    msgs = build_messages({"attendee": "Dr Meier", "discussion": "pricing"})
    joined = " ".join(m["content"] for m in msgs)
    assert "Dr Meier" in joined and "pricing" in joined
    assert msgs[0]["role"] == "system"


def test_extract_parses_structured_output(monkeypatch):
    settings = Settings(
        azure_openai_endpoint="https://x.openai.azure.com",
        azure_openai_api_key="k",
        azure_openai_deployment="gpt-4o",
    )
    parsed = LLMExtraction(
        attendee=Attendee(name="Dr. Meier", role="Head of Lab", institution="Praxis Bern"),
        discussion_summary="pricing",
        topics=["pricing"],
        follow_up_actions=[],
        assessment="positive",
    )

    fake_completion = MagicMock()
    fake_completion.choices = [MagicMock()]
    fake_completion.choices[0].message.parsed = parsed

    fake_client = MagicMock()
    fake_client.beta.chat.completions.parse.return_value = fake_completion
    monkeypatch.setattr(azure_openai, "_make_client", lambda s: fake_client)

    client = azure_openai.AzureOpenAIClient(settings)
    result = client.extract({"attendee": "Dr Meier", "discussion": "pricing"})
    assert result.attendee.name == "Dr. Meier"
    # raw_transcripts is injected by our code, not the model.
    assert result.raw_transcripts == {"attendee": "Dr Meier", "discussion": "pricing"}


def test_get_llm_client_requires_config():
    with pytest.raises(RuntimeError):
        azure_openai.get_llm_client(Settings())
