# CiteRAG — Source-Grounded Document Knowledge Assistant

A full-stack Retrieval-Augmented Generation (RAG) web application that allows users to upload PDFs and ask questions backed by page-level citations, source snippets, and cosine similarity confidence badges.

## Tech Stack
- **Backend:** Python, FastAPI, LangChain Text Splitters, PyPDF, Google GenAI SDK (`gemini-embedding-001` & `gemini-2.5-flash`)
- **Database:** PostgreSQL (`pgvector` extension via Supabase)
- **Frontend:** React.js (Vite), Tailwind CSS, Axios, Lucide Icons
- **Auth:** JWT (`pyjwt`) with HTTP-only cookies & `bcrypt` password hashing

## Key Features
- **Overlapping Recursive Chunking:** Splits PDFs into `600`-character chunks with `100`-character overlap while preserving page metadata.
- **Semantic Vector Search:** Stores `768`-dimensional embeddings in PostgreSQL (`vector(768)`) and retrieves top-3 chunks using cosine distance (`<=>`).
- **Hallucination Guard:** Enforces a `0.45` similarity threshold and strict context-grounded prompting, improving evaluation benchmark accuracy from **50% to 100%** at **3.16s average latency**.
- **Multi-User Isolation:** JWT-authenticated workspace where each user manages and queries their own uploaded documents.

## Local Setup

### 1. Backend
```bash
cd Backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt