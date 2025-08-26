import React from 'react';
import { BarChart3, TrendingUp, TrendingDown, Minus } from 'lucide-react';

const QualityMetrics = ({ metrics }) => {
  if (!metrics) return null;

  const getScoreColor = (score) => {
    if (score >= 0.8) return 'text-green-400';
    if (score >= 0.6) return 'text-yellow-400';
    return 'text-red-400';
  };

  const getScoreIcon = (score) => {
    if (score >= 0.7) return <TrendingUp size={16} className="text-green-400" />;
    if (score >= 0.5) return <Minus size={16} className="text-yellow-400" />;
    return <TrendingDown size={16} className="text-red-400" />;
  };

  const MetricBar = ({ label, score, maxScore = 1.0 }) => {
    const percentage = (score / maxScore) * 100;
    
    return (
      <div className="mb-3">
        <div className="flex justify-between items-center mb-1">
          <span className="text-sm font-medium">{label}</span>
          <div className="flex items-center gap-1">
            {getScoreIcon(score)}
            <span className={`text-sm font-semibold ${getScoreColor(score)}`}>
              {(score * 10).toFixed(1)}/10
            </span>
          </div>
        </div>
        <div className="w-full bg-gray-700 rounded-full h-2">
          <div
            className="metric-bar h-2 rounded-full"
            style={{ 
              width: `${percentage}%`,
              background: score >= 0.8 
                ? 'linear-gradient(90deg, #10b981, #059669)' 
                : score >= 0.6 
                ? 'linear-gradient(90deg, #f59e0b, #d97706)' 
                : 'linear-gradient(90deg, #ef4444, #dc2626)'
            }}
          />
        </div>
      </div>
    );
  };

  return (
    <div className="bg-theater-surface rounded-lg p-4 shadow-lg animate-fade-in">
      <div className="flex items-center gap-2 mb-4">
        <BarChart3 size={18} className="text-theater-primary" />
        <h3 className="font-semibold">Quality Metrics</h3>
      </div>
      
      {/* Overall Score */}
      <div className="bg-theater-background rounded-lg p-3 mb-4">
        <div className="text-center">
          <div className="text-2xl font-bold mb-1">
            <span className={getScoreColor(metrics.overall_score || 0.7)}>
              {metrics.overall_score_text || 'GOOD'}
            </span>
          </div>
          <div className="text-sm text-gray-400">Overall Quality</div>
        </div>
      </div>
      
      {/* Detailed Metrics */}
      <div className="space-y-2">
        <MetricBar 
          label="Creativity" 
          score={metrics.creativity_score || 0.8} 
        />
        <MetricBar 
          label="Age Appropriate" 
          score={metrics.age_appropriateness || 0.9} 
        />
        <MetricBar 
          label="Engagement" 
          score={metrics.engagement_score || 0.7} 
        />
        <MetricBar 
          label="Educational Value" 
          score={metrics.educational_value || 0.8} 
        />
        <MetricBar 
          label="Story Structure" 
          score={metrics.story_structure || 0.8} 
        />
      </div>
      
      {/* Strengths */}
      {metrics.strengths && metrics.strengths.length > 0 && (
        <div className="mt-4 p-3 bg-green-500/10 border border-green-500/20 rounded-lg">
          <h4 className="text-sm font-semibold text-green-400 mb-2">✨ Strengths</h4>
          <ul className="text-sm space-y-1">
            {metrics.strengths.map((strength, index) => (
              <li key={index} className="text-green-300">• {strength}</li>
            ))}
          </ul>
        </div>
      )}
      
      {/* Improvements */}
      {metrics.improvements && metrics.improvements.length > 0 && (
        <div className="mt-3 p-3 bg-yellow-500/10 border border-yellow-500/20 rounded-lg">
          <h4 className="text-sm font-semibold text-yellow-400 mb-2">💡 Suggestions</h4>
          <ul className="text-sm space-y-1">
            {metrics.improvements.map((improvement, index) => (
              <li key={index} className="text-yellow-300">• {improvement}</li>
            ))}
          </ul>
        </div>
      )}
      
      {/* Director Guidance */}
      {metrics.director_guidance && (
        <div className="mt-3 p-3 bg-theater-primary/10 border border-theater-primary/20 rounded-lg">
          <h4 className="text-sm font-semibold text-theater-primary mb-2">🎬 Director Notes</h4>
          <p className="text-sm text-gray-300">{metrics.director_guidance}</p>
        </div>
      )}
      
      {/* Analysis Timestamp */}
      <div className="mt-4 pt-3 border-t border-gray-600/30">
        <div className="text-xs text-gray-500 text-center">
          Analysis completed at {new Date().toLocaleTimeString()}
        </div>
      </div>
    </div>
  );
};

export default QualityMetrics;
