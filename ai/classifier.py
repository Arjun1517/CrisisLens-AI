from __future__ import annotations

import json
import re


CATEGORY_KEYWORDS = {
    "Flood": ["flood", "waterlogging", "overflow", "inundation", "submerged", "river"],
    "Fire": ["fire", "smoke", "burning", "blaze", "flames"],
    "Earthquake": ["earthquake", "tremor", "quake", "seismic", "aftershock"],
    "Accident": ["accident", "collision", "crash", "injury", "pileup", "road"],
    "Landslide": ["landslide", "mudslide", "rockfall", "slip", "cave-in"],
}

SEVERITY_KEYWORDS = {
    "Critical": ["collapsed", "trapped", "fatal", "multiple casualties", "uncontrolled", "bridge down"],
    "High": ["major", "severe", "urgent", "evacuate", "rapidly spreading", "injuries"],
    "Medium": ["moderate", "localized", "contained", "some damage", "disruption"],
    "Low": ["minor", "small", "limited", "few", "manageable"],
}


def classify_with_rules(description: str) -> dict:
    text = description.lower()

    category = "Other"
    for label, keywords in CATEGORY_KEYWORDS.items():
        if any(keyword in text for keyword in keywords):
            category = label
            break

    severity = "Low"
    for label in ["Critical", "High", "Medium", "Low"]:
        if any(keyword in text for keyword in SEVERITY_KEYWORDS[label]):
            severity = label
            break

    trust_score = 45
    if len(text.split()) > 20:
        trust_score += 10
    if any(char.isdigit() for char in text):
        trust_score += 8
    if re.search(r"\b(photo|image|video|witness|confirmed)\b", text):
        trust_score += 12
    trust_score = max(0, min(100, trust_score))

    summary = description.strip().split(".")[0].strip()
    if not summary:
        summary = "Unstructured report received."
    if len(summary) > 140:
        summary = summary[:137].rstrip() + "..."

    return {
        "category": category,
        "severity": severity,
        "trust_score": trust_score,
        "summary": summary,
    }


def normalize_classification(payload: dict | str | None, fallback_description: str) -> dict:
    if payload is None:
        return classify_with_rules(fallback_description)
    if isinstance(payload, str):
        payload = payload.strip()
        try:
            payload = json.loads(payload)
        except json.JSONDecodeError:
            return classify_with_rules(fallback_description)
    result = classify_with_rules(fallback_description)
    if isinstance(payload, dict):
        for key in ["category", "severity", "trust_score", "summary"]:
            if key in payload and payload[key] not in [None, ""]:
                result[key] = payload[key]
    try:
        result["trust_score"] = int(float(result["trust_score"]))
    except (TypeError, ValueError):
        result["trust_score"] = classify_with_rules(fallback_description)["trust_score"]
    result["trust_score"] = max(0, min(100, int(result["trust_score"])))
    if result["category"] not in ["Flood", "Fire", "Earthquake", "Accident", "Landslide", "Other"]:
        result["category"] = "Other"
    if result["severity"] not in ["Low", "Medium", "High", "Critical"]:
        result["severity"] = "Low"
    if not result["summary"]:
        result["summary"] = classify_with_rules(fallback_description)["summary"]
    return result
