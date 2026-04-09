import React, { useState } from 'react';
import axios from 'axios';
import { ShieldCheckIcon, ExclamationTriangleIcon, CheckCircleIcon, XCircleIcon } from '@heroicons/react/24/solid';

const API_BASE_URL = 'http://localhost:8000/api';

function App() {
  const [content, setContent] = useState('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  const handleScan = async () => {
    if (!content.trim()) return;

    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const response = await axios.post(`${API_BASE_URL}/scan/`, {
        content: content,
        source_type: 'prompt'
      });
      setResult(response.data);
    } catch (err) {
      setError('Failed to analyze content. Please try again.');
      console.error('Scan error:', err);
    } finally {
      setLoading(false);
    }
  };

  const getRiskLevel = (score) => {
    if (score >= 8) return { level: 'Critical', color: 'bg-red-600' };
    if (score >= 6) return { level: 'High', color: 'bg-orange-500' };
    if (score >= 4) return { level: 'Medium', color: 'bg-yellow-500' };
    if (score >= 2) return { level: 'Low', color: 'bg-blue-500' };
    return { level: 'Safe', color: 'bg-green-500' };
  };

  const getSeverityColor = (severity) => {
    const colors = {
      critical: 'bg-red-600 text-white',
      high: 'bg-orange-500 text-white',
      medium: 'bg-yellow-500 text-black',
      low: 'bg-blue-500 text-white',
      info: 'bg-gray-500 text-white'
    };
    return colors[severity.toLowerCase()] || 'bg-gray-500 text-white';
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm">
        <div className="max-w-7xl mx-auto px-4 py-6 sm:px-6 lg:px-8">
          <div className="flex items-center space-x-3">
            <ShieldCheckIcon className="h-10 w-10 text-blue-600" />
            <div>
              <h1 className="text-2xl font-bold text-gray-900">TrustRail AI</h1>
              <p className="text-sm text-gray-500">AI-Powered Security Analysis Platform</p>
            </div>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 py-8 sm:px-6 lg:px-8">
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          {/* Input Section */}
          <div className="bg-white rounded-lg shadow p-6">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">
              Code / Prompt Analysis
            </h2>
            <textarea
              value={content}
              onChange={(e) => setContent(e.target.value)}
              placeholder="Paste your code, prompt, or agent conversation here..."
              className="w-full h-96 p-4 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 font-mono text-sm resize-none"
            />
            <button
              onClick={handleScan}
              disabled={loading || !content.trim()}
              className="mt-4 w-full bg-blue-600 text-white py-3 px-4 rounded-lg font-medium hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors flex items-center justify-center space-x-2"
            >
              {loading ? (
                <>
                  <svg className="animate-spin h-5 w-5" viewBox="0 0 24 24">
                    <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
                    <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
                  </svg>
                  <span>Analyzing...</span>
                </>
              ) : (
                <>
                  <ShieldCheckIcon className="h-5 w-5" />
                  <span>Run Security Scan</span>
                </>
              )}
            </button>
          </div>

          {/* Results Section */}
          <div className="bg-white rounded-lg shadow p-6">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">
              Analysis Results
            </h2>

            {error && (
              <div className="bg-red-50 border border-red-200 rounded-lg p-4 mb-4">
                <div className="flex items-center space-x-2 text-red-800">
                  <XCircleIcon className="h-5 w-5" />
                  <span>{error}</span>
                </div>
              </div>
            )}

            {loading && (
              <div className="flex items-center justify-center h-96">
                <div className="text-center">
                  <svg className="animate-spin h-12 w-12 text-blue-600 mx-auto mb-4" viewBox="0 0 24 24">
                    <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
                    <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
                  </svg>
                  <p className="text-gray-600">Analyzing content...</p>
                </div>
              </div>
            )}

            {!result && !loading && !error && (
              <div className="flex items-center justify-center h-96">
                <div className="text-center text-gray-500">
                  <ShieldCheckIcon className="h-16 w-16 mx-auto mb-4 text-gray-300" />
                  <p>Enter code or prompt to begin analysis</p>
                </div>
              </div>
            )}

            {result && (
              <div className="space-y-6">
                {/* Risk Score */}
                <div className="bg-gray-50 rounded-lg p-4">
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-sm font-medium text-gray-600">Risk Score</span>
                    <span className={`px-3 py-1 rounded-full text-sm font-semibold text-white ${getRiskLevel(result.risk_score).color}`}>
                      {getRiskLevel(result.risk_score).level} ({result.risk_score}/10)
                    </span>
                  </div>
                  <div className="w-full bg-gray-200 rounded-full h-3">
                    <div
                      className={`h-3 rounded-full ${getRiskLevel(result.risk_score).color}`}
                      style={{ width: `${(result.risk_score / 10) * 100}%` }}
                    />
                  </div>
                </div>

                {/* Summary Stats */}
                <div className="grid grid-cols-3 gap-4">
                  <div className="bg-gray-50 rounded-lg p-3 text-center">
                    <div className="text-2xl font-bold text-gray-900">{result.total_findings}</div>
                    <div className="text-xs text-gray-500">Total Findings</div>
                  </div>
                  <div className="bg-gray-50 rounded-lg p-3 text-center">
                    <div className="text-2xl font-bold text-red-600">
                      {result.findings_by_severity.high || 0}
                    </div>
                    <div className="text-xs text-gray-500">High Risk</div>
                  </div>
                  <div className="bg-gray-50 rounded-lg p-3 text-center">
                    <div className="text-2xl font-bold text-green-600">
                      {result.findings_by_severity.medium || 0}
                    </div>
                    <div className="text-xs text-gray-500">Medium</div>
                  </div>
                </div>

                {/* Findings */}
                {result.detailed_findings.length > 0 && (
                  <div>
                    <h3 className="text-sm font-semibold text-gray-900 mb-3">Detailed Findings</h3>
                    <div className="space-y-3">
                      {result.detailed_findings.map((finding) => (
                        <div key={finding.id} className="border border-gray-200 rounded-lg p-4">
                          <div className="flex items-start justify-between mb-2">
                            <div>
                              <h4 className="font-medium text-gray-900">{finding.title}</h4>
                              <p className="text-sm text-gray-600 mt-1">{finding.description}</p>
                            </div>
                            <span className={`px-2 py-1 rounded text-xs font-medium ${getSeverityColor(finding.severity)}`}>
                              {finding.severity}
                            </span>
                          </div>
                          <div className="flex items-center space-x-4 text-xs text-gray-500">
                            <span>Location: {finding.location}</span>
                            <span>Confidence: {Math.round(finding.confidence * 100)}%</span>
                          </div>
                          {finding.evidence && (
                            <div className="mt-2 bg-gray-50 rounded p-2 font-mono text-xs text-gray-700 overflow-x-auto">
                              <pre>{finding.evidence}</pre>
                            </div>
                          )}
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {/* No Findings */}
                {result.total_findings === 0 && (
                  <div className="text-center py-8">
                    <CheckCircleIcon className="h-16 w-16 text-green-500 mx-auto mb-4" />
                    <h3 className="text-lg font-medium text-gray-900">No Issues Found</h3>
                    <p className="text-gray-500 mt-1">Your content appears to be secure</p>
                  </div>
                )}
              </div>
            )}
          </div>
        </div>
      </main>
    </div>
  );
}

export default App;