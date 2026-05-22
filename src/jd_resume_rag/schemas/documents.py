from pydantic import BaseModel


class DocumentOut(BaseModel):
    id: int
    type: str
    filename: str


class UploadResponse(BaseModel):
    documents: list[DocumentOut]
