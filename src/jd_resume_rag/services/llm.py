from collections.abc import Mapping


class LLMClient:
    def complete_json(self, *, task_name: str, prompt: str) -> dict:
        raise NotImplementedError


class FakeLLMClient(LLMClient):
    def __init__(self, responses: Mapping[str, dict]) -> None:
        self._responses = dict(responses)

    def complete_json(self, *, task_name: str, prompt: str) -> dict:
        if task_name not in self._responses:
            raise KeyError(f"Missing fake response for {task_name}")
        return self._responses[task_name]
