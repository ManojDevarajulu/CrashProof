"""Unit tests for OpenAICompatClient (no network calls)."""

from __future__ import annotations

import json
from unittest.mock import MagicMock, patch

import pytest

from crashproof.agent.llm import CallBudget, ModelCallError, OpenAICompatClient


def test_openai_compat_requires_base_url_and_model() -> None:
    with pytest.raises(ModelCallError, match="OPENAI_BASE_URL"):
        OpenAICompatClient(CallBudget(), env={})
    with pytest.raises(ModelCallError, match="OPENAI_MODEL"):
        OpenAICompatClient(
            CallBudget(), env={"OPENAI_BASE_URL": "http://localhost:11434/v1"}
        )


def test_openai_compat_parses_content_and_usage() -> None:
    budget = CallBudget()
    client = OpenAICompatClient(
        budget,
        base_url="http://localhost:11434/v1/",
        model="qwen3-coder:30b",
    )
    reply_body = json.dumps(
        {
            "choices": [{"message": {"content": '{"action":"done"}'}}],
            "usage": {"prompt_tokens": 120, "completion_tokens": 12},
        }
    ).encode("utf-8")
    fake_resp = MagicMock()
    fake_resp.read.return_value = reply_body
    fake_resp.__enter__.return_value = fake_resp
    fake_resp.__exit__.return_value = False

    with patch("urllib.request.urlopen", return_value=fake_resp) as mock_open:
        out = client.generate("hello")

    assert out == '{"action":"done"}'
    assert budget.calls == 1
    assert budget.prompt_tokens == 120
    assert budget.output_tokens == 12
    req = mock_open.call_args[0][0]
    assert req.full_url == "http://localhost:11434/v1/chat/completions"
    assert req.get_header("Authorization") == "Bearer local"
