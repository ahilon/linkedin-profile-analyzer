"""LinkedIn Profile Optimizer — Streamlit application entry point."""

import html

import streamlit as st
from dotenv import load_dotenv

from agents.analyzer import LinkedInAnalyzer
from consts import (
    ANALYSIS_MODES,
    AVAILABLE_MODELS,
    DEFAULT_EXPORT_FILENAME,
    DEFAULT_MODEL_INDEX,
    MAX_TOKENS,
    MAX_TOKENS_MAX,
    MAX_TOKENS_MIN,
    MAX_TOKENS_STEP,
    SCORE_GOOD,
    SCORE_OK,
    SECTION_LABELS,
)
from models.profile import AnalysisTarget, ProfileInput
from utils.export import result_to_markdown, result_to_pdf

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


def render_sidebar() -> tuple[str, float, int]:
    """Render the sidebar with model selection and temperature control.

    Returns:
        Tuple of (model_id, temperature, max_tokens) selected by the user.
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

    st.sidebar.markdown("### Model Temperature")
    temperature = st.sidebar.slider(
        "Creativity Level",
        min_value=0.0,
        max_value=2.0,
        value=0.3,
        step=0.1,
        help=(
            "Lower values (0.0–0.7) = More focused, consistent, analytical results. "
            "Higher values (0.8–2.0) = More creative, diverse, exploratory responses."
        ),
    )

    st.sidebar.markdown("---")

    st.sidebar.markdown("### Max Response Tokens")
    max_tokens = st.sidebar.slider(
        "Token Limit",
        min_value=MAX_TOKENS_MIN,
        max_value=MAX_TOKENS_MAX,
        value=MAX_TOKENS,
        step=MAX_TOKENS_STEP,
        help=(
            "Controls the maximum length of the AI response. "
            "Higher = more detailed analysis but slower and more expensive."
        ),
    )
    if max_tokens == MAX_TOKENS:
        st.sidebar.caption("✅ 8 192 — optimal for most analyses")
    elif max_tokens < MAX_TOKENS:
        st.sidebar.caption("⚠️ Below recommended — analysis may be cut off")
    else:
        st.sidebar.caption("🔍 Extended — use for very long profiles")

    st.sidebar.markdown("---")
    st.sidebar.markdown("### About")
    st.sidebar.info(
        "Paste your LinkedIn sections, choose what you are optimising for, "
        "and get AI-powered feedback with actionable suggestions."
    )

    st.sidebar.markdown("---")
    st.sidebar.markdown("### 🔐 Data Privacy & Security")
    st.sidebar.warning(
        "**Important:** All data you enter is processed as **context only** (RAG mode) "
        "and is NOT used to train or fine-tune the model. Data is session-based and not stored "
        "on our servers. However, your input is sent to Anthropic's Claude API. "
        "\n\n**⚠️ Risk Warning:** There is always a theoretical risk of data exposure "
        "when using third-party APIs. "
        "\n\n**Do NOT paste:**\n"
        "- Real contact information or email addresses\n"
        "- Phone numbers or sensitive identifiers\n"
        "- Confidential company information\n"
        "- Financial data or personal credentials\n"
        "\nUse **anonymized** or **sample** information instead."
    )

    return model_id, temperature, max_tokens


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
    st.info(
        "💡 **Tip:** Use anonymized information. Remove real contact details, company names, and sensitive data. "
        "Your input will NOT be used to train the model, only for this analysis session."
    )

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
    st.info(
        "🔒 **Session-based Analysis:** All information provided here is used only for this analysis "
        "and is NOT stored or used for model training. Each session is independent and isolated."
    )

    mode_labels = list(ANALYSIS_MODES.values())
    mode_keys = list(ANALYSIS_MODES.keys())

    selected_label = st.selectbox(
        "What do you want to optimise for?",
        mode_labels,
        help=(
            "General — overall profile quality and completeness. "
            "Job Posting — match against a specific role. "
            "Target Role — reposition your profile for a career goal. "
            "Gap Analysis — detailed skills roadmap. "
            "Improve — enhance your profile with new information. "
            "Update — update profile data from CV or notes."
        ),
    )
    mode = mode_keys[mode_labels.index(selected_label)]

    job_posting = ""
    target_role = ""
    target_industry = ""
    additional_info = ""
    improve_text = ""
    update_text = ""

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
        
        additional_info = st.text_area(
            "Additional Information (optional)",
            height=100,
            placeholder="Any additional context, requirements, or preferences for this role…",
        )

    elif mode == "improve":
        improve_text = st.text_area(
            "Profile Improvements / New Information",
            height=300,
            placeholder="Paste your improvements, new experiences, or additional information in text or Markdown format…",
        )

    elif mode == "update":
        update_text = st.text_area(
            "Update Information (CV, notes, or changes)",
            height=300,
            placeholder="Paste your CV excerpt, change notes, or updated information in text or Markdown format…",
        )

    return AnalysisTarget(
        mode=mode,
        job_posting=job_posting,
        target_role=target_role,
        target_industry=target_industry,
        additional_info=additional_info,
        improve_text=improve_text,
        update_text=update_text,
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
    if target.mode == "improve" and not target.improve_text.strip():
        errors.append("Please provide the improvements or new information for your profile.")
    if target.mode == "update" and not target.update_text.strip():
        errors.append("Please provide the CV, notes, or update information.")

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
                {int(score)}
            </div>
            <div style="font-size:0.78rem;color:#94a3b8;margin-top:4px;">{html.escape(label)}</div>
        </div>""",
        unsafe_allow_html=True,
    )


