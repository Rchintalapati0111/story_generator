import React from 'react';
import { Mic, MicOff, Volume2, VolumeX, Radio } from 'lucide-react';

const VoiceControls = ({ isRecording, onToggleRecording, soundEnabled, onToggleSound }) => {
  return (
    <div className="bg-theater-surface rounded-lg p-4 shadow-lg">
      <div className="flex items-center gap-2 mb-4">
        <Radio size={18} className="text-theater-accent" />
        <h3 className="font-semibold">Voice Controls</h3>
      </div>
      
      <div className="space-y-3">
        {/* Voice Recording */}
        <div className="flex items-center justify-between p-3 bg-theater-background rounded-lg">
          <div className="flex-1">
            <div className="font-medium">Voice Input</div>
            <div className="text-sm text-gray-400">
              {isRecording ? 'Recording your voice...' : 'Click to speak your story request'}
            </div>
          </div>
          <button
            onClick={onToggleRecording}
            className={`p-3 rounded-full transition-all duration-200 ${
              isRecording
                ? 'bg-red-500/20 text-red-400 recording-pulse'
                : 'bg-theater-accent/20 text-theater-accent hover:bg-theater-accent/30'
            }`}
          >
            {isRecording ? <MicOff size={20} /> : <Mic size={20} />}
          </button>
        </div>

        {/* Audio Output */}
        <div className="flex items-center justify-between p-3 bg-theater-background rounded-lg">
          <div className="flex-1">
            <div className="font-medium">Story Audio</div>
            <div className="text-sm text-gray-400">
              {soundEnabled ? 'Stories will be narrated aloud' : 'Silent mode - text only'}
            </div>
          </div>
          <button
            onClick={onToggleSound}
            className={`p-3 rounded-full transition-all duration-200 ${
              soundEnabled
                ? 'bg-theater-primary/20 text-theater-primary hover:bg-theater-primary/30'
                : 'bg-gray-600/20 text-gray-400 hover:bg-gray-600/30'
            }`}
          >
            {soundEnabled ? <Volume2 size={20} /> : <VolumeX size={20} />}
          </button>
        </div>

        {/* Recording Instructions */}
        {isRecording && (
          <div className="p-3 bg-red-500/10 border border-red-500/20 rounded-lg animate-fade-in">
            <div className="text-sm text-red-300">
              🎙️ <strong>Recording...</strong>
              <br />
              Speak clearly and click the microphone again when finished.
            </div>
          </div>
        )}

        {/* Voice Features */}
        <div className="pt-2 border-t border-gray-600/30">
          <h4 className="text-xs font-semibold text-theater-primary mb-2">🎭 Voice Features</h4>
          <div className="grid grid-cols-2 gap-2 text-xs">
            <div className="bg-theater-primary/10 p-2 rounded">
              <div className="font-medium">🎪 Multi-Character</div>
              <div className="text-gray-400">Different voices for each character</div>
            </div>
            <div className="bg-theater-accent/10 p-2 rounded">
              <div className="font-medium">🎵 Synchronized</div>
              <div className="text-gray-400">Audio timed with story beats</div>
            </div>
            <div className="bg-theater-secondary/10 p-2 rounded">
              <div className="font-medium">🎬 Dramatic</div>
              <div className="text-gray-400">Emotional voice acting</div>
            </div>
            <div className="bg-yellow-500/10 p-2 rounded">
              <div className="font-medium">👂 Interactive</div>
              <div className="text-gray-400">Voice commands supported</div>
            </div>
          </div>
        </div>

        {/* Audio Status */}
        <div className="text-xs text-gray-500 text-center pt-2 border-t border-gray-600/30">
          Audio Engine: {soundEnabled ? '🟢 Active' : '🔴 Disabled'}
        </div>
      </div>
    </div>
  );
};

export default VoiceControls;
