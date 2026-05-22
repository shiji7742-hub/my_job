from sqlalchemy.orm import Session

from jd_resume_rag.core.config import get_settings
from jd_resume_rag.db.session import create_session_factory
from jd_resume_rag.services.llm import DeepSeekLLMClient, FakeLLMClient, FallbackLLMClient, LLMClient


def get_db_session() -> Session:
    session_factory = create_session_factory()
    session = session_factory()
    try:
        yield session
    finally:
        session.close()


def build_fake_llm() -> FakeLLMClient:
    return FakeLLMClient(
        responses={
            "extract_jd": {
                "requirements": ["Python", "FastAPI", "RAG", "Docker"],
                "bonus_points": [],
                "keywords": ["python", "fastapi", "rag", "docker"],
            },
            "extract_resume": {
                "skills": ["Python", "FastAPI"],
                "projects": ["Built document APIs"],
                "evidence": ["Implemented API endpoints for document workflows"],
            },
            "followup_answer": {
                "answer": (
                    "This candidate should mention RAG because the supporting notes show retrieval-backed "
                    "evidence as a relevant requirement for the target role."
                )
            },
        }
    )


def build_llm_client() -> LLMClient:
    settings = get_settings()
    fake = build_fake_llm()

    if not settings.deepseek_api_key:
        if settings.llm_fallback_enabled:
            return FallbackLLMClient(primary=None, fallback=fake)
        return fake

    primary = DeepSeekLLMClient(
        api_key=settings.deepseek_api_key,
        base_url=settings.deepseek_base_url,
        model=settings.deepseek_model,
        timeout_seconds=settings.llm_timeout_seconds,
    )
    if settings.llm_fallback_enabled:
        return FallbackLLMClient(primary=primary, fallback=fake)
    return primary
