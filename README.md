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

## DeepSeek Setup

Set these environment variables to enable real-model mode:

- `APP_DEEPSEEK_API_KEY`
- `APP_DEEPSEEK_BASE_URL`
- `APP_DEEPSEEK_MODEL`

If no key is configured, the app automatically stays in demo fallback mode.

## Evaluate

```bash
python scripts/run_eval.py
```
