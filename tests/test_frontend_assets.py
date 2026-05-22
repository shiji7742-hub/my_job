from pathlib import Path


def test_frontend_script_defines_multistep_state_and_render_helpers():
    script = Path("static/app.js").read_text(encoding="utf-8")

    assert "uploading" in script
    assert "analyzing" in script
    assert "analysis-ready" in script
    assert "renderDocuments" in script
    assert "renderAnalysis" in script
    assert "renderChatAnswer" in script
    assert "renderModeBadge" in script


def test_frontend_assets_include_status_and_responsive_layout_rules():
    css = Path("static/app.css").read_text(encoding="utf-8")
    script = Path("static/app.js").read_text(encoding="utf-8")

    assert ".hero" in css
    assert ".step-card" in css
    assert ".mode-badge" in css
    assert "@media (max-width: 768px)" in css
    assert "setError" in script
    assert "setReadyState" in script
