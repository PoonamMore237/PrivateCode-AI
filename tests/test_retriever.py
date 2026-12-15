from rag.retriever import retrieve_tfidf


def test_retriever_finds_relevant_chunk():
    chunks = [
        {"text": "function calculate_total adds prices", "relative_path": "billing.js", "start_line": 1, "end_line": 2},
        {"text": "class User validates email", "relative_path": "user.py", "start_line": 1, "end_line": 3},
    ]
    results = retrieve_tfidf("calculate total prices", chunks, top_k=1)
    assert results
    assert results[0]["relative_path"] == "billing.js"


def test_retriever_empty_query():
    assert retrieve_tfidf("", [{"text": "hello"}]) == []
