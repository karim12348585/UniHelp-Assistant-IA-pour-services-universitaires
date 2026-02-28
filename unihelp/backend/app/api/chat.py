"""
Chat API endpoints.
"""
from fastapi import APIRouter, HTTPException
from typing import List

from ..models.schemas import (
    ChatRequest, ChatResponse, ChatMessage,
    EmailRequest, EmailResponse, EmailType
)
from ..services.agent import agent
from ..services.email_generator import email_engine

router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post("/", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Send a message to UniHelp and get a response.
    
    The AI will:
    - Search relevant documents using RAG
    - Provide accurate answers with source citations
    - Suggest follow-up actions
    - Offer email generation when appropriate
    """
    try:
        # Convert history to ChatMessage objects
        history = [
            ChatMessage(role=msg.role, content=msg.content)
            for msg in request.conversation_history
        ]
        
        response = await agent.process_message(
            message=request.message,
            conversation_history=history,
            language=request.language
        )
        
        return response
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/generate-email", response_model=EmailResponse)
async def generate_email(request: EmailRequest):
    """
    Generate a professional administrative email.
    
    Available email types:
    - attestation: Certificate of enrollment
    - stage: Internship agreement
    - reclamation: Grade appeal
    - absence: Absence justification
    - bourse: Scholarship inquiry
    - inscription: Registration inquiry
    """
    try:
        response = email_engine.generate_email(
            email_type=request.email_type,
            student_info=request.student_info,
            additional_details=request.additional_details,
            language=request.language
        )
        
        return response
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/email-types")
async def get_email_types(language: str = "fr"):
    """
    Get available email template types.
    """
    return email_engine.get_available_email_types(language)


@router.post("/stream")
async def chat_stream(request: ChatRequest):
    """
    Stream a chat response (for real-time typing effect).
    
    Note: For hackathon demo, we use non-streaming for simplicity.
    This endpoint is here for future enhancement.
    """
    # For now, redirect to regular chat
    return await chat(request)
