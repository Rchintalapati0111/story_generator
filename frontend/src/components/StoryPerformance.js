import React from 'react';
import { Play, Pause, Users, BookOpen } from 'lucide-react';

const StoryPerformance = ({ story }) => {
  if (!story) return null;

  return (
    <div className="bg-theater-surface rounded-lg p-4 shadow-lg">
      <div className="flex items-center gap-2 mb-4">
        <BookOpen size={18} className="text-theater-secondary" />
        <h3 className="font-semibold">Current Story</h3>
      </div>
      
      {/* Story Info */}
      <div className="space-y-3">
        <div className="bg-theater-background rounded-lg p-3">
          <h4 className="font-medium mb-2">{story.title || 'Untitled Story'}</h4>
          <div className="text-sm text-gray-400 space-y-1">
            <p><strong>Category:</strong> {story.category || 'Adventure'}</p>
            <p><strong>Age Group:</strong> {story.age_group || '5-10 years'}</p>
          </div>
        </div>

        {/* Characters */}
        {story.characters && story.characters.length > 0 && (
          <div className="bg-theater-background rounded-lg p-3">
            <div className="flex items-center gap-2 mb-2">
              <Users size={16} className="text-theater-primary" />
              <span className="font-medium">Cast</span>
            </div>
            <div className="space-y-2">
              {story.characters.map((character, index) => (
                <div key={index} className="flex items-center gap-2 text-sm">
                  <span className="w-2 h-2 bg-theater-primary rounded-full"></span>
                  <span>{character.name || `Character ${index + 1}`}</span>
                  {character.voice_style && (
                    <span className="text-xs bg-theater-primary/20 text-theater-primary px-2 py-1 rounded">
                      {character.voice_style}
                    </span>
                  )}
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Themes */}
        {story.themes && story.themes.length > 0 && (
          <div className="bg-theater-background rounded-lg p-3">
            <span className="font-medium">Themes</span>
            <div className="flex flex-wrap gap-1 mt-2">
              {story.themes.map((theme, index) => (
                <span
                  key={index}
                  className="text-xs bg-theater-accent/20 text-theater-accent px-2 py-1 rounded-full"
                >
                  {theme}
                </span>
              ))}
            </div>
          </div>
        )}

        {/* Setting */}
        {story.setting && (
          <div className="bg-theater-background rounded-lg p-3">
            <span className="font-medium">Setting</span>
            <p className="text-sm text-gray-400 mt-1">{story.setting}</p>
          </div>
        )}

        {/* Performance Stats */}
        <div className="bg-theater-background rounded-lg p-3">
          <span className="font-medium mb-2 block">Performance</span>
          <div className="grid grid-cols-2 gap-2 text-xs">
            <div className="text-center p-2 bg-theater-primary/10 rounded">
              <div className="font-semibold">{story.estimated_duration || '3-5'}</div>
              <div className="text-gray-400">Minutes</div>
            </div>
            <div className="text-center p-2 bg-theater-accent/10 rounded">
              <div className="font-semibold">{story.complexity || 'Medium'}</div>
              <div className="text-gray-400">Complexity</div>
            </div>
          </div>
        </div>

        {/* Story Progress */}
        {story.progress && (
          <div className="bg-theater-background rounded-lg p-3">
            <div className="flex justify-between items-center mb-2">
              <span className="font-medium">Progress</span>
              <span className="text-sm text-gray-400">{Math.round(story.progress * 100)}%</span>
            </div>
            <div className="w-full bg-gray-700 rounded-full h-2">
              <div
                className="bg-theater-secondary h-2 rounded-full transition-all duration-500"
                style={{ width: `${story.progress * 100}%` }}
              />
            </div>
          </div>
        )}

        {/* Quality Score */}
        {story.quality_score && (
          <div className="bg-theater-background rounded-lg p-3">
            <div className="flex justify-between items-center">
              <span className="font-medium">Quality Score</span>
              <span className={`text-sm font-semibold ${
                story.quality_score >= 0.8 ? 'text-green-400' :
                story.quality_score >= 0.6 ? 'text-yellow-400' : 'text-red-400'
              }`}>
                {(story.quality_score * 10).toFixed(1)}/10
              </span>
            </div>
          </div>
        )}
      </div>

      {/* Story Status */}
      <div className="mt-4 pt-3 border-t border-gray-600/30">
        <div className="flex items-center justify-between text-xs text-gray-500">
          <span>Status: {story.status || 'In Progress'}</span>
          <span>Updated: {new Date().toLocaleTimeString()}</span>
        </div>
      </div>
    </div>
  );
};

export default StoryPerformance;
