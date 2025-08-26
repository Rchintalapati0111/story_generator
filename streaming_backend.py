"""
Streaming Backend Server for AI Storytelling Theater
Provides real-time story generation with conversational memory,
quality control, and feedback integration.
"""

import os
import json
import asyncio
import logging
import time
import hashlib
import threading
import base64
from datetime import datetime
from typing import Dict, Any, Optional, AsyncGenerator, List
from contextlib import asynccontextmanager
from pathlib import Path

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from performance import StoryPerformance
from quality_control import QualityControlSystem, SafetyLevel, UserFeedback
from voice import SoothingVoiceRenderer
from agents import ConversationalAgent, create_conversational_response

# -----------------------------------------------------
# Configure logging
# -----------------------------------------------------
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

# -----------------------------------------------------
# Audio File Management
# -----------------------------------------------------
class AudioFileManager:
    """Manages temporary audio files with automatic cleanup."""
    
    def __init__(self):
        self.file_mapping: Dict[str, str] = {}  # hash -> file_path
        self.cleanup_timers: Dict[str, threading.Timer] = {}
        self.audio_dir = Path("audio_output")
        self.audio_dir.mkdir(exist_ok=True)
    
    def register_file(self, file_path: str, cleanup_delay: int = 300) -> str:
        """Register an audio file and return a hash-based URL."""
        if not file_path or not Path(file_path).exists():
            return None
            
        # Create hash for the file
        file_hash = hashlib.md5(f"{file_path}_{time.time()}".encode()).hexdigest()[:16]
        
        # Store mapping
        self.file_mapping[file_hash] = file_path
        
        # Schedule cleanup
        self._schedule_cleanup(file_hash, cleanup_delay)
        
        logger.info(f"Registered audio file: {file_hash} -> {file_path}")
        return file_hash
    
    def get_file_path(self, file_hash: str) -> Optional[str]:
        """Get file path from hash."""
        return self.file_mapping.get(file_hash)
    
    def _schedule_cleanup(self, file_hash: str, delay: int):
        """Schedule file cleanup after delay seconds."""
        def cleanup():
            file_path = self.file_mapping.pop(file_hash, None)
            if file_path and Path(file_path).exists():
                try:
                    Path(file_path).unlink()
                    logger.info(f"Cleaned up audio file: {file_path}")
                except Exception as e:
                    logger.error(f"Failed to cleanup {file_path}: {e}")
            
            self.cleanup_timers.pop(file_hash, None)
        
        # Cancel existing timer if any
        if file_hash in self.cleanup_timers:
            self.cleanup_timers[file_hash].cancel()
        
        # Schedule new cleanup
        timer = threading.Timer(delay, cleanup)
        timer.start()
        self.cleanup_timers[file_hash] = timer
    
    def cleanup_all(self):
        """Cleanup all files immediately."""
        for timer in self.cleanup_timers.values():
            timer.cancel()
        
        for file_path in self.file_mapping.values():
            if Path(file_path).exists():
                try:
                    Path(file_path).unlink()
                    logger.info(f"Cleaned up audio file: {file_path}")
                except Exception as e:
                    logger.error(f"Failed to cleanup {file_path}: {e}")
        
        self.file_mapping.clear()
        self.cleanup_timers.clear()

# Global audio manager
audio_manager = AudioFileManager()

