import React, { useState, useEffect } from 'react';
import { LandingDashboard } from './pages/LandingDashboard';
import { AlertsPage } from './pages/AlertsPage';
import { TrafficAnalysis } from './pages/TrafficAnalysis';
import LiveCapturePage from './pages/LiveCapturePage';
import { LoginPage } from './pages/LoginPage';
import { RegisterPage } from './pages/RegisterPage';
import { SettingsPage } from './pages/SettingsPage';
import FloatingChatbot from './components/FloatingChatbot';
import {
  BarChart3,
  AlertTriangle,
  Zap,
  Menu,
  X,
  FileSearch,
  Wifi,
  LogOut,
  Settings,
} from 'lucide-react';
import clsx from 'clsx';
import { apiService, User } from './services/api';

type Page = 'dashboard' | 'alerts' | 'analysis' | 'capture' | 'settings';
type AuthPage = 'login' | 'register';

interface AuthState {
  isAuthenticated: boolean;
  user: User | null;
  token: string | null;
}

const App: React.FC = () => {
  // Authentication state
  const [auth, setAuth] = useState<AuthState>(() => {
    const savedAuth = localStorage.getItem('qids_auth');
    const savedToken = localStorage.getItem('qids_token');
    if (savedAuth && savedToken) {
      try {
        const user = JSON.parse(savedAuth);
        return { isAuthenticated: true, user, token: savedToken };
      } catch {
        return { isAuthenticated: false, user: null, token: null };
      }
    }
    return { isAuthenticated: false, user: null, token: null };
  });

  // Auth page state (login or register)
  const [authPage, setAuthPage] = useState<AuthPage>('login');

  // Default to 'analysis' (Batch Analysis) page after login
  const [currentPage, setCurrentPage] = useState<Page>('analysis');
  const [sidebarOpen, setSidebarOpen] = useState(true);

  // Handle login
  const handleLogin = (user: User, token: string) => {
    const newAuth = { isAuthenticated: true, user, token };
    setAuth(newAuth);
    localStorage.setItem('qids_auth', JSON.stringify(user));
    localStorage.setItem('qids_token', token);
    setCurrentPage('analysis'); // Navigate to Batch Analysis after login
  };

  // Handle logout
  const handleLogout = async () => {
    // Call logout API to remove from active sessions
    try {
      await apiService.logout();
    } catch (err) {
      console.log('Logout API call failed, continuing with local logout');
    }
    
    setAuth({ isAuthenticated: false, user: null, token: null });
    localStorage.removeItem('qids_auth');
    localStorage.removeItem('qids_token');
    setCurrentPage('analysis');
    setAuthPage('login');
  };

  // Validate token on app load
  useEffect(() => {
    const validateAuth = async () => {
      if (auth.token) {
        try {
          const response = await apiService.validateToken();
          if (!response.data.success) {
            handleLogout();
          }
        } catch {
          // Token invalid, logout
          handleLogout();
        }
      }
    };
    validateAuth();
  }, []);

  // Reset dashboard state on page load/refresh (only when authenticated)
  useEffect(() => {
    if (auth.isAuthenticated) {
      apiService.resetDashboard().catch((err) => {
        console.log('Failed to reset dashboard state:', err);
      });
    }
  }, [auth.isAuthenticated]);

  // Show login or register page if not authenticated
  if (!auth.isAuthenticated) {
    if (authPage === 'register') {
      return (
        <RegisterPage 
          onBack={() => setAuthPage('login')}
          onSuccess={() => setAuthPage('login')}
        />
      );
    }
    return (
      <LoginPage 
        onLogin={handleLogin}
        onRegisterClick={() => setAuthPage('register')}
      />
    );
  }

  const navItems = [
    { id: 'analysis', label: 'Batch Analysis', icon: FileSearch },
    { id: 'dashboard', label: 'Dashboard', icon: BarChart3 },
    { id: 'alerts', label: 'Alerts & Logs', icon: AlertTriangle },
    { id: 'capture', label: 'Live Capture', icon: Wifi },
    { id: 'settings', label: 'Settings', icon: Settings },
  ];

  const renderPage = () => {
    switch (currentPage) {
      case 'dashboard':
        return <LandingDashboard />;
      case 'alerts':
        return <AlertsPage />;
      case 'capture':
        return <LiveCapturePage />;
      case 'analysis':
        return <TrafficAnalysis />;
      case 'settings':
        return <SettingsPage />;
      default:
        return <LandingDashboard />;
    }
  };

  return (
    <div className="flex h-screen bg-dark-bg text-slate-100">
      {/* Sidebar */}
      <aside
        className={clsx(
          'bg-dark-card border-r border-dark-border transition-all duration-300 flex flex-col',
          sidebarOpen ? 'w-64' : 'w-20'
        )}
      >
        {/* Logo */}
        <div className="p-6 border-b border-dark-border flex items-center justify-between">
          {sidebarOpen && (
            <div className="flex items-center gap-2">
              <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-quantum to-purple-600 flex items-center justify-center">
                <Zap className="w-5 h-5" />
              </div>
              <div>
                <div className="font-bold text-sm">Q-IDS</div>
                <div className="text-xs text-slate-500">Quantum IDS</div>
              </div>
            </div>
          )}
          <button
            onClick={() => setSidebarOpen(!sidebarOpen)}
            className="p-1 hover:bg-dark-border rounded transition-colors"
          >
            {sidebarOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
          </button>
        </div>

        {/* Navigation */}
        <nav className="flex-1 p-4 space-y-2">
          {navItems.map(item => {
            const Icon = item.icon;
            const isActive = currentPage === item.id;
            return (
              <button
                key={item.id}
                onClick={() => setCurrentPage(item.id as Page)}
                className={clsx(
                  'w-full flex items-center gap-3 px-4 py-3 rounded-lg transition-all duration-200',
                  isActive
                    ? 'bg-quantum/20 text-quantum border border-quantum/50'
                    : 'text-slate-400 hover:bg-dark-border/50 hover:text-slate-200'
                )}
              >
                <Icon className="w-5 h-5 flex-shrink-0" />
                {sidebarOpen && <span className="font-medium text-sm">{item.label}</span>}
              </button>
            );
          })}
        </nav>

        {/* Footer with User Info */}
        <div className="p-4 border-t border-dark-border">
          {sidebarOpen ? (
            <div className="space-y-3">
              <div className="text-xs text-slate-500">
                <div className="mb-1">Status: Online</div>
                <div className="flex items-center gap-1">
                  <div className="w-2 h-2 rounded-full bg-low animate-pulse"></div>
                  <span>Connected</span>
                </div>
              </div>
              <button
                onClick={handleLogout}
                className="w-full flex items-center gap-2 px-3 py-2 text-sm text-slate-400 hover:text-critical hover:bg-dark-border/50 rounded-lg transition-colors"
              >
                <LogOut className="w-4 h-4" />
                <span>Sign Out</span>
              </button>
            </div>
          ) : (
            <button
              onClick={handleLogout}
              className="w-full flex items-center justify-center p-2 text-slate-400 hover:text-critical hover:bg-dark-border/50 rounded-lg transition-colors"
              title="Sign Out"
            >
              <LogOut className="w-5 h-5" />
            </button>
          )}
        </div>
      </aside>

      {/* Main Content */}
      <div className="flex-1 flex flex-col overflow-hidden">
        {/* Header */}
        <header className="bg-dark-card border-b border-dark-border px-8 py-4 flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold">
              {navItems.find(item => item.id === currentPage)?.label || 'Dashboard'}
            </h1>
          </div>
          <div className="flex items-center gap-4">
            <div className="text-right">
              <div className="text-sm text-slate-400">{auth.user?.name}</div>
              <div className="text-xs text-quantum capitalize">{auth.user?.role}</div>
            </div>
            <div className="relative group">
              <div className="w-10 h-10 rounded-full bg-gradient-to-br from-quantum to-purple-600 flex items-center justify-center font-bold cursor-pointer hover:opacity-80 transition-opacity">
                {auth.user?.name?.charAt(0).toUpperCase() || 'U'}
              </div>
              {/* Dropdown menu */}
              <div className="absolute right-0 top-full mt-2 w-48 py-2 bg-dark-card border border-dark-border rounded-lg shadow-xl opacity-0 invisible group-hover:opacity-100 group-hover:visible transition-all duration-200 z-50">
                <div className="px-4 py-2 border-b border-dark-border">
                  <div className="text-sm font-medium text-white">{auth.user?.name}</div>
                  <div className="text-xs text-slate-400 capitalize">{auth.user?.role === 'admin' ? 'Administrator' : 'Network Analyst'}</div>
                  <div className="text-xs text-slate-500 mt-1">{auth.user?.email}</div>
                </div>
                <button
                  onClick={handleLogout}
                  className="w-full px-4 py-2 text-left text-sm text-slate-300 hover:bg-dark-border hover:text-critical flex items-center gap-2 transition-colors"
                >
                  <LogOut className="w-4 h-4" />
                  Sign Out
                </button>
              </div>
            </div>
          </div>
        </header>

        {/* Page Content */}
        <main className="flex-1 overflow-auto p-8">
          {renderPage()}
        </main>
      </div>

      {/* Floating AI Chatbot */}
      <FloatingChatbot />
    </div>
  );
};

export default App;
