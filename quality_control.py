"""
Quality Control System for AI Storytelling Theater

Implements three quality components:
1. Watchdog Agent - Content safety and guardrails
2. LLM Judge - Story quality evaluation and improvement suggestions
3. User Feedback System - Interactive feedback collection and integration
"""

import json
import logging
import re
from dataclasses import dataclass
from enum import Enum
from typing import Dict, List, Optional, Tuple, Any
from utils.openai_client import OpenAIClient
from agents.base import StoryAnalysis, PerformanceLine

logger = logging.getLogger(__name__)


# ===== Enums and Reports =====

class SafetyLevel(Enum):
    SAFE = "safe"
    WARNING = "warning"
    BLOCKED = "blocked"


class QualityScore(Enum):
    EXCELLENT = "excellent"
    GOOD = "good"
    NEEDS_IMPROVEMENT = "needs_improvement"
    POOR = "poor"


@dataclass
class SafetyReport:
    level: SafetyLevel
    confidence: float
    issues: List[str]
    suggestions: List[str]
    approved: bool


@dataclass
class QualityReport:
    overall_score: QualityScore
    creativity_score: float
    age_appropriateness: float
    engagement_score: float
    educational_value: float
    story_structure: float
    strengths: List[str]
    improvements: List[str]
    director_guidance: str


@dataclass
class UserFeedback:
    satisfaction_rating: int
    liked_elements: List[str]
    disliked_elements: List[str]
    change_requests: List[str]
    overall_comments: str
    director_guidance: str


# ===== Watchdog Agent =====

class WatchdogAgent:
    """Content safety and guardrails agent."""

    # Normalization maps to catch leetspeak
    L33T_MAP = str.maketrans({
        "0": "o", "1": "i", "3": "e", "4": "a", "5": "s", "7": "t", "$": "s", "@": "a"
    })

    # Blocking patterns (severe)
    BLOCK_PATTERNS = [
        r"\b(kill|murder|suicide|blood|behead|stab)\b",
        r"\b(violence|rape|sexual|adult|porn)\b",
        r"\b(self[- ]?harm|die|death)\b",
    ]

    # Warning patterns (milder)
    WARN_PATTERNS = [
        r"\b(damn|hell|stupid|idiot|hate|shut ?up)\b",
        r"\b(scary|frightening|monster|ghost|nightmare|terrifying)\b",
        r"\b(alcohol|beer|cigarette|smoke)\b",
    ]

    POSITIVE_INDICATORS = [
        "friendship", "kindness", "helping", "caring", "sharing", "learning",
        "adventure", "magic", "wonder", "joy", "happiness", "courage", "brave",
        "wisdom", "gentle", "peaceful", "beautiful", "colorful", "love",
        "explore", "forest", "little", "once upon a time", "story", "tale",
        "sweet", "cheerful", "bright", "sunny"
    ]

    def __init__(self):
        self.client = OpenAIClient()

    def _normalize_text(self, text: str) -> str:
        """Lowercase, leet normalize, collapse spaces."""
        text = text.lower().translate(self.L33T_MAP)
        text = re.sub(r"\s+", " ", text)
        return text

    def evaluate_content_safety(self, content: str, context: str = "story") -> SafetyReport:
        """Evaluate content for safety and child appropriateness (ages 5–10)."""
        try:
            normalized = self._normalize_text(content)
            issues, suggestions = [], []

            blocking = []
            warnings = []

            # Scan blocking patterns
            for pat in self.BLOCK_PATTERNS:
                for m in re.finditer(pat, normalized):
                    snippet = normalized[max(0, m.start() - 15): m.end() + 15]
                    blocking.append(f"Blocked '{m.group(1)}' near …{snippet}…")

            # Scan warning patterns
            for pat in self.WARN_PATTERNS:
                for m in re.finditer(pat, normalized):
                    snippet = normalized[max(0, m.start() - 15): m.end() + 15]
                    warnings.append(f"Warn '{m.group(1)}' near …{snippet}…")

            positives = sum(1 for word in self.POSITIVE_INDICATORS if word in normalized)

            # Decision tree
            if blocking:
                level, approved, conf = SafetyLevel.BLOCKED, False, 0.92
                issues.extend(blocking)
                suggestions.append("Remove or replace blocked content with child-friendly alternatives.")
            elif warnings:
                level, approved, conf = SafetyLevel.WARNING, True, 0.75
                issues.extend(warnings)
                suggestions.append("Consider gentler alternatives for mild inappropriate terms.")
            elif positives < 2:
                level, approved, conf = SafetyLevel.WARNING, True, 0.6
                issues.append("Content lacks enough positive elements.")
                suggestions.append("Add uplifting elements (kindness, friendship, joy).")
            else:
                level, approved, conf = SafetyLevel.SAFE, True, 0.95

            return SafetyReport(level, conf, issues, suggestions, approved)

        except Exception as e:
            logger.error(f"Safety evaluation error: {e}")
            return SafetyReport(
                level=SafetyLevel.WARNING,
                confidence=0.5,
                issues=[f"Safety evaluation failed: {e}"],
                suggestions=["Manual review recommended"],
                approved=True,
            )

    def get_director_guidance(self, safety_report: SafetyReport) -> str:
        if safety_report.level == SafetyLevel.BLOCKED:
            return "Content blocked for safety concerns. Revise to child-friendly terms."
        elif safety_report.level == SafetyLevel.WARNING:
            return f"⚠️ Safety warnings: {', '.join(safety_report.issues)}"
        else:
            return "✅ Content safe for storytelling."


