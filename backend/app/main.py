# -*- coding: utf-8 -*-
import logging
import logging.config
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .database import engine
from .models import Base
from .routes import router

LOGGING_CONFIG = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "default": {
            "format": "%(asctime)s [%(levelname)s] %(name)s: %(message)s",
            "datefmt": "%Y-%m-%d %H:%M:%S",
        }
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "default",
        }
    },
    "root": {"level": "INFO", "handlers": ["console"]},
    "loggers": {
        "uvicorn": {"level": "INFO"},
        "sqlalchemy.engine": {"level": "WARNING"},
    },
}
logging.config.dictConfig(LOGGING_CONFIG)
logger = logging.getLogger(__name__)


async def _init_db():
    """Создаёт таблицы и заполняет справочники при первом запуске."""
    from sqlalchemy import select, text
    from sqlalchemy.ext.asyncio import AsyncSession
    from sqlalchemy.orm import sessionmaker
    from .models import Role

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    AsyncSess = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with AsyncSess() as s:
        existing = await s.execute(select(Role))
        if not existing.scalars().first():
            s.add(Role(id=1, name="admin",  description="Администратор системы"))
            s.add(Role(id=2, name="user",   description="Разработчик (оцениваемый)"))
            s.add(Role(id=3, name="manager",description="Руководитель / HR"))
            await s.commit()
            logger.info("Справочник ролей заполнен")


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Запуск бэкенда системы оценки компетенций")
    await _init_db()
    logger.info("БД инициализирована")
    yield
    logger.info("Завершение работы бэкенда")
    await engine.dispose()


app = FastAPI(
    title="Система оценки компетенций — API",
    description=(
        "Бэкенд для системы оценки компетенций ИТ-специалистов. "
        "Запускает пайплайн оценки, хранит результаты, генерирует PDF-отчёты."
    ),
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)
