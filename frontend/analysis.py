import httpx
import streamlit as st

from frontend.components import (
    fetch_analysis,
    navigate_to,
    show_api_error,
    status_presentation,
)


def _render_requirement(match: dict, key: str) -> None:
    label, icon = status_presentation(match["evidence_status"])
    with st.expander(
        f"{match['requirement']} · {label}",
        icon=icon,
        key=key,
    ):
        st.caption(
            f"{match['importance'].capitalize()} requirement · "
            f"{round(match['confidence'] * 100)}% model confidence"
        )
        st.write(match["explanation"])
        if match.get("evidence_text"):
            st.caption("Resume evidence")
            st.code(match["evidence_text"], language=None)
        if match.get("source_location"):
            st.caption(f"Resume source: {match['source_location']}")
        st.markdown("**Recommended next action**")
        st.write(match["recommended_next_action"])

        sources = match.get("retrieved_sources", [])
        if sources:
            with st.expander("Learning references"):
                for source in sources[:3]:
                    title = source.get("title", "Open learning resource")
                    url = source.get("source_url")
                    if url:
                        st.link_button(title, url)


def _render_roadmap_item(item: dict, index: int) -> None:
    with st.expander(
        f"{item['skill']} · {item['priority'].capitalize()} priority",
        key=f"roadmap-item-{index}",
    ):
        st.write(item["why_it_matters"])
        st.markdown("**Practical exercise**")
        st.write(item["practical_exercise"])

        resources = item.get("resources", [])
        if resources:
            st.markdown("**Learning resources**")
            for resource in resources:
                title = resource.get("title", "Open learning resource")
                url = resource.get("url")
                if url:
                    st.link_button(title, url)


def _render_improvement(suggestion: dict, index: int) -> None:
    with st.expander(f"Suggestion {index}", key=f"improvement-{index}"):
        st.markdown("**Original resume text**")
        st.code(suggestion["original_text"], language=None)
        st.markdown("**Suggested rewrite**")
        st.code(suggestion["suggested_rewrite"], language=None)
        st.write(suggestion["reason"])
        missing_facts = suggestion.get("missing_facts", [])
        if missing_facts:
            st.warning(
                "Verify these facts before using the rewrite: "
                + ", ".join(missing_facts),
            )


def render_analysis() -> None:
    st.title("Analysis results", icon=":material/analytics:")
    analysis_id = st.session_state.get("analysis_id")
    if not analysis_id:
        with st.container(border=True, key="card-results-empty"):
            st.subheader("Your results will appear here")
            st.write(
                "Run an analysis with a resume and target job description to see "
                "evidence, skill gaps, and recommendations."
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
        show_api_error("Could not load your analysis", exc)
        return

    report = response.json()
    summary = report["summary"]
    job = report.get("job", {})
    st.caption(
        f"{job.get('role_title') or 'Target role'} · Analysis {report['analysis_id']}"
    )
    with st.container(border=True, key="card-results-score"):
        st.metric(
            "Approximate compatibility indicator",
            f"{summary['compatibility_indicator']}%",
            help=summary["formula"],
        )
        st.progress(summary["compatibility_indicator"])
        st.caption(
            "Weighted evidence coverage—not a hiring probability or an ATS score."
        )

    metric_values = (
        ("Supported", summary["matched_requirements"]),
        ("Partially supported", summary["partially_supported_requirements"]),
        ("Not found", summary["not_found_requirements"]),
        ("Needs verification", summary["needs_verification_requirements"]),
    )
    for start in (0, 2):
        metrics = st.columns(2, gap="medium")
        for column, (label, value) in zip(metrics, metric_values[start : start + 2]):
            with column:
                st.metric(label, value)

    evidence_tab, roadmap_tab, improvements_tab = st.tabs(
        ["Requirement evidence", "Learning roadmap", "Resume suggestions"]
    )
    with evidence_tab:
        matches = report.get("requirement_matches", [])
        if not matches:
            st.caption("No requirement evidence was returned for this analysis.")
        for index, match in enumerate(matches, start=1):
            _render_requirement(match, f"requirement-{index}")

    with roadmap_tab:
        st.caption("Recommendations for the requirements in your target role.")
        roadmap = report.get("roadmap", [])
        if roadmap:
            for index, item in enumerate(roadmap, start=1):
                _render_roadmap_item(item, index)
        else:
            st.caption("No roadmap items were returned for this analysis.")

    with improvements_tab:
        st.caption("Review suggestions and verify every detail before using them.")
        improvements = report.get("improvements", [])
        if improvements:
            for index, suggestion in enumerate(improvements, start=1):
                _render_improvement(suggestion, index)
        else:
            st.caption("No resume improvement suggestions were returned.")

    limitations = report.get("limitations", [])
    if limitations:
        with st.expander("How to interpret these results"):
            for limitation in limitations:
                st.write(limitation)

    st.download_button(
        "Download analysis report",
        data=response.content,
        file_name=f"careerlens-{analysis_id}.json",
        mime="application/json",
    )


def render_resume_improvements() -> None:
    st.title("Resume improvements", icon=":material/edit_note:")
    analysis_id = st.session_state.get("analysis_id")
    if not analysis_id:
        st.write(
            "Run an analysis to receive resume suggestions grounded in the "
            "requirements you are targeting."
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
        show_api_error("Could not load resume improvements", exc)
        return

    report = response.json()
    st.caption(f"Analysis ID {report['analysis_id']}")
    st.write(
        "Review every suggested change carefully. Keep only statements that are "
        "accurate and supported by your experience."
    )
    suggestions = report.get("improvements", [])
    if suggestions:
        for index, suggestion in enumerate(suggestions, start=1):
            _render_improvement(suggestion, index)
    else:
        st.info("No resume improvement suggestions were returned for this analysis.")
