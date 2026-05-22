from jd_resume_rag.services.llm import LLMClient


class ExtractionService:
    def __init__(self, llm: LLMClient) -> None:
        self.llm = llm

    def extract_jd(self, text: str) -> dict:
        return self.llm.complete_json(
            task_name="extract_jd",
            prompt=f"Extract requirements, bonus points, and keywords from this JD:\n{text}",
        )

    def extract_resume(self, text: str) -> dict:
        return self.llm.complete_json(
            task_name="extract_resume",
            prompt=f"Extract skills, projects, and evidence from this resume:\n{text}",
        )
