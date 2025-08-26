import React from 'react';
import { Shield, AlertTriangle, XCircle, CheckCircle } from 'lucide-react';

const SafetyIndicator = ({ status }) => {
  const getSafetyConfig = () => {
    switch (status.level) {
      case 'safe':
        return {
          icon: CheckCircle,
          color: 'text-green-400',
          bgColor: 'bg-green-500/20',
          borderColor: 'border-green-500/30',
          label: 'Safe',
          description: 'Content is appropriate for children'
        };
      case 'warning':
        return {
          icon: AlertTriangle,
          color: 'text-yellow-400',
          bgColor: 'bg-yellow-500/20',
          borderColor: 'border-yellow-500/30',
          label: 'Warning',
          description: 'Content reviewed with minor concerns'
        };
      case 'blocked':
        return {
          icon: XCircle,
          color: 'text-red-400',
          bgColor: 'bg-red-500/20',
          borderColor: 'border-red-500/30',
          label: 'Blocked',
          description: 'Content blocked for safety reasons'
        };
      default:
        return {
          icon: Shield,
          color: 'text-gray-400',
          bgColor: 'bg-gray-500/20',
          borderColor: 'border-gray-500/30',
          label: 'Checking',
          description: 'Safety check in progress'
        };
    }
  };

  const config = getSafetyConfig();
  const IconComponent = config.icon;

  return (
    <div className="relative group">
      {/* Main Indicator */}
      <div className={`flex items-center gap-2 px-3 py-2 rounded-lg border ${config.bgColor} ${config.borderColor} transition-all duration-200`}>
        <IconComponent size={16} className={config.color} />
        <span className={`text-sm font-medium ${config.color}`}>
          {config.label}
        </span>
      </div>

      {/* Hover Tooltip */}
      <div className="absolute top-full left-0 mt-2 w-64 p-3 bg-theater-background border border-gray-600/30 rounded-lg shadow-xl opacity-0 group-hover:opacity-100 transition-opacity duration-200 z-50">
        <div className="flex items-center gap-2 mb-2">
          <Shield size={16} className="text-theater-primary" />
          <span className="font-semibold">Safety Status</span>
        </div>
        
        <p className="text-sm text-gray-300 mb-2">{config.description}</p>
        
        {/* Concerns */}
        {status.concerns && status.concerns.length > 0 && (
          <div className="space-y-1">
            <h4 className="text-xs font-semibold text-yellow-400">Concerns:</h4>
            <ul className="text-xs space-y-1">
              {status.concerns.map((concern, index) => (
                <li key={index} className="text-yellow-300">• {concern}</li>
              ))}
            </ul>
          </div>
        )}
        
        {/* Safety Features */}
        <div className="mt-3 pt-2 border-t border-gray-600/30">
          <h4 className="text-xs font-semibold text-theater-accent mb-1">Protected by:</h4>
          <div className="flex flex-wrap gap-1">
            <span className="text-xs bg-theater-accent/20 text-theater-accent px-2 py-1 rounded">
              🛡️ Watchdog Agent
            </span>
            <span className="text-xs bg-theater-primary/20 text-theater-primary px-2 py-1 rounded">
              🤖 LLM Judge
            </span>
            <span className="text-xs bg-theater-secondary/20 text-theater-secondary px-2 py-1 rounded">
              ⚡ Real-time Analysis
            </span>
          </div>
        </div>
      </div>
    </div>
  );
};

export default SafetyIndicator;
