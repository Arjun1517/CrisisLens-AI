from __future__ import annotations

from html import escape


def demo_banner(language: str = "en") -> str:
    return """
    <div style="padding:0.8rem 1rem;border-radius:16px;background:linear-gradient(135deg,#0b1220,#111c33);color:#fff;border:1px solid rgba(255,255,255,0.08);margin-bottom:1rem;box-shadow:0 12px 30px rgba(0,0,0,0.18);">
      <strong>⚡ Demo Mode Enabled</strong>
      <div style="margin-top:0.25rem;opacity:0.88;">Sample disaster reports available. Supports Gemini, Ollama, and multilingual reporting.</div>
    </div>
    """


def footer() -> str:
    return """
    <div style="margin-top:2rem;padding:1rem 0 0.4rem 0;border-top:1px solid rgba(148,163,184,0.14);color:#94a3b8;text-align:center;font-size:0.9rem;">
      CrisisLens AI • Built for Hackathon
    </div>
    """


def status_chip(label: str, value: str) -> str:
    return f"""
    <div style="padding:0.8rem 0.9rem;border-radius:16px;background:#fff;border:1px solid rgba(15,23,42,0.08);box-shadow:0 12px 30px rgba(15,23,42,0.07);">
      <div style="font-size:0.8rem;color:#64748b;text-transform:uppercase;letter-spacing:0.04em;">{escape(label)}</div>
      <div style="margin-top:0.2rem;font-size:1.1rem;font-weight:700;color:#0f172a;">{escape(value)}</div>
    </div>
    """


def sidebar_header() -> str:
    return """
    <div style="padding:0.2rem 0 0.8rem 0;">
      <div style="color:#fff;font-size:1.18rem;font-weight:800;line-height:1.2;">🚨 CrisisLens AI</div>
      <div style="margin-top:0.25rem;color:#cbd5e1;font-size:0.92rem;">Navigation</div>
      <div style="margin-top:0.35rem;color:#e2e8f0;font-size:0.95rem;line-height:1.7;">
        • Report Incident<br>
        • Live Dashboard<br>
        • Settings
      </div>
    </div>
    """


def dark_shell() -> str:
    return """
    <style>
    .stApp {
        background:
            radial-gradient(circle at top left, rgba(59,130,246,0.14), transparent 24%),
            radial-gradient(circle at top right, rgba(14,165,233,0.08), transparent 18%),
            linear-gradient(180deg, #07111f 0%, #0a1628 55%, #07111f 100%);
    }
    .block-container {
        padding-top: 1.4rem;
        padding-bottom: 1.8rem;
    }
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #08111d, #0b1727);
        border-right: 1px solid rgba(148,163,184,0.12);
    }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        color: #cbd5e1;
    }
    [data-testid="stSidebar"] .stRadio [role="radiogroup"] {
        gap: 0.35rem;
    }
    [data-testid="stSidebar"] .stRadio label {
        background: rgba(255,255,255,0.04);
        padding: 0.25rem 0.45rem;
        border-radius: 10px;
        border: 1px solid rgba(148,163,184,0.08);
    }
    .crisis-card {
        border-radius: 22px;
        background: rgba(255,255,255,0.97);
        border: 1px solid rgba(15,23,42,0.08);
        box-shadow: 0 16px 42px rgba(2,6,23,0.12);
    }
    .section-title {
        color: #e2e8f0;
        font-size: 1.02rem;
        font-weight: 700;
        margin: 0 0 0.8rem 0;
        letter-spacing: 0.01em;
    }
    .hero-shell {
        padding: 1.6rem 1.7rem;
        border-radius: 28px;
        background: linear-gradient(135deg, rgba(15,23,42,0.92), rgba(17,24,39,0.82));
        border: 1px solid rgba(148,163,184,0.16);
        box-shadow: 0 22px 60px rgba(2,6,23,0.28);
    }
    .hero-shell h1 {
        margin: 0.35rem 0 0.25rem 0;
        font-size: clamp(2.2rem, 4vw, 3.2rem);
        color: #fff;
        line-height: 1.02;
    }
    .hero-shell p {
        color: #cbd5e1;
        margin: 0;
        max-width: 76ch;
    }
    .hero-pill {
        display: inline-flex;
        align-items: center;
        gap: 0.4rem;
        padding: 0.34rem 0.76rem;
        border-radius: 999px;
        background: rgba(96,165,250,0.14);
        color: #dbeafe;
        border: 1px solid rgba(96,165,250,0.2);
        font-size: 0.78rem;
        font-weight: 700;
        letter-spacing: 0.04em;
        text-transform: uppercase;
    }
    .premium-kpi {
        padding: 1rem 1rem 0.95rem 1rem;
        border-radius: 20px;
        background: #fff;
        border: 1px solid rgba(15,23,42,0.08);
        box-shadow: 0 14px 38px rgba(2,6,23,0.08);
        height: 100%;
    }
    .premium-kpi .label {
        color: #64748b;
        font-size: 0.8rem;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        margin-bottom: 0.35rem;
    }
    .premium-kpi .value {
        color: #0f172a;
        font-size: 1.8rem;
        font-weight: 800;
        line-height: 1;
    }
    .alert-card {
        padding: 1rem 1.05rem;
        border-radius: 18px;
        background: rgba(255,255,255,0.98);
        border: 1px solid rgba(15,23,42,0.08);
        box-shadow: 0 12px 30px rgba(2,6,23,0.07);
    }
    .alert-meta {
        display: flex;
        flex-wrap: wrap;
        gap: 0.5rem;
        margin-top: 0.55rem;
        color: #475569;
        font-size: 0.92rem;
    }
    .alert-badge {
        display: inline-flex;
        align-items: center;
        padding: 0.35rem 0.7rem;
        border-radius: 999px;
        font-weight: 700;
        font-size: 0.82rem;
    }
    .badge-low { background: #dcfce7; color: #166534; }
    .badge-medium { background: #fef3c7; color: #92400e; }
    .badge-high { background: #ffedd5; color: #c2410c; }
    .badge-critical { background: #fee2e2; color: #991b1b; }
    .card-title {
        font-size: 1rem;
        font-weight: 800;
        color: #0f172a;
        margin: 0;
    }
    .hero-actions a {
        text-decoration: none;
    }
    .hero-actions .stButton > button {
        border-radius: 14px;
        padding: 0.7rem 1rem;
        font-weight: 700;
    }
    .page-frame {
        background: rgba(255,255,255,0.04);
        border: 1px solid rgba(148,163,184,0.08);
        border-radius: 24px;
        padding: 1rem;
    }
    .sidebar-brand {
        color: #fff;
        font-size: 1.2rem;
        font-weight: 800;
        margin-bottom: 0.35rem;
    }
    .sidebar-nav {
        color: #cbd5e1;
        font-size: 0.95rem;
        line-height: 1.7;
        margin-bottom: 0.85rem;
    }
    </style>
    """
