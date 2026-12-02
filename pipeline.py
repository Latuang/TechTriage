"""The full TechTriage pipeline, shared by the app and the evaluation script.

question -> classifier -> pick search scope -> retrieval -> escalate or answer
"""
import json
from pathlib import Path

CONFIG_PATH = Path(__file__).parent / "config.json"

# defaults; evaluate.py --tune overwrites these in config.json
DEFAULTS = {
    "route_min_confidence": 0.6,  # below this, search every category
    "bm25_min": 1.0,              # escalate if best BM25 score is below this
    "semantic_min": 0.30,         # escalate if best cosine score is below this
}


def load_config():
    config = dict(DEFAULTS)
    if CONFIG_PATH.exists():
        config.update(json.loads(CONFIG_PATH.read_text()))
    return config


def triage(question, classifier, retriever, method="BM25", config=None, top_k=3):
    config = config or load_config()
    preds = classifier.predict(question)
    category, confidence = preds[0]

    # if the classifier isn't sure, a wrong category could hide the right article
    scope = category if confidence >= config["route_min_confidence"] else None
    results = retriever.search(question, category=scope, method=method, top_k=top_k)

    weak = is_weak(results, method, config)
    return {
        "category": category,
        "confidence": confidence,
        "all_probs": preds,
        "scope": scope,
        "results": results,
        "escalate": weak,
    }


def is_weak(results, method, config):
    # no good match -> escalate instead of guessing
    if not results:
        return True
    best_bm25 = max(r["bm25_score"] for r in results)
    if method == "BM25" or results[0]["semantic_score"] is None:
        return best_bm25 < config["bm25_min"]
    best_sem = max(r["semantic_score"] for r in results)
    # with embeddings, only escalate if BOTH signals are weak
    return best_bm25 < config["bm25_min"] and best_sem < config["semantic_min"]
