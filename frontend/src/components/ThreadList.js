import React, { useState, useEffect } from 'react';
import { MessageSquare, Plus, Trash2, Circle } from 'lucide-react';
import { API_BASE_URL } from '../config/api';

const ThreadList = ({ sessionId, currentThreadId, onThreadSwitch, onThreadCreate, onThreadDelete }) => {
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
        await loadThreads();
        onThreadCreate?.(data.thread_id);
        setNewThreadName('');
        setIsCreating(false);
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
        onThreadDelete?.(threadId);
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

  if (loading) {
    return (
      <div className="p-4 text-center text-gray-400">
        Loading threads...
      </div>
    );
  }

  return (
    <div className="bg-gray-800 h-full flex flex-col">
      {/* Header */}
      <div className="p-4 border-b border-gray-700">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-lg font-semibold text-white flex items-center gap-2">
            <MessageSquare size={20} />
            Conversations
          </h3>
          <button
            onClick={() => setIsCreating(true)}
            className="p-1.5 rounded-lg bg-purple-600 hover:bg-purple-700 transition-colors"
            title="New Conversation"
          >
            <Plus size={16} className="text-white" />
          </button>
        </div>

        {/* New Thread Creation */}
        {isCreating && (
          <div className="space-y-2">
            <input
              type="text"
              value={newThreadName}
              onChange={(e) => setNewThreadName(e.target.value)}
              placeholder="Conversation name..."
              className="w-full px-3 py-2 bg-gray-700 border border-gray-600 rounded-lg text-white placeholder-gray-400 text-sm focus:outline-none focus:ring-2 focus:ring-purple-500"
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
            <div className="flex gap-2">
              <button
                onClick={handleCreateThread}
                disabled={!newThreadName.trim()}
                className="px-3 py-1.5 bg-purple-600 hover:bg-purple-700 disabled:bg-gray-600 text-white text-sm rounded transition-colors"
              >
                Create
              </button>
              <button
                onClick={() => {
                  setIsCreating(false);
                  setNewThreadName('');
                }}
                className="px-3 py-1.5 bg-gray-600 hover:bg-gray-700 text-white text-sm rounded transition-colors"
              >
                Cancel
              </button>
            </div>
          </div>
        )}
      </div>

      {/* Thread List */}
      <div className="flex-1 overflow-y-auto">
        {threads.map((thread) => (
          <div
            key={thread.thread_id}
            onClick={() => handleSwitchThread(thread.thread_id)}
            className={`p-3 border-b border-gray-700 cursor-pointer hover:bg-gray-700 transition-colors ${
              thread.is_current ? 'bg-gray-700 border-l-4 border-l-purple-500' : ''
            }`}
          >
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3 min-w-0 flex-1">
                <Circle 
                  size={8} 
                  className={`${thread.is_current ? 'text-green-500 fill-current' : 'text-gray-500'}`} 
                />
                <div className="min-w-0 flex-1">
                  <p className="text-sm font-medium text-white truncate">
                    {thread.name}
                  </p>
                  <p className="text-xs text-gray-400">
                    {thread.message_count} messages
                  </p>
                </div>
              </div>
              
              {thread.thread_id !== 'default' && (
                <button
                  onClick={(e) => handleDeleteThread(thread.thread_id, e)}
                  className="p-1 rounded opacity-0 group-hover:opacity-100 hover:bg-red-600 transition-all"
                  title="Delete conversation"
                >
                  <Trash2 size={14} className="text-red-400 hover:text-white" />
                </button>
              )}
            </div>
            
            <p className="text-xs text-gray-500 mt-1">
              {new Date(thread.created_at).toLocaleDateString()}
            </p>
          </div>
        ))}

        {threads.length === 0 && (
          <div className="p-4 text-center text-gray-400">
            <MessageSquare size={32} className="mx-auto mb-2 opacity-50" />
            <p>No conversations yet</p>
            <p className="text-xs mt-1">Click + to start a new conversation</p>
          </div>
        )}
      </div>
    </div>
  );
};

export default ThreadList;
