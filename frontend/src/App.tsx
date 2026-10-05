import React, { useState } from 'react';
import { AuthProvider, useAuth } from './context/AuthContext';
import { Navbar } from './components/Navbar';
import { LoginForm } from './components/LoginForm';
import { RegisterForm } from './components/RegisterForm';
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
    return (
      <div className="auth-wrapper">
        {authMode === 'login' ? (
          <LoginForm onSwitchToRegister={() => setAuthMode('register')} />
        ) : (
          <RegisterForm onSwitchToLogin={() => setAuthMode('login')} />
        )}
      </div>
    );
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
