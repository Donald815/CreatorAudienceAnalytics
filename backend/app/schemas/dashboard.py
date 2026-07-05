from datetime import date, datetime

from pydantic import BaseModel


class AudienceRecord(BaseModel):
    source: str
    metric_date: date
    segment: str
    dimension_type: str
    dimension_value: str
    users: int
    sessions: int
    engaged_sessions: int


class BreakdownItem(BaseModel):
    label: str
    users: int
    sessions: int
    engaged_sessions: int


class DashboardTotals(BaseModel):
    users: int
    sessions: int
    engaged_sessions: int


class SyncRunResponse(BaseModel):
    id: int
    source: str
    started_at: datetime
    finished_at: datetime | None
    status: str
    message: str | None
    rows_loaded: int


class DashboardResponse(BaseModel):
    source: str
    start_date: date
    end_date: date
    selected_segment: str
    available_segments: list[str]
    totals: DashboardTotals
    breakdowns: dict[str, list[BreakdownItem]]
    last_sync: SyncRunResponse | None
