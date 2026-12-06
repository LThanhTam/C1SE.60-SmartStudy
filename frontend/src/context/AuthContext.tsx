import React, { createContext, useContext, useState, useEffect } from 'react';
import type { User, LoginPayload, RegisterPayload } from '../types/auth';
import { authApi } from '../services/api';

interface AuthContextType {
  user: User | null;
  token: string | null;
  isLoading: boolean;
  login: (payload: LoginPayload) => Promise<void>;
  register: (payload: RegisterPayload) => Promise<void>;
  logout: () => void;
  refreshUser: () => Promise<void>;
  updateUser: (updatedUser: User) => void;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<User | null>(() => {
    const saved = localStorage.getItem('smartstudy_user');
    if (!saved) return null;
    try {
      return JSON.parse(saved);
    } catch {
      localStorage.removeItem('smartstudy_user');
      return null;
    }
  });
  const [token, setToken] = useState<string | null>(() => {
    return localStorage.getItem('smartstudy_access_token');
  });
  const [isLoading, setIsLoading] = useState<boolean>(true);

  const logout = () => {
    localStorage.removeItem('smartstudy_access_token');
    localStorage.removeItem('smartstudy_refresh_token');
    localStorage.removeItem('smartstudy_user');
    setUser(null);
    setToken(null);
  };

  const refreshUser = async () => {
    try {
      if (localStorage.getItem('smartstudy_access_token')) {
        const currentUser = await authApi.getMe();
        setUser(currentUser);
        localStorage.setItem('smartstudy_user', JSON.stringify(currentUser));
      }
    } catch {
      logout();
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    let cancelled = false;
    const verifySession = async () => {
      try {
        if (localStorage.getItem('smartstudy_access_token')) {
          const currentUser = await authApi.getMe();
          if (!cancelled) {
            setUser(currentUser);
            localStorage.setItem('smartstudy_user', JSON.stringify(currentUser));
          }
        }
      } catch {
        if (!cancelled) logout();
      } finally {
        if (!cancelled) setIsLoading(false);
      }
    };
    verifySession();

    const handleForceLogout = () => logout();
    const handleAuthUpdated = () => {
      const savedUser = localStorage.getItem('smartstudy_user');
      const savedToken = localStorage.getItem('smartstudy_access_token');
      if (savedUser && savedToken) {
        try {
          setUser(JSON.parse(savedUser));
          setToken(savedToken);
        } catch {
          // ignore
        }
      }
    };
    window.addEventListener('auth-logout', handleForceLogout);
    window.addEventListener('auth-updated', handleAuthUpdated);
    return () => {
      cancelled = true;
      window.removeEventListener('auth-logout', handleForceLogout);
      window.removeEventListener('auth-updated', handleAuthUpdated);
    };
  }, []);

  const login = async (payload: LoginPayload) => {
    setIsLoading(true);
    try {
      const data = await authApi.login(payload);
      localStorage.setItem('smartstudy_access_token', data.access_token);
      localStorage.setItem('smartstudy_refresh_token', data.refresh_token);
      localStorage.setItem('smartstudy_user', JSON.stringify(data.user));
      setToken(data.access_token);
      setUser(data.user);
    } finally {
      setIsLoading(false);
    }
  };

  const register = async (payload: RegisterPayload) => {
    setIsLoading(true);
    try {
      await authApi.register(payload);
      // Automatically login after successful registration
      await login({ email: payload.email, password: payload.password });
    } finally {
      setIsLoading(false);
    }
  };

  const updateUser = (updatedUser: User) => {
    setUser(updatedUser);
    localStorage.setItem('smartstudy_user', JSON.stringify(updatedUser));
    window.dispatchEvent(new Event('auth-updated'));
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        token,
        isLoading,
        login,
        register,
        logout,
        refreshUser,
        updateUser,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
};

// oxlint-disable-next-line react/only-export-components
export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};
