"""
rag.py — RAG pipeline using ChromaDB with local embedding.
Ingests JSON knowledge base documents and retrieves top-K
relevant chunks for a given user profile query.
"""

import json
import math
import hashlib
import logging
from pathlib import Path
from typing import List

import chromadb
from chromadb import EmbeddingFunction, Embeddings

logger = logging.getLogger(__name__)

KB_PATH = Path(__file__).parent.parent / "knowledge_base"
COLLECTION_NAME = "nutrition_kb"


# ── Embedding Function ─────────────────────────────────────────────────────────


class LocalEmbeddingFunction(EmbeddingFunction):
    """
    Deterministic 128-dim embedding using character n-gram hashing.
    No external downloads, no GPU needed.
    Works offline — suitable for demo and development.
    For production swap with sentence-transformers or OpenAI embeddings.
    """

    DIM = 128

    def __init__(self):
        pass  # required by newer chromadb

    def __call__(self, input: List[str]) -> Embeddings:
        return [self._embed(text) for text in input]

    def _embed(self, text: str) -> List[float]:
        text = text.lower().strip()
        vec = [0.0] * self.DIM
        # Unigrams + bigrams over words
        words = text.split()
        tokens = words + [f"{a}_{b}" for a, b in zip(words, words[1:])]
        for token in tokens:
            h = int(hashlib.sha256(token.encode()).hexdigest(), 16)
            idx = h % self.DIM
            # signed contribution
            sign = 1 if (h >> 128) & 1 else -1
            vec[idx] += sign * 1.0
        # L2 normalise
        norm = math.sqrt(sum(x * x for x in vec)) or 1.0
        return [x / norm for x in vec]


# ── RAG Store ──────────────────────────────────────────────────────────────────


class RAGStore:
    def __init__(self):
        self._client: chromadb.Client | None = None
        self._collection = None
        self._ef = LocalEmbeddingFunction()

    def _get_collection(self):
        if self._collection is None:
            self._client = chromadb.Client()
            self._collection = self._client.get_or_create_collection(
                name=COLLECTION_NAME,
                embedding_function=self._ef,
                metadata={"hnsw:space": "cosine"},
            )
        return self._collection

    # ── Ingestion ──────────────────────────────────────────────────────────────

    def ingest(self) -> int:
        """
        Load all JSON files from knowledge_base/ into ChromaDB.
        Returns total number of documents ingested.
        """
        col = self._get_collection()

        # Skip if already populated
        if col.count() > 0:
            logger.info(
                f"RAG: collection already has {col.count()} docs, skipping ingest"
            )
            return col.count()

        documents, ids, metadatas = [], [], []

        for json_file in KB_PATH.rglob("*.json"):
            try:
                with open(json_file) as f:
                    items = json.load(f)
                for item in items:
                    doc_id = item.get("id", f"{json_file.stem}_{len(ids)}")
                    content = item.get("content", "")
                    if not content:
                        continue
                    documents.append(content)
                    ids.append(doc_id)
                    metadatas.append(
                        {
                            "title": item.get("title", ""),
                            "goal": item.get("goal", ""),
                            "activity": item.get("activity", ""),
                            "source": str(json_file.relative_to(KB_PATH)),
                        }
                    )
            except Exception as e:
                logger.warning(f"RAG: failed to load {json_file}: {e}")

        if documents:
            col.add(documents=documents, ids=ids, metadatas=metadatas)
            logger.info(f"RAG: ingested {len(documents)} documents")

        return len(documents)

    # ── Retrieval ──────────────────────────────────────────────────────────────

    def retrieve(self, query: str, n_results: int = 4) -> str:
        """
        Retrieve the top-K most relevant KB documents for a query.
        Returns a single formatted string ready to inject into the prompt.
        """
        col = self._get_collection()
        if col.count() == 0:
            self.ingest()

        try:
            results = col.query(
                query_texts=[query],
                n_results=min(n_results, col.count()),
            )
        except Exception as e:
            logger.warning(f"RAG retrieval failed: {e}")
            return ""

        chunks = []
        docs = results.get("documents", [[]])[0]
        metas = results.get("metadatas", [[]])[0]
        distances = results.get("distances", [[]])[0]

        for doc, meta, dist in zip(docs, metas, distances):
            title = meta.get("title", "Reference")
            # cosine distance → similarity score
            score = round(1 - dist, 3)
            chunks.append(f"[{title}] (relevance: {score})\n{doc}")

        return "\n\n---\n\n".join(chunks)

    def count(self) -> int:
        return self._get_collection().count()

    def reset(self):
        """Clear the collection (useful for testing)."""
        if self._client:
            self._client.delete_collection(COLLECTION_NAME)
        self._collection = None


# Singleton
rag_store = RAGStore()