# -----------------------------------------------------
# Conversation Agent
# -----------------------------------------------------
class ConversationAgent:
    """Agent that manages chat sessions with thread support: story, memory, and feedback."""
    MAX_HISTORY_MESSAGES = 50
    MAX_FEEDBACK_ITEMS = 20
    
    def __init__(self, session_id: str):
        self.session_id = session_id
        self.current_thread_id = "default"
        self.threads = {"default": {"history": [], "feedback": [], "last_experience": None, "name": "Main Chat", "created_at": datetime.now().isoformat()}}
        self.story_system = StoryPerformance()
        self.quality_control = QualityControlSystem()
        self.conversational_agent = ConversationalAgent()

    @property
    def current_thread(self):
        """Get current thread data."""
        return self.threads.get(self.current_thread_id, self.threads["default"])
    
    @property
    def history(self):
        """Get history of current thread."""
        return self.current_thread["history"]
    
    @property
    def feedback(self):
        """Get feedback of current thread."""
        return self.current_thread["feedback"]
    
    @property
    def last_experience(self):
        """Get last experience of current thread."""
        return self.current_thread.get("last_experience")
        
    @last_experience.setter
    def last_experience(self, value):
        """Set last experience of current thread."""
        self.current_thread["last_experience"] = value

    def create_thread(self, thread_name: str = None) -> str:
        """Create a new thread and return its ID."""
        import uuid
        thread_id = str(uuid.uuid4())[:8]  # Short ID
        thread_name = thread_name or f"Chat {len(self.threads) + 1}"
        
        self.threads[thread_id] = {
            "history": [],
            "feedback": [],
            "last_experience": None,
            "name": thread_name,
            "created_at": datetime.now().isoformat()
        }
        
        # Automatically switch to the newly created thread
        self.current_thread_id = thread_id
        
        logger.info(f"[{self.session_id}] Created new thread: {thread_id} - {thread_name} (switched to it)")
        return thread_id

    def switch_thread(self, thread_id: str) -> bool:
        """Switch to a different thread."""
        if thread_id in self.threads:
            self.current_thread_id = thread_id
            logger.info(f"[{self.session_id}] Switched to thread: {thread_id}")
            return True
        return False

    def delete_thread(self, thread_id: str) -> bool:
        """Delete a thread (except default)."""
        if thread_id != "default" and thread_id in self.threads:
            del self.threads[thread_id]
            if self.current_thread_id == thread_id:
                self.current_thread_id = "default"
            logger.info(f"[{self.session_id}] Deleted thread: {thread_id}")
            return True
        return False

    def list_threads(self) -> List[Dict[str, Any]]:
        """List all threads for this session."""
        return [
            {
                "thread_id": tid,
                "name": data["name"],
                "created_at": data["created_at"],
                "message_count": len(data["history"]),
                "is_current": tid == self.current_thread_id
            }
            for tid, data in self.threads.items()
        ]

    def add_user_message(self, message: str):
        """Add a user message to current thread history."""
        self.current_thread["history"].append({"role": "user", "content": message, "timestamp": datetime.now().isoformat()})
        self._prune_history()

    def add_system_message(self, message: str):
        """Add a system message to current thread history."""
        self.current_thread["history"].append({"role": "assistant", "content": message, "timestamp": datetime.now().isoformat()})
        self._prune_history()

    def incorporate_feedback(self, feedback: UserFeedback):
        """Incorporate feedback from quality control systems into current thread."""
        if feedback.director_guidance:
            feedback_entry = f"Quality Control: {feedback.director_guidance}"
            self.current_thread["feedback"].append(feedback_entry)
            self.add_system_message(f"[SYSTEM FEEDBACK] {feedback_entry}")
            self._prune_feedback()

    def incorporate_parent_feedback(self, parent_feedback: str, feedback_type: str = "parent"):
        """Incorporate parent feedback for story improvement in current thread."""
        feedback_entry = f"Parent {feedback_type}: {parent_feedback}"
        self.current_thread["feedback"].append(feedback_entry)
        self.add_system_message(f"[PARENT FEEDBACK] {feedback_entry}")
        self._prune_feedback()

    def incorporate_llm_judge_feedback(self, judge_analysis: Dict[str, Any]):
        """Incorporate LLM judge analysis for story improvement in current thread."""
        strengths = ", ".join(judge_analysis.get("strengths", []))
        improvements = ", ".join(judge_analysis.get("improvements", []))
        feedback_entry = f"LLM Judge - Strengths: {strengths}; Improvements: {improvements}"
        self.current_thread["feedback"].append(feedback_entry)
        self.add_system_message(f"[LLM JUDGE] {feedback_entry}")
        self._prune_feedback()

    def incorporate_safety_feedback(self, safety_data: Dict[str, Any]):
        """Incorporate safety watchdog feedback into current thread."""
        safety_level = safety_data.get("overall_safety", "unknown")
        concerns = safety_data.get("specific_concerns", [])
        if concerns:
            concerns_text = ", ".join(concerns)
            feedback_entry = f"Safety Watchdog ({safety_level}): Address concerns - {concerns_text}"
            self.current_thread["feedback"].append(feedback_entry)
            self.add_system_message(f"[SAFETY FEEDBACK] {feedback_entry}")
            self._prune_feedback()

    def _prune_history(self):
        """Keep only the most recent MAX_HISTORY_MESSAGES messages in current thread."""
        if len(self.current_thread["history"]) > self.MAX_HISTORY_MESSAGES:
            self.current_thread["history"] = self.current_thread["history"][-self.MAX_HISTORY_MESSAGES:]

    def _prune_feedback(self):
        """Keep only the most recent MAX_FEEDBACK_ITEMS feedback hints in current thread."""
        if len(self.current_thread["feedback"]) > self.MAX_FEEDBACK_ITEMS:
            self.current_thread["feedback"] = self.current_thread["feedback"][-self.MAX_FEEDBACK_ITEMS:]

    def handle_conversational_turn(self, user_message: str) -> Dict[str, Any]:
        """Handle conversational interaction, deciding whether to chat or create stories."""
        logger.info(f"[{self.session_id}] Thread [{self.current_thread_id}] Handling conversational turn for: {user_message}")
        
        # Create comprehensive context for the conversational agent
        context = {
            "session_id": self.session_id,
            "thread_id": self.current_thread_id,
            "conversation_history": self.history[-10:],  # More recent history
            "has_story_context": self.last_experience is not None,
            "recent_feedback": self.feedback[-5:] if self.feedback else [],  # More feedback context
            "story_experience": self.last_experience,  # Full story context for modifications
            "can_modify_stories": True  # Enable story modification capabilities
        }
        
        # Get response from conversational agent
        response = self.conversational_agent.chat(user_message, context)
        
        # Add to our history
        self.add_user_message(user_message)
        if response.get("content"):
            self.add_system_message(response["content"])
        
        return response

    def create_story_turn(self, user_message: str) -> Dict[str, Any]:
        """Generate a new story turn, considering history + all feedback."""
        logger.info(f"[{self.session_id}] Thread [{self.current_thread_id}] Generating story turn for: {user_message}")

        # Compile all feedback for story improvement
        all_feedback = []
        if self.feedback:
            all_feedback.extend(self.feedback[-5:])  # Get more recent feedback
        
        feedback_guidance = "\n".join(all_feedback) if all_feedback else ""
        
        # Create comprehensive augmented request
        augmented_request = user_message
        if feedback_guidance:
            augmented_request = f"{user_message}\n\nGuidance for story improvement:\n{feedback_guidance}"

        experience = self.story_system.create_story_experience(augmented_request)
        self.last_experience = experience

        # Save to history
        script_text = "\n".join([line.content for line in experience["script"]])
        self.add_system_message(script_text)

        return experience

    def get_history(self) -> List[Dict[str, str]]:
        """Get current thread history."""
        return self.history


