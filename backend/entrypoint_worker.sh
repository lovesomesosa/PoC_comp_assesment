#!/bin/bash
# entrypoint_worker.sh — запуск Celery-воркера после проверки Redis и БД

set -e

echo "============================================================"
echo "  Celery Worker — Агентный пайплайн оценки компетенций"
echo "============================================================"

REDIS_URL=${REDIS_URL:-redis://redis:6379/0}

# ── Ожидание Redis ────────────────────────────────────────────────────────────
echo "[1/3] Ожидание Redis (${REDIS_URL})..."
MAX_TRIES=30
TRIES=0

until python3 -c "
import redis, os, sys
try:
    r = redis.Redis.from_url(os.environ.get('REDIS_URL', 'redis://redis:6379/0'))
    r.ping()
    sys.exit(0)
except Exception:
    sys.exit(1)
" 2>/dev/null; do
  TRIES=$((TRIES + 1))
  if [ "$TRIES" -ge "$MAX_TRIES" ]; then
    echo "ОШИБКА: Redis не поднялся за $MAX_TRIES попыток. Прерываю."
    exit 1
  fi
  echo "  Redis ещё не готов... ($TRIES/$MAX_TRIES)"
  sleep 2
done
echo "  Redis готов."

# ── Ожидание PostgreSQL ────────────────────────────────────────────────────────
read -r DB_HOST DB_PORT < <(python3 - <<'PYEOF'
import urllib.parse, os
raw = os.environ.get("DATABASE_URL", "postgresql+asyncpg://postgres:postgres@db:5432/assessment_db")
normalized = "postgresql://" + raw.split("://", 1)[1] if "://" in raw else raw
p = urllib.parse.urlparse(normalized)
print(p.hostname or "db", p.port or 5432)
PYEOF
)

echo "[2/3] Ожидание PostgreSQL на ${DB_HOST}:${DB_PORT}..."
TRIES=0
until python3 -c "
import socket, sys
try:
    s = socket.create_connection(('${DB_HOST}', ${DB_PORT}), timeout=2)
    s.close()
    sys.exit(0)
except Exception:
    sys.exit(1)
" 2>/dev/null; do
  TRIES=$((TRIES + 1))
  if [ "$TRIES" -ge "$MAX_TRIES" ]; then
    echo "ОШИБКА: PostgreSQL не поднялся за $MAX_TRIES попыток. Прерываю."
    exit 1
  fi
  echo "  PostgreSQL ещё не готов... ($TRIES/$MAX_TRIES)"
  sleep 2
done
echo "  PostgreSQL готов."

# ── Запуск Celery-воркера ─────────────────────────────────────────────────────
echo "[3/3] Запуск Celery-воркера..."
echo "  Очередь: assessment | Потоки: 2 | Режим: ${AGENT_MODE:-rules}"
echo "============================================================"

cd /app/workspace

exec celery -A src.worker worker \
  --loglevel=info \
  --concurrency=2 \
  --queues=assessment
