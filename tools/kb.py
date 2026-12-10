"""知识库：jieba 分词 + BM25 检索（无外部服务依赖）。"""

import json
import math
from collections import Counter

import jieba

from config import KB_PATH

_kb = None


class KB:
    def __init__(self):
        self.entries = []
        self.tokens = []
        if KB_PATH.exists():
            self.entries = json.loads(KB_PATH.read_text(encoding="utf-8"))
            self.tokens = [
                self._tok(e["question"] + " " + e["answer"] + " " + " ".join(e.get("tags", [])))
                for e in self.entries
            ]
        self.k1, self.b = 1.5, 0.75
        self.N = len(self.entries)
        self.avgdl = sum(len(t) for t in self.tokens) / self.N if self.N else 0
        self.df = Counter()
        for tokens in self.tokens:
            for term in set(tokens):
                self.df[term] += 1

    @staticmethod
    def _tok(text):
        return [w.strip() for w in jieba.cut(text) if w.strip()]

    def search(self, query, top_k=3, min_score=None):
        from config import KB_MIN_SCORE

        if min_score is None:
            min_score = KB_MIN_SCORE
        q = self._tok(query)
        scored = []
        for i, doc in enumerate(self.tokens):
            tf = Counter(doc)
            score = 0.0
            for term in q:
                if term not in tf:
                    continue
                idf = math.log(1 + (self.N - self.df[term] + 0.5) / (self.df[term] + 0.5))
                dl = len(doc) or 1
                score += idf * tf[term] * (self.k1 + 1) / (
                    tf[term] + self.k1 * (1 - self.b + self.b * dl / (self.avgdl or 1))
                )
            if score >= min_score:
                scored.append((score, self.entries[i]))
        scored.sort(key=lambda x: -x[0])
        return [{"score": round(s, 4), **e} for s, e in scored[:top_k]]


def get_kb():
    global _kb
    if _kb is None:
        _kb = KB()
    return _kb


def reload_kb():
    global _kb
    _kb = None
