# rag_ai



ai-pdf-qa/
│
├── app/
│   ├── main.py
│   │
│   ├── api/
│   │   ├── dependencies.py
│   │   └── routes/
│   │       ├── documents.py
│   │       └── questions.py
│   │
│   ├── schemas/
│   │   ├── document.py
│   │   └── question.py
│   │
│   ├── domain/
│   │   ├── entities/
│   │   │   ├── document.py
│   │   │   └── chunk.py
│   │   │
│   │   └── repositories/
│   │       ├── document_repository.py
│   │       └── vector_repository.py
│   │
│   ├── services/
│   │   ├── document_service.py
│   │   └── question_service.py
│   │
│   ├── infrastructure/
│   │   ├── ai/
│   │   │   └── openai_provider.py
│   │   │
│   │   ├── pdf/
│   │   │   └── pdf_extractor.py
│   │   │
│   │   └── repositories/
│   │       └── postgres_vector_repository.py
│   │
│   ├── core/
│   │   └── config.py
│   │
│   └── db/
│       └── connection.py
│
├── sql/
│   └── schema.sql
│
├── tests/
│   └── test_document_service.py
│
├── .env
├── .env.example
├── .gitignore
└── pyproject.toml
