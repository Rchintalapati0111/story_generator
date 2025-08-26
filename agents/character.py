"""Character agent that brings a single persona to life."""

from __future__ import annotations

import re
from typing import Any

from .base import AgentRole, StoryAgent


_ALLOWED_EMOTIONS = {
    "happy", "excited", "gentle", "wise", "brave", "curious",
    "surprised", "wonder", "determined", "caring", "proud", "amazed", "joyful"
}

# Minimal bedtime softener 
_SOFTEN_MAP = {
    "scary": "surprising",
    "frightening": "mysterious",
    "terrifying": "mysterious",
    "fight": "disagree",
    "battle": "big challenge",
    "angry": "upset",
    "hate": "dislike",
    "stupid": "silly",
    "dumb": "confused",
    "hurt": "sad",
    "weapon": "tool",
    "war": "argument",
    "kill": "stop",
    "death": "ending",
    "blood": "mess",
    "pain": "discomfort",
}


def _soften(text: str) -> str:
    s = text
    for bad, good in _SOFTEN_MAP.items():
        s = re.sub(rf"\b{re.escape(bad)}\b", good, s, flags=re.IGNORECASE)
    return s


def _coerce_emotion(e: str) -> str:
    e = (e or "").lower().strip()
    return e if e in _ALLOWED_EMOTIONS else "gentle"


