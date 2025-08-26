"""Base types and base class for the storytelling system."""

from __future__ import annotations

import os
import sys
from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum
from typing import Any, Mapping

# allow `from utils.openai_client import OpenAIClient`
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from utils.openai_client import OpenAIClient  


class AgentRole(Enum):
    STORY_ANALYZER = "story_analyzer"
    NARRATOR = "narrator"
    CHARACTER = "character"
    DIRECTOR = "director"


class StoryCategory(Enum):
    ADVENTURE = "adventure"
    FAIRY_TALE = "fairy_tale"
    FRIENDSHIP = "friendship"
    EDUCATIONAL = "educational"
    MYSTERY = "mystery"
    MAGICAL = "magical"


@dataclass(slots=True)
class PerformanceLine:
    agent_role: AgentRole
    character_name: str | None
    content: str
    voice_style: str
    emotion: str
    timing_pause: float = 0.5


@dataclass(slots=True)
class StoryAnalysis:
    category: StoryCategory
    main_characters: list[str]
    setting: str
    key_themes: list[str]
    age_appropriate: bool
    suggested_voice_styles: dict[str, str]
    confidence_score: float = 0.0


class StoryAgent(ABC):
    """
    Base class for all agents. Keeps model fixed via OpenAIClient and
    standardizes system/user message construction.
    """

    def __init__(self, *, role: AgentRole, personality: str, voice_style: str) -> None:
        self.role = role
        self.personality = personality
        self.voice_style = voice_style
        self.current_emotion = "neutral"
        self.openai_client = OpenAIClient()

    def generate_response(
        self,
        prompt: str,
        context: Mapping[str, Any] | None = None,
        *,
        temperature: float = 0.7,
    ) -> str:
        """
        Builds a role-aware system prompt and calls the fixed OpenAI model.
        - Uses ChatCompletion system role (not string-concatenation).
        - Light guards for prompt and temperature.
        - Larger token budget for the Director.
        """
        if not isinstance(prompt, str) or not prompt.strip():
            raise ValueError("Prompt must be a non-empty string.")

        system = self._build_system_prompt(context or {})
        max_tokens = 4000 if self.role is AgentRole.DIRECTOR else 2500

        t = max(0.0, min(1.0, float(temperature)))

        return self.openai_client.call_model(
            prompt=prompt.strip(),
            temperature=t,
            max_tokens=max_tokens,
            system=system, 
        )

    @abstractmethod
    def _build_system_prompt(self, context: Mapping[str, Any]) -> str:
        ...
