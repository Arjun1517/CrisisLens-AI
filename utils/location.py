from __future__ import annotations

from math import isnan


def parse_coordinate(value: str | float | int | None) -> float | None:
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    value = str(value).strip()
    if not value:
        return None
    try:
        result = float(value)
        return None if isnan(result) else result
    except ValueError:
        return None


def default_map_center() -> tuple[float, float]:
    return (17.385, 78.4867)
