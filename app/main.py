
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes.documents import router as document_router
from app.api.routes.questions import router as question_router

from app.core.config import get_settings
from app.db.connection import create_db_pool
from app.infrastructure.ai.gemini_provider import GeminiProvider


@asynccontextmanager
async def lifespan(app: FastAPI):

    settings = get_settings()

    # Initialize PostgreSQL connection pool
    app.state.db_pool = await create_db_pool(
        settings.DATABASE_URL
    )

    # Initialize Gemini AI provider
    app.state.ai_provider = GeminiProvider(
        api_key=settings.GEMINI_API_KEY,
        chat_model=settings.GEMINI_CHAT_MODEL,
        embedding_model=settings.GEMINI_EMBEDDING_MODEL,
    )

    app.state.settings = settings

    yield

    # Cleanup resources
    await app.state.ai_provider.close()
    await app.state.db_pool.close()


app = FastAPI(
    title="AI PDF Question Answering",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(document_router)
app.include_router(question_router)


@app.get("/")
async def root():
    return {
        "message": "AI PDF Question Answering API is running."
    }
