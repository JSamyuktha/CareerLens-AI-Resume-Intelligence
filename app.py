import streamlit as st

from frontend.analysis import render_analysis, render_resume_improvements
from frontend.components import apply_app_styles
from frontend.dashboard import (
    render_analysis_history,
    render_dashboard,
    render_my_resumes,
    render_skill_roadmap,
)
from frontend.home import render_home
from frontend.upload import render_upload

st.set_page_config(
    page_title="CareerLens AI",
    page_icon=":material/insights:",
    layout="wide",
)
apply_app_styles()

PAGES = {
    "Home": (":material/home:", render_home),
    "Overview": (":material/space_dashboard:", render_dashboard),
    "New analysis": (":material/note_add:", render_upload),
    "My resumes": (":material/description:", render_my_resumes),
    "Analysis history": (":material/history:", render_analysis_history),
    "Skill roadmaps": (":material/route:", render_skill_roadmap),
    "Analysis results": (":material/analytics:", render_analysis),
    "Resume improvements": (":material/edit_note:", render_resume_improvements),
}

st.session_state.setdefault("app_navigation", "Home")
pending_navigation = st.session_state.pop("pending_navigation", None)
if pending_navigation in PAGES:
    st.session_state["app_navigation"] = pending_navigation
if st.session_state["app_navigation"] not in PAGES:
    st.session_state["app_navigation"] = "Home"

with st.sidebar:
    with st.container(key="sidebar-brand"):
        st.markdown("## :material/auto_awesome: CareerLens AI")
        st.caption("Resume intelligence")
    st.radio(
        "Workspace",
        options=list(PAGES),
        key="app_navigation",
        format_func=lambda label: f"{PAGES[label][0]}  {label}",
    )

page_name = st.session_state["app_navigation"]
PAGES[page_name][1]()
