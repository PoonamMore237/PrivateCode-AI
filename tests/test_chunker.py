from rag.chunker import chunk_text


def test_chunker_creates_overlapping_chunks():
    text = "A" * 250
    chunks = chunk_text(text, chunk_size=100, overlap=20)
    assert len(chunks) >= 2
    assert chunks[0]["start_line"] == 1
    assert chunks[1]["text"][:20] == "A" * 20


def test_empty_text_returns_no_chunks():
    assert chunk_text("") == []
