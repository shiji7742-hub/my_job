# JD Resume RAG Assistant

Small FastAPI app for JD/resume match analysis and follow-up Q&A with citations.

## Run locally

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -e .[dev]
python -m uvicorn jd_resume_rag.main:app --reload
```

## Test

```bash
python -m pytest -q
```

## Evaluate

```bash
python scripts/run_eval.py
```
