# GovFuel MVP

FastAPI + PostgreSQL + React MVP with Docker deployment.

## Run

```bash
docker compose up --build
```

## URLs

- Frontend: http://localhost:5173
- Backend API: http://localhost:8000
- OpenAPI Docs: http://localhost:8000/docs
- Health: http://localhost:8000/health

## Demo users

- Admin: `admin@govfuel.com` / `admin123`
- Operator: `operator@govfuel.local` / `operator123`

The backend runs Alembic migrations and seeds demo data automatically on container startup.
