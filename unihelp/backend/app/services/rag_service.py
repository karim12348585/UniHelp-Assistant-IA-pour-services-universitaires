"""
Advanced RAG Pipeline with Hybrid Search.
BM25 (keyword) + FAISS (semantic) + Intent-based category routing.
"""
import os
import json
import pickle
import math
from pathlib import Path
from typing import List, Dict, Optional, Tuple, Set
import hashlib
import re
from collections import Counter

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer
from rank_bm25 import BM25Okapi

from ..core.config import settings
from ..models.schemas import DocumentCategory, SourceDocument, ConfidenceLevel


# ---------------------------------------------------------------------------
# Tokenizer for BM25 (French‑aware)
# ---------------------------------------------------------------------------
FRENCH_STOP = {
    "le", "la", "les", "un", "une", "des", "de", "du", "d", "l", "au", "aux",
    "et", "ou", "en", "à", "a", "est", "sont", "ce", "cette", "ces", "que",
    "qui", "je", "tu", "il", "elle", "nous", "vous", "ils", "elles", "on",
    "ne", "pas", "se", "sa", "son", "ses", "leur", "leurs", "dans", "sur",
    "pour", "par", "avec", "sans", "plus", "moins", "très", "tout", "tous",
    "the", "is", "are", "was", "were", "a", "an", "and", "or", "of", "to",
    "in", "for", "on", "with", "at", "by", "from", "it", "this", "that",
    "be", "have", "has", "do", "does", "not", "but", "if", "my", "your",
}


def tokenize(text: str) -> List[str]:
    """Tokenize text for BM25 — lowercase, strip accents from stopwords, keep meaningful tokens."""
    tokens = re.findall(r"[a-zàâäéèêëïîôùûüÿçœæ0-9]+", text.lower())
    return [t for t in tokens if t not in FRENCH_STOP and len(t) > 1]


# ---------------------------------------------------------------------------
# Smart Chunker — section & heading aware
# ---------------------------------------------------------------------------
class SmartChunker:
    """
    Heading-aware chunker that preserves document structure.
    
    Strategy:
    1. Split by markdown headings (##, ###) to respect document sections
    2. Within each section, split by paragraphs
    3. If a section is too long, split with overlap
    4. Each chunk carries its heading context for better retrieval
    """

    def __init__(self, chunk_size: int = 600, chunk_overlap: int = 100):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def split_document(self, text: str, filename: str = "") -> List[Dict]:
        """
        Split a document into chunks preserving heading context.
        Returns list of {content, heading, section_index}.
        """
        # Extract title (first heading or filename)
        doc_title = filename.replace("_", " ").replace("-", " ").replace(".md", "")
        
        # Split into sections by markdown headings
        sections = self._split_by_headings(text)
        
        chunks = []
        for sec_idx, (heading, body) in enumerate(sections):
            if not body.strip():
                continue
            
            # Use heading as context prefix
            heading_ctx = heading.strip() if heading else doc_title
            
            # Split body into paragraphs
            sub_chunks = self._split_section(body)
            
            for i, chunk_text in enumerate(sub_chunks):
                if not chunk_text.strip():
                    continue
                # Prepend heading context so the chunk is self-contained
                enriched = f"[{heading_ctx}]\n{chunk_text.strip()}"
                chunks.append({
                    "content": enriched,
                    "heading": heading_ctx,
                    "section_index": sec_idx,
                    "sub_index": i,
                })
        
        # Fallback: if no chunks produced, return the whole text as one chunk
        if not chunks:
            chunks.append({
                "content": text.strip()[:self.chunk_size * 3],
                "heading": doc_title,
                "section_index": 0,
                "sub_index": 0,
            })
        
        return chunks

    def _split_by_headings(self, text: str) -> List[Tuple[str, str]]:
        """Split text by markdown headings, returning (heading, body) pairs."""
        # Match ## or ### headings
        pattern = r"(^#{1,4}\s+.+$)"
        parts = re.split(pattern, text, flags=re.MULTILINE)
        
        sections = []
        current_heading = ""
        current_body = ""
        
        for part in parts:
            if re.match(r"^#{1,4}\s+", part):
                if current_body.strip():
                    sections.append((current_heading, current_body))
                current_heading = part.strip().lstrip("#").strip()
                current_body = ""
            else:
                current_body += part
        
        if current_body.strip():
            sections.append((current_heading, current_body))
        
        if not sections:
            sections.append(("", text))
        
        return sections

    def _split_section(self, text: str) -> List[str]:
        """Split a section into chunks respecting paragraph boundaries."""
        paragraphs = re.split(r"\n\n+", text)
        
        chunks = []
        current = ""
        
        for para in paragraphs:
            para = para.strip()
            if not para:
                continue
            
            if len(current) + len(para) + 2 <= self.chunk_size:
                current += ("\n\n" if current else "") + para
            else:
                if current:
                    chunks.append(current)
                # Handle overly long paragraphs
                if len(para) > self.chunk_size:
                    sentences = re.split(r"(?<=[.!?:;])\s+", para)
                    sub = ""
                    for sent in sentences:
                        if len(sub) + len(sent) + 1 <= self.chunk_size:
                            sub += (" " if sub else "") + sent
                        else:
                            if sub:
                                chunks.append(sub)
                            sub = sent
                    if sub:
                        current = sub
                    else:
                        current = ""
                else:
                    current = para
        
        if current:
            chunks.append(current)
        
        # Add overlap: prepend last N chars of previous chunk to next chunk
        if self.chunk_overlap > 0 and len(chunks) > 1:
            overlapped = [chunks[0]]
            for i in range(1, len(chunks)):
                prev_tail = chunks[i - 1][-self.chunk_overlap:]
                overlapped.append(prev_tail + "\n" + chunks[i])
            chunks = overlapped
        
        return chunks


