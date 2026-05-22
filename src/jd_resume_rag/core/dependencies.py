from sqlalchemy.orm import Session

from jd_resume_rag.db.session import create_session_factory
from jd_resume_rag.services.llm import FakeLLMClient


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
        }
    )