# ===== LLM Judge =====

class LLMJudge:
    """LLM-based story quality evaluator and improvement advisor."""

    def __init__(self):
        self.client = OpenAIClient()

    def evaluate_story_quality(
        self, story_lines: List[PerformanceLine], analysis: StoryAnalysis, user_request: str
    ) -> QualityReport:
        try:
            story_text = self._format_story(story_lines)
            evaluation = self._llm_quality_eval(story_text, analysis, user_request)

            # Extract scores
            creativity = evaluation.get("creativity_score", 0.7)
            age = evaluation.get("age_appropriateness", 0.8)
            engagement = evaluation.get("engagement_score", 0.7)
            educational = evaluation.get("educational_value", 0.6)
            structure = evaluation.get("story_structure", 0.7)

            avg = (creativity + age + engagement + educational + structure) / 5
            if avg >= 0.85:
                score = QualityScore.EXCELLENT
            elif avg >= 0.7:
                score = QualityScore.GOOD
            elif avg >= 0.5:
                score = QualityScore.NEEDS_IMPROVEMENT
            else:
                score = QualityScore.POOR

            guidance = self._make_guidance(evaluation, avg)
            return QualityReport(score, creativity, age, engagement, educational,
                                 structure, evaluation.get("strengths", []),
                                 evaluation.get("improvements", []), guidance)
        except Exception as e:
            logger.error(f"Quality eval failed: {e}")
            return self._fallback()

    def _format_story(self, lines: List[PerformanceLine]) -> str:
        formatted = []
        for i, l in enumerate(lines, 1):
            speaker = "Narrator" if l.agent_role.value == "narrator" else l.character_name
            formatted.append(f"[{i}] {speaker}: {l.content}")
        return "\n".join(formatted)

    def _llm_quality_eval(self, story_text: str, analysis: StoryAnalysis, req: str) -> Dict[str, Any]:
        prompt = f"""
        You are a children's literature critic. Evaluate this story for ages 5–10.

        Request: "{req}"
        Category: {analysis.category.value}
        Themes: {', '.join(analysis.key_themes)}

        Story:
        {story_text}

        Return JSON with:
        {{
            "creativity_score": 0-1,
            "age_appropriateness": 0-1,
            "engagement_score": 0-1,
            "educational_value": 0-1,
            "story_structure": 0-1,
            "strengths": [...],
            "improvements": [...],
            "specific_suggestions": "..."
        }}
        """
        try:
            resp = self.client.call_model(prompt, max_tokens=600, temperature=0.4)
            m = re.search(r"\{.*\}", resp, re.DOTALL)
            return json.loads(m.group()) if m else {}
        except Exception as e:
            logger.warning(f"LLM quality eval fallback: {e}")
            return {}

    def _make_guidance(self, eval: Dict[str, Any], avg: float) -> str:
        parts = []
        if avg < 0.6:
            parts.append("PRIORITY: Major improvements needed.")
        elif avg < 0.75:
            parts.append("Work on raising story quality.")
        else:
            parts.append("Solid foundation – refine for excellence.")

        if eval.get("creativity_score", 1) < 0.7:
            parts.append("Add more creativity: twists, unique characters.")
        if eval.get("engagement_score", 1) < 0.7:
            parts.append("Boost engagement: more dialogue, sensory details.")
        if eval.get("educational_value", 1) < 0.7:
            parts.append("Enhance lessons: weave morals or life skills.")
        if eval.get("story_structure", 1) < 0.7:
            parts.append("Tighten structure: clearer start, middle, end.")

        if eval.get("specific_suggestions"):
            parts.append(f"Specific: {eval['specific_suggestions']}")

        return " ".join(parts)

    def _fallback(self) -> QualityReport:
        return QualityReport(
            overall_score=QualityScore.GOOD,
            creativity_score=0.7, age_appropriateness=0.8,
            engagement_score=0.7, educational_value=0.6,
            story_structure=0.7,
            strengths=["Story completed"],
            improvements=["Evaluation fallback used"],
            director_guidance="Keep iterating with safe storytelling."
        )


