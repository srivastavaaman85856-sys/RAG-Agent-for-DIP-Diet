"""
Document Ingestion Service — loads DIP Diet knowledge base into vector store.
Also handles PDF/URL/text document ingestion.
"""
from __future__ import annotations

import os
from pathlib import Path
from typing import List, Dict, Any, Optional

from loguru import logger

from app.vector_store import get_vector_store
from app.config import get_settings

settings = get_settings()


class DocumentIngestionService:
    """
    Handles ingesting documents from various sources into the vector store.
    Supports: built-in knowledge base, PDF files, plain text, URLs.
    """

    def __init__(self):
        self._vector_store = get_vector_store()

    def ingest_knowledge_base(self) -> int:
        """Load the built-in DIP Diet knowledge base into the vector store."""
        from data.knowledge_base.dip_knowledge import DIP_DIET_DOCUMENTS

        logger.info(f"Ingesting {len(DIP_DIET_DOCUMENTS)} DIP knowledge base documents...")
        indexed = self._vector_store.ingest_documents(DIP_DIET_DOCUMENTS)
        logger.info(f"Knowledge base ingestion complete. {indexed} documents indexed.")
        return indexed

    def ingest_text(
        self,
        text: str,
        title: str = "User Document",
        category: str = "custom",
        source: str = "user_upload",
        chunk_size: int = 500,
        overlap: int = 50,
    ) -> int:
        """Ingest raw text by splitting into chunks."""
        chunks = self._chunk_text(text, chunk_size, overlap)
        documents = []
        for i, chunk in enumerate(chunks):
            documents.append({
                "id": f"custom_{hash(title)}_{i}",
                "title": f"{title} (Part {i+1})",
                "category": category,
                "content": chunk,
                "source": source,
            })
        return self._vector_store.ingest_documents(documents)

    def ingest_pdf(self, file_path: str) -> int:
        """Ingest a PDF file into the vector store."""
        try:
            import pypdf
            path = Path(file_path)
            if not path.exists():
                raise FileNotFoundError(f"PDF not found: {file_path}")

            reader = pypdf.PdfReader(str(path))
            documents = []
            for i, page in enumerate(reader.pages):
                text = page.extract_text()
                if text and text.strip():
                    documents.append({
                        "id": f"pdf_{path.stem}_{i}",
                        "title": f"{path.stem} - Page {i+1}",
                        "category": "pdf_document",
                        "content": text.strip(),
                        "source": str(path.name),
                        "metadata": {"page": i + 1, "file": str(path.name)},
                    })

            if not documents:
                logger.warning(f"No text extracted from PDF: {file_path}")
                return 0

            return self._vector_store.ingest_documents(documents)
        except ImportError:
            logger.error("pypdf not installed. Run: pip install pypdf")
            raise

    def ingest_url(self, url: str) -> int:
        """Ingest content from a URL."""
        try:
            import requests
            from bs4 import BeautifulSoup

            response = requests.get(url, timeout=15)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, "html.parser")
            # Remove scripts/styles
            for tag in soup(["script", "style", "nav", "footer", "header"]):
                tag.decompose()

            text = soup.get_text(separator="\n")
            text = "\n".join(
                line.strip() for line in text.splitlines() if line.strip()
            )

            title = soup.find("title")
            title_text = title.get_text() if title else url

            return self.ingest_text(
                text=text[:5000],  # limit to 5000 chars per URL
                title=title_text,
                category="web_content",
                source=url,
            )
        except Exception as e:
            logger.error(f"Failed to ingest URL {url}: {e}")
            raise

    def _chunk_text(
        self, text: str, chunk_size: int = 500, overlap: int = 50
    ) -> List[str]:
        """Split text into overlapping chunks."""
        words = text.split()
        chunks = []
        i = 0
        while i < len(words):
            chunk = " ".join(words[i : i + chunk_size])
            chunks.append(chunk)
            i += chunk_size - overlap
        return [c for c in chunks if c.strip()]

    def get_indexed_count(self) -> int:
        return self._vector_store.get_document_count()


# Singleton
_ingestion_service = DocumentIngestionService()


def get_ingestion_service() -> DocumentIngestionService:
    return _ingestion_service
