import React, { useState, useEffect, createContext, useContext } from 'react';
import './App.css';
import axios from 'axios';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

// Auth Context
const AuthContext = createContext();

const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(false);

  const login = async (email, password) => {
    setLoading(true);
    try {
      const response = await axios.post(`${API}/auth/login`, { email, password });
      setUser(response.data);
      localStorage.setItem('user', JSON.stringify(response.data));
      return { success: true };
    } catch (error) {
      return { success: false, error: error.response?.data?.detail || 'Login failed' };
    } finally {
      setLoading(false);
    }
  };

  const register = async (email, username, password) => {
    setLoading(true);
    try {
      const response = await axios.post(`${API}/auth/register`, { email, username, password });
      setUser(response.data);
      localStorage.setItem('user', JSON.stringify(response.data));
      return { success: true };
    } catch (error) {
      return { success: false, error: error.response?.data?.detail || 'Registration failed' };
    } finally {
      setLoading(false);
    }
  };

  const logout = () => {
    setUser(null);
    localStorage.removeItem('user');
  };

  useEffect(() => {
    const savedUser = localStorage.getItem('user');
    if (savedUser) {
      setUser(JSON.parse(savedUser));
    }
  }, []);

  return (
    <AuthContext.Provider value={{ user, login, register, logout, loading }}>
      {children}
    </AuthContext.Provider>
  );
};

const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};

// Components
const Header = () => {
  const { user, logout } = useAuth();
  const [currentPage, setCurrentPage] = useState('home');

  return (
    <nav className="bg-gray-900 border-b border-blue-500/20">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between h-16">
          <div className="flex items-center">
            <div className="flex-shrink-0 flex items-center">
              <div className="text-2xl font-bold bg-gradient-to-r from-blue-400 to-purple-600 bg-clip-text text-transparent">
                CloudPlay
              </div>
            </div>
            <div className="hidden md:ml-10 md:flex md:space-x-8">
              <button
                onClick={() => setCurrentPage('home')}
                className={`px-3 py-2 text-sm font-medium ${currentPage === 'home' ? 'text-blue-400' : 'text-gray-300 hover:text-white'}`}
              >
                Home
              </button>
              <button
                onClick={() => setCurrentPage('games')}
                className={`px-3 py-2 text-sm font-medium ${currentPage === 'games' ? 'text-blue-400' : 'text-gray-300 hover:text-white'}`}
              >
                Games
              </button>
              <button
                onClick={() => setCurrentPage('pricing')}
                className={`px-3 py-2 text-sm font-medium ${currentPage === 'pricing' ? 'text-blue-400' : 'text-gray-300 hover:text-white'}`}
              >
                Pricing
              </button>
            </div>
          </div>
          <div className="flex items-center space-x-4">
            {user ? (
              <div className="flex items-center space-x-4">
                <span className="text-gray-300">Hi, {user.username}</span>
                {user.subscription_active && (
                  <span className="bg-green-500/20 text-green-400 px-2 py-1 rounded-full text-xs">
                    {user.subscription_type?.toUpperCase()}
                  </span>
                )}
                <button
                  onClick={logout}
                  className="bg-gray-700 hover:bg-gray-600 text-white px-4 py-2 rounded-lg transition-colors"
                >
                  Logout
                </button>
              </div>
            ) : (
              <div className="flex space-x-2">
                <button
                  onClick={() => setCurrentPage('login')}
                  className="text-gray-300 hover:text-white px-4 py-2 rounded-lg transition-colors"
                >
                  Login
                </button>
                <button
                  onClick={() => setCurrentPage('register')}
                  className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-lg transition-colors"
                >
                  Sign Up
                </button>
              </div>
            )}
          </div>
        </div>
      </div>
    </nav>
  );
};

