# 🎓 UniHelp — AI-Powered University Assistant

> **Intelligent assistant for university administrative services, built with RAG (Retrieval-Augmented Generation) and powered by NVIDIA NIM.**

UniHelp helps students at the **Institut International de Technologie (IIT)** get instant, accurate answers about administrative procedures, regulations, scholarships, and more — all sourced from official university documents.

---

## 🔌 Plug-and-Play Integration with IIT's Website

UniHelp was designed from the ground up with **modularity** as a core principle, making it exceptionally easy to integrate into IIT's existing web infrastructure — with minimal configuration and zero disruption to current systems.


- **Decoupled backend** — The FastAPI backend runs as a standalone microservice on any server or container. It exposes a clean REST API that any frontend (existing or new) can consume without modification.
- **Zero frontend dependencies** — The chat UI is built with vanilla HTML/CSS/JS, requiring no framework alignment with IIT's current web stack.
- **Category-aware document system** — IIT administrators can organize and upload official documents (PDFs, DOCX, Markdown) through a dedicated admin dashboard, with no developer involvement needed for content updates.
- **Configurable via environment variables** — All integration-specific settings (API base URL, model choice, document paths) are managed through a single `.env` file, making deployment to IIT's infrastructure straightforward.

> **In short:** Embed the widget on your existing pages in minutes, or deploy the full chat interface as a standalone portal — UniHelp adapts to IIT's needs, not the other way around.

---

## 📑 Table of Contents

