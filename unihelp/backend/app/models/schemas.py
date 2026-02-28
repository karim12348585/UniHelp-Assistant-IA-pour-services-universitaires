"""
Pydantic models for API requests and responses.
"""
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from enum import Enum
from datetime import datetime


# ============= Enums =============

class DocumentCategory(str, Enum):
    REGLEMENT = "reglements"
    PROCEDURE = "procedures"
    FAQ = "faq"
    NOTE_INTERNE = "notes_internes"


class EmailType(str, Enum):
    ATTESTATION = "attestation"
    STAGE = "stage"
    RECLAMATION = "reclamation"
    ABSENCE = "absence"
    BOURSE = "bourse"
    INSCRIPTION = "inscription"


class ConfidenceLevel(str, Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


# ============= Chat Models =============

class ChatMessage(BaseModel):
    """Single chat message."""
    role: str = Field(..., description="Message role: 'user' or 'assistant'")
    content: str = Field(..., description="Message content")
    timestamp: datetime = Field(default_factory=datetime.now)


class ChatRequest(BaseModel):
    """Request for chat endpoint."""
    message: str = Field(..., description="User's question or message")
    conversation_history: List[ChatMessage] = Field(
        default=[],
        description="Previous messages in the conversation"
    )
    language: str = Field(default="fr", description="Response language: 'fr' or 'en'")


class SourceDocument(BaseModel):
    """Reference to a source document used in the answer."""
    title: str
    category: DocumentCategory
    excerpt: str
    relevance_score: float
    page: Optional[int] = None


class ChatResponse(BaseModel):
    """Response from chat endpoint."""
    answer: str = Field(..., description="AI-generated answer")
    confidence: ConfidenceLevel = Field(..., description="Confidence level")
    sources: List[SourceDocument] = Field(
        default=[],
        description="Source documents used"
    )
    suggested_actions: List[str] = Field(
        default=[],
        description="Suggested follow-up actions"
    )
    email_available: bool = Field(
        default=False,
        description="Whether an email template is available"
    )
    email_type: Optional[EmailType] = None


# ============= Email Models =============

class StudentInfo(BaseModel):
    """Student information for email generation."""
    nom: str = Field(..., description="Last name")
    prenom: str = Field(..., description="First name")
    email: str = Field(..., description="Student email")
    matricule: Optional[str] = Field(None, description="Student ID")
    filiere: Optional[str] = Field(None, description="Field of study")
    niveau: Optional[str] = Field(None, description="Academic level")
    annee_universitaire: Optional[str] = Field(None, description="Academic year")


class EmailRequest(BaseModel):
    """Request for email generation."""
    email_type: EmailType
    student_info: StudentInfo
    additional_details: Optional[str] = Field(
        None,
        description="Additional context or details"
    )
    language: str = Field(default="fr")


class EmailResponse(BaseModel):
    """Generated email response."""
    subject: str
    body: str
    recipient_suggestion: str
    attachments_needed: List[str] = []


# ============= Document Models =============

class DocumentMetadata(BaseModel):
    """Metadata for a document."""
    id: str
    title: str
    category: DocumentCategory
    filename: str
    upload_date: datetime
    last_updated: datetime
    file_size: int
    keywords: List[str] = []
    summary: Optional[str] = None


class DocumentUploadResponse(BaseModel):
    """Response after document upload."""
    success: bool
    document_id: str
    message: str
    chunks_created: int


class DocumentListResponse(BaseModel):
    """List of documents."""
    documents: List[DocumentMetadata]
    total_count: int


# ============= Analytics Models =============

class QueryAnalytics(BaseModel):
    """Analytics for a query."""
    query: str
    category: Optional[str]
    timestamp: datetime
    response_time_ms: float
    confidence: ConfidenceLevel
    sources_used: int


class AnalyticsSummary(BaseModel):
    """Summary analytics."""
    total_queries: int
    avg_response_time_ms: float
    top_categories: Dict[str, int]
    unanswered_queries: List[str]
    period_start: datetime
    period_end: datetime
