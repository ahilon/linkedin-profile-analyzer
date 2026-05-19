"""Data models for LinkedIn profile analysis."""

from dataclasses import dataclass, field


@dataclass
class ProfileInput:
    """Raw text pasted from each LinkedIn profile section."""

    headline: str = ""
    about: str = ""
    experience: str = ""
    skills: str = ""
    education: str = ""
    certifications: str = ""

    def has_content(self) -> bool:
        """Return True if at least one meaningful section was filled in."""
        return any([
            self.headline, self.about, self.experience,
            self.skills, self.education, self.certifications,
        ])


@dataclass
class AnalysisTarget:
    """Defines what the profile should be optimised against."""

    mode: str  # 'general' | 'job_posting' | 'target_role' | 'gap_analysis' | 'improve' | 'update'
    excluded_sections: set = field(default_factory=set)  # section keys to skip entirely
    job_posting: str = ""
    target_role: str = ""
    target_industry: str = ""
    additional_info: str = ""  # Extra context for target_role/gap_analysis
    improve_text: str = ""  # Text to improve profile with
    update_text: str = ""  # Text with changes to update profile


@dataclass
class SectionFeedback:
    """AI feedback for a single LinkedIn section."""

    name: str
    score: int
    issues: list[str] = field(default_factory=list)
    suggestions: list[str] = field(default_factory=list)
    rewritten: str = ""


@dataclass
class LearningRecommendation:
    """A single skill to acquire and how to acquire it."""

    skill: str
    reason: str
    resources: list[str] = field(default_factory=list)


@dataclass
class AnalysisResult:
    """Complete result returned by the analyzer agent."""

    overall_score: int
    summary: str
    sections: list[SectionFeedback] = field(default_factory=list)
    missing_keywords: list[str] = field(default_factory=list)
    learning_recommendations: list[LearningRecommendation] = field(default_factory=list)
    model_used: str = ""
    raw_response: str = ""
