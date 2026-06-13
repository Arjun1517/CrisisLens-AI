from __future__ import annotations

from datetime import datetime

import streamlit as st

from database.db import get_all_incidents, get_dashboard_stats, init_db
from utils.severity import severity_to_color
from utils.ui import dark_shell, footer, sidebar_header


st.set_page_config(
    page_title="CrisisLens AI",
    page_icon="🛰️",
    layout="wide",
    initial_sidebar_state="expanded",
)

init_db()


def sidebar_shell() -> None:
    st.sidebar.markdown(sidebar_header(), unsafe_allow_html=True)


def get_provider() -> str:
    return st.session_state.get("ai_settings", {}).get("provider", "Gemini")


def severity_badge(severity: str) -> str:
    cls = {
        "Low": "badge-low",
        "Medium": "badge-medium",
        "High": "badge-high",
        "Critical": "badge-critical",
    }.get(severity, "badge-low")
    emoji = {
        "Low": "🟢",
        "Medium": "🟡",
        "High": "🟠",
        "Critical": "🔴",
    }.get(severity, "⚪")
    return f'<span class="alert-badge {cls}">{emoji} {severity}</span>'


def kpi_card(label: str, value: str, icon: str) -> str:
    return f"""
    <div class="premium-kpi">
      <div class="label">{icon} {label}</div>
      <div class="value">{value}</div>
    </div>
    """


st.markdown(dark_shell(), unsafe_allow_html=True)
sidebar_shell()

stats = get_dashboard_stats()
incidents = get_all_incidents(limit=5)
provider = get_provider()

st.markdown(
    """
    <div class="hero-shell">
      <span class="hero-pill">AI-Powered Disaster Intelligence Platform</span>
      <h1>🚨 CrisisLens AI</h1>
      <p style="margin-top:0.35rem;">Real-time disaster reporting and intelligence for faster emergency response.</p>
      <p style="margin-top:0.55rem;font-size:1.02rem;">Transforming citizen reports into verified disaster intelligence using multimodal AI.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.write("")
st.page_link("pages/1_Report_Incident.py", label="Report Incident", icon="📝")
st.write("")

kpi_cols = st.columns(4, gap="large")
kpi_values = [
    ("Total Incidents", str(stats["total"]), "📡"),
    ("Critical Alerts", str(stats["critical"]), "🚨"),
    ("Active AI Provider", provider, "🤖"),
    ("Languages Supported", "3", "🌐"),
]
for col, (label, value, icon) in zip(kpi_cols, kpi_values):
    with col:
        st.markdown(kpi_card(label, value, icon), unsafe_allow_html=True)

st.markdown("<div style='height:0.6rem'></div>", unsafe_allow_html=True)
st.markdown('<div class="section-title">Recent Alerts</div>', unsafe_allow_html=True)

if incidents:
    for incident in incidents:
        ts = incident.created_at
        try:
            ts = datetime.fromisoformat(ts).strftime("%b %d, %Y %I:%M %p")
        except Exception:
            pass
        col1, col2 = st.columns([0.92, 0.08], gap="large")
        with col1:
            st.markdown(
                f"""
                <div class="alert-card">
                  <div style="display:flex;justify-content:space-between;gap:1rem;align-items:flex-start;flex-wrap:wrap;">
                    <div>
                      <div class="card-title">{incident.category}</div>
                      <div style="margin-top:0.35rem;color:#475569;font-size:0.96rem;line-height:1.5;">
                        {incident.summary}
                      </div>
                    </div>
                    <div>{severity_badge(incident.severity)}</div>
                  </div>
                  <div class="alert-meta">
                    <div><strong>Trust Score:</strong> {incident.trust_score}%</div>
                    <div><strong>Timestamp:</strong> {ts}</div>
                  </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        st.write("")
else:
    st.info("No recent alerts available yet.")

st.markdown(footer(), unsafe_allow_html=True)
