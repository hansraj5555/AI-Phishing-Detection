import React, { useState } from 'react';
import { Toaster } from 'react-hot-toast';
import Header from './components/Header';
import URLScanner from './components/URLScanner';
import Statistics from './components/Statistics';
import Results from './components/Results';

function App() {
  const [scanResults, setScanResults] = useState([]);
  const [stats, setStats] = useState({
    totalScans: 0,
    phishingDetected: 0,
    safeURLs: 0,
  });

  const handleScanComplete = (result) => {
    setScanResults([result, ...scanResults].slice(0, 10));
    
    setStats({
      totalScans: stats.totalScans + 1,
      phishingDetected: stats.phishingDetected + (result.is_phishing ? 1 : 0),
      safeURLs: stats.safeURLs + (result.is_phishing ? 0 : 1),
    });
  };

  return (
    <div className="min-h-screen">
      <Toaster position="top-right" />
      <Header />
      
      <main className="container mx-auto px-4 py-8 max-w-7xl">
        <Statistics stats={stats} />
        
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          <div className="lg:col-span-2">
            <URLScanner onScanComplete={handleScanComplete} />
          </div>
          <div className="lg:col-span-1">
            <Results results={scanResults} />
          </div>
        </div>
      </main>

      <footer className="glass-card border-t mt-16">
        <div className="container mx-auto px-4 py-6 text-center">
          <p className="text-sm text-gray-600">
            © 2025 Phishing Detector. AI-Powered Security System.
          </p>
        </div>
      </footer>
    </div>
  );
}

export default App;