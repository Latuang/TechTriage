"""Offline evaluation of each part of TechTriage on held-out test questions.

Run:
  python evaluate.py                 # BM25 only (fast, no model download)
  python evaluate.py --embeddings    # also Sentence-BERT and Hybrid
  python evaluate.py --tune          # pick thresholds on the TRAIN split, save config.json
  python evaluate.py --embeddings --split train   # compare methods on TRAIN (to pick the app default fairly)

Results are written to results/eval_results.md and results/eval_results.json.
"""
import argparse
import json
from collections import Counter
from pathlib import Path

from classifier import load_questions, train_from_csv
from pipeline import CONFIG_PATH, DEFAULTS, load_config, triage
from retrieval import Retriever, load_articles

ROOT = Path(__file__).parent


def classifier_eval(clf, test):
    train = load_questions(split="train")
    majority = Counter(r["category"] for r in train).most_common(1)[0][0]
    correct = sum(clf.predict(r["question"])[0][0] == r["category"] for r in test)
    baseline = sum(r["category"] == majority for r in test)
    confusion = Counter((r["category"], clf.predict(r["question"])[0][0]) for r in test)
    return {
        "accuracy": correct / len(test),
        "majority_class": majority,
        "majority_baseline": baseline / len(test),
        "confusion": {f"{t} -> {p}": n for (t, p), n in sorted(confusion.items())},
    }


def retrieval_eval(rows, clf, retriever, method, config, route):
    hit1 = hit3 = escalated = 0
    misses = []
    for r in rows:
        if route:
            out = triage(r["question"], clf, retriever, method=method, config=config)
            results, esc = out["results"], out["escalate"]
        else:
            results = retriever.search(r["question"], category=None, method=method)
            esc = False
        ids = [a["id"] for a in results]
        hit1 += bool(ids) and ids[0] == r["article_id"]
        hit3 += r["article_id"] in ids
        escalated += esc
        if r["article_id"] not in ids:
            misses.append({"question": r["question"], "expected": r["article_id"], "got": ids})
    n = len(rows)
    return {"recall@1": hit1 / n, "recall@3": hit3 / n,
            "false_escalation_rate": escalated / n, "misses": misses}


def tune(clf, retriever):
    """Pick thresholds using ONLY the train split.

    bm25_min: largest threshold that still answers >= 95% of train questions
    (all train questions are answerable, so escalating them is a mistake).
    """
    train = load_questions(split="train")
    best_scores = []
    for r in train:
        res = retriever.search(r["question"], category=None, method="BM25")
        best_scores.append(max(a["bm25_score"] for a in res))
    best_scores.sort()
    bm25_min = round(best_scores[int(0.05 * len(best_scores))], 2)

    # route_min_confidence: 5-fold cross-validation on the train split.
    # 1.01 means "never route" (always search every category).
    from classifier import IssueClassifier
    folds = [train[i::5] for i in range(5)]
    best_route, best_recall = None, -1
    for route_min in [0.5, 0.6, 0.7, 0.8, 0.9, 1.01]:
        hits = 0
        for k in range(5):
            fold_train = [r for j, f in enumerate(folds) if j != k for r in f]
            fold_clf = IssueClassifier().fit([r["question"] for r in fold_train],
                                             [r["category"] for r in fold_train])
            for r in folds[k]:
                cat, conf = fold_clf.predict(r["question"])[0]
                scope = cat if conf >= route_min else None
                ids = [a["id"] for a in retriever.search(r["question"], category=scope)]
                hits += r["article_id"] in ids
        recall = hits / len(train)
        print(f"  CV route_min_confidence={route_min}: train recall@3={recall:.1%}")
        if recall > best_recall:
            best_route, best_recall = route_min, recall

    config = dict(DEFAULTS)
    config["bm25_min"] = bm25_min
    config["route_min_confidence"] = best_route
    CONFIG_PATH.write_text(json.dumps(config, indent=2))
    print(f"Saved config.json: bm25_min={bm25_min}, route_min_confidence={best_route}")
    return config


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--embeddings", action="store_true")
    parser.add_argument("--tune", action="store_true")
    parser.add_argument("--split", default="test", choices=["test", "train"],
                        help="which questions to score (retrieval never trains on either)")
    args = parser.parse_args()

    test = load_questions(split=args.split)
    clf = train_from_csv(split="train")
    retriever = Retriever(load_articles(), use_embeddings=args.embeddings)
    config = tune(clf, retriever) if args.tune else load_config()

    report = {"n_train": len(load_questions(split="train")), "n_test": len(test),
              "n_articles": len(retriever.articles), "config": config}
    report["classifier"] = classifier_eval(clf, test)

    methods = ["BM25"] + (["Embedding", "Hybrid"] if args.embeddings else [])
    report["retrieval"] = {}
    for m in methods:
        report["retrieval"][f"{m} (all articles)"] = retrieval_eval(test, clf, retriever, m, config, route=False)
        report["retrieval"][f"{m} + classifier routing"] = retrieval_eval(test, clf, retriever, m, config, route=True)

    out_dir = ROOT / "results"
    out_dir.mkdir(exist_ok=True)
    suffix = "" if args.split == "test" else "_train"
    (out_dir / f"eval_results{suffix}.json").write_text(json.dumps(report, indent=2))

    c = report["classifier"]
    lines = [
        "# TechTriage offline evaluation",
        "",
        f"Scored on the {args.split.upper()} split: {report['n_test']} questions "
        f"(classifier trained on {report['n_train']} train questions), "
        f"knowledge base: {report['n_articles']} articles.",
        "",
        "## Issue classifier",
        "",
        f"- Accuracy on this split: **{c['accuracy']:.1%}**" + (" (training data, so expect it to be high)" if args.split == "train" else ""),
        f"- Majority-class baseline (always '{c['majority_class']}'): {c['majority_baseline']:.1%}",
        "",
        "## Retrieval",
        "",
        "| Method | Recall@1 | Recall@3 | Answerable questions escalated |",
        "|---|---|---|---|",
    ]
    for name, r in report["retrieval"].items():
        lines.append(f"| {name} | {r['recall@1']:.1%} | {r['recall@3']:.1%} | {r['false_escalation_rate']:.1%} |")
    lines += ["", "## Misses (right article not in top 3)", ""]
    for name, r in report["retrieval"].items():
        for miss in r["misses"]:
            lines.append(f"- {name}: \"{miss['question']}\" expected `{miss['expected']}`, got {miss['got']}")
    (out_dir / f"eval_results{suffix}.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