# -----------------------------------------------------
# Pydantic models
# -----------------------------------------------------
class ChatMessage(BaseModel):
    session_id: str
    message: str
    voice_enabled: bool = False
    include_metrics: bool = False

class FeedbackSubmission(BaseModel):
    session_id: str
    story_id: Optional[str] = None
    feedback: Dict[str, Any]

class ParentFeedback(BaseModel):
    session_id: str
    story_id: Optional[str] = None
    parent_feedback: str  # Free-form parent feedback
    feedback_type: str = "parent"  # parent, safety_concern, content_suggestion

class ThreadRequest(BaseModel):
    session_id: str
    thread_id: Optional[str] = None
    action: str  # create, switch, list, delete
    thread_name: Optional[str] = None

class ChatMessageWithThread(BaseModel):
    session_id: str
    thread_id: str
    message: str
    voice_enabled: bool = False
    include_metrics: bool = False


# -----------------------------------------------------
# Global session storage
# -----------------------------------------------------
sessions: Dict[str, ConversationAgent] = {}

def get_or_create_session(session_id: str) -> ConversationAgent:
    if session_id not in sessions:
        sessions[session_id] = ConversationAgent(session_id=session_id)
    return sessions[session_id]


# -----------------------------------------------------
# FastAPI app
# -----------------------------------------------------
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("🎭 Starting AI Storytelling Theater Backend...")
    yield
    logger.info("🎭 Shutting down AI Storytelling Theater Backend...")
    audio_manager.cleanup_all()
    logger.info("🧹 Cleaned up all audio files")

