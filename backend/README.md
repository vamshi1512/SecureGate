# SecureGate Backend

FastAPI application for SecureGate. The backend owns project registration, scan orchestration, normalized findings storage, policy evaluation, audit logging, seeded demo data, and Celery worker entry points.

Run locally:

```bash
cp .env.example .env
python3 -m pip install -e '.[dev]'
uvicorn app.main:app --reload --port 8000
```

Useful commands:

```bash
pytest
celery -A app.tasks.celery_app.celery_app worker --loglevel=info
```
