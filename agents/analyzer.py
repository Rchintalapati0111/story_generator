"""
Utilities for analyzing a user's story request and extracting structured elements.
"""

from __future__ import annotations

import json
import re
from textwrap import dedent
from typing import Any, Dict, Iterable

from .base import StoryAgent, AgentRole, StoryCategory, StoryAnalysis

# Precompile regexes used for character extraction
_NAME_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"\ba\s+([a-z]+)\s+named\s+([A-Z][a-z]+)"),
    re.compile(r"\bnamed\s+([A-Z][a-z]+)"),
    re.compile(r"\b([A-Z][a-z]+)\b"),
)

_COMMON_NON_NAMES: set[str] = {
    "Story", "Tale", "Adventure", "Magic", "Princess", "Prince",
    "Dragon", "Forest", "Castle", "Kingdom",
}

_ALLOWED_VOICE_STYLES = {
    "cheerful", "warm", "wise", "mysterious", "brave", "gentle", "magical", "calm", "friendly"
}

_VOICE_STYLE_NORMALIZATION = {
    "playful": "cheerful",
    "energetic": "brave",
    "bold": "brave",
    "soothing": "gentle",
    "kind": "warm",
    "supportive": "friendly",
    "mystic": "mysterious",
    "mystical": "magical",
    "teacherly": "wise",
    "quiet": "calm",
    "soft": "gentle",
}

# Category normalization map 
_CATEGORY_NORMALIZATION = {
    "adventure": StoryCategory.ADVENTURE,
    "fairy_tale": StoryCategory.FAIRY_TALE,
    "fairy tale": StoryCategory.FAIRY_TALE,
    "friendship": StoryCategory.FRIENDSHIP,
    "educational": StoryCategory.EDUCATIONAL,
    "mystery": StoryCategory.MYSTERY,
    "magical": StoryCategory.MAGICAL,
}


