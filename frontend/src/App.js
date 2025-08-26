import React, { useState, useEffect, useRef } from 'react';
import MagicalHeader from './components/MagicalHeader';
import StoryTheater from './components/StoryTheater';
import MagicalMetrics from './components/MagicalMetrics';
import ParentFeedback from './components/ParentFeedback';
import { API_BASE_URL } from './config/api';
import './index.css';

function App() {
  // UI mode selection
  const [showThreads, setShowThreads] = useState(() => {
    return localStorage.getItem('showThreads') === 'true';
  });

  // Conversation & state management
  const [messages, setMessages] = useState([]);
  const [newMessage, setNewMessage] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [qualityMetrics, setQualityMetrics] = useState(null);
  const [safetyStatus, setSafetyStatus] = useState({ level: 'safe', message: 'All systems protected', approved: true, concerns: [] });
  const [performance, setPerformance] = useState({ response_time: 0, characters_per_second: 0 });
  const [soundEnabled, setSoundEnabled] = useState(true);
  const [showMetrics, setShowMetrics] = useState(false);
  const [autoScroll, setAutoScroll] = useState(true);
  const [watchdogData, setWatchdogData] = useState(null);
  const [judgeResults, setJudgeResults] = useState({});

  // Thread management
  const [currentThreadId, setCurrentThreadId] = useState('default');
  const [threadMessages, setThreadMessages] = useState({});

  // Session ID so backend remembers conversation
  const [sessionId] = useState(() => "session_" + Math.random().toString(36).substring(2, 10));

  // Save threads visibility preference
  useEffect(() => {
    localStorage.setItem('showThreads', showThreads.toString());
  }, [showThreads]);

  // Load default thread messages on app start
  useEffect(() => {
    const loadInitialMessages = async () => {
      await loadThreadMessages(currentThreadId);
    };
    loadInitialMessages();
  }, [sessionId]); // Only run once when session is created

  const messagesEndRef = useRef(null);

  // Auto-scroll only if user is at bottom
  useEffect(() => {
    if (autoScroll) {
      messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    }
  }, [messages, autoScroll]);

  // Get current thread messages
  const getCurrentThreadMessages = () => {
    return threadMessages[currentThreadId] || [];
  };

  // Add messages with deduplication and audio support (thread-aware)
  const addMessage = (message) => {
    const newMessage = { 
      id: message.id || Date.now() + Math.random(), 
      timestamp: new Date().toISOString(), 
      audioDataList: message.audioDataList || [],
      threadId: currentThreadId,
      ...message 
    };

    // Update thread-specific messages
    setThreadMessages(prevThreadMessages => {
      const currentMessages = prevThreadMessages[currentThreadId] || [];
      
      if (message.id) {
        const existingIndex = currentMessages.findIndex(m => m.id === message.id);
        if (existingIndex !== -1) {
          const updated = [...currentMessages];
          updated[existingIndex] = { ...updated[existingIndex], ...newMessage };
          return {
            ...prevThreadMessages,
            [currentThreadId]: updated
          };
        }
      }
      
      const updatedMessages = [...currentMessages, newMessage];
      return {
        ...prevThreadMessages,
        [currentThreadId]: updatedMessages
      };
    });

    // Update current view messages only if it's for the current thread
    setMessages(prevMessages => {
      if (message.id) {
        const existingIndex = prevMessages.findIndex(m => m.id === message.id);
        if (existingIndex !== -1) {
          const updated = [...prevMessages];
          updated[existingIndex] = { ...updated[existingIndex], ...newMessage };
          return updated;
        }
      }
      return [...prevMessages, newMessage];
    });
  };

  // Load messages for a specific thread
  const loadThreadMessages = async (threadId) => {
    try {
      const response = await fetch(`${API_BASE_URL}/api/threads`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          session_id: sessionId,
          action: 'get_messages',
          thread_id: threadId
        })
      });

      if (response.ok) {
        const data = await response.json();
        const threadMsgs = data.messages || [];
        
        setThreadMessages(prev => ({
          ...prev,
          [threadId]: threadMsgs
        }));
        
        console.log(`Loaded ${threadMsgs.length} messages for thread ${threadId}`);
        return threadMsgs;
      } else {
        // If thread doesn't exist yet (like default), return empty array
        console.log(`Thread ${threadId} not found, starting with empty messages`);
        const emptyMessages = [];
        setThreadMessages(prev => ({
          ...prev,
          [threadId]: emptyMessages
        }));
        return emptyMessages;
      }
    } catch (error) {
      console.error('Failed to load thread messages:', error);
      const emptyMessages = [];
      setThreadMessages(prev => ({
        ...prev,
        [threadId]: emptyMessages
      }));
      return emptyMessages;
    }
  };

  // Handle thread switching
  const handleThreadSwitch = async (threadId) => {
    if (threadId === currentThreadId) {
      return; // Already on this thread
    }

    try {
      // First switch the thread on the backend
      const response = await fetch(`${API_BASE_URL}/api/threads`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          session_id: sessionId,
          action: 'switch',
          thread_id: threadId
        })
      });

      if (response.ok) {
        // Update current thread ID
        setCurrentThreadId(threadId);
        
        // Check if we already have messages for this thread in memory
        const cachedMessages = threadMessages[threadId];
        
        if (cachedMessages && cachedMessages.length > 0) {
          // Use cached messages for instant switching
          setMessages(cachedMessages);
          console.log(`Switched to cached thread: ${threadId} (${cachedMessages.length} messages)`);
        } else {
          // Load messages from backend if not cached
          const threadMsgs = await loadThreadMessages(threadId);
          setMessages(threadMsgs);
          console.log(`Switched to thread: ${threadId} (loaded ${threadMsgs.length} messages)`);
        }
      }
    } catch (error) {
      console.error('Failed to switch thread:', error);
    }
  };

  // Feedback submission
    const submitFeedback = async (feedback) => {
    try {
      const response = await fetch(`${API_BASE_URL}/api/feedback`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          session_id: sessionId,
          feedback: feedback
        })
      });

      if (response.ok) {
        console.log('Feedback submitted successfully');
      }
    } catch (error) {
      console.error('Failed to submit feedback:', error);
    }
  };

  const handleParentFeedbackSubmitted = (result) => {
    console.log('Parent feedback submitted:', result);
  };

  // Add a ref to access StoryTheater's playAllAudio function
  const storyTheaterRef = useRef(null);

  // Send message & stream back story
  const sendMessage = async () => {
    if (!newMessage.trim()) return;

    const userMessage = {
      id: Date.now() + "-user",
      content: newMessage,
      sender: "user",
      timestamp: new Date().toISOString()
    };
    addMessage(userMessage);
    setNewMessage('');
    setIsLoading(true);

    try {
      const response = await fetch(`${API_BASE_URL}/api/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          session_id: sessionId,
          message: userMessage.content,
          voice_enabled: soundEnabled,  // Use soundEnabled to control voice
          include_metrics: true  // Always request metrics to get LLM judge data
        })
      });

      if (!response.ok) throw new Error(`HTTP error ${response.status}`);

      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let buffer = "";

      // Create placeholder AI message
      const aiMessageId = Date.now() + "-ai";
      let accumulatedContent = "";
      let audioDataList = [];
      let hasConversationalResponse = false;
      let hasStoryResponse = false;
      let currentStoryId = null;
      let messageCreated = false;  // Track if we've created the AI message yet

      while (true) {
        const { value, done } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split("\n");
        buffer = lines.pop() || "";

        for (const line of lines) {
          if (!line.startsWith("data: ")) continue;
          const data = line.slice(6);
          if (data === "[DONE]") {
            setIsLoading(false);
            return;
          }

          try {
            const parsed = JSON.parse(data);

            if (parsed.type === "message" && parsed.content) {
              hasConversationalResponse = true;
              accumulatedContent += parsed.content;
              
              // Only hide loading when we have actual content to display
              if (accumulatedContent.trim()) {
                setIsLoading(false);
              }
              
              if (!messageCreated) {
                // Create the AI message for the first time
                addMessage({ id: aiMessageId, content: accumulatedContent, sender: "ai", audioDataList: [...audioDataList] });
                messageCreated = true;
              } else {
                // Update existing message
                addMessage({ id: aiMessageId, content: accumulatedContent, sender: "ai", audioDataList: [...audioDataList] });
              }
            } else if (parsed.type === "story_start") {
              // Add line break between conversational response and story
              if (hasConversationalResponse && !hasStoryResponse) {
                accumulatedContent += "\n\n---\n\n";
                hasStoryResponse = true;
              }
              currentStoryId = parsed.story_id;
            } else if (parsed.type === "story_chunk" && parsed.content) {
              // Add line break if this is the first story content after conversational response
              if (hasConversationalResponse && !hasStoryResponse) {
                accumulatedContent += "\n\n---\n\n";
                hasStoryResponse = true;
              }
              accumulatedContent += parsed.content;
              
              // Only hide loading when we have actual content to display
              if (accumulatedContent.trim()) {
                setIsLoading(false);
              }
              
              if (parsed.audio_data) {
                audioDataList.push(parsed.audio_data);
              }
              
              if (!messageCreated) {
                // Create the AI message for the first time
                addMessage({ id: aiMessageId, content: accumulatedContent, sender: "ai", audioDataList: [...audioDataList] });
                messageCreated = true;
              } else {
                // Update existing message
                addMessage({ id: aiMessageId, content: accumulatedContent, sender: "ai", audioDataList: [...audioDataList] });
              }
            } else if (parsed.type === "story_complete") {
              // Handle story completion - all audio segments are now available
              // User can manually click "Play All" to hear the complete story
            } else if (parsed.type === "metrics") {
              // Normalize metrics to ensure they're on 0-10 scale
              const normalizeScore = (score) => {
                if (typeof score === 'string') {
                  // Handle overall_score string values
                  const scoreMapping = {
                    "excellent": 10,
                    "good": 8,
                    "needs_improvement": 6,
                    "poor": 4
                  };
                  return scoreMapping[score.toLowerCase()] || 8;
                }
                // If score is between 0-1, scale to 0-10
                if (typeof score === 'number' && score <= 1) {
                  return Math.round(score * 10 * 10) / 10; // Round to 1 decimal
                }
                // If already on 0-10 scale, return as is
                return typeof score === 'number' ? Math.round(score * 10) / 10 : 8;
              };
              
              const normalizedMetrics = {
                ...parsed.metrics,
                overall_score: normalizeScore(parsed.metrics.overall_score),
                creativity_score: normalizeScore(parsed.metrics.creativity_score),
                age_appropriateness: normalizeScore(parsed.metrics.age_appropriateness),
                engagement_score: normalizeScore(parsed.metrics.engagement_score),
                educational_value: normalizeScore(parsed.metrics.educational_value),
                story_structure: normalizeScore(parsed.metrics.story_structure)
              };
              
              setQualityMetrics(normalizedMetrics);
              // Store judge results for this story
              if (currentStoryId) {
                setJudgeResults(prev => ({
                  ...prev,
                  [currentStoryId]: normalizedMetrics
                }));
                // Also update the message with judge data
                if (messageCreated) {
                  addMessage({ 
                    id: aiMessageId, 
                    content: accumulatedContent, 
                    sender: "ai", 
                    audioDataList: [...audioDataList],
                    judgeData: normalizedMetrics,
                    storyId: currentStoryId
                  });
                }
              }
            } else if (parsed.type === "safety") {
              setSafetyStatus(parsed.safety);
              setWatchdogData(parsed);
            } else if (parsed.type === "story_generation_starting") {
              // Show loading again when story generation starts
              setIsLoading(true);
            } else if (parsed.type === "status") {
            } else if (parsed.content) {
              accumulatedContent += parsed.content;
              
              // Only hide loading when we have actual content to display
              if (accumulatedContent.trim()) {
                setIsLoading(false);
              }
              
              if (!messageCreated) {
                // Create the AI message for the first time
                addMessage({ id: aiMessageId, content: accumulatedContent, sender: "ai", audioDataList: [...audioDataList] });
                messageCreated = true;
              } else {
                // Update existing message
                addMessage({ id: aiMessageId, content: accumulatedContent, sender: "ai", audioDataList: [...audioDataList] });
              }
            }

            if (parsed.performance) {
              setPerformance(parsed.performance);
            }
          } catch (err) {
            console.error("Parse error:", err, data);
          }
        }
      }
    } catch (err) {
      addMessage({ content: `Sorry, there was an error: ${err.message}`, sender: "ai", timestamp: new Date().toISOString() });
    } finally {
      setIsLoading(false);
    }
  };
  return (
    <div className="h-screen flex flex-col bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900 overflow-hidden">
      {/* Subtle background effects */}
      <div className="fixed inset-0 overflow-hidden pointer-events-none z-0">
        <div className="absolute top-20 left-10 w-4 h-4 bg-purple-500 rounded-full animate-pulse opacity-30"></div>
        <div className="absolute top-40 right-20 w-3 h-3 bg-blue-500 rounded-full animate-pulse opacity-40"></div>
        <div className="absolute bottom-32 left-32 w-5 h-5 bg-cyan-500 rounded-full animate-pulse opacity-20"></div>
        <div className="absolute bottom-20 right-40 w-2 h-2 bg-purple-500 rounded-full animate-pulse opacity-50"></div>
      </div>

      {/* Header */}
      <MagicalHeader
        safetyStatus={safetyStatus}
        soundEnabled={soundEnabled}
        setSoundEnabled={setSoundEnabled}
        showMetrics={showMetrics}
        setShowMetrics={setShowMetrics}
        watchdogData={watchdogData}
        useThreadedMode={showThreads}
        setUseThreadedMode={setShowThreads}
      />

      {/* Main Content */}
      <div className="flex-1 flex min-h-0 relative z-10">
        {/* Theater with Thread Support */}
        <StoryTheater
          ref={storyTheaterRef}
          messages={messages}
          newMessage={newMessage}
          setNewMessage={setNewMessage}
          sendMessage={sendMessage}
          isLoading={isLoading}
          messagesEndRef={messagesEndRef}
          submitFeedback={submitFeedback}
          sessionId={sessionId}
          showThreads={showThreads}
          onThreadToggle={setShowThreads}
          soundEnabled={soundEnabled}
          currentThreadId={currentThreadId}
          onThreadSwitch={handleThreadSwitch}
          loadThreadMessages={loadThreadMessages}
        />

        {/* Metrics */}
        <MagicalMetrics
          qualityMetrics={qualityMetrics}
          performance={performance}
          showMetrics={showMetrics}
        />
      </div>

      {/* Parent Feedback */}
      <ParentFeedback 
        sessionId={sessionId} 
        onFeedbackSubmitted={handleParentFeedbackSubmitted}
      />
    </div>
  );
}

export default App;
