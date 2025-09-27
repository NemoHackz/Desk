import React, { useState, useEffect } from 'react';
import axios from 'axios';
import './App.css';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

// Component for individual optimization tip card
const OptimizationCard = ({ tip, onApply, isApplied }) => {
  const getDifficultyColor = (difficulty) => {
    switch(difficulty) {
      case 'beginner': return 'bg-green-100 text-green-800';
      case 'intermediate': return 'bg-yellow-100 text-yellow-800';
      case 'advanced': return 'bg-red-100 text-red-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  const getCategoryIcon = (category) => {
    switch(category) {
      case 'fps': return '🎯';
      case 'network': return '🌐';
      case 'system': return '⚙️';
      case 'gpu': return '🎮';
      case 'cpu': return '🔥';
      case 'memory': return '💾';
      default: return '⚡';
    }
  };

  return (
    <div className="bg-white rounded-xl shadow-lg hover:shadow-2xl transition-all duration-300 border border-gray-100 overflow-hidden group">
      <div className="p-6">
        <div className="flex items-start justify-between mb-4">
          <div className="flex items-center gap-3">
            <span className="text-2xl">{getCategoryIcon(tip.category)}</span>
            <div>
              <h3 className="font-bold text-lg text-gray-900 group-hover:text-blue-600 transition-colors">
                {tip.title}
              </h3>
              <p className="text-sm text-gray-600 mt-1">{tip.estimated_improvement}</p>
            </div>
          </div>
          <div className="flex flex-col items-end gap-2">
            <span className={`px-3 py-1 rounded-full text-xs font-medium ${getDifficultyColor(tip.difficulty)}`}>
              {tip.difficulty}
            </span>
            <div className="flex items-center gap-1">
              <span className="text-xs text-gray-500">Impact</span>
              <div className="flex gap-1">
                {[...Array(10)].map((_, i) => (
                  <div
                    key={i}
                    className={`w-2 h-2 rounded-full ${
                      i < tip.impact_score ? 'bg-gradient-to-r from-orange-400 to-red-500' : 'bg-gray-200'
                    }`}
                  />
                ))}
              </div>
              <span className="text-xs font-medium text-gray-700">{tip.impact_score}/10</span>
            </div>
          </div>
        </div>
        
        <p className="text-gray-700 text-sm mb-4 leading-relaxed">{tip.description}</p>
        
        {tip.steps && tip.steps.length > 0 && (
          <div className="mb-4">
            <h4 className="font-semibold text-sm text-gray-800 mb-2">Steps:</h4>
            <ol className="text-xs text-gray-600 space-y-1 pl-4">
              {tip.steps.slice(0, 3).map((step, index) => (
                <li key={index} className="flex items-start gap-2">
                  <span className="bg-blue-100 text-blue-600 rounded-full w-4 h-4 flex items-center justify-center text-xs font-medium flex-shrink-0 mt-0.5">
                    {index + 1}
                  </span>
                  <span>{step}</span>
                </li>
              ))}
              {tip.steps.length > 3 && (
                <li className="text-blue-600 text-xs font-medium pl-6">+{tip.steps.length - 3} more steps...</li>
              )}
            </ol>
          </div>
        )}
        
        {tip.warnings && tip.warnings.length > 0 && (
          <div className="mb-4 bg-yellow-50 border border-yellow-200 rounded-lg p-3">
            <h4 className="font-semibold text-xs text-yellow-800 mb-1 flex items-center gap-1">
              ⚠️ Warnings:
            </h4>
            <ul className="text-xs text-yellow-700 space-y-1">
              {tip.warnings.map((warning, index) => (
                <li key={index}>• {warning}</li>
              ))}
            </ul>
          </div>
        )}
        
        <button
          onClick={() => onApply(tip)}
          disabled={isApplied}
          className={`w-full py-3 px-4 rounded-lg font-medium text-sm transition-all duration-200 ${
            isApplied
              ? 'bg-green-100 text-green-700 cursor-not-allowed'
              : 'bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-700 hover:to-purple-700 text-white shadow-lg hover:shadow-xl transform hover:-translate-y-0.5'
          }`}
        >
          {isApplied ? '✅ Applied' : 'Apply Optimization'}
        </button>
      </div>
    </div>
  );
};

// Category filter component
const CategoryFilter = ({ activeCategory, onCategoryChange, categoryStats }) => {
  const categories = [
    { key: 'all', label: 'All Optimizations', icon: '⚡', color: 'from-blue-500 to-purple-600' },
    { key: 'fps', label: 'FPS Boost', icon: '🎯', color: 'from-green-500 to-emerald-600' },
    { key: 'network', label: 'Network/Ping', icon: '🌐', color: 'from-cyan-500 to-blue-600' },
    { key: 'system', label: 'System', icon: '⚙️', color: 'from-gray-500 to-gray-700' },
    { key: 'gpu', label: 'Graphics', icon: '🎮', color: 'from-red-500 to-pink-600' },
    { key: 'cpu', label: 'CPU', icon: '🔥', color: 'from-orange-500 to-red-600' },
    { key: 'memory', label: 'Memory', icon: '💾', color: 'from-purple-500 to-indigo-600' }
  ];

  return (
    <div className="flex flex-wrap gap-3 justify-center mb-8">
      {categories.map(category => {
        const isActive = activeCategory === category.key;
        const count = categoryStats[category.key] || 0;
        
        return (
          <button
            key={category.key}
            onClick={() => onCategoryChange(category.key)}
            className={`px-6 py-3 rounded-xl font-medium text-sm transition-all duration-300 transform hover:scale-105 ${
              isActive
                ? `bg-gradient-to-r ${category.color} text-white shadow-lg`
                : 'bg-white text-gray-600 hover:text-gray-800 shadow-md hover:shadow-lg border border-gray-200'
            }`}
          >
            <span className="mr-2">{category.icon}</span>
            {category.label}
            {category.key !== 'all' && count > 0 && (
              <span className={`ml-2 px-2 py-0.5 rounded-full text-xs ${
                isActive ? 'bg-white bg-opacity-20' : 'bg-gray-100'
              }`}>
                {count}
              </span>
            )}
          </button>
        );
      })}
    </div>
  );
};

// Statistics dashboard component
const StatsCard = ({ title, value, icon, color, subtitle }) => (
  <div className={`bg-gradient-to-br ${color} rounded-xl p-6 text-white shadow-lg hover:shadow-xl transition-all duration-300 transform hover:scale-105`}>
    <div className="flex items-center justify-between">
      <div>
        <p className="text-sm font-medium text-white text-opacity-90">{title}</p>
        <p className="text-3xl font-bold mt-1">{value}</p>
        {subtitle && <p className="text-xs text-white text-opacity-75 mt-1">{subtitle}</p>}
      </div>
      <div className="text-4xl opacity-80">{icon}</div>
    </div>
  </div>
);

function App() {
  const [tips, setTips] = useState([]);
  const [filteredTips, setFilteredTips] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [activeCategory, setActiveCategory] = useState('all');
  const [appliedTips, setAppliedTips] = useState(new Set());
  const [categoryStats, setCategoryStats] = useState({});
  const [searchTerm, setSearchTerm] = useState('');
  const [sortBy, setSortBy] = useState('impact');

  // Fetch optimization tips
  const fetchTips = async () => {
    try {
      setLoading(true);
      const response = await axios.get(`${API}/optimization-tips`);
      setTips(response.data);
      setFilteredTips(response.data);
      
      // Calculate category stats
      const stats = { all: response.data.length };
      response.data.forEach(tip => {
        stats[tip.category] = (stats[tip.category] || 0) + 1;
      });
      setCategoryStats(stats);
      
    } catch (err) {
      console.error('Error fetching tips:', err);
      setError('Failed to load optimization tips');
    } finally {
      setLoading(false);
    }
  };

  // Seed data if no tips exist
  const seedData = async () => {
    try {
      await axios.post(`${API}/seed-data`);
      await fetchTips();
    } catch (err) {
      console.error('Error seeding data:', err);
    }
  };

  // Filter and sort tips
  useEffect(() => {
    let filtered = tips;
    
    // Filter by category
    if (activeCategory !== 'all') {
      filtered = filtered.filter(tip => tip.category === activeCategory);
    }
    
    // Filter by search term
    if (searchTerm) {
      filtered = filtered.filter(tip => 
        tip.title.toLowerCase().includes(searchTerm.toLowerCase()) ||
        tip.description.toLowerCase().includes(searchTerm.toLowerCase())
      );
    }
    
    // Sort tips
    filtered = [...filtered].sort((a, b) => {
      switch(sortBy) {
        case 'impact':
          return b.impact_score - a.impact_score;
        case 'difficulty':
          const diffOrder = { 'beginner': 1, 'intermediate': 2, 'advanced': 3 };
          return diffOrder[a.difficulty] - diffOrder[b.difficulty];
        case 'title':
          return a.title.localeCompare(b.title);
        default:
          return 0;
      }
    });
    
    setFilteredTips(filtered);
  }, [tips, activeCategory, searchTerm, sortBy]);

  // Load data on component mount
  useEffect(() => {
    const initializeData = async () => {
      await fetchTips();
      // If no tips exist, seed the database
      if (tips.length === 0) {
        await seedData();
      }
    };
    initializeData();
  }, []);

  // Handle applying optimization
  const handleApplyOptimization = async (tip) => {
    try {
      await axios.post(`${API}/user-optimizations`, {
        tip_id: tip.id,
        applied: true,
        notes: `Applied optimization: ${tip.title}`
      });
      
      setAppliedTips(prev => new Set([...prev, tip.id]));
      
      // Show success message (you could use a toast library here)
      alert(`✅ Optimization "${tip.title}" marked as applied!`);
    } catch (err) {
      console.error('Error applying optimization:', err);
      alert('Failed to apply optimization. Please try again.');
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-900 via-blue-900 to-indigo-900 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-16 w-16 border-b-2 border-white mx-auto mb-4"></div>
          <p className="text-white text-lg">Loading GameZap optimizations...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-blue-900 to-indigo-900">
      {/* Hero Section */}
      <div className="relative overflow-hidden">
        <div 
          className="absolute inset-0 bg-cover bg-center opacity-20"
          style={{
            backgroundImage: 'url(https://images.unsplash.com/photo-1552693231-d2e8269a5dfb?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NDk1Nzh8MHwxfHNlYXJjaHwxfHxnYW1pbmclMjBwZXJmb3JtYW5jZXxlbnwwfHx8fDE3NTkwMDYwNTh8MA&ixlib=rb-4.1.0&q=85)'
          }}
        />
        <div className="relative container mx-auto px-4 py-16">
          <div className="text-center mb-12">
            <h1 className="text-6xl font-bold text-white mb-4 tracking-tight">
              <span className="bg-gradient-to-r from-cyan-400 to-blue-400 bg-clip-text text-transparent">
                GameZap
              </span>
            </h1>
            <p className="text-xl text-gray-200 mb-8 max-w-3xl mx-auto leading-relaxed">
              Boost Your Gaming Performance • Maximize FPS • Reduce Ping • Optimize System
            </p>
            
            {/* Stats Cards */}
            <div className="grid grid-cols-1 md:grid-cols-4 gap-6 max-w-4xl mx-auto mb-12">
              <StatsCard 
                title="Total Tips" 
                value={categoryStats.all || 0} 
                icon="⚡" 
                color="from-blue-500 to-cyan-600"
                subtitle="Optimization guides"
              />
              <StatsCard 
                title="FPS Boosts" 
                value={categoryStats.fps || 0} 
                icon="🎯" 
                color="from-green-500 to-emerald-600"
                subtitle="Frame rate tips"
              />
              <StatsCard 
                title="Network" 
                value={categoryStats.network || 0} 
                icon="🌐" 
                color="from-cyan-500 to-blue-600"
                subtitle="Ping reduction"
              />
              <StatsCard 
                title="Applied" 
                value={appliedTips.size} 
                icon="✅" 
                color="from-purple-500 to-pink-600"
                subtitle="By you"
              />
            </div>
            
            {/* Search and Sort Controls */}
            <div className="flex flex-col md:flex-row gap-4 justify-center items-center mb-8">
              <div className="relative">
                <input
                  type="text"
                  placeholder="Search optimizations..."
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                  className="pl-10 pr-4 py-3 w-80 rounded-lg bg-white bg-opacity-10 backdrop-blur-md border border-white border-opacity-20 text-white placeholder-gray-300 focus:outline-none focus:ring-2 focus:ring-cyan-400"
                />
                <div className="absolute left-3 top-3.5 text-gray-300">
                  🔍
                </div>
              </div>
              
              <select
                value={sortBy}
                onChange={(e) => setSortBy(e.target.value)}
                className="px-4 py-3 rounded-lg bg-white bg-opacity-10 backdrop-blur-md border border-white border-opacity-20 text-white focus:outline-none focus:ring-2 focus:ring-cyan-400"
              >
                <option value="impact">Sort by Impact</option>
                <option value="difficulty">Sort by Difficulty</option>
                <option value="title">Sort by Name</option>
              </select>
            </div>
          </div>
        </div>
      </div>

      {/* Category Filter */}
      <div className="container mx-auto px-4 -mt-8">
        <CategoryFilter 
          activeCategory={activeCategory}
          onCategoryChange={setActiveCategory}
          categoryStats={categoryStats}
        />
      </div>

      {/* Tips Grid */}
      <div className="container mx-auto px-4 pb-16">
        {error && (
          <div className="bg-red-500 bg-opacity-20 border border-red-500 text-red-200 px-6 py-4 rounded-lg mb-8">
            {error}
          </div>
        )}
        
        {filteredTips.length === 0 && !loading ? (
          <div className="text-center py-16">
            <div className="text-6xl mb-4">🎮</div>
            <h3 className="text-2xl font-bold text-white mb-2">No optimizations found</h3>
            <p className="text-gray-300 mb-6">Try adjusting your search or category filter</p>
            <button
              onClick={() => {setSearchTerm(''); setActiveCategory('all');}}
              className="bg-gradient-to-r from-blue-600 to-purple-600 text-white px-6 py-3 rounded-lg font-medium hover:from-blue-700 hover:to-purple-700 transition-all"
            >
              Clear Filters
            </button>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
            {filteredTips.map(tip => (
              <OptimizationCard
                key={tip.id}
                tip={tip}
                onApply={handleApplyOptimization}
                isApplied={appliedTips.has(tip.id)}
              />
            ))}
          </div>
        )}
      </div>

      {/* Footer */}
      <footer className="bg-black bg-opacity-30 backdrop-blur-sm border-t border-white border-opacity-10">
        <div className="container mx-auto px-4 py-8">
          <div className="text-center">
            <h3 className="text-2xl font-bold text-white mb-2">GameZap</h3>
            <p className="text-gray-300 text-sm">
              Unleash your gaming potential with professional optimization tips
            </p>
            <div className="mt-4 flex justify-center space-x-6 text-sm text-gray-400">
              <span>🎯 FPS Optimization</span>
              <span>🌐 Network Tuning</span>
              <span>⚙️ System Enhancement</span>
            </div>
          </div>
        </div>
      </footer>
    </div>
  );
}

export default App;