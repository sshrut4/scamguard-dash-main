import React, { useState } from 'react';
import { Download, FileDown, FileText, AlertTriangle } from 'lucide-react';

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

interface ReportGenerationProps {
  results: AnalysisResult[];
  onClearResults: () => void;
}

const ReportGeneration: React.FC<ReportGenerationProps> = ({ results, onClearResults }) => {
  const [loading, setLoading] = useState(false);
  const [caseId, setCaseId] = useState('');

  const generateCaseId = async () => {
    try {
      const response = await fetch('http://localhost:8000/reports/generate/case-id', {
        method: 'POST'
      });
      const data = await response.json();
      setCaseId(data.case_id);
    } catch (error) {
      console.error('Failed to generate case ID:', error);
      setCaseId(`CASE${Date.now()}`);
    }
  };

  const downloadReportDirect = async (format: 'pdf' | 'word') => {
    if (results.length === 0) {
      alert('No analysis results to generate report');
      return;
    }

    if (!caseId) {
      await generateCaseId();
    }

    const reportData = {
      case_id: caseId || `CASE${Date.now()}`,
      analysis_results: results.map(result => ({
        analysis_type: result.analysis_type,
        input_data: result.input_data,
        filename: result.filename,
        result: result.result,
        timestamp: result.timestamp || new Date().toISOString()
      })),
      user_info: {
        generated_by: 'ScamGuard System',
        session_id: `SESSION_${Date.now()}`
      },
      additional_notes: `Report generated from ${results.length} analysis result(s). This report contains fraud detection analysis performed by AI models.`
    };

    // Use window.open to trigger download in new tab
    const endpoint = format === 'pdf' ? 'http://localhost:8000/reports/generate/pdf' : 'http://localhost:8000/reports/generate/word';
    
    try {
      const response = await fetch(endpoint, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(reportData)
      });

      if (response.ok) {
        const blob = await response.blob();
        const url = URL.createObjectURL(blob);
        window.open(url, '_blank');
        setTimeout(() => URL.revokeObjectURL(url), 1000);
      } else {
        throw new Error(`HTTP ${response.status}`);
      }
    } catch (error) {
      console.error('Direct download failed:', error);
      alert(`Failed to download ${format.toUpperCase()} report`);
    }
  };

  const downloadReport = async (format: 'pdf' | 'word') => {
    if (results.length === 0) {
      alert('No analysis results to generate report');
      return;
    }

    if (!caseId) {
      await generateCaseId();
    }

    setLoading(true);
    try {
      const reportData = {
        case_id: caseId || `CASE${Date.now()}`,
        analysis_results: results.map(result => ({
          analysis_type: result.analysis_type,
          input_data: result.input_data,
          filename: result.filename,
          result: result.result,
          timestamp: result.timestamp || new Date().toISOString()
        })),
        user_info: {
          generated_by: 'ScamGuard System',
          session_id: `SESSION_${Date.now()}`
        },
        additional_notes: `Report generated from ${results.length} analysis result(s). This report contains fraud detection analysis performed by AI models.`
      };

      console.log(`Requesting ${format.toUpperCase()} report with data:`, reportData);

      const endpoint = format === 'pdf' ? 'http://localhost:8000/reports/generate/pdf' : 'http://localhost:8000/reports/generate/word';
      console.log(`Making request to: ${endpoint}`);
      
      const response = await fetch(endpoint, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(reportData)
      });

      console.log(`Response status: ${response.status}`);
      console.log(`Response headers:`, Object.fromEntries(response.headers.entries()));

      if (!response.ok) {
        const errorText = await response.text();
        throw new Error(`Failed to generate ${format.toUpperCase()} report: ${errorText}`);
      }

      // Get the filename from Content-Disposition header
      const contentDisposition = response.headers.get('content-disposition');
      let filename = `fraud_report_${reportData.case_id}.${format === 'pdf' ? 'pdf' : 'docx'}`;
      if (contentDisposition) {
        const filenameMatch = contentDisposition.match(/filename[^;=\n]*=((['"]).*?\2|[^;\n]*)/);
        if (filenameMatch && filenameMatch[1]) {
          filename = filenameMatch[1].replace(/['"]/g, '');
        }
      }

      // Check content type to debug the issue
      const contentType = response.headers.get('content-type');
      console.log(`Content-Type: ${contentType}`);
      
      if (contentType && contentType.includes('application/json')) {
        // If it's JSON, log the error and show it to user
        const jsonResponse = await response.json();
        console.error('Server returned JSON instead of file:', jsonResponse);
        throw new Error(`Server returned JSON instead of ${format} file: ${JSON.stringify(jsonResponse)}`);
      }

      // Download the file as blob
      const blob = await response.blob();
      console.log(`Blob size: ${blob.size} bytes, type: ${blob.type}`);
      
      // Create download link
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.style.display = 'none';
      a.href = url;
      a.download = filename;
      
      // Trigger download
      document.body.appendChild(a);
      a.click();
      
      // Cleanup
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
      
      console.log(`${format.toUpperCase()} report downloaded successfully: ${filename}`);

    } catch (error) {
      console.error(`${format.toUpperCase()} generation failed:`, error);
      alert(`Failed to generate ${format.toUpperCase()} report. Please try again.`);
    }
    setLoading(false);
  };

  React.useEffect(() => {
    if (results.length > 0 && !caseId) {
      generateCaseId();
    }
  }, [results.length]);

  if (results.length === 0) {
    return null;
  }

  return (
    <div className="bg-white rounded-lg shadow-lg p-6 mt-6">
      <h3 className="text-xl font-bold text-gray-900 mb-4 flex items-center">
        <FileText className="w-5 h-5 mr-2 text-blue-600" />
        Generate Report
      </h3>
      
      <div className="mb-4 p-4 bg-blue-50 border border-blue-200 rounded-md">
        <div className="flex items-center mb-2">
          <AlertTriangle className="w-4 h-4 text-blue-600 mr-2" />
          <span className="text-sm font-medium text-blue-800">Report Summary</span>
        </div>
        <p className="text-sm text-blue-700">
          {results.length} analysis result(s) ready for report generation
        </p>
        {caseId && (
          <p className="text-xs text-blue-600 mt-1">Case ID: {caseId}</p>
        )}
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <button
          onClick={() => {
            const url = `http://localhost:8000/reports/download/pdf/${caseId || 'SAMPLE'}`;
            console.log('Opening PDF URL:', url);
            window.location.href = url;
          }}
          disabled={results.length === 0}
          className="flex items-center gap-2 px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          <FileText className="w-4 h-4" />
          Download PDF Report
        </button>
        
        <button
          onClick={() => {
            const url = `http://localhost:8000/reports/download/word/${caseId || 'SAMPLE'}`;
            console.log('Opening Word URL:', url);
            window.location.href = url;
          }}
          disabled={results.length === 0}
          className="flex items-center gap-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          <Download className="w-4 h-4" />
          Download Word Report
        </button>
      </div>

      <div className="mt-4 pt-4 border-t border-gray-200">
        <button
          onClick={onClearResults}
          className="px-4 py-2 text-gray-600 border border-gray-300 rounded-md hover:bg-gray-50 text-sm"
        >
          Clear Results
        </button>
      </div>
    </div>
  );
};

export default ReportGeneration;
