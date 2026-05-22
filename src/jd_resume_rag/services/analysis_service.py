import json

from jd_resume_rag.repositories.analysis import AnalysisRepository
from jd_resume_rag.repositories.documents import DocumentRepository
from jd_resume_rag.services.extractor import ExtractionService
from jd_resume_rag.services.matcher import Matcher


class AnalysisService:
    def __init__(
        self,
        documents: DocumentRepository,
        analyses: AnalysisRepository,
        extractor: ExtractionService,
        matcher: Matcher,
    ) -> None:
        self.documents = documents
        self.analyses = analyses
        self.extractor = extractor
        self.matcher = matcher

    def analyze(self, *, jd_document_id: int, resume_document_id: int, reference_document_ids: list[int]) -> dict:
        jd_doc = self.documents.get(jd_document_id)
        resume_doc = self.documents.get(resume_document_id)

        jd_data, jd_mode = self.extractor.extract_jd(jd_doc.clean_text)
        resume_data, resume_mode = self.extractor.extract_resume(resume_doc.clean_text)
        result = self.matcher.match(jd_data=jd_data, resume_data=resume_data)
        mode = "deepseek" if jd_mode == "deepseek" and resume_mode == "deepseek" else "fallback"

        analysis = self.analyses.create(
            jd_document_id=jd_document_id,
            resume_document_id=resume_document_id,
            reference_document_ids_json=json.dumps(reference_document_ids),
            summary_level=result["summary"]["level"],
            summary_reason=result["summary"]["reason"],
            payload_json=json.dumps(result, ensure_ascii=False),
        )
        return {"analysis_id": analysis.id, "mode": mode, **result}
