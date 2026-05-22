import json
from collections.abc import Callable, Mapping

import httpx


class LLMClient:
    def complete_json(self, *, task_name: str, prompt: str) -> tuple[dict, str]:
        raise NotImplementedError


class FakeLLMClient(LLMClient):
    def __init__(self, responses: Mapping[str, dict]) -> None:
        self._responses = dict(responses)

    def complete_json(self, *, task_name: str, prompt: str) -> tuple[dict, str]:
        if task_name not in self._responses:
            raise KeyError(f"Missing fake response for {task_name}")
        return self._responses[task_name], "fallback"


class DeepSeekLLMClient(LLMClient):
    def __init__(
        self,
        *,
        api_key: str,
        base_url: str,
        model: str,
        timeout_seconds: int,
        transport: Callable[[str, str], str] | None = None,
    ) -> None:
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout_seconds = timeout_seconds
        self.transport = transport

    def complete_json(self, *, task_name: str, prompt: str) -> tuple[dict, str]:
        content = self.transport(task_name, prompt) if self.transport else self._request(prompt)
        try:
            payload = json.loads(content)
        except json.JSONDecodeError as exc:
            raise ValueError("DeepSeek response is not valid JSON") from exc
        if not isinstance(payload, dict):
            raise ValueError("DeepSeek response must decode to an object")
        return payload, "deepseek"

    def _request(self, prompt: str) -> str:
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        body = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": "Return strict JSON only."},
                {"role": "user", "content": prompt},
            ],
            "temperature": 0.1,
        }
        with httpx.Client(timeout=self.timeout_seconds) as client:
            response = client.post(f"{self.base_url}/chat/completions", headers=headers, json=body)
            response.raise_for_status()
            data = response.json()
        return data["choices"][0]["message"]["content"]


class FallbackLLMClient(LLMClient):
    def __init__(self, primary: LLMClient | None, fallback: LLMClient) -> None:
        self.primary = primary
        self.fallback = fallback

    def complete_json(self, *, task_name: str, prompt: str) -> tuple[dict, str]:
        if self.primary is None:
            return self.fallback.complete_json(task_name=task_name, prompt=prompt)
        try:
            return self.primary.complete_json(task_name=task_name, prompt=prompt)
        except Exception:
            return self.fallback.complete_json(task_name=task_name, prompt=prompt)
