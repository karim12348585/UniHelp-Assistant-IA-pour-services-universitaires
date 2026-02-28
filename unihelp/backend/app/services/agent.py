"""
UniHelp AI Agent.
Orchestrates tool usage for intelligent responses.
"""
import json
import re
from typing import List, Dict, Optional, Tuple
from datetime import datetime

from ..models.schemas import (
    ChatMessage, ChatResponse, SourceDocument, 
    ConfidenceLevel, EmailType, StudentInfo
)
from .nvidia_llm import nvidia_client
from .email_generator import email_engine


def get_rag_service():
    """Get RAG service (lazy import)."""
    from .rag_service import rag_service
    return rag_service


class UniHelpAgent:
    """
    AI Agent that uses tools to answer questions.
    
    Available Tools:
    - search_documents: Search knowledge base using RAG
    - generate_email: Generate professional emails
    - get_email_types: List available email templates
    - extract_student_info: Extract student info from conversation
    """
    
    def __init__(self):
        self.llm = nvidia_client
        self.email_gen = email_engine
        
        # Tool definitions for the LLM
        self.tools_description = """
You have access to the following tools:

1. search_documents(query: str) -> Search the university knowledge base for information about regulations, procedures, FAQ, etc.
   Use this when the user asks about: procedures, regulations, deadlines, requirements, how to do something.

2. generate_email(email_type: str, student_info: dict, details: str) -> Generate a professional administrative email.
   Available email types: attestation, stage, reclamation, absence, bourse, inscription
   Use this when the user wants to write/send a formal request.

3. get_procedure_steps(topic: str) -> Get step-by-step instructions for a procedure.
   Use this when the user asks "how do I..." or "what are the steps for..."

To use a tool, respond with:
[TOOL: tool_name]
[ARGS: {"key": "value"}]
[/TOOL]

After using a tool, analyze the results and provide a helpful response.
"""
    
    async def process_message(
        self,
        message: str,
        conversation_history: List[ChatMessage] = None,
        language: str = "fr"
    ) -> ChatResponse:
        """
        Process a user message and generate a response.
        Uses intent-aware hybrid search (BM25 + semantic) for retrieval.
        """
        conversation_history = conversation_history or []

        # Check for direct email intent
        email_intent = email_engine.detect_email_intent(message)

        # Build context from RAG with intent detection + hybrid search
        rag = get_rag_service()
        context, sources, confidence, detected_cats = await rag.search_with_intent(message)

        # Build messages for LLM
        messages = self._build_messages(
            message,
            conversation_history,
            context,
            language,
            email_intent,
            detected_cats,
        )

        # Get LLM response (low temperature for factual answers)
        response_text = await self.llm.chat_completion(messages, temperature=0.2, max_tokens=1024)

        # Parse response for tool calls
        response_text, tool_results = await self._process_tool_calls(
            response_text,
            language,
        )

        # Post-process: strip sensitive patterns
        response_text = self._filter_sensitive(response_text)

        # Check if we should suggest email generation
        email_available = email_intent is not None

        # Build suggested actions
        suggested_actions = self._get_suggested_actions(
            message,
            response_text,
            email_intent,
            language,
        )

        return ChatResponse(
            answer=response_text,
            confidence=confidence,
            sources=sources,
            suggested_actions=suggested_actions,
            email_available=email_available,
            email_type=email_intent,
        )
    
    # ---- sensitive-info filter ----
    _SENSITIVE_PATTERNS = [
        r"\b\d{8,}\b",              # long numbers (IDs, phone)
        r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b",  # emails
        r"\b(?:mot de passe|password|mdp)\s*[:=]\s*\S+",
    ]

    def _filter_sensitive(self, text: str) -> str:
        """Remove accidentally leaked sensitive patterns from LLM output."""
        import re as _re
        for pat in self._SENSITIVE_PATTERNS:
            text = _re.sub(pat, "[information masquée]", text, flags=_re.IGNORECASE)
        return text

    def _build_messages(
        self,
        user_message: str,
        history: List[ChatMessage],
        context: str,
        language: str,
        email_intent: Optional[EmailType],
        detected_categories: List[str] = None,
    ) -> List[Dict[str, str]]:
        """Build message list for LLM with stricter instructions."""

        messages = [
            {"role": "system", "content": self.llm.build_system_prompt(language)}
        ]

        # Add conversation history (last 6 messages max)
        for msg in history[-6:]:
            messages.append({"role": msg.role, "content": msg.content})

        # Build user message with context
        if context:
            if language == "fr":
                enhanced_message = f"""Voici les extraits pertinents des documents officiels de l'IIT (catégories détectées : {', '.join(detected_categories or [])}):

---
{context}
---

Question de l'étudiant : {user_message}

Consignes de réponse :
- Base-toi UNIQUEMENT sur les documents ci-dessus.
- Sois concis (3-5 phrases max sauf si une liste d'étapes est nécessaire).
- Cite le nom du document source entre crochets.
- Ne divulgue AUCUNE information personnelle, note, ou donnée sensible.
- Si l'information n'est pas dans les documents, dis-le clairement."""
            else:
                enhanced_message = f"""Here are relevant excerpts from official IIT documents (detected categories: {', '.join(detected_categories or [])}):

---
{context}
---

Student question: {user_message}

Response guidelines:
- Base your answer ONLY on the documents above.
- Be concise (3-5 sentences max unless listing steps).
- Cite the source document name in brackets.
- Do NOT disclose any personal information, grades, or sensitive data.
- If the information is not in the documents, say so clearly."""
        else:
            enhanced_message = user_message

        if email_intent:
            if language == "fr":
                email_hint = f"\n\nNote: L'étudiant semble vouloir faire une demande de type '{email_intent.value}'. Propose-lui de générer un email professionnel."
            else:
                email_hint = f"\n\nNote: The student seems to want to make a '{email_intent.value}' request. Offer to generate a professional email."
            enhanced_message += email_hint

        messages.append({"role": "user", "content": enhanced_message})

        return messages
    
    async def _process_tool_calls(
        self,
        response: str,
        language: str
    ) -> Tuple[str, List[Dict]]:
        """Process any tool calls in the response."""
        
        tool_results = []
        
        # Pattern to match tool calls
        tool_pattern = r'\[TOOL:\s*(\w+)\]\s*\[ARGS:\s*({.*?})\]\s*\[/TOOL\]'
        matches = re.findall(tool_pattern, response, re.DOTALL)
        
        for tool_name, args_str in matches:
            try:
                args = json.loads(args_str)
                result = await self._execute_tool(tool_name, args, language)
                tool_results.append({
                    "tool": tool_name,
                    "args": args,
                    "result": result
                })
                
                # Replace tool call with result in response
                tool_call = f"[TOOL: {tool_name}][ARGS: {args_str}][/TOOL]"
                response = response.replace(tool_call, str(result))
                
            except Exception as e:
                print(f"Tool execution error: {e}")
        
        return response, tool_results
    
    async def _execute_tool(
        self,
        tool_name: str,
        args: Dict,
        language: str
    ) -> str:
        """Execute a tool and return results."""
        
        if tool_name == "search_documents":
            query = args.get("query", "")
            rag = get_rag_service()
            results = await rag.search(query, k=3)
            
            if results:
                formatted = []
                for content, meta, score in results:
                    formatted.append(f"[{meta['filename']}]: {content[:300]}...")
                return "\n\n".join(formatted)
            return "No relevant documents found."
        
        elif tool_name == "get_email_types":
            types = self.email_gen.get_available_email_types(language)
            return json.dumps(types, ensure_ascii=False)
        
        elif tool_name == "generate_email":
            # This is handled separately in generate_email endpoint
            return "Email template available. Please provide your information."
        
        return "Unknown tool"
    
    def _get_suggested_actions(
        self,
        message: str,
        response: str,
        email_intent: Optional[EmailType],
        language: str
    ) -> List[str]:
        """Generate suggested follow-up actions."""
        
        actions = []
        
        if email_intent:
            if language == "fr":
                actions.append(f"Générer un email de {email_intent.value}")
            else:
                actions.append(f"Generate {email_intent.value} email")
        
        # Add contextual suggestions based on keywords
        message_lower = message.lower()
        
        suggestions = {
            "fr": {
                "stage": ["Voir les entreprises partenaires", "Consulter le calendrier des stages"],
                "attestation": ["Vérifier les délais", "Liste des documents requis"],
                "inscription": ["Calendrier d'inscription", "Documents requis"],
                "bourse": ["Conditions d'éligibilité", "Date limite de dépôt"],
                "examen": ["Calendrier des examens", "Règlement des examens"],
                "absence": ["Procédure de justification", "Délais à respecter"]
            },
            "en": {
                "internship": ["View partner companies", "Check internship calendar"],
                "certificate": ["Check deadlines", "Required documents list"],
                "registration": ["Registration calendar", "Required documents"],
                "scholarship": ["Eligibility requirements", "Application deadline"],
                "exam": ["Exam schedule", "Exam regulations"],
                "absence": ["Justification procedure", "Deadlines"]
            }
        }
        
        lang_suggestions = suggestions.get(language, suggestions["fr"])
        
        for keyword, sugg_list in lang_suggestions.items():
            if keyword in message_lower:
                actions.extend(sugg_list[:2])
                break
        
        return actions[:4]  # Max 4 suggestions
    
    async def generate_email_from_conversation(
        self,
        email_type: EmailType,
        student_info: StudentInfo,
        conversation_history: List[ChatMessage],
        additional_details: Optional[str] = None,
        language: str = "fr"
    ) -> Dict:
        """
        Generate email using conversation context.
        
        The agent can extract additional details from the conversation
        to enrich the email.
        """
        # If no additional details provided, try to extract from conversation
        if not additional_details and conversation_history:
            # Use LLM to extract relevant details
            extract_prompt = f"""
Based on this conversation, extract any relevant details that should be included in a {email_type.value} email:

Conversation:
{chr(10).join([f"{m.role}: {m.content}" for m in conversation_history[-4:]])}

Extract key details (dates, course names, specific requests) in 1-2 sentences.
If no specific details are found, respond with "None".
"""
            messages = [
                {"role": "system", "content": "You extract key information from conversations."},
                {"role": "user", "content": extract_prompt}
            ]
            
            extracted = await self.llm.chat_completion(messages, temperature=0.1, max_tokens=200)
            
            if extracted.lower().strip() != "none":
                additional_details = extracted
        
        # Generate email
        email_response = self.email_gen.generate_email(
            email_type=email_type,
            student_info=student_info,
            additional_details=additional_details,
            language=language
        )
        
        return email_response


# Global instance
agent = UniHelpAgent()
