import React, { useState, useEffect } from 'react';
import { Plus, MessageCircle, Trash2, Settings, X, MessageSquare, ChevronRight, ChevronLeft, Circle } from 'lucide-react';
import { API_BASE_URL } from '../config/api';

const ThreadSidebar = ({ 
  sessionId, 
  currentThreadId, 
  onThreadSwitch, 
  isCollapsed, 
  onToggleCollapse 
}) => {
  const [threads, setThreads] = useState([]);
  const [loading, setLoading] = useState(false);
  const [isCreating, setIsCreating] = useState(false);
  const [newThreadName, setNewThreadName] = useState('');

  useEffect(() => {
    loadThreads();
  }, [sessionId]);

  const loadThreads = async () => {
    try {
      setLoading(true);
      const response = await fetch(`${API_BASE_URL}/api/threads`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          session_id: sessionId,
          action: 'list'
        }),
      });

      if (response.ok) {
        const data = await response.json();
        setThreads(data.threads);
      }
    } catch (error) {
      console.error('Error loading threads:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleCreateThread = async () => {
    if (!newThreadName.trim()) return;

    try {
      const response = await fetch(`${API_BASE_URL}/api/threads`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          session_id: sessionId,
          action: 'create',
          thread_name: newThreadName
        }),
      });

      if (response.ok) {
        const data = await response.json();
        
        // First switch to the new thread
        if (onThreadSwitch) {
          await onThreadSwitch(data.thread_id);
        }
        
        // Then reload threads to update the UI
        await loadThreads();
        
        // Clear form
        setNewThreadName('');
        setIsCreating(false);
        
        console.log(`Created and switched to thread: ${data.thread_id}`);
      }
    } catch (error) {
      console.error('Error creating thread:', error);
    }
  };

  const handleDeleteThread = async (threadId, e) => {
    e.stopPropagation();
    
    if (threadId === 'default') {
      alert('Cannot delete the default thread');
      return;
    }

    if (!confirm('Are you sure you want to delete this thread?')) {
      return;
    }

    try {
      const response = await fetch(`${API_BASE_URL}/api/threads`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          session_id: sessionId,
          action: 'delete',
          thread_id: threadId
        }),
      });

      if (response.ok) {
        await loadThreads();
        if (threadId === currentThreadId) {
          onThreadSwitch?.('default');
        }
      }
    } catch (error) {
      console.error('Error deleting thread:', error);
    }
  };

  const handleSwitchThread = async (threadId) => {
    try {
      const response = await fetch(`${API_BASE_URL}/api/threads`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          session_id: sessionId,
          action: 'switch',
          thread_id: threadId
        }),
      });

      if (response.ok) {
        onThreadSwitch?.(threadId);
        await loadThreads();
      }
    } catch (error) {
      console.error('Error switching thread:', error);
    }
  };

  return (
    <div className={`bg-black/20 backdrop-blur-xl border-r border-white/10 transition-all duration-300 flex flex-col ${
      isCollapsed ? 'w-12' : 'w-64'
    }`}>
      {/* Collapse Toggle */}
      <div className="p-2 border-b border-white/10 flex justify-between items-center">
        {!isCollapsed && (
          <h3 className="text-sm font-semibold text-white flex items-center gap-2">
            <MessageSquare size={16} />
            Threads
          </h3>
        )}
        <button
          onClick={onToggleCollapse}
          className="p-1.5 rounded-lg bg-white/10 hover:bg-white/20 transition-colors text-white"
          title={isCollapsed ? "Expand sidebar" : "Collapse sidebar"}
        >
          {isCollapsed ? <ChevronRight size={16} /> : <ChevronLeft size={16} />}
        </button>
      </div>

      {!isCollapsed && (
        <>
          {/* New Thread Button */}
          <div className="p-2 border-b border-white/10">
            {!isCreating ? (
              <button
                onClick={() => setIsCreating(true)}
                className="w-full p-2 rounded-lg bg-purple-600/20 hover:bg-purple-600/30 border border-purple-500/30 text-purple-300 text-sm transition-colors flex items-center gap-2"
              >
                <Plus size={14} />
                New Thread
              </button>
            ) : (
              <div className="space-y-2">
                <input
                  type="text"
                  value={newThreadName}
                  onChange={(e) => setNewThreadName(e.target.value)}
                  placeholder="Thread name..."
                  className="w-full px-2 py-1.5 bg-white/10 border border-white/20 rounded text-white placeholder-gray-400 text-sm focus:outline-none focus:ring-1 focus:ring-purple-500"
                  onKeyPress={(e) => {
                    if (e.key === 'Enter') {
                      handleCreateThread();
                    } else if (e.key === 'Escape') {
                      setIsCreating(false);
                      setNewThreadName('');
                    }
                  }}
                  autoFocus
                />
                <div className="flex gap-1">
                  <button
                    onClick={handleCreateThread}
                    disabled={!newThreadName.trim()}
                    className="px-2 py-1 bg-purple-600 hover:bg-purple-700 disabled:bg-gray-600 text-white text-xs rounded transition-colors"
                  >
                    Create
                  </button>
                  <button
                    onClick={() => {
                      setIsCreating(false);
                      setNewThreadName('');
                    }}
                    className="px-2 py-1 bg-gray-600 hover:bg-gray-700 text-white text-xs rounded transition-colors"
                  >
                    Cancel
                  </button>
                </div>
              </div>
            )}
          </div>

          {/* Thread List */}
          <div className="flex-1 overflow-y-auto">
            {loading ? (
              <div className="p-4 text-center text-gray-400 text-sm">
                Loading threads...
              </div>
            ) : threads.length === 0 ? (
              <div className="p-4 text-center text-gray-400 text-sm">
                <MessageSquare size={24} className="mx-auto mb-2 opacity-50" />
                <p>No threads yet</p>
                <p className="text-xs mt-1">Create your first thread</p>
              </div>
            ) : (
              threads.map((thread) => (
                <div
                  key={thread.thread_id}
                  onClick={() => handleSwitchThread(thread.thread_id)}
                  className={`p-3 border-b border-white/5 cursor-pointer hover:bg-white/5 transition-colors group ${
                    thread.is_current ? 'bg-purple-600/20 border-l-2 border-l-purple-500' : ''
                  }`}
                >
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-2 min-w-0 flex-1">
                      <Circle 
                        size={6} 
                        className={`${thread.is_current ? 'text-green-500 fill-current' : 'text-gray-500'} flex-shrink-0`} 
                      />
                      <div className="min-w-0 flex-1">
                        <p className="text-xs font-medium text-white truncate">
                          {thread.name}
                        </p>
                        <p className="text-xs text-gray-400">
                          {thread.message_count} msgs
                        </p>
                      </div>
                    </div>
                    
                    {thread.thread_id !== 'default' && (
                      <button
                        onClick={(e) => handleDeleteThread(thread.thread_id, e)}
                        className="p-1 rounded opacity-0 group-hover:opacity-100 hover:bg-red-600/20 transition-all"
                        title="Delete thread"
                      >
                        <Trash2 size={12} className="text-red-400 hover:text-red-300" />
                      </button>
                    )}
                  </div>
                  
                  <p className="text-xs text-gray-500 mt-1">
                    {new Date(thread.created_at).toLocaleDateString()}
                  </p>
                </div>
              ))
            )}
          </div>
        </>
      )}
    </div>
  );
};

export default ThreadSidebar;
