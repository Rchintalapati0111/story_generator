import React, { useState, useEffect, useRef } from 'react';
import { Menu, X } from 'lucide-react';
import ChatInterface from './ChatInterface';
import ThreadList from './ThreadList';

const ThreadedChatInterface = ({ 
  sessionId, 
  voiceEnabled, 
  includeMetrics, 
  onVoiceToggle, 
  onMetricsToggle,
  onSafetyChange,
  onPerformanceUpdate 
}) => {
  const [currentThreadId, setCurrentThreadId] = useState('default');
  const [showSidebar, setShowSidebar] = useState(true);
  const [threadHistory, setThreadHistory] = useState({});
  const chatRef = useRef();

  // Load thread data from localStorage
  useEffect(() => {
    const savedThreadId = localStorage.getItem(`currentThread_${sessionId}`);
    const savedHistory = localStorage.getItem(`threadHistory_${sessionId}`);
    
    if (savedThreadId) {
      setCurrentThreadId(savedThreadId);
    }
    
    if (savedHistory) {
      try {
        setThreadHistory(JSON.parse(savedHistory));
      } catch (error) {
        console.error('Error parsing thread history:', error);
      }
    }
  }, [sessionId]);

  // Save current thread to localStorage
  useEffect(() => {
    localStorage.setItem(`currentThread_${sessionId}`, currentThreadId);
  }, [sessionId, currentThreadId]);

  // Save thread history to localStorage
  useEffect(() => {
    localStorage.setItem(`threadHistory_${sessionId}`, JSON.stringify(threadHistory));
  }, [sessionId, threadHistory]);

  const handleThreadSwitch = (threadId) => {
    // Save current thread's state before switching
    if (chatRef.current && currentThreadId) {
      const currentState = chatRef.current.getCurrentState();
      setThreadHistory(prev => ({
        ...prev,
        [currentThreadId]: currentState
      }));
    }

    setCurrentThreadId(threadId);
    
    // Clear the chat interface to load new thread
    if (chatRef.current) {
      chatRef.current.clearMessages();
    }
  };

  const handleThreadCreate = (newThreadId) => {
    handleThreadSwitch(newThreadId);
  };

  const handleThreadDelete = (deletedThreadId) => {
    // Remove deleted thread from history
    setThreadHistory(prev => {
      const newHistory = { ...prev };
      delete newHistory[deletedThreadId];
      return newHistory;
    });

    // If we deleted the current thread, switch to default
    if (deletedThreadId === currentThreadId) {
      setCurrentThreadId('default');
    }
  };

  const getThreadMessages = () => {
    return threadHistory[currentThreadId]?.messages || [];
  };

  const handleNewMessage = (message) => {
    // Update thread history with new message
    setThreadHistory(prev => ({
      ...prev,
      [currentThreadId]: {
        ...prev[currentThreadId],
        messages: [...(prev[currentThreadId]?.messages || []), message]
      }
    }));
  };

  return (
    <div className="flex h-screen bg-gray-900">
      {/* Sidebar */}
      <div className={`${showSidebar ? 'w-80' : 'w-0'} transition-all duration-300 overflow-hidden border-r border-gray-700`}>
        <ThreadList
          sessionId={sessionId}
          currentThreadId={currentThreadId}
          onThreadSwitch={handleThreadSwitch}
          onThreadCreate={handleThreadCreate}
          onThreadDelete={handleThreadDelete}
        />
      </div>

      {/* Main Chat Area */}
      <div className="flex-1 flex flex-col">
        {/* Header */}
        <div className="bg-gray-800 border-b border-gray-700 p-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <button
              onClick={() => setShowSidebar(!showSidebar)}
              className="p-2 rounded-lg bg-gray-700 hover:bg-gray-600 transition-colors"
            >
              {showSidebar ? <X size={20} /> : <Menu size={20} />}
            </button>
            <h2 className="text-lg font-semibold text-white">
              Thread: {currentThreadId}
            </h2>
          </div>
          
          <div className="text-sm text-gray-400">
            Session: {sessionId}
          </div>
        </div>

        {/* Chat Interface */}
        <div className="flex-1">
          <ChatInterface
            ref={chatRef}
            sessionId={sessionId}
            threadId={currentThreadId}
            voiceEnabled={voiceEnabled}
            includeMetrics={includeMetrics}
            onVoiceToggle={onVoiceToggle}
            onMetricsToggle={onMetricsToggle}
            onSafetyChange={onSafetyChange}
            onPerformanceUpdate={onPerformanceUpdate}
            onNewMessage={handleNewMessage}
            initialMessages={getThreadMessages()}
            useThreadedAPI={true}
          />
        </div>
      </div>
    </div>
  );
};

export default ThreadedChatInterface;
