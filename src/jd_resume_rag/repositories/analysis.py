from sqlalchemy.orm import Session

from jd_resume_rag.db.models import Analysis


class AnalysisRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def create(self, **kwargs) -> Analysis:
        analysis = Analysis(**kwargs)
        self.session.add(analysis)
        self.session.commit()
        self.session.refresh(analysis)
        return analysis

    def get(self, analysis_id: int) -> Analysis:
        analysis = self.session.get(Analysis, analysis_id)
        if analysis is None:
            raise ValueError(f"Analysis {analysis_id} not found")
        return analysis
