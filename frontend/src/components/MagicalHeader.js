import React, { useState, useRef, useEffect } from 'react';
import { 
  Volume2,
  VolumeX,
  BarChart3, 
  Sparkles, 
  Zap, 
  ChevronDown, 
  Shield, 
  CheckCircle, 
  AlertTriangle, 
  X, 
  MessageSquare,
  TrendingUp,
  Activity,
  PieChart,
  BarChart2,
  Headphones,
  Speaker,
  MessageCircle,
  Layout,
  Menu
} from 'lucide-react';

const MagicalHeader = ({ 
  safetyStatus, 
  soundEnabled, 
  setSoundEnabled, 
  showMetrics, 
  setShowMetrics,
  watchdogData,
  useThreadedMode,
  setUseThreadedMode
}) => {
  const [showSafetyDropdown, setShowSafetyDropdown] = useState(false);
  const dropdownRef = useRef(null);

  // Close dropdown when clicking outside
  useEffect(() => {
    const handleClickOutside = (event) => {
      if (dropdownRef.current && !dropdownRef.current.contains(event.target)) {
        setShowSafetyDropdown(false);
      }
    };

    document.addEventListener('mousedown', handleClickOutside);
    return () => {
      document.removeEventListener('mousedown', handleClickOutside);
    };
  }, []);

  return (
    <header className="relative overflow-hidden bg-gradient-to-r from-slate-900 via-purple-900 to-slate-900 shadow-2xl">
      {/* Modern floating particles */}
      <div className="absolute inset-0 overflow-hidden">
        <div className="absolute top-4 left-20 w-2 h-2 bg-cyan-400 rounded-full animate-ping opacity-70"></div>
        <div className="absolute top-8 right-32 w-1 h-1 bg-pink-400 rounded-full animate-bounce opacity-80"></div>
        <div className="absolute bottom-6 left-40 w-3 h-3 bg-yellow-400 rounded-full animate-pulse opacity-60"></div>
        <div className="absolute bottom-4 right-20 w-1 h-1 bg-green-400 rounded-full animate-ping opacity-75"></div>
        <div className="absolute top-1/2 left-1/4 w-1 h-1 bg-blue-400 rounded-full animate-twinkle opacity-60"></div>
      </div>
      
      <div className="relative px-8 py-6">
        <div className="max-w-7xl mx-auto flex items-center justify-between">
          {/* Sidebar Toggle - Extreme Left */}
          <div className="flex items-center gap-6">
            <button
              onClick={() => setUseThreadedMode && setUseThreadedMode(!useThreadedMode)}
              className={`p-3 rounded-xl text-white transition-all duration-300 hover:scale-110 transform relative overflow-hidden ${
                useThreadedMode 
                  ? 'bg-gradient-to-r from-purple-500 to-pink-600 shadow-purple-500/30 shadow-lg' 
                  : 'bg-gradient-to-r from-gray-600 to-gray-700 shadow-gray-500/30 shadow-lg'
              }`}
              title={useThreadedMode ? 'Hide Threads' : 'Show Threads'}
            >
              <div className="absolute inset-0 bg-white/20 opacity-0 hover:opacity-100 transition-opacity duration-300"></div>
              <Menu size={20} />
            </button>
            
            {/* Logo and Title */}
            <div className="relative group">
              <div className="w-16 h-16 bg-gradient-to-br from-pink-500 via-purple-500 to-cyan-500 rounded-2xl flex items-center justify-center shadow-xl transform group-hover:scale-110 transition-all duration-300 group-hover:rotate-3">
                <Sparkles className="w-8 h-8 text-white animate-pulse" />
              </div>
              <div className="absolute -top-1 -right-1 w-5 h-5 bg-gradient-to-r from-yellow-400 to-orange-500 rounded-full flex items-center justify-center animate-spin">
                <Zap className="w-3 h-3 text-white" />
              </div>
            </div>
            <div>
              <h1 className="text-4xl font-black bg-gradient-to-r from-pink-400 via-purple-400 to-cyan-400 bg-clip-text text-transparent drop-shadow-lg">
                StoryLab AI
              </h1>
              <p className="text-lg font-semibold text-gray-300 tracking-wide">
                ✨ Where Stories Get Legendary ✨
              </p>
            </div>
          </div>
          
          {/* Control Panel - Modern Glass Morphism */}
          <div className="flex items-center gap-3">
            {/* Safety Status with Dropdown - Pill Style */}
            <div className="relative" ref={dropdownRef}>
              <button
                onClick={() => setShowSafetyDropdown(!showSafetyDropdown)}
                className={`flex items-center gap-2 px-5 py-2 rounded-full text-sm font-bold backdrop-blur-lg bg-white/10 border transition-all duration-300 hover:scale-105 ${
                  safetyStatus.level === 'safe' 
                    ? 'border-green-400 text-green-300 shadow-green-400/20 shadow-lg' 
                    : safetyStatus.level === 'warning'
                    ? 'border-yellow-400 text-yellow-300 shadow-yellow-400/20 shadow-lg'
                    : 'border-red-400 text-red-300 shadow-red-400/20 shadow-lg'
                }`}
              >
                <Shield className="w-4 h-4" />
                <span>{safetyStatus.level === 'safe' ? 'Safe Zone' : 'Protected'}</span>
                <ChevronDown className={`w-4 h-4 transition-transform duration-200 ${showSafetyDropdown ? 'rotate-180' : ''}`} />
              </button>
              
              {/* Safety Dropdown */}
              {showSafetyDropdown && (
                <div className="fixed top-20 right-4 w-96 max-h-[80vh] overflow-y-auto backdrop-blur-xl bg-slate-900/95 border border-slate-700 rounded-2xl shadow-2xl z-[100] animate-dropdown">
                  <div className="p-4 border-b border-slate-700 flex items-center justify-between">
                    <div className="flex items-center gap-2">
                      <Shield className="w-5 h-5 text-green-400" />
                      <h3 className="font-bold text-white">Safety Watchdog</h3>
                    </div>
                    <button 
                      onClick={() => setShowSafetyDropdown(false)}
                      className="p-1 hover:bg-slate-800 rounded-lg transition-colors"
                    >
                      <X className="w-4 h-4 text-slate-400 hover:text-white" />
                    </button>
                  </div>
                  <div className="px-4 py-3 border-b border-slate-700/50">
                    <div className={`inline-flex items-center gap-2 px-3 py-1 rounded-full text-xs font-medium ${
                      safetyStatus.level === 'safe' 
                        ? 'bg-green-900/50 text-green-300 border border-green-600/30' 
                        : safetyStatus.level === 'warning'
                        ? 'bg-yellow-900/50 text-yellow-300 border border-yellow-600/30'
                        : 'bg-red-900/50 text-red-300 border border-red-600/30'
                    }`}>
                      {safetyStatus.level === 'safe' ? <CheckCircle className="w-3 h-3" /> : <AlertTriangle className="w-3 h-3" />}
                      Status: {safetyStatus.level}
                    </div>
                  </div>
                  
                  <div className="p-4 space-y-3">
                    <div>
                      <h4 className="text-sm font-medium text-slate-300 mb-2">Analysis Results</h4>
                      <div className="space-y-2 text-sm text-slate-400">
                        <div className="flex justify-between">
                          <span>Content Safety:</span>
                          <span className={safetyStatus.approved !== false ? "text-green-400" : "text-red-400"}>
                            {safetyStatus.approved !== false ? "✓ Approved" : "✗ Blocked"}
                          </span>
                        </div>
                        <div className="flex justify-between">
                          <span>Age Appropriate:</span>
                          <span className="text-green-400">✓ Ages 5-12</span>
                        </div>
                        <div className="flex justify-between">
                          <span>Safety Level:</span>
                          <span className={`${
                            safetyStatus.level === 'safe' ? 'text-green-400' :
                            safetyStatus.level === 'warning' ? 'text-yellow-400' : 'text-red-400'
                          }`}>
                            {safetyStatus.level.toUpperCase()}
                          </span>
                        </div>
                      </div>
                    </div>
                    
                    {safetyStatus.concerns && safetyStatus.concerns.length > 0 && (
                      <div>
                        <h4 className="text-sm font-medium text-slate-300 mb-2">Issues Found</h4>
                        <ul className="space-y-1 text-sm text-yellow-400">
                          {safetyStatus.concerns.map((concern, idx) => (
                            <li key={idx} className="flex items-start gap-2">
                              <AlertTriangle className="w-3 h-3 mt-0.5 flex-shrink-0" />
                              {concern}
                            </li>
                          ))}
                        </ul>
                      </div>
                    )}
                    
                    {!safetyStatus.concerns || safetyStatus.concerns.length === 0 ? (
                      <div>
                        <h4 className="text-sm font-medium text-slate-300 mb-2">Status</h4>
                        <div className="flex items-center gap-2 text-sm text-green-400">
                          <CheckCircle className="w-4 h-4" />
                          <span>No safety concerns detected</span>
                        </div>
                      </div>
                    ) : null}
                  </div>
                </div>
              )}
            </div>
            
            {/* Control Buttons - Enhanced Modern Design */}
            <div className="flex items-center gap-3 p-3 backdrop-blur-xl bg-gradient-to-r from-white/10 to-white/5 rounded-3xl border border-white/20 shadow-2xl">
              {/* Sound Control - Enhanced */}
              <button
                onClick={() => setSoundEnabled(!soundEnabled)}
                className={`group p-4 rounded-2xl text-white transition-all duration-500 hover:scale-110 transform relative overflow-hidden backdrop-blur-sm ${
                  soundEnabled 
                    ? 'bg-gradient-to-br from-emerald-500 via-blue-500 to-purple-600 shadow-emerald-500/40 shadow-xl border border-emerald-400/30' 
                    : 'bg-gradient-to-br from-slate-600 via-slate-700 to-slate-800 shadow-slate-500/40 shadow-xl border border-slate-400/30'
                }`}
                title={soundEnabled ? 'Mute Audio 🔊' : 'Enable Audio 🔇'}
              >
                <div className="absolute inset-0 bg-gradient-to-br from-white/30 to-transparent opacity-0 group-hover:opacity-100 transition-all duration-300"></div>
                <div className="absolute inset-0 animate-pulse bg-gradient-to-r from-transparent via-white/10 to-transparent opacity-0 group-hover:opacity-100"></div>
                {soundEnabled ? <Volume2 size={22} className="drop-shadow-lg" /> : <VolumeX size={22} className="drop-shadow-lg" />}
                {soundEnabled && (
                  <div className="absolute -top-1 -right-1 w-3 h-3 bg-gradient-to-r from-green-400 to-emerald-500 rounded-full animate-ping"></div>
                )}
              </button>
              
              {/* Quality Metrics Toggle - Enhanced */}
              <button
                onClick={() => setShowMetrics(!showMetrics)}
                className={`group p-4 rounded-2xl text-white transition-all duration-500 hover:scale-110 transform relative overflow-hidden backdrop-blur-sm ${
                  showMetrics 
                    ? 'bg-gradient-to-br from-cyan-500 via-blue-500 to-indigo-600 shadow-cyan-500/40 shadow-xl border border-cyan-400/30' 
                    : 'bg-gradient-to-br from-slate-600 via-slate-700 to-slate-800 shadow-slate-500/40 shadow-xl border border-slate-400/30'
                }`}
                title={showMetrics ? 'Hide Performance Metrics 📊' : 'Show Performance Metrics 📈'}
              >
                <div className="absolute inset-0 bg-gradient-to-br from-white/30 to-transparent opacity-0 group-hover:opacity-100 transition-all duration-300"></div>
                <div className="absolute inset-0 animate-pulse bg-gradient-to-r from-transparent via-white/10 to-transparent opacity-0 group-hover:opacity-100"></div>
                {showMetrics ? <Activity size={22} className="drop-shadow-lg animate-pulse" /> : <TrendingUp size={22} className="drop-shadow-lg" />}
                {showMetrics && (
                  <div className="absolute -top-1 -right-1 w-3 h-3 bg-gradient-to-r from-cyan-400 to-blue-500 rounded-full animate-ping"></div>
                )}
              </button>
            </div>
          </div>
        </div>
      </div>
      
      {/* Bottom gradient line */}
      <div className="h-1 bg-gradient-to-r from-pink-500 via-purple-500 to-cyan-500"></div>
    </header>
  );
};

export default MagicalHeader;
