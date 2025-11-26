import React from 'react';
import { History, Shield, AlertTriangle, Clock } from 'lucide-react';

const Results = ({ results }) => {
  if (results.length === 0) {
    return (
      <div className="glass-card rounded-2xl p-8">
        <div className="flex items-center gap-3 mb-6">
          <div className="bg-gradient-to-br from-purple-500 to-pink-500 p-2 rounded-lg">
            <History className="w-6 h-6 text-white" />
          </div>
          <h2 className="text-2xl font-bold text-gray-800">Recent Scans</h2>
        </div>
        
        <div className="text-center py-12">
          <div className="inline-flex items-center justify-center w-16 h-16 bg-gray-100 rounded-full mb-4">
            <Clock className="w-8 h-8 text-gray-400" />
          </div>
          <p className="text-gray-500">No scans yet</p>
          <p className="text-sm text-gray-400 mt-2">Start scanning URLs to see results here</p>
        </div>
      </div>
    );
  }

  return (
    <div className="glass-card rounded-2xl p-6 sticky top-24">
      <div className="flex items-center gap-3 mb-6">
        <div className="bg-gradient-to-br from-purple-500 to-pink-500 p-2 rounded-lg">
          <History className="w-6 h-6 text-white" />
        </div>
        <h2 className="text-xl font-bold text-gray-800">Recent Scans</h2>
      </div>

      <div className="space-y-3 max-h-[600px] overflow-y-auto">
        {results.map((result, index) => (
          <div
            key={index}
            className={`p-4 rounded-xl border-2 ${
              result.is_phishing
                ? 'bg-red-50 border-red-200'
                : 'bg-green-50 border-green-200'
            }`}
          >
            <div className="flex items-start gap-3">
              {result.is_phishing ? (
                <AlertTriangle className="w-5 h-5 text-red-600 flex-shrink-0 mt-0.5" />
              ) : (
                <Shield className="w-5 h-5 text-green-600 flex-shrink-0 mt-0.5" />
              )}
              <div className="flex-1 min-w-0">
                <p className={`font-semibold text-sm mb-1 ${
                  result.is_phishing ? 'text-red-800' : 'text-green-800'
                }`}>
                  {result.is_phishing ? 'Phishing' : 'Safe'}
                </p>
                <p className="text-xs text-gray-600 truncate mb-2" title={result.url}>
                  {result.url}
                </p>
                <div className="flex items-center gap-2">
                  <span className={`px-2 py-0.5 rounded-full text-xs font-medium ${
                    result.risk_level === 'CRITICAL' ? 'bg-red-200 text-red-800' :
                    result.risk_level === 'HIGH' ? 'bg-orange-200 text-orange-800' :
                    result.risk_level === 'MEDIUM' ? 'bg-yellow-200 text-yellow-800' :
                    'bg-green-200 text-green-800'
                  }`}>
                    {result.risk_level}
                  </span>
                  <span className="text-xs text-gray-500">
                    {result.risk_score}%
                  </span>
                </div>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default Results;