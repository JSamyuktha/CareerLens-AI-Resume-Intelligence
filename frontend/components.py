import httpx
import streamlit as st

API_URL = "API_URL = "https://careerlens-ai-resume-intelligence.onrender.com""

_STATUS_PRESENTATION = {
    "supported": ("Supported", ":material/check_circle:"),
    "partially_supported": ("Partially supported", ":material/adjust:"),
    "not_found": ("Not found", ":material/cancel:"),
    "needs_verification": ("Needs verification", ":material/help:"),
}

_CARD_SELECTORS = (
    ".st-key-card-home-review",
    ".st-key-card-home-why",
    ".st-key-card-home-steps",
    '[class*="st-key-card-home-shortcut-"]',
    '[class*="st-key-card-roadmap-item-"]',
    ".st-key-card-dashboard-empty",
    ".st-key-card-dashboard-summary",
    ".st-key-card-dashboard-coverage",
    ".st-key-card-dashboard-details",
    ".st-key-card-dashboard-matched",
    ".st-key-card-dashboard-gaps",
    ".st-key-card-dashboard-unverified",
    ".st-key-card-upload-resume",
    ".st-key-card-results-empty",
    ".st-key-card-results-score",
    ".st-key-card-resumes-empty",
    ".st-key-card-resumes-current",
    ".st-key-card-history-empty",
    ".st-key-card-history-current",
    ".st-key-card-roadmap-empty",
)


def apply_app_styles() -> None:
    cards = ",\n".join(_CARD_SELECTORS)
    st.html(
        f"""
        <style>
        h1 {{
            line-height: 1.15;
            letter-spacing: -0.035em;
        }}

        h2 {{
            line-height: 1.25;
            letter-spacing: -0.02em;
        }}

        h3, h4 {{
            line-height: 1.35;
        }}

        p {{
            line-height: 1.55;
        }}

        .st-key-sidebar-brand h2 {{
            font-size: 1.8rem !important;
            font-weight: 700;
            letter-spacing: -0.035em;
            line-height: 1.2;
        }}

        .st-key-sidebar-brand span[role="img"] {{
            display: inline-flex;
            align-items: center;
            justify-content: center;
            padding: 0.28rem;
            border-radius: 0.65rem;
            background: #EBD9DF;
            color: #92566B;
            font-size: 28px !important;
        }}

        {cards} {{
            box-sizing: border-box;
            background: #FFFCFB;
            border: 1px solid #EEDDE2;
            border-radius: 18px;
            box-shadow: 0 6px 20px rgba(89, 49, 62, 0.045);
        }}

        .st-key-section-home-hero {{
            box-sizing: border-box;
            background: #F7E8EC;
            border: 1px solid #EEDDE2;
            border-radius: 22px;
            padding: 1.75rem;
        }}

        .st-key-card-home-review,
        .st-key-card-home-why,
        .st-key-card-home-shortcut-analysis-history,
        .st-key-card-home-shortcut-skill-roadmaps,
        .st-key-card-dashboard-coverage,
        .st-key-card-upload-resume,
        .st-key-card-results-score {{
            background: #F9EFF1;
        }}

        [class*="st-key-card-home-shortcut-"] span[role="img"],
        [class*="st-key-icon-home-step-"] span[role="img"] {{
            display: inline-flex;
            align-items: center;
            justify-content: center;
            padding: 0.48rem;
            border-radius: 0.75rem;
            background: #F2DFE5;
            color: #92566B;
            font-size: 24px !important;
        }}

        .st-key-home-analyze button {{
            background: #9A5E73;
            border-color: #9A5E73;
            color: #FFFFFF;
            font-weight: 600;
        }}

        .st-key-home-analyze button:hover {{
            background: #7E485C;
            border-color: #7E485C;
            color: #FFFFFF;
        }}

        .st-key-app_navigation label {{
            border-radius: 12px;
            margin-block: 0.15rem;
            padding: 0.45rem 0.65rem;
            font-size: 0.95rem;
            transition: background-color 140ms ease, color 140ms ease;
        }}

        .st-key-app_navigation label span[role="img"] {{
            display: inline-flex;
            align-items: center;
            justify-content: center;
            width: 30px;
            height: 30px;
            margin-right: 0.45rem;
            border-radius: 9px;
            background: #F2DFE5;
            color: #92566B;
            font-size: 20px !important;
        }}

        .st-key-app_navigation label:has(input:checked) {{
            background: #FFFFFF;
            color: #92566B;
            box-shadow: inset 0 0 0 1px #EBD9DF;
        }}

        .st-key-app_navigation label:hover {{
            background: #FFFFFF;
        }}

        @media (max-width: 640px) {{
            .st-key-section-home-hero {{
                padding: 1.15rem;
            }}
        }}

        @media (prefers-reduced-motion: reduce) {{
            .st-key-app_navigation label {{
                transition: none;
            }}
        }}
        </style>
        """
    )


def fetch_analysis(analysis_id: str) -> httpx.Response:
    response = httpx.get(f"{API_URL}/api/v1/analysis/{analysis_id}", timeout=30)
    response.raise_for_status()
    return response


def status_presentation(status: str) -> tuple[str, str]:
    return _STATUS_PRESENTATION.get(
        status,
        (status.replace("_", " ").capitalize(), ":material/info:"),
    )


def show_privacy_notice() -> None:
    st.caption(
        "Your resume is processed by the local backend. Resume text is sent to Gemini "
        "only when an API key is configured."
    )


def show_api_error(message: str, exc: httpx.HTTPError) -> None:
    if isinstance(exc, httpx.HTTPStatusError):
        try:
            payload = exc.response.json()
            detail = payload.get("detail") if isinstance(payload, dict) else None
        except ValueError:
            detail = None
        if detail:
            st.error(f"{message}: {detail}")
            return
        st.error(f"{message} (HTTP {exc.response.status_code}).")
        return

    st.error(f"{message}: {exc}")


def navigate_to(page: str) -> None:
    st.session_state["pending_navigation"] = page
