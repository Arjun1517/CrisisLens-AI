from __future__ import annotations

import json
from pathlib import Path


LOCALE_DIR = Path(__file__).resolve().parents[1] / "locales"


def load_locale(language_code: str) -> dict:
    path = LOCALE_DIR / f"{language_code}.json"
    if not path.exists():
        path = LOCALE_DIR / "en.json"
    return json.loads(path.read_text(encoding="utf-8"))


def t(language_code: str, key: str, default: str | None = None) -> str:
    locale = load_locale(language_code)
    return locale.get(key, default if default is not None else key)
