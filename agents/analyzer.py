"""LinkedIn profile analyser agent powered by the Anthropic Claude API."""

import json
import os
import re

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

    def __init__(self, model_id: str, api_key: str | None = None) -> None:
        """Initialise the analyser with a specific Claude model.

        Args:
            model_id: Anthropic model identifier, e.g. ``'claude-sonnet-4-6'``.
            api_key:  Optional API key override. Falls back to ANTHROPIC_API_KEY env var.
                      Never persisted — used only for the lifetime of this instance.
        """
        self._client = anthropic.Anthropic(api_key=api_key or os.environ["ANTHROPIC_API_KEY"])
        self.model_id = model_id

    def analyze(
        self,
        profile: ProfileInput,
        target: AnalysisTarget,
        temperature: float | None = None,
        max_tokens: int | None = None,
    ) -> AnalysisResult:
        """Run a full profile analysis and return structured results.

        **RAG Mode (Session-based context only):**
        All input data is processed as context for this session only.
        The model is NOT trained or fine-tuned on user data.
        Temperature controls response diversity, NOT learning behavior.
        Data is not stored after the session ends.

        Args:
            profile: Raw text from each LinkedIn section.
            target:  Analysis mode and optional targeting details.
            temperature: Optional temperature override for the API call.
                        Does NOT affect model training or learning.
                        Only controls response creativity/consistency.

        Returns:
            Populated :class:`~models.profile.AnalysisResult`.

        Raises:
            anthropic.APIError: On API-level failures.
            json.JSONDecodeError: If the model returns malformed JSON despite instructions.
        """
        user_prompt = build_prompt(profile, target)
        raw = self._call_api(user_prompt, temperature, max_tokens)
        return self._parse_response(raw, self.model_id)

    def _call_api(
        self,
        user_prompt: str,
        temperature: float | None = None,
        max_tokens: int | None = None,
    ) -> str:
        """Send the prompt to the Claude API and return the raw text response.

        Args:
            user_prompt: The assembled user-facing prompt string.
            temperature: Optional temperature override. Uses ANALYSIS_TEMPERATURE if None.
            max_tokens: Optional token limit override. Uses MAX_TOKENS if None.

        Returns:
            Raw text content of the first message block.
        """
        if temperature is None:
            temperature = ANALYSIS_TEMPERATURE
        if max_tokens is None:
            max_tokens = MAX_TOKENS

        message = self._client.messages.create(
            model=self.model_id,
            max_tokens=max_tokens,
            temperature=temperature,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": user_prompt}],
        )
        return message.content[0].text

    @staticmethod
    def _partial_extract(text: str) -> tuple[dict, bool]:
        """Attempt best-effort extraction from a truncated JSON string.

        Returns:
            Tuple of (partial data dict, truncated=True).
        """
        data: dict = {
            "overall_score": 0,
            "summary": "",
            "sections": [],
            "missing_keywords": [],
            "learning_recommendations": [],
        }

        m = re.search(r'"overall_score"\s*:\s*(\d+)', text)
        if m:
            data["overall_score"] = int(m.group(1))

        m = re.search(r'"summary"\s*:\s*"((?:[^"\\]|\\.)*)"', text)
        if m:
            data["summary"] = m.group(1)

        return data, True

    @staticmethod
    def _parse_response(raw: str, model_id: str) -> AnalysisResult:
        """Parse the JSON response from Claude into an :class:`~models.profile.AnalysisResult`.

        Strips accidental markdown fences before parsing. Falls back to partial
        extraction when the response is truncated at the token limit.

        Args:
            raw:      Raw text returned by the API.
            model_id: Model identifier stored on the result for display purposes.

        Returns:
            Fully populated :class:`~models.profile.AnalysisResult`.
        """
        text = raw.strip()
        if text.startswith("```"):
            text = text.split("```", 2)[1]
            if text.startswith("json"):
                text = text[4:]
            text = text.rsplit("```", 1)[0].strip()

        truncated = False
        try:
            data = json.loads(text)
        except json.JSONDecodeError:
            data, truncated = LinkedInAnalyzer._partial_extract(text)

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

        summary = data.get("summary", "")
        if truncated:
            summary += (
                "\n\n⚠️ **Response was cut off** — the token limit was reached before the full "
                "analysis could be generated. "
                "Increase **Max Response Tokens** in the sidebar and run the analysis again."
            )

        return AnalysisResult(
            overall_score=int(data.get("overall_score", 0)),
            summary=summary,
            sections=sections,
            missing_keywords=data.get("missing_keywords", []),
            learning_recommendations=recommendations,
            model_used=model_id,
            raw_response=raw,
        )

    def translate_to_polish(
        self,
        result: AnalysisResult,
        max_tokens: int | None = None,
    ) -> AnalysisResult:
        """Translate an English analysis result to Polish.

        **RAG Mode (Session-based translation only):**
        Translation is performed as context-only processing.
        The model is NOT trained on user data through translation.
        Input data remains session-based and is not stored.

        Args:
            result: English AnalysisResult to translate.

        Returns:
            A new AnalysisResult with all text translated to Polish.

        Raises:
            anthropic.APIError: On API-level failures.
            json.JSONDecodeError: If the model returns malformed JSON despite instructions.
        """
        # Create a JSON representation of the result
        result_json = {
            "overall_score": result.overall_score,
            "summary": result.summary,
            "sections": [
                {
                    "name": s.name,
                    "score": s.score,
                    "issues": s.issues,
                    "suggestions": s.suggestions,
                    "rewritten": s.rewritten,
                }
                for s in result.sections
            ],
            "missing_keywords": result.missing_keywords,
            "learning_recommendations": [
                {
                    "skill": r.skill,
                    "reason": r.reason,
                    "resources": r.resources,
                }
                for r in result.learning_recommendations
            ],
        }

        translation_prompt = (
            "Translate the following LinkedIn profile analysis from English to Polish. "
            "Maintain the exact JSON structure, translate only the text content. "
            "Preserve all scores and structure. Return valid JSON only, no markdown fences.\n\n"
            f"{json.dumps(result_json, indent=2)}"
        )

        raw = self._call_api(translation_prompt, max_tokens=max_tokens)
        return self._parse_response(raw, result.model_used)
