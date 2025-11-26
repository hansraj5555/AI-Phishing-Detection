import React, { useState } from 'react';
import { Upload, FileText, Loader, Download, Trash2 } from 'lucide-react';
import toast from 'react-hot-toast';
import axios from 'axios';

const BatchScanner = ({ onScanComplete }) => {
  const [urls, setUrls] = useState('');
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState(null);

  const handleScan = async () => {
    const urlList = urls
      .split('\n')
      .map(u => u.trim())
      .filter(u => u.length > 0);

    if (urlList.length === 0) {
      toast.error('Please enter at least one URL');
      return;
    }

    if (urlList.length > 100) {
      toast.error('Maximum 100 URLs allowed per batch');
      return;
    }

    setLoading(true);
    setResults(null);

    try {
      const response = await axios.post('/api/v1/check-batch', {
        urls: urlList
      });

      setResults(response.data);
      onScanComplete(response.data.results);
      
      toast.success(`✅ Scanned ${response.data.total_urls} URLs`);
    } catch (error) {
      console.error('Batch scan error:', error);
      toast.error('Failed to scan URLs. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleFileUpload = (e) => {
    const file = e.target.files[0];
    if (!file) return;

    const reader = new FileReader();
    reader.onload = (event) => {
      setUrls(event.target.result);
      toast.success('File loaded successfully');
    };
    reader.readAsText(file);
  };

  const exportResults = () => {
    if (!results) return;

    const csv = [
      'URL,Is Phishing,Risk Level,Risk Score,Confidence',
      ...results.results.map(r => 
        `"${r.url}",${r.is_phishing},${r.risk_level},${r.risk_score},${(r.confidence * 100).toFixed(2)}`
      )
    ].join('\n');

    const blob = new Blob([csv], { type: 'text/csv' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `phishing-scan-${Date.now()}.csv`;
    a.click();
    
    toast.success('Results exported successfully');
  };

  return (
    <div className="glass-card rounded-2xl p-8">
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-3">
          <div className="bg-gradient-to-br from-purple-500 to-pink-500 p-2 rounded-lg">
            <Upload className="w-6 h-6 text-white" />
          </div>
          <h2 className="text-2xl font-bold text-gray-800">Batch Scan</h2>
        </div>
        
        {results && (
          <button
            onClick={exportResults}
            className="flex items-center gap-2 px-4 py-2 bg-green-600 hover:bg-green-700 text-white rounded-lg transition-colors"
          >
            <Download className="w-4 h-4" />
            Export CSV
          </button>
        )}
      </div>

      <div className="space-y-4">
        {/* File Upload */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Upload URL List (optional)
          </label>
          <div className="relative">
            <input
              type="file"
              accept=".txt,.csv"
              onChange={handleFileUpload}
              className="hidden"
              id="file-upload"
              disabled={loading}
            />
            <label
              htmlFor="file-upload"
              className="flex items-center justify-center gap-2 w-full p-4 border-2 border-dashed border-gray-300 rounded-xl hover:border-blue-500 cursor-pointer transition-colors"
            >
              <FileText className="w-5 h-5 text-gray-400" />
              <span className="text-gray-600">Click to upload .txt or .csv file</span>
            </label>
          </div>
        </div>

        {/* Manual Input */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Or enter URLs manually (one per line)
          </label>
          <textarea
            value={urls}
            onChange={(e) => setUrls(e.target.value)}
            placeholder="https://example1.com&#10;https://example2.com&#10;https://example3.com"
            rows={10}
            className="input-field font-mono text-sm resize-none"
            disabled={loading}
          />
          <div className="flex items-center justify-between mt-2">
            <p className="text-sm text-gray-500">
              {urls.split('\n').filter(u => u.trim()).length} URLs • Max 100
            </p>
            {urls && (
              <button
                onClick={() => setUrls('')}
                className="text-sm text-red-600 hover:text-red-700 flex items-center gap-1"
              >
                <Trash2 className="w-4 h-4" />
                Clear
              </button>
            )}
          </div>
        </div>

        <button
          onClick={handleScan}
          disabled={loading || !urls.trim()}
          className={`w-full btn-primary flex items-center justify-center gap-2 ${
            (loading || !urls.trim()) ? 'opacity-75 cursor-not-allowed' : ''
          }`}
        >
          {loading ? (
            <>
              <Loader className="w-5 h-5 animate-spin" />
              Scanning {urls.split('\n').filter(u => u.trim()).length} URLs...
            </>
          ) : (
            <>
              <Upload className="w-5 h-5" />
              Scan Batch
            </>
          )}
        </button>
      </div>

      {/* Results Summary */}
      {results && (
        <div className="mt-8 space-y-4 animate-in fade-in duration-500">
          <div className="grid grid-cols-3 gap-4">
            <div className="p-4 bg-gray-50 rounded-xl border border-gray-200 text-center">
              <p className="text-2xl font-bold text-gray-800">{results.total_urls}</p>
              <p className="text-sm text-gray-600">Total Scanned</p>
            </div>
            <div className="p-4 bg-green-50 rounded-xl border border-green-200 text-center">
              <p className="text-2xl font-bold text-green-600">{results.legitimate_count}</p>
              <p className="text-sm text-green-700">Safe</p>
            </div>
            <div className="p-4 bg-red-50 rounded-xl border border-red-200 text-center">
              <p className="text-2xl font-bold text-red-600">{results.phishing_count}</p>
              <p className="text-sm text-red-700">Phishing</p>
            </div>
          </div>

          <div className="p-4 bg-blue-50 rounded-xl border border-blue-200">
            <p className="text-sm text-blue-700">
              ⚡ Completed in {results.processing_time.toFixed(2)}s 
              ({(results.processing_time / results.total_urls).toFixed(3)}s per URL)
            </p>
          </div>

          {/* Detailed Results */}
          <div className="max-h-96 overflow-y-auto space-y-2">
            {results.results.map((result, index) => (
              <div
                key={index}
                className={`p-3 rounded-lg border ${
                  result.is_phishing
                    ? 'bg-red-50 border-red-200'
                    : 'bg-green-50 border-green-200'
                }`}
              >
                <div className="flex items-center justify-between">
                  <div className="flex-1 min-w-0">
                    <p className="text-xs font-mono text-gray-600 truncate" title={result.url}>
                      {result.url}
                    </p>
                  </div>
                  <div className="flex items-center gap-2 ml-2">
                    <span className={`px-2 py-1 rounded text-xs font-medium ${
                      result.is_phishing
                        ? 'bg-red-200 text-red-800'
                        : 'bg-green-200 text-green-800'
                    }`}>
                      {result.is_phishing ? 'PHISHING' : 'SAFE'}
                    </span>
                    <span className="text-xs text-gray-500">
                      {result.risk_score}%
                    </span>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

export default BatchScanner;