# ---------------------------------------------------------------------------
# Intent Detector — maps queries to document categories
# ---------------------------------------------------------------------------
class IntentDetector:
    """
    Rule-based + keyword intent detector.
    Maps user queries to document categories for targeted retrieval.
    """

    CATEGORY_KEYWORDS: Dict[DocumentCategory, List[str]] = {
        DocumentCategory.REGLEMENT: [
            "règlement", "reglement", "règle", "discipline", "sanction",
            "examen", "contrôle", "évaluation", "note", "moyenne", "rattrapage",
            "triche", "fraude", "plagiat", "exclusion", "renvoi",
            "assiduité", "présence", "retard", "régime", "validation",
            "regulation", "rule", "exam", "grade", "cheating",
            "comportement", "interdiction", "obligation",
        ],
        DocumentCategory.PROCEDURE: [
            "procédure", "procedure", "comment", "demande", "demander",
            "attestation", "certificat", "stage", "convention", "pfe",
            "réclamation", "reclamation", "absence", "justifier", "justification",
            "inscription", "réinscription", "paiement", "frais", "payer",
            "how to", "request", "apply", "step", "étape",
            "formulaire", "dossier", "document requis", "déposer",
        ],
        DocumentCategory.FAQ: [
            "faq", "question", "fréquente", "frequently",
            "c'est quoi", "qu'est-ce que", "what is",
            "horaire", "contact", "adresse", "téléphone", "email",
            "where", "when", "quand", "où", "combien",
            "bibliothèque", "restaurant", "transport", "parking",
        ],
        DocumentCategory.NOTE_INTERNE: [
            "calendrier", "calendar", "date", "rentrée", "vacance",
            "bourse", "scholarship", "aide", "financière",
            "événement", "event", "cérémonie", "séminaire",
            "annonce", "announcement", "information", "interne",
            "année universitaire", "semestre", "trimestre",
        ],
    }

    @classmethod
    def detect(cls, query: str) -> List[Tuple[DocumentCategory, float]]:
        """
        Detect intent and return ranked categories with confidence scores.
        Returns list of (category, score) sorted by relevance.
        """
        query_lower = query.lower()
        query_tokens = set(tokenize(query))
        scores: Dict[DocumentCategory, float] = {}

        for cat, keywords in cls.CATEGORY_KEYWORDS.items():
            score = 0.0
            for kw in keywords:
                # Exact substring match (high weight)
                if kw in query_lower:
                    score += 2.0
                # Token overlap (lower weight)
                kw_tokens = set(tokenize(kw))
                overlap = len(query_tokens & kw_tokens)
                if overlap > 0:
                    score += overlap * 0.5
            if score > 0:
                scores[cat] = score

        # Normalize scores
        if scores:
            max_score = max(scores.values())
            scores = {k: v / max_score for k, v in scores.items()}

        ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        return ranked if ranked else [(cat, 0.0) for cat in DocumentCategory]


