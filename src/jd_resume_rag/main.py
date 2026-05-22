from fastapi import FastAPI

from jd_resume_rag.api.routes.analysis import router as analysis_router
from jd_resume_rag.api.routes.chat import router as chat_router
from jd_resume_rag.api.routes.documents import router as documents_router
from jd_resume_rag.api.routes.health import router as health_router


def create_app() -> FastAPI:
    app = FastAPI(title="JD Resume RAG Assistant")
    app.include_router(health_router)
    app.include_router(documents_router)
    app.include_router(analysis_router)
    app.include_router(chat_router)
    return app


app = create_app()
