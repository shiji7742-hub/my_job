from sqlalchemy.orm import Session

from jd_resume_rag.db.models import Document, DocumentType


class DocumentRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def create(self, *, filename: str, doc_type: DocumentType, raw_text: str, clean_text: str) -> Document:
        document = Document(
            filename=filename,
            type=doc_type,
            raw_text=raw_text,
            clean_text=clean_text,
        )
        self.session.add(document)
        self.session.commit()
        self.session.refresh(document)
        return document