app = FastAPI(
    title="AI Storytelling Theater API",
    description="Streaming backend with conversational memory",
    version="2.0.0",
    lifespan=lifespan
)

# Allow frontend from multiple sources
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000", 
        "https://storage.googleapis.com",
        "https://storylab-ai-frontend-bucket-unique-1756092203.storage.googleapis.com",
        "https://storage.cloud.google.com",
        "*"  # Allow all origins for development/testing
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------------------------------------
# Streaming story generator
# -----------------------------------------------------
async def stream_story_response(session: ConversationAgent, user_message: str, voice_enabled: bool, include_metrics: bool) -> AsyncGenerator[str, None]:
    start_time = time.time()
    story_content = []  # Initialize story_content at function start
    try:
        # Handle conversational turn first - this determines if we need to create a story
        conversational_response = session.handle_conversational_turn(user_message)
        
        # Only run intensive safety checks if it's a story request
        if conversational_response.get("requires_story_generation"):
            # Run safety filter for story requests
            safety_report = session.quality_control.watchdog.evaluate_content_safety(user_message, "user_request")
            yield f"data: {json.dumps({'type': 'safety','safety': {'level': safety_report.level.value,'concerns': safety_report.issues,'approved': safety_report.approved}})}\n\n"

            if not safety_report.approved:
                yield f"data: {json.dumps({'type': 'message', 'content': '🚫 Sorry, that request is not safe for kids. Let me help you with something fun and appropriate! 🌟'})}\n\n"
                return

            if safety_report.level == SafetyLevel.WARNING:
                yield f"data: {json.dumps({'type': 'message', 'content': '⚠️ I will make a safe, age-appropriate version of your story.'})}\n\n"
        else:
            # For simple conversation, just do a basic safety check without warnings
            safety_report = session.quality_control.watchdog.evaluate_content_safety(user_message, "user_request")
            yield f"data: {json.dumps({'type': 'safety','safety': {'level': safety_report.level.value,'concerns': safety_report.issues,'approved': safety_report.approved}})}\n\n"
            
            if not safety_report.approved:
                yield f"data: {json.dumps({'type': 'message', 'content': '🚫 Sorry, that request is not safe for kids. Let me help you with something fun and appropriate! 🌟'})}\n\n"
                return
        
        # If it's just conversation or clarification, stream that response
        if conversational_response["type"] in ["message", "clarification", "story_clarification"]:
            content = conversational_response.get("content", "")
            
            # Generate audio for conversational response if enabled
            audio_data = None
            if voice_enabled and content and session.story_system.voice_renderer:
                try:
                    logger.info(f"🎙️ Generating audio for content: '{content[:100]}...'")
                    audio_file = session.story_system.voice_renderer.synthesize_speech(
                        text=content,
                        character_type="narrator",  # Stella's voice
                        emotion="gentle"
                    )
                    
                    if audio_file and Path(audio_file).exists():
                        # Read and encode audio data
                        with open(audio_file, 'rb') as f:
                            audio_bytes = f.read()
                            audio_data = base64.b64encode(audio_bytes).decode('utf-8')
                        
                        # Clean up the temporary file
                        Path(audio_file).unlink()
                        
                except Exception as e:
                    logger.warning(f"Voice synthesis failed for conversation: {e}")
            
            # Stream the conversational response
            chunk_data = {
                "type": "story_chunk",
                "content": content
            }
            if audio_data:
                chunk_data["audio_data"] = audio_data
                
            logger.info(f"📤 Sending to frontend: '{content[:100]}...'")
            yield f"data: {json.dumps(chunk_data)}\n\n"
            
            # If it's asking for story details, we're done for now
            if conversational_response.get("awaiting_details"):
                yield f"data: {json.dumps({'type': 'story_complete'})}\n\n"
                return
            
        # If the conversational agent determined we need to create a story
        elif conversational_response.get("requires_story_generation"):
            # Use the enhanced request from the conversational agent
            enhanced_request = conversational_response.get("story_request", user_message)
            
            # Stream initial message from conversational agent first
            if conversational_response.get("content"):
                yield f"data: {json.dumps({'type': 'message', 'content': conversational_response['content']})}\n\n"
            
            # Signal that story generation is starting (to show loading again)
            yield f"data: {json.dumps({'type': 'story_generation_starting', 'message': 'Creating your story...'})}\n\n"
            
            # Now create the actual story
            experience = session.create_story_turn(enhanced_request)
            script = experience.get("script", [])
            analysis = experience.get("analysis")
            
            # Update conversational agent's story context
            session.conversational_agent.update_story_context(experience)

            story_id = f"{session.session_id}_{int(time.time())}"
            yield f"data: {json.dumps({'type': 'story_start','story_id': story_id,'category': analysis.category.value if analysis else 'adventure'})}\n\n"

            story_content = []
            total_lines = len(script)

            for i, line in enumerate(script):
                if line.agent_role.value == "narrator":
                    formatted = f"📖 Narrator: \"{line.content}\""
                else:
                    who = getattr(line, "character_name", "Character")
                    formatted = f"🎭 {who}: \"{line.content}\""

                story_content.append(formatted)
                
                # Generate audio for this line if voice is enabled
                audio_data = None
                if voice_enabled and session.story_system.voice_renderer:
                    try:
                        voice_style = getattr(line, "voice_style", "narrator")
                        character_type = session.story_system._map_voice_style_to_character_type(voice_style)
                        emotion = getattr(line, "emotion", "gentle")
                        
                        # Generate audio for single line
                        audio_file = session.story_system.voice_renderer.synthesize_speech(
                            text=line.content,
                            character_type=character_type,
                            emotion=emotion
                        )
                        
                        if audio_file and Path(audio_file).exists():
                            # Read audio file and encode as base64
                            with open(audio_file, 'rb') as f:
                                audio_bytes = f.read()
                                audio_data = base64.b64encode(audio_bytes).decode('utf-8')
                            
                            # Delete the temporary file immediately
                            try:
                                Path(audio_file).unlink()
                                logger.info(f"Generated and cleaned up audio for line {i+1}")
                            except Exception as cleanup_error:
                                logger.error(f"Failed to cleanup audio file: {cleanup_error}")
                            
                    except Exception as e:
                        logger.error(f"Voice generation failed for line {i+1}: {e}")

                newline = '\n'
                yield f"data: {json.dumps({'type': 'story_chunk','content': formatted + newline,'progress': (i+1)/total_lines, 'audio_data': audio_data})}\n\n"
                await asyncio.sleep(0.25)

        # Evaluate quality if requested
        if include_metrics:
            quality_report = session.quality_control.judge.evaluate_story_quality(script, analysis, enhanced_request)
            
            # Integrate LLM judge feedback into conversation history
            session.incorporate_llm_judge_feedback({
                "strengths": quality_report.strengths,
                "improvements": quality_report.improvements,
                "overall_score": quality_report.overall_score.value,
                "director_guidance": quality_report.director_guidance
            })
            
            # Convert overall score to numeric value
            score_mapping = {
                "excellent": 10,
                "good": 8,
                "needs_improvement": 6,
                "poor": 4
            }
            overall_numeric = score_mapping.get(quality_report.overall_score.value, 8)
            
            metrics = {
                "overall_score": overall_numeric,
                "creativity_score": round(quality_report.creativity_score * 10, 1),
                "age_appropriateness": round(quality_report.age_appropriateness * 10, 1),
                "engagement_score": round(quality_report.engagement_score * 10, 1),
                "educational_value": round(quality_report.educational_value * 10, 1),
                "story_structure": round(quality_report.story_structure * 10, 1),
                "strengths": quality_report.strengths,
                "improvements": quality_report.improvements,
                "director_guidance": quality_report.director_guidance
            }
            yield f"data: {json.dumps({'type': 'metrics','metrics': metrics})}\n\n"

        # Always send safety feedback to integrate into conversation
        safety_report = session.quality_control.watchdog.evaluate_content_safety(
            "\n".join(story_content) if story_content else "", 
            "story_output"
        )
        
        # Integrate safety feedback into conversation history
        if safety_report.issues:
            session.incorporate_safety_feedback({
                "overall_safety": safety_report.level.value,
                "specific_concerns": safety_report.issues,
                "approved": safety_report.approved
            })
        
        safety_data = {
            "level": safety_report.level.value,
            "concerns": safety_report.issues,
            "approved": safety_report.approved,
            "detailed_analysis": getattr(safety_report, 'detailed_analysis', {}),
            "recommendations": getattr(safety_report, 'recommendations', [])
        }
        yield f"data: {json.dumps({'type': 'safety','safety': safety_data})}\n\n"

        if include_metrics:
            yield f"data: {json.dumps({'type': 'story_complete','story_id': story_id,'status': 'done'})}\n\n"
        
        # End the conversation flow
        yield f"data: {json.dumps({'type': 'story_complete'})}\n\n"

    except Exception as e:
        logger.error(f"[{session.session_id}] Error: {e}")
        yield f"data: {json.dumps({'type': 'error','message': str(e)})}\n\n"


