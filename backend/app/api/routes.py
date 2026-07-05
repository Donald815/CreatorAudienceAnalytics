from datetime import date, timedelta

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import PlainTextResponse
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.dashboard import DashboardResponse, SyncRunResponse
from app.services.analytics_service import AnalyticsService


router = APIRouter()


@router.get("/health")
def healthcheck() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/dashboard", response_model=DashboardResponse)
def get_dashboard(
    start_date: date | None = None,
    end_date: date | None = None,
    segment: str = "All Traffic",
    db: Session = Depends(get_db),
) -> DashboardResponse:
    end_date = end_date or date.today()
    start_date = start_date or (end_date - timedelta(days=29))
    if start_date > end_date:
        raise HTTPException(status_code=400, detail="start_date must be on or before end_date")
    service = AnalyticsService(db)
    return service.build_dashboard(start_date, end_date, segment)


@router.post("/sync", response_model=SyncRunResponse)
async def trigger_sync(
    start_date: date | None = None,
    end_date: date | None = None,
    db: Session = Depends(get_db),
) -> SyncRunResponse:
    end_date = end_date or date.today()
    start_date = start_date or (end_date - timedelta(days=1))
    service = AnalyticsService(db)
    sync_run = await service.sync(start_date, end_date)
    return SyncRunResponse.model_validate(sync_run, from_attributes=True)


@router.get("/export/csv", response_class=PlainTextResponse)
def export_csv(
    start_date: date | None = None,
    end_date: date | None = None,
    segment: str = "All Traffic",
    db: Session = Depends(get_db),
) -> str:
    end_date = end_date or date.today()
    start_date = start_date or (end_date - timedelta(days=29))
    service = AnalyticsService(db)
    return service.export_csv(start_date, end_date, segment)