const Hero = () => {
  return (
    <div className="relative overflow-hidden bg-gradient-to-br from-gray-900 via-blue-900 to-purple-900">
      <div className="absolute inset-0">
        <img
          src="https://images.unsplash.com/photo-1616668010115-8f8ce69a4d04"
          alt="Gaming Setup"
          className="w-full h-full object-cover opacity-20"
        />
      </div>
      <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-24">
        <div className="text-center">
          <h1 className="text-5xl md:text-7xl font-bold text-white mb-6">
            Play Any Game,
            <span className="bg-gradient-to-r from-blue-400 to-purple-600 bg-clip-text text-transparent">
              {' '}Anywhere
            </span>
          </h1>
          <p className="text-xl md:text-2xl text-gray-300 mb-8 max-w-3xl mx-auto">
            Stream Xbox, PlayStation, and PC games instantly on any device. 
            No downloads, no hardware limits, just pure gaming freedom.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <button className="bg-blue-600 hover:bg-blue-700 text-white px-8 py-4 rounded-lg text-lg font-semibold transition-all transform hover:scale-105">
              Start Free Trial
            </button>
            <button className="border border-white/20 text-white px-8 py-4 rounded-lg text-lg font-semibold hover:bg-white/10 transition-all">
              View Games Library
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

const GameCard = ({ game, onPlay }) => {
  return (
    <div className="bg-gray-800 rounded-xl overflow-hidden hover:transform hover:scale-105 transition-all duration-300 group">
      <div className="relative">
        <img
          src={game.image_url}
          alt={game.title}
          className="w-full h-48 object-cover"
        />
        <div className="absolute inset-0 bg-black/50 opacity-0 group-hover:opacity-100 transition-opacity flex items-center justify-center">
          <button
            onClick={() => onPlay(game)}
            className="bg-blue-600 hover:bg-blue-700 text-white px-6 py-3 rounded-lg font-semibold transform scale-95 group-hover:scale-100 transition-all"
          >
            Play Now
          </button>
        </div>
        {game.featured && (
          <div className="absolute top-4 left-4 bg-yellow-500 text-black px-2 py-1 rounded-full text-xs font-bold">
            FEATURED
          </div>
        )}
        <div className="absolute top-4 right-4 bg-gray-900/80 text-white px-2 py-1 rounded-full text-xs font-semibold">
          {game.platform.toUpperCase()}
        </div>
      </div>
      <div className="p-6">
        <h3 className="text-xl font-semibold text-white mb-2">{game.title}</h3>
        <p className="text-gray-400 text-sm mb-3">{game.description}</p>
        <div className="flex justify-between items-center">
          <span className="bg-blue-600/20 text-blue-400 px-3 py-1 rounded-full text-xs">
            {game.genre}
          </span>
          <div className="flex items-center space-x-1">
            <span className="text-yellow-400">★</span>
            <span className="text-gray-300 text-sm">{game.rating}</span>
          </div>
        </div>
      </div>
    </div>
  );
};

const GameLibrary = () => {
  const [games, setGames] = useState([]);
  const [selectedPlatform, setSelectedPlatform] = useState('all');
  const [loading, setLoading] = useState(true);
  const { user } = useAuth();

  useEffect(() => {
    fetchGames();
  }, [selectedPlatform]);

  const fetchGames = async () => {
    try {
      const params = selectedPlatform !== 'all' ? { platform: selectedPlatform } : {};
      const response = await axios.get(`${API}/games`, { params });
      setGames(response.data);
    } catch (error) {
      console.error('Failed to fetch games:', error);
    } finally {
      setLoading(false);
    }
  };

  const handlePlayGame = (game) => {
    if (!user) {
      alert('Please login to play games');
      return;
    }
    if (!user.subscription_active) {
      alert('Please subscribe to play games');
      return;
    }
    // Simulate starting game session
    alert(`Starting ${game.title}... This would open the cloud gaming interface!`);
  };

  const platforms = [
    { id: 'all', name: 'All Platforms' },
    { id: 'xbox', name: 'Xbox' },
    { id: 'ps5', name: 'PS5' },
    { id: 'ps4', name: 'PS4' },
    { id: 'pc', name: 'PC' }
  ];

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-900 flex items-center justify-center">
        <div className="text-white text-xl">Loading games...</div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-900 py-12">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center mb-12">
          <h1 className="text-4xl font-bold text-white mb-4">Game Library</h1>
          <p className="text-gray-400 text-lg">Choose from our extensive collection of games</p>
        </div>

        {/* Platform Filter */}
        <div className="flex flex-wrap justify-center gap-4 mb-8">
          {platforms.map((platform) => (
            <button
              key={platform.id}
              onClick={() => setSelectedPlatform(platform.id)}
              className={`px-6 py-3 rounded-lg font-semibold transition-all ${
                selectedPlatform === platform.id
                  ? 'bg-blue-600 text-white'
                  : 'bg-gray-800 text-gray-300 hover:bg-gray-700'
              }`}
            >
              {platform.name}
            </button>
          ))}
        </div>

        {/* Games Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
          {games.map((game) => (
            <GameCard key={game.id} game={game} onPlay={handlePlayGame} />
          ))}
        </div>
      </div>
    </div>
  );
};

const PricingCard = ({ plan, planKey, isPopular }) => {
  const handleSubscribe = async () => {
    try {
      const response = await axios.post(`${API}/subscriptions/checkout?package_id=${planKey}`);
      window.location.href = response.data.url;
    } catch (error) {
      console.error('Checkout failed:', error);
      alert('Failed to start checkout process');
    }
  };

  return (
    <div className={`relative bg-gray-800 rounded-2xl p-8 ${isPopular ? 'ring-2 ring-blue-500 transform scale-105' : ''}`}>
      {isPopular && (
        <div className="absolute -top-4 left-1/2 transform -translate-x-1/2">
          <span className="bg-blue-600 text-white px-4 py-2 rounded-full text-sm font-semibold">
            Most Popular
          </span>
        </div>
      )}
      <div className="text-center">
        <h3 className="text-2xl font-bold text-white mb-4">{plan.name}</h3>
        <div className="mb-6">
          <span className="text-4xl font-bold text-white">${plan.price}</span>
          <span className="text-gray-400">/month</span>
        </div>
        <button
          onClick={handleSubscribe}
          className={`w-full py-3 px-6 rounded-lg font-semibold transition-all ${
            isPopular
              ? 'bg-blue-600 hover:bg-blue-700 text-white'
              : 'bg-gray-700 hover:bg-gray-600 text-white'
          }`}
        >
          Choose Plan
        </button>
      </div>
      <ul className="mt-8 space-y-3">
        {plan.features.map((feature, index) => (
          <li key={index} className="flex items-center text-gray-300">
            <span className="text-green-400 mr-3">✓</span>
            {feature}
          </li>
        ))}
      </ul>
    </div>
  );
};

const Pricing = () => {
  const [packages, setPackages] = useState({});
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchPackages();
  }, []);

  const fetchPackages = async () => {
    try {
      const response = await axios.get(`${API}/subscriptions/packages`);
      setPackages(response.data);
    } catch (error) {
      console.error('Failed to fetch packages:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-900 flex items-center justify-center">
        <div className="text-white text-xl">Loading pricing...</div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-900 py-12">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center mb-12">
          <h1 className="text-4xl font-bold text-white mb-4">Choose Your Plan</h1>
          <p className="text-gray-400 text-lg">Start with a 7-day free trial, cancel anytime</p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-8 max-w-5xl mx-auto">
          {Object.entries(packages).map(([key, plan]) => (
            <PricingCard
              key={key}
              plan={plan}
              planKey={key}
              isPopular={key === 'premium'}
            />
          ))}
        </div>
      </div>
    </div>
  );
};

const AuthForm = ({ isLogin, onToggle }) => {
  const [formData, setFormData] = useState({
    email: '',
    username: '',
    password: ''
  });
  const [error, setError] = useState('');
  const { login, register, loading } = useAuth();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');

    const result = isLogin
      ? await login(formData.email, formData.password)
      : await register(formData.email, formData.username, formData.password);

    if (!result.success) {
      setError(result.error);
    }
  };

  return (
    <div className="min-h-screen bg-gray-900 flex items-center justify-center py-12 px-4 sm:px-6 lg:px-8">
      <div className="max-w-md w-full space-y-8">
        <div>
          <h2 className="mt-6 text-center text-3xl font-extrabold text-white">
            {isLogin ? 'Sign in to your account' : 'Create your account'}
          </h2>
        </div>
        <form className="mt-8 space-y-6" onSubmit={handleSubmit}>
          {error && (
            <div className="bg-red-500/20 border border-red-500 text-red-400 px-4 py-3 rounded">
              {error}
            </div>
          )}
          <div className="space-y-4">
            <input
              type="email"
              required
              placeholder="Email address"
              className="w-full px-3 py-2 bg-gray-800 border border-gray-700 text-white rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
              value={formData.email}
              onChange={(e) => setFormData({ ...formData, email: e.target.value })}
            />
            {!isLogin && (
              <input
                type="text"
                required
                placeholder="Username"
                className="w-full px-3 py-2 bg-gray-800 border border-gray-700 text-white rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                value={formData.username}
                onChange={(e) => setFormData({ ...formData, username: e.target.value })}
              />
            )}
            <input
              type="password"
              required
              placeholder="Password"
              className="w-full px-3 py-2 bg-gray-800 border border-gray-700 text-white rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
              value={formData.password}
              onChange={(e) => setFormData({ ...formData, password: e.target.value })}
            />
          </div>
          <button
            type="submit"
            disabled={loading}
            className="w-full bg-blue-600 hover:bg-blue-700 disabled:bg-blue-800 text-white py-2 px-4 rounded-lg font-semibold transition-colors"
          >
            {loading ? 'Processing...' : (isLogin ? 'Sign In' : 'Sign Up')}
          </button>
          <div className="text-center">
            <button
              type="button"
              onClick={onToggle}
              className="text-blue-400 hover:text-blue-300 text-sm"
            >
              {isLogin ? "Don't have an account? Sign up" : 'Already have an account? Sign in'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

const Success = () => {
  const [status, setStatus] = useState('checking');
  const [sessionId, setSessionId] = useState('');

  useEffect(() => {
    const urlParams = new URLSearchParams(window.location.search);
    const id = urlParams.get('session_id');
    if (id) {
      setSessionId(id);
      checkPaymentStatus(id);
    }
  }, []);

  const checkPaymentStatus = async (id, attempts = 0) => {
    const maxAttempts = 5;
    if (attempts >= maxAttempts) {
      setStatus('timeout');
      return;
    }

    try {
      const response = await axios.get(`${API}/subscriptions/status/${id}`);
      if (response.data.payment_status === 'paid') {
        setStatus('success');
      } else {
        setTimeout(() => checkPaymentStatus(id, attempts + 1), 2000);
      }
    } catch (error) {
      console.error('Error checking payment:', error);
      setStatus('error');
    }
  };

  return (
    <div className="min-h-screen bg-gray-900 flex items-center justify-center">
      <div className="text-center">
        {status === 'checking' && (
          <div>
            <div className="animate-spin rounded-full h-16 w-16 border-b-2 border-blue-500 mx-auto mb-4"></div>
            <h2 className="text-2xl font-bold text-white mb-2">Processing Payment...</h2>
            <p className="text-gray-400">Please wait while we confirm your subscription.</p>
          </div>
        )}
        {status === 'success' && (
          <div>
            <div className="text-green-500 text-6xl mb-4">✓</div>
            <h2 className="text-2xl font-bold text-white mb-2">Payment Successful!</h2>
            <p className="text-gray-400 mb-6">Welcome to CloudPlay! Your subscription is now active.</p>
            <button
              onClick={() => window.location.href = '/'}
              className="bg-blue-600 hover:bg-blue-700 text-white px-6 py-3 rounded-lg font-semibold"
            >
              Start Gaming
            </button>
          </div>
        )}
        {status === 'error' && (
          <div>
            <div className="text-red-500 text-6xl mb-4">✗</div>
            <h2 className="text-2xl font-bold text-white mb-2">Payment Failed</h2>
            <p className="text-gray-400 mb-6">There was an issue processing your payment.</p>
            <button
              onClick={() => window.location.href = '/pricing'}
              className="bg-blue-600 hover:bg-blue-700 text-white px-6 py-3 rounded-lg font-semibold"
            >
              Try Again
            </button>
          </div>
        )}
      </div>
    </div>
  );
};

const App = () => {
  const [currentPage, setCurrentPage] = useState('home');
  const [isLogin, setIsLogin] = useState(true);

  // Check URL for navigation
  useEffect(() => {
    const path = window.location.pathname;
    const search = window.location.search;
    
    if (path === '/success' || search.includes('session_id')) {
      setCurrentPage('success');
    } else if (path === '/pricing') {
      setCurrentPage('pricing');
    } else if (path === '/games') {
      setCurrentPage('games');
    } else if (path === '/login') {
      setCurrentPage('login');
    } else if (path === '/register') {
      setCurrentPage('register');
    }
  }, []);

  const renderPage = () => {
    switch (currentPage) {
      case 'games':
        return <GameLibrary />;
      case 'pricing':
        return <Pricing />;
      case 'login':
        return <AuthForm isLogin={true} onToggle={() => setCurrentPage('register')} />;
      case 'register':
        return <AuthForm isLogin={false} onToggle={() => setCurrentPage('login')} />;
      case 'success':
        return <Success />;
      default:
        return (
          <>
            <Hero />
            <div className="bg-gray-900 py-16">
              <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
                <h2 className="text-3xl font-bold text-white mb-8">Featured Games</h2>
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                  <div className="bg-gray-800 rounded-xl p-6">
                    <img src="https://images.unsplash.com/photo-1655753963051-c98493376931" alt="Xbox Games" className="w-full h-32 object-cover rounded-lg mb-4" />
                    <h3 className="text-xl font-semibold text-white mb-2">Xbox Game Pass</h3>
                    <p className="text-gray-400">100+ Xbox games ready to stream</p>
                  </div>
                  <div className="bg-gray-800 rounded-xl p-6">
                    <img src="https://images.unsplash.com/photo-1580234811497-9df7fd2f357e" alt="PlayStation Games" className="w-full h-32 object-cover rounded-lg mb-4" />
                    <h3 className="text-xl font-semibold text-white mb-2">PlayStation Exclusives</h3>
                    <p className="text-gray-400">PS4 & PS5 games in the cloud</p>
                  </div>
                  <div className="bg-gray-800 rounded-xl p-6">
                    <img src="https://images.pexels.com/photos/7562116/pexels-photo-7562116.jpeg" alt="PC Games" className="w-full h-32 object-cover rounded-lg mb-4" />
                    <h3 className="text-xl font-semibold text-white mb-2">PC Gaming</h3>
                    <p className="text-gray-400">High-end PC games without the hardware</p>
                  </div>
                </div>
              </div>
            </div>
          </>
        );
    }
  };

  return (
    <AuthProvider>
      <div className="App min-h-screen bg-gray-900">
        {currentPage !== 'login' && currentPage !== 'register' && currentPage !== 'success' && <Header />}
        {renderPage()}
      </div>
    </AuthProvider>
  );
};

export default App;
