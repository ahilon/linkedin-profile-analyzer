# Changelog

All notable changes to this project are documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

---

## [Unreleased] — 1.1.0

### Planned
- **Cost display** — show estimated token cost per request (input + output tokens, per-model pricing)
- **Token usage optimisation** — smarter prompt trimming and response schema constraints to reduce average token consumption
- **Translation improvements** — dedicated token budget for Polish translation; option to set default output language (English / Polish) in the sidebar
- **API key in session** — allow users to paste their Anthropic API key directly in the UI without needing a `.env` file; key is stored in `st.session_state` only, never persisted
- **Improved export documents** — better PDF layout (typography, spacing, section dividers); Markdown report formatting improvements

---

## [1.0.0-beta] — 2026-05-18

### Added
- Streamlit web application with full LinkedIn profile analysis
- 6 analysis modes: General Quality, Target Job Posting, Target Role/Industry, Skills Gap Analysis, Improve Profile, Update Profile
- Model selector: Claude Opus 4.7, Sonnet 4.6, Haiku 4.5
- Temperature slider (0.0 – 2.0)
- Max Response Tokens slider (2 048 – 16 384, default 8 192) with contextual hint labels
- Section breakdown with scores (0–100), issues, suggestions, and rewritten versions
- Missing keywords panel
- Learning roadmap with curated resources
- Polish translation toggle (on-demand, separate API call)
- Export to Markdown
- Export to PDF (fpdf2, Unicode-capable via system Arial font)
- Graceful token-limit handling — truncated JSON falls back to partial extraction with a visible warning instead of crashing
- Privacy notice and data-transmission warning in sidebar and main view
- README with installation guide and troubleshooting section
