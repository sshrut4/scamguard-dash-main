import React, { useState } from 'react';
import { Upload, FileText, Mic, Video, AlertTriangle, CheckCircle, XCircle, Download, FileDown } from 'lucide-react';
import ReportGeneration from './ReportGeneration';

interface AnalysisResult {
  success: boolean;
  analysis_type: string;
  input_data?: string;
  filename?: string;
  result: {
    label: string;
    confidence: number;
    risk_level: string;
    error?: string;
  };
  timestamp?: string;
}

const MultimodalAnalysis: React.FC = () => {
  const [textInput, setTextInput] = useState('');
  const [audioFile, setAudioFile] = useState<File | null>(null);
  const [videoFile, setVideoFile] = useState<File | null>(null);
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState<AnalysisResult[]>([]);
  const [caseId, setCaseId] = useState('');
  const [reportLoading, setReportLoading] = useState(false);

  const analyzeText = async () => {
    if (!textInput.trim()) return;
    
    setLoading(true);
    try {
      const response = await fetch('http://localhost:8000/multimodal/analyze/text', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text: textInput })
      });
      
      const result = await response.json();
      const enrichedResult = {
        ...result,
        input_data: textInput,
        timestamp: new Date().toISOString()
      };
      setResults(prev => [...prev, enrichedResult]);
    } catch (error) {
      console.error('Text analysis failed:', error);
    }
    setLoading(false);
  };

  const analyzeAudio = async () => {
    if (!audioFile) return;
    
    setLoading(true);
    const formData = new FormData();
    formData.append('file', audioFile);
    
    try {
      console.log('Analyzing audio file:', audioFile.name, audioFile.type);
      const response = await fetch('http://localhost:8000/multimodal/analyze/audio', {
        method: 'POST',
        body: formData
      });
      
      if (!response.ok) {
        throw new Error(`HTTP ${response.status}: ${response.statusText}`);
      }
      
      const result = await response.json();
      console.log('Audio analysis result:', result);
      
      const enrichedResult = {
        ...result,
        filename: audioFile.name,
        timestamp: new Date().toISOString()
      };
      setResults(prev => [...prev, enrichedResult]);
    } catch (error) {
      console.error('Audio analysis failed:', error);
      alert(`Audio analysis failed: ${error.message}`);
    }
    setLoading(false);
  };

  const analyzeVideo = async () => {
    if (!videoFile) return;
    
    setLoading(true);
    const formData = new FormData();
    formData.append('file', videoFile);
    
    try {
      console.log('Analyzing video file:', videoFile.name, videoFile.type);
      const response = await fetch('http://localhost:8000/multimodal/analyze/video', {
        method: 'POST',
        body: formData
      });
      
      if (!response.ok) {
        throw new Error(`HTTP ${response.status}: ${response.statusText}`);
      }
      
      const result = await response.json();
      console.log('Video analysis result:', result);
      
      const enrichedResult = {
        ...result,
        filename: videoFile.name,
        timestamp: new Date().toISOString()
      };
      setResults(prev => [...prev, enrichedResult]);
    } catch (error) {
      console.error('Video analysis failed:', error);
      alert(`Video analysis failed: ${error.message}`);
    }
    setLoading(false);
  };

  const analyzeMultimodal = async () => {
    if (!textInput.trim() && !audioFile && !videoFile) return;
    
    setLoading(true);
    const formData = new FormData();
    
    if (textInput.trim()) {
      formData.append('text', textInput);
    }
    if (audioFile) {
      formData.append('audio_file', audioFile);
    }
    if (videoFile) {
      formData.append('video_file', videoFile);
    }
    
    try {
      const response = await fetch('http://localhost:8000/multimodal/analyze/multimodal', {
        method: 'POST',
        body: formData
      });
      
      const result = await response.json();
      setResults(prev => [...prev, result]);
    } catch (error) {
      console.error('Multimodal analysis failed:', error);
    }
    setLoading(false);
  };

  const getRiskColor = (riskLevel: string) => {
    switch (riskLevel?.toLowerCase()) {
      case 'high': return 'text-red-600 bg-red-50';
      case 'medium': return 'text-yellow-600 bg-yellow-50';
      case 'low': return 'text-green-600 bg-green-50';
      default: return 'text-gray-600 bg-gray-50';
    }
  };

  const getRiskIcon = (riskLevel: string) => {
    switch (riskLevel?.toLowerCase()) {
      case 'high': return <XCircle className="w-5 h-5 text-red-600" />;
      case 'medium': return <AlertTriangle className="w-5 h-5 text-yellow-600" />;
      case 'low': return <CheckCircle className="w-5 h-5 text-green-600" />;
      default: return <AlertTriangle className="w-5 h-5 text-gray-600" />;
    }
  };

  return (
    <div className="max-w-4xl mx-auto p-6 space-y-6">
      <div className="bg-white rounded-lg shadow-lg p-6">
        <h2 className="text-2xl font-bold text-gray-900 mb-6 flex items-center">
          <AlertTriangle className="w-6 h-6 mr-2 text-blue-600" />
          Multi-Modal Fraud Detection
        </h2>

        {/* Text Analysis */}
        <div className="mb-6">
          <label className="block text-sm font-medium text-gray-700 mb-2">
            <FileText className="w-4 h-4 inline mr-1" />
            Text Analysis
          </label>
          <textarea
            value={textInput}
            onChange={(e) => setTextInput(e.target.value)}
            placeholder="Enter suspicious text message, email, or content..."
            className="w-full p-3 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            rows={4}
          />
          <button
            onClick={analyzeText}
            disabled={!textInput.trim() || loading}
            className="mt-2 px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            Analyze Text
          </button>
        </div>

        {/* Audio Analysis */}
        <div className="mb-6">
          <label className="block text-sm font-medium text-gray-700 mb-2">
            <Mic className="w-4 h-4 inline mr-1" />
            Audio Analysis
          </label>
          <input
            type="file"
            accept="audio/*"
            onChange={(e) => setAudioFile(e.target.files?.[0] || null)}
            className="w-full p-3 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-transparent"
          />
          <button
            onClick={analyzeAudio}
            disabled={!audioFile || loading}
            className="mt-2 px-4 py-2 bg-green-600 text-white rounded-md hover:bg-green-700 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            Analyze Audio
          </button>
        </div>

        {/* Video Analysis */}
        <div className="mb-6">
          <label className="block text-sm font-medium text-gray-700 mb-2">
            <Video className="w-4 h-4 inline mr-1" />
            Video Analysis
          </label>
          <input
            type="file"
            accept="video/*"
            onChange={(e) => setVideoFile(e.target.files?.[0] || null)}
            className="w-full p-3 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-transparent"
          />
          <button
            onClick={analyzeVideo}
            disabled={!videoFile || loading}
            className="mt-2 px-4 py-2 bg-purple-600 text-white rounded-md hover:bg-purple-700 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            Analyze Video
          </button>
        </div>

        {/* Combined Analysis */}
        <div className="mb-6 p-4 bg-gray-50 rounded-md">
          <h3 className="text-lg font-semibold text-gray-900 mb-2">Combined Multi-Modal Analysis</h3>
          <p className="text-sm text-gray-600 mb-3">
            Analyze multiple inputs together for enhanced fraud detection accuracy
          </p>
          <button
            onClick={analyzeMultimodal}
            disabled={(!textInput.trim() && !audioFile && !videoFile) || loading}
            className="px-6 py-3 bg-gradient-to-r from-blue-600 to-purple-600 text-white rounded-md hover:from-blue-700 hover:to-purple-700 disabled:opacity-50 disabled:cursor-not-allowed font-medium"
          >
            {loading ? 'Analyzing...' : 'Run Multi-Modal Analysis'}
          </button>
        </div>
      </div>

      {/* Results */}
      {results.length > 0 && (
        <div className="bg-white rounded-lg shadow-lg p-6">
          <h3 className="text-xl font-bold text-gray-900 mb-4">Analysis Results</h3>
          <div className="space-y-4">
            {results.map((result, index) => (
              <div key={index} className="border border-gray-200 rounded-md p-4">
                <div className="flex items-center justify-between mb-2">
                  <span className="text-sm font-medium text-gray-500 uppercase">
                    {result.analysis_type} Analysis
                  </span>
                  <div className={`px-3 py-1 rounded-full text-sm font-medium flex items-center ${getRiskColor(result.result?.risk_level)}`}>
                    {getRiskIcon(result.result?.risk_level)}
                    <span className="ml-1">{result.result?.risk_level || 'Unknown'} Risk</span>
                  </div>
                </div>
                
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  <div>
                    <span className="text-sm text-gray-500">Prediction:</span>
                    <p className="font-medium">{result.result?.label || 'Unknown'}</p>
                  </div>
                  <div>
                    <span className="text-sm text-gray-500">Confidence:</span>
                    <p className="font-medium">{((result.result?.confidence || 0) * 100).toFixed(1)}%</p>
                  </div>
                  <div>
                    <span className="text-sm text-gray-500">Status:</span>
                    <p className={`font-medium ${result.success ? 'text-green-600' : 'text-red-600'}`}>
                      {result.success ? 'Success' : 'Error'}
                    </p>
                  </div>
                </div>
                
                {result.result?.error && (
                  <div className="mt-2 p-2 bg-red-50 border border-red-200 rounded text-sm text-red-600">
                    Error: {result.result.error}
                  </div>
                )}
              </div>
            ))}
          </div>
          
        </div>
      )}

      {/* Report Generation */}
      <ReportGeneration 
        results={results} 
        onClearResults={() => setResults([])} 
      />
    </div>
  );
};

export default MultimodalAnalysis;