def render_results(result, result_pl=None) -> None:
    """Render the full analysis result: scores, section feedback, keywords, roadmap, export.

    Args:
        result: :class:`~models.profile.AnalysisResult` to display.
        result_pl: Optional Polish translation of the result.
    """
    st.header("📊 Analysis Results")
    st.caption(f"Analysed with **{result.model_used}**")

    # Language toggle
    if result_pl:
        col_lang1, col_lang2 = st.columns(2)
        with col_lang1:
            show_english = st.radio(
                "Language",
                ["English 🇬🇧", "Polski 🇵🇱"],
                index=0,
                horizontal=True,
                key="language_toggle",
            )
        
        if show_english == "Polski 🇵🇱":
            result = result_pl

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
            f"{html.escape(kw)}</span>"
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
    col_md, col_pdf = st.columns(2)
    with col_md:
        st.download_button(
            label="⬇️ Download Report (Markdown)",
            data=result_to_markdown(result),
            file_name=DEFAULT_EXPORT_FILENAME,
            mime="text/markdown",
            use_container_width=True,
        )
    with col_pdf:
        st.download_button(
            label="⬇️ Download Report (PDF)",
            data=result_to_pdf(result),
            file_name=DEFAULT_EXPORT_FILENAME.replace(".md", ".pdf"),
            mime="application/pdf",
            use_container_width=True,
        )


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main() -> None:
    """Run the Streamlit application."""
    st.title("💼 LinkedIn Profile Optimizer")
    st.caption("AI-powered profile analysis to help you land your next role.")

    # Data privacy warning at the top
    st.warning(
        "🔐 **Privacy Notice:** Your data is processed as context-only (RAG mode) and is NOT used to train the model. "
        "However, it is transmitted to Anthropic's Claude API. **Do NOT paste sensitive personal data, "
        "phone numbers, real emails, or confidential company information.** Use anonymized or sample data only."
    )

    model_id, temperature, max_tokens = render_sidebar()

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
                    result = analyzer.analyze(profile, target, temperature=temperature, max_tokens=max_tokens)
                    st.session_state["last_result"] = result
                    st.session_state["last_result_pl"] = None
                except Exception as exc:  # noqa: BLE001
                    st.error(f"Analysis failed: {exc}")

    if "last_result" in st.session_state:
        st.markdown("---")
        
        # Polish translation checkbox
        col_checkbox1, col_checkbox2 = st.columns([3, 1])
        with col_checkbox1:
            translate_to_pl = st.checkbox(
                "🇵🇱 Translate to Polish / Przetłumacz na polski",
                value=False,
                key="translate_checkbox"
            )
        
        # Translate if checkbox is checked and translation not yet done
        if translate_to_pl and st.session_state.get("last_result_pl") is None:
            with st.spinner("Translating to Polish — proszę czekać…"):
                try:
                    analyzer = LinkedInAnalyzer(model_id=model_id)
                    result_pl = analyzer.translate_to_polish(st.session_state["last_result"], max_tokens=max_tokens)
                    st.session_state["last_result_pl"] = result_pl
                except Exception as exc:  # noqa: BLE001
                    st.error(f"Translation failed: {exc}")
        
        # Render results (English by default, Polish if checkbox is checked and translation exists)
        result_pl = st.session_state.get("last_result_pl") if translate_to_pl else None
        render_results(st.session_state["last_result"], result_pl)


if __name__ == "__main__":
    main()
