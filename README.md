# LinkedIn Profile Optimizer

![Version](https://img.shields.io/badge/version-1.0.0--beta-blue)
![Python](https://img.shields.io/badge/python-3.11%2B-brightgreen)
![License](https://img.shields.io/badge/license-MIT-green)
&nbsp;[Changelog](CHANGELOG.md)

A Streamlit web application that uses the Anthropic Claude API to analyse and optimise LinkedIn profiles. Paste your profile text, choose an analysis mode, and receive structured feedback with section scores, rewrite suggestions, keyword gaps, and a learning roadmap.

---

## Table of Contents

- [Features](#features)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Configuration](#configuration)
- [Running the App](#running-the-app)
- [Usage](#usage)
- [Export](#export)
- [Cost and Privacy Notes](#cost-and-privacy-notes)
- [Troubleshooting](#troubleshooting)
- [License](#license)

---

## Features

- **6 analysis modes**
  - General Quality — overall profile health check
  - Target Job Posting — match against a specific job ad
  - Target Role / Industry — align with a role or sector
  - Skills Gap Analysis — identify missing skills
  - Improve Profile — actionable rewrite suggestions
  - Update Profile — guidance for refreshing an existing profile
- **Model selector** — Claude Opus 4.7, Sonnet 4.6, Haiku 4.5
- **Temperature slider** (0.0 – 2.0) for response creativity
- **Max tokens slider** (2048 – 16 384, default 8 192)
- **Section breakdown** with scores (0–100), issues, suggestions, and rewritten versions
- **Missing keywords** highlighted per section
- **Learning roadmap** with curated resources
- **Language toggle** — English and Polish output
- **Export** — download results as Markdown or PDF

---

## Tech Stack

| Component | Library / Tool | Version |
|-----------|---------------|---------|
| Language | Python | 3.11+ (tested on 3.12) |
| Dependency management | Poetry | 2.x |
| UI | Streamlit | ^1.35 |
| Claude API client | Anthropic SDK | ^0.40 |
| Environment variables | python-dotenv | ^1.0 |
| PDF export | fpdf2 | ^2.8 |

---

## Project Structure

```
linkedin-optimizer/
├── app.py                  # Streamlit entry point
├── agents/
│   ├── analyzer.py         # LinkedInAnalyzer class — Claude API calls
│   └── prompts.py          # System prompt + per-mode prompt builders
├── models/
│   └── profile.py          # Dataclasses: ProfileInput, AnalysisTarget,
│                           #   AnalysisResult, SectionFeedback,
│                           #   LearningRecommendation
├── utils/
│   └── export.py           # result_to_markdown() and result_to_pdf()
├── consts.py               # AVAILABLE_MODELS, ANALYSIS_MODES,
│                           #   MAX_TOKENS, and other constants
├── env                     # Template — copy to .env and fill in your key
├── .env                    # Created by you (not committed)
├── pyproject.toml
└── README.md
```

---

## Prerequisites

Before you start, make sure you have the following installed and available.

1. **Python 3.11 or newer**
   Download from https://www.python.org/downloads/
   Verify with: `python --version`

2. **Poetry 2.x** (dependency manager)
   Installation guide: https://python-poetry.org/docs/#installation
   Verify with: `poetry --version`

3. **Anthropic API key**
   Create an account and generate a key at https://console.anthropic.com
   The API is pay-per-token — you need a funded account to make requests.

---

## Installation

```bash
# 1. Clone the repository
git clone <repo-url>
cd linkedin-optimizer

# 2. Install dependencies
poetry install

# 3. Create your environment file from the template
cp env .env
```

---

## Configuration

Open the `.env` file you just created and add your Anthropic API key:

```dotenv
ANTHROPIC_API_KEY=sk-ant-...your-key-here...
```

The key is loaded automatically at startup via `python-dotenv`. The `.env` file is not committed to version control — keep your key private.

---

## Running the App

```bash
poetry run streamlit run app.py
```

The app opens in your default browser at **http://localhost:8501**.

Streamlit has hot-reload built in: save any `.py` file and the app refreshes automatically without restarting.

---

## Usage

1. Open the app at http://localhost:8501.
2. In the **sidebar**, select:
   - Analysis mode
   - Claude model
   - Temperature
   - Max response tokens
   - Output language (English / Polish)
3. Paste your LinkedIn profile text into the main input area.
4. If the selected mode requires additional context (e.g. a job posting URL or target role), fill in the relevant field.
5. Click **Analyse** and wait for the results.
6. Review the section-by-section breakdown, scores, and suggestions.
7. Optionally download the results (see [Export](#export)).

---

## Export

Two export formats are available from the results panel:

- **Markdown** — plain `.md` file, suitable for pasting into any editor or note-taking tool.
- **PDF** — formatted `.pdf` file generated by fpdf2, ready to share or archive.

Both are produced by `utils/export.py` (`result_to_markdown()` and `result_to_pdf()`).

---

## Cost and Privacy Notes

**API costs**

Every analysis request sends tokens to Anthropic's API and incurs a charge.
- **Haiku 4.5** — lowest cost, fastest responses
- **Sonnet 4.6** — balanced cost and quality
- **Opus 4.7** — highest quality, most expensive

Keep an eye on your usage at https://console.anthropic.com/settings/cost.

**Privacy**

- Profile text is sent to Anthropic's API for each request. No data is stored by this application.
- Do **not** paste real phone numbers, email addresses, home addresses, or any confidential information into the app.
- Anthropic's data-handling policies apply to all content sent via the API. Review them at https://www.anthropic.com/legal/privacy.

---

## Troubleshooting

**`ANTHROPIC_API_KEY` not found / authentication error**
Ensure `.env` exists in the project root and contains a valid key. Double-check there are no trailing spaces or quotes around the value.

**Token limit / response cut off**
Increase the **Max Response Tokens** slider in the sidebar (up to 16 384). Large profiles with many sections may need 12 000+ tokens for a complete response.

**`poetry: command not found`**
Poetry was not added to your `PATH` during installation. Follow the post-install instructions at https://python-poetry.org/docs/#installation or restart your terminal.

**App does not open automatically**
Navigate to http://localhost:8501 in your browser manually. If that port is in use, Streamlit will suggest an alternative port in the terminal output.

**Dependency conflicts on install**
Ensure you are running Poetry 2.x (`poetry --version`) and Python 3.11+ (`python --version`). Create a fresh virtual environment if needed: `poetry env remove --all && poetry install`.

---

## Roadmap

Planned for **1.1.0** — see [CHANGELOG.md](CHANGELOG.md) for details.

- **Cost display** — estimated token cost shown after each request
- **Token usage optimisation** — reduced average consumption via smarter prompts
- **Translation improvements** — dedicated token budget for Polish output; configurable default language (English / Polish)
- **API key in session** — paste your key directly in the UI, no `.env` file required
- **Improved export documents** — better PDF typography and layout; cleaner Markdown report

---

## License

This project is licensed under the **MIT License**.
