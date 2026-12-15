import streamlit as st

from frontend.components import navigate_to


def render_home() -> None:
    with st.container(key="section-home-hero"):
        hero, preview = st.columns([1.2, 0.8], gap="large")
        with hero:
            st.markdown(":material/verified: **EVIDENCE-BASED CAREER INSIGHTS**")
            st.title("Make your next career move with clarity.")
            st.write(
                "See how your resume supports a target role, understand the skills "
                "you can strengthen, and choose a practical next step."
            )
            with st.container(horizontal=True):
                st.button(
                    "Start new analysis",
                    type="primary",
                    icon=":material/play_arrow:",
                    key="home-analyze",
                    on_click=navigate_to,
                    args=("New analysis",),
                )
                st.button(
                    "View my resumes",
                    on_click=navigate_to,
                    args=("My resumes",),
                )
            st.caption("PDF and DOCX supported")

        with preview:
            with st.container(border=True, key="card-home-review"):
                st.caption("A CLEARER VIEW OF YOUR CAREER FIT")
                st.subheader("What your review includes")
                st.markdown(":material/work_outline:  Role requirements")
                st.markdown(":material/description:  Resume evidence")
                st.markdown(":material/route:  Practical next steps")
                st.caption("Your analysis findings appear here after you run one.")

    st.header("Your workspace")
    st.caption("Choose where you would like to continue.")
    shortcuts = (
        (
            "My resumes",
            ":material/folder_copy:",
            "Manage resume references",
        ),
        (
            "Analysis history",
            ":material/manage_search:",
            "Open your active analysis",
        ),
        (
            "Skill roadmaps",
            ":material/school:",
            "Plan your next skills",
        ),
    )
    columns = st.columns(3, gap="medium")
    for column, (page, icon, description) in zip(columns, shortcuts):
        with column:
            with st.container(border=True, key=f"card-home-shortcut-{page.lower().replace(' ', '-')}"):
                st.markdown(icon)
                st.subheader(page)
                st.caption(description)
                st.button(
                    "Open",
                    key=f"open-{page.lower().replace(' ', '-')}",
                    on_click=navigate_to,
                    args=(page,),
                )

    how_it_works, why_careerlens = st.columns([1.6, 1], gap="medium")
    with how_it_works:
        with st.container(border=True, key="card-home-steps"):
            st.subheader("How it works", anchor="how-it-works")
            st.caption("Four straightforward steps, from resume to next action.")
            steps = st.columns(4, gap="small")
            for column, number, icon, title in zip(
                steps,
                ("01", "02", "03", "04"),
                (
                    ":material/cloud_upload:",
                    ":material/work_outline:",
                    ":material/manage_search:",
                    ":material/rocket_launch:",
                ),
                (
                    "Add resume",
                    "Choose role",
                    "Review evidence",
                    "Plan next step",
                ),
            ):
                with column:
                    st.caption(number)
                    with st.container(key=f"icon-home-step-{number}"):
                        st.markdown(icon)
                    st.caption(title)

    with why_careerlens:
        with st.container(border=True, key="card-home-why"):
            st.subheader("Why CareerLens AI?")
            st.markdown(":material/check_circle:  Evidence, not assumptions")
            st.markdown(":material/check_circle:  Clear skill-gap analysis")
            st.markdown(":material/check_circle:  Practical next steps")
            st.link_button("Learn how it works", url="#how-it-works")

    with st.expander("Questions about your analysis?"):
        st.markdown("**Is the compatibility indicator a hiring prediction?**")
        st.caption(
            "No. It is approximate evidence coverage for your supplied resume and "
            "job description, not a hiring probability or ATS score."
        )
        st.markdown("**Does “not found” mean I do not have a skill?**")
        st.caption(
            "No. It means the supplied resume did not include evidence the analysis "
            "could identify."
        )
        st.markdown("**How is my resume processed?**")
        st.caption(
            "Your local backend processes the resume. Resume text is sent to Gemini "
            "only when an API key is configured."
        )

    st.caption(
        "CareerLens AI · Evidence-grounded resume intelligence, designed to support "
        "your judgment."
    )
