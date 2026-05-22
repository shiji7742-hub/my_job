from fastapi.testclient import TestClient

from jd_resume_rag.main import create_app


def test_match_api_returns_mode_even_without_deepseek_key(monkeypatch, tmp_path):
    monkeypatch.setenv("APP_DATABASE_URL", f"sqlite:///{tmp_path / 'app.db'}")
    monkeypatch.delenv("APP_DEEPSEEK_API_KEY", raising=False)
    client = TestClient(create_app())

    upload = client.post(
        "/documents/upload",
        files=[
            ("files", ("backend_ai_jd.txt", b"Need Python FastAPI RAG Docker", "text/plain")),
            ("files", ("candidate_resume.md", b"Built Python FastAPI APIs for document tools", "text/markdown")),
        ],
    )
    doc_ids = [doc["id"] for doc in upload.json()["documents"]]

    response = client.post(
        "/analysis/match",
        json={"jd_document_id": doc_ids[0], "resume_document_id": doc_ids[1], "reference_document_ids": []},
    )

    assert response.status_code == 200
    assert response.json()["mode"] == "fallback"
