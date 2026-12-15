import httpx
import streamlit as st

from frontend.components import (
    fetch_analysis,
    navigate_to,
    show_api_error,
    status_presentation,
)


def render_dashboard() -> None:
    st.title("Your overview", icon=":material/space_dashboard:")
    st.caption("Your active resume analysis and the evidence behind it.")
    st.button(
        "Start a new analysis",
        type="primary",
        icon=":material/add:",
        on_click=navigate_to,
        args=("New analysis",),
    )

    analysis_id = st.session_state.get("analysis_id")
    if not analysis_id:
        with st.container(border=True, key="card-dashboard-empty"):
            st.subheader("Your dashboard is ready")
            st.write(
                "Upload a resume and add a job description to see your first "
                "evidence-based skill analysis here."
            )
            st.button(
                "Analyze a resume",
                icon=":material/arrow_forward:",
                on_click=navigate_to,
                args=("New analysis",),
            )
        st.caption(
            "This frontend shows the active analysis only. The current API does not "
            "provide saved resume lists or analysis history."
        )
        return

    try:
        response = fetch_analysis(analysis_id)
    except httpx.HTTPError as exc:
        show_api_error("Could not load your analysis", exc)
        return

    report = response.json()
    summary = report["summary"]
    matches = report.get("requirement_matches", [])
    evaluated = (
        summary["matched_requirements"]
        + summary["partially_supported_requirements"]
        + summary["not_found_requirements"]
        + summary["needs_verification_requirements"]
    )
    skill_gaps = (
        summary["partially_supported_requirements"] + summary["not_found_requirements"]
    )
    job = report.get("job", {})

    st.header(job.get("role_title") or "Current analysis")
    st.caption(f"Analysis ID {analysis_id}")

    with st.container(border=True, key="card-dashboard-summary"):
        summary_values = (
            ("Requirements reviewed", evaluated),
            ("Supported", summary["matched_requirements"]),
            ("Skill gaps", skill_gaps),
            ("Needs verification", summary["needs_verification_requirements"]),
        )
        for start in (0, 2):
            cards = st.columns(2, gap="medium")
            for column, (label, value) in zip(cards, summary_values[start : start + 2]):
                with column:
                    st.metric(label, value)

    coverage, recent = st.columns([1, 1], gap="medium")
    with coverage:
        with st.container(border=True, key="card-dashboard-coverage"):
            st.subheader("Evidence coverage")
            st.metric(
                "Approximate compatibility indicator",
                f"{summary['compatibility_indicator']}%",
                help=summary["formula"],
            )
            st.progress(summary["compatibility_indicator"])
            st.caption("Weighted evidence coverage for this job description")
            st.caption(
                "This is an approximate coverage measure, not a hiring probability "
                "or an objective ATS score."
            )
    with recent:
        with st.container(border=True, key="card-dashboard-details"):
            st.subheader("Analysis details")
            st.write(f"**Role:** {job.get('role_title') or 'Not specified'}")
            st.write(f"**Requirements reviewed:** {evaluated}")
            st.write(f"**Resume reference:** {report.get('resume_id', 'Unavailable')}")
            st.button(
                "View full analysis",
                icon=":material/arrow_forward:",
                on_click=navigate_to,
                args=("Analysis results",),
            )

    st.header("Matched skills and areas to strengthen")
    matched, gaps = st.columns(2, gap="medium")
    with matched:
        with st.container(border=True, key="card-dashboard-matched"):
            st.markdown("**Supported by your resume**")
            supported_matches = [
                item for item in matches if item["evidence_status"] == "supported"
            ]
            if supported_matches:
                for item in supported_matches:
                    st.markdown(
                        f":material/check_circle: **{item['requirement']}**"
                    )
            else:
                st.caption("No requirements were classified as supported.")
    with gaps:
        with st.container(border=True, key="card-dashboard-gaps"):
            st.markdown("**Partially supported or not found**")
            gap_matches = [
                item
                for item in matches
                if item["evidence_status"] in {"partially_supported", "not_found"}
            ]
            if gap_matches:
                for item in gap_matches:
                    label, icon = status_presentation(item["evidence_status"])
                    st.markdown(
                        f"{icon} **{item['requirement']}** · {label}"
                    )
            else:
                st.caption("No partial or not-found requirements were reported.")

    unverified = [
        item for item in matches if item["evidence_status"] == "needs_verification"
    ]
    if unverified:
        with st.container(border=True, key="card-dashboard-unverified"):
            st.markdown("**Requirements to verify**")
            for item in unverified:
                st.write(f"**{item['requirement']}** — {item['explanation']}")

    st.caption(
        "Resume history is not available through the current API. Only this active "
        "analysis is shown; no history totals are estimated."
    )


