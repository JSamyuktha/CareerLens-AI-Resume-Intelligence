import httpx
import streamlit as st

from frontend.components import (
    API_URL,
    navigate_to,
    show_api_error,
    show_privacy_notice,
)


def render_upload() -> None:
    st.title("Start a new analysis", icon=":material/note_add:")
    st.caption("Add a resume and the role you have in mind.")
    with st.container(border=True, key="card-upload-resume"):
        st.subheader("Resume and role details", icon=":material/description:")
        resume_file = st.file_uploader(
            "Choose a resume file",
            type=["pdf", "docx"],
            help="Upload one PDF or DOCX file.",
            key="resume_upload",
        )
        if resume_file:
            file_size_kb = len(resume_file.getvalue()) / 1024
            st.caption(
                f":material/description: {resume_file.name} · "
                f"{file_size_kb:.1f} KB"
            )

        job_text = st.text_area(
            "Target job description",
            height=200,
            placeholder="Paste the job description here...",
            help="Include the responsibilities and qualifications for a more useful comparison.",
            key="job_description",
        )
        st.caption("Add at least 20 characters.")
        analyze_clicked = st.button(
            "Analyze resume",
            type="primary",
            icon=":material/arrow_forward:",
            disabled=not resume_file or len(job_text.strip()) < 20,
        )
    show_privacy_notice()
    with st.expander("What the analysis includes"):
        st.write(
            "Requirement evidence, skill-gap recommendations, a personalized "
            "roadmap, and resume suggestions for your review."
        )
        st.caption(
            "Resume text is sent to Gemini only when a Gemini API key is configured. "
            "Avoid uploading sensitive documents."
        )

    if not analyze_clicked:
        return

    if not resume_file:
        st.error("Choose a PDF or DOCX resume before continuing.")
        return
    if len(job_text.strip()) < 20:
        st.error("Add a job description with at least 20 characters.")
        return

    try:
        with st.status("Preparing your analysis...", expanded=True) as progress:
            with httpx.Client(timeout=180) as client:
                progress.write("Uploading your resume...")
                upload = client.post(
                    f"{API_URL}/api/v1/resumes/upload",
                    files={
                        "file": (
                            resume_file.name,
                            resume_file.getvalue(),
                            "application/octet-stream",
                        )
                    },
                )
                upload.raise_for_status()
                resume_id = upload.json()["resume_id"]

                progress.write("Extracting resume content...")
                extracted = client.post(
                    f"{API_URL}/api/v1/resumes/{resume_id}/extract"
                )
                extracted.raise_for_status()

                progress.write("Analyzing the target job description...")
                job = client.post(
                    f"{API_URL}/api/v1/jobs/analyze",
                    json={"job_description": job_text},
                )
                job.raise_for_status()
                job_id = job.json()["id"]

                progress.write("Comparing requirements with resume evidence...")
                analysis = client.post(
                    f"{API_URL}/api/v1/analysis/run",
                    json={"resume_id": resume_id, "job_id": job_id},
                )
                analysis.raise_for_status()
                st.session_state.analysis_id = analysis.json()["analysis_id"]

            progress.update(label="Analysis complete", state="complete", expanded=False)
    except httpx.HTTPError as exc:
        progress.update(label="Analysis could not be completed", state="error")
        show_api_error("Could not complete the analysis", exc)
        return

    st.success("Your analysis is ready.")
    navigate_to("Analysis results")
    st.rerun()
