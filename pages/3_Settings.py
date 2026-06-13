from __future__ import annotations

import os

import streamlit as st

from database.db import get_incident_count, init_db
from ai.translator import t
from utils.ui import dark_shell, footer, sidebar_header, status_chip


init_db()


def get_language() -> str:
    return st.session_state.get("language", "en")


lang = get_language()
st.sidebar.markdown(sidebar_header(), unsafe_allow_html=True)
st.markdown(dark_shell(), unsafe_allow_html=True)
st.title(f"⚙️ {t(lang, 'settings_title', 'Settings')}")
st.caption(t(lang, "settings_caption", "Configure the AI provider, API key, and basic app preferences."))

if "ai_settings" not in st.session_state:
    st.session_state.ai_settings = {
        "provider": "Gemini",
        "gemini_api_key": os.getenv("GEMINI_API_KEY", ""),
        "ollama_url": os.getenv("OLLAMA_URL", "http://localhost:11434"),
    }

settings = st.session_state.ai_settings
active_provider = settings.get("provider", "Gemini")

st.markdown('<div class="page-frame">', unsafe_allow_html=True)
st.markdown("### Active AI Provider")
provider_cols = st.columns(2, gap="large")
with provider_cols[0]:
    st.markdown(status_chip("Current Provider", active_provider), unsafe_allow_html=True)
with provider_cols[1]:
    st.markdown(
        status_chip(
            "Deployment Mode",
            "Cloud + Local fallback" if active_provider == "Gemini" else "Local-first",
        ),
        unsafe_allow_html=True,
    )

st.markdown("### Supported Modes")
cap_cols = st.columns(4, gap="large")
caps = [
    "✓ BYOK Supported",
    "✓ Gemini Cloud AI",
    "✓ Ollama Local AI",
    "✓ Offline Deployment Ready",
]
for col, caption in zip(cap_cols, caps):
    with col:
        st.markdown(status_chip("Capability", caption), unsafe_allow_html=True)
st.markdown("</div>", unsafe_allow_html=True)

st.write("")
st.markdown('<div class="page-frame">', unsafe_allow_html=True)
provider = st.radio(
    t(lang, "ai_provider", "AI Provider"),
    options=["Gemini", "Ollama"],
    index=0 if settings["provider"] == "Gemini" else 1,
    horizontal=True,
)
gemini_api_key = st.text_input(
    t(lang, "gemini_key", "Gemini API Key"),
    value=settings.get("gemini_api_key", ""),
    type="password",
    placeholder="Paste your Gemini API key here",
)
ollama_url = st.text_input(
    t(lang, "ollama_url", "Ollama URL"),
    value=settings.get("ollama_url", "http://localhost:11434"),
)

language_choice = st.selectbox(
    t(lang, "ui_language", "UI Language"),
    options=[("en", "English"), ("te", "తెలుగు"), ("hi", "हिन्दी")],
    format_func=lambda item: item[1],
    index=["en", "te", "hi"].index(lang if lang in {"en", "te", "hi"} else "en"),
)

if st.button(t(lang, "save_settings", "Save settings"), use_container_width=True):
    st.session_state.ai_settings = {
        "provider": provider,
        "gemini_api_key": gemini_api_key.strip(),
        "ollama_url": ollama_url.strip() or "http://localhost:11434",
    }
    st.session_state.language = language_choice[0]
    st.success(t(lang, "settings_saved", "Settings saved in session state."))

st.markdown("### " + t(lang, "runtime_status", "Runtime Status"))
st.write(f"{t(lang, 'saved_reports', 'Saved reports')}: {get_incident_count()}")
st.info(f"{t(lang, 'fallback_note', 'If Gemini fails, Ollama is used when enabled.')}")

st.markdown("### " + t(lang, "byok_note", "Bring Your Own Key"))
st.info(
    "Gemini REST is used through requests. Ollama fallback works with a local server at "
    "the URL above."
)
st.markdown("</div>", unsafe_allow_html=True)

st.markdown(footer(), unsafe_allow_html=True)