- [Plug-and-Play Integration with IIT's Website](#-plug-and-play-integration-with-iits-website)
- [Overview](#-overview)
- [Key Features](#-key-features)
- [Architecture](#-architecture)
  - [Project Structure](#project-structure)
  - [System Diagram](#system-diagram)
- [RAG Pipeline — Deep Dive](#-rag-pipeline--deep-dive)
  - [Document Ingestion & Chunking](#1-document-ingestion--chunking)
  - [Dual Indexing (FAISS + BM25)](#2-dual-indexing-faiss--bm25)
  - [Intent Detection & Category Routing](#3-intent-detection--category-routing)
  - [Hybrid Search & Reciprocal Rank Fusion](#4-hybrid-search--reciprocal-rank-fusion)
  - [Context Assembly & LLM Generation](#5-context-assembly--llm-generation)
- [AI Agent & Tools](#-ai-agent--tools)
- [Email Generation](#-email-generation)
- [Security & Safety](#-security--safety)
- [Frontend](#-frontend)
  - [Chat Interface](#chat-interface)
  - [Landing Page / Widget](#landing-page--widget)
  - [Admin Dashboard](#admin-dashboard)
- [API Reference](#-api-reference)
- [Getting Started](#-getting-started)
  - [Prerequisites](#prerequisites)
  - [Backend Setup](#backend-setup)
  - [Frontend Setup](#frontend-setup)
  - [Quick Demo](#quick-demo)
- [Configuration](#-configuration)
- [Tech Stack](#-tech-stack)
- [Document Categories](#-document-categories)
- [License](#-license)

---

## 🎯 Overview

UniHelp is a **full-stack AI assistant** that combines:

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **LLM** | Meta LLaMA 3.1 70B via NVIDIA NIM | Natural language understanding & generation |
| **Retrieval** | FAISS (semantic) + BM25 (keyword) | Hybrid search over university documents |
| **Embeddings** | `paraphrase-multilingual-MiniLM-L12-v2` | Multilingual (French/English) vector embeddings |
| **Backend** | FastAPI (Python) | REST API, document management, orchestration |
| **Frontend** | Vanilla HTML/CSS/JS | Chat UI, admin dashboard, embeddable widget |

The system indexes official university documents (PDFs, DOCX, Markdown, TXT), detects the student's intent, retrieves the most relevant passages using hybrid search, and generates a cited, professional response.

---

## ✨ Key Features

- **🔌 Easy Website Integration** — Embeddable widget deployable with a single `<script>` tag on any existing web page
- **🔍 Hybrid RAG Search** — BM25 keyword search + FAISS semantic search merged via Reciprocal Rank Fusion
- **🧠 Intent-Aware Routing** — Automatically detects query category (regulations, procedures, FAQ, internal notes) for targeted retrieval
- **📧 Email Generator** — Generates professional administrative emails (attestation requests, internship applications, grade complaints, etc.)
- **🛡️ Sensitive Data Filtering** — Automatically redacts personal data (student IDs, emails, passwords) from LLM outputs
- **🌍 Bilingual Support** — French and English queries & responses
- **📋 Source Citations** — Every answer cites the official document it came from
- **📱 Embeddable Widget** — Drop-in chat widget for any website
- **⚙️ Admin Dashboard** — Upload, manage, reindex, and monitor documents — no developer needed for content updates
- **🔄 Hot Reindexing** — Reindex all documents without downtime
- **⏰ 24/7 Availability** — Instant answers without waiting for office hours

---

## 🏗️ Architecture

### Project Structure

```
unihelp/
├── backend/                          # FastAPI server
│   ├── .env                          # Environment variables (API keys, paths)
│   ├── .env.example                  # Example environment configuration
│   ├── requirements.txt              # Python dependencies
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                   # FastAPI app entry point, lifespan, routes
│   │   ├── api/
│   │   │   ├── chat.py               # Chat & email generation endpoints
│   │   │   └── documents.py          # Document CRUD & reindex endpoints
│   │   ├── core/
│   │   │   └── config.py             # Pydantic settings (env-based config)
│   │   ├── models/
│   │   │   └── schemas.py            # Pydantic models (request/response schemas)
│   │   └── services/
│   │       ├── agent.py              # AI Agent with tool orchestration
│   │       ├── document_storage.py   # Document file management & metadata
│   │       ├── email_generator.py    # Email template engine
│   │       ├── nvidia_llm.py         # NVIDIA NIM API client
│   │       └── rag_service.py        # RAG pipeline (chunking, indexing, search)
│   └── data/
│       └── chromadb/                 # FAISS index & metadata persistence
│
├── documents/                        # Knowledge base (source documents)
│   ├── metadata.json                 # Document metadata registry
│   ├── reglements/                   # 📜 Regulations & rules
│   ├── procedures/                   # 📋 Step-by-step procedures
│   ├── faq/                          # ❓ Frequently asked questions
│   └── notes_internes/               # 📝 Internal notes & memos
│
├── frontend/
│   ├── chat/
│   │   └── index.html                # Full-screen chat interface
│   ├── widget/
│   │   ├── index.html                # Landing page with embedded demo
│   │   ├── vite.config.js            # Vite config for widget build
│   │   └── src/
│   │       └── unihelp.js            # Embeddable widget source
│   └── admin/
│       └── index.html                # Admin dashboard (document management)
│
├── start_backend.bat                 # Windows startup script
├── start_backend.sh                  # Linux/macOS startup script
├── start_demo.bat                    # Full demo launcher (backend + browsers)
└── README.md                         # This file
```

### System Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                        FRONTEND                                  │
│  ┌──────────┐   ┌──────────────┐   ┌────────────────────┐      │
│  │ Chat UI  │   │ Admin Panel  │   │ Widget / Landing   │      │
│  └─────┬────┘   └──────┬───────┘   └─────────┬──────────┘      │
│        │               │                      │                  │
└────────┼───────────────┼──────────────────────┼──────────────────┘
         │               │                      │
         ▼               ▼                      ▼
┌─────────────────────────────────────────────────────────────────┐
│                    FastAPI Backend                                │
│                                                                  │
│  ┌──────────────┐   ┌───────────────────┐                       │
│  │ /api/v1/chat │   │ /api/v1/documents │                       │
│  └──────┬───────┘   └────────┬──────────┘                       │
│         │                    │                                   │
│         ▼                    ▼                                   │
│  ┌─────────────────────────────────────────┐                    │
│  │            UniHelp Agent                 │                    │
│  │  ┌─────────┐ ┌──────────┐ ┌──────────┐ │                    │
│  │  │ Intent  │ │  Email   │ │Sensitive │ │                    │
│  │  │Detector │ │Generator │ │ Filter   │ │                    │
│  │  └────┬────┘ └──────────┘ └──────────┘ │                    │
│  └───────┼─────────────────────────────────┘                    │
│          │                                                       │
│          ▼                                                       │
│  ┌─────────────────────────────────────────┐                    │
│  │           RAG Pipeline                   │                    │
│  │                                          │                    │
│  │  ┌────────────┐    ┌───────────────┐    │                    │
│  │  │SmartChunker│    │Intent Detector│    │                    │
│  │  └─────┬──────┘    └───────┬───────┘    │                    │
│  │        │                   │             │                    │
│  │        ▼                   ▼             │                    │
│  │  ┌──────────┐      ┌──────────┐         │                    │
│  │  │  FAISS   │      │  BM25    │         │                    │
│  │  │(semantic)│      │(keyword) │         │                    │
│  │  └─────┬────┘      └────┬─────┘         │                    │
│  │        │                │                │                    │
│  │        └───────┬────────┘                │                    │
│  │                ▼                         │                    │
│  │  ┌──────────────────────┐               │                    │
│  │  │ Reciprocal Rank      │               │                    │
│  │  │ Fusion (RRF)         │               │                    │
│  │  └───────────┬──────────┘               │                    │
│  └──────────────┼──────────────────────────┘                    │
│                 │                                                │
│                 ▼                                                │
│  ┌─────────────────────────────┐                                │
│  │    NVIDIA NIM API           │                                │
│  │    LLaMA 3.1 70B Instruct  │                                │
│  └─────────────────────────────┘                                │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🔍 RAG Pipeline — Deep Dive

The RAG pipeline is implemented in [`rag_service.py`](unihelp/backend/app/services/rag_service.py) and is the core of UniHelp's accuracy.

### 1. Document Ingestion & Chunking

The [`SmartChunker`](unihelp/backend/app/services/rag_service.py) class performs **heading-aware chunking** that preserves document structure:

```
Document → Split by headings (##, ###) → Split sections into paragraphs
         → Respect chunk_size (600 chars) with overlap (100 chars)
         → Prepend heading context to each chunk
```

**Strategy:**
1. Split by Markdown headings (`#`, `##`, `###`, `####`) to respect document sections
2. Within each section, split by paragraph boundaries (`\n\n`)
3. If a paragraph exceeds `chunk_size`, split by sentences
4. Add overlap between consecutive chunks for context continuity
5. Each chunk carries its heading as a prefix (e.g., `[Procédure d'inscription]\n...`) so it's self-contained

**Supported formats:**

| Format | Library |
|--------|---------|
| PDF | `pypdf` |
| DOCX | `python-docx` |
| Markdown (.md) | Built-in |
| Text (.txt) | Built-in |

### 2. Dual Indexing (FAISS + BM25)

Every chunk is indexed in **two** systems simultaneously:

| Index | Type | Library | Purpose |
|-------|------|---------|---------|
| **FAISS** `IndexFlatIP` | Semantic (dense) | `faiss-cpu` | Inner-product similarity on normalized embeddings |
| **BM25Okapi** | Keyword (sparse) | `rank_bm25` | TF-IDF-like term frequency matching |

**Embedding model:** [`paraphrase-multilingual-MiniLM-L12-v2`](https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2) — a lightweight multilingual model that supports French and English.

The BM25 index uses a custom **French-aware tokenizer** ([`tokenize()`](unihelp/backend/app/services/rag_service.py)) that:
- Lowercases text
- Extracts alphanumeric tokens (including accented characters: `àâäéèêëïîôùûüÿçœæ`)
- Removes French and English stop words
- Filters tokens with length ≤ 1

### 3. Intent Detection & Category Routing

The [`IntentDetector`](unihelp/backend/app/services/rag_service.py) class maps user queries to document categories **before** searching, enabling targeted retrieval:

| Category | Keywords (samples) | Icon |
|----------|-------------------|------|
| `reglements` | règlement, examen, note, triche, assiduité, sanction | 📜 |
| `procedures` | procédure, demande, attestation, stage, inscription, paiement | 📋 |
| `faq` | question, horaire, contact, bibliothèque, transport | ❓ |
| `notes_internes` | bourse, calendrier, événement, annonce, semestre | 📝 |

**Detection algorithm:**
1. Tokenize the query
2. For each category, compute a score based on:
   - **Exact substring match** in the query → weight `2.0`
   - **Token overlap** with keywords → weight `0.5` per overlapping token
3. Normalize scores by max score
4. Return categories ranked by confidence (threshold: `0.3`)

### 4. Hybrid Search & Reciprocal Rank Fusion

The [`search_with_intent()`](unihelp/backend/app/services/rag_service.py) method orchestrates the full retrieval pipeline:

```
Query
  │
  ├─→ Intent Detection → Primary category
  │
  ├─→ Targeted Search (primary category filter)
  │     ├─→ FAISS semantic search (top k×4 results)
  │     └─→ BM25 keyword search (top k×4 results)
  │           └─→ RRF merge → top k results
  │
  ├─→ Broad Search (no category filter)
  │     ├─→ FAISS semantic search
  │     └─→ BM25 keyword search
  │           └─→ RRF merge → top k results
  │
  └─→ Deduplicate + Sort by score → Final top k
```

**Reciprocal Rank Fusion (RRF)** merges the two ranking lists:

$$\text{RRF}(d) = \sum_{r \in \{semantic, bm25\}} \frac{w_r}{K + \text{rank}_r(d)}$$

Where:
- $w_{semantic} = 0.6$, $w_{bm25} = 0.4$
- $K = 60$ (smoothing constant)

**Confidence levels** are determined by the best RRF score:

| Score Range | Confidence |
|------------|------------|
| ≥ 0.012 | `HIGH` |
| ≥ 0.006 | `MEDIUM` |
| < 0.006 | `LOW` |

### 5. Context Assembly & LLM Generation

Retrieved chunks are assembled into a structured context:

```
[Source: filename.md > Section Heading]
chunk content...

---

[Source: another_file.pdf > Chapter Title]
chunk content...
```

This context is injected into the LLM prompt with strict instructions:
- Respond **only** from provided documents
- Cite sources in brackets (e.g., `[Règlement Intérieur]`)
- Never disclose personal data
- Use formal, professional French (vouvoiement)
- Be concise (3–5 sentences unless steps are needed)

---

## 🤖 AI Agent & Tools

The [`UniHelpAgent`](unihelp/backend/app/services/agent.py) orchestrates the entire response pipeline and has access to the following tools:

| Tool | Description | Trigger |
|------|------------|---------|
| `search_documents(query)` | Search the knowledge base via RAG | Questions about procedures, regulations, etc. |
| `generate_email(type, info, details)` | Generate a professional email | "Write me an email for..." |
| `get_procedure_steps(topic)` | Get step-by-step instructions | "How do I..." / "What are the steps for..." |

**Agent flow:**
1. Detect email intent (if any)
2. Run hybrid RAG search with intent detection
3. Build LLM messages with context and conversation history
4. Call NVIDIA NIM API (LLaMA 3.1 70B, `temperature=0.2` for factual accuracy)
5. Parse response for tool calls (`[TOOL: name]` / `[ARGS: {...}]`)
6. Execute tools and integrate results
7. **Filter sensitive data** from the output
8. Generate suggested follow-up actions
9. Return structured response with sources, confidence level, and suggestions

---

## 📧 Email Generation

UniHelp can generate professional administrative emails for common student requests:

| Email Type | Use Case |
|-----------|----------|
| `attestation` | Request for enrollment certificate |
| `stage` | Internship application / convention |
| `reclamation` | Grade complaint |
| `absence` | Absence justification |
| `bourse` | Scholarship application |
| `inscription` | Registration / enrollment request |

The agent can **extract details from the conversation history** to enrich email content (dates, course names, specific requests), producing a ready-to-send draft.

---

## 🛡️ Security & Safety

The [`_filter_sensitive()`](unihelp/backend/app/services/agent.py) method scrubs LLM output for accidentally leaked sensitive patterns:

| Pattern | Description |
|---------|------------|
| `\b\d{8,}\b` | Long numbers (student IDs, phone numbers) |
| Email regex | Email addresses |
| `mot de passe\|password\|mdp` followed by value | Passwords |

All matches are replaced with `[information masquée]`.

The system prompt also instructs the LLM to:
- Never reveal personal data, grades, or student numbers
- Refuse politely if asked for sensitive information
- Only answer from provided documents

---

## 🖥️ Frontend

### Chat Interface

**Path:** [`frontend/chat/index.html`](unihelp/frontend/chat/index.html)

A full-screen chat application featuring:
- Persistent conversation history
- Sidebar with quick suggestion buttons
- Markdown rendering (code blocks, tables, lists)
- Source document citations inline with responses
- Auto-resizing input textarea
- Mobile-responsive design

### Landing Page / Widget

**Path:** [`frontend/widget/index.html`](unihelp/frontend/widget/index.html)

A marketing landing page featuring:
- Hero section with animated particles
- Feature showcase (RAG, email generation, real-time response)
- Interactive demo chat preview
- "How it works" step-by-step explanation
- Use case gallery
- Live stats fetched from the backend (`/health` endpoint)

The widget can be built as a standalone IIFE bundle via Vite for easy embedding on any existing site:

```bash
cd frontend/widget
npm install
npm run build    # outputs dist/unihelp.iife.js
```

Then embed it anywhere with a single line:

```html
<script src="unihelp.iife.js" data-api="https://your-server:8000"></script>
```

### Admin Dashboard

**Path:** [`frontend/admin/index.html`](unihelp/frontend/admin/index.html)

A document management interface for non-technical staff:
- **Statistics overview** — total documents, chunks indexed, per-category counts
- **Document table** — filterable by category, with delete functionality
- **Upload modal** — drag & drop or file picker, category selection, keywords, summary
- **Reindex button** — trigger full re-indexing of all documents without downtime
- **Toast notifications** — success/error feedback
- **API status indicator** — real-time connection status

---

## 📡 API Reference

Base URL: `http://localhost:8000`

### Chat Endpoints

| Method | Endpoint | Description |
|--------|---------|-------------|
| `POST` | `/api/v1/chat/` | Send a message and get an AI response |
| `POST` | `/api/v1/chat/stream` | Stream a response (future enhancement) |
| `POST` | `/api/v1/chat/generate-email` | Generate a professional email |
| `GET` | `/api/v1/chat/email-types` | List available email templates |

#### `POST /api/v1/chat/`

**Request:**
```json
{
  "message": "Comment demander une attestation de scolarité ?",
  "conversation_history": [
    {"role": "user", "content": "Bonjour"},
    {"role": "assistant", "content": "Bonjour ! Comment puis-je vous aider ?"}
  ],
  "language": "fr"
}
```

**Response:**
```json
{
  "answer": "Pour obtenir une attestation de scolarité, vous devez...",
  "confidence": "high",
  "sources": [
    {
      "title": "demande attestation",
      "category": "procedures",
      "excerpt": "Rendez-vous au bureau des affaires estudiantines...",
      "relevance_score": 0.0142,
      "page": null
    }
  ],
  "suggested_actions": [
    "Souhaitez-vous que je vous génère l'email de demande ?",
    "Voulez-vous connaître les délais de traitement ?"
  ],
  "email_available": true,
  "email_type": "attestation"
}
```

### Document Endpoints

| Method | Endpoint | Description |
|--------|---------|-------------|
| `GET` | `/api/v1/documents/` | List all documents |
| `POST` | `/api/v1/documents/upload` | Upload a new document |
| `DELETE` | `/api/v1/documents/{doc_id}` | Delete a document |
| `POST` | `/api/v1/documents/reindex` | Reindex all documents |
| `GET` | `/api/v1/documents/categories` | Get category definitions |
| `GET` | `/api/v1/documents/stats` | Get document & index statistics |

### Utility Endpoints

| Method | Endpoint | Description |
|--------|---------|-------------|
| `GET` | `/` | API info & available endpoints |
| `GET` | `/health` | Health check with RAG statistics |
| `GET` | `/docs` | Interactive Swagger API documentation |
| `GET` | `/admin` | Serve admin dashboard |
| `GET` | `/widget` | Serve widget landing page |
| `GET` | `/chat` | Serve full chat interface |

---

## 🚀 Getting Started

### Prerequisites

- **Python 3.10+**
- **NVIDIA NIM API key** — Get one at [build.nvidia.com](https://build.nvidia.com/)
- **8 GB+ RAM** (for the embedding model)
- **Node.js 18+** *(optional — only required to build the embeddable widget)*

### Backend Setup

```bash
# 1. Navigate to backend
cd unihelp/backend

# 2. Create virtual environment
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/macOS
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
cp .env.example .env
# Edit .env and add your NVIDIA API key:
# NVIDIA_API_KEY=nvapi-xxxxxxxxxxxxx

# 5. Start the server
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

On startup, the server will:
1. Load the embedding model (`paraphrase-multilingual-MiniLM-L12-v2`)
2. Load or create the FAISS index
3. Index all documents in the `documents/` directory
4. Start serving on `http://localhost:8000`

### Frontend Setup

The frontend is served directly by FastAPI — **no build step required** for basic usage:

| Page | URL |
|------|-----|
| **Chat** | http://localhost:8000/chat |
| **Admin Dashboard** | http://localhost:8000/admin |
| **Widget / Landing** | http://localhost:8000/widget |
| **API Docs** | http://localhost:8000/docs |

You can also open the HTML files directly in your browser for local testing:
- [`frontend/chat/index.html`](unihelp/frontend/chat/index.html)
- [`frontend/admin/index.html`](unihelp/frontend/admin/index.html)
- [`frontend/widget/index.html`](unihelp/frontend/widget/index.html)

### Quick Demo

**Windows:**
```bash
cd unihelp
start_demo.bat
```

**Linux/macOS:**
```bash
cd unihelp
chmod +x start_backend.sh
./start_backend.sh
```

This will start the backend and open the API docs, admin dashboard, and widget demo in your browser automatically.

---

## ⚙️ Configuration

All configuration is managed via environment variables in [`backend/.env`](unihelp/backend/.env):

| Variable | Default | Description |
|----------|---------|-------------|
| `NVIDIA_API_KEY` | *(required)* | Your NVIDIA NIM API key |
| `NVIDIA_API_BASE_URL` | `https://integrate.api.nvidia.com/v1` | NVIDIA NIM endpoint |
| `LLM_MODEL` | `meta/llama-3.1-70b-instruct` | LLM model to use |
| `EMBEDDING_MODEL` | `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` | Embedding model |
| `CHROMA_PERSIST_DIR` | `./data/chromadb` | FAISS index storage path |
| `DOCUMENTS_DIR` | `../documents` | Knowledge base directory |
| `HOST` | `0.0.0.0` | Server host |
| `PORT` | `8000` | Server port |
| `DEBUG` | `true` | Debug mode |

**RAG tuning** (in [`config.py`](unihelp/backend/app/core/config.py)):

| Parameter | Default | Description |
|-----------|---------|-------------|
| `chunk_size` | `600` | Maximum characters per chunk |
| `chunk_overlap` | `100` | Overlap between consecutive chunks |
| `retrieval_k` | `5` | Number of top results to retrieve |

**Hybrid search weights** (in [`rag_service.py`](unihelp/backend/app/services/rag_service.py)):

| Parameter | Default | Description |
|-----------|---------|-------------|
| `SEMANTIC_WEIGHT` | `0.6` | Weight for FAISS semantic results in RRF |
| `BM25_WEIGHT` | `0.4` | Weight for BM25 keyword results in RRF |
| `RRF_K` | `60` | Reciprocal Rank Fusion smoothing constant |

---

## 📦 Tech Stack

### Backend

| Technology | Version | Purpose |
|-----------|---------|---------|
| **FastAPI** | 0.109.0 | Async web framework |
| **Uvicorn** | 0.27.0 | ASGI server |
| **Pydantic** | 2.5.3 | Data validation & settings |
| **HTTPX** | 0.26.0 | Async HTTP client (NVIDIA API) |

### AI / ML

| Technology | Purpose |
|-----------|---------|
| **NVIDIA NIM** (LLaMA 3.1 70B) | Large Language Model inference |
| **Sentence-Transformers** | Multilingual text embeddings |
| **FAISS** (`faiss-cpu`) | Dense vector similarity search |
| **BM25Okapi** (`rank_bm25`) | Sparse keyword search |

### Document Processing

| Technology | Purpose |
|-----------|---------|
| **PyPDF** | PDF text extraction |
| **python-docx** | DOCX text extraction |
| **Jinja2** | Email template rendering |

### Frontend

| Technology | Purpose |
|-----------|---------|
| **Vanilla HTML/CSS/JS** | Zero-dependency UI |
| **Vite** | Widget build tooling (optional) |

---

## 📂 Document Categories

Documents are organized into four categories, stored in the [`documents/`](unihelp/documents/) directory:

| Category | Directory | Description | Icon |
|----------|-----------|-------------|------|
| **Règlements** | `reglements/` | Official regulations, exam rules, discipline policies | 📜 |
| **Procédures** | `procedures/` | Step-by-step administrative procedures | 📋 |
| **FAQ** | `faq/` | Frequently asked questions, contact info, schedules | ❓ |
| **Notes Internes** | `notes_internes/` | Internal memos, scholarship info, announcements | 📝 |

### Adding Documents

**Via Admin Dashboard** *(recommended — no technical knowledge required):*
1. Open http://localhost:8000/admin
2. Click **"Upload Document"**
3. Select file, choose category, add keywords and a short summary
4. Click **Upload** — the document is automatically indexed and instantly searchable

**Via API:**
```bash
curl -X POST http://localhost:8000/api/v1/documents/upload \
  -F "file=@my_document.pdf" \
  -F "category=procedures" \
  -F "keywords=inscription,délais,documents" \
  -F "summary=Procédure d'inscription pour les nouveaux étudiants"
```

**Manually (bulk import):**
1. Place files in the appropriate `documents/<category>/` folder
2. Click **"Reindex"** in the admin dashboard, or call:
```bash
curl -X POST http://localhost:8000/api/v1/documents/reindex
```

---

## 📄 License

This project was built during the **AI Night Challenge** hackathon. All rights reserved.
