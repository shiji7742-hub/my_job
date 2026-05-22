import pytest

from jd_resume_rag.services.llm import DeepSeekLLMClient, FakeLLMClient, FallbackLLMClient


def test_fallback_client_uses_fake_when_no_primary_available():
    fake = FakeLLMClient({"extract_jd": {"requirements": [], "bonus_points": [], "keywords": []}})
    client = FallbackLLMClient(primary=None, fallback=fake)

    payload, mode = client.complete_json(task_name="extract_jd", prompt="test")

    assert mode == "fallback"
    assert payload["requirements"] == []


def test_deepseek_client_rejects_invalid_json_response():
    client = DeepSeekLLMClient(
        api_key="test-key",
        base_url="https://api.deepseek.com",
        model="deepseek-chat",
        timeout_seconds=10,
        transport=lambda task_name, prompt: "not-json",
    )

    with pytest.raises(ValueError):
        client.complete_json(task_name="extract_jd", prompt="test")
