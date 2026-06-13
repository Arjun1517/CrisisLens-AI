from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass
class Incident:
    id: int | None
    title: str
    description: str
    category: str
    severity: str
    trust_score: int
    summary: str
    image_path: str | None
    latitude: float | None
    longitude: float | None
    created_at: str

    @classmethod
    def from_row(cls, row: tuple) -> "Incident":
        return cls(
            id=row[0],
            title=row[1],
            description=row[2],
            category=row[3],
            severity=row[4],
            trust_score=row[5],
            summary=row[6],
            image_path=row[7],
            latitude=row[8],
            longitude=row[9],
            created_at=row[10],
        )

    @classmethod
    def new(
        cls,
        title: str,
        description: str,
        category: str,
        severity: str,
        trust_score: int,
        summary: str,
        image_path: str | None,
        latitude: float | None,
        longitude: float | None,
    ) -> "Incident":
        return cls(
            id=None,
            title=title,
            description=description,
            category=category,
            severity=severity,
            trust_score=trust_score,
            summary=summary,
            image_path=image_path,
            latitude=latitude,
            longitude=longitude,
            created_at=datetime.utcnow().isoformat(timespec="seconds"),
        )
