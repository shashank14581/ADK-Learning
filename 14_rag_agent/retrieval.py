from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Any


_TOKEN_PATTERN = re.compile(r"[a-zA-Z0-9_]+")
_EXCLUDED_DIRECTORIES = {".git", ".venv", "__pycache__", "14_rag_agent"}


@dataclass(frozen=True)
class Document:
    source: str
    text: str


def tokenize(text: str) -> list[str]:
    return [token.casefold() for token in _TOKEN_PATTERN.findall(text)]


def chunk_text(text: str, max_lines: int = 60, overlap: int = 10) -> list[str]:
    if max_lines < 1 or overlap < 0 or overlap >= max_lines:
        raise ValueError("max_lines must be positive and overlap must be smaller than max_lines")

    lines = text.splitlines()
    step = max_lines - overlap
    chunks = []
    for start in range(0, len(lines), step):
        chunk = "\n".join(lines[start : start + max_lines]).strip()
        if chunk:
            chunks.append(chunk)
    return chunks


def load_documents(root: Path) -> list[Document]:
    documents = []
    for path in sorted(root.rglob("*.py")):
        relative_path = path.relative_to(root)
        if any(
            part in _EXCLUDED_DIRECTORIES or part.startswith(".")
            for part in relative_path.parts
        ):
            continue
        text = path.read_text(encoding="utf-8")
        for number, chunk in enumerate(chunk_text(text), start=1):
            documents.append(
                Document(
                    source=f"{relative_path.as_posix()}#chunk-{number}",
                    text=chunk,
                )
            )
    return documents


class DocumentIndex:
    def __init__(self, documents: list[Document]) -> None:
        self._documents = documents
        self._tokens = [tokenize(document.text) for document in documents]
        self._term_frequencies = [Counter(tokens) for tokens in self._tokens]
        self._document_frequencies: Counter[str] = Counter(
            term for tokens in self._tokens for term in set(tokens)
        )
        self._average_length = (
            sum(map(len, self._tokens)) / len(self._tokens) if self._tokens else 0.0
        )

    @classmethod
    def from_directory(cls, root: Path) -> DocumentIndex:
        return cls(load_documents(root))

    def search(self, query: str, limit: int = 4) -> list[dict[str, Any]]:
        query_terms = set(tokenize(query))
        if not query_terms or limit <= 0 or not self._documents:
            return []

        document_count = len(self._documents)
        scored_documents = []
        for index, (document, tokens, frequencies) in enumerate(
            zip(self._documents, self._tokens, self._term_frequencies)
        ):
            if not tokens:
                continue

            score = 0.0
            for term in query_terms:
                term_frequency = frequencies.get(term, 0)
                if not term_frequency:
                    continue
                document_frequency = self._document_frequencies[term]
                inverse_frequency = math.log(
                    1
                    + (document_count - document_frequency + 0.5)
                    / (document_frequency + 0.5)
                )
                length_normalization = 1.5 * (
                    1 - 0.75 + 0.75 * len(tokens) / self._average_length
                )
                score += inverse_frequency * (
                    term_frequency * (1.5 + 1)
                    / (term_frequency + length_normalization)
                )
            if score > 0:
                scored_documents.append((score, document.source, index, document))

        scored_documents.sort(key=lambda result: (-result[0], result[1], result[2]))
        return [
            {
                "source": document.source,
                "text": document.text,
                "score": round(score, 4),
            }
            for score, _, _, document in scored_documents[:limit]
        ]
