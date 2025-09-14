import React from 'react';
import MultimodalAnalysis from '../components/MultimodalAnalysis';

const Analysis: React.FC = () => {
  return (
    <div className="min-h-screen bg-gray-50">
      <div className="container mx-auto py-8">
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900">AI Fraud Analysis</h1>
          <p className="text-gray-600 mt-2">
            Use our advanced AI models to detect fraud in text, audio, and video content
          </p>
        </div>
        <MultimodalAnalysis />
      </div>
    </div>
  );
};

export default Analysis;
