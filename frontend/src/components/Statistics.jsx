import React from 'react';
import { Activity, Shield, AlertTriangle } from 'lucide-react';

const Statistics = ({ stats }) => {
  return (
    <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
      <div className="glass-card rounded-2xl p-6">
        <div className="flex items-center justify-between">
          <div>
            <p className="text-sm font-medium text-gray-500 mb-1">Total Scans</p>
            <p className="text-3xl font-bold text-gray-800">{stats.totalScans}</p>
          </div>
          <div className="bg-gradient-to-br from-blue-500 to-indigo-500 p-4 rounded-xl">
            <Activity className="w-8 h-8 text-white" />
          </div>
        </div>
      </div>

      <div className="glass-card rounded-2xl p-6">
        <div className="flex items-center justify-between">
          <div>
            <p className="text-sm font-medium text-gray-500 mb-1">Safe URLs</p>
            <p className="text-3xl font-bold text-green-600">{stats.safeURLs}</p>
          </div>
          <div className="bg-gradient-to-br from-green-500 to-emerald-500 p-4 rounded-xl">
            <Shield className="w-8 h-8 text-white" />
          </div>
        </div>
      </div>

      <div className="glass-card rounded-2xl p-6">
        <div className="flex items-center justify-between">
          <div>
            <p className="text-sm font-medium text-gray-500 mb-1">Phishing Detected</p>
            <p className="text-3xl font-bold text-red-600">{stats.phishingDetected}</p>
          </div>
          <div className="bg-gradient-to-br from-red-500 to-rose-500 p-4 rounded-xl">
            <AlertTriangle className="w-8 h-8 text-white" />
          </div>
        </div>
      </div>
    </div>
  );
};

export default Statistics;