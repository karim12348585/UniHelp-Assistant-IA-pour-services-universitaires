"""
UniHelp FastAPI Application.
Main entry point for the backend server.
"""
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from contextlib import asynccontextmanager

from .api import chat, documents
from .core.config import settings
from .services.rag_service import rag_service

# Frontend paths
FRONTEND_DIR = Path(__file__).resolve().parent.parent.parent / "frontend"


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan events.
    - Startup: Index existing documents
    - Shutdown: Cleanup
    """
    # Startup
    print("🚀 Starting UniHelp...")
    print(f"📁 Documents directory: {settings.documents_dir}")
    print(f"🔍 ChromaDB directory: {settings.chroma_persist_dir}")
    
    # Index existing documents
    try:
        results = await rag_service.index_all_documents()
        total = sum(results.values())
        print(f"✅ Indexed {total} chunks from existing documents")
    except Exception as e:
        print(f"⚠️ Warning: Could not index documents: {e}")
    
    yield
    
    # Shutdown
    print("👋 Shutting down UniHelp...")


# Create FastAPI app
app = FastAPI(
    title="UniHelp API",
    description="""
    🎓 UniHelp - AI Assistant for University Services
    
    An intelligent assistant that helps students with:
    - Administrative procedures and regulations
    - Professional email generation
    - Scholarship and internship information
    - And much more!
    
    Built with RAG (Retrieval-Augmented Generation) for accurate answers
    based on official university documents.
    """,
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware for frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(chat.router, prefix="/api/v1")
app.include_router(documents.router, prefix="/api/v1")


@app.get("/")
async def root():
    """Root endpoint with API info."""
    return {
        "name": "UniHelp API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
        "endpoints": {
            "chat": "/api/v1/chat/",
            "generate_email": "/api/v1/chat/generate-email",
            "documents": "/api/v1/documents/",
            "upload": "/api/v1/documents/upload"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "rag_stats": rag_service.get_stats()
    }


# Serve frontend static files
@app.get("/admin")
async def admin_dashboard():
    """Serve admin dashboard."""
    return FileResponse(FRONTEND_DIR / "admin" / "index.html")

@app.get("/widget")
async def widget_demo():
    """Serve widget demo page."""
    return FileResponse(FRONTEND_DIR / "widget" / "index.html")

@app.get("/widget/src/{filename}")
async def widget_src(filename: str):
    """Serve widget JS source."""
    return FileResponse(FRONTEND_DIR / "widget" / "src" / filename)

@app.get("/chat")
async def chat_page():
    """Serve full-screen chat interface."""
    return FileResponse(FRONTEND_DIR / "chat" / "index.html")
