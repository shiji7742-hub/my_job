from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from jd_resume_rag.core.dependencies import build_llm_client, get_db_session
from jd_resume_rag.repositories.analysis import AnalysisRepository
from jd_resume_rag.repositories.documents import DocumentRepository
from jd_resume_rag.schemas.analysis import MatchRequest, MatchResponse
from jd_resume_rag.services.analysis_service import AnalysisService
from jd_resume_rag.services.extractor import ExtractionService
from jd_resume_rag.services.matcher import Matcher

router = APIRouter(prefix="/analysis", tags=["analysis"])


def build_analysis_service(session: Session) -> AnalysisService:
    return AnalysisService(
        documents=DocumentRepository(session),
        analyses=AnalysisRepository(session),
        extractor=ExtractionService(build_llm_client()),
        matcher=Matcher(),
    )


@router.post("/match", response_model=MatchResponse)
def match_documents(payload: MatchRequest, session: Session = Depends(get_db_session)) -> dict:
    service = build_analysis_service(session)
    return service.analyze(
        jd_document_id=payload.jd_document_id,
        resume_document_id=payload.resume_document_id,
        reference_document_ids=payload.reference_document_ids,
    )
