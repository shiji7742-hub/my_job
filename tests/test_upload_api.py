from fastapi.testclient import TestClient

from jd_resume_rag.main import create_app


def test_upload_endpoint_returns_document_ids(tmp_path, monkeypatch):
    monkeypatch.setenv("APP_DATABASE_URL", f"sqlite:///{tmp_path / 'app.db'}")
    client = TestClient(create_app())

    files = [
        ("files", ("backend_ai_jd.txt", b"Need Python FastAPI and RAG experience", "text/plain")),
        ("files", ("candidate_resume.md", b"Built FastAPI services and document tools", "text/markdown")),
    ]

    response = client.post("/documents/upload", files=files)

    assert response.status_code == 201
    payload = response.json()
    assert [doc["type"] for doc in payload["documents"]] == ["jd", "resume"]
    assert all(doc["id"] for doc in payload["documents"])
