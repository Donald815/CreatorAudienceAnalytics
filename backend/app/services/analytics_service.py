import csv
import io
from collections import defaultdict
from datetime import date, datetime, timedelta

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.models.audience import AudienceMetric, SyncRun
from app.schemas.dashboard import AudienceRecord
from app.schemas.dashboard import BreakdownItem, DashboardResponse, DashboardTotals, SyncRunResponse
from app.services.connectors import get_connector


BREAKDOWN_ORDER = ["age", "gender", "location", "device", "referral"]


class AnalyticsService:
    def __init__(self, db: Session):
        self.db = db

    async def sync(self, start_date: date, end_date: date) -> SyncRun:
        connector = get_connector()
        sync_run = SyncRun(source=connector.source_name, status="running")
        self.db.add(sync_run)
        self.db.commit()
        self.db.refresh(sync_run)

        try:
            records = self._with_all_traffic(await connector.fetch(start_date, end_date))
            self.db.execute(
                delete(AudienceMetric).where(
                    AudienceMetric.source == connector.source_name,
                    AudienceMetric.metric_date >= start_date,
                    AudienceMetric.metric_date <= end_date,
                )
            )
            for record in records:
                self.db.add(AudienceMetric(**record.model_dump()))

            sync_run.status = "success"
            sync_run.rows_loaded = len(records)
            sync_run.message = f"Loaded {len(records)} audience rows from {connector.source_name}."
        except Exception as exc:
            sync_run.status = "failed"
            sync_run.message = str(exc)
            raise
        finally:
            sync_run.finished_at = datetime.utcnow()
            self.db.add(sync_run)
            self.db.commit()

        return sync_run

    def build_dashboard(self, start_date: date, end_date: date, segment: str) -> DashboardResponse:
        segment_filter = [AudienceMetric.segment == segment]

        segments_stmt = (
            select(AudienceMetric.segment)
            .where(AudienceMetric.metric_date >= start_date, AudienceMetric.metric_date <= end_date)
            .distinct()
            .order_by(AudienceMetric.segment)
        )
        available_segments = [row[0] for row in self.db.execute(segments_stmt).all()]
        if "All Traffic" not in available_segments:
            available_segments = ["All Traffic", *available_segments]

        totals_stmt = select(
            func.sum(AudienceMetric.users),
            func.sum(AudienceMetric.sessions),
            func.sum(AudienceMetric.engaged_sessions),
        ).where(
            AudienceMetric.metric_date >= start_date,
            AudienceMetric.metric_date <= end_date,
            *segment_filter,
            AudienceMetric.dimension_type == "device",
        )
        totals_row = self.db.execute(totals_stmt).one()

        breakdowns_stmt = (
            select(
                AudienceMetric.dimension_type,
                AudienceMetric.dimension_value,
                func.sum(AudienceMetric.users).label("users"),
                func.sum(AudienceMetric.sessions).label("sessions"),
                func.sum(AudienceMetric.engaged_sessions).label("engaged_sessions"),
            )
            .where(
                AudienceMetric.metric_date >= start_date,
                AudienceMetric.metric_date <= end_date,
                *segment_filter,
            )
            .group_by(AudienceMetric.dimension_type, AudienceMetric.dimension_value)
            .order_by(AudienceMetric.dimension_type, func.sum(AudienceMetric.users).desc())
        )

        grouped: dict[str, list[BreakdownItem]] = defaultdict(list)
        for dimension_type, dimension_value, users, sessions, engaged_sessions in self.db.execute(
            breakdowns_stmt
        ).all():
            grouped[dimension_type].append(
                BreakdownItem(
                    label=dimension_value,
                    users=users or 0,
                    sessions=sessions or 0,
                    engaged_sessions=engaged_sessions or 0,
                )
            )

        last_sync = self.get_last_sync()
        connector = get_connector()
        ordered_breakdowns = {name: grouped.get(name, []) for name in BREAKDOWN_ORDER}
        return DashboardResponse(
            source=connector.source_name,
            start_date=start_date,
            end_date=end_date,
            selected_segment=segment,
            available_segments=available_segments,
            totals=DashboardTotals(
                users=totals_row[0] or 0,
                sessions=totals_row[1] or 0,
                engaged_sessions=totals_row[2] or 0,
            ),
            breakdowns=ordered_breakdowns,
            last_sync=last_sync,
        )

    def export_csv(self, start_date: date, end_date: date, segment: str) -> str:
        segment_filter = [AudienceMetric.segment == segment]

        stmt = (
            select(
                AudienceMetric.metric_date,
                AudienceMetric.segment,
                AudienceMetric.dimension_type,
                AudienceMetric.dimension_value,
                AudienceMetric.users,
                AudienceMetric.sessions,
                AudienceMetric.engaged_sessions,
            )
            .where(
                AudienceMetric.metric_date >= start_date,
                AudienceMetric.metric_date <= end_date,
                *segment_filter,
            )
            .order_by(AudienceMetric.metric_date, AudienceMetric.dimension_type, AudienceMetric.dimension_value)
        )
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(
            ["metric_date", "segment", "dimension_type", "dimension_value", "users", "sessions", "engaged_sessions"]
        )
        for row in self.db.execute(stmt).all():
            writer.writerow(row)
        return output.getvalue()

    def get_last_sync(self) -> SyncRunResponse | None:
        stmt = select(SyncRun).order_by(SyncRun.started_at.desc()).limit(1)
        sync_run = self.db.execute(stmt).scalar_one_or_none()
        if not sync_run:
            return None
        return SyncRunResponse.model_validate(sync_run, from_attributes=True)

    async def ensure_seed_data(self) -> None:
        count_stmt = select(func.count()).select_from(AudienceMetric)
        if (self.db.execute(count_stmt).scalar_one() or 0) > 0:
            return
        today = date.today()
        await self.sync(today - timedelta(days=29), today)

    def _with_all_traffic(self, records: list[AudienceRecord] | tuple[AudienceRecord, ...]) -> list[AudienceRecord]:
        grouped: dict[tuple[date, str, str], AudienceRecord] = {}
        normalized = list(records)
        for record in normalized:
            if record.segment == "All Traffic":
                continue
            key = (record.metric_date, record.dimension_type, record.dimension_value)
            existing = grouped.get(key)
            if existing is None:
                grouped[key] = AudienceRecord(
                    source=record.source,
                    metric_date=record.metric_date,
                    segment="All Traffic",
                    dimension_type=record.dimension_type,
                    dimension_value=record.dimension_value,
                    users=record.users,
                    sessions=record.sessions,
                    engaged_sessions=record.engaged_sessions,
                )
            else:
                existing.users += record.users
                existing.sessions += record.sessions
                existing.engaged_sessions += record.engaged_sessions
        normalized.extend(grouped.values())
        return normalized
