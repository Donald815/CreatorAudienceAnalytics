from contextlib import asynccontextmanager
from datetime import date, timedelta

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.deps import get_db
from app.api.routes import router
from app.config import get_settings
from app.db.base import Base
from app.db.session import engine
from app.services.analytics_service import AnalyticsService


settings = get_settings()
scheduler = AsyncIOScheduler()


async def scheduled_sync() -> None:
    db = next(get_db())
    try:
        service = AnalyticsService(db)
        yesterday = date.today() - timedelta(days=1)
        await service.sync(yesterday, yesterday)
    finally:
        db.close()


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = next(get_db())
    try:
        service = AnalyticsService(db)
        await service.ensure_seed_data()
    finally:
        db.close()

    scheduler.add_job(
        scheduled_sync,
        CronTrigger(hour=settings.sync_cron_hour, minute=settings.sync_cron_minute),
        id="daily-audience-sync",
        replace_existing=True,
    )
    scheduler.start()
    yield
    scheduler.shutdown(wait=False)


app = FastAPI(title=settings.app_name, lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_origin_regex=settings.cors_origin_regex,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(router, prefix=settings.api_prefix)
