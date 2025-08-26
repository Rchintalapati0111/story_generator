"""
Story Performance System - Orchestrates the complete multi-agent storytelling experience.
"""

from typing import Dict, Any, Optional, List
import time
import logging

from agents import StoryAnalyzer, PerformanceDirector, NarratorAgent, CharacterAgent
from agents.base import StoryAnalysis, PerformanceLine, AgentRole
from voice import SoothingVoiceRenderer
from quality_control import QualityControlSystem, SafetyReport, QualityReport, UserFeedback

logger = logging.getLogger(__name__)


class StoryPerformance:
    """Orchestrates the complete multi-agent story performance system."""

    def __init__(self, enable_voice: bool = True, enable_quality_control: bool = True):
        """
        Initialize the story performance system.

        Args:
            enable_voice: Whether to enable voice synthesis output
            enable_quality_control: Whether to enable quality control system
        """
        self.analyzer = StoryAnalyzer()
        self.director = PerformanceDirector()
        self.agents: Dict[str, Any] = {}
        self.voice_renderer = SoothingVoiceRenderer() if enable_voice else None
        self.quality_control = QualityControlSystem() if enable_quality_control else None
        self.performance_history: List[Dict[str, Any]] = []

    # --------------------
    # Core Workflow
    # --------------------
    def create_story_experience(self, user_request: str) -> Dict[str, Any]:
        """Create a complete story experience from user request to final performance."""
        try:
            logger.info(f"Creating story experience for: {user_request}")

            # Safety check on user request
            if self.quality_control:
                safety_report = self.quality_control.watchdog.evaluate_content_safety(user_request, "user request")
                if not safety_report.approved:
                    raise ValueError(
                        f"Request not appropriate for children: {', '.join(safety_report.issues)}"
                    )

            # Analyze request
            analysis = self.analyzer.analyze_story_request(user_request)
            logger.info(f"Story analysis complete: {analysis.category.value}")

            # Initial quality guidance
            quality_guidance = ""
            if self.quality_control:
                quality_guidance = self.quality_control.get_director_guidance()

            # Initialize agents
            self._initialize_story_agents(analysis)

            # Generate script
            script = self.director.create_performance_script(analysis, user_request, quality_guidance)
            logger.info(f"Generated script with {len(script)} performance lines")

            # Safety + quality control on generated script
            safety_report, quality_report = None, None
            if self.quality_control:
                script_text = "\n".join([line.content for line in script])
                safety_report = self.quality_control.watchdog.evaluate_content_safety(script_text, "generated story")

                if not safety_report.approved:
                    safety_guidance = f"SAFETY REQUIREMENTS: {'; '.join(safety_report.suggestions)}"
                    script = self.director.create_performance_script(
                        analysis, user_request, f"{quality_guidance}. {safety_guidance}"
                    )

                quality_report = self.quality_control.judge.evaluate_story_quality(script, analysis, user_request)
                logger.info(f"Story quality evaluated: {quality_report.overall_score.value}")

            # Package experience
            experience = {
                "request": user_request,
                "analysis": analysis,
                "script": script,
                "safety_report": safety_report,
                "quality_report": quality_report,
                "agents": {
                    name: agent.character_name if hasattr(agent, "character_name") else agent.role.value
                    for name, agent in self.agents.items()
                },
                "performance_ready": True,
                "voice_enabled": self.voice_renderer is not None,
            }

            self.performance_history.append(experience)
            return experience

        except Exception as e:
            logger.error(f"Error creating story experience: {e}")
            raise RuntimeError(f"Failed to create story experience: {e}") from e

    def perform_story_live(self, experience: Dict[str, Any], show_analysis: bool = True) -> str:
        """Perform the story live with timing, narration, and optional voice."""
        if not experience.get("performance_ready"):
            raise ValueError("Story experience is not ready for performance")

        analysis: StoryAnalysis = experience["analysis"]
        script: List[PerformanceLine] = experience["script"]

        self._announce("Welcome to the AI Storytelling Theater!", "🎭✨")
        self._announce("Multiple AI agents will perform your story together!", "🎪")
        print("=" * 60)

        if show_analysis:
            self._display_story_analysis(analysis)

        self._announce(f"Assembling {len(self.agents)} AI performers...", "🎬")
        self._display_cast_information()

        print("\n" + "=" * 60)
        self._announce("THE PERFORMANCE BEGINS!", "🎭")
        print("=" * 60 + "\n")

        # Perform story
        transcript = self._execute_live_performance(script)

        # Create synchronized audio
        if self.voice_renderer:
            self._create_synchronized_audio(script, analysis)

        print("\n" + "=" * 60)
        self._announce("PERFORMANCE COMPLETE!", "🌟✨")
        print("Thank you for experiencing the AI Storytelling Theater!")
        print("=" * 60)

        # Collect feedback
        if self.quality_control:
            self._announce("We'd love your feedback on the performance!", "📝")
            feedback = self.quality_control.feedback_system.collect_feedback(
                story_content=transcript, story_analysis=analysis
            )
            if feedback:
                feedback_guidance = self.quality_control.feedback_system.get_director_guidance(feedback)
                self.director.set_quality_guidance(feedback_guidance)
                self._announce("Your feedback will help improve future stories!", "✅")

        return transcript

    # --------------------
    # Helpers
    # --------------------
    def _initialize_story_agents(self, analysis: StoryAnalysis) -> None:
        """Initialize narrator + character agents for this story."""
        self.agents.clear()
        self.agents["narrator"] = NarratorAgent(analysis.category)

        for i, character_name in enumerate(analysis.main_characters):
            archetype = self._determine_character_archetype(character_name, analysis)
            voice_style = analysis.suggested_voice_styles.get(
                f"character_{i}", analysis.suggested_voice_styles.get("character", "cheerful")
            )
            self.agents[f"character_{character_name.lower()}"] = CharacterAgent(
                character_name=character_name, voice_style=voice_style, archetype=archetype
            )

    def _determine_character_archetype(self, character_name: str, analysis: StoryAnalysis) -> str:
        """Simple heuristics to assign character archetypes."""
        if analysis.category.value in ["educational"]:
            return "wise_guide"
        elif analysis.category.value in ["fairy_tale", "magical"]:
            return "magical_being"
        elif analysis.category.value in ["adventure"]:
            return "adventurer"
        elif analysis.category.value in ["friendship"]:
            return "friend"
        return "hero"

    def _map_voice_style_to_character_type(self, voice_style: str) -> str:
        """Map voice style → character type for voice system with improved gender/age awareness."""
        mapping = {
            # Direct mappings
            "cheerful": "child",        # CHILD voice_type
            "wise": "grandmother",      # GRANDMOTHER voice_type  
            "brave": "hero",           # HERO voice_type
            "magical": "mystical",     # MYSTICAL voice_type
            "warm": "narrator",        # NARRATOR voice_type
            
            "mysterious": "mystical",
            "gentle": "narrator", 
            "calm": "narrator",
            "friendly": "child",
        }
        return mapping.get(voice_style, "narrator")

    def _create_synchronized_audio(self, script: List[PerformanceLine], analysis: StoryAnalysis) -> None:
        """Build synchronized audio file for entire performance."""
        try:
            script_data = []
            for line in script:
                voice_style = getattr(line, "voice_style", "narrator")
                character_type = self._map_voice_style_to_character_type(voice_style)
                script_data.append(
                    {"text": line.content, "character_type": character_type, "emotion": line.emotion}
                )

            story_title = f"{analysis.category.value}_story" if analysis.category else "bedtime_story"
            audio_file = self.voice_renderer.create_synchronized_story_audio(script_data, story_title)

            if audio_file:
                self._announce(f"Synchronized Story Audio Created!\n📁 File: {audio_file}\n🎧 With proper timing gaps", "🎵")
            else:
                logger.warning("Failed to create synchronized audio")
                experience = self.performance_history[-1]
                experience["voice_enabled"] = False

        except Exception as e:
            logger.error(f"Error creating synchronized audio: {e}")

    def _display_story_analysis(self, analysis: StoryAnalysis) -> None:
        """Print story analysis summary."""
        print(f"\n📋 STORY ANALYSIS")
        print(f"   🎪 Category: {analysis.category.value.replace('_', ' ').title()}")
        print(f"   🎭 Characters: {', '.join(analysis.main_characters)}")
        print(f"   🏰 Setting: {analysis.setting}")
        print(f"   💝 Themes: {', '.join(analysis.key_themes)}")
        print(f"   ✅ Age Appropriate: {'Yes' if analysis.age_appropriate else 'No'}")
        print(f"   🎯 Confidence: {analysis.confidence_score:.1%}")

    def _display_cast_information(self) -> None:
        """Print cast info for all AI agents."""
        print("\n🎭 CAST OF AI PERFORMERS:")
        for agent in self.agents.values():
            if hasattr(agent, "character_name"):
                print(f"   🎬 {agent.character_name} ({agent.archetype.replace('_', ' ').title()})")
                print(f"      Voice: {agent.voice_style}")
            else:
                category = getattr(agent, "story_category", "story")
                print(f"   📖 Narrator (specialized in {category.value if hasattr(category, 'value') else category})")
                print(f"      Specialty: {getattr(agent, 'specialty', 'narration')}")
        print()

    def _execute_live_performance(self, script: List[PerformanceLine]) -> str:
        """Perform story line by line with timing + transcript collection."""
        transcript = []
        for i, line in enumerate(script, 1):
            if line.agent_role == AgentRole.NARRATOR:
                speaker = "📖 Narrator"
            else:
                speaker = f"🎭 {line.character_name or 'Character'}"
            formatted = f"{speaker}: \"{line.content}\""
            print(f"[{i:2d}] {formatted}")
            transcript.append(formatted)

            if i < len(script):
                self._pause(line.timing_pause)
        return "\n".join(transcript)

    def _announce(self, msg: str, emoji: str = "") -> None:
        """Unified way to print theater announcements."""
        print(f"{emoji} {msg}" if emoji else msg)

    def _pause(self, pause_time: float) -> None:
        """Pause with safe bounds for dramatic effect."""
        pause = max(0.3, min(2.0, pause_time))
        time.sleep(pause)
        if pause > 1.0:
            print("    ...")

    def get_performance_statistics(self) -> Dict[str, Any]:
        """Return simple metrics about recent performances."""
        return {
            "total_performances": len(self.performance_history),
            "voice_enabled": self.voice_renderer is not None,
            "available_agents": len(self.agents),
            "recent_categories": [perf["analysis"].category.value for perf in self.performance_history[-5:]],
            "agent_types": list(self.agents.keys()),
        }
