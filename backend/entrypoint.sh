#!/bin/bash
# entrypoint.sh — ожидание БД и применение миграций перед стартом uvicorn

set -e

echo "============================================================"
echo "  Система оценки компетенций — Бэкенд (FastAPI)"
echo "============================================================"

# ── Парсим хост и порт из DATABASE_URL через Python ──────────────────────────
# (надёжнее bash-манипуляций со строками при наличии нескольких ':' в URL)
read -r DB_HOST DB_PORT < <(python3 - <<'PYEOF'
import urllib.parse, os
raw = os.environ.get(
    "DATABASE_URL",
    "postgresql+asyncpg://postgres:postgres@db:5432/assessment_db"
)
# urlparse не понимает +asyncpg схему — нормализуем
normalized = raw.split("://", 1)
normalized = "postgresql://" + normalized[1] if len(normalized) == 2 else raw
p = urllib.parse.urlparse(normalized)
print(p.hostname or "db", p.port or 5432)
PYEOF
)

echo "[1/3] Ожидание PostgreSQL на ${DB_HOST}:${DB_PORT}..."

MAX_TRIES=30
TRIES=0

until python3 - <<PYEOF 2>/dev/null
import socket, sys
try:
    s = socket.create_connection(("${DB_HOST}", ${DB_PORT}), timeout=2)
    s.close()
    sys.exit(0)
except Exception:
    sys.exit(1)
PYEOF
do
  TRIES=$((TRIES + 1))
  if [ "$TRIES" -ge "$MAX_TRIES" ]; then
    echo "ОШИБКА: PostgreSQL не поднялся за $MAX_TRIES попыток. Прерываю."
    exit 1
  fi
  echo "  PostgreSQL ещё не готов... ($TRIES/$MAX_TRIES)"
  sleep 2
done

echo "  PostgreSQL готов."

# ── Применение миграций ───────────────────────────────────────────────────────
echo "[2/3] Применение Alembic-миграций..."
cd /app
alembic upgrade head
echo "  Миграции применены."

# ── Запуск uvicorn ────────────────────────────────────────────────────────────
echo "[3/3] Запуск uvicorn на 0.0.0.0:8000..."
echo "  Swagger UI: http://localhost:8000/docs"
echo "============================================================"

exec uvicorn app.main:app \
  --host 0.0.0.0 \
  --port 8000 \
  --workers 1 \
  --log-level info
