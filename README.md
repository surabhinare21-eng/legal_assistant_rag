# ⚖️ RAG Legal Document Assistant

A full-stack AI-powered legal document management system with semantic search, question answering, case summarization, and voice query support — built on Flask, PostgreSQL, React, and Whisper ASR.

---

## Overview

This system allows lawyers and legal professionals to:

- Upload PDF case documents and contracts
- Extract and index text with AI embeddings
- Ask natural language questions about documents and get AI-generated answers
- Summarize entire legal cases in seconds
- Query documents using their voice (transcribed via Whisper ASR)
- Browse all uploaded documents with status tracking

The system uses **Retrieval-Augmented Generation (RAG)** — when you ask a question, it finds the most semantically relevant chunks from your documents and feeds them to a language model to generate a grounded, contextual answer.

---

## Architecture

```
┌─────────────────────────────────────────────────┐
│                  React Frontend                  │
│              (localhost:3000)                    │
└────────────────────┬────────────────────────────┘
                     │ HTTP
┌────────────────────▼────────────────────────────┐
│                   NGINX :80                      │
│            Reverse Proxy / Load Balancer         │
└────────────────────┬────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────┐
│            Gunicorn WSGI Server                  │
│            Flask App :5000                       │
│  ┌──────────┐ ┌──────────┐ ┌──────────────────┐ │
│  │ PDF      │ │Embedding │ │  LLM Service     │ │
│  │ Service  │ │ Service  │ │ (QA + Summarize) │ │
│  └──────────┘ └──────────┘ └──────────────────┘ │
│  ┌──────────┐ ┌──────────┐                       │
│  │ ASR      │ │  FAISS   │                       │
│  │(Whisper) │ │  Index   │                       │
│  └──────────┘ └──────────┘                       │
└────────────────────┬────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────┐
│           PostgreSQL + pgvector                  │
│   documents | document_chunks | query_logs       │
└─────────────────────────────────────────────────┘
```

**RAG Pipeline:**

```
PDF Upload → Text Extraction → Chunking → Embedding → Store in PostgreSQL
                                                              │
User Query → Embed Query → pgvector Similarity Search → Top K Chunks
                                                              │
                                                     LLM generates Answer
```

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 18, React Router, Axios, React Dropzone |
| Backend | Flask 3, Gunicorn |
| Database | PostgreSQL 16 + pgvector extension |
| Embeddings | sentence-transformers (all-MiniLM-L6-v2) |
| Vector Search | pgvector (HNSW index) + FAISS |
| LLM (QA) | google/flan-t5-large |
| LLM (Summary) | facebook/bart-large-cnn |
| ASR (Voice) | OpenAI Whisper (small) |
| PDF Parsing | pdfplumber |
| Proxy | NGINX 1.24 |
| OS | Ubuntu 22.04 (WSL2) |

---

## Project Structure

```
legal_case_management/
├── app/
│   ├── __init__.py              # Flask app factory
│   ├── models/
│   │   ├── __init__.py
│   │   └── models.py            # SQLAlchemy ORM models
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── upload.py            # POST /api/upload
│   │   ├── query.py             # POST /api/query
│   │   ├── summarize.py         # POST /api/summarize
│   │   ├── voice.py             # POST /api/voice-query
│   │   └── documents.py         # GET  /api/documents
│   ├── services/
│   │   ├── __init__.py
│   │   ├── pdf_service.py       # PDF extraction & chunking
│   │   ├── embedding_service.py # Embeddings + FAISS
│   │   ├── llm_service.py       # QA + summarization
│   │   └── asr_service.py       # Whisper transcription
│   └── utils/
│       ├── __init__.py
│       └── db.py                # SQLAlchemy session management
├── frontend/                    # React application
│   ├── public/
│   ├── src/
│   │   ├── App.js
│   │   ├── App.css
│   │   └── components/
│   │       ├── Documents.js     # Document list
│   │       ├── Upload.js        # PDF upload with drag & drop
│   │       ├── Query.js         # Semantic search & QA
│   │       ├── Summarize.js     # Case summarization
│   │       └── VoiceQuery.js    # Voice recording & transcription
│   └── package.json
├── nginx/
│   └── legal-rag.conf           # NGINX reverse proxy config
├── uploads/                     # Uploaded PDF files
├── logs/
│   ├── access.log
│   └── error.log
├── venv/                        # Python virtual environment
├── requirements.txt
├── gunicorn.conf.py
├── run.py
├── .env
└── README.md
```

---

## Prerequisites

- Windows 11 with WSL2 enabled
- Ubuntu 22.04 (via WSL2)
- Python 3.12
- Node.js 20.x
- 8GB RAM minimum (16GB recommended for LLM inference)
- 10GB free disk space (for models)



## Running the Application

**Terminal 1 — Start services and backend:**

```bash
sudo service postgresql start
sudo service nginx start

cd ~/legal_case_management
source venv/bin/activate
gunicorn -c gunicorn.conf.py run:app
```

**Terminal 2 — Start React frontend:**

```bash
cd ~/legal_case_management/frontend
npm start
```

Open your browser at `http://localhost:3000`

**Or use the start script:**

```bash
# Create start.sh
cat > ~/legal_case_management/start.sh << 'EOF'
#!/bin/bash
sudo service postgresql start
sudo service nginx start
cd ~/legal_case_management
source venv/bin/activate
gunicorn -c gunicorn.conf.py run:app
EOF

chmod +x ~/legal_case_management/start.sh
./start.sh
```





*Built with Flask, PostgreSQL, pgvector, sentence-transformers, Whisper, and React.*
