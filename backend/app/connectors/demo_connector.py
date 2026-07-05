import random
from collections.abc import Sequence
from datetime import date, timedelta

from app.schemas.dashboard import AudienceRecord


class DemoAnalyticsConnector:
    source_name = "demo"

    async def fetch(self, start_date: date, end_date: date) -> Sequence[AudienceRecord]:
        random.seed(f"{start_date.isoformat()}:{end_date.isoformat()}")
        segments = ["Organic Search", "Direct", "Social", "Referral"]
        dimensions = {
            "age": ["18-24", "25-34", "35-44", "45-54", "55-64", "65+"],
            "gender": ["Female", "Male", "Non-binary", "Unknown"],
            "location": ["United States", "Canada", "United Kingdom", "India", "Australia"],
            "device": ["Mobile", "Desktop", "Tablet"],
            "referral": ["Google", "Instagram", "YouTube", "Newsletter", "Partner Blog", "Direct"],
        }
        records: list[AudienceRecord] = []
        current = start_date
        while current <= end_date:
            day_weight = 1 + (current.weekday() / 10)
            for segment in segments:
                segment_weight = {
                    "Organic Search": 1.8,
                    "Direct": 1.4,
                    "Social": 1.2,
                    "Referral": 0.9,
                }[segment]
                for dimension_type, values in dimensions.items():
                    for index, value in enumerate(values):
                        baseline = max(12, int(80 * day_weight * segment_weight))
                        users = baseline + random.randint(0, 60) + (len(values) - index) * 7
                        sessions = int(users * random.uniform(1.08, 1.45))
                        engaged_sessions = int(sessions * random.uniform(0.52, 0.78))
                        records.append(
                            AudienceRecord(
                                source=self.source_name,
                                metric_date=current,
                                segment=segment,
                                dimension_type=dimension_type,
                                dimension_value=value,
                                users=users,
                                sessions=sessions,
                                engaged_sessions=engaged_sessions,
                            )
                        )
            current += timedelta(days=1)
        return records
