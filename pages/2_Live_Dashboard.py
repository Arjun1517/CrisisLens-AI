from __future__ import annotations

from datetime import datetime

import folium
import pandas as pd
import streamlit as st
from streamlit_folium import st_folium

from database.db import get_all_incidents, get_dashboard_stats, init_db, seed_sample_incidents
from database.models import Incident
from ai.translator import t
from utils.location import default_map_center
from utils.severity import severity_to_color
from utils.ui import dark_shell, footer, sidebar_header


init_db()


def get_language() -> str:
    return st.session_state.get("language", "en")


def build_map(incidents: list[Incident]) -> folium.Map:
    center = default_map_center()
    fmap = folium.Map(location=center, zoom_start=6, tiles="CartoDB positron")
    for incident in incidents:
        if incident.latitude is None or incident.longitude is None:
            continue
        color = severity_to_color(incident.severity)
        emoji = {
            "Low": "🟢",
            "Medium": "🟡",
            "High": "🟠",
            "Critical": "🔴",
        }.get(incident.severity, "⚪")
        popup = folium.Popup(
            f"""
            <div style="font-family:Arial,sans-serif;max-width:280px;">
              <div style="font-size:1rem;font-weight:700;margin-bottom:0.35rem;">{incident.title}</div>
              <div style="margin-bottom:0.35rem;"><strong>Category:</strong> {incident.category}</div>
              <div style="margin-bottom:0.35rem;"><strong>Severity:</strong> {emoji} {incident.severity}</div>
              <div style="margin-bottom:0.35rem;"><strong>Trust Score:</strong> {incident.trust_score}%</div>
              <div><strong>Summary:</strong> {incident.summary}</div>
            </div>
            """,
            max_width=300,
        )
        folium.CircleMarker(
            location=[incident.latitude, incident.longitude],
            radius=8,
            color=color,
            fill=True,
            fill_color=color,
            fill_opacity=0.9,
            popup=popup,
        ).add_to(fmap)
    return fmap


def seed_demo_data() -> None:
    now = datetime.utcnow()
    samples = [
        Incident.new(
            title="River overflow near bridge",
            description="River water is overflowing near the bridge and nearby houses are moving to higher ground.",
            category="Flood",
            severity="High",
            trust_score=86,
            summary="Rapid water rise affecting the low-lying area near the bridge.",
            image_path=None,
            latitude=17.385,
            longitude=78.4867,
        ),
        Incident.new(
            title="Small fire at market stall",
            description="Smoke reported from a market stall. Local volunteers have started first response.",
            category="Fire",
            severity="Medium",
            trust_score=72,
            summary="Localized stall fire with early containment efforts.",
            image_path=None,
            latitude=17.44,
            longitude=78.38,
        ),
        Incident.new(
            title="Road accident on highway",
            description="Two vehicles collided on the highway. Traffic has slowed and medical support requested.",
            category="Accident",
            severity="Medium",
            trust_score=78,
            summary="Traffic collision causing a lane block and response delay.",
            image_path=None,
            latitude=17.52,
            longitude=78.29,
        ),
        Incident.new(
            title="Landslide in hill road",
            description="Loose rocks and mud have blocked the road after overnight rain.",
            category="Landslide",
            severity="High",
            trust_score=91,
            summary="Road access blocked by falling debris after heavy rain.",
            image_path=None,
            latitude=17.92,
            longitude=79.60,
        ),
    ]
    seed_sample_incidents(samples)


lang = get_language()
provider = st.session_state.get("ai_settings", {}).get("provider", "Gemini")
st.sidebar.markdown(sidebar_header(), unsafe_allow_html=True)
st.markdown(dark_shell(), unsafe_allow_html=True)
st.title(f"📊 {t(lang, 'dashboard_title', 'Live Dashboard')}")
st.caption(t(lang, "dashboard_caption", "Monitor verified reports, severity trends, and the incident map in one place."))

with st.sidebar:
    if st.button(t(lang, "load_samples", "Load sample reports"), use_container_width=True):
        seed_demo_data()
        st.success("Sample incidents added.")

@st.fragment(run_every=30)
def dashboard_body() -> None:
    stats = get_dashboard_stats()
    incidents = get_all_incidents()
    avg_trust = round(
        sum(incident.trust_score for incident in incidents) / len(incidents), 1
    ) if incidents else 0.0

    st.markdown('<div class="page-frame">', unsafe_allow_html=True)
    kpi_cols = st.columns(4, gap="large")
    kpi_data = [
        (t(lang, "total_incidents", "Total Incidents"), stats["total"], "📡"),
        (t(lang, "critical_incidents", "Critical Incidents"), stats["critical"], "🚨"),
        ("Average Trust Score", f"{avg_trust}%", "🛡️"),
        ("AI Provider in Use", provider, "🤖"),
    ]
    for col, (label, value, icon) in zip(kpi_cols, kpi_data):
        with col:
            st.markdown(
                f"""
                <div class="premium-kpi">
                  <div class="label">{icon} {label}</div>
                  <div class="value">{value}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
    st.markdown("</div>", unsafe_allow_html=True)

    st.write("")
    left, right = st.columns([1, 1], gap="large")

    with left:
        st.markdown('<div class="page-frame">', unsafe_allow_html=True)
        st.markdown(f'<div class="section-title">{t(lang, "category_distribution", "Category Distribution")}</div>', unsafe_allow_html=True)
        category_df = stats["categories"]
        if category_df.empty:
            st.info("No category data yet.")
        else:
            category_plot = category_df.set_index("category")
            st.bar_chart(category_plot, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with right:
        st.markdown('<div class="page-frame">', unsafe_allow_html=True)
        st.markdown(f'<div class="section-title">{t(lang, "severity_distribution", "Severity Distribution")}</div>', unsafe_allow_html=True)
        severity_df = stats["severities"]
        if severity_df.empty:
            st.info("No severity data yet.")
        else:
            severity_plot = severity_df.set_index("severity")
            st.bar_chart(severity_plot, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    st.write("")
    st.markdown('<div class="page-frame">', unsafe_allow_html=True)
    st.markdown(f'<div class="section-title">{t(lang, "resource_map", "Resource Map")}</div>', unsafe_allow_html=True)
    if incidents:
        st_folium(build_map(incidents), width=None, height=520)
    else:
        st.info("Add incidents with coordinates to view them on the map.")
    st.markdown("</div>", unsafe_allow_html=True)

    st.write("")
    st.markdown('<div class="page-frame">', unsafe_allow_html=True)
    st.markdown(f'<div class="section-title">{t(lang, "recent_reports_table", "Recent Reports Table")}</div>', unsafe_allow_html=True)
    if incidents:
        df = pd.DataFrame(
            [
                {
                    "Category": incident.category,
                    "Severity": incident.severity,
                    "Trust Score": incident.trust_score,
                    "Summary": incident.summary,
                    "Timestamp": incident.created_at,
                }
                for incident in incidents
            ]
        )
        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Category": st.column_config.TextColumn("Category"),
                "Severity": st.column_config.TextColumn("Severity"),
                "Trust Score": st.column_config.NumberColumn("Trust Score", min_value=0, max_value=100, format="%d"),
                "Summary": st.column_config.TextColumn("Summary", width="large"),
                "Timestamp": st.column_config.TextColumn("Timestamp"),
            },
        )
    else:
        st.info("No reports yet. Submit one from the incident page.")
    st.markdown("</div>", unsafe_allow_html=True)


dashboard_body()
st.markdown(footer(), unsafe_allow_html=True)
