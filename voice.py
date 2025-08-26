"""
Advanced Voice Rendering System for AI Storytelling Theater

Provides soothing voice synthesis using ElevenLabs API, optimized for children's
bedtime stories with multiple character voices. Supports:
- Single-line synthesis
- Synchronized multi-line audio via pydub (if available)
- Text-mode simulation when ELEVENLABS_API_KEY is not set
"""

import os
import logging
import time
from pathlib import Path
from typing import Dict, Any, Optional, List

from elevenlabs import ElevenLabs, VoiceSettings

logger = logging.getLogger(__name__)

try:
    from pydub import AudioSegment
    _PYDUB_AVAILABLE = True
except Exception:
    _PYDUB_AVAILABLE = False


class SoothingVoiceRenderer:
    """Advanced voice renderer using ElevenLabs for high-quality soothing speech."""

    # Soothing voice profiles 
    SOOTHING_VOICES = {
        "narrator": {
            "voice_id": "56AoDkrOh6qfVPDXZ7Pt", 
            "name": "Calm Storyteller",
            "description": "Warm, gentle narrator perfect for bedtime stories",
            "settings": VoiceSettings(
                stability=0.8,
                similarity_boost=0.7,
                style=0.3,
                use_speaker_boost=True,
            ),
        },
        "child": {
            "voice_id": "H8BjWxFjrzNszTO74noq", 
            "name": "Cheerful Child",
            "description": "Bright, innocent voice for young characters",
            "settings": VoiceSettings(
                stability=0.7,
                similarity_boost=0.8,
                style=0.4,
                use_speaker_boost=True,
            ),
        },
        "grandmother": {
            "voice_id": "7NsaqHdLuKNFvEfjpUno",  
            "name": "Wise Grandmother",
            "description": "Gentle, caring voice full of wisdom and warmth",
            "settings": VoiceSettings(
                stability=0.9,
                similarity_boost=0.6,
                style=0.2,
                use_speaker_boost=True,
            ),
        },
        "hero": {
            "voice_id": "V33LkP9pVLdcjeB2y5Na", 
            "name": "Brave Hero",
            "description": "Strong yet soothing voice for brave characters",
            "settings": VoiceSettings(
                stability=0.8,
                similarity_boost=0.8,
                style=0.3,
                use_speaker_boost=True,
            ),
        },
        "mystical": {
            "voice_id": "ha06sua2KFh5KIb2atMC", 
            "name": "Mystical Being",
            "description": "Ethereal, magical voice for fairies and mystical characters",
            "settings": VoiceSettings(
                stability=0.7,
                similarity_boost=0.8,
                style=0.5,
                use_speaker_boost=True,
            ),
        },
    }

    def __init__(self, output_dir: Optional[Path] = None, default_gap_ms: int = 1500):
        """Initialize the soothing voice renderer."""
        self.output_dir = output_dir or Path.cwd() / "audio_output"
        self.output_dir.mkdir(exist_ok=True)
        self.default_gap_ms = max(0, int(default_gap_ms))

        # Initialize ElevenLabs client
        api_key = os.getenv("ELEVENLABS_API_KEY")
        if api_key:
            self.client = ElevenLabs(api_key=api_key)
            self.elevenlabs_available = True
            logger.info("ElevenLabs voice synthesis ready")
        else:
            self.client = None
            self.elevenlabs_available = False
            logger.warning("ElevenLabs not available, will use text simulation")

    # -------------------------
    # Public API
    # -------------------------
    def create_synchronized_story_audio(
        self,
        script_lines: List[Dict[str, str]],
        story_title: str = "story",
        gap_ms: Optional[int] = None,
    ) -> Optional[str]:
        """
        Create a single synchronized audio file with all story lines (with proper gaps).
        - Uses pydub for safe MP3 concatenation and silence insertion.
        - Falls back to returning a simulation file when TTS is unavailable.
        - If pydub is missing, creates per-line MP3s and a simple M3U playlist.

        script_lines: list of {"text": str, "character_type": str, "emotion": str}
        story_title: base title for output
        gap_ms: override default inter-line gap in milliseconds
        """
        if not script_lines:
            logger.warning("No script lines provided for synchronization.")
            return None

        gap = self.default_gap_ms if gap_ms is None else max(0, int(gap_ms))

        if not self.elevenlabs_available:
            return self._create_synchronized_simulation(script_lines, story_title, gap)

        try:
            logger.info(f"Generating audio for {len(script_lines)} lines...")
            # Generate each line to a temporary MP3 file
            segment_paths: List[Path] = []
            for i, line_data in enumerate(script_lines, 1):
                text = (line_data.get("text") or "").strip()
                if not text:
                    logger.info(f"Skipping empty line {i}")
                    continue

                character_type = (line_data.get("character_type") or "narrator").strip()
                emotion = (line_data.get("emotion") or "gentle").strip()
                voice_profile = self._select_voice_profile(character_type, emotion)

                # synth to bytes
                audio_bytes = self.client.text_to_speech.convert(
                    text=text,
                    voice_id=voice_profile["voice_id"],
                    voice_settings=voice_profile["settings"],
                    model_id="eleven_multilingual_v2",
                )

                line_path = self._temp_segment_path(story_title, i)
                with open(line_path, "wb") as f:
                    for chunk in audio_bytes:
                        f.write(chunk)
                segment_paths.append(line_path)

                logger.info(f"Line {i}/{len(script_lines)} -> {line_path.name}")
                time.sleep(0.35)  # gentle rate

            if not segment_paths:
                logger.warning("No segments generated.")
                return None

            # If pydub is available, join with proper silence
            if _PYDUB_AVAILABLE:
                combined = AudioSegment.silent(duration=0)
                silence = AudioSegment.silent(duration=gap)
                for idx, p in enumerate(segment_paths):
                    seg = AudioSegment.from_file(p, format="mp3")
                    combined += seg
                    if idx < len(segment_paths) - 1:
                        combined += silence

                out_path = self.output_dir / f"synchronized_{story_title}_{int(time.time())}.mp3"
                combined.export(out_path, format="mp3")
                logger.info(f"Created synchronized story audio: {out_path}")
                return str(out_path)

            playlist = self.output_dir / f"synchronized_{story_title}_{int(time.time())}.m3u"
            with open(playlist, "w", encoding="utf-8") as f:
                f.write("#EXTM3U\n")
                for p in segment_paths:
                    f.write(str(p.resolve()) + "\n")
            logger.warning(
                "pydub not available: created M3U playlist instead of a single MP3."
            )
            return str(playlist)

        except Exception as e:
            logger.error(f"Failed to create synchronized audio: {e}")
            return None

    def synthesize_speech(
        self,
        text: str,
        character_type: str = "narrator",
        emotion: str = "gentle",
        story_category: str = "adventure",
    ) -> Optional[str]:
        """
        Synthesize soothing speech for a single line.
        Returns the path to the generated audio file (or simulation file).
        """
        try:
            text = (text or "").strip()
            if not text:
                logger.warning("Empty text passed to synthesize_speech.")
                return None

            voice_profile = self._select_voice_profile(character_type, emotion)

            if self.elevenlabs_available:
                return self._synthesize_with_elevenlabs(text, voice_profile)
            else:
                return self._simulate_voice(text, voice_profile)

        except Exception as e:
            logger.error(f"Speech synthesis failed: {e}")
            return None

    def get_available_voices(self) -> Dict[str, Dict[str, Any]]:
        """Get information about available soothing voices."""
        return {
            key: {
                "name": profile["name"],
                "description": profile["description"],
                "optimized_for": "children's bedtime stories",
            }
            for key, profile in self.SOOTHING_VOICES.items()
        }

    def cleanup_audio_files(self) -> None:
        """Clean up generated audio and simulation files."""
        try:
            if self.output_dir.exists():
                for p in self.output_dir.glob("elevenlabs_*.mp3"):
                    p.unlink()
                for p in self.output_dir.glob("elevenlabs_*.txt"):
                    p.unlink()
                for p in self.output_dir.glob("synchronized_*.*"):
                    p.unlink()
            logger.info("Audio files cleaned up")
        except Exception as e:
            logger.warning(f"Failed to cleanup audio files: {e}")

    # -------------------------
    # Internals
    # -------------------------
    def _select_voice_profile(self, character_type: str, emotion: str) -> Dict[str, Any]:
        """Select the most appropriate voice profile for the character and emotion."""
        voice_mapping = {
            # Narrator voices
            "narrator": "narrator",
            "storyteller": "narrator",
            
            # Child voices
            "child": "child",
            "kid": "child",
            "boy": "child",
            "girl": "child",
            "young": "child",
            "little": "child",
            "baby": "child",
            
            # Grandmother/Wise voices
            "grandmother": "grandmother",
            "grandma": "grandmother",
            "granny": "grandmother",
            "wise": "grandmother",
            "elder": "grandmother",
            "old": "grandmother",
            "sage": "grandmother",
            "teacher": "grandmother",
            "mentor": "grandmother",
            
            # Hero voices
            "hero": "hero",
            "warrior": "hero",
            "knight": "hero",
            "prince": "hero",
            "brave": "hero",
            "strong": "hero",
            "champion": "hero",
            "defender": "hero",
            
            # Mystical/Magical voices - for ANY animals, beings, magical creatures
            "fairy": "mystical",
            "mystical": "mystical",
            "magic": "mystical",
            "magical": "mystical",
            "witch": "mystical",
            "wizard": "mystical",
            "sorcerer": "mystical",
            "enchanted": "mystical",
            "spirit": "mystical",
            "ghost": "mystical",
            "elf": "mystical",
            "dwarf": "mystical",
            "dragon": "mystical",
            "unicorn": "mystical",
            "phoenix": "mystical",
            "animal": "mystical",
            "fox": "mystical",
            "wolf": "mystical",
            "bear": "mystical",
            "rabbit": "mystical",
            "cat": "mystical",
            "dog": "mystical",
            "bird": "mystical",
            "owl": "mystical",
            "deer": "mystical",
            "lion": "mystical",
            "tiger": "mystical",
            "elephant": "mystical",
            "mouse": "mystical",
            "frog": "mystical",
            "turtle": "mystical",
            "fish": "mystical",
            "butterfly": "mystical",
            "bee": "mystical",
            "spider": "mystical",
            "creature": "mystical",
            "being": "mystical",
            "entity": "mystical",
            "monster": "mystical",
            "goblin": "mystical",
            "troll": "mystical",
            "ogre": "mystical",
            "giant": "mystical",
            "tree": "mystical",
            "forest": "mystical",
            "ocean": "mystical",
            "wind": "mystical",
            "star": "mystical",
            "moon": "mystical",
            "sun": "mystical",
        }

        key = voice_mapping.get((character_type or "").strip().lower(), "narrator")
        base_profile = self.SOOTHING_VOICES[key]
        profile = dict(base_profile)  # shallow copy

        # emotion-based adjustments
        base_settings: VoiceSettings = base_profile["settings"]
        if emotion in ["excited", "happy", "joyful"]:
            new_style = min(0.6, base_settings.style + 0.2)
            profile["settings"] = VoiceSettings(
                stability=base_settings.stability,
                similarity_boost=base_settings.similarity_boost,
                style=new_style,
                use_speaker_boost=base_settings.use_speaker_boost,
            )
        elif emotion in ["gentle", "calm", "peaceful"]:
            new_stability = min(1.0, base_settings.stability + 0.1)
            profile["settings"] = VoiceSettings(
                stability=new_stability,
                similarity_boost=base_settings.similarity_boost,
                style=base_settings.style,
                use_speaker_boost=base_settings.use_speaker_boost,
            )
        elif emotion in ["wise", "mysterious"]:
            new_style = max(0.1, base_settings.style - 0.1)
            profile["settings"] = VoiceSettings(
                stability=base_settings.stability,
                similarity_boost=base_settings.similarity_boost,
                style=new_style,
                use_speaker_boost=base_settings.use_speaker_boost,
            )
        # else: keep base settings

        logger.info(f"Selected voice: {profile['name']} for {character_type} ({emotion})")
        return profile

    def _synthesize_with_elevenlabs(self, text: str, voice_profile: Dict[str, Any]) -> Optional[str]:
        """Synthesize speech using ElevenLabs API into a single MP3 file."""
        try:
            audio_bytes = self.client.text_to_speech.convert(
                text=text,
                voice_id=voice_profile["voice_id"],
                voice_settings=voice_profile["settings"],
                model_id="eleven_multilingual_v2",
            )

            out_path = self.output_dir / self._mp3_filename(text, voice_profile["name"])
            with open(out_path, "wb") as f:
                for chunk in audio_bytes:
                    f.write(chunk)

            logger.info(f"Generated ElevenLabs audio: {out_path}")
            return str(out_path)

        except Exception as e:
            logger.error(f"ElevenLabs synthesis failed: {e}")
            return None

    def _simulate_voice(self, text: str, voice_profile: Dict[str, Any]) -> Optional[str]:
        """Simulate voice synthesis for demo purposes (text file artifact)."""
        try:
            out_path = self.output_dir / self._txt_filename(text, voice_profile["name"])
            with open(out_path, "w", encoding="utf-8") as f:
                f.write("ELEVENLABS VOICE SIMULATION\n")
                f.write(f"Voice: {voice_profile['name']}\n")
                f.write(f"Description: {voice_profile['description']}\n")
                f.write(f"Text: {text}\n")
                settings: VoiceSettings = voice_profile["settings"]
                f.write(f"Settings: Stability={settings.stability}, Style={settings.style}\n")
            logger.info(f"Simulated voice: {voice_profile['name']}")
            return str(out_path)
        except Exception as e:
            logger.error(f"Voice simulation failed: {e}")
            return None

    def _temp_segment_path(self, title: str, index: int) -> Path:
        ts = int(time.time() * 1000)
        safe = "".join(c for c in title if c.isalnum() or c in ("_", "-")).strip("_-")
        return self.output_dir / f"elevenlabs_segment_{safe}_{index:02d}_{ts}.mp3"

    def _mp3_filename(self, text: str, voice_name: str) -> str:
        import hashlib
        text_hash = hashlib.md5(text.encode("utf-8")).hexdigest()[:8]
        safe_voice = voice_name.lower().replace(" ", "_")
        return f"elevenlabs_{safe_voice}_{text_hash}.mp3"

    def _txt_filename(self, text: str, voice_name: str) -> str:
        import hashlib
        text_hash = hashlib.md5(text.encode("utf-8")).hexdigest()[:8]
        safe_voice = voice_name.lower().replace(" ", "_")
        return f"elevenlabs_{safe_voice}_{text_hash}.txt"

    def _create_synchronized_simulation(
        self,
        script_lines: List[Dict[str, str]],
        story_title: str,
        gap_ms: int,
    ) -> Optional[str]:
        """Create a simulation file for synchronized audio when ElevenLabs unavailable."""
        try:
            out_path = self.output_dir / f"synchronized_{story_title}_{int(time.time())}.txt"
            with open(out_path, "w", encoding="utf-8") as f:
                f.write("SYNCHRONIZED STORY AUDIO SIMULATION\n")
                f.write("=" * 50 + "\n")
                f.write(f"Story Title: {story_title}\n")
                f.write(f"Total Lines: {len(script_lines)}\n")
                f.write(f"Gap Between Lines: {gap_ms/1000:.1f} seconds\n\n")
                for i, line_data in enumerate(script_lines, 1):
                    text = (line_data.get("text") or "").strip()
                    character_type = (line_data.get("character_type") or "narrator").strip()
                    emotion = (line_data.get("emotion") or "gentle").strip()
                    voice_profile = self._select_voice_profile(character_type, emotion)
                    f.write(f"[Line {i:02d}] {voice_profile['name']} ({emotion})\n")
                    f.write(f"Text: {text}\n")
                    if i < len(script_lines):
                        f.write(f"--- {gap_ms/1000:.1f} second gap ---\n")
                    f.write("\n")
            logger.info(f"Created synchronized simulation: {out_path}")
            return str(out_path)
        except Exception as e:
            logger.error(f"Failed to create synchronized simulation: {e}")
            return None
