import React, { useState, useEffect } from 'react';
import { Link, BrowserRouter as Router, Routes, Route, Navigate, useLocation } from 'react-router-dom';
import { Flame, LogOut, History, Home, Sparkles } from 'lucide-react';
import QuickMealLogger from './components/QuickMealLogger';
import DigestionDashboard from './components/DigestionDashboard';
import PatternInsights from './components/PatternInsights';
import MealHistory from './components/MealHistory';
import { loginUser, registerUser } from './api';

const LoginScreen = ({ onLogin }) => {
  const [isRegister, setIsRegister] = useState(false);
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      if (isRegister) {
        await registerUser(username, password);
        alert("Registered! Please login.");
        setIsRegister(false);
      } else {
        await loginUser(username, password);
        onLogin();
      }
    } catch (err) {
      alert("Error: " + (err.response?.data?.message || err.message));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center p-4 relative overflow-hidden">
      {/* Background Ambience */}
      <div className="absolute top-0 left-0 w-full h-full pointer-events-none">
        <div className="absolute top-[-10%] left-[-10%] w-[40%] h-[40%] bg-orange-500 rounded-full blur-[150px] opacity-20 animate-pulse"></div>
        <div className="absolute bottom-[-10%] right-[-10%] w-[40%] h-[40%] bg-purple-600 rounded-full blur-[150px] opacity-20"></div>
      </div>

      <div className="glass-panel p-8 rounded-3xl shadow-2xl w-full max-w-md relative z-10">
        <div className="flex justify-center mb-6">
          <div className="p-4 bg-orange-500/10 rounded-full border border-orange-500/20 shadow-[0_0_15px_rgba(249,115,22,0.3)]">
            <Flame size={48} className="text-orange-500" />
          </div>
        </div>
        <h1 className="text-3xl font-bold text-center text-white mb-2 tracking-tight">
          Agni OS
        </h1>
        <p className="text-center text-slate-400 mb-8 text-sm">BIO-RHYTHMIC DIGESTION TRACKING</p>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="text-xs font-bold text-slate-400 uppercase ml-1 mb-1 block">Username</label>
            <input
              type="text"
              value={username} onChange={e => setUsername(e.target.value)}
              className="w-full p-4 rounded-xl glass-input focus:ring-2 focus:ring-orange-500/50"
              placeholder="Enter your id..."
              required
            />
          </div>
          <div>
            <label className="text-xs font-bold text-slate-400 uppercase ml-1 mb-1 block">Password</label>
            <input
              type="password"
              value={password} onChange={e => setPassword(e.target.value)}
              className="w-full p-4 rounded-xl glass-input focus:ring-2 focus:ring-orange-500/50"
              placeholder="••••••••"
              required
            />
          </div>

          <button
            type="submit"
            disabled={loading}
            className="w-full bg-gradient-to-r from-orange-600 to-amber-600 text-white py-4 rounded-xl font-bold hover:shadow-[0_0_20px_rgba(249,115,22,0.4)] transition-all transform hover:scale-[1.02] disabled:opacity-50 disabled:cursor-not-allowed mt-4"
          >
            {loading ? 'Processing...' : (isRegister ? 'Initialize Account' : 'Access System')}
          </button>
        </form>

        <button
          onClick={() => setIsRegister(!isRegister)}
          className="w-full text-center mt-6 text-sm text-slate-400 hover:text-orange-400 transition-colors"
        >
          {isRegister ? 'Already an operate? Login' : 'New User? Initialize Protocol'}
        </button>
      </div>
    </div>
  );
};

const HeaderLink = ({ to, icon: Icon, label }) => {
  const location = useLocation();
  const isActive = location.pathname === to;
  return (
    <Link
      to={to}
      className={`flex items-center gap-2 px-4 py-2 rounded-full transition-all ${isActive
          ? 'bg-orange-500/10 text-orange-400 border border-orange-500/20'
          : 'text-slate-400 hover:text-white hover:bg-white/5'
        }`}
    >
      <Icon size={18} />
      <span className="text-sm font-medium">{label}</span>
    </Link>
  )
}

const DashboardLayout = ({ onLogout }) => {
  const [refreshKey, setRefreshKey] = useState(0);

  const handleLogComplete = () => {
    setRefreshKey(k => k + 1);
  };

  return (
    <div className="min-h-screen pb-20 relative">
      {/* Ambient Background for Dashboard */}
      <div className="fixed inset-0 pointer-events-none z-[-1]">
        <div className="absolute top-[20%] left-[50%] w-[60%] h-[60%] bg-blue-900/20 rounded-full blur-[120px]"></div>
      </div>

      {/* Floating Glass Header */}
      <div className="px-6 py-4 flex justify-between items-center sticky top-0 z-50 backdrop-blur-md bg-[#0f172a]/80 border-b border-white/5">
        <Link to="/" className="flex items-center gap-2 group">
          <div className="p-2 bg-orange-500/20 rounded-lg group-hover:bg-orange-500/30 transition-colors">
            <Flame className="text-orange-500 fill-orange-500/50" size={20} />
          </div>
          <span className="font-bold text-lg text-white tracking-wide">AGNI <span className="text-orange-500">OS</span></span>
        </Link>
        <div className="flex items-center gap-2 bg-black/20 p-1 rounded-full border border-white/5">
          <HeaderLink to="/" icon={Home} label="Dashboard" />
          <HeaderLink to="/history" icon={History} label="History" />
        </div>
        <button onClick={onLogout} className="text-slate-500 hover:text-red-400 p-2 hover:bg-red-500/10 rounded-full transition-all">
          <LogOut size={20} />
        </button>
      </div>

      <div className="max-w-3xl mx-auto p-4 pt-8">
        <Routes>
          <Route path="/" element={
            <div className="space-y-8 animate-fade-in-up">
              <DigestionDashboard refreshTrigger={refreshKey} />
              <QuickMealLogger onLogComplete={handleLogComplete} />
              <PatternInsights refreshTrigger={refreshKey} />
            </div>
          } />
          <Route path="/history" element={<MealHistory />} />
        </Routes>
      </div>
    </div>
  );
};

function App() {
  const [isAuthenticated, setIsAuthenticated] = useState(!!localStorage.getItem('token'));

  const handleLogin = () => {
    setIsAuthenticated(true);
  };

  const handleLogout = () => {
    localStorage.removeItem('token');
    setIsAuthenticated(false);
  };

  return (
    <Router>
      <Routes>
        <Route
          path="/*"
          element={isAuthenticated ? <DashboardLayout onLogout={handleLogout} /> : <LoginScreen onLogin={handleLogin} />}
        />
        <Route path="*" element={<Navigate to="/" />} />
      </Routes>
    </Router>
  );
}

export default App;
