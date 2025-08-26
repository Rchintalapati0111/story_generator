import React, { useState, useImperativeHandle, forwardRef } from 'react';
import { Send, ThumbsUp, ThumbsDown } from 'lucide-react';

const ChatInterface = forwardRef(({ 
  messages: initialMessages = [], 
  onSendMessage, 
  isLoading, 
  onSubmitFeedback, 
  messagesEndRef,
  sessionId,
  threadId,
  onNewMessage,
  useThreadedAPI = false
}, ref) => {
  const [messages, setMessages] = useState(initialMessages);
  const [inputValue, setInputValue] = useState('');

  // Expose methods to parent components
  useImperativeHandle(ref, () => ({
    getCurrentState: () => ({
      messages: messages,
      inputValue: inputValue
    }),
    clearMessages: () => {
      setMessages([]);
      setInputValue('');
    },
    setMessages: (newMessages) => {
      setMessages(newMessages);
    }
  }), [messages, inputValue]);

  // Update messages when initialMessages change
  React.useEffect(() => {
    if (initialMessages && initialMessages.length > 0) {
      setMessages(initialMessages);
    }
  }, [initialMessages]);

  const handleSubmit = (e) => {
    e.preventDefault();
    if (inputValue.trim() && !isLoading) {
      const message = inputValue.trim();
      
      // Add user message to local state immediately
      const userMessage = {
        id: Date.now(),
        type: 'user',
        content: message,
        timestamp: new Date()
      };
      
      setMessages(prev => [...prev, userMessage]);
      
      // Notify parent of new message
      if (onNewMessage) {
        onNewMessage(userMessage);
      }
      
      // Send to backend
      if (onSendMessage) {
        onSendMessage(message);
      }
      
      setInputValue('');
    }
  };


  const renderMessage = (message) => {
    const isUser = message.type === 'user';
    const isSystem = message.type === 'system';
    const isStory = message.isStory;
    const isError = message.isError;

    return (
      <div
        key={message.id}
        className={`flex ${isUser ? 'justify-end' : 'justify-start'} mb-4 message-enter`}
      >
        <div
          className={`max-w-[80%] rounded-2xl px-4 py-3 shadow-lg ${
            isUser
              ? 'bg-theater-primary text-white'
              : isError
              ? 'bg-red-500/20 border border-red-500/30 text-red-300'
              : isSystem
              ? 'bg-theater-accent/20 border border-theater-accent/30 text-theater-accent'
              : isStory
              ? 'bg-theater-surface border border-theater-primary/30'
              : 'bg-theater-surface border border-gray-600/30'
          }`}
        >
          {/* Message Header */}
          {!isUser && (
            <div className="flex items-center gap-2 mb-2 text-sm opacity-75">
              <span>
                {isSystem ? '🎭 Theater' : isStory ? '📖 Story Performance' : '🤖 Assistant'}
              </span>
              <span>•</span>
              <span>{message.timestamp?.toLocaleTimeString()}</span>
            </div>
          )}

          {/* Message Content */}
          <div className={isStory ? 'story-performance' : ''}>
            {isStory ? (
              <StoryMessage content={message.content} storyData={message.storyData} />
            ) : (
              <div className="prose prose-invert max-w-none">
                {message.content.split('\n').map((line, index) => (
                  <div key={index} className={line.startsWith('[') ? 'character-dialogue' : ''}>
                    {line}
                  </div>
                ))}
              </div>
            )}
          </div>


        </div>
      </div>
    );
  };

  const StoryMessage = ({ content, storyData }) => {
    console.log('🎭 StoryMessage received content:', content);
    console.log('🎭 StoryMessage received storyData:', storyData);
    
    if (!content) {
      return (
        <div className="text-center py-8">
          <div className="inline-flex items-center justify-center w-16 h-16 bg-gradient-to-br from-purple-500 to-pink-500 rounded-full mb-4 animate-pulse">
            <span className="text-2xl">🎭</span>
          </div>
          <div className="space-y-2">
            <div className="flex justify-center space-x-1">
              <div className="w-3 h-3 bg-theater-primary rounded-full animate-bounce"></div>
              <div className="w-3 h-3 bg-theater-secondary rounded-full animate-bounce" style={{animationDelay: '0.1s'}}></div>
              <div className="w-3 h-3 bg-theater-accent rounded-full animate-bounce" style={{animationDelay: '0.2s'}}></div>
            </div>
            <p className="text-lg font-medium bg-gradient-to-r from-purple-400 to-pink-400 bg-clip-text text-transparent">
              ✨ Creating your magical story... ✨
            </p>
          </div>
        </div>
      );
    }

    // Parse the content properly - split by actual newlines and clean up
    const lines = content.split(/\\n|\n/).filter(line => line.trim());
    console.log('🎭 Story lines after parsing:', lines);
    
    return (
      <div className="space-y-4 max-w-none">
        {/* Story Header */}
        {storyData && (
          <div className="bg-gradient-to-br from-purple-500/20 to-pink-500/20 backdrop-blur-sm border border-purple-300/30 rounded-2xl p-6 mb-6 shadow-lg">
            <div className="flex items-center gap-3 mb-4">
              <div className="w-10 h-10 bg-gradient-to-br from-yellow-400 to-orange-500 rounded-full flex items-center justify-center shadow-lg">
                <span className="text-xl">🏰</span>
              </div>
              <div>
                <h3 className="text-xl font-bold bg-gradient-to-r from-purple-400 to-pink-400 bg-clip-text text-transparent">
                  Your Magical Story
                </h3>
                <p className="text-sm text-gray-300 opacity-75">A tale of {storyData.themes?.join(', ')}</p>
              </div>
            </div>
            
            <div className="grid md:grid-cols-2 gap-4 text-sm">
              <div className="bg-white/5 rounded-xl p-4 border border-white/10">
                <div className="flex items-center gap-2 mb-2">
                  <span className="text-lg">📚</span>
                  <span className="font-semibold text-blue-300">Story Type</span>
                </div>
                <p className="text-gray-200 capitalize">{storyData.category?.replace('_', ' ')}</p>
              </div>
              
              <div className="bg-white/5 rounded-xl p-4 border border-white/10">
                <div className="flex items-center gap-2 mb-2">
                  <span className="text-lg">🎭</span>
                  <span className="font-semibold text-green-300">Characters</span>
                </div>
                <p className="text-gray-200">{storyData.characters?.join(', ')}</p>
              </div>
            </div>
          </div>
        )}
        
        {/* Story Content */}
        <div className="space-y-4">
          {lines.map((line, index) => {
            // Clean up the line
            const cleanLine = line.replace(/^"|"$/g, '').trim();
            
            const isNarrator = cleanLine.includes('📖 Narrator:') || cleanLine.includes('Narrator:');
            const isPrincessLily = cleanLine.includes('Princess Lily:');
            const isPrinceEthan = cleanLine.includes('Prince Ethan:');
            const isWiseOwl = cleanLine.includes('Wise Owl:');
            const isUnicorn = cleanLine.includes('Unicorn:');
            const isCharacter = !isNarrator;
            
            // Extract the actual dialogue/narration content
            let displayText = cleanLine;
            let speakerName = '';
            let emoji = '🎭';
            
            if (isNarrator) {
              displayText = cleanLine.replace(/📖 Narrator:\s*"?|Narrator:\s*"?/, '');
              speakerName = 'Narrator';
              emoji = '📖';
            } else if (isPrincessLily) {
              displayText = cleanLine.replace(/🎭 Princess Lily:\s*"?|Princess Lily:\s*"?/, '');
              speakerName = 'Princess Lily';
              emoji = '👸';
            } else if (isPrinceEthan) {
              displayText = cleanLine.replace(/🎭 Prince Ethan:\s*"?|Prince Ethan:\s*"?/, '');
              speakerName = 'Prince Ethan';
              emoji = '🤴';
            } else if (isWiseOwl) {
              displayText = cleanLine.replace(/🎭 Wise Owl:\s*"?|Wise Owl:\s*"?/, '');
              speakerName = 'Wise Owl';
              emoji = '🦉';
            } else if (isUnicorn) {
              displayText = cleanLine.replace(/🎭 Unicorn:\s*"?|Unicorn:\s*"?/, '');
              speakerName = 'Unicorn';
              emoji = '🦄';
            }
            
            // Remove trailing quotes and extra whitespace
            displayText = displayText.replace(/"\s*$/, '').trim();
            
            if (!displayText) return null;
            
            return (
              <div
                key={index}
                className={`transform transition-all duration-500 ease-out animate-in slide-in-from-left-4 ${
                  isNarrator
                    ? 'bg-gradient-to-br from-blue-500/20 to-indigo-600/20 border-l-4 border-blue-400'
                    : isCharacter
                    ? 'bg-gradient-to-br from-emerald-500/20 to-teal-600/20 border-l-4 border-emerald-400 ml-6'
                    : 'bg-gray-700/20 border-l-4 border-gray-500'
                } rounded-2xl p-6 shadow-lg backdrop-blur-sm border border-white/10 hover:scale-[1.02] hover:shadow-xl transition-all duration-300`}
                style={{animationDelay: `${index * 0.1}s`}}
              >
                {/* Speaker Header */}
                <div className="flex items-center gap-3 mb-3">
                  <div className={`w-10 h-10 rounded-full flex items-center justify-center shadow-lg ${
                    isNarrator 
                      ? 'bg-gradient-to-br from-blue-400 to-indigo-500'
                      : isPrincessLily
                      ? 'bg-gradient-to-br from-pink-400 to-purple-500'
                      : isPrinceEthan
                      ? 'bg-gradient-to-br from-blue-400 to-cyan-500'
                      : isWiseOwl
                      ? 'bg-gradient-to-br from-amber-400 to-orange-500'
                      : isUnicorn
                      ? 'bg-gradient-to-br from-purple-400 to-pink-500'
                      : 'bg-gradient-to-br from-green-400 to-emerald-500'
                  }`}>
                    <span className="text-xl">{emoji}</span>
                  </div>
                  <div>
                    <h4 className={`font-bold text-lg ${
                      isNarrator 
                        ? 'text-blue-300'
                        : isPrincessLily
                        ? 'text-pink-300'
                        : isPrinceEthan
                        ? 'text-cyan-300'
                        : isWiseOwl
                        ? 'text-amber-300'
                        : isUnicorn
                        ? 'text-purple-300'
                        : 'text-emerald-300'
                    }`}>
                      {speakerName}
                    </h4>
                    {isNarrator && (
                      <p className="text-xs text-gray-400 opacity-75">Setting the scene...</p>
                    )}
                  </div>
                </div>
                
                {/* Dialogue/Narration Content */}
                <div className={`${
                  isNarrator 
                    ? 'text-gray-100 italic leading-relaxed' 
                    : 'text-gray-100 leading-relaxed'
                } text-lg pl-2`}>
                  {isCharacter && <span className="text-gray-400 mr-2">"</span>}
                  {displayText}
                  {isCharacter && <span className="text-gray-400 ml-1">"</span>}
                </div>
                
                {/* Decorative elements for characters */}
                {isCharacter && (
                  <div className="flex justify-end mt-3">
                    <div className="flex space-x-1">
                      {[...Array(3)].map((_, i) => (
                        <div 
                          key={i}
                          className={`w-2 h-2 rounded-full ${
                            isPrincessLily ? 'bg-pink-400/50' :
                            isPrinceEthan ? 'bg-cyan-400/50' :
                            isWiseOwl ? 'bg-amber-400/50' :
                            isUnicorn ? 'bg-purple-400/50' :
                            'bg-emerald-400/50'
                          } animate-pulse`}
                          style={{animationDelay: `${i * 0.2}s`}}
                        />
                      ))}
                    </div>
                  </div>
                )}
              </div>
            );
          })}
          
          {/* Story End Decoration */}
          {lines.length > 0 && (
            <div className="text-center py-8">
              <div className="inline-flex items-center gap-2 bg-gradient-to-r from-purple-500/20 to-pink-500/20 rounded-full px-6 py-3 border border-purple-300/30 backdrop-blur-sm">
                <span className="text-2xl animate-spin-slow">✨</span>
                <span className="text-lg font-medium bg-gradient-to-r from-purple-400 to-pink-400 bg-clip-text text-transparent">
                  The End
                </span>
                <span className="text-2xl animate-spin-slow">✨</span>
              </div>
            </div>
          )}
        </div>
      </div>
    );
  };

  return (
    <div className="flex flex-col h-full bg-gradient-to-br from-white/40 to-yellow-100/40 backdrop-blur-sm rounded-3xl shadow-xl border-2 border-yellow-300/50 overflow-hidden">
      {/* Magical Header */}
      <div className="bg-gradient-to-r from-orange-400 via-pink-400 to-purple-400 p-4 shadow-lg">
        <div className="flex items-center justify-center gap-3">
          <div className="w-10 h-10 bg-white/20 rounded-full flex items-center justify-center">
            <span className="text-2xl animate-pulse">✨</span>
          </div>
          <h2 className="text-xl font-bold text-white drop-shadow">Magic Story Time!</h2>
          <div className="w-10 h-10 bg-white/20 rounded-full flex items-center justify-center">
            <span className="text-2xl animate-pulse">🎭</span>
          </div>
        </div>
      </div>

      {/* Messages Container */}
      <div className="flex-1 overflow-y-auto p-6 custom-scrollbar bg-gradient-to-b from-transparent to-white/10">
        <div className="max-w-none space-y-6">
          {messages.map(renderMessage)}
          
          {/* Loading Indicator */}
          {isLoading && (
            <div className="flex justify-start mb-4">
              <div className="bg-gradient-to-br from-purple-500/20 to-pink-500/20 backdrop-blur-sm border border-purple-300/30 rounded-2xl px-6 py-4 shadow-lg">
                <div className="flex items-center gap-3">
                  <div className="w-8 h-8 bg-gradient-to-br from-purple-400 to-pink-400 rounded-full flex items-center justify-center animate-pulse">
                    <span className="text-lg">🎭</span>
                  </div>
                  <div className="space-y-2">
                    <div className="flex space-x-1">
                      <div className="w-3 h-3 bg-purple-400 rounded-full animate-bounce"></div>
                      <div className="w-3 h-3 bg-pink-400 rounded-full animate-bounce" style={{animationDelay: '0.1s'}}></div>
                      <div className="w-3 h-3 bg-purple-400 rounded-full animate-bounce" style={{animationDelay: '0.2s'}}></div>
                    </div>
                    <p className="text-sm font-medium bg-gradient-to-r from-purple-400 to-pink-400 bg-clip-text text-transparent">
                      Creating magic...
                    </p>
                  </div>
                </div>
              </div>
            </div>
          )}
          
          <div ref={messagesEndRef} />
        </div>
      </div>

      {/* Input Form */}
      <form onSubmit={handleSubmit} className="p-6 border-t border-gradient-to-r from-purple-500/20 to-pink-500/20 backdrop-blur-sm">
        <div className="flex gap-3">
          <input
            type="text"
            value={inputValue}
            onChange={(e) => setInputValue(e.target.value)}
            placeholder="✨ What magical story would you like to hear? Ask for adventures, friendship tales, or anything your heart desires!"
            className="flex-1 bg-gradient-to-br from-purple-900/30 to-pink-900/30 border border-purple-400/30 rounded-2xl px-6 py-4 focus:outline-none focus:border-purple-400 focus:ring-2 focus:ring-purple-400/20 transition-all duration-300 placeholder-gray-400 text-lg"
            disabled={isLoading}
          />
          <button
            type="submit"
            disabled={!inputValue.trim() || isLoading}
            className="bg-gradient-to-br from-purple-500 to-pink-500 hover:from-purple-600 hover:to-pink-600 disabled:from-gray-600 disabled:to-gray-700 disabled:cursor-not-allowed text-white rounded-2xl px-6 py-4 transition-all duration-300 shadow-lg hover:shadow-purple-500/25 hover:scale-105 transform"
          >
            <Send size={20} />
          </button>
        </div>
        
        {/* Quick Action Buttons */}
        <div className="flex flex-wrap gap-2 mt-4">
          <button
            type="button"
            onClick={() => onSendMessage("Tell me an adventure story")}
            disabled={isLoading}
            className="text-sm bg-gradient-to-r from-blue-500/20 to-cyan-500/20 text-cyan-300 hover:from-blue-500/30 hover:to-cyan-500/30 disabled:opacity-50 px-4 py-2 rounded-full transition-all duration-300 border border-cyan-400/30 hover:border-cyan-400/50 hover:scale-105 transform"
          >
            🗺️ Adventure Story
          </button>
          <button
            type="button"
            onClick={() => onSendMessage("Tell me a friendship story")}
            disabled={isLoading}
            className="text-sm bg-gradient-to-r from-green-500/20 to-emerald-500/20 text-emerald-300 hover:from-green-500/30 hover:to-emerald-500/30 disabled:opacity-50 px-4 py-2 rounded-full transition-all duration-300 border border-emerald-400/30 hover:border-emerald-400/50 hover:scale-105 transform"
          >
            👫 Friendship Tale
          </button>
          <button
            type="button"
            onClick={() => onSendMessage("Tell me a magical fairy tale")}
            disabled={isLoading}
            className="text-sm bg-gradient-to-r from-purple-500/20 to-pink-500/20 text-pink-300 hover:from-purple-500/30 hover:to-pink-500/30 disabled:opacity-50 px-4 py-2 rounded-full transition-all duration-300 border border-pink-400/30 hover:border-pink-400/50 hover:scale-105 transform"
          >
            🧚‍♀️ Fairy Tale
          </button>
          <button
            type="button"
            onClick={() => onSendMessage("Continue the story")}
            disabled={isLoading}
            className="text-sm bg-gradient-to-r from-orange-500/20 to-yellow-500/20 text-yellow-300 hover:from-orange-500/30 hover:to-yellow-500/30 disabled:opacity-50 px-4 py-2 rounded-full transition-all duration-300 border border-yellow-400/30 hover:border-yellow-400/50 hover:scale-105 transform"
          >
            📖 Continue Story
          </button>
        </div>
      </form>


    </div>
  );
});

export default ChatInterface;
