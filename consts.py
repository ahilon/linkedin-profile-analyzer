"""Application-wide constants for the LinkedIn Profile Optimizer."""

# ---------------------------------------------------------------------------
# Claude models available for selection in the UI
# ---------------------------------------------------------------------------

AVAILABLE_MODELS = [
    {"id": "claude-opus-4-7", "label": "Claude Opus 4.7 — Most Capable"},
    {"id": "claude-sonnet-4-6", "label": "Claude Sonnet 4.6 — Balanced"},
    {"id": "claude-haiku-4-5-20251001", "label": "Claude Haiku 4.5 — Fast"},
]

DEFAULT_MODEL_INDEX = 1  # Sonnet selected by default

# ---------------------------------------------------------------------------
# Analysis modes
# ---------------------------------------------------------------------------

ANALYSIS_MODES = {
    "general": "General Profile Quality",
    "job_posting": "Target Job Posting",
    "target_role": "Target Role / Industry",
    "gap_analysis": "Skills Gap Analysis",
    "improve": "Improve Profile",
    "update": "Update Profile",
}

# ---------------------------------------------------------------------------
# Profile sections
# ---------------------------------------------------------------------------

PROFILE_SECTIONS = [
    "headline",
    "about",
    "experience",
    "skills",
    "education",
    "certifications",
]

SECTION_LABELS = {
    "headline": "Headline",
    "about": "About / Summary",
    "experience": "Work Experience",
    "skills": "Skills",
    "education": "Education",
    "certifications": "Certifications (optional)",
}

# ---------------------------------------------------------------------------
# API parameters
# ---------------------------------------------------------------------------

MAX_TOKENS = 8192
MAX_TOKENS_MIN = 2048
MAX_TOKENS_MAX = 16384
MAX_TOKENS_STEP = 512
ANALYSIS_TEMPERATURE = 0.3

# ---------------------------------------------------------------------------
# Score thresholds used for colour-coding
# ---------------------------------------------------------------------------

SCORE_GOOD = 80
SCORE_OK = 60

# ---------------------------------------------------------------------------
# Export
# ---------------------------------------------------------------------------

DEFAULT_EXPORT_FILENAME = "linkedin_analysis.md"