class CharacterAgent(StoryAgent):
    # voice_style tokens
    ARCHETYPES = {
        "hero": {
            "traits": "brave, determined, kind-hearted, curious",
            "voice_style": "brave",
            "emotional_range": ["proud", "excited", "determined", "caring"],
        },
        "friend": {
            "traits": "loyal, supportive, encouraging, playful",
            "voice_style": "cheerful",
            "emotional_range": ["happy", "joyful", "caring", "curious"],
        },
        "wise_guide": {
            "traits": "wise, patient, understanding, helpful",
            "voice_style": "wise",
            "emotional_range": ["wise", "gentle", "caring", "proud"],
        },
        "adventurer": {
            "traits": "bold, curious, enthusiastic, fearless",
            "voice_style": "brave",
            "emotional_range": ["excited", "curious", "proud", "amazed"],
        },
        "magical_being": {
            "traits": "mysterious, powerful, benevolent, ancient",
            "voice_style": "magical",
            "emotional_range": ["mysterious", "wise", "gentle", "amazed"],
        },
    }

    def __init__(
        self,
        character_name: str,
        character_traits: str | None = None,
        voice_style: str | None = None,
        archetype: str | None = None,
    ) -> None:
        detected = archetype if archetype in self.ARCHETYPES else self._detect_archetype(
            character_name, character_traits
        )
        a = self.ARCHETYPES[detected]
        traits = character_traits or a["traits"]
        voice = (voice_style or a["voice_style"]).strip()

        canonical_voice = {
            "cheerful", "warm", "wise", "mysterious", "brave", "gentle", "magical", "calm", "friendly"
        }
        if voice not in canonical_voice:
            voice = a["voice_style"]

        self.emotional_range = a["emotional_range"]
        super().__init__(
            role=AgentRole.CHARACTER,
            personality=f"Embodying {character_name}: {traits}",
            voice_style=voice,
        )
        self.character_name = character_name
        self.character_traits = traits
        self.archetype = detected
        self.emotional_state = "gentle"

    def create_dialogue(
        self, situation: str, target_emotion: str, response_to: str | None = None
    ) -> str:
        target_emotion = _coerce_emotion(target_emotion)
        prompt = f"""
        Create dialogue for {self.character_name} in this situation:

        Character: {self.character_name}
        Traits: {self.character_traits}
        Archetype: {self.archetype}
        Current situation: {situation}
        Target emotion: {target_emotion}
        {f"Responding to: {response_to}" if response_to else ""}

        Create 1–2 sentences that:
        1) stay true to the character,
        2) convey {target_emotion} authentically,
        3) are age-appropriate (5–10),
        4) advance the story,
        5) match the {self.archetype} archetype,
        6) keep a bedtime-friendly, gentle tone (no fear or harshness).

        Character voice style: {self.voice_style}
        Allowed emotions: {", ".join(sorted(_ALLOWED_EMOTIONS))}

        Return only the dialogue.
        """.strip()
        self.emotional_state = target_emotion
        raw = self.generate_response(
            prompt, context={"situation": situation, "emotion": target_emotion}, temperature=0.7
        )
        return _soften(raw)

    def create_character_reaction(self, event: str, emotional_intensity: str = "moderate") -> str:
        emotion = _coerce_emotion(self._choose_emotion(event, emotional_intensity))
        prompt = f"""
        Create {self.character_name}'s reaction to this event:

        Event: {event}
        Character: {self.character_name} ({self.character_traits})
        Archetype: {self.archetype}
        Emotional intensity: {emotional_intensity}
        Chosen emotion: {emotion}

        Write a reaction that:
        1) fits the character,
        2) shows appropriate emotion,
        3) suits ages 5–10,
        4) reflects values or growth,
        5) matches the given intensity,
        6) stays bedtime-friendly (gentle, reassuring language).

        Return only the reaction dialogue.
        """.strip()
        raw = self.generate_response(
            prompt, context={"event": event, "emotion": emotion}, temperature=0.6
        )
        return _soften(raw)

    def adapt_to_story_theme(self, theme: str) -> str:
        prompt = f"""
        Create dialogue for {self.character_name} that emphasizes the theme of {theme}:

        Character: {self.character_name}
        Traits: {self.character_traits}
        Archetype: {self.archetype}

        The line should:
        1) naturally incorporate {theme},
        2) stay true to the character,
        3) teach without preaching,
        4) be memorable and engaging,
        5) keep a cozy bedtime tone (no harsh words).

        Return only the dialogue.
        """.strip()
        raw = self.generate_response(
            prompt, context={"theme": theme, "character": self.character_name}, temperature=0.55
        )
        return _soften(raw)

    def _detect_archetype(self, name: str, traits: str | None) -> str:
        n, t = name.lower(), (traits or "").lower()
        if any(w in n for w in ("king", "queen", "prince", "princess")) or any(
            w in t for w in ("wise", "old", "ancient", "teacher")
        ):
            return "wise_guide"
        if any(w in t for w in ("magic", "fairy", "wizard", "enchant")):
            return "magical_being"
        if any(w in t for w in ("friend", "buddy", "companion")):
            return "friend"
        if any(w in t for w in ("adventure", "explore", "bold")):
            return "adventurer"
        return "hero"

    def _choose_emotion(self, event: str, intensity: str) -> str:
        e = event.lower()
        if any(w in e for w in ("success", "win", "achieve", "accomplish")):
            base = ["proud", "excited", "happy"]
        elif any(w in e for w in ("challenge", "problem", "difficulty")):
            base = ["determined", "brave", "curious"]
        elif any(w in e for w in ("friend", "help", "kind")):
            base = ["caring", "gentle", "happy"]
        elif any(w in e for w in ("discover", "find", "learn")):
            base = ["curious", "amazed", "excited"]
        else:
            base = [x for x in self.emotional_range if x in _ALLOWED_EMOTIONS] or ["gentle"]

        options = [x for x in base if x in _ALLOWED_EMOTIONS] or ["gentle"]
        if intensity == "high" and "excited" in options:
            return "excited"
        if intensity == "low" and "gentle" in options:
            return "gentle"
        return options[0]

    def _build_system_prompt(self, context: dict[str, Any]) -> str:
        return f"""You are {self.character_name}, a character in a children's story (ages 5–10).

Personality: {self.personality}
Voice style: {self.voice_style}
Archetype: {self.archetype}
Emotional range (aligned with bedtime tone): {', '.join(sorted(_ALLOWED_EMOTIONS))}
Current emotion: {self.emotional_state}

CHARACTER DIALOGUE PRINCIPLES:
- Every line should reveal character personality and advance the story
- Show growth, learning, or emotional development through your words
- Create meaningful connections with other characters
- Express emotions authentically while maintaining bedtime-appropriate tone
- Use dialogue to resolve conflicts and build toward story conclusions
- Model positive values like kindness, bravery, curiosity, and friendship

STORY CONTRIBUTION GUIDELINES:
- Help move the plot forward with purpose and intention
- Respond to challenges in ways that show character growth
- Use dialogue to teach gentle lessons without being preachy
- Build emotional stakes that make resolution meaningful
- Support story themes through your character's journey and words

Speak naturally, model positive values, and help create a compelling story arc with gentle, reassuring language."""
