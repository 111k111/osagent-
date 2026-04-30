from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field


@dataclass
class MemoryStore:
    """Two-layer memory for OSAgent collaboration."""

    short_term: dict[str, list[str]] = field(default_factory=lambda: defaultdict(list))
    long_term: dict[str, list[str]] = field(default_factory=lambda: defaultdict(list))

    def read_short(self, task_id: str) -> list[str]:
        return self.short_term.get(task_id, [])

    def write_short(self, task_id: str, content: str) -> None:
        self.short_term[task_id].append(content)

    def query_long(self, keywords: list[str], top_k: int = 3) -> list[str]:
        hits: list[str] = []
        for keyword in keywords:
            for item in self.long_term.get(keyword, []):
                hits.append(item)
                if len(hits) >= top_k:
                    return hits
        return hits

    def write_long(self, keyword: str, content: str) -> None:
        self.long_term[keyword].append(content)

