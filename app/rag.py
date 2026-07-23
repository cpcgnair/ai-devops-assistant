from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

import chromadb
import ollama

from app.config import settings


@dataclass(frozen=True)
class SearchHit:
    source: str
    text: str
    distance: float | None


class RunbookStore:
    def __init__(self) -> None:
        self.ollama = ollama.Client(host=settings.ollama_host)
        self.client = chromadb.PersistentClient(path=str(settings.chroma_path))
        self.collection = self.client.get_or_create_collection(
            name=settings.chroma_collection,
            metadata={"hnsw:space": "cosine"},
        )

    def _embed(self, texts: str | list[str]) -> list[list[float]]:
        response = self.ollama.embed(model=settings.embed_model, input=texts)
        return response["embeddings"]

    @staticmethod
    def _chunks(text: str, max_chars: int = 1800, overlap: int = 250) -> Iterable[str]:
        clean = text.strip()
        if not clean:
            return
        start = 0
        while start < len(clean):
            end = min(len(clean), start + max_chars)
            if end < len(clean):
                boundary = clean.rfind("\n", start, end)
                if boundary > start + max_chars // 2:
                    end = boundary
            yield clean[start:end].strip()
            if end >= len(clean):
                break
            start = max(end - overlap, start + 1)

    def ingest_directory(self, directory: Path | None = None) -> int:
        directory = directory or settings.knowledge_dir
        documents: list[str] = []
        ids: list[str] = []
        metadata: list[dict[str, str | int]] = []

        for file_path in sorted(directory.glob("**/*")):
            if not file_path.is_file() or file_path.suffix.lower() not in {".md", ".txt"}:
                continue
            for index, chunk in enumerate(self._chunks(file_path.read_text(encoding="utf-8"))):
                documents.append(chunk)
                ids.append(f"{file_path.as_posix()}::{index}")
                metadata.append({"source": file_path.as_posix(), "chunk": index})

        if not documents:
            return 0

        embeddings = self._embed(documents)
        self.collection.upsert(ids=ids, documents=documents, embeddings=embeddings, metadatas=metadata)
        return len(documents)

    def search(self, query: str, limit: int = 3) -> list[SearchHit]:
        count = self.collection.count()
        if count == 0:
            return []
        result = self.collection.query(
            query_embeddings=self._embed(query),
            n_results=min(limit, count),
            include=["documents", "metadatas", "distances"],
        )
        docs = (result.get("documents") or [[]])[0]
        metas = (result.get("metadatas") or [[]])[0]
        distances = (result.get("distances") or [[]])[0]
        hits: list[SearchHit] = []
        for text, meta, distance in zip(docs, metas, distances):
            hits.append(SearchHit(source=str((meta or {}).get("source", "unknown")), text=text, distance=distance))
        return hits

    def search_as_text(self, query: str, limit: int = 3) -> str:
        hits = self.search(query, limit)
        if not hits:
            return "No indexed runbook matched. Run: python -m scripts.ingest"
        sections = []
        for i, hit in enumerate(hits, 1):
            sections.append(f"[Runbook {i}: {hit.source}]\n{hit.text}")
        return "\n\n---\n\n".join(sections)
