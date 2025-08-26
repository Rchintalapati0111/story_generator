import React, { useState } from 'react';
import { MessageCircle, Send, AlertCircle, CheckCircle2, Users, Shield, Lightbulb, Heart, X } from 'lucide-react';
import { API_BASE_URL } from '../config/api';

const ParentFeedback = ({ sessionId, onFeedbackSubmitted }) => {
  const [isOpen, setIsOpen] = useState(false);
  const [feedback, setFeedback] = useState('');
  const [feedbackType, setFeedbackType] = useState('parent');
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [submitStatus, setSubmitStatus] = useState(null);

  const feedbackTypes = [
    { 
      value: 'parent', 
      label: 'General Feedback', 
      description: 'Share your thoughts on the story',
      icon: Heart,
      color: 'text-pink-400'
    },
    { 
      value: 'safety_concern', 
      label: 'Safety Concern', 
      description: 'Report content that may not be appropriate',
      icon: Shield,
      color: 'text-red-400'
    },
    { 
      value: 'content_suggestion', 
      label: 'Content Suggestion', 
      description: 'Suggest improvements or themes',
      icon: Lightbulb,
      color: 'text-yellow-400'
    }
  ];

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!feedback.trim() || isSubmitting) return;

    setIsSubmitting(true);
    setSubmitStatus(null);

    try {
      const response = await fetch(`${API_BASE_URL}/api/parent-feedback`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          session_id: sessionId,
          parent_feedback: feedback.trim(),
          feedback_type: feedbackType
        })
      });

      if (!response.ok) {
        throw new Error('Failed to submit feedback');
      }

      const result = await response.json();
      
      setSubmitStatus('success');
      setFeedback('');
      
      // Notify parent component
      if (onFeedbackSubmitted) {
        onFeedbackSubmitted(result);
      }
      
      // Auto-close after successful submission
      setTimeout(() => {
        setIsOpen(false);
        setSubmitStatus(null);
      }, 2000);

    } catch (error) {
      console.error('Failed to submit parent feedback:', error);
      setSubmitStatus('error');
    } finally {
      setIsSubmitting(false);
    }
  };

  if (!isOpen) {
    return (
      <button
        onClick={() => setIsOpen(true)}
        className="fixed bottom-6 left-6 bg-gradient-to-r from-purple-600 to-blue-600 hover:from-purple-700 hover:to-blue-700 text-white rounded-full p-3 shadow-lg transition-all duration-300 hover:scale-110 z-50"
        title="Parent Feedback"
      >
        <Users className="w-6 h-6" />
      </button>
    );
  }

  return (
    <div className="fixed bottom-6 left-6 w-96 bg-gray-900 rounded-2xl shadow-2xl border border-gray-700 z-50">
      {/* Header */}
      <div className="flex items-center justify-between p-4 border-b border-gray-700">
        <div className="flex items-center gap-2">
          <Users className="w-5 h-5 text-purple-400" />
          <h3 className="text-lg font-semibold text-white">Parent Feedback</h3>
        </div>
        <button
          onClick={() => setIsOpen(false)}
          className="text-gray-400 hover:text-white transition-colors p-1 rounded-lg hover:bg-gray-700"
        >
          <X className="w-4 h-4" />
        </button>
      </div>

      {/* Content */}
      <div className="p-4">
        <p className="text-sm text-gray-400 mb-4">
          Your feedback helps improve future stories and keeps content appropriate for children.
        </p>

        {/* Feedback Type Selection */}
        <div className="mb-4">
          <label className="block text-sm font-medium text-gray-300 mb-2">
            Feedback Type
          </label>
          <div className="space-y-2">
            {feedbackTypes.map((type) => {
              const IconComponent = type.icon;
              return (
                <label key={type.value} className="flex items-center gap-3 cursor-pointer p-2 rounded-lg hover:bg-gray-800/50 transition-colors">
                  <input
                    type="radio"
                    name="feedbackType"
                    value={type.value}
                    checked={feedbackType === type.value}
                    onChange={(e) => setFeedbackType(e.target.value)}
                    className="text-purple-500 focus:ring-purple-500"
                  />
                  <IconComponent className={`w-5 h-5 ${type.color}`} />
                  <div>
                    <div className="text-sm font-medium text-white">{type.label}</div>
                    <div className="text-xs text-gray-400">{type.description}</div>
                  </div>
                </label>
              );
            })}
          </div>
        </div>

        {/* Feedback Form */}
        <form onSubmit={handleSubmit}>
          <div className="mb-4">
            <label htmlFor="feedback" className="block text-sm font-medium text-gray-300 mb-2">
              Your Feedback
            </label>
            <textarea
              id="feedback"
              value={feedback}
              onChange={(e) => setFeedback(e.target.value)}
              placeholder="Share your thoughts about the story content, appropriateness, or suggestions for improvement..."
              rows={4}
              className="w-full bg-gray-800 border border-gray-600 rounded-lg px-3 py-2 text-white placeholder-gray-400 focus:outline-none focus:border-purple-500 focus:ring-2 focus:ring-purple-500/20 resize-none"
              disabled={isSubmitting}
            />
          </div>

          {/* Status Messages */}
          {submitStatus === 'success' && (
            <div className="mb-4 flex items-center gap-2 text-green-400 text-sm">
              <CheckCircle2 className="w-4 h-4" />
              <span>Feedback submitted successfully! This will help improve future stories.</span>
            </div>
          )}
          
          {submitStatus === 'error' && (
            <div className="mb-4 flex items-center gap-2 text-red-400 text-sm">
              <AlertCircle className="w-4 h-4" />
              <span>Failed to submit feedback. Please try again.</span>
            </div>
          )}

          {/* Submit Button */}
          <button
            type="submit"
            disabled={!feedback.trim() || isSubmitting}
            className="w-full bg-gradient-to-r from-purple-600 to-blue-600 hover:from-purple-700 hover:to-blue-700 disabled:from-gray-600 disabled:to-gray-700 disabled:cursor-not-allowed text-white font-medium py-2 px-4 rounded-lg transition-all duration-200 flex items-center justify-center gap-2"
          >
            {isSubmitting ? (
              <>
                <div className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                <span>Submitting...</span>
              </>
            ) : (
              <>
                <Send className="w-4 h-4" />
                <span>Submit Feedback</span>
              </>
            )}
          </button>
        </form>

        <div className="mt-3 text-xs text-gray-500">
          This feedback is integrated into the conversation to improve story generation in real-time.
        </div>
      </div>
    </div>
  );
};

export default ParentFeedback;
