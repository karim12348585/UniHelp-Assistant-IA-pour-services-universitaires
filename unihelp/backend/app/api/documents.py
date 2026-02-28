"""
Document management API endpoints.
"""
from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from typing import List, Optional

from ..models.schemas import (
    DocumentCategory, DocumentMetadata, 
    DocumentUploadResponse, DocumentListResponse
)
from ..services.document_storage import document_storage
from ..services.rag_service import rag_service

router = APIRouter(prefix="/documents", tags=["Documents"])


@router.post("/upload", response_model=DocumentUploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    category: DocumentCategory = Form(...),
    keywords: Optional[str] = Form(None),
    summary: Optional[str] = Form(None)
):
    """
    Upload a document to the knowledge base.
    
    The document will be:
    1. Stored in the appropriate category folder
    2. Indexed for RAG retrieval
    
    Supported formats: PDF, DOCX, TXT, MD
    """
    # Validate file type
    allowed_extensions = {'.pdf', '.docx', '.txt', '.md', '.text'}
    file_ext = '.' + file.filename.split('.')[-1].lower()
    
    if file_ext not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"File type not supported. Allowed: {allowed_extensions}"
        )
    
    try:
        # Read file content
        content = await file.read()
        
        # Parse keywords
        keyword_list = []
        if keywords:
            keyword_list = [k.strip() for k in keywords.split(',')]
        
        # Store document
        metadata = await document_storage.upload_document(
            filename=file.filename,
            content=content,
            category=category,
            keywords=keyword_list,
            summary=summary
        )
        
        # Index for RAG
        doc_path = document_storage.get_document_path(metadata.id)
        chunks_created = 0
        
        if doc_path:
            chunks_created = await rag_service.index_document(
                file_path=doc_path,
                doc_id=metadata.id,
                category=category
            )
        
        return DocumentUploadResponse(
            success=True,
            document_id=metadata.id,
            message=f"Document uploaded and indexed successfully",
            chunks_created=chunks_created
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/", response_model=DocumentListResponse)
async def list_documents(category: Optional[DocumentCategory] = None):
    """
    List all documents, optionally filtered by category.
    """
    documents = document_storage.list_documents(category)
    
    return DocumentListResponse(
        documents=documents,
        total_count=len(documents)
    )


@router.get("/categories")
async def get_categories():
    """
    Get all document categories with descriptions.
    """
    return {
        "reglements": {
            "name": "Règlements",
            "description": "Official regulations and rules",
            "icon": "📜"
        },
        "procedures": {
            "name": "Procédures",
            "description": "Step-by-step procedures",
            "icon": "📋"
        },
        "faq": {
            "name": "FAQ",
            "description": "Frequently asked questions",
            "icon": "❓"
        },
        "notes_internes": {
            "name": "Notes Internes",
            "description": "Internal memos and notes",
            "icon": "📝"
        }
    }


@router.delete("/{doc_id}")
async def delete_document(doc_id: str):
    """
    Delete a document from storage and index.
    """
    # Delete from RAG index
    rag_service.delete_document(doc_id)
    
    # Delete from storage
    success = document_storage.delete_document(doc_id)
    
    if not success:
        raise HTTPException(status_code=404, detail="Document not found")
    
    return {"success": True, "message": "Document deleted"}


@router.post("/reindex")
async def reindex_all():
    """
    Reindex all documents in the knowledge base.
    Useful after manual file changes.
    """
    try:
        results = await rag_service.index_all_documents()
        
        return {
            "success": True,
            "indexed": results,
            "total_chunks": sum(results.values())
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stats")
async def get_stats():
    """
    Get document and index statistics.
    """
    rag_stats = rag_service.get_stats()
    doc_count = len(document_storage.list_documents())
    
    categories_count = {}
    for category in DocumentCategory:
        docs = document_storage.list_documents(category)
        categories_count[category.value] = len(docs)
    
    return {
        "total_documents": doc_count,
        "documents_by_category": categories_count,
        "rag_stats": rag_stats
    }
