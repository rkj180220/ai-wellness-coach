import React, { useState, useRef } from 'react';
import { MicrophoneIcon, StopIcon, UploadIcon, PenIcon } from './Icons';

interface InputPanelProps {
  onAnalyze: (data: { text?: string; audio?: File }) => void;
  isLoading: boolean;
}

const InputPanel: React.FC<InputPanelProps> = ({ onAnalyze, isLoading }) => {
  const [activeTab, setActiveTab] = useState<'text' | 'audio' | 'upload'>('text');
  const [textInput, setTextInput] = useState('');
  const [isRecording, setIsRecording] = useState(false);
  const [recordingTime, setRecordingTime] = useState(0);
  const [audioFile, setAudioFile] = useState<File | null>(null);

  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const chunksRef = useRef<Blob[]>([]);
  const timerRef = useRef<NodeJS.Timeout | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const startRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const mediaRecorder = new MediaRecorder(stream);
      mediaRecorderRef.current = mediaRecorder;
      chunksRef.current = [];

      mediaRecorder.ondataavailable = (e) => {
        if (e.data.size > 0) {
          chunksRef.current.push(e.data);
        }
      };

      mediaRecorder.onstop = () => {
        const blob = new Blob(chunksRef.current, { type: 'audio/wav' });
        const file = new File([blob], 'recording.wav', { type: 'audio/wav' });
        setAudioFile(file);
        stream.getTracks().forEach(track => track.stop());
      };

      mediaRecorder.start();
      setIsRecording(true);
      setRecordingTime(0);

      timerRef.current = setInterval(() => {
        setRecordingTime(prev => prev + 1);
      }, 1000);
    } catch (error) {
      console.error('Error accessing microphone:', error);
      alert('Could not access microphone. Please check permissions.');
    }
  };

  const stopRecording = () => {
    if (mediaRecorderRef.current && isRecording) {
      mediaRecorderRef.current.stop();
      setIsRecording(false);
      if (timerRef.current) {
        clearInterval(timerRef.current);
      }
    }
  };

  const handleFileUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      setAudioFile(file);
    }
  };

  const handleSubmit = () => {
    if (activeTab === 'text' && textInput.trim()) {
      onAnalyze({ text: textInput });
    } else if ((activeTab === 'audio' || activeTab === 'upload') && audioFile) {
      onAnalyze({ audio: audioFile });
    }
  };

  const formatTime = (seconds: number) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  };

  const canSubmit = () => {
    if (activeTab === 'text') return textInput.trim().length > 0;
    if (activeTab === 'audio' || activeTab === 'upload') return audioFile !== null;
    return false;
  };

  return (
    <div className="card">
      <div className="card-header">
        <PenIcon />
        <h2 className="card-title">Share Your Wellness Check-in</h2>
      </div>

      <div className="tabs">
        <button
          className={`tab ${activeTab === 'text' ? 'active' : ''}`}
          onClick={() => setActiveTab('text')}
        >
          <PenIcon />
          Text
        </button>
        <button
          className={`tab ${activeTab === 'audio' ? 'active' : ''}`}
          onClick={() => setActiveTab('audio')}
        >
          <MicrophoneIcon />
          Record
        </button>
        <button
          className={`tab ${activeTab === 'upload' ? 'active' : ''}`}
          onClick={() => setActiveTab('upload')}
        >
          <UploadIcon />
          Upload Audio
        </button>
      </div>

      <div className="tab-content">
        {activeTab === 'text' && (
          <div className="form-group">
            <label className="form-label">
              How are you feeling today? Share your thoughts...
            </label>
            <textarea
              className="form-textarea"
              placeholder="Example: I slept 6 hours last night, skipped my morning workout, and feeling a bit anxious about work..."
              value={textInput}
              onChange={(e) => setTextInput(e.target.value)}
              disabled={isLoading}
            />
            <div style={{ marginTop: '8px', fontSize: '0.875rem', color: 'var(--text-secondary)' }}>
              {textInput.length} characters
            </div>
          </div>
        )}

        {activeTab === 'audio' && (
          <div className="form-group">
            <div style={{ textAlign: 'center', padding: '2rem' }}>
              {!isRecording && !audioFile && (
                <>
                  <p style={{ marginBottom: '1.5rem', color: 'var(--text-secondary)' }}>
                    Click the button below to start recording your wellness check-in
                  </p>
                  <button
                    className="btn btn-primary"
                    onClick={startRecording}
                    disabled={isLoading}
                    style={{ fontSize: '1.125rem', padding: '1rem 2rem' }}
                  >
                    <MicrophoneIcon />
                    Start Recording
                  </button>
                </>
              )}

              {isRecording && (
                <>
                  <div style={{ fontSize: '3rem', fontWeight: 'bold', color: 'var(--danger-color)', marginBottom: '1rem' }}>
                    {formatTime(recordingTime)}
                  </div>
                  <div className="recording-indicator" style={{
                    width: '64px',
                    height: '64px',
                    background: 'var(--danger-color)',
                    borderRadius: '50%',
                    margin: '0 auto 1.5rem',
                    animation: 'pulse 1.5s infinite'
                  }} />
                  <button
                    className="btn btn-secondary"
                    onClick={stopRecording}
                    style={{ fontSize: '1.125rem', padding: '1rem 2rem', background: 'var(--danger-color)' }}
                  >
                    <StopIcon />
                    Stop Recording
                  </button>
                </>
              )}

              {!isRecording && audioFile && (
                <div className="alert alert-success">
                  <span>✓ Recording saved: {audioFile.name} ({(audioFile.size / 1024).toFixed(1)} KB)</span>
                  <button
                    className="btn btn-outline"
                    onClick={() => {
                      setAudioFile(null);
                      setRecordingTime(0);
                    }}
                    style={{ marginLeft: 'auto', padding: '0.5rem 1rem' }}
                  >
                    Record Again
                  </button>
                </div>
              )}
            </div>
          </div>
        )}

        {activeTab === 'upload' && (
          <div className="form-group">
            <div style={{ textAlign: 'center', padding: '2rem' }}>
              <input
                ref={fileInputRef}
                type="file"
                accept="audio/*"
                onChange={handleFileUpload}
                style={{ display: 'none' }}
              />
              {!audioFile ? (
                <>
                  <p style={{ marginBottom: '1.5rem', color: 'var(--text-secondary)' }}>
                    Upload an audio file of your wellness check-in
                  </p>
                  <button
                    className="btn btn-primary"
                    onClick={() => fileInputRef.current?.click()}
                    disabled={isLoading}
                    style={{ fontSize: '1.125rem', padding: '1rem 2rem' }}
                  >
                    <UploadIcon />
                    Choose Audio File
                  </button>
                </>
              ) : (
                <div className="alert alert-success">
                  <span>✓ File selected: {audioFile.name} ({(audioFile.size / 1024).toFixed(1)} KB)</span>
                  <button
                    className="btn btn-outline"
                    onClick={() => setAudioFile(null)}
                    style={{ marginLeft: 'auto', padding: '0.5rem 1rem' }}
                  >
                    Choose Different File
                  </button>
                </div>
              )}
            </div>
          </div>
        )}
      </div>

      <div style={{ marginTop: '1.5rem', textAlign: 'center' }}>
        <button
          className="btn btn-primary"
          onClick={handleSubmit}
          disabled={!canSubmit() || isLoading}
          style={{ fontSize: '1.125rem', padding: '1rem 3rem' }}
        >
          {isLoading ? (
            <>
              <div className="spinner" style={{ width: '20px', height: '20px', borderWidth: '2px' }} />
              Analyzing...
            </>
          ) : (
            <>
              Analyze Wellness
            </>
          )}
        </button>
      </div>
    </div>
  );
};

export default InputPanel;

