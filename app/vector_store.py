"""
Vector Store Manager — ChromaDB-based persistent vector store
for the DIP Diet RAG Agent.
"""
from __future__ import annotations

import os
import sys
import uuid
from pathlib import Path
from typing import List, Optional, Dict, Any, Tuple

# Suppress Windows symlinks warning from HuggingFace Hub before any imports
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")

from loguru import logger

# ─────────────────────────────────────────────
# Try to import optional heavy deps gracefully
# ─────────────────────────────────────────────
try:
    import chromadb
    from chromadb.config import Settings as ChromaSettings
    # Use ChromaDB's built-in SentenceTransformer embedding function —
    # it already satisfies the internal .name() method requirement.
    from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction
    CHROMA_AVAILABLE = True
except ImportError:
    CHROMA_AVAILABLE = False
    SentenceTransformerEmbeddingFunction = None  # type: ignore
    logger.warning("ChromaDB not installed. Vector store will run in mock mode.")

try:
    from sentence_transformers import SentenceTransformer
    ST_AVAILABLE = True
except ImportError:
    ST_AVAILABLE = False
    logger.warning("sentence-transformers not installed. Embeddings will use mock mode.")

from app.config import get_settings

settings = get_settings()


def _build_embedding_function(model_name: str) -> Any:
    """
    Return a ChromaDB-compatible embedding function.
    Uses ChromaDB's built-in wrapper (lazy — model loads on first call)
    so that server startup is never blocked by a model download.
    Falls back to None (ChromaDB uses its own default) when unavailable.
    """
    if CHROMA_AVAILABLE and SentenceTransformerEmbeddingFunction is not None:
        # lazy=True means the model is NOT downloaded until the first query
        try:
            return SentenceTransformerEmbeddingFunction(
                model_name=model_name,
                device="cpu",
            )
        except TypeError:
            # Older chromadb versions don't support 'device' kwarg
            return SentenceTransformerEmbeddingFunction(model_name=model_name)
    return None


class VectorStoreManager:
    """
    Manages the ChromaDB vector store for DIP diet knowledge retrieval.
    Supports ingestion of documents and semantic similarity search.
    """

    def __init__(self):
        self._client: Optional[Any] = None
        self._collection: Optional[Any] = None
        self._embedding_fn = _build_embedding_function(settings.embedding_model)
        self._initialized = False

    def _get_client(self) -> Any:
        if not CHROMA_AVAILABLE:
            raise RuntimeError("ChromaDB is not installed. Run: pip install chromadb")

        persist_dir = Path(settings.chroma_persist_dir)
        persist_dir.mkdir(parents=True, exist_ok=True)

        return chromadb.PersistentClient(
            path=str(persist_dir),
            settings=ChromaSettings(anonymized_telemetry=False),
        )

    def initialize(self) -> None:
        """Initialize ChromaDB client and get/create the collection."""
        if self._initialized:
            return

        if not CHROMA_AVAILABLE:
            logger.warning("Running in mock mode — ChromaDB unavailable.")
            self._initialized = True
            return

        try:
            self._client = self._get_client()
            # Only pass embedding_function when we have one — if None,
            # ChromaDB will use its own default (also sentence-transformers).
            collection_kwargs: Dict[str, Any] = {
                "name": settings.chroma_collection_name,
                "metadata": {"hnsw:space": "cosine"},
            }
            if self._embedding_fn is not None:
                collection_kwargs["embedding_function"] = self._embedding_fn
            self._collection = self._client.get_or_create_collection(**collection_kwargs)
            count = self._collection.count()
            logger.info(
                f"Vector store initialized. Collection: '{settings.chroma_collection_name}' "
                f"| Documents: {count}"
            )
            self._initialized = True
        except Exception as e:
            logger.error(f"Failed to initialize vector store: {e}")
            raise

    def ingest_documents(
        self,
        documents: List[Dict[str, Any]],
        batch_size: int = 50,
    ) -> int:
        """
        Ingest a list of document dicts into ChromaDB.
        Each dict must have: id, content, title, category, (optional) metadata.
        Returns number of documents indexed.
        """
        if not self._initialized:
            self.initialize()

        if not CHROMA_AVAILABLE or self._collection is None:
            logger.warning(f"Mock ingestion of {len(documents)} documents.")
            return len(documents)

        indexed = 0
        for i in range(0, len(documents), batch_size):
            batch = documents[i : i + batch_size]
            ids, texts, metadatas = [], [], []

            for doc in batch:
                doc_id = doc.get("id", str(uuid.uuid4()))
                content = doc.get("content", "").strip()
                if not content:
                    continue
                meta = {
                    "title": doc.get("title", ""),
                    "category": doc.get("category", ""),
                    "source": doc.get("source", "knowledge_base"),
                }
                meta.update(doc.get("metadata", {}))

                ids.append(doc_id)
                texts.append(content)
                metadatas.append(meta)

            if ids:
                # Upsert — handles duplicates gracefully
                self._collection.upsert(
                    ids=ids,
                    documents=texts,
                    metadatas=metadatas,
                )
                indexed += len(ids)
                logger.debug(f"Indexed batch of {len(ids)} documents.")

        logger.info(f"Total documents indexed: {indexed}")
        return indexed

    def similarity_search(
        self,
        query: str,
        n_results: int = 5,
        filter_category: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """
        Perform semantic similarity search against the vector store.
        Returns a list of result dicts with content, metadata, and score.
        """
        if not self._initialized:
            self.initialize()

        if not CHROMA_AVAILABLE or self._collection is None:
            return self._mock_search(query, n_results)

        where_filter = None
        if filter_category:
            where_filter = {"category": {"$eq": filter_category}}

        try:
            results = self._collection.query(
                query_texts=[query],
                n_results=min(n_results, max(1, self._collection.count())),
                where=where_filter,
                include=["documents", "metadatas", "distances"],
            )
        except Exception as e:
            logger.error(f"Vector search error: {e}")
            return []

        output = []
        docs = results.get("documents", [[]])[0]
        metas = results.get("metadatas", [[]])[0]
        dists = results.get("distances", [[]])[0]

        for doc, meta, dist in zip(docs, metas, dists):
            # ChromaDB cosine distance → similarity score (1 - distance)
            score = round(1.0 - float(dist), 4)
            output.append(
                {
                    "content": doc,
                    "source": meta.get("source", "knowledge_base"),
                    "title": meta.get("title", ""),
                    "category": meta.get("category", ""),
                    "relevance_score": score,
                }
            )

        return output

    def get_document_count(self) -> int:
        if not self._initialized:
            self.initialize()
        if self._collection is None:
            return 0
        return self._collection.count()

    def _mock_search(self, query: str, n_results: int) -> List[Dict[str, Any]]:
        """Fallback mock search when ChromaDB is unavailable."""
        from data.knowledge_base.dip_knowledge import DIP_DIET_DOCUMENTS
        query_lower = query.lower()
        results = []
        for doc in DIP_DIET_DOCUMENTS:
            content_lower = doc["content"].lower()
            title_lower = doc["title"].lower()
            # Simple keyword overlap score
            query_words = set(query_lower.split())
            overlap = sum(1 for w in query_words if w in content_lower or w in title_lower)
            if overlap > 0:
                results.append({
                    "content": doc["content"],
                    "source": "knowledge_base",
                    "title": doc["title"],
                    "category": doc["category"],
                    "relevance_score": min(1.0, overlap * 0.15),
                })
        results.sort(key=lambda x: x["relevance_score"], reverse=True)
        return results[:n_results]


# Singleton
_vector_store = VectorStoreManager()


def get_vector_store() -> VectorStoreManager:
    return _vector_store
