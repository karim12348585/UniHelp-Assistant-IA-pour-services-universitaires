"""
Email Template Engine.
Generates professional administrative emails.
"""
from typing import Dict, List, Optional
from jinja2 import Environment, BaseLoader
from datetime import datetime

from ..models.schemas import EmailType, StudentInfo, EmailResponse


class EmailTemplateEngine:
    """
    Professional email generator for university administrative requests.
    
    Supports:
    - Attestation requests
    - Internship requests
    - Grade complaints
    - Absence justifications
    - Scholarship inquiries
    - Registration issues
    """
    
    def __init__(self):
        self.jinja_env = Environment(loader=BaseLoader())
        self._init_templates()
    
    def _init_templates(self):
        """Initialize email templates in French and English."""
        
        self.templates = {
            # ========== FRENCH TEMPLATES ==========
            "fr": {
                EmailType.ATTESTATION: {
                    "subject": "Demande d'attestation de scolarité",
                    "body": """Madame, Monsieur,

Je soussigné(e) {{ prenom }} {{ nom }}, étudiant(e) en {{ filiere }} ({{ niveau }}), matricule n° {{ matricule }}, vous prie de bien vouloir m'établir une attestation de scolarité pour l'année universitaire {{ annee_universitaire }}.

{% if additional_details %}
Motif de la demande : {{ additional_details }}
{% endif %}

Je reste à votre disposition pour tout document complémentaire.

Dans l'attente d'une suite favorable, je vous prie d'agréer, Madame, Monsieur, l'expression de mes salutations distinguées.

{{ prenom }} {{ nom }}
Email : {{ email }}
Matricule : {{ matricule }}""",
                    "recipient": "Service de Scolarité",
                    "attachments": ["Copie de la carte d'étudiant"]
                },
                
                EmailType.STAGE: {
                    "subject": "Demande de convention de stage",
                    "body": """Madame, Monsieur,

Je soussigné(e) {{ prenom }} {{ nom }}, étudiant(e) en {{ filiere }} ({{ niveau }}), matricule n° {{ matricule }}, ai l'honneur de solliciter une convention de stage.

{% if additional_details %}
Informations sur le stage :
{{ additional_details }}
{% endif %}

Je vous serais reconnaissant(e) de bien vouloir traiter ma demande dans les meilleurs délais.

Veuillez agréer, Madame, Monsieur, l'expression de mes salutations respectueuses.

{{ prenom }} {{ nom }}
Email : {{ email }}
Matricule : {{ matricule }}""",
                    "recipient": "Service des Stages",
                    "attachments": ["Lettre d'acceptation de l'entreprise", "Fiche de renseignements du stage"]
                },
                
                EmailType.RECLAMATION: {
                    "subject": "Réclamation concernant une note",
                    "body": """Madame, Monsieur,

Je soussigné(e) {{ prenom }} {{ nom }}, étudiant(e) en {{ filiere }} ({{ niveau }}), matricule n° {{ matricule }}, me permets de vous adresser cette réclamation concernant ma note.

{% if additional_details %}
Détails de la réclamation :
{{ additional_details }}
{% endif %}

Je sollicite une vérification de ma copie et vous remercie de bien vouloir examiner ma demande.

Dans l'attente de votre réponse, je vous prie d'agréer, Madame, Monsieur, mes salutations distinguées.

{{ prenom }} {{ nom }}
Email : {{ email }}
Matricule : {{ matricule }}""",
                    "recipient": "Service des Examens",
                    "attachments": ["Relevé de notes concerné"]
                },
                
                EmailType.ABSENCE: {
                    "subject": "Justification d'absence",
                    "body": """Madame, Monsieur,

Je soussigné(e) {{ prenom }} {{ nom }}, étudiant(e) en {{ filiere }} ({{ niveau }}), matricule n° {{ matricule }}, vous prie de bien vouloir excuser mon absence.

{% if additional_details %}
Motif de l'absence :
{{ additional_details }}
{% endif %}

Je vous prie de trouver ci-joint les justificatifs nécessaires.

Veuillez agréer, Madame, Monsieur, l'expression de mes salutations respectueuses.

{{ prenom }} {{ nom }}
Email : {{ email }}
Matricule : {{ matricule }}""",
                    "recipient": "Service de Scolarité",
                    "attachments": ["Certificat médical ou justificatif"]
                },
                
                EmailType.BOURSE: {
                    "subject": "Demande d'information sur les bourses",
                    "body": """Madame, Monsieur,

Je soussigné(e) {{ prenom }} {{ nom }}, étudiant(e) en {{ filiere }} ({{ niveau }}), matricule n° {{ matricule }}, souhaite obtenir des informations concernant les bourses d'études disponibles.

{% if additional_details %}
Précisions sur ma demande :
{{ additional_details }}
{% endif %}

Je vous serais reconnaissant(e) de bien vouloir me communiquer les conditions d'éligibilité et les démarches à suivre.

Dans l'attente de votre réponse, je vous prie d'agréer, Madame, Monsieur, mes sincères salutations.

{{ prenom }} {{ nom }}
Email : {{ email }}
Matricule : {{ matricule }}""",
                    "recipient": "Service des Bourses",
                    "attachments": []
                },
                
                EmailType.INSCRIPTION: {
                    "subject": "Demande relative à l'inscription",
                    "body": """Madame, Monsieur,

Je soussigné(e) {{ prenom }} {{ nom }}, {% if matricule %}matricule n° {{ matricule }}, {% endif %}vous contacte concernant mon inscription pour l'année universitaire {{ annee_universitaire }}.

{% if additional_details %}
Objet de ma demande :
{{ additional_details }}
{% endif %}

Je reste à votre entière disposition pour fournir tout document complémentaire.

Veuillez agréer, Madame, Monsieur, l'expression de mes salutations distinguées.

{{ prenom }} {{ nom }}
Email : {{ email }}""",
                    "recipient": "Service des Inscriptions",
                    "attachments": ["Pièce d'identité", "Relevés de notes antérieurs"]
                },
            },
            
            # ========== ENGLISH TEMPLATES ==========
            "en": {
                EmailType.ATTESTATION: {
                    "subject": "Request for Certificate of Enrollment",
                    "body": """Dear Sir/Madam,

I, {{ prenom }} {{ nom }}, a student in {{ filiere }} ({{ niveau }}), student ID {{ matricule }}, kindly request a certificate of enrollment for the academic year {{ annee_universitaire }}.

{% if additional_details %}
Purpose of the request: {{ additional_details }}
{% endif %}

I remain at your disposal for any additional documents required.

Thank you for your attention to this matter.

Best regards,

{{ prenom }} {{ nom }}
Email: {{ email }}
Student ID: {{ matricule }}""",
                    "recipient": "Registrar's Office",
                    "attachments": ["Copy of student ID card"]
                },
                
                EmailType.STAGE: {
                    "subject": "Internship Agreement Request",
                    "body": """Dear Sir/Madam,

I, {{ prenom }} {{ nom }}, a student in {{ filiere }} ({{ niveau }}), student ID {{ matricule }}, am writing to request an internship agreement.

{% if additional_details %}
Internship details:
{{ additional_details }}
{% endif %}

I would be grateful if you could process my request at your earliest convenience.

Thank you for your assistance.

Best regards,

{{ prenom }} {{ nom }}
Email: {{ email }}
Student ID: {{ matricule }}""",
                    "recipient": "Internship Office",
                    "attachments": ["Company acceptance letter", "Internship information form"]
                },
                
                EmailType.RECLAMATION: {
                    "subject": "Grade Appeal Request",
                    "body": """Dear Sir/Madam,

I, {{ prenom }} {{ nom }}, a student in {{ filiere }} ({{ niveau }}), student ID {{ matricule }}, am writing to submit an appeal regarding my grade.

{% if additional_details %}
Appeal details:
{{ additional_details }}
{% endif %}

I kindly request a review of my examination paper.

Thank you for your consideration.

Best regards,

{{ prenom }} {{ nom }}
Email: {{ email }}
Student ID: {{ matricule }}""",
                    "recipient": "Examination Office",
                    "attachments": ["Relevant transcript"]
                },
                
                EmailType.ABSENCE: {
                    "subject": "Absence Justification",
                    "body": """Dear Sir/Madam,

I, {{ prenom }} {{ nom }}, a student in {{ filiere }} ({{ niveau }}), student ID {{ matricule }}, am writing to justify my absence.

{% if additional_details %}
Reason for absence:
{{ additional_details }}
{% endif %}

Please find attached the supporting documents.

Thank you for your understanding.

Best regards,

{{ prenom }} {{ nom }}
Email: {{ email }}
Student ID: {{ matricule }}""",
                    "recipient": "Registrar's Office",
                    "attachments": ["Medical certificate or supporting document"]
                },
                
                EmailType.BOURSE: {
                    "subject": "Scholarship Information Request",
                    "body": """Dear Sir/Madam,

I, {{ prenom }} {{ nom }}, a student in {{ filiere }} ({{ niveau }}), student ID {{ matricule }}, am writing to inquire about available scholarships.

{% if additional_details %}
Additional information:
{{ additional_details }}
{% endif %}

I would be grateful if you could provide me with eligibility requirements and application procedures.

Thank you for your assistance.

Best regards,

{{ prenom }} {{ nom }}
Email: {{ email }}
Student ID: {{ matricule }}""",
                    "recipient": "Financial Aid Office",
                    "attachments": []
                },
                
                EmailType.INSCRIPTION: {
                    "subject": "Registration Inquiry",
                    "body": """Dear Sir/Madam,

I, {{ prenom }} {{ nom }}, {% if matricule %}student ID {{ matricule }}, {% endif %}am writing regarding my registration for the academic year {{ annee_universitaire }}.

{% if additional_details %}
Subject of my inquiry:
{{ additional_details }}
{% endif %}

I remain at your disposal to provide any additional documents.

Thank you for your attention.

Best regards,

{{ prenom }} {{ nom }}
Email: {{ email }}""",
                    "recipient": "Admissions Office",
                    "attachments": ["ID document", "Previous transcripts"]
                },
            }
        }
    
    def generate_email(
        self,
        email_type: EmailType,
        student_info: StudentInfo,
        additional_details: Optional[str] = None,
        language: str = "fr"
    ) -> EmailResponse:
        """
        Generate a professional email from template.
        
        Args:
            email_type: Type of email to generate
            student_info: Student information
            additional_details: Optional additional context
            language: Email language ('fr' or 'en')
            
        Returns:
            EmailResponse with subject, body, recipient suggestion
        """
        # Get template for language and type
        lang_templates = self.templates.get(language, self.templates["fr"])
        template_data = lang_templates.get(email_type)
        
        if not template_data:
            raise ValueError(f"No template found for {email_type} in {language}")
        
        # Prepare template variables
        template_vars = {
            "nom": student_info.nom,
            "prenom": student_info.prenom,
            "email": student_info.email,
            "matricule": student_info.matricule or "N/A",
            "filiere": student_info.filiere or "N/A",
            "niveau": student_info.niveau or "N/A",
            "annee_universitaire": student_info.annee_universitaire or self._get_current_academic_year(),
            "additional_details": additional_details,
            "current_date": datetime.now().strftime("%d/%m/%Y")
        }
        
        # Render body template
        body_template = self.jinja_env.from_string(template_data["body"])
        rendered_body = body_template.render(**template_vars)
        
        return EmailResponse(
            subject=template_data["subject"],
            body=rendered_body,
            recipient_suggestion=template_data["recipient"],
            attachments_needed=template_data.get("attachments", [])
        )
    
    def _get_current_academic_year(self) -> str:
        """Get current academic year string."""
        now = datetime.now()
        year = now.year
        
        # Academic year typically starts in September
        if now.month >= 9:
            return f"{year}/{year + 1}"
        else:
            return f"{year - 1}/{year}"
    
    def get_available_email_types(self, language: str = "fr") -> List[Dict]:
        """Get list of available email types with descriptions."""
        descriptions = {
            "fr": {
                EmailType.ATTESTATION: "Demande d'attestation de scolarité",
                EmailType.STAGE: "Demande de convention de stage",
                EmailType.RECLAMATION: "Réclamation concernant une note",
                EmailType.ABSENCE: "Justification d'absence",
                EmailType.BOURSE: "Demande d'information sur les bourses",
                EmailType.INSCRIPTION: "Demande relative à l'inscription"
            },
            "en": {
                EmailType.ATTESTATION: "Certificate of enrollment request",
                EmailType.STAGE: "Internship agreement request",
                EmailType.RECLAMATION: "Grade appeal",
                EmailType.ABSENCE: "Absence justification",
                EmailType.BOURSE: "Scholarship information",
                EmailType.INSCRIPTION: "Registration inquiry"
            }
        }
        
        lang_desc = descriptions.get(language, descriptions["fr"])
        
        return [
            {"type": email_type.value, "description": desc}
            for email_type, desc in lang_desc.items()
        ]
    
    def detect_email_intent(self, user_message: str) -> Optional[EmailType]:
        """
        Detect if user message implies an email request.
        
        Returns:
            EmailType if detected, None otherwise
        """
        message_lower = user_message.lower()
        
        # Keywords for each email type (French and English)
        keywords = {
            EmailType.ATTESTATION: [
                "attestation", "certificat de scolarité", "certificate", 
                "enrollment", "scolarité"
            ],
            EmailType.STAGE: [
                "stage", "internship", "convention", "pfe", "entreprise"
            ],
            EmailType.RECLAMATION: [
                "réclamation", "reclamation", "note", "grade", "appeal",
                "correction", "erreur note"
            ],
            EmailType.ABSENCE: [
                "absence", "absent", "justifier", "justify", "manqué",
                "missed", "excuser"
            ],
            EmailType.BOURSE: [
                "bourse", "scholarship", "aide financière", "financial aid"
            ],
            EmailType.INSCRIPTION: [
                "inscription", "registration", "inscrire", "register",
                "réinscription"
            ]
        }
        
        for email_type, kws in keywords.items():
            if any(kw in message_lower for kw in kws):
                return email_type
        
        return None


# Global instance
email_engine = EmailTemplateEngine()
