#!/bin/sh
set -eu

# Validate runtime security, create tables, and initialize roles / RAGConfig
python -c "from app.config import settings; settings.validate_runtime_security()"
python -m app.initial_data

# Optional first-boot defense/demo seeding when database has 0 courses
if [ "${AUTO_SEED_ON_EMPTY:-false}" = "true" ]; then
  COURSE_COUNT=$(python -c "from app.database import SessionLocal; from app.models.course import Course; db = SessionLocal(); print(db.query(Course).count()); db.close()")
  if [ "$COURSE_COUNT" = "0" ]; then
    echo "[entrypoint] Empty database detected and AUTO_SEED_ON_EMPTY=true -> running seed_defense_data.py..."
    python scripts/seed_defense_data.py
  fi
fi

# Enforce 1 worker when using local SQLite or embedded ChromaDB to avoid file-lock contention
WORKERS="${WEB_CONCURRENCY:-2}"
case "${DATABASE_URL:-sqlite}" in
  sqlite*) WORKERS=1 ;;
esac
if [ -z "${CHROMA_HOST:-}" ]; then
  WORKERS=1
fi

echo "[entrypoint] Starting Gunicorn (workers=$WORKERS, chroma_host=${CHROMA_HOST:-embedded})..."
exec gunicorn app.main:app \
  -k uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000 \
  --workers "$WORKERS" \
  --timeout 300 \
  --graceful-timeout 30 \
  --keep-alive 75
