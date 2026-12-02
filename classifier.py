"""Bag-of-words multiclass linear classifier trained with gradient descent.

This follows CS221 Lecture 3 (linear classification):
  score_y = w_y . phi(x) + b_y
  p(y | x) = softmax(scores)
and we minimize cross-entropy loss with gradient descent.
"""
import csv
import re
from collections import Counter
from pathlib import Path

import numpy as np

# very common words that don't help tell categories apart
STOP_WORDS = {
    "a", "an", "the", "i", "my", "me", "is", "it", "to", "on", "in", "of", "and",
    "or", "for", "do", "how", "can", "you", "what", "with", "at", "be", "but",
    "this", "that", "am", "are", "was", "so", "up", "get", "s",
}


def tokenize(text):
    text = text.lower()
    # "Wi-Fi", "wi fi" and "wifi" should all be the same word
    text = re.sub(r"\bwi[\s-]?fi\b", "wifi", text)
    tokens = re.findall(r"[a-z0-9]+", text)
    # tiny stemmer: "loads" -> "load", "consoles" -> "console"
    return [t[:-1] if len(t) > 3 and t.endswith("s") and not t.endswith("ss") else t
            for t in tokens]


def words(text):
    # tokens without stop words, used as classifier features
    return [w for w in tokenize(text) if w not in STOP_WORDS]


class IssueClassifier:
    def __init__(self):
        self.vocab = {}
        self.classes = []
        self.W = None
        self.b = None

    def features(self, texts):
        # phi(x): word counts
        X = np.zeros((len(texts), len(self.vocab)))
        for i, text in enumerate(texts):
            for word, count in Counter(words(text)).items():
                if word in self.vocab:
                    X[i, self.vocab[word]] = count
        return X

    def fit(self, questions, labels, epochs=500, lr=0.5, reg=0.001):
        self.classes = sorted(set(labels))
        all_words = sorted(set(w for q in questions for w in words(q)))
        self.vocab = {w: i for i, w in enumerate(all_words)}
        X = self.features(questions)
        y = np.array([self.classes.index(label) for label in labels])
        self.W = np.zeros((X.shape[1], len(self.classes)))
        self.b = np.zeros(len(self.classes))
        for _ in range(epochs):
            probs = self.softmax(X @ self.W + self.b)
            # gradient of cross-entropy: p - one_hot(y)
            probs[np.arange(len(y)), y] -= 1
            self.W -= lr * (X.T @ probs / len(y) + reg * self.W)
            self.b -= lr * probs.mean(axis=0)
        return self

    @staticmethod
    def softmax(logits):
        logits = logits - logits.max(axis=1, keepdims=True)
        p = np.exp(logits)
        return p / p.sum(axis=1, keepdims=True)

    def predict(self, question):
        # returns [(category, probability), ...] sorted best first
        x = self.features([question])
        probs = self.softmax(x @ self.W + self.b)[0]
        return sorted(zip(self.classes, probs.tolist()), key=lambda item: -item[1])


def load_questions(split=None, path=None):
    path = Path(path) if path else Path(__file__).parent / "data/questions.csv"
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if split:
        rows = [r for r in rows if r["split"] == split]
    return rows


def train_from_csv(path=None, split="train"):
    rows = load_questions(split=split, path=path)
    return IssueClassifier().fit([r["question"] for r in rows], [r["category"] for r in rows])
