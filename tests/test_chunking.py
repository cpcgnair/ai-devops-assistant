from app.rag import RunbookStore


def test_chunking_preserves_content() -> None:
    text = "A" * 2500
    chunks = list(RunbookStore._chunks(text, max_chars=1000, overlap=100))
    assert len(chunks) >= 3
    assert all(chunks)
