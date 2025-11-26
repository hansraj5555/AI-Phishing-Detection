import React, { useState } from 'react';
import { Search, AlertCircle, CheckCircle, Loader } from 'lucide-react';
import toast from 'react-hot-toast';
import axios from 'axios';

const URLScanner = ({ onScanComplete }) => {
  const [url, setUrl] = useState('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);

  const handleScan = async (e) => {
    e.preventDefault();
    
    if (!url.trim()) {
      toast.error('Please enter a URL');
      return;
    }

    setLoading(true);
    setResult(null);

    try {
      const response = await axios.post('/api/v1/check-url', {
        url: url.trim()
      });

      setResult(response.data);
      onScanComplete(response.data);

      if (response.data.is_phishing) {
        toast.error(`⚠️ ${response.data.risk_level} RISK DETECTED!`);
      } else {
        toast.success('✅ URL appears safe');
      }
    } catch (error) {
      console.error('Scan error:', error);
      toast.error('Failed to scan URL. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="glass-card rounded-2xl p-8">
      <div className="flex items-center gap-3 mb-6">
        <div className="bg-gradient-to-br from-blue-500 to-indigo-500 p-2 rounded-lg">
          <Search className="w-6 h-6 text-white" />
        </div>
        <h2 className="text-2xl font-bold text-gray-800">Scan URL</h2>
      </div>

      <form onSubmit={handleScan} className="space-y-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Enter URL to scan
          </label>
          <input
            type="text"
            value={url}
            onChange={(e) => setUrl(e.target.value)}
            placeholder="https://example.com"
            className="input-field"
            disabled={loading}
          />
        </div>

        <button
          type="submit"
          disabled={loading}
          className={`w-full btn-primary flex items-center justify-center gap-2 ${
            loading ? 'opacity-75 cursor-not-allowed' : ''
          }`}
        >
          {loading ? (
            <>
              <Loader className="w-5 h-5 animate-spin" />
              Scanning...
            </>
          ) : (
            <>
              <Search className="w-5 h-5" />
              Scan URL
            </>
          )}
        </button>
      </form>

      {result && (
        <div className="mt-8 space-y-4">
          <div className="flex justify-center">
            <div className="relative w-32 h-32">
              <div className="absolute inset-0 flex flex-col items-center justify-center">
                <span className="text-4xl font-bold text-gray-800">
                  {result.risk_score}
                </span>
                <span className="text-sm text-gray-500">Risk Score</span>
              </div>
            </div>
          </div>

          <div className={`p-6 rounded-xl border-2 ${
            result.is_phishing 
              ? 'bg-red-50 border-red-200' 
              : 'bg-green-50 border-green-200'
          }`}>
            <div className="flex items-start gap-4">
              {result.is_phishing ? (
                <AlertCircle className="w-8 h-8 text-red-600 flex-shrink-0" />
              ) : (
                <CheckCircle className="w-8 h-8 text-green-600 flex-shrink-0" />
              )}
              <div>
                <h3 className={`text-xl font-bold mb-2 ${
                  result.is_phishing ? 'text-red-800' : 'text-green-800'
                }`}>
                  {result.is_phishing ? '⚠️ Phishing Detected!' : '✅ URL Appears Safe'}
                </h3>
                <p className={`mb-3 ${
                  result.is_phishing ? 'text-red-700' : 'text-green-700'
                }`}>
                  {result.is_phishing 
                    ? 'This URL shows signs of phishing. Do not enter personal information.'
                    : 'This URL appears legitimate. However, always exercise caution.'}
                </p>
                
                <div className="flex flex-wrap gap-2">
                  <span className={`px-3 py-1 rounded-full text-xs font-semibold ${
                    result.risk_level === 'CRITICAL' ? 'bg-red-200 text-red-800' :
                    result.risk_level === 'HIGH' ? 'bg-orange-200 text-orange-800' :
                    result.risk_level === 'MEDIUM' ? 'bg-yellow-200 text-yellow-800' :
                    'bg-green-200 text-green-800'
                  }`}>
                    {result.risk_level} RISK
                  </span>
                  <span className="px-3 py-1 rounded-full text-xs font-semibold bg-gray-100 text-gray-800">
                    {(result.confidence * 100).toFixed(1)}% Confidence
                  </span>
                </div>
              </div>
            </div>
          </div>

          <div className="p-4 bg-gray-50 rounded-xl border border-gray-200">
            <p className="text-sm font-medium text-gray-700 mb-2">Scanned URL:</p>
            <p className="text-sm text-gray-600 break-all font-mono bg-white p-3 rounded-lg border">
              {result.url}
            </p>
          </div>
        </div>
      )}
    </div>
  );
};

export default URLScanner;