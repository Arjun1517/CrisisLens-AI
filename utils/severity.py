from __future__ import annotations


SEVERITY_ORDER = ["Low", "Medium", "High", "Critical"]

SEVERITY_COLORS = {
    "Low": "#38bdf8",
    "Medium": "#f59e0b",
    "High": "#fb7185",
    "Critical": "#dc2626",
}


def severity_to_color(severity: str) -> str:
    return SEVERITY_COLORS.get(severity, "#64748b")


def severity_rank(severity: str) -> int:
    try:
        return SEVERITY_ORDER.index(severity)
    except ValueError:
        return 0
