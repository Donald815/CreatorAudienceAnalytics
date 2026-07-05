from datetime import date, datetime

from sqlalchemy import Date, DateTime, Index, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class SyncRun(Base):
    __tablename__ = "sync_runs"

    id: Mapped[int] = mapped_column(primary_key=True)
    source: Mapped[str] = mapped_column(String(50), index=True)
    started_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="running")
    message: Mapped[str | None] = mapped_column(String(500), nullable=True)
    rows_loaded: Mapped[int] = mapped_column(Integer, default=0)


class AudienceMetric(Base):
    __tablename__ = "audience_metrics"
    __table_args__ = (
        UniqueConstraint(
            "source",
            "metric_date",
            "segment",
            "dimension_type",
            "dimension_value",
            name="uq_audience_metric",
        ),
        Index("ix_metrics_filter", "metric_date", "segment", "dimension_type"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    source: Mapped[str] = mapped_column(String(50), index=True)
    metric_date: Mapped[date] = mapped_column(Date, index=True)
    segment: Mapped[str] = mapped_column(String(100), default="All Traffic", index=True)
    dimension_type: Mapped[str] = mapped_column(String(50), index=True)
    dimension_value: Mapped[str] = mapped_column(String(150))
    users: Mapped[int] = mapped_column(Integer, default=0)
    sessions: Mapped[int] = mapped_column(Integer, default=0)
    engaged_sessions: Mapped[int] = mapped_column(Integer, default=0)
