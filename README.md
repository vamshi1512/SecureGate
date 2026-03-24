# SecureGate

SecureGate is a portfolio-grade DevSecOps platform for repository and container scanning, policy enforcement, trend tracking, remediation workflow, and premium security operations visibility.

## Highlights

- FastAPI backend with async SQLAlchemy, PostgreSQL, Redis, Celery, structured errors, seeded demo data, and a normalized scan result model
- Scan pipeline abstractions for code, dependency, container, and secret analysis with Semgrep- and Trivy-style adapters
- Policy engine with blocking and advisory rules, CI gate simulation, scan comparisons, and accepted-risk workflow support
- React + TypeScript frontend with Tailwind, shadcn-style primitives, Recharts, dark/light theme, dense admin tables, and operator-focused detail views
- Docker, Docker Compose, backend/frontend tests, Playwright smoke coverage, and GitHub Actions CI

## Screenshots

![Dashboard](docs/screenshots/dashboard.png)

![Governance](docs/screenshots/governance.png)

## Architecture

```mermaid
flowchart LR
  UI["React Admin Console"] --> API["FastAPI API"]
  API --> PG["PostgreSQL"]
  API --> Redis["Redis"]
  Worker["Celery Worker"] --> Redis
  Worker --> API
  Worker --> PG
  API --> Scan["Scan Orchestrator"]
  Scan --> Code["Code Scan"]
  Scan --> Deps["Dependency Scan"]
  Scan --> Image["Container Scan"]
  Scan --> Secrets["Secret Scan"]
  API --> Policy["Policy Engine"]
  API --> Audit["Audit Log"]
```

## Product Capabilities

- Project and repository registration with image metadata, owner team, policy selection, and tiering
- Scan execution pipeline for code, dependency, container, and secret analysis
- Findings management with severity, category, file path, owner assignment, accepted risk notes, and remediation notes
- Policy enforcement for fail/pass/advisory decisions, including reachable and newly introduced criticals
- Dashboard views for severity distribution, trend over time, most vulnerable projects, and compliance status
- Scan history and comparison between runs
- Audit trail for project creation, scan execution, and finding workflow actions
- Demo CI integration simulation showing whether a pipeline would be blocked
- Seeded demo repositories, users, policies, and historical scan runs

## Demo Accounts

- `admin@securegate.dev` / `Admin123!`
- `analyst@securegate.dev` / `Analyst123!`
- `viewer@securegate.dev` / `Viewer123!`
- `owner@securegate.dev` / `Owner123!`

## Demo Projects

- `Checkout Core`: Python payment service with code execution, outdated dependencies, image hardening gaps, and secret exposure
- `Identity Broker`: Go auth edge with shell execution, stale JWT dependency, and leaked broker token
- `Supply Chain Builder`: Artifact builder with template execution risk, remote Dockerfile fetches, and accepted-risk image posture
- `Ops Portal`: TypeScript admin surface with stale npm packages and client-side execution sinks

## Repository Layout

```text
SecureGate/
├── backend/                  FastAPI app, scan adapters, Celery jobs, demo assets, tests
├── frontend/                 React console, unit tests, Playwright smoke
├── docs/screenshots/         README assets
├── docker-compose.yml        Full local stack
└── .github/workflows/ci.yml  Backend + frontend CI
```

## Local Development

### Quick Start

```bash
make backend-install
make frontend-install
make test
```

### Backend

```bash
cd backend
cp .env.example .env
python3 -m pip install -e '.[dev]'
uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
cp .env.example .env
npm install
npm run dev
```

### Full Stack with Docker Compose

```bash
docker compose up --build
```

Endpoints:

- UI: `http://localhost:8080`
- API: `http://localhost:8000`
- OpenAPI docs: `http://localhost:8000/docs`
- Health: `http://localhost:8000/api/v1/system/health`

## Testing

```bash
cd backend && pytest
cd frontend && npm run typecheck
cd frontend && npm run test:run
cd frontend && npm run lint
cd frontend && npm run build
cd frontend && npm run test:e2e
```

## Developer Experience

- `Makefile` targets for install, dev servers, test runs, build, and Docker Compose lifecycle
- `.env.example` files in [/Users/burrivamshikrishna/Desktop/SecureGate/backend/.env.example](/Users/burrivamshikrishna/Desktop/SecureGate/backend/.env.example) and [/Users/burrivamshikrishna/Desktop/SecureGate/frontend/.env.example](/Users/burrivamshikrishna/Desktop/SecureGate/frontend/.env.example)
- Docker Compose healthchecks for PostgreSQL, Redis, the FastAPI API, and the Nginx frontend
- Explicit typed request contracts and validation tests for project registration, scan payloads, and finding workflow updates

## Verification

- Backend API verified with seeded startup and `pytest`
- Frontend verified with `npm run lint`, `npm run typecheck`, `npm run build`, `npm run test:run`, and Playwright smoke coverage
- Screenshot assets captured from the running SecureGate UI

## Notes

- The scanner layer uses deterministic Semgrep- and Trivy-style adapters with seeded vulnerable demo repositories so the product remains credible without requiring local scanner binaries.
- The backend defaults to inline scan execution for local development and tests. Docker Compose switches the API to Celery-backed execution for background job handling.
- Seeded demo history now varies scan triggers, branches, commit SHAs, scanner profiles, and remediation workflow states so the dashboard and audit trail look closer to a real internal rollout.
