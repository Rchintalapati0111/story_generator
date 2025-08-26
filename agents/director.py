"""
Performance Director Agent - Orchestrates the multi-agent storytelling performance.
"""

import json
import re
from typing import Dict, Any, Optional

from .base import StoryAgent, AgentRole, StoryAnalysis, PerformanceLine


class PerformanceDirector(StoryAgent):
    """Orchestrates the entire multi-agent story performance with quality control."""
    
    def __init__(self):
        super().__init__(
            role=AgentRole.DIRECTOR,
            personality="wise coordinator, quality-focused, child-safety expert, creative director",
            voice_style="authoritative yet warm, encouraging"
        )
        self.performance_guidelines = self._load_performance_guidelines()
        self.quality_guidance = ""  # Stores guidance from quality control system
    
    def set_quality_guidance(self, guidance: str) -> None:
        """Set guidance from quality control system."""
        self.quality_guidance = guidance
    
    def create_performance_script(self, analysis: StoryAnalysis, user_request: str, 
                                quality_guidance: Optional[str] = None) -> list[PerformanceLine]:
        """
        Create a high-quality, synchronized script for all agents.
        
        Args:
            analysis: Story analysis from StoryAnalyzer
            user_request: Original user request
            quality_guidance: Guidance from quality control system
            
        Returns:
            List of PerformanceLine objects representing the complete performance
        """
        if quality_guidance:
            self.quality_guidance = quality_guidance
            
        if not analysis.age_appropriate:
            raise ValueError("Cannot create performance for age-inappropriate content")
        
        script_prompt = self._create_script_prompt(analysis, user_request)
        response = self.generate_response(script_prompt, 
                                        context={'analysis': analysis},
                                        temperature=0.9)  # Much higher creativity for longer stories
        
        script = self._parse_performance_script(response, analysis)
        return self._validate_and_enhance_script(script, analysis)
    
    def _create_script_prompt(self, analysis: StoryAnalysis, user_request: str) -> str:
        """Create a detailed prompt for script generation."""
        characters_list = "', '".join(analysis.main_characters)
        themes_list = "', '".join(analysis.key_themes)
        
        # Include quality guidance if available
        guidance_section = ""
        if self.quality_guidance:
            guidance_section = f"""
        
        QUALITY CONTROL GUIDANCE:
        {self.quality_guidance}
        
        IMPORTANT: Apply this guidance to improve story quality, address user feedback, 
        and maintain safety standards.
        """
        
        return f"""
        Create a captivating, COMPLETE children's story with a compelling arc and meaningful ending.
        
        Story Request: "{user_request}"
        Category: {analysis.category.value}
        Characters: {characters_list}
        Setting: {analysis.setting}
        Key Themes: {themes_list}{guidance_section}
        
        VOICE TYPE SELECTION GUIDE:
        For each CHARACTER line, choose the appropriate voice_type based on character details:
        - CHILD: For young characters (boys, girls, kids, children, babies, teenagers under 16)
        - GRANDMOTHER: For wise, elderly, or mentor characters (grandparents, teachers, elders, wise characters)
        - HERO: For brave adult characters (knights, princes, princesses, warriors, adults, parents)
        - MYSTICAL: For ALL animals (fox, wolf, bear, cat, dog, bird, etc.), magical beings (fairies, wizards, elves, dragons), creatures, spirits, nature elements (trees, wind, stars)
        - NARRATOR: Only for narration lines (never for character dialogue)
        
        IMPORTANT: Consider the character's implied age and gender from their name and context. 
        For example: "Princess Emma" = HERO (adult princess), "Little Timmy" = CHILD, "Wise Owl" = MYSTICAL, "Grandmother Rose" = GRANDMOTHER
        
        CRITICAL STORY STRUCTURE REQUIREMENTS:
        
        1. COMPLETE ARC: Must have a clear beginning, middle, and SATISFYING ending
        2. TARGET LENGTH: 25-30 performance lines to allow for full story development
        3. MEANINGFUL CONCLUSION: Stories must resolve conflicts and provide closure
        
        STORY ARCHITECTURE:
        
        OPENING (6-8 lines):
        - Establish setting with rich, immersive details
        - Introduce main character with clear motivation/goal
        - Create connection between reader and protagonist
        - Set up the central conflict or quest
        
        RISING ACTION (8-10 lines):
        - Develop characters through actions and dialogue
        - Present challenges that test character growth
        - Build tension and investment in the outcome
        - Show character relationships deepening
        - Include moments of discovery and wonder
        
        CLIMAX (6-8 lines):
        - Address the main conflict decisively
        - Show characters using skills/wisdom gained
        - Create a pivotal moment of growth or realization
        - Include high emotional stakes and resolution
        
        RESOLUTION & ENDING (4-6 lines):
        - Provide clear resolution to all conflicts
        - Show how characters have grown or changed
        - Reinforce the story's key themes and lessons
        - End with warmth, hope, and satisfaction
        - Leave children feeling fulfilled and inspired
        
        STORYTELLING EXCELLENCE:
        - Every line should advance plot OR develop character
        - Include vivid sensory descriptions (sights, sounds, feelings)
        - Balance narration with meaningful dialogue
        - Show character emotions and motivations clearly
        - Create moments of genuine surprise and delight
        - Weave educational elements naturally into the story
        - Ensure pacing builds to an exciting but gentle climax
        
        ESSENTIAL ENDING CRITERIA:
        - Conflicts must be resolved, not just abandoned
        - Characters should demonstrate growth or learning
        - The conclusion should feel earned and meaningful
        - Children should feel satisfied and emotionally fulfilled
        - Include a gentle lesson without being preachy
        - End on a positive, hopeful note that encourages dreams
        
        CONTENT STANDARDS:
        - Each line should be substantial (2-3 sentences) with rich detail
        - Include meaningful dialogue that reveals character
        - Show character personalities through words and actions
        - Create emotional connections between characters and readers
        - Build a world children will want to revisit
        
        STORY PACING EXAMPLE - Structure your story like this:
        [Lines 1-3: Hook and scene setting - draw readers in immediately]
        [Lines 4-6: Character introduction with clear goals/desires]
        [Lines 7-8: World-building and relationship establishment]
        [Lines 9-12: Inciting incident - the adventure/conflict begins]
        [Lines 13-18: Rising action - challenges, discoveries, character growth]
        [Lines 19-22: Climax - main conflict reaches peak and gets resolved]
        [Lines 23-25: Resolution - consequences, character growth, lessons learned]
        [Lines 26-30: Satisfying conclusion - emotional payoff and hope for future]
        
        COMPELLING ENDING REQUIREMENTS:
        - The last 4-6 lines MUST resolve the central conflict completely
        - Show clear character transformation or growth
        - Include a moment of emotional satisfaction for the reader
        - End with warmth, wisdom, or renewed hope
        - Make children feel the journey was worthwhile
        - Avoid rushed or abrupt endings - let the story breathe
        
        FORMAT each line as JSON:
        {{
            "role": "NARRATOR" | "CHARACTER",
            "character_name": "name if CHARACTER role, null if NARRATOR",
            "content": "DETAILED dialogue or narration (2-3 full sentences with rich description)",
            "emotion": "happy|excited|gentle|wise|brave|curious|surprised|wonder|determined|caring|proud|amazed|joyful",
            "voice_type": "NARRATOR|CHILD|GRANDMOTHER|HERO|MYSTICAL - Choose based on character's age and gender: NARRATOR for narration, CHILD for young characters (boys/girls), GRANDMOTHER for wise/elderly characters, HERO for brave adult characters, MYSTICAL for animals/magical beings",
            "pause_after": 1.3
        }}
        
        MANDATORY: Create a complete story arc with meaningful resolution!
        Your story must have 25-30 lines with a deeply satisfying ending that makes children
        feel fulfilled, inspired, and emotionally complete.
        
        Return ONLY the JSON array with 25-30 lines, no additional text.
        """
    
    def _parse_performance_script(self, response: str, analysis: StoryAnalysis) -> list[PerformanceLine]:
        """Parse the AI response into PerformanceLine objects."""
        try:
            # Extract JSON array from response
            json_match = re.search(r'\[.*\]', response, re.DOTALL)
            if not json_match:
                raise ValueError("No JSON array found in response")
            
            data = json.loads(json_match.group())
            
            if not isinstance(data, list):
                raise ValueError("Response is not a JSON array")
            
            script = []
            for i, line_data in enumerate(data):
                if not isinstance(line_data, dict):
                    continue
                
                # Parse role
                role_str = line_data.get('role', '').upper()
                if role_str == 'NARRATOR':
                    role = AgentRole.NARRATOR
                    character_name = None
                elif role_str == 'CHARACTER':
                    role = AgentRole.CHARACTER
                    character_name = line_data.get('character_name')
                    if not character_name and analysis.main_characters:
                        character_name = analysis.main_characters[i % len(analysis.main_characters)]
                else:
                    continue  # Skip invalid roles
                
                content = line_data.get('content', '').strip()
                if not content:
                    continue
                
                # Validate content is age-appropriate
                if not self._is_content_appropriate(content):
                    content = self._sanitize_content(content)
                
                emotion = line_data.get('emotion', 'neutral')
                voice_type = line_data.get('voice_type', 'NARRATOR').upper()
                # Map voice_type to voice_style for backward compatibility
                voice_style_mapping = {
                    'NARRATOR': 'warm',
                    'CHILD': 'cheerful',
                    'GRANDMOTHER': 'wise', 
                    'HERO': 'brave',
                    'MYSTICAL': 'magical'
                }
                voice_style = voice_style_mapping.get(voice_type, 'warm')
                pause_after = float(line_data.get('pause_after', 1.0))
                
                script.append(PerformanceLine(
                    agent_role=role,
                    character_name=character_name,
                    content=content,
                    voice_style=voice_style,
                    emotion=emotion,
                    timing_pause=max(0.2, min(3.0, pause_after))  # Clamp pause duration
                ))
            
            return script
            
        except (json.JSONDecodeError, ValueError, KeyError) as e:
            # Create a simple fallback script
            return [
                PerformanceLine(
                    agent_role=AgentRole.NARRATOR,
                    character_name=None,
                    content="I'm sorry, but I had trouble creating that story. Let me tell you a simple tale instead.",
                    voice_style="warm",
                    emotion="gentle",
                    timing_pause=1.5
                ),
                PerformanceLine(
                    agent_role=AgentRole.NARRATOR,
                    character_name=None,
                    content="Once upon a time, there was a brave little adventurer who loved to explore the world around them.",
                    voice_style="warm",
                    emotion="excited",
                    timing_pause=2.0
                ),
                PerformanceLine(
                    agent_role=AgentRole.NARRATOR,
                    character_name=None,
                    content="And they lived happily ever after, knowing that every day brings new adventures and discoveries.",
                    voice_style="warm",
                    emotion="happy",
                    timing_pause=1.5
                )
            ]
    

    def _validate_and_enhance_script(self, script: list[PerformanceLine], 
                                   analysis: StoryAnalysis) -> list[PerformanceLine]:
        """Validate and enhance the script for quality and safety."""
        
        enhanced_script = []
        for line in script:
            # Ensure content is age-appropriate
            if self._is_content_appropriate(line.content):
                enhanced_script.append(line)
            else:
                # Replace with sanitized version
                sanitized_content = self._sanitize_content(line.content)
                enhanced_line = PerformanceLine(
                    agent_role=line.agent_role,
                    character_name=line.character_name,
                    content=sanitized_content,
                    voice_style=line.voice_style,
                    emotion=line.emotion,
                    timing_pause=line.timing_pause
                )
                enhanced_script.append(enhanced_line)
        
        return enhanced_script
    
    def _is_content_appropriate(self, content: str) -> bool:
        """Check if content is appropriate for ages 5-10."""
        inappropriate_words = {
            'scary', 'frightening', 'terrifying', 'death', 'kill', 'murder',
            'violence', 'fight', 'hurt', 'pain', 'blood', 'weapon', 'gun',
            'war', 'battle', 'angry', 'hate', 'stupid', 'dumb'
        }
        
        content_lower = content.lower()
        return not any(word in content_lower for word in inappropriate_words)
    
    def _sanitize_content(self, content: str) -> str:
        """Sanitize content to make it age-appropriate."""
        replacements = {
            'scary': 'surprising',
            'frightening': 'mysterious',
            'fight': 'disagree',
            'angry': 'upset',
            'hurt': 'sad',
            'hate': 'dislike',
            'stupid': 'silly',
            'dumb': 'confused'
        }
        
        sanitized = content
        for bad_word, good_word in replacements.items():
            sanitized = re.sub(rf'\b{bad_word}\b', good_word, sanitized, flags=re.IGNORECASE)
        
        return sanitized
    
    def _load_performance_guidelines(self) -> dict[str, Any]:
        """Load performance guidelines for quality control."""
        return {
            'max_lines': 40,
            'min_lines': 20,
            'max_line_length': 300,  # Allow longer, more detailed lines
            'required_story_elements': ['opening', 'character_development', 'conflict', 'climax', 'resolution'],
            'required_emotions': ['happy', 'excited', 'gentle', 'wonder', 'proud'],
            'forbidden_emotions': ['angry', 'scary', 'sad'],
            'story_depth_requirements': {
                'character_dialogue_percentage': 0.4,  # 40% should be character dialogue
                'descriptive_detail_level': 'rich',
                'emotional_range': 'full_spectrum_positive'
            }
        }
    
    def _build_system_prompt(self, context: Dict[str, Any]) -> str:
        """Build the system prompt for the performance director."""
        return f"""You are a master storytelling director specializing in children's theater for ages 5-10.
        Your role: {self.role.value}
        Your personality: {self.personality}
        
        Your expertise includes:
        - Creating engaging, age-appropriate story performances
        - Coordinating multiple character voices and narratives
        - Ensuring educational value while maintaining entertainment
        - Quality control for child safety and development
        - Professional script writing and performance direction
        
        IMPORTANT - CHARACTER VOICE TYPES:
        When creating characters, use these specific character types for proper voice assignment:
        
        - NARRATOR: Use for storytelling, narration
        - CHILD: Use for kids, young characters, boys, girls, little ones, babies
        - GRANDMOTHER: Use for wise characters, elders, grandmothers, teachers, mentors, sages
        - HERO: Use for brave characters, warriors, knights, princes, champions, defenders
        - MYSTICAL: Use for ALL animals (fox, wolf, bear, cat, dog, etc.), magical beings (fairies, wizards, elves, dragons), creatures, spirits, nature elements (trees, wind, stars)
        
        Always specify the character type clearly in your performance lines to ensure proper voice matching.
        
        You create magical experiences that children remember forever while teaching valuable life lessons.
        Every story must be uplifting, positive, and developmentally appropriate."""
