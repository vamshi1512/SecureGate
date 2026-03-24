.PHONY: backend-install frontend-install backend-dev frontend-dev test-backend test-frontend lint-frontend typecheck-frontend e2e-frontend build-frontend compose-up compose-down test

backend-install:
	cd backend && python3 -m pip install -e '.[dev]'

frontend-install:
	cd frontend && npm ci

backend-dev:
	cd backend && uvicorn app.main:app --reload --port 8000

frontend-dev:
	cd frontend && npm run dev

test-backend:
	cd backend && pytest

test-frontend:
	cd frontend && npm run test:run

lint-frontend:
	cd frontend && npm run lint

typecheck-frontend:
	cd frontend && npm run typecheck

build-frontend:
	cd frontend && npm run build

e2e-frontend:
	cd frontend && npm run test:e2e

compose-up:
	docker compose up --build

compose-down:
	docker compose down -v

test: test-backend lint-frontend test-frontend build-frontend