class StoryAnalyzer(StoryAgent):
    """Analyzes user input and categorizes the story request."""

    def __init__(self) -> None:
        super().__init__(
            role=AgentRole.STORY_ANALYZER,
            personality="analytical, insightful, child-development expert",
            voice_style="clear, professional",
        )

    def analyze_story_request(self, user_input: str) -> StoryAnalysis:
        """Analyze the user's story request and return structured elements."""
        if not user_input or not user_input.strip():
            raise ValueError("Story request cannot be empty.")

        prompt = self._create_analysis_prompt(user_input)
        response = self.generate_response(prompt, temperature=0.3)
        return self._parse_analysis_response(response, user_input)

    def _create_analysis_prompt(self, user_input: str) -> str:
        allowed = ", ".join(sorted(_ALLOWED_VOICE_STYLES))
        return dedent(
            f"""
            Analyze the following story request for children ages 5–10 and identify elements that will create a compelling, complete narrative:

            "{user_input}"

            Return ONLY this JSON (no extra text):
            {{
              "category": "one of: adventure, fairy_tale, friendship, educational, mystery, magical",
              "main_characters": ["character1", "character2"],
              "setting": "brief setting description",
              "key_themes": ["theme1", "theme2", "theme3"],
              "age_appropriate": true/false,
              "voice_styles": {{
                "narrator": "one of: {allowed}",
                "character1": "one of: {allowed}",
                "character2": "one of: {allowed}"
              }},
              "confidence_score": 0.95,
              "story_potential": {{
                "conflict_type": "internal_growth|external_challenge|relationship|mystery",
                "character_arc": "learning|overcoming_fear|helping_others|discovery",
                "emotional_journey": "from doubt to confidence|from loneliness to friendship|from fear to courage",
                "resolution_type": "personal_growth|problem_solving|reconciliation|achievement"
              }},
              "reasoning": "brief explanation of categorization and story potential"
            }}

            ANALYSIS GUIDELINES:
            - Extract 1–3 main characters with clear potential for growth
            - Identify settings that allow for meaningful adventures or discoveries
            - Focus on themes that naturally lead to character development and resolution
            - Assess conflict potential that's age-appropriate but engaging
            - Consider how the story can build to a satisfying, meaningful conclusion
            - Voice styles should match character personalities and story tone
            - Ensure all elements work together to create a complete story arc

            STORY COMPLETENESS CRITERIA:
            - Characters must have clear goals or desires that drive the plot
            - Setting should provide opportunities for adventure or challenge
            - Themes should connect to universal childhood experiences
            - Conflicts should be resolvable through character growth or learning
            - Story should have potential for 25-30 meaningful scenes/moments
            - Ending should feel earned and emotionally satisfying
            """
        ).strip()

    def _parse_analysis_response(self, response: str, original_request: str) -> StoryAnalysis:
        try:
            # Extract the first JSON object from the response
            match = re.search(r"\{.*\}", response, re.DOTALL)
            if not match:
                raise ValueError("No JSON found.")

            data = json.loads(match.group())

            # Required keys
            required = {"category", "main_characters", "setting", "key_themes", "age_appropriate", "voice_styles"}
            missing = required - data.keys()
            if missing:
                raise ValueError(f"Missing fields: {sorted(missing)}")

            # Category (normalize)
            cat_raw = str(data.get("category", "")).strip().lower().replace("-", "_")
            category = _CATEGORY_NORMALIZATION.get(cat_raw, StoryCategory.ADVENTURE)

            # Characters (normalize & fallback)
            characters = data.get("main_characters") or []
            if not isinstance(characters, list) or not characters:
                characters = self._extract_characters_from_request(original_request)
            characters = [c for c in characters if isinstance(c, str) and c.strip()]
            characters = characters[:3] or ["Hero"]

            # Themes (fallback)
            themes = data.get("key_themes") or []
            if not isinstance(themes, list) or not themes:
                themes = ["friendship", "courage"]
            themes = [str(t) for t in themes][:4]

            # Voice styles: normalize keys and values
            voice_styles = data.get("voice_styles") or {}
            if not isinstance(voice_styles, dict):
                voice_styles = {}

            voice_styles = self._normalize_voice_styles(voice_styles, num_chars=len(characters))

            return StoryAnalysis(
                category=category,
                main_characters=characters,
                setting=str(data.get("setting", "a magical place")),
                key_themes=themes,
                age_appropriate=bool(data.get("age_appropriate", True)),
                suggested_voice_styles=voice_styles,
                confidence_score=float(data.get("confidence_score", 0.8)),
            )

        except (json.JSONDecodeError, ValueError, KeyError) as exc:
            return self._create_intelligent_fallback(original_request, str(exc))

    def _normalize_voice_styles(self, vs: Dict[str, Any], num_chars: int) -> Dict[str, str]:
        """
        - Map 'character1'/'character2' → 'character_0'/'character_1'
        - Provide a generic 'character' fallback
        - Coerce styles into the allowed router tokens
        """
        def coerce_style(s: Any) -> str:
            raw = str(s or "").strip().lower()
            if raw in _ALLOWED_VOICE_STYLES:
                return raw
            mapped = _VOICE_STYLE_NORMALIZATION.get(raw)
            if mapped in _ALLOWED_VOICE_STYLES:
                return mapped
            # ultimate fallback
            return "cheerful"

        normalized: Dict[str, str] = {}

        # narrator
        narrator = vs.get("narrator", "warm")
        normalized["narrator"] = coerce_style(narrator)

        # map characterN to character_i
        for i in range(max(0, num_chars)):
            cand = vs.get(f"character{i+1}") or vs.get(f"character_{i}") or vs.get("character")
            normalized[f"character_{i}"] = coerce_style(cand or "cheerful")

        normalized["character"] = normalized.get("character_0", "cheerful")
        return normalized

    def _extract_characters_from_request(self, request: str) -> list[str]:
        def flatten_matches(matches: Iterable[Any]) -> Iterable[str]:
            for m in matches:
                if isinstance(m, tuple):
                    yield m[-1]  # last capture group
                else:
                    yield m

        found: set[str] = set()
        for pattern in _NAME_PATTERNS:
            found.update(s for s in flatten_matches(pattern.findall(request)) if s)

        # Filter obvious non-names and keep titlecased tokens
        candidates = [c for c in found if c not in _COMMON_NON_NAMES and c.istitle()]
        return candidates[:3] or ["Hero"]

    def _create_intelligent_fallback(self, request: str, _error: str) -> StoryAnalysis:
        text = request.lower()

        def contains(words: Iterable[str]) -> bool:
            return any(w in text for w in words)

        if contains(["adventure", "quest", "journey", "explore"]):
            category = StoryCategory.ADVENTURE
        elif contains(["fairy", "princess", "prince", "magic", "enchanted"]):
            category = StoryCategory.FAIRY_TALE
        elif contains(["friend", "friendship", "buddy", "pal"]):
            category = StoryCategory.FRIENDSHIP
        elif contains(["learn", "teach", "school", "lesson"]):
            category = StoryCategory.EDUCATIONAL
        elif contains(["mystery", "secret", "clue", "detective"]):
            category = StoryCategory.MYSTERY
        else:
            category = StoryCategory.MAGICAL

        return StoryAnalysis(
            category=category,
            main_characters=self._extract_characters_from_request(request),
            setting="a welcoming place ready for discovery",
            key_themes=["friendship", "courage", "kindness"],
            age_appropriate=True,
            suggested_voice_styles={"narrator": "warm", "character": "cheerful"},
            confidence_score=0.6,
        )

    def _build_system_prompt(self, context: Dict[str, Any]) -> str:
        return dedent(
            f"""
            You are an expert story analyst for ages 5–10.
            Role: {self.role.value}
            Personality: {self.personality}

            Focus on:
            - Accurate categorization
            - Age-appropriate themes and content
            - Clear extraction of characters and setting
            - Structured, actionable analysis
            """
        ).strip()