# ---------------------------------------------------------------------------
# Hybrid RAG Service
# ---------------------------------------------------------------------------
class RAGService:
    """
    Advanced RAG with:
    - Smart heading-aware chunking
    - Hybrid retrieval: BM25 (keyword) + FAISS (semantic)
    - Intent-based category routing
    - Reciprocal Rank Fusion for score merging
    """

    # Weights for hybrid scoring
    SEMANTIC_WEIGHT = 0.6
    BM25_WEIGHT = 0.4
    # Reciprocal Rank Fusion constant
    RRF_K = 60

    def __init__(self):
        print("  Loading embedding model...")
        self.embedding_model = SentenceTransformer(settings.embedding_model)
        self.embedding_dim = self.embedding_model.get_sentence_embedding_dimension()

        # Paths
        self.persist_dir = settings.chroma_persist_dir
        self.persist_dir.mkdir(parents=True, exist_ok=True)
        self.index_path = self.persist_dir / "faiss_index.bin"
        self.metadata_path = self.persist_dir / "metadata.pkl"

        # Storage
        self.chunks_data: List[Dict] = []
        self.index: faiss.IndexFlatIP = None

        # BM25 index (rebuilt from chunks_data)
        self.bm25: Optional[BM25Okapi] = None
        self.bm25_corpus: List[List[str]] = []

        # Chunker
        self.chunker = SmartChunker(
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap,
        )

        self.indexed_docs: Set[str] = set()
        self._load_index()

    # ---- persistence ----

    def _load_index(self):
        try:
            if self.index_path.exists() and self.metadata_path.exists():
                self.index = faiss.read_index(str(self.index_path))
                with open(self.metadata_path, "rb") as f:
                    data = pickle.load(f)
                    self.chunks_data = data.get("chunks", [])
                    self.indexed_docs = data.get("indexed_docs", set())
                self._rebuild_bm25()
            else:
                self._create_empty_index()
        except Exception as e:
            print(f"  Error loading index: {e}")
            self._create_empty_index()

    def _create_empty_index(self):
        self.index = faiss.IndexFlatIP(self.embedding_dim)
        self.chunks_data = []
        self.indexed_docs = set()
        self.bm25 = None
        self.bm25_corpus = []

    def _save_index(self):
        try:
            faiss.write_index(self.index, str(self.index_path))
            with open(self.metadata_path, "wb") as f:
                pickle.dump(
                    {"chunks": self.chunks_data, "indexed_docs": self.indexed_docs}, f
                )
        except Exception as e:
            print(f"  Error saving index: {e}")

    def _rebuild_bm25(self):
        """Rebuild BM25 index from current chunks."""
        if not self.chunks_data:
            self.bm25 = None
            self.bm25_corpus = []
            return
        self.bm25_corpus = [tokenize(c["content"]) for c in self.chunks_data]
        self.bm25 = BM25Okapi(self.bm25_corpus)

    # ---- document loading ----

    def _load_document(self, file_path: Path) -> List[Dict]:
        suffix = file_path.suffix.lower()
        try:
            if suffix == ".pdf":
                from pypdf import PdfReader
                reader = PdfReader(str(file_path))
                docs = []
                for i, page in enumerate(reader.pages):
                    text = page.extract_text()
                    if text:
                        docs.append({"page_content": text, "metadata": {"page": i}})
                return docs
            elif suffix == ".docx":
                from docx import Document as DocxDoc
                doc = DocxDoc(str(file_path))
                text = "\n".join(p.text for p in doc.paragraphs)
                return [{"page_content": text, "metadata": {}}]
            else:  # .md .txt .text
                with open(file_path, "r", encoding="utf-8") as f:
                    text = f.read()
                return [{"page_content": text, "metadata": {}}]
        except Exception as e:
            print(f"  Error loading {file_path}: {e}")
            return []

    def _extract_category_from_path(self, file_path: Path) -> DocumentCategory:
        path_str = str(file_path).lower()
        for cat in DocumentCategory:
            if cat.value in path_str:
                return cat
        return DocumentCategory.FAQ

    # ---- indexing ----

    async def index_document(
        self, file_path: Path, doc_id: str, category: DocumentCategory = None
    ) -> int:
        if doc_id in self.indexed_docs:
            return 0

        documents = self._load_document(file_path)
        if not documents:
            return 0

        if category is None:
            category = self._extract_category_from_path(file_path)

        all_chunks = []
        for doc in documents:
            content = doc["page_content"]
            page_num = doc.get("metadata", {}).get("page", 0)

            smart_chunks = self.chunker.split_document(content, file_path.name)
            for sc in smart_chunks:
                all_chunks.append({
                    "content": sc["content"],
                    "metadata": {
                        "doc_id": doc_id,
                        "filename": file_path.name,
                        "category": category.value,
                        "heading": sc.get("heading", ""),
                        "section_index": sc.get("section_index", 0),
                        "page": page_num,
                        "source": str(file_path),
                    },
                })

        if not all_chunks:
            return 0

        # Embed
        texts = [c["content"] for c in all_chunks]
        embeddings = self.embedding_model.encode(texts, normalize_embeddings=True)
        embeddings_np = np.array(embeddings).astype("float32")
        self.index.add(embeddings_np)

        self.chunks_data.extend(all_chunks)
        self.indexed_docs.add(doc_id)

        # Rebuild BM25
        self._rebuild_bm25()
        self._save_index()

        return len(all_chunks)

    async def index_all_documents(self, documents_dir: Path = None) -> Dict[str, int]:
        if documents_dir is None:
            documents_dir = settings.documents_dir

        # Clear existing index for fresh reindex
        self._create_empty_index()

        results = {}
        for category in DocumentCategory:
            cat_path = documents_dir / category.value
            if not cat_path.exists():
                continue
            count = 0
            for fp in sorted(cat_path.iterdir()):
                if fp.is_file() and not fp.name.startswith("."):
                    count += await self.index_document(fp, fp.stem, category)
            results[category.value] = count

        return results

    # ---- hybrid search ----

    def _semantic_search(
        self, query: str, k: int, category_filter: Optional[str] = None
    ) -> List[Tuple[int, float]]:
        """Return (chunk_index, score) from FAISS."""
        if self.index.ntotal == 0:
            return []
        emb = self.embedding_model.encode([query], normalize_embeddings=True)
        emb = np.array(emb).astype("float32")
        n = min(k * 4, self.index.ntotal)
        scores, indices = self.index.search(emb, n)

        results = []
        for i, idx in enumerate(indices[0]):
            if idx == -1:
                continue
            if category_filter and self.chunks_data[idx]["metadata"]["category"] != category_filter:
                continue
            results.append((int(idx), float(scores[0][i])))
        return results

    def _bm25_search(
        self, query: str, k: int, category_filter: Optional[str] = None
    ) -> List[Tuple[int, float]]:
        """Return (chunk_index, score) from BM25."""
        if not self.bm25:
            return []
        tokens = tokenize(query)
        if not tokens:
            return []
        scores = self.bm25.get_scores(tokens)

        indexed = [(i, float(s)) for i, s in enumerate(scores) if s > 0]
        if category_filter:
            indexed = [
                (i, s) for i, s in indexed
                if self.chunks_data[i]["metadata"]["category"] == category_filter
            ]
        indexed.sort(key=lambda x: x[1], reverse=True)
        return indexed[: k * 4]

    def _reciprocal_rank_fusion(
        self,
        semantic_results: List[Tuple[int, float]],
        bm25_results: List[Tuple[int, float]],
        k: int,
    ) -> List[Tuple[int, float]]:
        """Merge rankings using Reciprocal Rank Fusion."""
        rrf_scores: Dict[int, float] = {}

        for rank, (idx, _) in enumerate(semantic_results):
            rrf_scores[idx] = rrf_scores.get(idx, 0) + self.SEMANTIC_WEIGHT / (self.RRF_K + rank + 1)

        for rank, (idx, _) in enumerate(bm25_results):
            rrf_scores[idx] = rrf_scores.get(idx, 0) + self.BM25_WEIGHT / (self.RRF_K + rank + 1)

        ranked = sorted(rrf_scores.items(), key=lambda x: x[1], reverse=True)
        return ranked[:k]

    async def search(
        self,
        query: str,
        k: int = None,
        category_filter: DocumentCategory = None,
    ) -> List[Tuple[str, Dict, float]]:
        """Hybrid search combining BM25 and semantic similarity."""
        if k is None:
            k = settings.retrieval_k

        cat_val = category_filter.value if category_filter else None

        sem = self._semantic_search(query, k, cat_val)
        bm = self._bm25_search(query, k, cat_val)

        fused = self._reciprocal_rank_fusion(sem, bm, k)

        results = []
        for idx, score in fused:
            chunk = self.chunks_data[idx]
            results.append((chunk["content"], chunk["metadata"], score))
        return results

    async def search_with_intent(
        self,
        query: str,
        k: int = None,
    ) -> Tuple[str, List[SourceDocument], ConfidenceLevel, List[str]]:
        """
        Advanced search: detect intent → route to categories → hybrid search → build context.
        
        Returns: (context, sources, confidence, detected_categories)
        """
        if k is None:
            k = settings.retrieval_k

        # 1. Detect intent
        intents = IntentDetector.detect(query)
        detected_cats = [cat.value for cat, sc in intents if sc > 0.3]

        # 2. Search primary category first, then broaden
        all_results: List[Tuple[str, Dict, float]] = []
        seen_contents: Set[str] = set()

        if intents and intents[0][1] > 0.3:
            # Primary category — targeted search
            primary = intents[0][0]
            primary_results = await self.search(query, k=k, category_filter=primary)
            for r in primary_results:
                sig = r[0][:80]
                if sig not in seen_contents:
                    seen_contents.add(sig)
                    all_results.append(r)

        # 3. Also do a broad search (no filter) to catch cross-category info
        broad_results = await self.search(query, k=k)
        for r in broad_results:
            sig = r[0][:80]
            if sig not in seen_contents:
                seen_contents.add(sig)
                all_results.append(r)

        # 4. Take top-k by score
        all_results.sort(key=lambda x: x[2], reverse=True)
        top_results = all_results[:k]

        if not top_results:
            return "", [], ConfidenceLevel.LOW, detected_cats

        # 5. Build context
        context_parts = []
        sources = []
        seen_docs: Set[str] = set()

        for content, metadata, score in top_results:
            heading = metadata.get("heading", "")
            fname = metadata["filename"]
            label = f"{fname} > {heading}" if heading else fname
            context_parts.append(f"[Source: {label}]\n{content}")

            doc_key = metadata["doc_id"]
            if doc_key not in seen_docs:
                seen_docs.add(doc_key)
                sources.append(
                    SourceDocument(
                        title=fname.replace("_", " ").replace("-", " ").replace(".md", ""),
                        category=DocumentCategory(metadata["category"]),
                        excerpt=content[:200] + ("..." if len(content) > 200 else ""),
                        relevance_score=round(score, 4),
                        page=metadata.get("page"),
                    )
                )

        context = "\n\n---\n\n".join(context_parts)

        # 6. Confidence from best semantic score
        best_score = top_results[0][2]
        if best_score >= 0.012:  # RRF scores are small
            confidence = ConfidenceLevel.HIGH
        elif best_score >= 0.006:
            confidence = ConfidenceLevel.MEDIUM
        else:
            confidence = ConfidenceLevel.LOW

        return context, sources, confidence, detected_cats

    # keep backward compat
    async def get_relevant_context(
        self, query: str, k: int = None
    ) -> Tuple[str, List[SourceDocument], ConfidenceLevel]:
        context, sources, confidence, _ = await self.search_with_intent(query, k)
        return context, sources, confidence

    # ---- delete / stats ----

    def delete_document(self, doc_id: str) -> bool:
        if doc_id not in self.indexed_docs:
            return False
        new_chunks = [c for c in self.chunks_data if c["metadata"]["doc_id"] != doc_id]
        if len(new_chunks) == len(self.chunks_data):
            return False

        if new_chunks:
            texts = [c["content"] for c in new_chunks]
            embs = self.embedding_model.encode(texts, normalize_embeddings=True).astype("float32")
            self.index = faiss.IndexFlatIP(self.embedding_dim)
            self.index.add(embs)
        else:
            self._create_empty_index()

        self.chunks_data = new_chunks
        self.indexed_docs.discard(doc_id)
        self._rebuild_bm25()
        self._save_index()
        return True

    def get_stats(self) -> Dict:
        return {
            "total_documents": len(self.indexed_docs),
            "total_chunks": self.index.ntotal if self.index else 0,
            "embedding_model": settings.embedding_model,
            "bm25_ready": self.bm25 is not None,
        }


# Global instance
rag_service = RAGService()
