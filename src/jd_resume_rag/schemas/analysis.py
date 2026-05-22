from pydantic import BaseModel, Field


class MatchRequest(BaseModel):
    jd_document_id: int
    resume_document_id: int
    reference_document_ids: list[int] = Field(default_factory=list)


class SummaryOut(BaseModel):
    level: str
    reason: str


class MatchResponse(BaseModel):
    analysis_id: int
    mode: str
    summary: SummaryOut
    job_requirements: list[str]
    resume_evidence: list[str]
    matches: list[str]
    gaps: list[str]
    risks: list[str]
    rewrite_suggestions: list[str]
    interview_questions: list[str]
