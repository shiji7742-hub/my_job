from pathlib import Path


def test_frontend_script_defines_multistep_state_and_render_helpers():
    script = Path("static/app.js").read_text(encoding="utf-8")

    assert "uploading" in script
    assert "analyzing" in script
    assert "analysis-ready" in script
    assert "renderDocuments" in script
    assert "renderAnalysis" in script
    assert "renderChatAnswer" in script
