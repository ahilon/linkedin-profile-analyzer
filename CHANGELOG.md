# Changelog

All notable changes to this project are documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

---

## [Unreleased] — 1.2.0

### Planned
- **Cost display** — show estimated token cost per request (input + output tokens, per-model pricing)
- **Smarter prompt trimming** — response schema constraints and prompt length optimisation to reduce average token consumption

---

## [1.1.0] — 2026-05-19

### Added
- **Section selector** — checkbox per LinkedIn section (Headline, About/Summary, Work Experience, Skills, Education, Certifications); unchecked sections are excluded entirely from the API prompt, reducing token usage; text is preserved in session state and grayed out in the UI, not deleted
- **Default language selector** — choose English or Polski as the default output language in the sidebar; translation always runs in the opposite direction
- **Session-only API key input** — paste an Anthropic API key directly in the sidebar without a `.env` file; stored in `st.session_state` only, never written to disk, cleared on page refresh
- **Translation cost confirmation** — when Polski default is selected, a checkbox confirms awareness of the ~2× token usage before analysis runs; English default shows a Proceed / Cancel dialog before translating

### Fixed
- **PDF bullet alignment** — multi-line bullet items now wrap with correct indentation; previously text ran side-by-side instead of stacking vertically
- **XSS hardening** — `html.escape()` applied to all AI-generated content passed to `unsafe_allow_html` blocks (score card labels, keyword badges)

### Changed
- **Certifications** label no longer marked as "(optional)" — all sections are now uniformly optional via the section selector checkboxes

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
