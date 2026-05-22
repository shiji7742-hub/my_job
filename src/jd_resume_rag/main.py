from fastapi import FastAPI

from jd_resume_rag.api.routes.health import router as health_router


def create_app() -> FastAPI:
    app = FastAPI(title="JD Resume RAG Assistant")
    app.include_router(health_router)
    return app


app = create_app()
