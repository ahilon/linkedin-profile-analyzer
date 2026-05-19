"""System and user prompts for the LinkedIn profile analyzer."""

from models.profile import AnalysisTarget, ProfileInput

SYSTEM_PROMPT = (
    "You are an expert LinkedIn profile optimiser and career coach with deep knowledge of "
    "ATS systems, recruiter behaviour, and modern hiring practices across all industries. "
    "Analyse profiles and return actionable, specific feedback. "
    "Always respond with valid JSON matching the exact schema provided — no markdown fences, "
    "no extra text. Be honest and concrete; avoid generic platitudes. "
    "Score guidelines: 0–40 = Poor, 41–60 = Needs Work, 61–80 = Good, 81–100 = Excellent."
)

_RESPONSE_SCHEMA = """\
{
  "overall_score": <integer 0-100>,
  "summary": "<2-3 sentence executive summary>",
  "sections": [
    {
      "name": "<section name>",
      "score": <integer 0-100>,
      "issues": ["<specific issue>"],
      "suggestions": ["<actionable suggestion>"],
      "rewritten": "<improved version or empty string>"
    }
  ],
  "missing_keywords": ["<keyword>"],
  "learning_recommendations": [
    {
      "skill": "<skill name>",
      "reason": "<why this matters>",
      "resources": ["<specific course, book, or certification>"]
    }
  ]
}"""


_ALL_SECTIONS = ("headline", "about", "experience", "skills", "education", "certifications")


def _format_profile(profile: ProfileInput, excluded: set | None = None) -> str:
    """Render a ProfileInput as a labelled text block for inclusion in a prompt.

    Sections listed in *excluded* are omitted entirely to reduce token usage.
    """
    ex = excluded or set()

    mapping = [
        ("headline",       f"Headline: {profile.headline or '(not provided)'}"),
        ("about",          f"About/Summary:\n{profile.about or '(not provided)'}"),
        ("experience",     f"Work Experience:\n{profile.experience or '(not provided)'}"),
        ("skills",         f"Skills:\n{profile.skills or '(not provided)'}"),
        ("education",      f"Education:\n{profile.education or '(not provided)'}"),
        ("certifications", f"Certifications:\n{profile.certifications or '(not provided)'}"),
    ]

    parts = [text for key, text in mapping if key not in ex]

    prefix = ""
    if ex:
        active = [key for key in _ALL_SECTIONS if key not in ex]
        if active:
            prefix = (
                f"IMPORTANT: The user has selected only these sections for analysis: "
                f"{', '.join(active)}. Analyse and score ONLY these sections. "
                f"Do not mention or score any other sections.\n\n"
            )

    return prefix + "\n\n".join(parts)


def build_prompt(profile: ProfileInput, target: AnalysisTarget) -> str:
    """Build the user-facing prompt for the given analysis mode.

    Args:
        profile: Populated profile sections.
        target:  Analysis mode and optional target details.

    Returns:
        A fully-formed user prompt string ready to send to the API.
    """
    profile_block = _format_profile(profile, excluded=target.excluded_sections)

    if target.mode == "job_posting":
        return (
            "Analyse how well this LinkedIn profile matches the job posting below. "
            "Identify gaps and provide specific optimisation advice.\n\n"
            f"JOB POSTING:\n{target.job_posting}\n\n"
            "---\n\n"
            f"PROFILE:\n{profile_block}\n\n"
            f"Return JSON matching this schema exactly:\n{_RESPONSE_SCHEMA}\n\n"
            "Return only valid JSON, no markdown fences."
        )

    if target.mode == "target_role":
        role = target.target_role or "Not specified"
        industry = target.target_industry or "Not specified"
        additional = target.additional_info or ""
        
        prompt = (
            "Analyse this profile in the context of someone targeting the role and industry below."
            "\n\n"
            f"TARGET ROLE: {role}\n"
            f"TARGET INDUSTRY: {industry}\n"
        )
        if additional:
            prompt += f"\nADDITIONAL CONTEXT:\n{additional}\n"
        
        prompt += (
            f"\nPROFILE:\n{profile_block}\n\n"
            f"Return JSON matching this schema exactly:\n{_RESPONSE_SCHEMA}\n\n"
            "Return only valid JSON, no markdown fences."
        )
        return prompt

    if target.mode == "gap_analysis":
        role = target.target_role or "Senior professional / career advancement"
        industry = target.target_industry or "Not specified"
        additional = target.additional_info or ""
        
        prompt = (
            "Perform a detailed skills gap analysis for this profile. "
            "Provide at least 5 learning recommendations with specific, real resources.\n\n"
            f"TARGET ROLE: {role}\n"
            f"TARGET INDUSTRY: {industry}\n"
        )
        if additional:
            prompt += f"\nADDITIONAL CONTEXT:\n{additional}\n"
        
        prompt += (
            f"\nPROFILE:\n{profile_block}\n\n"
            f"Return JSON matching this schema exactly:\n{_RESPONSE_SCHEMA}\n\n"
            "Return only valid JSON, no markdown fences."
        )
        return prompt

    if target.mode == "improve":
        return (
            "The user wants to improve their LinkedIn profile with new information. "
            "Analyse how to best integrate the new information into the existing profile. "
            "Provide specific suggestions for each section and rewritten versions.\n\n"
            f"CURRENT PROFILE:\n{profile_block}\n\n"
            f"NEW INFORMATION TO ADD:\n{target.improve_text}\n\n"
            f"Return JSON matching this schema exactly:\n{_RESPONSE_SCHEMA}\n\n"
            "Return only valid JSON, no markdown fences."
        )

    if target.mode == "update":
        return (
            "The user is updating their LinkedIn profile with information from their CV or notes. "
            "Analyse the provided information and suggest how to integrate it into the existing "
            "profile. Focus on enhancing and updating the profile content with the new data.\n\n"
            f"CURRENT PROFILE:\n{profile_block}\n\n"
            f"NEW INFORMATION / CV DATA:\n{target.update_text}\n\n"
            f"Return JSON matching this schema exactly:\n{_RESPONSE_SCHEMA}\n\n"
            "Return only valid JSON, no markdown fences."
        )

    # Default: general quality analysis
    return (
        "Analyse this LinkedIn profile for overall quality, completeness, and effectiveness. "
        "Provide actionable feedback on how to improve each section.\n\n"
        f"PROFILE:\n{profile_block}\n\n"
        f"Return JSON matching this schema exactly:\n{_RESPONSE_SCHEMA}\n\n"
        "Return only valid JSON, no markdown fences."
    )
