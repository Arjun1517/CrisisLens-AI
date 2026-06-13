from __future__ import annotations

from datetime import datetime
from pathlib import Path
import uuid

import streamlit as st
from PIL import Image

from ai.image_analyzer import analyze_image_placeholder
from ai.llm_router import classify_incident
from ai.translator import t
from database.db import init_db, save_incident
from database.models import Incident
from utils.location import parse_coordinate
from utils.severity import severity_to_color
from utils.ui import dark_shell, footer, sidebar_header


UPLOAD_DIR = Path(__file__).resolve().parents[1] / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

init_db()


def get_language() -> str:
    return st.session_state.get("language", "en")


def save_upload(upload) -> str | None:
    if upload is None:
        return None
    suffix = Path(upload.name).suffix.lower() or ".png"
    filename = f"{datetime.utcnow().strftime('%Y%m%d%H%M%S')}_{uuid.uuid4().hex[:8]}{suffix}"
    target = UPLOAD_DIR / filename
    target.write_bytes(upload.getbuffer())
    return str(target)


st.sidebar.markdown(sidebar_header(), unsafe_allow_html=True)
st.markdown(dark_shell(), unsafe_allow_html=True)

lang = get_language()
st.markdown(
    """
    <div class="hero-shell" style="margin-bottom:1rem;">
      <span class="hero-pill">Report Incident</span>
      <h1 style="margin-top:0.45rem;color:#fff;">Submit a verified ground report</h1>
      <p>Capture incident details and let CrisisLens AI classify urgency, trust, and response priority.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.form("incident_form", clear_on_submit=False):
    st.markdown('<div class="crisis-card" style="padding:1rem 1.1rem;">', unsafe_allow_html=True)
    title = st.text_input(t(lang, "title", "Title"), placeholder="Flood near the railway bridge")
    description = st.text_area(
        t(lang, "description", "Description"),
        placeholder="Water level has risen quickly. Two roads are blocked and people are moving to higher ground.",
        height=160,
    )
    image = st.file_uploader(t(lang, "upload_image", "Upload image"), type=["png", "jpg", "jpeg", "webp"])
    c1, c2 = st.columns(2)
    with c1:
        latitude = st.text_input(t(lang, "latitude", "Latitude"), placeholder="17.385")
    with c2:
        longitude = st.text_input(t(lang, "longitude", "Longitude"), placeholder="78.4867")
    submitted = st.form_submit_button(t(lang, "submit_report", "Submit report"), use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)


if submitted:
    if not title.strip() or not description.strip():
        st.error(t(lang, "missing_fields", "Title and description are required."))
    else:
        image_path = save_upload(image)
        classification = classify_incident(description)
        incident = Incident.new(
            title=title.strip(),
            description=description.strip(),
            category=classification["category"],
            severity=classification["severity"],
            trust_score=int(classification["trust_score"]),
            summary=classification["summary"],
            image_path=image_path,
            latitude=parse_coordinate(latitude),
            longitude=parse_coordinate(longitude),
        )
        incident_id = save_incident(incident)
        st.session_state["last_incident"] = {
            "id": incident_id,
            "title": incident.title,
            "description": incident.description,
            "category": incident.category,
            "severity": incident.severity,
            "trust_score": incident.trust_score,
            "summary": incident.summary,
            "image_path": incident.image_path,
        }
        st.success(t(lang, "saved_success", "Incident saved successfully."))
        st.session_state["language"] = st.session_state.get("language", "en")


result = st.session_state.get("last_incident")
if result:
    severity_palette = {
        "Low": ("🟢", "#166534", "#dcfce7"),
        "Medium": ("🟡", "#92400e", "#fef3c7"),
        "High": ("🟠", "#c2410c", "#ffedd5"),
        "Critical": ("🔴", "#991b1b", "#fee2e2"),
    }
    severity_icon, severity_text, severity_bg = severity_palette.get(
        result["severity"], ("⚪", "#334155", "#e2e8f0")
    )

    st.markdown(
        f"""
        <div class="crisis-card" style="padding:1.1rem 1.15rem;">
          <div style="display:flex;justify-content:space-between;gap:1rem;align-items:center;flex-wrap:wrap;">
            <div>
              <div style="color:#64748b;font-size:0.8rem;text-transform:uppercase;letter-spacing:0.04em;">🧠 AI Analysis Complete</div>
              <div style="font-size:1.8rem;font-weight:800;color:#0f172a;margin-top:0.15rem;">{result['category']}</div>
            </div>
            <div style="padding:0.55rem 0.9rem;border-radius:999px;background:{severity_bg};color:{severity_text};font-weight:800;">
              {severity_icon} {result['severity']}
            </div>
          </div>
          <div style="margin-top:1rem;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:0.8rem;">
            <div style="padding:0.85rem;border-radius:16px;background:#fff;border:1px solid rgba(148,163,184,0.18);">
              <div style="font-size:0.78rem;color:#64748b;text-transform:uppercase;">Category</div>
              <div style="font-size:1.08rem;font-weight:700;color:#0f172a;margin-top:0.2rem;">{result['category']}</div>
            </div>
            <div style="padding:0.85rem;border-radius:16px;background:#fff;border:1px solid rgba(148,163,184,0.18);">
              <div style="font-size:0.78rem;color:#64748b;text-transform:uppercase;">Trust Score</div>
              <div style="font-size:1.08rem;font-weight:700;color:#0f172a;margin-top:0.2rem;">{result['trust_score']}%</div>
            </div>
            <div style="padding:0.85rem;border-radius:16px;background:#fff;border:1px solid rgba(148,163,184,0.18);">
              <div style="font-size:0.78rem;color:#64748b;text-transform:uppercase;">AI Status</div>
              <div style="font-size:1.08rem;font-weight:700;color:#0f172a;margin-top:0.2rem;">Verified Analysis</div>
            </div>
          </div>
          <div style="margin-top:1rem;">
            <div style="font-size:0.8rem;color:#64748b;text-transform:uppercase;letter-spacing:0.04em;">Summary</div>
            <p style="margin:0.35rem 0 0 0;color:#0f172a;font-size:1.02rem;line-height:1.55;">{result['summary']}</p>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.info(analyze_image_placeholder(result.get("image_path"))["message"])
    if result.get("image_path"):
        st.image(Image.open(result["image_path"]), caption=t(lang, "uploaded_image", "Uploaded image"), use_container_width=True)

st.markdown(footer(), unsafe_allow_html=True)