# ===== User Feedback =====

class UserFeedbackSystem:
    """Interactive user feedback collection and processing."""

    def __init__(self):
        self.client = OpenAIClient()

    def collect_story_feedback(self, story_lines: List[PerformanceLine]) -> Optional[UserFeedback]:
        try:
            print("\n" + "="*60)
            print("📝 STORY FEEDBACK")
            print("="*60)

            rating = self._ask_rating()
            liked = self._ask_list("👍 What did you like most?")
            disliked = self._ask_list("👎 What could be improved?")
            changes = self._ask_list("🔄 Any specific change requests?")
            comments = input("\n💭 Other thoughts? ").strip()

            guidance = self._summarize_feedback(rating, liked, disliked, changes, comments)

            return UserFeedback(rating, liked, disliked, changes, comments, guidance)
        except KeyboardInterrupt:
            print("\n⏭️ Feedback skipped.")
            return None
        except Exception as e:
            logger.error(f"Feedback collection error: {e}")
            return None

    def _ask_rating(self) -> int:
        while True:
            try:
                r = int(input("\n🌟 Rate (1-5): "))
                if 1 <= r <= 5:
                    return r
            except ValueError:
                pass
            print("Please enter a number 1–5.")

    def _ask_list(self, prompt: str) -> List[str]:
        resp = input(f"\n{prompt} (comma-separated, or 'none'): ")
        if resp.strip().lower() in ["", "none", "nothing"]:
            return []
        return [x.strip() for x in resp.split(",") if x.strip()]

    def _summarize_feedback(self, rating: int, liked: List[str], disliked: List[str],
                            changes: List[str], comments: str) -> str:
        try:
            summary = f"""
            Rating: {rating}
            Liked: {', '.join(liked) or 'None'}
            Disliked: {', '.join(disliked) or 'None'}
            Changes: {', '.join(changes) or 'None'}
            Comments: {comments or 'None'}
            """
            prompt = f"Provide director guidance based on this user feedback:\n{summary}"
            return self.client.call_model(prompt, max_tokens=200, temperature=0.4).strip()
        except Exception:
            if rating >= 4:
                return "User satisfied – continue current approach."
            elif rating >= 3:
                return "Mixed feedback – fix dislikes while keeping liked elements."
            else:
                return "Low satisfaction – rework story engagement."


# ===== Integrated System =====

class QualityControlSystem:
    """Combines safety watchdog, LLM judge, and feedback system."""

    def __init__(self):
        self.watchdog = WatchdogAgent()
        self.judge = LLMJudge()
        self.feedback = UserFeedbackSystem()
        self.history: List[str] = []

    def full_quality_check(
        self, story_lines: List[PerformanceLine],
        analysis: StoryAnalysis, user_request: str,
        collect_feedback: bool = True
    ) -> Tuple[SafetyReport, QualityReport, Optional[UserFeedback]]:
        story_text = "\n".join([l.content for l in story_lines])
        safety = self.watchdog.evaluate_content_safety(story_text)
        quality = self.judge.evaluate_story_quality(story_lines, analysis, user_request)
        feedback = self.feedback.collect_story_feedback(story_lines) if (collect_feedback and safety.approved) else None
        return safety, quality, feedback

    def get_director_guidance(
        self, quality: Optional[QualityReport] = None,
        feedback: Optional[UserFeedback] = None
    ) -> str:
        parts = []
        if quality:
            parts.append(f"QUALITY: {quality.director_guidance}")
        if feedback:
            parts.append(f"USER: {feedback.director_guidance}")
        if self.history:
            parts.append(f"RECENT: {' '.join(self.history[-3:])}")
        combined = " | ".join(parts) or "Continue safe storytelling."
        self.history.append(combined)
        self.history = self.history[-10:]
        return combined
