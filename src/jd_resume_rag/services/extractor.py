from jd_resume_rag.services.llm import LLMClient


class ExtractionService:
    def __init__(self, llm: LLMClient) -> None:
        self.llm = llm

    def extract_jd(self, text: str) -> tuple[dict, str]:
        payload, mode = self.llm.complete_json(
            task_name="extract_jd",
            prompt=f"Extract requirements, bonus points, and keywords from this JD. Return strict JSON only.\n{text}",
        )
        self._validate_jd(payload)
        return payload, mode

    def extract_resume(self, text: str) -> tuple[dict, str]:
        payload, mode = self.llm.complete_json(
            task_name="extract_resume",
            prompt=f"Extract skills, projects, and evidence from this resume. Return strict JSON only.\n{text}",
        )
        self._validate_resume(payload)
        return payload, mode

    def _validate_jd(self, payload: dict) -> None:
        for key in ("requirements", "bonus_points", "keywords"):
            if key not in payload or not isinstance(payload[key], list):
                raise ValueError(f"Invalid JD payload: missing list field {key}")

    def _validate_resume(self, payload: dict) -> None:
        for key in ("skills", "projects", "evidence"):
            if key not in payload or not isinstance(payload[key], list):
                raise ValueError(f"Invalid resume payload: missing list field {key}")
