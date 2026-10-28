import React, { useState } from 'react';
import { AuthProvider, useAuth } from './context/AuthContext';
import { Navbar } from './components/Navbar';
import { RegisterForm } from './components/RegisterForm';
import { HeroLandingPortal } from './components/HeroLandingPortal';
import { DashboardView } from './components/DashboardView';
import { AdminUsersView } from './components/AdminUsersView';

const MainContent: React.FC = () => {
  const { user, isLoading } = useAuth();
  const [authMode, setAuthMode] = useState<'login' | 'register'>('login');
  const [currentTab, setCurrentTab] = useState<'dashboard' | 'admin'>('dashboard');

  if (isLoading) {
    return (
      <div className="loading-screen">
        <div className="spinner"></div>
        <p>Đang tải dữ liệu SmartStudy...</p>
      </div>
    );
  }

  if (!user) {
    if (authMode === 'register') {
      return (
        <div className="auth-wrapper" style={{ background: '#000000', minHeight: '100vh' }}>
          <RegisterForm onSwitchToLogin={() => setAuthMode('login')} />
        </div>
      );
    }
    return <HeroLandingPortal onSwitchToRegister={() => setAuthMode('register')} />;
  }

  return (
    <div className="app-shell">
      <Navbar currentTab={currentTab} setCurrentTab={setCurrentTab} />
      <main className="main-viewport">
        {currentTab === 'admin' && user.role?.name === 'ADMIN' ? (
          <AdminUsersView />
        ) : (
          <DashboardView />
        )}
      </main>
    </div>
  );
};

export function App() {
  return (
    <AuthProvider>
      <MainContent />
    </AuthProvider>
  );
}

export default App;
