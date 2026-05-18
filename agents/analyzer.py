"""LinkedIn profile analyser agent powered by the Anthropic Claude API."""

import json
import os

import anthropic
from dotenv import load_dotenv

from agents.prompts import SYSTEM_PROMPT, build_prompt
from consts import ANALYSIS_TEMPERATURE, MAX_TOKENS
from models.profile import (
    AnalysisResult,
    AnalysisTarget,
    LearningRecommendation,
    ProfileInput,
    SectionFeedback,
)

load_dotenv()


class LinkedInAnalyzer:
    """Orchestrates profile analysis: builds prompts, calls Claude, parses results."""

    def __init__(self, model_id: str) -> None:
        """Initialise the analyser with a specific Claude model.

        Args:
            model_id: Anthropic model identifier, e.g. ``'claude-sonnet-4-6'``.
        """
        self._client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
        self.model_id = model_id

    def analyze(self, profile: ProfileInput, target: AnalysisTarget) -> AnalysisResult:
        """Run a full profile analysis and return structured results.

        Args:
            profile: Raw text from each LinkedIn section.
            target:  Analysis mode and optional targeting details.

        Returns:
            Populated :class:`~models.profile.AnalysisResult`.

        Raises:
            anthropic.APIError: On API-level failures.
            json.JSONDecodeError: If the model returns malformed JSON despite instructions.
        """
        user_prompt = build_prompt(profile, target)
        raw = self._call_api(user_prompt)
        return self._parse_response(raw, self.model_id)

    def _call_api(self, user_prompt: str) -> str:
        """Send the prompt to the Claude API and return the raw text response.

        Args:
            user_prompt: The assembled user-facing prompt string.

        Returns:
            Raw text content of the first message block.
        """
        message = self._client.messages.create(
            model=self.model_id,
            max_tokens=MAX_TOKENS,
            temperature=ANALYSIS_TEMPERATURE,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": user_prompt}],
        )
        return message.content[0].text

    @staticmethod
    def _parse_response(raw: str, model_id: str) -> AnalysisResult:
        """Parse the JSON response from Claude into an :class:`~models.profile.AnalysisResult`.

        Strips accidental markdown fences before parsing so the method is
        tolerant of models that ignore the "no fences" instruction.

        Args:
            raw:      Raw text returned by the API.
            model_id: Model identifier stored on the result for display purposes.

        Returns:
            Fully populated :class:`~models.profile.AnalysisResult`.
        """
        text = raw.strip()
        if text.startswith("```"):
            # Remove opening fence (```json or ```)
            text = text.split("```", 2)[1]
            if text.startswith("json"):
                text = text[4:]
            # Remove closing fence if present
            text = text.rsplit("```", 1)[0].strip()

        data = json.loads(text)

        sections = [
            SectionFeedback(
                name=s.get("name", ""),
                score=int(s.get("score", 0)),
                issues=s.get("issues", []),
                suggestions=s.get("suggestions", []),
                rewritten=s.get("rewritten", ""),
            )
            for s in data.get("sections", [])
        ]

        recommendations = [
            LearningRecommendation(
                skill=r.get("skill", ""),
                reason=r.get("reason", ""),
                resources=r.get("resources", []),
            )
            for r in data.get("learning_recommendations", [])
        ]

        return AnalysisResult(
            overall_score=int(data.get("overall_score", 0)),
            summary=data.get("summary", ""),
            sections=sections,
            missing_keywords=data.get("missing_keywords", []),
            learning_recommendations=recommendations,
            model_used=model_id,
            raw_response=raw,
        )