# -----------------------------------------------------
# Endpoints
# -----------------------------------------------------
@app.post("/api/chat")
async def chat_endpoint(message: ChatMessage):
    session = get_or_create_session(message.session_id)

    async def generate():
        async for chunk in stream_story_response(
            session,
            message.message,
            message.voice_enabled,
            message.include_metrics
        ):
            yield chunk

    return StreamingResponse(generate(), media_type="text/event-stream")

@app.post("/api/feedback")
async def submit_feedback(feedback: FeedbackSubmission):
    try:
        session = get_or_create_session(feedback.session_id)
        
        # Handle different types of feedback
        feedback_data = feedback.feedback
        
        if feedback_data.get("user_action") == "love_story":
            # Handle love story feedback
            love_feedback = f"User loved story {feedback.story_id}: {feedback_data.get('feedback_text', 'Love this story!')}"
            session.current_thread["feedback"].append(love_feedback)
            logger.info(f"[{session.session_id}] Love story feedback: {love_feedback}")
        elif feedback_data.get("director_guidance"):
            # Handle director guidance feedback
            session.current_thread["feedback"].append(feedback_data["director_guidance"])
        else:
            # Handle generic feedback
            session.current_thread["feedback"].append(str(feedback_data))
            
        session._prune_feedback()

        return {
            "status": "success",
            "message": "Feedback added successfully",
            "session_id": session.session_id,
            "feedback_type": feedback_data.get("user_action", "generic")
        }
    except Exception as e:
        logger.error(f"Failed to submit feedback: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/parent-feedback")
