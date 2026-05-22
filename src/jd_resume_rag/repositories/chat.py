import json

from sqlalchemy.orm import Session

from jd_resume_rag.db.models import ChatRecord


class ChatRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def create(self, *, analysis_id: int, question: str, answer: str, citations: list[dict]) -> ChatRecord:
        record = ChatRecord(
            analysis_id=analysis_id,
            question=question,
            answer=answer,
            citations_json=json.dumps(citations, ensure_ascii=False),
        )
        self.session.add(record)
        self.session.commit()
        self.session.refresh(record)
        return record
