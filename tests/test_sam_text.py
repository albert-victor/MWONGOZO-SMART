from mwongozo_smart.services.sam_text import sanitize_sam_reply


def test_sanitize_strips_api_paths():
    raw = "Use POST /recommend and GET /meta for results."
    clean = sanitize_sam_reply(raw)
    assert "POST /" not in clean
    assert "GET /" not in clean


def test_sanitize_strips_markdown_and_emoji():
    raw = "Hujambo **SAM** 👋\n\n- NECTA\n`code`"
    clean = sanitize_sam_reply(raw)
    assert "**" not in clean
    assert "👋" not in clean
    assert "SAM" in clean
    assert "`" not in clean
