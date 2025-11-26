import React from 'react';
import { Shield } from 'lucide-react';

const Header = () => {
  return (
    <header className="glass-card border-b sticky top-0 z-50">
      <div className="container mx-auto px-4 py-4 max-w-7xl">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="bg-gradient-to-br from-blue-600 to-indigo-600 p-3 rounded-xl shadow-lg">
              <Shield className="w-8 h-8 text-white" />
            </div>
            <div>
              <h1 className="text-2xl font-bold bg-gradient-to-r from-blue-600 to-indigo-600 bg-clip-text text-transparent">
                Phishing Detector
              </h1>
              <p className="text-sm text-gray-500">AI-Powered Security</p>
            </div>
          </div>
        </div>
      </div>
    </header>
  );
};

export default Header;