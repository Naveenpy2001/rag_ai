# AI PDF Q&A

A FastAPI service for uploading text-based PDF documents and asking questions grounded in their contents. It uses Gemini to create embeddings and answers, and PostgreSQL with [pgvector](https://github.com/pgvector/pgvector) to store and retrieve document chunks.

## Features

- Upload and manage PDF documents (maximum size: 10 MB).
- Extract text, split it into chunks, and create Gemini embeddings.
- Retrieve the most relevant chunks with pgvector similarity search.
- Generate answers using document context and return source page numbers.

## Tech stack

- Python 3.12
- FastAPI and Uvicorn
- PostgreSQL and pgvector
- Google Gemini API
- PyMuPDF

## Requirements

- Python 3.12
- PostgreSQL with the pgvector extension installed
- A Gemini API key

## Setup

Create and activate a virtual environment, then install the application dependencies:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install fastapi "uvicorn[standard]" asyncpg pgvector google-genai pymupdf pydantic-settings python-multipart python-dotenv
```

Create a PostgreSQL database, connect to it, and run this schema:

```sql
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE documents (
    id UUID PRIMARY KEY,
    filename TEXT NOT NULL,
    total_pages INTEGER NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE document_chunks (
    document_id UUID NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    content TEXT NOT NULL,
    page_number INTEGER NOT NULL,
    chunk_index INTEGER NOT NULL,
    embedding vector(1536) NOT NULL
);
```

The vector column is 1536 dimensions to match the output requested from Gemini.

Create a `.env` file in the project root:

```dotenv
DATABASE_URL=postgresql://USER:PASSWORD@localhost:5432/ai_pdf_qa
GEMINI_API_KEY=your-gemini-api-key
GEMINI_CHAT_MODEL=gemini-4-hydrogen
GEMINI_EMBEDDING_MODEL=gemini-embedding-001
CHUNK_SIZE=1000
CHUNK_OVERLAP=150
TOP_K=5
```

Keep `.env` private; it contains your database credentials and API key.

## Run

Start the development server from the project root:

```bash
uvicorn app.main:app --reload
```

- API base URL: `http://127.0.0.1:8000`
- Interactive API docs: `http://127.0.0.1:8000/docs`

## API

### Upload a PDF

```bash
curl -X POST http://127.0.0.1:8000/api/v1/documents/upload \
  -F "file=@./document.pdf"
```

The response includes the document UUID. Use it to retrieve, question, or delete the document.

### Ask a question

```bash
curl -X POST http://127.0.0.1:8000/api/v1/questions/DOCUMENT_UUID \
  -H "Content-Type: application/json" \
  -d '{"question":"What is this document about?"}'
```

The response includes an answer and source page numbers.

### Retrieve or delete a document

```text
GET    /api/v1/documents/{document_id}
DELETE /api/v1/documents/{document_id}
```

## Run tests

Install the test dependencies and run the test suite:

```bash
python -m pip install pytest pytest-asyncio
python -m pytest tests -q
```

## Project structure

```text
app/
├── api/             HTTP routes and dependency wiring
├── core/            Application settings
├── db/              PostgreSQL connection pool
├── domain/          Entities and repository interfaces
├── infrastructure/  Gemini, PDF extraction, and PostgreSQL adapters
├── schemas/         API request and response models
├── services/        Document and question workflows
└── main.py          FastAPI application
tests/               Automated tests
```
