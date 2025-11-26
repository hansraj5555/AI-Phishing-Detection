import React from 'react';
import { Brain, Search, Shield, Zap, Database, TrendingUp } from 'lucide-react';

const HowItWorks = () => {
  const features = [
    {
      icon: <Search className="w-6 h-6" />,
      title: 'URL Analysis',
      description: 'Extracts 34+ features from URLs including length, structure, keywords, and patterns.',
      color: 'from-blue-500 to-indigo-500'
    },
    {
      icon: <Brain className="w-6 h-6" />,
      title: 'ML Detection',
      description: 'Uses XGBoost and Random Forest models trained on 10,000+ phishing samples.',
      color: 'from-purple-500 to-pink-500'
    },
    {
      icon: <Zap className="w-6 h-6" />,
      title: 'Real-time Results',
      description: 'Get instant predictions in < 100ms with 97%+ accuracy.',
      color: 'from-orange-500 to-red-500'
    },
    {
      icon: <Shield className="w-6 h-6" />,
      title: 'Risk Scoring',
      description: 'Provides detailed risk levels (Critical, High, Medium, Low) with confidence scores.',
      color: 'from-green-500 to-emerald-500'
    }
  ];

  const steps = [
    {
      number: '1',
      title: 'Submit URL',
      description: 'Enter a suspicious URL or upload a batch of URLs to analyze.'
    },
    {
      number: '2',
      title: 'Feature Extraction',
      description: 'System analyzes URL structure, domain properties, and lexical patterns.'
    },
    {
      number: '3',
      title: 'ML Prediction',
      description: 'Trained models evaluate features and calculate phishing probability.'
    },
    {
      number: '4',
      title: 'Get Results',
      description: 'Receive detailed risk assessment with actionable recommendations.'
    }
  ];

  return (
    <div className="glass-card rounded-2xl p-8">
      <div className="flex items-center gap-3 mb-8">
        <div className="bg-gradient-to-br from-blue-500 to-indigo-500 p-2 rounded-lg">
          <Brain className="w-6 h-6 text-white" />
        </div>
        <h2 className="text-2xl font-bold text-gray-800">How It Works</h2>
      </div>

      {/* Overview */}
      <div className="mb-8 p-6 bg-gradient-to-r from-blue-50 to-indigo-50 rounded-xl border border-blue-200">
        <h3 className="text-lg font-bold text-gray-800 mb-2">AI-Powered Phishing Detection</h3>
        <p className="text-gray-700">
          Our system uses advanced machine learning algorithms to analyze URLs and detect phishing attempts
          with 97%+ accuracy. Trained on thousands of real-world phishing and legitimate URLs.
        </p>
      </div>

      {/* Features Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-8">
        {features.map((feature, index) => (
          <div key={index} className="p-4 bg-white rounded-xl border border-gray-200 hover:shadow-lg transition-shadow">
            <div className={`inline-flex p-2 rounded-lg bg-gradient-to-br ${feature.color} mb-3`}>
              <div className="text-white">{feature.icon}</div>
            </div>
            <h4 className="font-bold text-gray-800 mb-2">{feature.title}</h4>
            <p className="text-sm text-gray-600">{feature.description}</p>
          </div>
        ))}
      </div>

      {/* Process Steps */}
      <div className="mb-8">
        <h3 className="text-lg font-bold text-gray-800 mb-4">Detection Process</h3>
        <div className="space-y-4">
          {steps.map((step, index) => (
            <div key={index} className="flex items-start gap-4">
              <div className="flex-shrink-0 w-10 h-10 bg-gradient-to-br from-blue-500 to-indigo-500 rounded-full flex items-center justify-center text-white font-bold">
                {step.number}
              </div>
              <div className="flex-1">
                <h4 className="font-bold text-gray-800 mb-1">{step.title}</h4>
                <p className="text-sm text-gray-600">{step.description}</p>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Key Features Analyzed */}
      <div className="mb-8">
        <h3 className="text-lg font-bold text-gray-800 mb-4">Features Analyzed</h3>
        <div className="grid grid-cols-2 md:grid-cols-3 gap-3">
          {[
            'URL Length', 'HTTPS Presence', 'Domain Age', 'Suspicious Keywords',
            'IP Address Usage', 'Subdomain Count', 'Special Characters', 'URL Entropy',
            'TLD Type', 'Path Length', 'Parameter Count', 'Character Distribution'
          ].map((feature, index) => (
            <div key={index} className="p-3 bg-gray-50 rounded-lg border border-gray-200 text-center">
              <p className="text-sm font-medium text-gray-700">{feature}</p>
            </div>
          ))}
        </div>
      </div>

      {/* Model Performance */}
      <div className="p-6 bg-gradient-to-r from-green-50 to-emerald-50 rounded-xl border border-green-200">
        <div className="flex items-center gap-2 mb-4">
          <TrendingUp className="w-5 h-5 text-green-600" />
          <h3 className="text-lg font-bold text-gray-800">Model Performance</h3>
        </div>
        <div className="grid grid-cols-3 gap-4 text-center">
          <div>
            <p className="text-3xl font-bold text-green-600">97%</p>
            <p className="text-sm text-gray-600">Accuracy</p>
          </div>
          <div>
            <p className="text-3xl font-bold text-green-600">96%</p>
            <p className="text-sm text-gray-600">Precision</p>
          </div>
          <div>
            <p className="text-3xl font-bold text-green-600"> 100ms</p>
            <p className="text-sm text-gray-600">Response Time</p>
          </div>
        </div>
      </div>

      {/* Technology Stack */}
      <div className="mt-8 p-6 bg-gray-50 rounded-xl border border-gray-200">
        <div className="flex items-center gap-2 mb-4">
          <Database className="w-5 h-5 text-gray-600" />
          <h3 className="text-lg font-bold text-gray-800">Technology Stack</h3>
        </div>
        <div className="flex flex-wrap gap-2">
          {[
            'Python', 'FastAPI', 'React', 'XGBoost', 'Random Forest',
            'scikit-learn', 'Pandas', 'TailwindCSS'
          ].map((tech, index) => (
            <span key={index} className="px-3 py-1 bg-white rounded-full text-sm font-medium text-gray-700 border border-gray-200">
              {tech}
            </span>
          ))}
        </div>
      </div>
    </div>
  );
};

export default HowItWorks;