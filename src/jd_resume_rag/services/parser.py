from jd_resume_rag.db.models import DocumentType


def infer_document_type(filename: str) -> DocumentType:
    lower_name = filename.lower()
    if "jd" in lower_name or "job" in lower_name:
        return DocumentType.JD
    if "resume" in lower_name or "cv" in lower_name:
        return DocumentType.RESUME
    return DocumentType.REFERENCE


def parse_text_bytes(data: bytes) -> str:
    text = data.decode("utf-8").strip()
    if not text:
        raise ValueError("Uploaded file has no readable text")
    return text
