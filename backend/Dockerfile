# Build context: project root (one level above backend/)
# docker-compose.yml передаёт context: .. и dockerfile: backend/Dockerfile

FROM python:3.11-slim

WORKDIR /app

# Системные зависимости
RUN apt-get update && apt-get install -y --no-install-recommends \
        curl \
        build-essential \
    && rm -rf /var/lib/apt/lists/*

# ── Зависимости корневого прототипа ───────────────────────────────────────────
COPY requirements.txt /tmp/root_requirements.txt
RUN pip install --no-cache-dir -r /tmp/root_requirements.txt

# ── Зависимости бэкенда ───────────────────────────────────────────────────────
COPY backend/requirements.txt /tmp/backend_requirements.txt
RUN pip install --no-cache-dir -r /tmp/backend_requirements.txt

# ── Копирование исходников ────────────────────────────────────────────────────
# Весь проект в /app/workspace (main.py, src/, config/, data/)
COPY . /app/workspace/

# Файлы бэкенда в /app (перекрывают, если были скопированы выше)
COPY backend/ /app/

RUN chmod +x /app/entrypoint.sh /app/entrypoint_worker.sh

# Рабочая директория для uvicorn: /app (там лежат alembic.ini, app/)
WORKDIR /app

EXPOSE 8000

ENTRYPOINT ["/app/entrypoint.sh"]
