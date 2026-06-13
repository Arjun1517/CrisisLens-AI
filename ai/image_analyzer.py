from __future__ import annotations


def analyze_image_placeholder(image_path: str | None) -> dict:
    return {
        "status": "placeholder",
        "message": "Image vision analysis is reserved for a future Gemini Vision upgrade.",
        "image_path": image_path,
    }
