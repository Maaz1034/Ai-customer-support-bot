from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import List

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer


@dataclass
class RetrievalResult:
    text: str
    score: float


class KnowledgeBase:
    def __init__(self, file_path: Path) -> None:
        self._chunks = self._load_chunks(file_path)
        self._vectorizer = TfidfVectorizer(ngram_range=(1, 2))
        self._matrix = self._vectorizer.fit_transform(self._chunks)

    def _load_chunks(self, file_path: Path) -> List[str]:
        content = file_path.read_text(encoding="utf-8")
        chunks = [line.strip() for line in content.splitlines() if line.strip()]
        if not chunks:
            raise ValueError("Knowledge base file is empty.")
        return chunks

    def retrieve(self, query: str, top_k: int = 2) -> List[RetrievalResult]:
        query_vector = self._vectorizer.transform([query])
        scores = (self._matrix @ query_vector.T).toarray().ravel()
        top_indices = np.argsort(scores)[::-1][:top_k]

        return [
            RetrievalResult(text=self._chunks[i], score=float(scores[i]))
            for i in top_indices
            if scores[i] > 0
        ]
