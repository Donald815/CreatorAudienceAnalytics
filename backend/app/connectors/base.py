from collections.abc import Sequence
from datetime import date
from typing import Protocol

from app.schemas.dashboard import AudienceRecord


class AudienceConnector(Protocol):
    source_name: str

    async def fetch(self, start_date: date, end_date: date) -> Sequence[AudienceRecord]:
        ...
