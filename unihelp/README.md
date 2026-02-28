# UniHelp - AI Assistant for University Services

## 🎯 Overview
UniHelp is an intelligent AI assistant that helps university students get instant answers about administrative processes, generates professional emails, and provides accurate information based on official university documents.

## ✨ Features
- **Smart Q&A**: RAG-powered answers with source citations
- **Email Generator**: Automatic professional email generation for common requests
- **Document Management**: Organized storage for regulations, procedures, FAQs
- **Embeddable Widget**: White-label widget for easy integration
- **Multilingual**: French & English support

## 🏗️ Architecture
```
unihelp/
├── backend/                 # FastAPI server
│   ├── app/
│   │   ├── api/            # API routes
│   │   ├── core/           # Core configurations
│   │   ├── services/       # Business logic
│   │   │   ├── rag/        # RAG pipeline
│   │   │   ├── agent/      # AI Agent with tools
│   │   │   └── email/      # Email generation
│   │   └── models/         # Data models
│   └── requirements.txt
├── frontend/
│   ├── widget/             # Embeddable chat widget
│   └── admin/              # Admin dashboard
├── documents/              # Knowledge base
│   ├── reglements/
│   ├── procedures/
│   ├── faq/
│   └── notes_internes/
└── data/                   # Vector DB storage
```

## 🚀 Quick Start

### Backend
```bash
cd backend
pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

### Frontend Widget
```bash
cd frontend/widget
npm install
npm run dev
```

### Admin Dashboard
```bash
cd frontend/admin
npm install
npm run dev
```

## 🔧 Configuration
Set your NVIDIA NIM API key in `.env`:
```
NVIDIA_API_KEY=your_key_here
```

## 📦 Tech Stack
- **Backend**: FastAPI, LangChain, ChromaDB
- **LLM**: NVIDIA NIM API
- **Frontend**: Vanilla JS (widget), React (admin)
- **Embeddings**: Sentence-Transformers (multilingual)
