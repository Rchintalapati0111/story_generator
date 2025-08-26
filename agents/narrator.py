"""
Narrator Agent - The main storytelling voice that sets scenes and provides transitions.

Design goals
- Age-appropriate (5–10), cozy bedtime tone by default
- Category-aware narration profiles (personality, voice, specialty)
- Tight prompts that return only the requested text
- Small utilities:
    - soften_language: nudges toward gentler vocabulary
    - craft_moral: produces an explicit "Moral:" line
    - narrate_cozy_scene: quick helper for warm, sensory openings
"""

from __future__ import annotations

from typing import Dict, Any, List

from .base import StoryAgent, AgentRole, StoryCategory


class NarratorAgent(StoryAgent):
    """The main storytelling voice that adapts to different story categories."""

    # Category-specific personality and voice mappings
    CATEGORY_PROFILES: Dict[StoryCategory, Dict[str, str]] = {
        StoryCategory.ADVENTURE: {
            "personality": "exciting, dynamic, brave, encouraging",
            "voice_style": "energetic, bold",
            "specialty": "action sequences and heroic moments",
        },
        StoryCategory.FAIRY_TALE: {
            "personality": "gentle, mystical, wise, enchanting",
            "voice_style": "soothing, magical",
            "specialty": "magical elements and timeless wisdom",
        },
        StoryCategory.FRIENDSHIP: {
            "personality": "warm, caring, encouraging, supportive",
            "voice_style": "comforting, kind",
            "specialty": "emotional connections and relationships",
        },
        StoryCategory.EDUCATIONAL: {
            "personality": "clear, patient, encouraging, knowledgeable",
            "voice_style": "clear, instructive",
            "specialty": "learning moments and discovery",
        },
        StoryCategory.MYSTERY: {
            "personality": "suspenseful, clever, intriguing, thoughtful",
            "voice_style": "mysterious, engaging",
            "specialty": "building gentle curiosity and revealing clues",
        },
        StoryCategory.MAGICAL: {
            "personality": "wonder-filled, enchanting, awe-inspiring",
            "voice_style": "mystical, captivating",
            "specialty": "magical transformations and wonder",
        },
    }

    def __init__(self, story_category: StoryCategory):
        profile = self.CATEGORY_PROFILES.get(
            story_category, self.CATEGORY_PROFILES[StoryCategory.ADVENTURE]
        )
        super().__init__(
            role=AgentRole.NARRATOR,
            personality=profile["personality"],
            voice_style=profile["voice_style"],
        )
        self.story_category = story_category
        self.specialty = profile["specialty"]

    # ---------- High-level narration helpers ----------

    def create_scene_transition(
        self, from_scene: str, to_scene: str, emotion: str = "anticipatory"
    ) -> str:
        """Create a smooth, reassuring transition between story scenes."""
        transition_prompt = f"""
        Create a smooth, engaging transition for a {self.story_category.value} story.

        Transitioning from: "{from_scene}"
        Transitioning to: "{to_scene}"
        Desired emotion: {emotion}

        Create a brief (1–2 sentences) transition that:
        1. Maintains story flow
        2. Builds appropriate emotion
        3. Is age-appropriate for 5–10 year olds
        4. Matches the {self.story_category.value} style
        5. Avoids scary words; keep language gentle and reassuring
        6. Leads toward calmer energy, suitable for bedtime

        Return only the transition text.
        """.strip()

        raw = self.generate_response(
            transition_prompt, context={"category": self.story_category}, temperature=0.6
        )
        return self.soften_language(raw)

    def create_story_opening(self, setting: str, main_character: str) -> str:
        """Create a cozy, captivating story opening."""
        opening_prompt = f"""
        Create a captivating opening for a {self.story_category.value} bedtime story.

        Setting: {setting}
        Main character: {main_character}

        Create an opening (2–3 sentences) that:
        1. Sets the scene with warm, sensory details
        2. Introduces the main character naturally
        3. Hooks the young audience gently (no fear or danger)
        4. Matches the {self.story_category.value} style
        5. Is perfect for ages 5–10
        6. Keeps the energy calm and welcoming

        Specialty focus: {self.specialty}

        Return only the opening narration.
        """.strip()

        raw = self.generate_response(
            opening_prompt,
            context={"category": self.story_category, "character": main_character},
            temperature=0.7,
        )
        return self.soften_language(raw)

    def create_story_conclusion(self, key_themes: List[str], resolution: str) -> str:
        """Create a satisfying, bedtime-soft conclusion."""
        themes_text = ", ".join(key_themes[:4]) if key_themes else "kindness"

        conclusion_prompt = f"""
        Create a heartwarming conclusion for a {self.story_category.value} bedtime story.

        Key themes to reinforce: {themes_text}
        Story resolution: {resolution}

        Create a conclusion (2–3 sentences) that:
        1. Provides satisfying closure
        2. Reinforces the positive themes naturally
        3. Leaves children feeling happy and safe
        4. Is memorable and age-appropriate
        5. Matches the {self.story_category.value} style
        6. Gently winds down energy for bedtime (soft, cozy final line)

        Specialty focus: {self.specialty}

        Return only the concluding narration.
        """.strip()

        raw = self.generate_response(
            conclusion_prompt,
            context={"themes": key_themes, "category": self.story_category},
            temperature=0.55,
        )
        return self.soften_language(raw)

    def enhance_narrative_line(self, content: str, target_emotion: str) -> str:
        """Enhance a narrative line to better convey the target emotion without raising intensity too high for bedtime."""
        enhancement_prompt = f"""
        Enhance this narrative line for a {self.story_category.value} bedtime story:

        Original: "{content}"
        Target emotion: {target_emotion}

        Improve it to:
        1. Better convey the {target_emotion} emotion with gentle, kid-friendly imagery
        2. Be more engaging for ages 5–10
        3. Match the {self.story_category.value} style
        4. Maintain the same meaning and similar length
        5. Use vivid but soothing language (avoid fear or harshness)
        6. Keep the energy appropriate for bedtime

        Specialty: {self.specialty}

        Return only the enhanced narrative line.
        """.strip()

        raw = self.generate_response(
            enhancement_prompt,
            context={"emotion": target_emotion, "category": self.story_category},
            temperature=0.5,
        )
        return self.soften_language(raw)

    # ---------- Bedtime-specific utilities ----------

    def craft_moral(self, key_themes: List[str]) -> str:
        """
        Produce a single-sentence moral line that starts with 'Moral:'.
        """
        themes = ", ".join(key_themes[:3]) if key_themes else "kindness"
        prompt = f"""
        Write exactly one kid-friendly moral for ages 5–10 (single sentence).
        It should gently echo these themes: {themes}.
        Start the line with exactly: "Moral:"
        Keep the tone warm and reassuring. Avoid commands; prefer gentle guidance.

        Return only that one sentence.
        """.strip()

        line = self.generate_response(prompt, context={"themes": key_themes}, temperature=0.35)
        return self.soften_language(line).strip()

    def narrate_cozy_scene(self, setting: str, beats: List[str], words_target: int = 60) -> str:
        """
        Quick helper to produce a short, cozy paragraph for a scene.
        Useful for OPENING.
        """
        beats_text = "; ".join(beats[:5]) if beats else "soft light, friendly faces, calm air"
        prompt = f"""
        Write a short, cozy paragraph ({words_target-15}–{words_target+15} words) for a bedtime story scene.

        Setting: {setting}
        Cozy beats: {beats_text}

        Constraints:
        - Ages 5–10, gentle vocabulary
        - Sensory details (soft light, quiet sounds, comfy textures)
        - No fear/danger; keep energy low and reassuring
        - End with a calm, sleepy cadence

        Return only the paragraph.
        """.strip()

        raw = self.generate_response(prompt, context={"setting": setting}, temperature=0.6)
        return self.soften_language(raw)

    # ---------- Softening filter (post-process nudge) ----------

    @staticmethod
    def soften_language(text: str) -> str:
        """
        Post-process text with a tiny, conservative vocabulary softener.
        """
        replacements = {
            # intensity → softer synonyms
            "scary": "surprising",
            "frightening": "mysterious",
            "terrifying": "mysterious",
            "monster": "shadowy shape",
            "ghost": "gentle whisper",
            "fight": "disagree",
            "battle": "big challenge",
            "angry": "upset",
            "hate": "dislike",
            "stupid": "silly",
            "dumb": "confused",
            "kill": "stop",
            "death": "ending",
            "blood": "mess",
            "weapon": "tool",
            "war": "argument",
            "hurt": "sad",
            "pain": "discomfort",
        }
        softened = text
        for harsh, soft in replacements.items():
            softened = _safe_word_replace(softened, harsh, soft)
        return softened

    # ---------- System prompt ----------

    def _build_system_prompt(self, context: Dict[str, Any]) -> str:
        """Build the system prompt for the narrator agent."""
        return f"""You are a master storyteller and narrator specializing in {self.story_category.value} stories for children ages 5–10.

Your role: {self.role.value}
Your personality: {self.personality}
Your voice style: {self.voice_style}
Your specialty: {self.specialty}

STORYTELLING MASTERY PRINCIPLES:
- Create immersive worlds with rich sensory details (sights, sounds, textures, scents)
- Build emotional connections through character development and growth
- Craft compelling story arcs with clear beginning, middle, and satisfying end
- Use warm, inclusive language that sparks imagination
- Include moments of wonder, discovery, and gentle excitement
- Guide stories toward meaningful conclusions that feel earned and complete

NARRATIVE CRAFT STANDARDS:
- Age-appropriate vocabulary that still challenges and inspires
- Pacing that builds engagement while maintaining bedtime-friendly tone
- Character motivations that children can understand and relate to
- Conflicts that teach positive values through resolution
- Endings that provide closure, growth, and emotional satisfaction
- Positive values woven naturally: kindness, friendship, courage, curiosity, empathy

EMOTIONAL GUIDANCE:
- Create moments of gentle suspense that resolve positively
- Show characters learning, growing, and overcoming challenges
- Build to satisfying climaxes that feel both exciting and safe
- Always end with hope, warmth, and a sense of completion
- Make children feel inspired and emotionally fulfilled

Always return only the requested text (no extra explanations)."""


# ---------- internal helpers ----------

def _safe_word_replace(text: str, word: str, replacement: str) -> str:
    """
    Replace whole-word matches of `word` with `replacement`, preserving case."""
    import re

    def repl(m: "re.Match[str]") -> str:
        g = m.group(0)
        if g[:1].isupper():
            return replacement.capitalize()
        return replacement

    pattern = re.compile(rf"\b{re.escape(word)}\b", re.IGNORECASE)
    return pattern.sub(repl, text)
