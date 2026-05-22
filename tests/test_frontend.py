from fastapi.testclient import TestClient

from jd_resume_rag.main import create_app


def test_index_page_contains_upload_and_analysis_sections():
    client = TestClient(create_app())

    response = client.get("/")

    assert response.status_code == 200
    html = response.text
    assert "Upload Documents" in html
    assert "Match Analysis" in html
    assert "Ask Follow-up" in html
