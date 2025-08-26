import React from 'react';
import { TrendingUp, Shield, Heart, Star, Zap, Award, Target, Brain, Flame, MessageCircle, Smile, Lightbulb, Sparkles } from 'lucide-react';

const MagicalMetrics = ({ qualityMetrics, performance, showMetrics }) => {
  if (!showMetrics) return null;

  const MetricCard = ({ icon: Icon, title, value, color, description }) => (
    <div className={`bg-gradient-to-br ${color} p-6 rounded-2xl shadow-xl text-white transform hover:scale-105 transition-all duration-300 border border-white/20 backdrop-blur-lg relative overflow-hidden group`}>
      <div className="absolute inset-0 bg-white/5 opacity-0 group-hover:opacity-100 transition-opacity duration-300"></div>
      <div className="relative z-10">
        <div className="flex items-center justify-between mb-4">
          <Icon className="w-8 h-8" />
          <div className="text-right">
            <div className="text-3xl font-black">{value}</div>
            <div className="text-sm opacity-90 font-medium">{title}</div>
          </div>
        </div>
        <p className="text-sm opacity-90 leading-relaxed font-medium">{description}</p>
      </div>
    </div>
  );

  const qualityScore = qualityMetrics?.overall_score || 'N/A';
  const creativityScore = qualityMetrics?.creativity_score || 'N/A';
  const ageAppropriateScore = qualityMetrics?.age_appropriateness || 'N/A';
  const engagementScore = qualityMetrics?.engagement_score || 'N/A';
  const educationalScore = qualityMetrics?.educational_value || 'N/A';
  
  const responseTime = performance?.response_time ? `${performance.response_time.toFixed(2)}s` : 'N/A';
  const throughput = performance?.characters_per_second ? `${Math.round(performance.characters_per_second)}` : 'N/A';

  return (
    <div className="w-96 bg-gradient-to-b from-slate-900 to-slate-800 border-l border-purple-500/30 p-6 overflow-y-auto backdrop-blur-xl">
      {/* Header */}
      <div className="text-center mb-8">
        <div className="w-20 h-20 bg-gradient-to-br from-purple-500 via-pink-500 to-cyan-500 rounded-3xl flex items-center justify-center mx-auto mb-4 shadow-2xl animate-pulse">
          <Award className="w-10 h-10 text-white" />
        </div>
        <h2 className="text-3xl font-black bg-gradient-to-r from-purple-400 via-pink-400 to-cyan-400 bg-clip-text text-transparent mb-2">
          Story Analytics
        </h2>
        <p className="text-lg text-gray-400 font-medium">Real-time Performance</p>
      </div>

      <div className="space-y-6">
        {/* Quality Metrics - Only show if we have real data */}
        {qualityMetrics && (
          <div>
            <h3 className="text-xl font-black text-white mb-4 flex items-center gap-2">
              <Star className="w-6 h-6 text-yellow-400" />
              <span className="bg-gradient-to-r from-yellow-400 to-orange-400 bg-clip-text text-transparent">
                Quality Analysis
              </span>
            </h3>
            <div className="grid gap-4">
              <MetricCard
                icon={Target}
                title="Overall Score"
                value={typeof qualityScore === 'number' ? `${qualityScore}/10` : qualityScore}
                color="from-emerald-600 to-green-700"
                description="Overall story quality rating"
              />
              
              <MetricCard
                icon={Brain}
                title="Creativity"
                value={typeof creativityScore === 'number' ? `${creativityScore}/10` : creativityScore}
                color="from-pink-600 to-rose-700"
                description="How unique and imaginative the story is"
              />

              <MetricCard
                icon={Shield}
                title="Age Appropriate"
                value={typeof ageAppropriateScore === 'number' ? `${ageAppropriateScore}/10` : ageAppropriateScore}
                color="from-blue-600 to-cyan-700"
                description="Content safety for target age group"
              />

              <MetricCard
                icon={Heart}
                title="Engagement"
                value={typeof engagementScore === 'number' ? `${engagementScore}/10` : engagementScore}
                color="from-purple-600 to-indigo-700"
                description="How captivating and interesting the story is"
              />

              <MetricCard
                icon={Award}
                title="Educational Value"
                value={typeof educationalScore === 'number' ? `${educationalScore}/10` : educationalScore}
                color="from-green-600 to-teal-700"
                description="Learning opportunities and moral lessons"
              />
            </div>
          </div>
        )}

        {/* Performance Metrics - Only show if we have real data */}
        {performance && (performance.response_time > 0 || performance.characters_per_second > 0) && (
          <div>
            <h3 className="text-xl font-black text-white mb-4 flex items-center gap-2">
              <Zap className="w-6 h-6 text-cyan-400" />
              <span className="bg-gradient-to-r from-cyan-400 to-blue-400 bg-clip-text text-transparent">
                Performance Stats
              </span>
            </h3>
            <div className="grid gap-4">
              <MetricCard
                icon={Flame}
                title="Response Time"
                value={responseTime}
                color="from-orange-600 to-red-700"
                description="Time taken to generate the story"
              />
              
              <MetricCard
                icon={TrendingUp}
                title="Processing Speed"
                value={throughput}
                color="from-purple-600 to-indigo-700"
                description="Characters processed per second"
              />
            </div>
          </div>
        )}

        {/* Quality Breakdown */}
        {qualityMetrics && (
          <div>
            <h3 className="text-xl font-black text-white mb-4 flex items-center gap-2">
              <Award className="w-6 h-6 text-purple-400" />
              <span className="bg-gradient-to-r from-purple-400 to-pink-400 bg-clip-text text-transparent">
                Story Elements
              </span>
            </h3>
            <div className="bg-slate-800/60 rounded-2xl p-6 shadow-xl border border-slate-600/30 backdrop-blur-lg">
              <div className="space-y-4">
                {Object.entries(qualityMetrics).map(([key, value]) => {
                  if (typeof value === 'number' && key !== 'overall_score' && key !== 'safety_score' && key !== 'creativity_score') {
                    const percentage = Math.round(value * 100);
                    const getColorClass = (percent) => {
                      if (percent >= 80) return 'from-green-500 to-emerald-600';
                      if (percent >= 60) return 'from-yellow-500 to-orange-500';
                      return 'from-red-500 to-pink-500';
                    };
                    
                    return (
                      <div key={key} className="space-y-2">
                        <div className="flex justify-between items-center">
                          <span className="text-sm font-bold text-gray-300 capitalize">
                            {key.replace('_', ' ')}
                          </span>
                          <span className="text-sm font-black text-white bg-slate-700 px-2 py-1 rounded-lg">
                            {percentage}%
                          </span>
                        </div>
                        <div className="w-full bg-slate-700 rounded-full h-3 overflow-hidden">
                          <div
                            className={`bg-gradient-to-r ${getColorClass(percentage)} h-3 rounded-full transition-all duration-1000 shadow-lg`}
                            style={{ width: `${percentage}%` }}
                          ></div>
                        </div>
                      </div>
                    );
                  }
                  return null;
                })}
              </div>
            </div>
          </div>
        )}

        {/* Pro Tips */}
        <div className="bg-gradient-to-r from-indigo-600 to-purple-700 p-6 rounded-2xl text-white shadow-xl border border-white/20 backdrop-blur-lg">
          <h3 className="text-xl font-black mb-4 flex items-center gap-2">
            <Brain className="w-6 h-6" />
            Pro Tips
          </h3>
          <div className="space-y-3 text-sm font-medium">
            <div className="flex items-center gap-2">
              <Target className="w-4 h-4 text-blue-300" />
              <span>Be specific for better stories</span>
            </div>
            <div className="flex items-center gap-2">
              <Smile className="w-4 h-4 text-green-300" />
              <span>Add emotions for engagement</span>
            </div>
            <div className="flex items-center gap-2">
              <Zap className="w-4 h-4 text-yellow-300" />
              <span>Try different genres</span>
            </div>
            <div className="flex items-center gap-2">
              <Sparkles className="w-4 h-4 text-purple-300" />
              <span>Stories get better over time</span>
            </div>
          </div>
        </div>

        {/* Status Indicator */}
        <div className="relative h-20 overflow-hidden rounded-2xl bg-gradient-to-r from-slate-700 via-purple-600 to-slate-700 border border-purple-500/30">
          <div className="absolute inset-0 flex items-center justify-center">
            <div className="text-4xl animate-bounce">🚀</div>
          </div>
          <div className="absolute top-2 left-4 w-2 h-2 bg-green-400 rounded-full animate-ping"></div>
          <div className="absolute bottom-2 right-4 w-3 h-3 bg-cyan-400 rounded-full animate-pulse"></div>
          <div className="absolute top-4 right-8 w-2 h-2 bg-pink-400 rounded-full animate-bounce"></div>
          <div className="absolute inset-0 bg-gradient-to-r from-transparent via-white/5 to-transparent animate-pulse"></div>
        </div>
      </div>
    </div>
  );
};

export default MagicalMetrics;
