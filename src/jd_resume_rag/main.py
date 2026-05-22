from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from jd_resume_rag.api.routes.analysis import router as analysis_router
from jd_resume_rag.api.routes.chat import router as chat_router
from jd_resume_rag.api.routes.documents import router as documents_router
from jd_resume_rag.api.routes.health import router as health_router


def create_app() -> FastAPI:
    app = FastAPI(title="JD Resume RAG Assistant")
    templates = Jinja2Templates(directory="templates")
    app.mount("/static", StaticFiles(directory="static"), name="static")

    @app.get("/", response_class=HTMLResponse)
    def index(request: Request):
        return templates.TemplateResponse(request, "index.html", {"request": request})

    app.include_router(health_router)
    app.include_router(documents_router)
    app.include_router(analysis_router)
    app.include_router(chat_router)
    return app


app = create_app()
