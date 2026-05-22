from fastapi import APIRouter, File, HTTPException, UploadFile, status

from jd_resume_rag.db.session import create_session_factory
from jd_resume_rag.repositories.documents import DocumentRepository
from jd_resume_rag.schemas.documents import DocumentOut, UploadResponse
from jd_resume_rag.services.parser import infer_document_type, parse_text_bytes

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("/upload", response_model=UploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_documents(files: list[UploadFile] = File(...)) -> UploadResponse:
    session_factory = create_session_factory()
    created: list[DocumentOut] = []
    with session_factory() as session:
        repository = DocumentRepository(session)
        for file in files:
            filename = file.filename or "upload.txt"
            data = await file.read()
            try:
                text = parse_text_bytes(data)
            except ValueError as exc:
                raise HTTPException(status_code=400, detail=str(exc)) from exc
            document = repository.create(
                filename=filename,
                doc_type=infer_document_type(filename),
                raw_text=text,
                clean_text=text,
            )
            created.append(DocumentOut(id=document.id, type=document.type.value, filename=document.filename))
    return UploadResponse(documents=created)