def render_my_resumes() -> None:
    st.title("My resumes", icon=":material/description:")
    st.write(
        "Resume files can be uploaded for analysis, but the current API does not "
        "provide a saved-resume library."
    )
    analysis_id = st.session_state.get("analysis_id")
    if not analysis_id:
        with st.container(border=True, key="card-resumes-empty"):
            st.subheader("No active resume")
            st.write(
                "Start an analysis to attach a resume to the current session."
            )
            st.button(
                "Upload a resume",
                type="primary",
                icon=":material/upload_file:",
                on_click=navigate_to,
                args=("New analysis",),
            )
        return

    try:
        response = fetch_analysis(analysis_id)
    except httpx.HTTPError as exc:
        show_api_error("Could not load the active resume reference", exc)
        return

    report = response.json()
    with st.container(border=True, key="card-resumes-current"):
        st.subheader("Resume used in the active analysis")
        st.code(report["resume_id"], language=None)
        st.caption(
            "This is the resume reference attached to the current analysis, not a "
            "complete list of stored resumes."
        )


def render_analysis_history() -> None:
    st.title("Analysis history", icon=":material/history:")
    st.write(
        "The current API does not expose a history or saved-analysis list. "
        "CareerLens can show the active analysis from this session."
    )
    analysis_id = st.session_state.get("analysis_id")
    if not analysis_id:
        with st.container(border=True, key="card-history-empty"):
            st.subheader("No active analysis")
            st.write("Your analysis will be available here after you run it.")
            st.button(
                "Start a new analysis",
                type="primary",
                icon=":material/arrow_forward:",
                on_click=navigate_to,
                args=("New analysis",),
            )
        return

    try:
        response = fetch_analysis(analysis_id)
    except httpx.HTTPError as exc:
        show_api_error("Could not load the active analysis", exc)
        return

    report = response.json()
    job = report.get("job", {})
    with st.container(border=True, key="card-history-current"):
        st.subheader(job.get("role_title") or "Current analysis")
        st.caption(f"Analysis ID {report['analysis_id']}")
        st.write(
            f"{report['summary']['matched_requirements']} supported requirements · "
            f"{report['summary']['compatibility_indicator']}% approximate coverage"
        )
        st.button(
            "Open analysis results",
            icon=":material/arrow_forward:",
            on_click=navigate_to,
            args=("Analysis results",),
        )


def render_skill_roadmap() -> None:
    st.title("Skill roadmaps", icon=":material/route:")
    analysis_id = st.session_state.get("analysis_id")
    if not analysis_id:
        with st.container(border=True, key="card-roadmap-empty"):
            st.subheader("No roadmap yet")
            st.write(
                "Run a resume analysis to see learning recommendations based on "
                "the requirements in your target role."
            )
            st.button(
                "Start a new analysis",
                type="primary",
                icon=":material/arrow_forward:",
                on_click=navigate_to,
                args=("New analysis",),
            )
        return

    try:
        response = fetch_analysis(analysis_id)
    except httpx.HTTPError as exc:
        show_api_error("Could not load the skill roadmap", exc)
        return

    report = response.json()
    st.caption(f"Roadmap for {report.get('job', {}).get('role_title') or 'this role'}")
    roadmap = report.get("roadmap", [])
    if not roadmap:
        st.info("No roadmap items were returned for this analysis.")
        return

    for index, item in enumerate(roadmap, start=1):
        with st.container(border=True, key=f"card-roadmap-item-{index}"):
            st.markdown(f":material/flag: **{item['priority'].capitalize()} priority**")
            st.subheader(item["skill"])
            st.write(item["why_it_matters"])
            if item.get("current_status"):
                st.caption(f"Current evidence: {item['current_status']}")
            st.markdown("**Practical exercise**")
            st.write(item["practical_exercise"])
            for resource in item.get("resources", []):
                url = resource.get("url")
                if url:
                    st.link_button(
                        resource.get("title", "Open learning resource"),
                        url,
                    )
