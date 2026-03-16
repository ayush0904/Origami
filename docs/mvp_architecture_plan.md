# AI Local Business Finder - MVP v1 Architecture Plan

## 1) Current Repository State

- Repository started empty (no backend/frontend source files existed).
- Only git metadata was present.
- No reusable app code existed yet.

## 2) Reuse Strategy

- Reuse Django and DRF conventions for app boundaries, models, and APIs.
- Reuse one shared normalized schema for business records across adapters.
- Reuse one parsing service boundary for OpenAI + fallback parsing.

## 3) Folders to Create

### Backend

- `backend/config/` - Django project configuration
- `backend/apps/search/` - search runs and API orchestration
- `backend/apps/businesses/` - normalized business entities and adapters
- `backend/apps/parsing/` - prompt-to-structured-query services
- `backend/apps/exports/` - CSV generation and export endpoints

### Frontend

- `frontend/app/` - Next.js app router pages
- `frontend/components/` - UI components (search, parsed summary, table)
- `frontend/services/` - typed API client wrappers
- `frontend/types/` - shared TypeScript contracts

## 4) Core Domain Flow

1. User submits free-text lead request.
2. `prompt_parser` converts text to structured query JSON.
3. Search pipeline sends query to source adapter(s).
4. Adapter returns normalized businesses.
5. Dedupe service removes duplicates.
6. `SearchRun` + `SearchResult` rows are persisted.
7. API returns run metadata and result rows.
8. Export endpoint streams CSV.

## 5) Clean Architecture Boundaries

- **Views**: request/response only, no business logic.
- **Services**: parse, search orchestration, dedupe, export logic.
- **Adapters**: external source integration.
- **Models**: persistence only.
- **Schemas**: Pydantic validation at service boundaries.

## 6) MVP Scope Guardrails

- Single adapter first (`local_business_adapter`).
- SQLite for local bootstrapping, PostgreSQL-ready models.
- Simple deterministic fallback parser if OpenAI is unavailable.
- Basic CSV export and spreadsheet table features only.
