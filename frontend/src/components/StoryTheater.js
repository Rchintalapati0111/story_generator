import React, { useState, useRef, forwardRef, useImperativeHandle } from 'react';
import { Send, Sparkles, Heart, Star, Wand2, Zap, Flame, Crown, User, Rocket, Castle, Shield, Moon, Play, Pause, ChevronDown, Scale, CheckCircle2, AlertTriangle, X, Volume2, MessageSquarePlus, ThumbsUp } from 'lucide-react';
import ThreadSidebar from './ThreadSidebar';

const StoryTheater = forwardRef(({ 
  messages, 
  newMessage, 
  setNewMessage, 
  sendMessage, 
  isLoading, 
  messagesEndRef, 
  submitFeedback, 
  sessionId,
  showThreads = false,
  onThreadToggle,
  soundEnabled = true,
  currentThreadId,
  onThreadSwitch,
  loadThreadMessages
}, ref) => {
  const [playingAudio, setPlayingAudio] = useState(null);
  const [expandedJudge, setExpandedJudge] = useState({});
  const [isAutoPlaying, setIsAutoPlaying] = useState(false);
  const [currentPlayingMessage, setCurrentPlayingMessage] = useState(null);
  const [currentSegmentIndex, setCurrentSegmentIndex] = useState(0);
  const [isThreadSidebarCollapsed, setIsThreadSidebarCollapsed] = useState(false);
  const [lovedStories, setLovedStories] = useState(new Set());
  const autoPlayRef = useRef(null);

  const quickStoryPrompts = [
    { text: 'Epic space adventure', color: 'from-blue-600 to-purple-700', icon: Rocket },
    { text: 'Medieval fantasy quest', color: 'from-amber-600 to-red-700', icon: Castle },
    { text: 'Superhero origin story', color: 'from-cyan-600 to-blue-700', icon: Shield },
    { text: 'Magical bedtime tale', color: 'from-indigo-600 to-purple-700', icon: Moon },
  ];

  const handleThreadSwitch = (threadId) => {
    if (onThreadSwitch) {
      onThreadSwitch(threadId);
    }
  };

  // Expose playAllAudio function to parent component
  useImperativeHandle(ref, () => ({
    playAllAudio: playAllAudio
  }));

  const handleToggleThreadSidebar = () => {
    setIsThreadSidebarCollapsed(!isThreadSidebarCollapsed);
  };

  const handleToggleLoveStory = (messageId) => {
    setLovedStories(prev => {
      const newSet = new Set(prev);
      if (newSet.has(messageId)) {
        newSet.delete(messageId);
      } else {
        newSet.add(messageId);
        
        // Submit feedback when loving a story
        if (submitFeedback) {
          submitFeedback({
            story_id: messageId,
            director_guidance: "User loved this story",
            rating: 5,
            user_action: "love_story",
            feedback_text: "Love this story!"
          });
        }
      }
      return newSet;
    });
  };

  const parseStoryContent = (content) => {
    if (!content) return [];
    
    // Clean up the content - remove escape characters and fix formatting
    let cleanContent = content
      .replace(/\\n/g, '\n')  // Replace \n with actual newlines
      .replace(/\\"/g, '"')   // Replace \" with actual quotes
      .replace(/"\n/g, '\n')  // Remove quotes at end of lines
      .replace(/^"/g, '')     // Remove quote at start
      .replace(/"$/g, '');    // Remove quote at end
    
    const lines = cleanContent.split('\n').filter(line => line.trim());
    const segments = [];
    
    for (const line of lines) {
      const trimmedLine = line.trim();
      if (!trimmedLine) continue;
      
      // Skip dashes, separators, safety warnings and other meta messages
      if (trimmedLine.startsWith('---') || 
          trimmedLine === '---' ||
          trimmedLine.startsWith('----') ||
          trimmedLine.includes('⚠️') || 
          trimmedLine.includes('safe, age-appropriate') ||
          trimmedLine.match(/^-{3,}$/)) {
        continue;
      }
      
      // Parse different types of story content
      if (trimmedLine.startsWith('📖 Narrator:')) {
        const text = trimmedLine.replace('📖 Narrator:', '').trim().replace(/^"/, '').replace(/"$/, '');
        if (text) segments.push({ type: 'narrator', text });
      } else if (trimmedLine.startsWith('🎭')) {
        // Extract character name and dialogue
        const match = trimmedLine.match(/🎭\s*([^:]+):\s*"?([^"]*)"?/);
        if (match) {
          const character = match[1].trim();
          const dialogue = match[2].trim();
          if (dialogue) segments.push({ type: 'character', character, text: dialogue });
        }
      } else if (trimmedLine.startsWith('"') && trimmedLine.endsWith('"')) {
        // Direct dialogue
        const text = trimmedLine.replace(/^"/, '').replace(/"$/, '');
        if (text) segments.push({ type: 'dialogue', text });
      } else {
        // Regular narrative text - skip if it's just dashes or formatting
        if (trimmedLine.match(/^[-=_*]{3,}$/)) continue;
        
        const text = trimmedLine.replace(/^"/, '').replace(/"$/, '');
        if (text && text.length > 2) { // Only add meaningful content
          segments.push({ type: 'story', text });
        }
      }
    }
    
    return segments;
  };

  const playAudio = (audioData, segmentId) => {
    if (!soundEnabled || !audioData) return; // Check if sound is enabled
    
    if (playingAudio) {
      playingAudio.pause();
      setPlayingAudio(null);
    }

    if (audioData) {
      try {
        // Create blob from base64 data
        const binaryString = atob(audioData);
        const bytes = new Uint8Array(binaryString.length);
        for (let i = 0; i < binaryString.length; i++) {
          bytes[i] = binaryString.charCodeAt(i);
        }
        const blob = new Blob([bytes], { type: 'audio/wav' });
        const audioUrl = URL.createObjectURL(blob);
        
        const audio = new Audio(audioUrl);
        audio.onended = () => {
          setPlayingAudio(null);
          URL.revokeObjectURL(audioUrl); // Clean up
        };
        audio.play().catch(e => console.log("Audio playback failed:", e));
        setPlayingAudio(audio);
      } catch (e) {
        console.log("Audio decoding failed:", e);
      }
    }
  };

  const playAllAudio = (message) => {
    if (!soundEnabled) {
      return;
    }
    
    if (isAutoPlaying) {
      // Stop auto-play
      if (playingAudio) {
        playingAudio.pause();
        setPlayingAudio(null);
      }
      setIsAutoPlaying(false);
      setCurrentPlayingMessage(null);
      setCurrentSegmentIndex(0);
      autoPlayRef.current = null;
      return;
    }

    if (!message.audioDataList || message.audioDataList.length === 0) {
      return;
    }

    // Parse story content to get actual segments (filtering out dashes)
    const actualSegments = parseStoryContent(message.content);

    // Ensure we have matching audio for segments
    if (actualSegments.length === 0) {
      return;
    }

    setIsAutoPlaying(true);
    setCurrentPlayingMessage(message.id);
    setCurrentSegmentIndex(0);
    autoPlayRef.current = { messageId: message.id, isPlaying: true };
    playSegmentByIndex(message, 0, messages);
  };

  const playSegmentByIndex = (message, segmentIndex, messagesArray = []) => {
    if (!soundEnabled) {
      // If sound is disabled, stop auto-playing
      setIsAutoPlaying(false);
      setCurrentPlayingMessage(null);
      setCurrentSegmentIndex(0);
      autoPlayRef.current = null;
      return;
    }
    
    // Parse the actual story segments (filtered)
    const actualSegments = parseStoryContent(message.content);
    
    if (!message.audioDataList || segmentIndex >= message.audioDataList.length || segmentIndex >= actualSegments.length) {
      // Finished playing all segments
      setIsAutoPlaying(false);
      setCurrentPlayingMessage(null);
      setCurrentSegmentIndex(0);
      autoPlayRef.current = null;
      return;
    }

    const audioData = message.audioDataList[segmentIndex];
    if (audioData) {
      try {
        const binaryString = atob(audioData);
        const bytes = new Uint8Array(binaryString.length);
        for (let i = 0; i < binaryString.length; i++) {
          bytes[i] = binaryString.charCodeAt(i);
        }
        const blob = new Blob([bytes], { type: 'audio/wav' });
        const audioUrl = URL.createObjectURL(blob);
        
        const audio = new Audio(audioUrl);
        
        // Set highlighting when audio starts playing, not before
        audio.onplay = () => {
          setCurrentSegmentIndex(segmentIndex);
        };
        
        audio.onended = () => {
          setPlayingAudio(null);
          URL.revokeObjectURL(audioUrl);
          
          // Check if we should continue auto-playing using the ref
          if (autoPlayRef.current && autoPlayRef.current.isPlaying && autoPlayRef.current.messageId === message.id) {
            setTimeout(() => {
              const nextIndex = segmentIndex + 1;
              // Get fresh message data from messages array to check for new segments
              const currentMessage = messagesArray.find(msg => msg.id === message.id) || messages.find(msg => msg.id === message.id);
              const currentAudioCount = currentMessage?.audioDataList?.length || message.audioDataList.length;
              const currentSegments = parseStoryContent(currentMessage?.content || message.content);
              
              if (nextIndex < currentAudioCount && nextIndex < currentSegments.length) {
                playSegmentByIndex(currentMessage || message, nextIndex, messagesArray);
              } else {
                // Finished all available segments
                setIsAutoPlaying(false);
                setCurrentPlayingMessage(null);
                setCurrentSegmentIndex(0);
                autoPlayRef.current = null;
              }
            }, 500); // Small pause between segments
          }
        };
        
        audio.play().catch(e => {
          // Try next segment on error if still auto-playing
          if (autoPlayRef.current && autoPlayRef.current.isPlaying && autoPlayRef.current.messageId === message.id) {
            setTimeout(() => {
              const nextIndex = segmentIndex + 1;
              // Get fresh message data to check for new segments
              const currentMessage = messagesArray.find(msg => msg.id === message.id) || messages.find(msg => msg.id === message.id);
              const currentAudioCount = currentMessage?.audioDataList?.length || message.audioDataList.length;
              const currentSegments = parseStoryContent(currentMessage?.content || message.content);
              
              if (nextIndex < currentAudioCount && nextIndex < currentSegments.length) {
                playSegmentByIndex(currentMessage || message, nextIndex, messagesArray);
              } else {
                setIsAutoPlaying(false);
                setCurrentPlayingMessage(null);
                setCurrentSegmentIndex(0);
                autoPlayRef.current = null;
              }
            }, 100);
          }
        });
        
        setPlayingAudio(audio);
      } catch (e) {
        // Try next segment on error if still auto-playing
        if (autoPlayRef.current && autoPlayRef.current.isPlaying && autoPlayRef.current.messageId === message.id) {
          setTimeout(() => {
            const nextIndex = segmentIndex + 1;
            // Get fresh message data to check for new segments
            const currentMessage = messages.find(msg => msg.id === message.id);
            const currentAudioCount = currentMessage?.audioDataList?.length || message.audioDataList.length;
            const currentSegments = parseStoryContent(currentMessage?.content || message.content);
            
            if (nextIndex < currentAudioCount && nextIndex < currentSegments.length) {
              playSegmentByIndex(currentMessage || message, nextIndex);
            } else {
              setIsAutoPlaying(false);
              setCurrentPlayingMessage(null);
              setCurrentSegmentIndex(0);
              autoPlayRef.current = null;
            }
          }, 100);
        }
      }
    } else {
      // No audio data, skip to next if still auto-playing
      if (autoPlayRef.current && autoPlayRef.current.isPlaying && autoPlayRef.current.messageId === message.id) {
        setTimeout(() => {
          const nextIndex = segmentIndex + 1;
          // Get fresh message data to check for new segments
          const currentMessage = messagesArray.find(msg => msg.id === message.id) || messages.find(msg => msg.id === message.id);
          const currentAudioCount = currentMessage?.audioDataList?.length || message.audioDataList.length;
          const currentSegments = parseStoryContent(currentMessage?.content || message.content);
          
          if (nextIndex < currentAudioCount && nextIndex < currentSegments.length) {
            playSegmentByIndex(currentMessage || message, nextIndex, messagesArray);
          } else {
            setIsAutoPlaying(false);
            setCurrentPlayingMessage(null);
            setCurrentSegmentIndex(0);
            autoPlayRef.current = null;
          }
        }, 100);
      }
    }
  };

  const StoryBubble = ({ message, index }) => {
    if (message.sender === 'user') {
      return (
        <div key={index} className="flex justify-end mb-6 animate-in slide-in-from-right duration-300">
          <div className="max-w-2xl flex items-start gap-3">
            <div className="bg-white/10 backdrop-blur-xl text-white px-4 py-3 rounded-2xl shadow-lg border border-white/20 relative order-2">
              <div className="relative z-10">
                <p className="text-base leading-relaxed">{message.content}</p>
              </div>
            </div>
            {/* User Avatar */}
            <div className="w-8 h-8 bg-gradient-to-br from-emerald-400 to-blue-500 rounded-full flex items-center justify-center shadow-lg order-3 mt-1">
              <User className="w-4 h-4 text-white" />
            </div>
          </div>
        </div>
      );
    }

    const storySegments = parseStoryContent(message.content);
    
    return (
      <div key={index} className="flex justify-start mb-6 animate-in slide-in-from-left duration-300">
        <div className="max-w-none w-full">
          {/* Main Story Content */}
          <div className="flex items-start gap-3 mb-4">
            {/* AI Avatar */}
            <div className="w-8 h-8 bg-gradient-to-br from-purple-500 to-blue-500 rounded-full flex items-center justify-center shadow-lg mt-1 flex-shrink-0">
              <Sparkles className="w-4 h-4 text-white" />
            </div>
            
            <div className="flex-1 min-w-0">
            {/* AI Name Label with Auto-Play Button */}
            <div className="mb-2 flex items-center justify-between">
              <span className="font-semibold text-white text-sm">AI Storyteller</span>
              {message.audioDataList && message.audioDataList.length > 0 && (
                <button
                  onClick={() => playAllAudio(message)}
                  className={`flex items-center gap-1 px-2 py-1 rounded-lg text-xs font-medium transition-all duration-200 ${
                    isAutoPlaying && currentPlayingMessage === message.id
                      ? 'bg-red-500/20 text-red-300 hover:bg-red-500/30'
                      : 'bg-blue-500/20 text-blue-300 hover:bg-blue-500/30'
                  }`}
                  title={isAutoPlaying && currentPlayingMessage === message.id ? 'Stop Audio' : 'Play All Audio'}
                >
                  {isAutoPlaying && currentPlayingMessage === message.id ? (
                    <>
                      <Pause className="w-3 h-3" />
                      <span>Stop</span>
                    </>
                  ) : (
                    <>
                      <Volume2 className="w-3 h-3" />
                      <span>Play All</span>
                    </>
                  )}
                </button>
              )}
            </div>
            
            {/* Story Content - Clean Line by Line */}
            <div className="space-y-4 text-gray-100">
              {storySegments.map((segment, segIndex) => (
                <div key={segIndex} className={`animate-in fade-in duration-200 group ${
                  isAutoPlaying && currentPlayingMessage === message.id && currentSegmentIndex === segIndex 
                    ? 'bg-blue-500/10 rounded-lg p-2 border border-blue-500/20' 
                    : ''
                }`} style={{ animationDelay: `${segIndex * 0.02}s` }}>
                  {segment.type === 'narrator' && (
                    <div className="flex items-start gap-3">
                      <p className="text-base leading-relaxed text-gray-200 italic flex-1">
                        {segment.text}
                      </p>
                      {message.audioDataList && message.audioDataList[segIndex] && (
                        <button
                          onClick={() => playAudio(message.audioDataList[segIndex], `${message.id}-${segIndex}`)}
                          className="opacity-0 group-hover:opacity-100 transition-opacity p-1 rounded-full bg-blue-500/20 hover:bg-blue-500/30 text-blue-300 hover:text-blue-200"
                          title="Play narration"
                        >
                          <Play className="w-4 h-4" />
                        </button>
                      )}
                    </div>
                  )}
                  
                  {segment.type === 'character' && (
                    <div className="flex items-start gap-3">
                      <p className="text-base leading-relaxed text-white flex-1">
                        <span className="font-semibold text-blue-300">{segment.character}:</span>{' '}
                        "{segment.text}"
                      </p>
                      {message.audioDataList && message.audioDataList[segIndex] && (
                        <button
                          onClick={() => playAudio(message.audioDataList[segIndex], `${message.id}-${segIndex}`)}
                          className={`${
                            currentPlayingMessage === message.id && currentSegmentIndex === segIndex
                              ? 'opacity-100 bg-purple-500/40 text-purple-200'
                              : 'opacity-0 group-hover:opacity-100'
                          } transition-opacity p-1 rounded-full bg-purple-500/20 hover:bg-purple-500/30 text-purple-300 hover:text-purple-200`}
                          title="Play dialogue"
                        >
                          <Play className="w-4 h-4" />
                        </button>
                      )}
                    </div>
                  )}
                  
                  {segment.type === 'dialogue' && (
                    <div className="flex items-start gap-3">
                      <p className="text-base leading-relaxed text-emerald-200 italic flex-1">
                        "{segment.text}"
                      </p>
                      {message.audioDataList && message.audioDataList[segIndex] && (
                        <button
                          onClick={() => playAudio(message.audioDataList[segIndex], `${message.id}-${segIndex}`)}
                          className={`${
                            currentPlayingMessage === message.id && currentSegmentIndex === segIndex
                              ? 'opacity-100 bg-emerald-500/40 text-emerald-200'
                              : 'opacity-0 group-hover:opacity-100'
                          } transition-opacity p-1 rounded-full bg-emerald-500/20 hover:bg-emerald-500/30 text-emerald-300 hover:text-emerald-200`}
                          title="Play dialogue"
                        >
                          <Play className="w-4 h-4" />
                        </button>
                      )}
                    </div>
                  )}
                  
                  {segment.type === 'story' && (
                    <div className="flex items-start gap-3">
                      <p className="text-base leading-relaxed text-gray-200 flex-1">
                        {segment.text}
                      </p>
                      {message.audioDataList && message.audioDataList[segIndex] && (
                        <button
                          onClick={() => playAudio(message.audioDataList[segIndex], `${message.id}-${segIndex}`)}
                          className={`${
                            currentPlayingMessage === message.id && currentSegmentIndex === segIndex
                              ? 'opacity-100 bg-gray-500/40 text-gray-200'
                              : 'opacity-0 group-hover:opacity-100'
                          } transition-opacity p-1 rounded-full bg-gray-500/20 hover:bg-gray-500/30 text-gray-300 hover:text-gray-200`}
                          title="Play narration"
                        >
                          <Play className="w-4 h-4" />
                        </button>
                      )}
                    </div>
                  )}
                </div>
              ))}
            </div>
            
            {/* Feedback section - Right-aligned with better styling */}
            {submitFeedback && storySegments.length > 0 && (
              <div className="mt-6 pt-4 border-t border-gray-700/50">
                <div className="flex justify-end">
                  <div className="flex items-center gap-3">
                    {/* Love Story Button */}
                    <button
                      onClick={() => handleToggleLoveStory(message.id || 'story')}
                      className={`flex items-center gap-2 px-3 py-2 rounded-lg text-xs font-medium transition-all duration-200 ${
                        lovedStories.has(message.id || 'story')
                          ? 'bg-pink-500/20 text-pink-400 hover:bg-pink-500/30 border border-pink-500/30' 
                          : 'bg-gray-700/30 text-gray-400 hover:bg-gray-600/40 hover:text-white border border-gray-600/30'
                      }`}
                    >
                      <Heart 
                        className={`w-4 h-4 ${
                          lovedStories.has(message.id || 'story') 
                            ? 'fill-current' 
                            : ''
                        }`} 
                      />
                      {lovedStories.has(message.id || 'story') ? 'Loved!' : 'Love Story'}
                    </button>
                  </div>
                </div>
                
                {/* LLM as a Judge Dropdown - Also right-aligned */}
                {message.judgeData && (
                  <div className="flex justify-end mt-3">
                    <div className="relative">
                      <button
                        onClick={() => setExpandedJudge(prev => ({ ...prev, [message.id]: !prev[message.id] }))}
                        className="flex items-center gap-2 px-3 py-2 text-xs text-gray-400 hover:text-white transition-colors bg-slate-800/30 hover:bg-slate-700/50 rounded-lg border border-slate-600/30 hover:border-slate-500/50"
                      >
                        <Scale className="w-3 h-3" />
                        <span>AI Judge Analysis</span>
                        <ChevronDown className={`w-3 h-3 transition-transform duration-200 ${expandedJudge[message.id] ? 'rotate-180' : ''}`} />
                      </button>
                      
                      {expandedJudge[message.id] && (
                        <div className="fixed bottom-4 left-4 w-80 max-h-[70vh] overflow-y-auto backdrop-blur-xl bg-slate-900/95 border border-slate-700 rounded-xl shadow-2xl z-[100] animate-dropdown-up">
                          <div className="p-4 border-b border-slate-700 flex items-center justify-between">
                            <div className="flex items-center gap-2">
                              <Scale className="w-4 h-4 text-blue-400" />
                              <h3 className="font-bold text-white text-sm">Quality Assessment</h3>
                            </div>
                            <button 
                              onClick={() => setExpandedJudge(prev => ({ ...prev, [message.id]: false }))}
                              className="p-1 hover:bg-slate-800 rounded-lg transition-colors"
                            >
                              <X className="w-3 h-3 text-slate-400 hover:text-white" />
                            </button>
                          </div>
                          <div className="px-4 pb-2">
                            <div className="flex items-center gap-2 text-xs">
                              <CheckCircle2 className="w-3 h-3 text-green-400" />
                              <span className="text-green-300">Overall Score: {message.judgeData.overall_score}/10</span>
                            </div>
                          </div>
                          
                          <div className="p-4 space-y-3 text-xs">
                            <div className="grid grid-cols-2 gap-3">
                              <div>
                                <h4 className="font-medium text-slate-300 mb-1">Creativity</h4>
                                <div className="flex items-center gap-1">
                                  <div className="w-12 bg-slate-700 rounded-full h-1.5">
                                    <div className="bg-gradient-to-r from-green-500 to-emerald-400 h-1.5 rounded-full" style={{width: `${(message.judgeData.creativity_score / 10) * 100}%`}}></div>
                                  </div>
                                  <span className="text-green-400 font-medium">{message.judgeData.creativity_score}/10</span>
                                </div>
                              </div>
                              <div>
                                <h4 className="font-medium text-slate-300 mb-1">Age Appropriate</h4>
                                <div className="flex items-center gap-1">
                                  <div className="w-12 bg-slate-700 rounded-full h-1.5">
                                    <div className="bg-gradient-to-r from-green-500 to-emerald-400 h-1.5 rounded-full" style={{width: `${(message.judgeData.age_appropriateness / 10) * 100}%`}}></div>
                                  </div>
                                  <span className="text-green-400 font-medium">{message.judgeData.age_appropriateness}/10</span>
                                </div>
                              </div>
                              <div>
                                <h4 className="font-medium text-slate-300 mb-1">Engagement</h4>
                                <div className="flex items-center gap-1">
                                  <div className="w-12 bg-slate-700 rounded-full h-1.5">
                                    <div className="bg-gradient-to-r from-blue-500 to-cyan-400 h-1.5 rounded-full" style={{width: `${(message.judgeData.engagement_score / 10) * 100}%`}}></div>
                                  </div>
                                  <span className="text-blue-400 font-medium">{message.judgeData.engagement_score}/10</span>
                                </div>
                              </div>
                              <div>
                                <h4 className="font-medium text-slate-300 mb-1">Educational</h4>
                                <div className="flex items-center gap-1">
                                  <div className="w-12 bg-slate-700 rounded-full h-1.5">
                                    <div className="bg-gradient-to-r from-purple-500 to-indigo-400 h-1.5 rounded-full" style={{width: `${(message.judgeData.educational_value / 10) * 100}%`}}></div>
                                  </div>
                                  <span className="text-purple-400 font-medium">{message.judgeData.educational_value}/10</span>
                                </div>
                              </div>
                            </div>
                            
                            <div>
                              <h4 className="font-medium text-slate-300 mb-2">Assessment Summary</h4>
                              <div className="space-y-1 text-slate-400">
                                {message.judgeData.strengths && message.judgeData.strengths.map((strength, idx) => (
                                  <div key={idx} className="flex items-start gap-2">
                                    <CheckCircle2 className="w-3 h-3 text-green-400 mt-0.5 flex-shrink-0" />
                                    <span>{strength}</span>
                                  </div>
                                ))}
                                {message.judgeData.improvements && message.judgeData.improvements.map((improvement, idx) => (
                                  <div key={idx} className="flex items-start gap-2">
                                    <AlertTriangle className="w-3 h-3 text-yellow-400 mt-0.5 flex-shrink-0" />
                                    <span>{improvement}</span>
                                  </div>
                                ))}
                              </div>
                            </div>
                            
                            <div>
                              <h4 className="font-medium text-slate-300 mb-2">Technical Analysis</h4>
                              <div className="bg-slate-800/50 rounded-lg p-3 font-mono text-xs text-slate-400">
                                <div>Story Structure: {message.judgeData.story_structure}/10</div>
                                <div>Content Safety: ✓ Approved</div>
                                <div>Voice Synthesis: ✓ Complete</div>
                                <div>Overall Score: {message.judgeData.overall_score}/10</div>
                              </div>
                            </div>
                          </div>
                        </div>
                      )}
                    </div>
                  </div>
                )}
              </div>
            )}
            </div>
          </div>
        </div>
      </div>
    );
  };

  return (
    <div className="flex-1 flex min-h-0">
      {/* Thread Sidebar */}
      {showThreads && (
        <ThreadSidebar
          sessionId={sessionId}
          currentThreadId={currentThreadId}
          onThreadSwitch={handleThreadSwitch}
          isCollapsed={isThreadSidebarCollapsed}
          onToggleCollapse={handleToggleThreadSidebar}
        />
      )}
      
      {/* Main Chat Area */}
      <div className="flex-1 flex flex-col bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900 min-h-0">
        {/* Compact Story Starters - Only show when no messages */}
        {messages.length === 0 && (
          <div className="px-4 py-3 bg-black/10 backdrop-blur-xl border-b border-white/5">
            <div className="max-w-4xl mx-auto">
              <div className="flex items-center gap-4 overflow-x-auto scrollbar-hide">
                <span className="text-sm text-gray-400 whitespace-nowrap flex items-center gap-2">
                  <Wand2 className="w-4 h-4" />
                  Try:
                </span>
                {quickStoryPrompts.map((prompt, index) => {
                  const IconComponent = prompt.icon;
                  return (
                    <button
                      key={index}
                      onClick={() => setNewMessage(prompt.text)}
                      className="flex items-center gap-2 px-3 py-2 bg-white/5 hover:bg-white/10 rounded-lg text-sm text-gray-300 hover:text-white transition-all duration-200 whitespace-nowrap border border-white/10 hover:border-white/20"
                    >
                      <IconComponent className="w-4 h-4" />
                      <span>{prompt.text}</span>
                    </button>
                  );
                })}
              </div>
            </div>
          </div>
        )}
      
      {/* Story Display Area - Full Width ChatGPT Style */}
      <div className="flex-1 overflow-y-auto">
        <div className="max-w-4xl mx-auto px-4 py-6 space-y-8">
          {messages.length === 0 ? (
            <div className="text-center py-16">
              <div className="relative mb-6">
                <div className="text-6xl mb-4">🎭</div>
                <div className="absolute top-0 left-1/2 transform -translate-x-1/2 -translate-y-2">
                  <Sparkles className="w-6 h-6 text-purple-400 animate-pulse" />
                </div>
              </div>
              <h2 className="text-4xl font-bold bg-gradient-to-r from-purple-300 via-blue-300 to-cyan-300 bg-clip-text text-transparent mb-4">
                Let's Create Something Amazing
              </h2>
              <p className="text-lg text-gray-400 mb-6 max-w-md mx-auto leading-relaxed">
                Share your story idea and watch AI bring it to life with characters, dialogue, and adventure!
              </p>
              <div className="flex justify-center gap-1">
                {[...Array(3)].map((_, i) => (
                  <div key={i} className={`w-2 h-2 rounded-full animate-pulse bg-gradient-to-r from-purple-400 to-blue-400`} style={{ animationDelay: `${i * 0.2}s` }}></div>
                ))}
              </div>
            </div>
          ) : (
            <>
              {messages
                .filter(message => message.content && message.content.trim() !== '') // Filter out empty messages
                .map((message, index) => (
                  <StoryBubble key={index} message={message} index={index} />
                ))}
              <div ref={messagesEndRef} />
            </>
          )}
          
          {isLoading && (
            <div className="flex justify-start mb-6">
              <div className="flex items-start gap-3">
                <div className="w-8 h-8 bg-gradient-to-br from-purple-500 to-blue-500 rounded-full flex items-center justify-center shadow-lg mt-1 flex-shrink-0">
                  <Sparkles className="w-4 h-4 text-white animate-spin" />
                </div>
                <div className="flex-1 min-w-0">
                  <div className="mb-2">
                    <span className="font-semibold text-white text-sm">AI Storyteller</span>
                  </div>
                  <div className="flex gap-1 mt-2">
                    {[...Array(3)].map((_, i) => (
                      <div key={i} className="w-2 h-2 bg-gradient-to-r from-purple-400 to-blue-400 rounded-full animate-bounce" style={{ animationDelay: `${i * 0.1}s` }}></div>
                    ))}
                  </div>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
      
        {/* Input Area - Clean Modern Design */}
        <div className="p-4 bg-black/20 backdrop-blur-xl border-t border-white/10">
          <div className="max-w-4xl mx-auto flex gap-3">
            <div className="flex-1 relative">
              <input
                type="text"
                value={newMessage}
                onChange={(e) => setNewMessage(e.target.value)}
                onKeyPress={(e) => e.key === 'Enter' && sendMessage()}
                placeholder="What story should we create together? ✨"
                className="w-full px-4 py-3 text-base rounded-xl border border-white/20 focus:border-purple-400 focus:outline-none bg-white/10 backdrop-blur-lg text-white placeholder-gray-400 shadow-lg transition-all duration-200"
              />
            </div>
            <button
              onClick={sendMessage}
              disabled={!newMessage.trim() || isLoading}
              className="px-6 py-3 bg-gradient-to-r from-purple-500 to-blue-500 text-white font-semibold rounded-xl shadow-lg hover:shadow-xl transform hover:scale-105 transition-all duration-200 disabled:opacity-50 disabled:scale-100 disabled:hover:shadow-lg border border-white/20 backdrop-blur-lg relative overflow-hidden group"
            >
              <div className="absolute inset-0 bg-white/10 opacity-0 group-hover:opacity-100 transition-opacity duration-200"></div>
              <div className="relative z-10 flex items-center gap-2">
                <Send className="w-4 h-4" />
                <span>Create</span>
              </div>
            </button>
          </div>
        </div>
      </div>
    </div>
  );
});

export default StoryTheater;
