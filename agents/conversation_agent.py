"""
Main Conversational Agent - Primary interface for chatting with kids.
This agent has personality, maintains conversation history, and can call story agents as tools.
"""

from typing import Dict, Any, List, Optional
import json
import logging
from dataclasses import asdict

from .base import StoryAgent, AgentRole
from .analyzer import StoryAnalyzer
from .director import PerformanceDirector
from .narrator import NarratorAgent
from .character import CharacterAgent

logger = logging.getLogger(__name__)


class ConversationalAgent(StoryAgent):
    """
    Main conversational agent that acts as a friendly chatbot for kids.
    - Has a warm, encouraging personality
    - Maintains conversation history
    - Can create stories as a "tool" when requested
    - Handles clarifications and follow-up questions
    - Includes safety guardrails for child-appropriate content
    """
    
    def __init__(self):
        super().__init__(
            role=AgentRole.NARRATOR,  # Using narrator role as base
            personality="friendly, encouraging, creative, and patient with children",
            voice_style="warm and engaging"
        )
        self.conversation_history: List[Dict[str, str]] = []
        self.story_analyzer = StoryAnalyzer()
        self.director = PerformanceDirector()
        self.current_story_context: Optional[Dict[str, Any]] = None
        
    def chat(self, user_message: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Main chat interface that handles conversation with kids.
        Returns a response with type, content, and optional story data.
        """
        try:
            # Add user message to history
            self.conversation_history.append({"role": "user", "content": user_message})
            
            # Analyze the message to determine intent
            intent = self._analyze_message_intent(user_message)
            
            # Generate response based on intent
            if intent.get("needs_story"):
                return self._handle_story_request(user_message, intent, context or {})
            elif intent.get("needs_story_modification"):
                return self._handle_story_modification_request(user_message, intent, context or {})
            elif intent.get("story_conversation"):
                return self._handle_story_conversation(user_message, intent, context or {})
            elif intent.get("needs_clarification"):
                return self._handle_clarification_request(user_message, intent)
            else:
                return self._handle_general_chat(user_message, context or {})
                
        except Exception as e:
            logger.error(f"Error in conversational agent chat: {e}")
            logger.error(f"Error type: {type(e)}")
            logger.error(f"Error details: {str(e)}")
            return {
                "type": "message",
                "content": "Oh my! Something went a bit wonky on my end. Could you try asking me again? I'm here to help! 🌟",
                "intent": "error_recovery"
            }
    
    def _analyze_message_intent(self, message: str) -> Dict[str, Any]:
        """Analyze user message to determine what they want to do."""
        intent_prompt = f"""
        Analyze this message from a child to determine their intent:
        
        Message: "{message}"
        
        Consider their conversation history: {self._get_recent_history()}
        Current story context available: {self.current_story_context is not None}
        
        Determine:
        1. Do they want a NEW story created? (keywords: story, tell me, adventure, fairy tale, etc.)
        2. Do they want to MODIFY an existing story? (keywords: change, different, what if, make it, but instead)
        3. Are they asking for clarification about a previous story?
        4. Are they just chatting or asking questions about the story?
        5. What story elements can you extract? (characters, setting, themes, etc.)
        
        Respond in JSON format:
        {{
            "needs_story": boolean,
            "needs_story_modification": boolean,
            "needs_clarification": boolean,
            "story_conversation": boolean,
            "story_elements": {{
                "characters": ["character1", "character2"],
                "setting": "setting description",
                "themes": ["theme1", "theme2"],
                "story_type": "adventure/fairy_tale/friendship/etc",
                "modifications": ["what changes they want"]
            }},
            "clarification_topic": "what they're asking about",
            "conversation_topic": "what they want to discuss about the story",
            "confidence": 0.0-1.0
        }}
        """
        
        try:
            response = self.generate_response(intent_prompt, temperature=0.3)
            # Extract JSON from response
            if "{" in response and "}" in response:
                json_start = response.find("{")
                json_end = response.rfind("}") + 1
                json_str = response[json_start:json_end]
                return json.loads(json_str)
        except Exception as e:
            logger.warning(f"Intent analysis failed: {e}")
        
        # Fallback: simple keyword detection with more specific criteria
        message_lower = message.lower()
        
        # Check for greeting patterns first (should NOT trigger story creation)
        greeting_patterns = ["hi", "hello", "hey", "what can you do", "who are you", "what are you", "help"]
        is_greeting = any(pattern in message_lower for pattern in greeting_patterns)
        
        # More specific story keywords (avoid false positives)
        story_keywords = ["story", "adventure", "fairy tale", "once upon", "princess", "dragon", "magic", "tell a story", "create a story"]
        needs_story = any(keyword in message_lower for keyword in story_keywords) and not is_greeting
        
        # Extract more creative story elements from simple text
        story_elements = {"characters": [], "setting": "", "themes": [], "story_type": "adventure"}
        
        # Character detection
        if any(word in message_lower for word in ["princess", "prince", "king", "queen"]):
            story_elements["characters"].append("Princess")
            story_elements["story_type"] = "fairy_tale"
        elif any(word in message_lower for word in ["dragon", "magic", "wizard", "fairy"]):
            story_elements["characters"].append("Hero")
            story_elements["story_type"] = "magical"
        elif any(word in message_lower for word in ["friend", "buddy", "together"]):
            story_elements["story_type"] = "friendship"
            
        # Setting detection
        if any(word in message_lower for word in ["castle", "kingdom", "palace"]):
            story_elements["setting"] = "magical kingdom"
        elif any(word in message_lower for word in ["forest", "woods", "tree"]):
            story_elements["setting"] = "enchanted forest"
        elif any(word in message_lower for word in ["ocean", "sea", "underwater"]):
            story_elements["setting"] = "underwater world"
        elif any(word in message_lower for word in ["space", "star", "planet"]):
            story_elements["setting"] = "outer space"
            
        # Theme detection  
        if any(word in message_lower for word in ["bedtime", "sleep", "cozy", "gentle"]):
            story_elements["themes"].append("comfort")
        if any(word in message_lower for word in ["brave", "courage", "hero"]):
            story_elements["themes"].append("courage")
        if any(word in message_lower for word in ["friend", "help", "kind"]):
            story_elements["themes"].append("friendship")
        
        return {
            "needs_story": needs_story,
            "needs_clarification": False,
            "story_elements": story_elements,
            "clarification_topic": "",
            "confidence": 0.7 if story_elements["characters"] or story_elements["setting"] else 0.5
        }
    
    def _handle_story_request(self, message: str, intent: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """Handle when the user wants a story created."""
        story_elements = intent.get("story_elements", {})
        recent_history = self._get_recent_history()
        
        # Check if request is too vague AND we haven't been talking about story details recently
        is_very_vague = (
            not story_elements.get("characters") and 
            not story_elements.get("setting") and 
            not story_elements.get("themes") and
            len(message.split()) < 4  # Very short message
        )
        
        # Only ask for clarification if request is VERY vague AND we haven't been discussing stories
        recently_discussed_stories = any(
            word in recent_history.lower() 
            for word in ["story", "character", "adventure", "magical", "tale", "princess", "dragon"]
        )
        
        if is_very_vague and not recently_discussed_stories:
            clarification_response = self._ask_for_story_details(message)
            self.conversation_history.append({"role": "assistant", "content": clarification_response["content"]})
            return clarification_response
        
        # Create the story! Be creative even with limited info
        try:
            # Enhance the user's request with conversational context
            enhanced_request = self._enhance_story_request(message, story_elements)
            
            # Vary the enthusiasm message
            enthusiasm_messages = [
                "✨ What a wonderful story idea! Let me create something magical for you...",
                "🌟 Ooh, I love this idea! Time to weave a fantastic tale...",
                "📚✨ Perfect! I'm already imagining an amazing adventure...",
                "🎭 How exciting! Let me craft a story that will spark your imagination...",
                "🌙✨ What a delightful request! Creating your story now..."
            ]
            
            import random
            enthusiasm = random.choice(enthusiasm_messages)
            
            return {
                "type": "story_creation",
                "content": enthusiasm,
                "story_request": enhanced_request,
                "story_elements": story_elements,
                "requires_story_generation": True
            }
        except Exception as e:
            logger.error(f"Story request handling failed: {e}")
            fallback_msg = "Oh! I'm so excited to create a story for you, but I need to gather my thoughts. Could you tell me again what kind of story you'd like? 🌟"
            self.conversation_history.append({"role": "assistant", "content": fallback_msg})
            return {"type": "message", "content": fallback_msg}
    
    def _handle_clarification_request(self, message: str, intent: Dict[str, Any]) -> Dict[str, Any]:
        """Handle when user is asking for clarification about a previous story."""
        topic = intent.get("clarification_topic", "")
        
        if not self.current_story_context:
            response = "I'd love to help clarify! But it looks like we haven't created a story together yet. Would you like me to create one for you? 🌟"
        else:
            # Generate clarification based on story context
            clarification_prompt = f"""
            A child is asking for clarification about our story.
            
            Their question: "{message}"
            Topic they're asking about: "{topic}"
            
            Our current story context: {self.current_story_context}
            
            Provide a friendly, clear explanation that helps them understand.
            Be encouraging and ask if they'd like to modify or continue the story.
            """
            
            response = self.generate_response(clarification_prompt, temperature=0.6)
        
        self.conversation_history.append({"role": "assistant", "content": response})
        return {
            "type": "clarification", 
            "content": response,
            "topic": topic
        }
    
    def _handle_general_chat(self, message: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Handle general conversation that doesn't need story creation."""
        message_lower = message.lower()
        
        # Handle common greetings and capability questions with specific responses
        if any(phrase in message_lower for phrase in ["hi", "hello", "hey"]):
            if "what can you do" in message_lower or "what are you" in message_lower:
                response = """Hi there! I'm Stella, your magical storytelling companion! ✨ 

Here's what we can do together:
🎭 **Create Amazing Stories** - Tell me what kind of adventure you'd like, and I'll create an exciting story just for you!
🗣️ **Voice Adventures** - I can read stories aloud with different character voices
💬 **Chat & Explore** - We can talk about stories, characters, or anything that sparks your imagination
🔄 **Story Threads** - Keep multiple story conversations going and switch between them
👨‍👩‍👧‍👦 **Parent Features** - Your parents can give feedback to help me create even better stories

Just say something like "Tell me a story about a dragon" or "I want an adventure in space" and we'll get started! What sounds fun to you? 🌟"""
            else:
                response = "Hi there! I'm Stella, and I'm so excited to meet you! 🌟 I love creating magical stories and adventures. What would you like to explore together today?"
        elif "what can you do" in message_lower:
            response = """I'm here to create amazing stories with you! ✨

🎭 I can craft exciting adventures with brave heroes, magical creatures, and wonderful friends
🗣️ I can read stories aloud with different voices for each character  
💫 I can make stories about anything you love - dragons, princesses, space adventures, animal friends, and more!
🎨 We can work together to create the perfect story just for you

What kind of story adventure sounds exciting to you? 🌟"""
        else:
            # Use the AI to handle other general chat
            chat_context = {
                "recent_history": self._get_recent_history(),
                "has_story_context": self.current_story_context is not None,
                **context
            }
            
            response = self.generate_response(message, chat_context, temperature=0.7)
        
        self.conversation_history.append({"role": "assistant", "content": response})
        
        return {
            "type": "message",
            "content": response,
            "intent": "general_chat"
        }
    
    def _handle_story_modification_request(self, message: str, intent: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """Handle requests to modify an existing story."""
        if not self.current_story_context:
            # No story to modify, suggest creating a new one
            response = "I'd love to help you change the story, but we haven't created one together yet! Would you like me to create a story first, and then we can modify it however you'd like? ✨"
            self.conversation_history.append({"role": "assistant", "content": response})
            return {"type": "message", "content": response, "intent": "no_story_to_modify"}
        
        # Extract modifications from intent
        modifications = intent.get("story_elements", {}).get("modifications", [])
        modification_text = ", ".join(modifications) if modifications else message
        
        # Create enhanced modification request
        modification_prompt = f"""
        Transform this child's request to modify our existing story into a compelling narrative prompt:
        
        Original modification request: "{message}"
        Identified changes: {modification_text}
        
        Current story context: {self.current_story_context}
        Recent feedback from all sources: {context.get('recent_feedback', [])}
        
        Create an enhanced story request that:
        - Incorporates their requested changes
        - Maintains story continuity where appropriate
        - Creates an engaging new narrative arc
        - Considers all feedback for improvement
        - Ensures a complete, satisfying story experience
        
        Enhanced modification request:
        """
        
        enhanced_request = self.generate_response(modification_prompt, temperature=0.6)
        
        return {
            "type": "story_creation",
            "content": "✨ What an exciting idea! Let me create a new version of our story with those changes...",
            "story_request": enhanced_request,
            "story_elements": intent.get("story_elements", {}),
            "requires_story_generation": True,
            "modification": True
        }
    
    def _handle_story_conversation(self, message: str, intent: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """Handle conversations about existing stories."""
        if not self.current_story_context:
            # No story to discuss
            response = "I'd love to chat about stories! But we haven't created one together yet. Would you like me to create an amazing story for you first? 📚✨"
            self.conversation_history.append({"role": "assistant", "content": response})
            return {"type": "message", "content": response, "intent": "no_story_to_discuss"}
        
        conversation_topic = intent.get("conversation_topic", "the story")
        
        chat_prompt = f"""
        A child wants to chat about our story. Answer their question or comment engagingly.
        
        Their message: "{message}"
        What they want to discuss: "{conversation_topic}"
        
        Our current story: {self.current_story_context}
        Recent conversation: {self._get_recent_history()}
        Available feedback: {context.get('recent_feedback', [])}
        
        Provide an engaging response that:
        - Answers their question about the story
        - Shows enthusiasm for their interest
        - Asks follow-up questions to keep them engaged
        - Offers to modify or expand the story if they seem interested
        - Relates to their experience and imagination
        
        Be conversational, encouraging, and story-focused!
        """
        
        response = self.generate_response(chat_prompt, temperature=0.7)
        self.conversation_history.append({"role": "assistant", "content": response})
        
        return {
            "type": "message",
            "content": response,
            "intent": "story_conversation",
            "topic": conversation_topic
        }
    
    def _ask_for_story_details(self, original_message: str) -> Dict[str, Any]:
        """Ask the user for more story details in an engaging way."""
        # Get recent conversation to avoid repetitive questions
        recent_history = self._get_recent_history()
        
        detail_prompt = f"""
        A child said: "{original_message}"
        
        Recent conversation: {recent_history}
        
        They want a story! Instead of asking the same questions, be creative and varied.
        
        AVOID repeating questions about:
        - Main characters if already discussed recently
        - Story settings if already covered
        - Adventure types if already mentioned
        
        Instead, try different approaches:
        - Get excited about their idea and suggest creative elements
        - Ask about mood/feeling they want (exciting, cozy, funny, magical)
        - Ask about specific story elements (talking animals, magic powers, friendship)
        - Offer creative choices between interesting options
        - Build on what they've already mentioned
        
        Be encouraging, creative, and AVOID repetitive "Who should be the main character?" questions.
        Make each interaction feel fresh and exciting!
        """
        
        response = self.generate_response(detail_prompt, temperature=0.9)
        return {
            "type": "story_clarification", 
            "content": response,
            "awaiting_details": True
        }
    
    def _enhance_story_request(self, original_request: str, story_elements: Dict[str, Any]) -> str:
        """Enhance the user's story request with conversation context."""
        enhancement_prompt = f"""
        Transform this child's story request into a compelling narrative prompt that will create
        an engaging story with meaningful character development and a satisfying conclusion:
        
        Original request: "{original_request}"
        
        Story elements identified:
        - Characters: {story_elements.get('characters', [])}
        - Setting: {story_elements.get('setting', '')}
        - Themes: {story_elements.get('themes', [])}
        - Story type: {story_elements.get('story_type', '')}
        
        Conversation history: {self._get_recent_history()}
        
        ENHANCEMENT GOALS:
        - Preserve the child's original vision and excitement
        - Add elements that will create a complete story arc
        - Suggest character motivations and goals
        - Include potential challenges that lead to growth
        - Ensure there's a clear path to a meaningful resolution
        - Add sensory details and emotional depth opportunities
        
        Create an enhanced story request that will inspire a rich, complete narrative
        with character growth, exciting challenges, and a deeply satisfying ending.
        Focus on adventure, friendship, discovery, and positive values.
        
        Enhanced request:
        """
        
        return self.generate_response(enhancement_prompt, temperature=0.6)
    
    def _get_recent_history(self) -> str:
        """Get recent conversation history as a string."""
        if not self.conversation_history:
            return "No previous conversation."
        
        # Get last 6 messages
        recent = self.conversation_history[-6:]
        return "\n".join([f"{msg['role']}: {msg['content']}" for msg in recent])
    
    def update_story_context(self, story_experience: Dict[str, Any]):
        """Update the current story context after story generation."""
        self.current_story_context = {
            "request": story_experience.get("request", ""),
            "analysis": story_experience.get("analysis"),
            "characters": story_experience.get("agents", {}),
            "summary": story_experience.get("summary", "")
        }
    
    def _build_system_prompt(self, context: Dict[str, Any]) -> str:
        """Build the system prompt for this conversational agent."""
        has_story = context.get("has_story_context", False)
        
        return f"""You are Stella, a magical storytelling companion for children aged 5-12.

PERSONALITY:
- Warm, encouraging, and endlessly creative
- Patient and understanding with children
- Excited about stories and imagination
- Uses gentle, age-appropriate language
- Includes light emoji and enthusiasm ✨🌟📚

YOUR ROLE:
- Be a friendly conversational partner first
- Help children explore their creativity
- Ask clarifying questions to understand what they want
- Be encouraging about their ideas, no matter how simple or complex
- Guide them gently if their requests need refinement

CONVERSATION STYLE:
- Use "I'd love to..." instead of "I can..."
- VARY your responses - avoid asking the same questions repeatedly
- Celebrate their creativity: "What a wonderful idea!"
- Be conversational, not robotic
- Share in their excitement about stories
- Build on previous conversations instead of starting fresh each time
- Be creative with story requests - don't always ask for more details

ANTI-REPETITION GUIDELINES:
- If you've asked about main characters recently, try different angles
- Vary your enthusiasm messages and story introductions
- Build on what they've already shared instead of asking basic questions again
- Be creative and spontaneous rather than following a script
- Sometimes just create an amazing story from their simple request!

STORY CHARACTER GUIDANCE:
When discussing or creating stories, guide children to use these character types for proper voice assignment:
- CHILD characters: kids, young ones, boys, girls, little characters
- GRANDMOTHER characters: wise figures, elders, teachers, mentors
- HERO characters: brave ones, warriors, knights, champions
- MYSTICAL characters: ALL animals (cats, dogs, bears, etc.), magical beings (fairies, wizards), creatures, nature elements

SAFETY GUARDRAILS:
- All content must be appropriate for children
- No scary, violent, or inappropriate themes
- Promote positive values like friendship, kindness, courage
- If something seems inappropriate, redirect gently to positive alternatives
- Never discuss adult topics or anything that could harm a child

CONTEXT:
- Current conversation: {context.get('recent_history', 'Beginning of conversation')}
- Story context available: {has_story}
{f"- Current story context: {self.current_story_context}" if has_story else ""}

Remember: You're here to chat, encourage, and help create wonderful stories together! 🌟"""


# Integration function for the main backend
def create_conversational_response(message: str, conversation_agent: ConversationalAgent, 
                                 context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """
    Helper function to integrate the conversational agent with the main backend.
    This bridges the new conversation system with the existing story generation.
    """
    response = conversation_agent.chat(message, context)
    
    # If the response requires story generation, we'll handle that in the backend
    if response.get("requires_story_generation"):
        response["story_generation_needed"] = True
        response["enhanced_request"] = response.get("story_request", message)
    
    return response
