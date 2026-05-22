from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from jd_resume_rag.core.dependencies import build_llm_client, get_db_session
from jd_resume_rag.repositories.analysis import AnalysisRepository
from jd_resume_rag.repositories.chat import ChatRepository
from jd_resume_rag.repositories.documents import DocumentRepository
from jd_resume_rag.schemas.chat import ChatRequest, ChatResponse
from jd_resume_rag.services.chat_service import ChatService
from jd_resume_rag.storage.vector_store import InMemoryVectorStore

router = APIRouter(prefix="/chat", tags=["chat"])


def build_chat_service(session: Session) -> ChatService:
    return ChatService(
        documents=DocumentRepository(session),
        analyses=AnalysisRepository(session),
        chats=ChatRepository(session),
        store=InMemoryVectorStore(),
        llm=build_llm_client(),
    )


@router.post("/query", response_model=ChatResponse)
def query_chat(payload: ChatRequest, session: Session = Depends(get_db_session)) -> dict:
    service = build_chat_service(session)
    return service.answer(
        analysis_id=payload.analysis_id,
        question=payload.question,
    )
