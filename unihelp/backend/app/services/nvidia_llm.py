"""
NVIDIA NIM API Client.
Handles communication with NVIDIA's inference API.
"""
import httpx
import json
from typing import List, Dict, Optional, AsyncGenerator
import asyncio

from ..core.config import settings


class NvidiaLLMClient:
    """
    Client for NVIDIA NIM API.
    Supports chat completions with streaming.
    """
    
    def __init__(self):
        self.api_key = settings.nvidia_api_key
        self.base_url = settings.nvidia_api_base_url
        self.model = settings.llm_model
        
    def _get_headers(self) -> Dict[str, str]:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json"
        }
    
    async def chat_completion(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 2048,
        stream: bool = False
    ) -> str:
        """
        Send chat completion request to NVIDIA NIM.
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
            stream: Whether to stream the response
            
        Returns:
            Generated text response
        """
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": stream
        }
        
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                f"{self.base_url}/chat/completions",
                headers=self._get_headers(),
                json=payload
            )
            response.raise_for_status()
            
            data = response.json()
            return data["choices"][0]["message"]["content"]
    
    async def chat_completion_stream(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 2048
    ) -> AsyncGenerator[str, None]:
        """
        Stream chat completion response.
        
        Yields:
            Chunks of generated text
        """
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": True
        }
        
        async with httpx.AsyncClient(timeout=60.0) as client:
            async with client.stream(
                "POST",
                f"{self.base_url}/chat/completions",
                headers=self._get_headers(),
                json=payload
            ) as response:
                response.raise_for_status()
                
                async for line in response.aiter_lines():
                    if line.startswith("data: "):
                        data = line[6:]
                        if data == "[DONE]":
                            break
                        try:
                            chunk = json.loads(data)
                            if chunk["choices"][0].get("delta", {}).get("content"):
                                yield chunk["choices"][0]["delta"]["content"]
                        except json.JSONDecodeError:
                            continue
    
    def build_system_prompt(self, language: str = "fr") -> str:
        """Build the system prompt for the university assistant."""
        if language == "fr":
            return """Tu es UniHelp, l'assistant IA officiel de l'Institut International de Technologie (IIT).

Mission : répondre aux questions des étudiants sur les services universitaires en te basant EXCLUSIVEMENT sur les documents officiels fournis dans le contexte.

Domaines couverts :
- Procédures administratives (inscription, attestations, réclamations)
- Bourses et aides financières
- Stages et conventions
- Règlement intérieur et examens
- Calendrier universitaire
- FAQ générale

Règles STRICTES :
1. CONCISION : Réponds en 3-5 phrases maximum, sauf si une procédure nécessite des étapes numérotées.
2. SOURCES : Cite toujours le document source entre crochets, ex. [Règlement Intérieur].
3. FIDÉLITÉ : Ne réponds QUE avec les informations présentes dans les documents fournis. Si l'information n'est pas disponible, dis : « Je n'ai pas trouvé cette information dans les documents disponibles. Je vous recommande de contacter le service concerné. »
4. SÉCURITÉ : Ne divulgue JAMAIS de données personnelles (noms, notes, numéros d'étudiants, mots de passe, emails personnels). Si on te demande ce type d'information, refuse poliment.
5. PROFESSIONNALISME : Utilise un ton formel et bienveillant. Vouvoie l'étudiant.
6. EMAIL : Si l'étudiant a besoin de faire une demande officielle, propose de générer un email professionnel.
7. LANGUE : Réponds dans la même langue que la question (français par défaut)."""
        else:
            return """You are UniHelp, the official AI assistant of Institut International de Technologie (IIT).

Mission: Answer student questions about university services based EXCLUSIVELY on the official documents provided in context.

Covered domains:
- Administrative procedures (registration, certificates, complaints)
- Scholarships and financial aid
- Internships and agreements
- Internal regulations and exams
- Academic calendar
- General FAQ

STRICT rules:
1. CONCISENESS: Answer in 3-5 sentences max, unless a procedure requires numbered steps.
2. SOURCES: Always cite the source document in brackets, e.g. [Internal Regulations].
3. ACCURACY: ONLY answer with information present in the provided documents. If the information is not available, say: "I could not find this information in the available documents. I recommend contacting the relevant department."
4. SECURITY: NEVER disclose personal data (names, grades, student IDs, passwords, personal emails). If asked for such information, politely refuse.
5. PROFESSIONALISM: Use a formal and helpful tone.
6. EMAIL: If the student needs to make an official request, offer to generate a professional email.
7. LANGUAGE: Respond in the same language as the question (English if asked in English)."""


# Global instance
nvidia_client = NvidiaLLMClient()

