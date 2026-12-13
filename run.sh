#!/usr/bin/env bash
# One-command setup and start: bash run.sh
set -euo pipefail
cd "$(dirname "$0")"

# Without DATABASE_URL (outside Codespaces), run PostgreSQL in Docker
if [ -z "${DATABASE_URL:-}" ]; then
  command -v docker >/dev/null || { echo "Install Docker or set DATABASE_URL"; exit 1; }
  docker start events-db >/dev/null 2>&1 || docker run -d --name events-db \
    -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=events -p 5432:5432 postgres:16
  until docker exec events-db pg_isready -h 127.0.0.1 -U postgres >/dev/null; do sleep 1; done
  export DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/events
fi

[ -d .venv ] || python3 -m venv .venv 2>/dev/null || python -m venv .venv
source .venv/bin/activate 2>/dev/null || source .venv/Scripts/activate
python -m pip install -q -r requirements.txt
(cd frontend && npm ci)

# Demo admin for local review only
PYTHONPATH=backend python - <<'PY'
from sqlalchemy.orm import Session

from app.core.database import Base, engine
from app.repositories.user_repository import UserRepository
from app.services.auth_service import AuthService

Base.metadata.create_all(engine)
with Session(engine) as session:
    AuthService(UserRepository(session)).seed_admin("Admin", "admin@example.com", "Admin@12345")
PY

echo "Open http://localhost:5173 (Codespaces: Ports tab, 5173)"
echo "Admin login: admin@example.com / Admin@12345"

trap 'kill 0' EXIT
python -m uvicorn app.main:app --app-dir backend --port 8000 &
npm --prefix frontend run dev
