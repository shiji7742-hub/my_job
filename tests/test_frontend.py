from fastapi.testclient import TestClient

from jd_resume_rag.main import create_app


def test_index_page_contains_demo_hero_and_three_steps():
    client = TestClient(create_app())

    response = client.get("/")

    assert response.status_code == 200
    html = response.text
    assert "Get Grounded JD-to-Resume Match Analysis" in html
    assert "Step 1" in html
    assert "Step 2" in html
    assert "Step 3" in html
    assert "Upload Documents" in html
    assert "Match Analysis" in html
    assert "Follow-up Questions" in html
