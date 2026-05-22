from jd_resume_rag.services.extractor import ExtractionService
from jd_resume_rag.services.llm import FakeLLMClient


def test_extractor_returns_structured_jd_and_resume():
    llm = FakeLLMClient(
        responses={
            "extract_jd": {
                "requirements": ["Python", "FastAPI", "RAG"],
                "bonus_points": ["Docker"],
                "keywords": ["python", "fastapi", "rag"],
            },
            "extract_resume": {
                "skills": ["Python", "FastAPI"],
                "projects": ["Built a document QA app"],
                "evidence": ["Implemented API endpoints and document ingestion"],
            },
        }
    )
    service = ExtractionService(llm)

    jd_data, jd_mode = service.extract_jd("Need Python FastAPI and RAG experience")
    resume_data, resume_mode = service.extract_resume("Built FastAPI services and document QA tools")

    assert jd_data["requirements"] == ["Python", "FastAPI", "RAG"]
    assert resume_data["skills"] == ["Python", "FastAPI"]
    assert jd_mode == "fallback"
    assert resume_mode == "fallback"
