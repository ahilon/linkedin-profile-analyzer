"""Export utilities — convert analysis results to downloadable formats."""

from consts import SCORE_GOOD, SCORE_OK
from models.profile import AnalysisResult


def result_to_markdown(result: AnalysisResult) -> str:
    """Convert an :class:`~models.profile.AnalysisResult` to a formatted Markdown report.

    Args:
        result: The analysis result to serialise.

    Returns:
        Markdown string suitable for download or display in any Markdown renderer.
    """
    lines = [
        "# LinkedIn Profile Analysis Report",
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


def _score_indicator(score: int) -> str:
    """Return a colour-coded emoji for the given score.

    Args:
        score: Integer score in the range 0–100.

    Returns:
        Single emoji string: green (good), yellow (ok), or red (poor).
    """
    if score >= SCORE_GOOD:
        return "🟢"
    if score >= SCORE_OK:
        return "🟡"
    return "🔴"
