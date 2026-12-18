#!/usr/bin/env bash
set -euo pipefail

# ==============================================================================
# SmartStudy AI — Production Backup Script
# Dumps PostgreSQL (or local SQLite), ChromaDB volume, and uploaded PDFs
# into backups/smartstudy_backup_YYYYMMDD_HHMMSS.tar.gz with integrity check.
# ==============================================================================

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
COMPOSE_FILE="${REPO_ROOT}/docker-compose.prod.yml"
ENV_FILE="${REPO_ROOT}/.env.production"
BACKUP_ROOT="${REPO_ROOT}/backups"
RETENTION_DAYS="${RETENTION_DAYS:-7}"

TIMESTAMP="$(date +%Y%m%d_%H%M%S)"
WORK_DIR="$(mktemp -d)"
ARCHIVE_PATH="${BACKUP_ROOT}/smartstudy_backup_${TIMESTAMP}.tar.gz"

cleanup() {
  rm -rf "${WORK_DIR}"
}
trap cleanup EXIT

mkdir -p "${BACKUP_ROOT}"

echo "[backup] Starting SmartStudy AI backup (${TIMESTAMP})..."

if [ -f "${ENV_FILE}" ]; then
  # shellcheck disable=SC1090
  set -a
  . "${ENV_FILE}"
  set +a
fi

POSTGRES_USER="${POSTGRES_USER:-smartstudy}"
POSTGRES_DB="${POSTGRES_DB:-smartstudy_db}"

# 1. Database dump (Docker PostgreSQL if running, else local SQLite fallback)
if command -v docker >/dev/null 2>&1 && docker compose -f "${COMPOSE_FILE}" ps --status running postgres 2>/dev/null | grep -q postgres; then
  echo "[backup] Dumping PostgreSQL database '${POSTGRES_DB}'..."
  docker compose -f "${COMPOSE_FILE}" exec -T postgres \
    pg_dump -U "${POSTGRES_USER}" -d "${POSTGRES_DB}" --clean --if-exists > "${WORK_DIR}/postgres_dump.sql"
elif [ -f "${REPO_ROOT}/backend/smartstudy.db" ]; then
  echo "[backup] Copying local SQLite database..."
  cp "${REPO_ROOT}/backend/smartstudy.db" "${WORK_DIR}/smartstudy.db"
else
  echo "[backup] WARNING: Neither running PostgreSQL container nor local smartstudy.db found."
fi

# 2. Uploads & ChromaDB volumes (Docker volumes if present, else local folders)
PROJECT_SLUG="$(basename "${REPO_ROOT}" | tr '[:upper:]' '[:lower:]' | sed 's/[^a-z0-9_-]//g')"

if command -v docker >/dev/null 2>&1 && docker volume inspect "${PROJECT_SLUG}_uploads_data" >/dev/null 2>&1; then
  echo "[backup] Archiving Docker volume '${PROJECT_SLUG}_uploads_data'..."
  docker run --rm -v "${PROJECT_SLUG}_uploads_data:/src:ro" -v "${WORK_DIR}:/dst" alpine \
    tar -czf /dst/uploads_data.tar.gz -C /src .
elif [ -d "${REPO_ROOT}/backend/uploads" ]; then
  echo "[backup] Archiving local backend/uploads..."
  tar -czf "${WORK_DIR}/uploads_local.tar.gz" -C "${REPO_ROOT}/backend/uploads" .
fi

if command -v docker >/dev/null 2>&1 && docker volume inspect "${PROJECT_SLUG}_chroma_data" >/dev/null 2>&1; then
  echo "[backup] Archiving Docker volume '${PROJECT_SLUG}_chroma_data'..."
  docker run --rm -v "${PROJECT_SLUG}_chroma_data:/src:ro" -v "${WORK_DIR}:/dst" alpine \
    tar -czf /dst/chroma_data.tar.gz -C /src .
elif [ -d "${REPO_ROOT}/backend/data/chroma_db" ]; then
  echo "[backup] Archiving local backend/data/chroma_db..."
  tar -czf "${WORK_DIR}/chroma_local.tar.gz" -C "${REPO_ROOT}/backend/data/chroma_db" .
fi

# 3. Create final compressed snapshot and verify integrity
tar -czf "${ARCHIVE_PATH}" -C "${WORK_DIR}" .
tar -tzf "${ARCHIVE_PATH}" >/dev/null

SIZE_HUMAN="$(du -h "${ARCHIVE_PATH}" | cut -f1)"
echo "[backup] Created verified archive: ${ARCHIVE_PATH} (${SIZE_HUMAN})"

# 4. Prune old snapshots beyond retention window
find "${BACKUP_ROOT}" -name "smartstudy_backup_*.tar.gz" -type f -mtime +"${RETENTION_DAYS}" -delete
echo "[backup] Done (retention: ${RETENTION_DAYS} days)."
