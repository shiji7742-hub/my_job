from collections import Counter
from dataclasses import dataclass
from math import sqrt
import re


@dataclass
class SearchHit:
    document_id: int
    source_label: str
    text: str
    score: float


class InMemoryVectorStore:
    def __init__(self) -> None:
        self._items: list[SearchHit] = []

    def add(self, *, document_id: int, source_label: str, chunks: list[str]) -> None:
        for chunk in chunks:
            self._items.append(
                SearchHit(
                    document_id=document_id,
                    source_label=source_label,
                    text=chunk,
                    score=0.0,
                )
            )

    def search(self, query: str, *, limit: int = 3) -> list[SearchHit]:
        query_vector = self._vectorize(query)
        scored: list[SearchHit] = []
        for item in self._items:
            score = self._cosine_similarity(query_vector, self._vectorize(item.text))
            if score > 0:
                scored.append(
                    SearchHit(
                        document_id=item.document_id,
                        source_label=item.source_label,
                        text=item.text,
                        score=score,
                    )
                )
        return sorted(scored, key=lambda hit: hit.score, reverse=True)[:limit]

    def _vectorize(self, text: str) -> Counter[str]:
        tokens = re.findall(r"[a-zA-Z]+", text.lower())
        return Counter(tokens)

    def _cosine_similarity(self, left: Counter[str], right: Counter[str]) -> float:
        numerator = sum(left[token] * right[token] for token in left.keys() & right.keys())
        left_norm = sqrt(sum(value * value for value in left.values()))
        right_norm = sqrt(sum(value * value for value in right.values()))
        if not left_norm or not right_norm:
            return 0.0
        return numerator / (left_norm * right_norm)