async def submit_parent_feedback(feedback: ParentFeedback):
    """Submit parent feedback for story improvement."""
    try:
        session = get_or_create_session(feedback.session_id)
        session.incorporate_parent_feedback(feedback.parent_feedback, feedback.feedback_type)
        
        logger.info(f"[{session.session_id}] Parent feedback received: {feedback.parent_feedback[:100]}...")
        
        return {
            "status": "success",
            "message": "Parent feedback integrated into conversation",
            "session_id": session.session_id,
            "feedback_type": feedback.feedback_type
        }
    except Exception as e:
        logger.error(f"Failed to submit parent feedback: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health_check():
    """Health check endpoint for deployment monitoring."""
    return {"status": "healthy", "timestamp": time.time()}

@app.post("/api/threads")
async def manage_threads(request: ThreadRequest):
    """Manage conversation threads."""
    try:
        session = get_or_create_session(request.session_id)
        
        if request.action == "create":
            thread_id = session.create_thread(request.thread_name)
            return {
                "status": "success",
                "action": "create",
                "thread_id": thread_id,
                "message": f"Created new thread: {thread_id}"
            }
        
        elif request.action == "switch":
            if not request.thread_id:
                raise HTTPException(status_code=400, detail="thread_id required for switch action")
            success = session.switch_thread(request.thread_id)
            if success:
                return {
                    "status": "success",
                    "action": "switch",
                    "thread_id": request.thread_id,
                    "message": f"Switched to thread: {request.thread_id}"
                }
            else:
                raise HTTPException(status_code=404, detail=f"Thread not found: {request.thread_id}")
        
        elif request.action == "delete":
            if not request.thread_id:
                raise HTTPException(status_code=400, detail="thread_id required for delete action")
            success = session.delete_thread(request.thread_id)
            if success:
                return {
                    "status": "success",
                    "action": "delete",
                    "thread_id": request.thread_id,
                    "message": f"Deleted thread: {request.thread_id}"
                }
            else:
                raise HTTPException(status_code=404, detail=f"Thread not found or cannot delete default thread")
        
        elif request.action == "list":
            threads = session.list_threads()
            return {
                "status": "success",
                "action": "list",
                "threads": threads
            }
            
        elif request.action == "get_messages":
            if not request.thread_id:
                raise HTTPException(status_code=400, detail="thread_id required for get_messages action")
            
            # If thread doesn't exist, create it as an empty thread
            if request.thread_id not in session.threads:
                print(f"📝 Creating new thread '{request.thread_id}' for get_messages")
                session.create_thread(request.thread_id)
                
            thread_data = session.threads[request.thread_id]
            # Convert thread history to frontend message format
            messages = []
            for msg in thread_data["history"]:
                messages.append({
                    "id": f"{msg['timestamp']}-{msg['role']}",
                    "content": msg["content"],
                    "sender": "user" if msg["role"] == "user" else "ai",
                    "timestamp": msg["timestamp"]
                })
            
            return {
                "status": "success",
                "action": "get_messages",
                "thread_id": request.thread_id,
                "messages": messages
            }
        
        else:
            raise HTTPException(status_code=400, detail=f"Unknown action: {request.action}")
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to manage threads: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/chat-with-thread")
async def chat_stream_with_thread(request: ChatMessageWithThread):
    """Stream chat responses with thread support."""
    def generate():
        try:
            session = get_or_create_session(request.session_id)
            
            # Switch to the specified thread
            if not session.switch_thread(request.thread_id):
                yield f"data: {json.dumps({'type': 'error', 'content': f'Thread not found: {request.thread_id}'})}\n\n"
                return
            
            # Handle the conversational turn
            conversational_response = session.handle_conversational_turn(request.message)
            
            if conversational_response["type"] == "story_request":
                # Generate story experience
                experience = session.create_story_turn(request.message)
                
                # Stream story chunks
                for i, line in enumerate(experience.get("script", [])):
                    chunk_data = {
                        "type": "story_chunk",
                        "content": line.content,
                        "thread_id": request.thread_id
                    }
                    
                    # Add audio if voice is enabled
                    if request.voice_enabled and hasattr(line, 'audio_file') and line.audio_file:
                        chunk_data["audio_url"] = f"/api/audio/{line.audio_file}"
                    
                    yield f"data: {json.dumps(chunk_data)}\n\n"
                    
                # Send completion message
                yield f"data: {json.dumps({'type': 'completion', 'thread_id': request.thread_id})}\n\n"
            else:
                # Stream conversational response
                content = conversational_response.get("content", "")
                yield f"data: {json.dumps({'type': 'message', 'content': content, 'thread_id': request.thread_id})}\n\n"
        
        except Exception as e:
            logger.error(f"Error in threaded chat stream: {e}")
            yield f"data: {json.dumps({'type': 'error', 'content': str(e)})}\n\n"
    
    return StreamingResponse(generate(), media_type="text/event-stream")

@app.get("/api/audio/{audio_hash}")
async def serve_audio(audio_hash: str):
    """Serve audio file by hash and mark for cleanup."""
    file_path = audio_manager.get_file_path(audio_hash)
    
    if not file_path or not Path(file_path).exists():
        raise HTTPException(status_code=404, detail="Audio file not found")
    
    return FileResponse(
        file_path,
        media_type="audio/mpeg",
        headers={
            "Cache-Control": "no-cache, no-store, must-revalidate",
            "Pragma": "no-cache",
            "Expires": "0"
        }
    )

@app.get("/api/health")
async def health_check():
    return {"status": "healthy","timestamp": datetime.now().isoformat(),"active_sessions": len(sessions)}

@app.get("/api/stats")
async def get_stats():
    return {sid: {"messages": len(agent.history),"feedback_items": len(agent.feedback)} for sid, agent in sessions.items()}


# -----------------------------------------------------
# Static file serving
# -----------------------------------------------------
try:
    app.mount("/", StaticFiles(directory="frontend/build", html=True), name="static")
except Exception:
    pass

if __name__ == "__main__":
    import uvicorn
    print("🎭✨ Starting AI Storytelling Theater Backend ✨🎭")
    
    # Production-ready configuration
    is_production = os.getenv("ENVIRONMENT") == "production"
    uvicorn.run(
        "streaming_backend:app", 
        host="0.0.0.0", 
        port=int(os.getenv("PORT", 8000)),
        reload=not is_production,
        log_level="info"
    )
