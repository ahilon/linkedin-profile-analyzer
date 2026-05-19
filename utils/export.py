"""Export utilities — convert analysis results to downloadable formats."""

import os
import re

from consts import SCORE_GOOD, SCORE_OK
from models.profile import AnalysisResult


def result_to_markdown(result: AnalysisResult) -> str:
    """Convert an :class:`~models.profile.AnalysisResult` to a formatted Markdown report."""
    lines = [
        "# LinkedIn Profile Analysis Report",
        "\n---",
        "\n## 🔐 Privacy & Security Notice",
        "\nThis analysis was performed in **RAG mode (session-based context only)**.",
        "\n**Important:**",
        "- Your data was NOT used to train or fine-tune the AI model",
        "- This analysis is session-based and not stored",
        "- The model does not learn or remember your information",
        "- Temperature controls response creativity, NOT model learning",
        "\n**Data Transmission Warning:**",
        "Your input data was transmitted to Anthropic's Claude API during processing.",
        "Ensure you use anonymized or sample data, not sensitive personal information.",
        "\n---",
        f"\n**Model used:** {result.model_used}",
        f"\n## Overall Score: {result.overall_score} / 100",
        f"\n{result.summary}",
        "\n---\n",
        "## Section Breakdown\n",
    ]

    for section in result.sections:
        indicator = _score_indicator(section.score)
        lines.append(f"### {section.name} — {section.score}/100 {indicator}")
        if section.issues:
            lines.append("\n**Issues:**")
            lines.extend(f"- {issue}" for issue in section.issues)
        if section.suggestions:
            lines.append("\n**Suggestions:**")
            lines.extend(f"- {s}" for s in section.suggestions)
        if section.rewritten:
            lines.append(f"\n**Suggested Rewrite:**\n> {section.rewritten}")
        lines.append("")

    if result.missing_keywords:
        lines += ["\n---\n", "## Missing Keywords\n"]
        lines.append(", ".join(f"`{kw}`" for kw in result.missing_keywords))

    if result.learning_recommendations:
        lines += ["\n---\n", "## Learning Roadmap\n"]
        for i, rec in enumerate(result.learning_recommendations, 1):
            lines.append(f"### {i}. {rec.skill}")
            lines.append(f"_{rec.reason}_\n")
            if rec.resources:
                lines.append("**Resources:**")
                lines.extend(f"- {resource}" for resource in rec.resources)
            lines.append("")

    return "\n".join(lines)


