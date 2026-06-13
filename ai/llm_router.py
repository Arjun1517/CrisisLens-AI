from __future__ import annotations

import json
import os
from typing import Any

import requests
from dotenv import load_dotenv

from ai.classifier import classify_with_rules, normalize_classification


load_dotenv()


GEMINI_MODEL = "gemini-1.5-flash"


def _safe_json_from_text(text: str) -> dict[str, Any] | None:
    if not text:
        return None
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        start = text.find("{")
        end = text.rfind("}")
        if start != -1 and end != -1 and end > start:
            try:
                return json.loads(text[start : end + 1])
            except json.JSONDecodeError:
                return None
    return None


def _gemini_request(description: str, api_key: str) -> dict[str, Any] | None:
    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{GEMINI_MODEL}:generateContent?key={api_key}"
    )
    prompt = f"""
You are a disaster triage assistant.
Classify the following incident report into strict JSON with keys:
category, severity, trust_score, summary.

Allowed category values: Flood, Fire, Earthquake, Accident, Landslide, Other
Allowed severity values: Low, Medium, High, Critical
trust_score must be an integer 0-100.
summary must be 1-2 short lines.

Incident report:
{description}
"""
    payload = {
        "contents": [
            {
                "parts": [
                    {
                        "text": prompt,
                    }
                ]
            }
        ],
        "generationConfig": {
            "temperature": 0.1,
            "responseMimeType": "application/json",
        },
    }
    response = requests.post(url, json=payload, timeout=30)
    response.raise_for_status()
    data = response.json()
    candidates = data.get("candidates", [])
    if not candidates:
        return None
    parts = candidates[0].get("content", {}).get("parts", [])
    text = "".join(part.get("text", "") for part in parts if isinstance(part, dict))
    return _safe_json_from_text(text)


def _ollama_request(description: str, ollama_url: str) -> dict[str, Any] | None:
    base = ollama_url.rstrip("/")
    url = f"{base}/api/chat"
    payload = {
        "model": "llama3.1",
        "messages": [
            {
                "role": "system",
                "content": (
                    "Return strict JSON with category, severity, trust_score, summary. "
                    "Use only the allowed values."
                ),
            },
            {"role": "user", "content": description},
        ],
        "stream": False,
        "options": {
            "temperature": 0.1,
        },
    }
    response = requests.post(url, json=payload, timeout=30)
    response.raise_for_status()
    data = response.json()
    message = data.get("message", {})
    text = message.get("content", "")
    return _safe_json_from_text(text)


def get_runtime_settings() -> dict[str, Any]:
    provider = os.getenv("AI_PROVIDER", "Gemini")
    gemini_api_key = os.getenv("GEMINI_API_KEY", "")
    ollama_url = os.getenv("OLLAMA_URL", "http://localhost:11434")
    try:
        import streamlit as st

        runtime = st.session_state.get("ai_settings", {})
        provider = runtime.get("provider", provider)
        gemini_api_key = runtime.get("gemini_api_key", gemini_api_key)
        ollama_url = runtime.get("ollama_url", ollama_url)
    except Exception:
        pass
    return {
        "provider": provider,
        "gemini_api_key": gemini_api_key,
        "ollama_url": ollama_url,
    }


def classify_incident(description: str) -> dict[str, Any]:
    settings = get_runtime_settings()
    provider = settings["provider"]
    fallback = classify_with_rules(description)

    if provider == "Ollama":
        try:
            payload = _ollama_request(description, settings["ollama_url"])
            return normalize_classification(payload, description)
        except Exception:
            return fallback

    try:
        api_key = settings["gemini_api_key"] or os.getenv("GEMINI_API_KEY", "")
        if not api_key:
            raise RuntimeError("Missing Gemini API key")
        payload = _gemini_request(description, api_key)
        return normalize_classification(payload, description)
    except Exception:
        try:
            payload = _ollama_request(description, settings["ollama_url"])
            return normalize_classification(payload, description)
        except Exception:
            return fallback
