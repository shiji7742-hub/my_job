from fastapi.testclient import TestClient

from jd_resume_rag.main import create_app


def test_chat_api_returns_mode_even_when_fallback_answer_is_used(monkeypatch, tmp_path):
    monkeypatch.setenv("APP_DATABASE_URL", f"sqlite:///{tmp_path / 'app.db'}")
    monkeypatch.delenv("APP_DEEPSEEK_API_KEY", raising=False)
    client = TestClient(create_app())

    upload = client.post(
        "/documents/upload",
        files=[
            ("files", ("backend_ai_jd.txt", b"Need Python FastAPI RAG Docker", "text/plain")),
            ("files", ("candidate_resume.md", b"Built Python FastAPI APIs for document tools", "text/markdown")),
            ("files", ("notes.txt", b"RAG retrieves evidence from indexed chunks.", "text/plain")),
        ],
    )
    docs = upload.json()["documents"]
    analysis = client.post(
        "/analysis/match",
        json={"jd_document_id": docs[0]["id"], "resume_document_id": docs[1]["id"], "reference_document_ids": [docs[2]["id"]]},
    ).json()

    response = client.post(
        "/chat/query",
        json={"analysis_id": analysis["analysis_id"], "question": "Why should this candidate mention RAG?"},
    )

    assert response.status_code == 200
    assert response.json()["mode"] == "fallback"
