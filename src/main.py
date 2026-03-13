import logging

import uvicorn
from fastapi import FastAPI
from fastapi.concurrency import asynccontextmanager

from src.apps.deribit.routes import deribit_router
from src.database.core.db_dependency import DBDependency

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Управление жизненным циклом приложения."""
    db = DBDependency()
    app.state["db"] = db

    yield

    await db.close()
    logger.info("Приложение остановлено")


app = FastAPI(lifespan=lifespan)
app.include_router(router=deribit_router)


def start_by_init_script_for_dev():
    """Запускает сервер с настройками из конфигурации."""
    uvicorn.run(
        app="src.main:app",
        host="localhost",
        port=8000,
        reload=True,
    )
