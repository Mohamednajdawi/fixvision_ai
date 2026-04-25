from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.health import router as health_router
from app.cache.client import close_redis, open_redis
from app.core.dependencies import close_connections, get_database
from app.core.errors import register_exception_handlers
from app.core.logging import configure_logging
from app.domains.feedback.router import router as feedback_router
from app.domains.keys.router import router as keys_router
from app.domains.literature_search.router import router as search_router
from app.domains.protocol_generation.router import router as protocol_router
from app.domains.question_analysis.router import router as experiments_router
from app.domains.tasks.router import router as tasks_router
from app.middleware.correlation import CorrelationMiddleware


@asynccontextmanager
async def lifespan(app: FastAPI):
    configure_logging()

    db = await get_database()
    await db.command("ping")

    await open_redis()

    yield

    await close_redis()
    await close_connections()


app = FastAPI(
    title="FixVision AI — Scientific Protocol Generator",
    version="1.0.0",
    description="Backend API for AI-assisted scientific experiment planning.",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

register_exception_handlers(app)

app.add_middleware(CorrelationMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router)

app.include_router(experiments_router, prefix="/v1")
app.include_router(search_router, prefix="/v1")
app.include_router(protocol_router, prefix="/v1")
app.include_router(feedback_router, prefix="/v1")
app.include_router(keys_router, prefix="/v1")
app.include_router(tasks_router, prefix="/v1")