def result_to_pdf(result: AnalysisResult) -> bytes:
    """Convert an :class:`~models.profile.AnalysisResult` to a formatted PDF report."""
    from fpdf import FPDF  # imported lazily — not required for Markdown-only usage

    def clean(text: str) -> str:
        return re.sub(r"[\U0001F000-\U0001FFFF\U00002600-\U000027BF⭐⭕]+", "", text).strip()

    def score_rgb(score: int) -> tuple[int, int, int]:
        if score >= SCORE_GOOD:
            return (34, 197, 94)
        if score >= SCORE_OK:
            return (234, 179, 8)
        return (239, 68, 68)

    pdf = FPDF()
    pdf.set_margins(20, 20, 20)
    pdf.set_auto_page_break(auto=True, margin=20)

    unicode_font = _load_unicode_font(pdf)

    def fnt(bold: bool = False, size: int = 11) -> None:
        style = "B" if bold else ""
        pdf.set_font(unicode_font if unicode_font else "Helvetica", style, size)

    def bullets(items: list[str], color: tuple[int, int, int], size: int = 10) -> None:
        """Render a bulleted list with correct indentation on line-wrap."""
        INDENT = 7
        orig_lm = pdf.l_margin
        fnt(size=size)
        pdf.set_text_color(*color)
        for item in items:
            y = pdf.get_y()
            pdf.set_x(orig_lm)
            pdf.cell(INDENT, 5, "-")
            # Temporarily shift left margin so multi_cell wraps at the same indent
            pdf.set_left_margin(orig_lm + INDENT)
            pdf.set_xy(orig_lm + INDENT, y)
            pdf.multi_cell(pdf.w - (orig_lm + INDENT) - pdf.r_margin, 5, clean(item))
            pdf.set_left_margin(orig_lm)
            pdf.set_x(orig_lm)

    pdf.add_page()
    eff_w = pdf.w - pdf.l_margin - pdf.r_margin

    # Title
    fnt(bold=True, size=20)
    pdf.set_text_color(15, 23, 42)
    pdf.cell(0, 12, "LinkedIn Profile Analysis Report", new_x="LMARGIN", new_y="NEXT")
    fnt(size=10)
    pdf.set_text_color(100, 116, 139)
    pdf.cell(0, 6, f"Model: {result.model_used}", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    # Overall score badge + summary
    r, g, b = score_rgb(result.overall_score)
    fnt(bold=True, size=28)
    pdf.set_fill_color(r, g, b)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(28, 14, str(result.overall_score), fill=True, align="C")
    fnt(bold=True, size=11)
    pdf.set_text_color(100, 116, 139)
    pdf.cell(0, 14, "  / 100  Overall Score", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    fnt(size=11)
    pdf.set_text_color(30, 41, 59)
    pdf.multi_cell(eff_w, 6, clean(result.summary))
    pdf.ln(6)

    _hr(pdf)

    # Section breakdown
    if result.sections:
        fnt(bold=True, size=14)
        pdf.set_text_color(15, 23, 42)
        pdf.cell(0, 9, "Section Breakdown", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(2)

        for sec in result.sections:
            sr, sg, sb = score_rgb(sec.score)

            # Section name (truncated if needed) + score on same line
            fnt(bold=True, size=11)
            pdf.set_text_color(15, 23, 42)
            pdf.set_x(pdf.l_margin)
            pdf.cell(eff_w - 26, 7, clean(sec.name), new_x="RIGHT", new_y="TOP")
            pdf.set_text_color(sr, sg, sb)
            pdf.cell(26, 7, f"{sec.score}/100", align="R", new_x="LMARGIN", new_y="NEXT")

            # Progress bar
            bx, by, bh = pdf.l_margin, pdf.get_y(), 3
            pdf.set_fill_color(226, 232, 240)
            pdf.rect(bx, by, eff_w, bh, style="F")
            filled = eff_w * sec.score / 100
            if filled > 0:
                pdf.set_fill_color(sr, sg, sb)
                pdf.rect(bx, by, filled, bh, style="F")
            pdf.set_y(by + bh + 4)
            pdf.set_x(pdf.l_margin)

            if sec.issues:
                fnt(bold=True, size=10)
                pdf.set_text_color(30, 41, 59)
                pdf.cell(0, 6, "Issues:", new_x="LMARGIN", new_y="NEXT")
                bullets(sec.issues, (71, 85, 105))

            if sec.suggestions:
                fnt(bold=True, size=10)
                pdf.set_text_color(30, 41, 59)
                pdf.cell(0, 6, "Suggestions:", new_x="LMARGIN", new_y="NEXT")
                bullets(sec.suggestions, (51, 65, 85))

            if sec.rewritten:
                fnt(bold=True, size=10)
                pdf.set_text_color(30, 41, 59)
                pdf.cell(0, 6, "Suggested Rewrite:", new_x="LMARGIN", new_y="NEXT")
                fnt(size=10)
                pdf.set_fill_color(240, 253, 244)
                pdf.set_text_color(22, 101, 52)
                pdf.set_x(pdf.l_margin)
                pdf.multi_cell(eff_w, 5, clean(sec.rewritten), fill=True)

            pdf.ln(5)
            pdf.set_x(pdf.l_margin)

    # Missing keywords
    if result.missing_keywords:
        _hr(pdf)
        fnt(bold=True, size=14)
        pdf.set_text_color(15, 23, 42)
        pdf.cell(0, 9, "Missing Keywords", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(2)
        fnt(size=10)
        pdf.set_text_color(51, 65, 85)
        pdf.set_x(pdf.l_margin)
        pdf.multi_cell(eff_w, 6, ", ".join(result.missing_keywords))
        pdf.ln(4)

    # Learning roadmap
    if result.learning_recommendations:
        _hr(pdf)
        fnt(bold=True, size=14)
        pdf.set_text_color(15, 23, 42)
        pdf.cell(0, 9, "Learning Roadmap", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(2)

        for i, rec in enumerate(result.learning_recommendations, 1):
            fnt(bold=True, size=11)
            pdf.set_text_color(30, 41, 59)
            pdf.set_x(pdf.l_margin)
            pdf.cell(0, 7, f"{i}. {clean(rec.skill)}", new_x="LMARGIN", new_y="NEXT")
            fnt(size=10)
            pdf.set_text_color(71, 85, 105)
            pdf.set_x(pdf.l_margin)
            pdf.multi_cell(eff_w, 5, clean(rec.reason))
            if rec.resources:
                fnt(bold=True, size=10)
                pdf.set_text_color(30, 41, 59)
                pdf.cell(0, 5, "Resources:", new_x="LMARGIN", new_y="NEXT")
                bullets(rec.resources, (71, 85, 105))
            pdf.ln(3)
            pdf.set_x(pdf.l_margin)

    return bytes(pdf.output())


def _hr(pdf) -> None:
    """Draw a horizontal rule at the current Y position."""
    y = pdf.get_y()
    pdf.set_draw_color(226, 232, 240)
    pdf.line(pdf.l_margin, y, pdf.w - pdf.r_margin, y)
    pdf.ln(6)


def _load_unicode_font(pdf) -> str | None:
    """Register a system TTF font for Unicode support and return its name, or None."""
    candidates = [
        ("C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/arialbd.ttf"),
        (
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        ),
        (
            "/System/Library/Fonts/Supplemental/Arial.ttf",
            "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        ),
    ]
    for reg, bold in candidates:
        if os.path.exists(reg):
            pdf.add_font("F", "", reg)
            pdf.add_font("F", "B", bold if os.path.exists(bold) else reg)
            return "F"
    return None


def _score_indicator(score: int) -> str:
    if score >= SCORE_GOOD:
        return "🟢"
    if score >= SCORE_OK:
        return "🟡"
    return "🔴"
