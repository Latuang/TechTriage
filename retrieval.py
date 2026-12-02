"""Three ways to search the knowledge base:
  - BM25: keyword matching (Robertson and Zaragoza, 2009)
  - Embedding: Sentence-BERT meaning matching (Reimers and Gurevych, 2019)
  - Hybrid: reciprocal rank fusion of the two rankings
"""
import json
from pathlib import Path

from rank_bm25 import BM25Okapi

from classifier import words

EMBED_MODEL = "sentence-transformers/all-MiniLM-L6-v2"


def load_articles(path=None):
    path = Path(path) if path else Path(__file__).parent / "data/articles.json"
    return json.loads(path.read_text(encoding="utf-8"))


def article_text(a):
    # everything searchable about an article
    return a["title"] + " " + a["text"] + " " + " ".join(a["steps"])


class Retriever:
    def __init__(self, articles, use_embeddings=False):
        self.articles = articles
        self.bm25 = BM25Okapi([words(article_text(a)) for a in articles])
        self.encoder = None
        self.embeddings = None
        if use_embeddings:
            from sentence_transformers import SentenceTransformer
            self.encoder = SentenceTransformer(EMBED_MODEL)
            self.embeddings = self.encoder.encode(
                [article_text(a) for a in articles], normalize_embeddings=True
            )

    def search(self, query, category=None, method="BM25", top_k=3):
        # only look at articles in the predicted category (or all if None)
        options = [i for i, a in enumerate(self.articles)
                   if category is None or a["category"] == category]
        if not options:
            return []
        if method != "BM25" and self.encoder is None:
            raise ValueError("Turn on embeddings to use Embedding or Hybrid search")

        bm = self.bm25.get_scores(words(query))
        sem = None
        if self.encoder is not None:
            q = self.encoder.encode([query], normalize_embeddings=True)[0]
            sem = self.embeddings @ q  # cosine similarity

        bm_rank = {i: r for r, i in enumerate(sorted(options, key=lambda i: -bm[i]))}
        sem_rank = {}
        if sem is not None:
            sem_rank = {i: r for r, i in enumerate(sorted(options, key=lambda i: -sem[i]))}

        results = []
        for i in options:
            if method == "BM25":
                score = float(bm[i])
            elif method == "Embedding":
                score = float(sem[i])
            else:
                # reciprocal rank fusion, k = 60 (standard choice)
                score = 1 / (60 + bm_rank[i]) + 1 / (60 + sem_rank[i])
            results.append({**self.articles[i], "score": score,
                            "bm25_score": float(bm[i]),
                            "semantic_score": float(sem[i]) if sem is not None else None})
        return sorted(results, key=lambda r: -r["score"])[:top_k]
