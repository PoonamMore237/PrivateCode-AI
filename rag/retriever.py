from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def retrieve_tfidf(query: str, chunks: list[dict], top_k: int = 4) -> list[dict]:
    if not query.strip() or not chunks:
        return []
    texts = [chunk["text"] for chunk in chunks]
    try:
        vectorizer = TfidfVectorizer(stop_words="english", max_features=5000)
        matrix = vectorizer.fit_transform(texts + [query])
        scores = cosine_similarity(matrix[-1], matrix[:-1]).flatten()
        indices = scores.argsort()[::-1][:top_k]
        return [dict(chunks[i], score=float(scores[i])) for i in indices if scores[i] > 0]
    except Exception:
        return []
