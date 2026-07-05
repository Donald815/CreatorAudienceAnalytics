from collections.abc import Sequence
from datetime import date

import httpx

from app.config import get_settings
from app.schemas.dashboard import AudienceRecord


class GA4AnalyticsConnector:
    source_name = "ga4"

    def __init__(self) -> None:
        self.settings = get_settings()

    async def fetch(self, start_date: date, end_date: date) -> Sequence[AudienceRecord]:
        if not self.settings.ga4_property_id or not self.settings.ga4_access_token:
            raise ValueError("GA4 connector requires GA4_PROPERTY_ID and GA4_ACCESS_TOKEN.")

        dimensions_map = {
            "age": "userAgeBracket",
            "gender": "userGender",
            "location": "country",
            "device": "deviceCategory",
            "referral": "sessionSource",
        }
        records: list[AudienceRecord] = []
        headers = {"Authorization": f"Bearer {self.settings.ga4_access_token}"}

        async with httpx.AsyncClient(timeout=30.0) as client:
            for dimension_type, ga_dimension in dimensions_map.items():
                payload = {
                    "dateRanges": [{"startDate": start_date.isoformat(), "endDate": end_date.isoformat()}],
                    "dimensions": [
                        {"name": "date"},
                        {"name": "sessionDefaultChannelGroup"},
                        {"name": ga_dimension},
                    ],
                    "metrics": [{"name": "totalUsers"}, {"name": "sessions"}, {"name": "engagedSessions"}],
                    "limit": 1000,
                }
                url = (
                    f"{self.settings.ga4_base_url}/properties/"
                    f"{self.settings.ga4_property_id}:runReport"
                )
                response = await client.post(url, headers=headers, json=payload)
                response.raise_for_status()
                body = response.json()
                for row in body.get("rows", []):
                    date_value, segment_value, dim_value = [item["value"] for item in row["dimensionValues"]]
                    metric_values = [int(item["value"]) for item in row["metricValues"]]
                    records.append(
                        AudienceRecord(
                            source=self.source_name,
                            metric_date=date.fromisoformat(
                                f"{date_value[:4]}-{date_value[4:6]}-{date_value[6:]}"
                            ),
                            segment=segment_value or "All Traffic",
                            dimension_type=dimension_type,
                            dimension_value=dim_value or "Unknown",
                            users=metric_values[0],
                            sessions=metric_values[1],
                            engaged_sessions=metric_values[2],
                        )
                    )
        return records
