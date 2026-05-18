"""LinkedIn Profile Optimizer — Streamlit application entry point."""

import streamlit as st
from dotenv import load_dotenv

from agents.analyzer import LinkedInAnalyzer
from consts import (
    ANALYSIS_MODES,
    AVAILABLE_MODELS,
    DEFAULT_EXPORT_FILENAME,
    DEFAULT_MODEL_INDEX,
    SCORE_GOOD,
    SCORE_OK,
    SECTION_LABELS,
)
from models.profile import AnalysisTarget, ProfileInput
from utils.export import result_to_markdown

load_dotenv()

st.set_page_config(
    page_title="LinkedIn Profile Optimizer",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------


def render_sidebar() -> str:
    """Render the sidebar with model selection and return the chosen model ID.

    Returns:
        Anthropic model ID string selected by the user.
    """
    st.sidebar.title("⚙️ Settings")

    model_labels = [m["label"] for m in AVAILABLE_MODELS]
    selected_label = st.sidebar.selectbox(
        "Claude Model",
        model_labels,
        index=DEFAULT_MODEL_INDEX,
        help="More capable models produce richer analysis but take longer and cost more.",
    )
    model_id = next(m["id"] for m in AVAILABLE_MODELS if m["label"] == selected_label)

    st.sidebar.markdown("---")
    st.sidebar.markdown("### About")
    st.sidebar.info(
        "Paste your LinkedIn sections, choose what you are optimising for, "
        "and get AI-powered feedback with actionable suggestions."
    )
    return model_id


# ---------------------------------------------------------------------------
# Profile input
# ---------------------------------------------------------------------------


def render_profile_inputs() -> ProfileInput:
    """Render text inputs for all LinkedIn profile sections.

    Returns:
        :class:`~models.profile.ProfileInput` populated with whatever the user typed.
    """
    st.header("📋 Your LinkedIn Profile")
    st.caption("Paste the text from each section of your LinkedIn profile below.")

    col1, col2 = st.columns(2)

    with col1:
        headline = st.text_input(
            SECTION_LABELS["headline"],
            placeholder="e.g. Software Engineer at Acme Corp",
        )
        about = st.text_area(
            SECTION_LABELS["about"],
            height=150,
            placeholder="Paste your About / Summary section here…",
        )
        skills = st.text_area(
            SECTION_LABELS["skills"],
            height=100,
            placeholder="Python, React, SQL, AWS, …",
        )

    with col2:
        experience = st.text_area(
            SECTION_LABELS["experience"],
            height=220,
            placeholder="Paste your work experience here (job titles, companies, bullet points)…",
        )
        education = st.text_area(
            SECTION_LABELS["education"],
            height=80,
            placeholder="Degree · University · Graduation year",
        )
        certifications = st.text_area(
            SECTION_LABELS["certifications"],
            height=80,
            placeholder="AWS Certified Solutions Architect, …",
        )

    return ProfileInput(
        headline=headline,
        about=about,
        experience=experience,
        skills=skills,
        education=education,
        certifications=certifications,
    )


# ---------------------------------------------------------------------------
# Analysis target
# ---------------------------------------------------------------------------


def render_analysis_target() -> AnalysisTarget:
    """Render the analysis-mode selector and any mode-specific inputs.

    Returns:
        :class:`~models.profile.AnalysisTarget` with mode and optional details.
    """
    st.header("🎯 Analysis Target")

    mode_labels = list(ANALYSIS_MODES.values())
    mode_keys = list(ANALYSIS_MODES.keys())

    selected_label = st.selectbox(
        "What do you want to optimise for?",
        mode_labels,
        help=(
            "General — overall profile quality and completeness. "
            "Job Posting — match against a specific role. "
            "Target Role — reposition your profile for a career goal. "
            "Gap Analysis — detailed skills roadmap."
        ),
    )
    mode = mode_keys[mode_labels.index(selected_label)]

    job_posting = ""
    target_role = ""
    target_industry = ""

    if mode == "job_posting":
        job_posting = st.text_area(
            "Job Posting",
            height=200,
            placeholder="Paste the full job description here…",
        )

    elif mode in ("target_role", "gap_analysis"):
        col1, col2 = st.columns(2)
        with col1:
            target_role = st.text_input(
                "Target Role",
                placeholder="e.g. Senior Backend Engineer",
            )
        with col2:
            target_industry = st.text_input(
                "Target Industry (optional)",
                placeholder="e.g. Fintech, SaaS, Healthcare",
            )

    return AnalysisTarget(
        mode=mode,
        job_posting=job_posting,
        target_role=target_role,
        target_industry=target_industry,
    )


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------


def validate_inputs(profile: ProfileInput, target: AnalysisTarget) -> list[str]:
    """Validate that required fields are filled before running analysis.

    Args:
        profile: Profile input to validate.
        target:  Analysis target to validate.

    Returns:
        List of human-readable error messages; empty list means inputs are valid.
    """
    errors: list[str] = []

    if not profile.has_content():
        errors.append(
            "Please fill in at least one profile section "
            "(Headline, About, Experience, or Skills)."
        )
    if target.mode == "job_posting" and not target.job_posting.strip():
        errors.append("Please paste a job posting for Job Posting analysis.")
    if target.mode in ("target_role", "gap_analysis") and not target.target_role.strip():
        errors.append("Please enter a Target Role.")

    return errors


# ---------------------------------------------------------------------------
# Results rendering
# ---------------------------------------------------------------------------


def _score_color(score: int) -> str:
    """Return a CSS hex colour for the given score.

    Args:
        score: Integer in range 0–100.

    Returns:
        Hex colour string.
    """
    if score >= SCORE_GOOD:
        return "#22c55e"
    if score >= SCORE_OK:
        return "#eab308"
    return "#ef4444"


def _score_card(score: int, label: str) -> None:
    """Render a compact score card using inline HTML.

    Args:
        score: Integer score 0–100.
        label: Short label shown beneath the number.
    """
    color = _score_color(score)
    st.markdown(
        f"""<div style="text-align:center;padding:12px 8px;border-radius:10px;
                        background:#1e293b;margin-bottom:6px;">
            <div style="font-size:2rem;font-weight:700;color:{color};line-height:1;">
                {score}
            </div>
            <div style="font-size:0.78rem;color:#94a3b8;margin-top:4px;">{label}</div>
        </div>""",
        unsafe_allow_html=True,
    )


def render_results(result) -> None:
    """Render the full analysis result: scores, section feedback, keywords, roadmap, export.

    Args:
        result: :class:`~models.profile.AnalysisResult` to display.
    """
    st.header("📊 Analysis Results")
    st.caption(f"Analysed with **{result.model_used}**")

    # Overall score + summary
    col_score, col_summary = st.columns([1, 4])
    with col_score:
        _score_card(result.overall_score, "Overall Score")
    with col_summary:
        st.info(result.summary)

    st.markdown("---")

    # Section score strip
    if result.sections:
        st.subheader("Section Breakdown")
        num_cols = min(len(result.sections), 4)
        cols = st.columns(num_cols)
        for i, section in enumerate(result.sections):
            with cols[i % num_cols]:
                _score_card(section.score, section.name)

        st.markdown("")

        for section in result.sections:
            expanded = section.score < SCORE_OK
            with st.expander(f"**{section.name}** — {section.score}/100", expanded=expanded):
                if section.issues:
                    st.markdown("**Issues:**")
                    for issue in section.issues:
                        st.markdown(f"- {issue}")
                if section.suggestions:
                    st.markdown("**Suggestions:**")
                    for suggestion in section.suggestions:
                        st.markdown(f"- {suggestion}")
                if section.rewritten:
                    st.markdown("**Suggested Rewrite:**")
                    st.success(section.rewritten)

    # Missing keywords
    if result.missing_keywords:
        st.markdown("---")
        st.subheader("🔑 Missing Keywords")
        badges = " ".join(
            f'<span style="background:#1e40af;color:#fff;padding:3px 12px;'
            f'border-radius:20px;margin:3px;display:inline-block;font-size:0.82rem">'
            f"{kw}</span>"
            for kw in result.missing_keywords
        )
        st.markdown(badges, unsafe_allow_html=True)

    # Learning roadmap
    if result.learning_recommendations:
        st.markdown("---")
        st.subheader("📚 Learning Roadmap")
        for i, rec in enumerate(result.learning_recommendations, 1):
            with st.expander(f"{i}. **{rec.skill}**"):
                st.markdown(f"_{rec.reason}_")
                if rec.resources:
                    st.markdown("**Resources:**")
                    for resource in rec.resources:
                        st.markdown(f"- {resource}")

    # Export
    st.markdown("---")
    st.download_button(
        label="⬇️ Download Report (Markdown)",
        data=result_to_markdown(result),
        file_name=DEFAULT_EXPORT_FILENAME,
        mime="text/markdown",
        use_container_width=True,
    )


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main() -> None:
    """Run the Streamlit application."""
    st.title("💼 LinkedIn Profile Optimizer")
    st.caption("AI-powered profile analysis to help you land your next role.")

    model_id = render_sidebar()

    st.markdown("---")
    profile = render_profile_inputs()

    st.markdown("---")
    target = render_analysis_target()

    st.markdown("---")
    if st.button("🚀 Analyse Profile", type="primary", use_container_width=True):
        errors = validate_inputs(profile, target)
        if errors:
            for error in errors:
                st.error(error)
        else:
            with st.spinner("Analysing your profile — this may take a few seconds…"):
                try:
                    analyzer = LinkedInAnalyzer(model_id=model_id)
                    result = analyzer.analyze(profile, target)
                    st.session_state["last_result"] = result
                except Exception as exc:  # noqa: BLE001
                    st.error(f"Analysis failed: {exc}")

    if "last_result" in st.session_state:
        st.markdown("---")
        render_results(st.session_state["last_result"])


if __name__ == "__main__":
    main()
