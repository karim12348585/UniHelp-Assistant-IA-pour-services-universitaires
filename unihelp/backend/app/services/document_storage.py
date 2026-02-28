"""
Document Storage Service.
Manages document upload, organization, and metadata.
"""
import os
import hashlib
import json
from pathlib import Path
from datetime import datetime
from typing import List, Optional, Dict
import shutil

from ..core.config import settings
from ..models.schemas import DocumentCategory, DocumentMetadata


class DocumentStorageService:
    """
    Handles document storage with organized categorization.
    
    Structure:
    documents/
    ├── reglements/      # Regulations
    ├── procedures/      # Step-by-step procedures  
    ├── faq/             # Frequently asked questions
    └── notes_internes/  # Internal notes
    """
    
    def __init__(self):
        self.base_path = settings.documents_dir
        self.metadata_file = self.base_path / "metadata.json"
        self._ensure_structure()
        self._load_metadata()
    
    def _ensure_structure(self):
        """Create directory structure if not exists."""
        for category in DocumentCategory:
            category_path = self.base_path / category.value
            category_path.mkdir(parents=True, exist_ok=True)
    
    def _load_metadata(self):
        """Load document metadata from JSON file."""
        if self.metadata_file.exists():
            with open(self.metadata_file, 'r', encoding='utf-8') as f:
                self.metadata = json.load(f)
        else:
            self.metadata = {}
    
    def _save_metadata(self):
        """Save metadata to JSON file."""
        with open(self.metadata_file, 'w', encoding='utf-8') as f:
            json.dump(self.metadata, f, ensure_ascii=False, indent=2, default=str)
    
    def _generate_doc_id(self, filename: str, content: bytes) -> str:
        """Generate unique document ID."""
        hash_input = f"{filename}{len(content)}{datetime.now().isoformat()}"
        return hashlib.md5(hash_input.encode()).hexdigest()[:12]
    
    async def upload_document(
        self,
        filename: str,
        content: bytes,
        category: DocumentCategory,
        keywords: List[str] = None,
        summary: str = None
    ) -> DocumentMetadata:
        """
        Upload and store a document.
        
        Args:
            filename: Original filename
            content: File content in bytes
            category: Document category
            keywords: Optional list of keywords
            summary: Optional document summary
            
        Returns:
            DocumentMetadata with document info
        """
        doc_id = self._generate_doc_id(filename, content)
        category_path = self.base_path / category.value
        
        # Save file
        file_path = category_path / f"{doc_id}_{filename}"
        with open(file_path, 'wb') as f:
            f.write(content)
        
        # Create metadata
        now = datetime.now()
        metadata = DocumentMetadata(
            id=doc_id,
            title=Path(filename).stem.replace('_', ' ').replace('-', ' ').title(),
            category=category,
            filename=filename,
            upload_date=now,
            last_updated=now,
            file_size=len(content),
            keywords=keywords or [],
            summary=summary
        )
        
        # Store metadata
        self.metadata[doc_id] = metadata.model_dump()
        self._save_metadata()
        
        return metadata
    
    def get_document(self, doc_id: str) -> Optional[Dict]:
        """Get document metadata by ID."""
        return self.metadata.get(doc_id)
    
    def get_document_path(self, doc_id: str) -> Optional[Path]:
        """Get the file path for a document."""
        if doc_id not in self.metadata:
            return None
        
        doc_meta = self.metadata[doc_id]
        category = doc_meta['category']
        filename = doc_meta['filename']
        
        return self.base_path / category / f"{doc_id}_{filename}"
    
    def list_documents(
        self,
        category: Optional[DocumentCategory] = None
    ) -> List[DocumentMetadata]:
        """List all documents, optionally filtered by category."""
        docs = []
        for doc_id, meta in self.metadata.items():
            if category is None or meta['category'] == category.value:
                docs.append(DocumentMetadata(**meta))
        return sorted(docs, key=lambda x: x.upload_date, reverse=True)
    
    def delete_document(self, doc_id: str) -> bool:
        """Delete a document by ID."""
        if doc_id not in self.metadata:
            return False
        
        # Delete file
        file_path = self.get_document_path(doc_id)
        if file_path and file_path.exists():
            file_path.unlink()
        
        # Remove metadata
        del self.metadata[doc_id]
        self._save_metadata()
        
        return True
    
    def get_all_document_paths(self) -> List[Path]:
        """Get paths to all stored documents."""
        paths = []
        for doc_id in self.metadata:
            path = self.get_document_path(doc_id)
            if path and path.exists():
                paths.append(path)
        return paths
    
    def get_documents_by_category(self, category: DocumentCategory) -> List[Path]:
        """Get all document paths in a category."""
        category_path = self.base_path / category.value
        if not category_path.exists():
            return []
        
        paths = []
        for file in category_path.iterdir():
            if file.is_file() and not file.name.startswith('.'):
                paths.append(file)
        return paths
    
    def search_by_keywords(self, keywords: List[str]) -> List[DocumentMetadata]:
        """Search documents by keywords."""
        results = []
        keywords_lower = [k.lower() for k in keywords]
        
        for doc_id, meta in self.metadata.items():
            doc_keywords = [k.lower() for k in meta.get('keywords', [])]
            title_words = meta.get('title', '').lower().split()
            
            # Check for keyword match
            all_words = set(doc_keywords + title_words)
            if any(kw in all_words for kw in keywords_lower):
                results.append(DocumentMetadata(**meta))
        
        return results


# Global instance
document_storage = DocumentStorageService()
