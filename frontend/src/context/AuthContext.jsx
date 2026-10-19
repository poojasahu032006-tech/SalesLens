
import React, {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useState,
} from 'react';
import api, { TOKEN_KEY } from '../services/api';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  // Restore the session and validate the saved token.
  useEffect(() => {
    let active = true;

    const restoreSession = async () => {
      const token = localStorage.getItem(TOKEN_KEY);

      if (!token) {
        if (active) setLoading(false);
        return;
      }

      try {
        const response = await api.getCurrentUser();

        if (active && response.success) {
          setUser(response.data);
        }
      } catch {
        localStorage.removeItem(TOKEN_KEY);
        if (active) setUser(null);
      } finally {
        if (active) setLoading(false);
      }
    };

    restoreSession();

    return () => {
      active = false;
    };
  }, []);

  const login = useCallback(async (email, password) => {
    const response = await api.login({ email, password });

    if (!response.success || !response.data?.access_token) {
      throw new Error(response.message || 'Login failed');
    }

    localStorage.setItem(TOKEN_KEY, response.data.access_token);
    setUser(response.data.user);

    return response.data.user;
  }, []);

  const register = useCallback(async (username, email, password) => {
    const response = await api.register({ username, email, password });

    if (!response.success) {
      throw new Error(response.message || 'Registration failed');
    }

    return response.data;
  }, []);

  const logout = useCallback(() => {
    localStorage.removeItem(TOKEN_KEY);
    setUser(null);
  }, []);

  const value = {
    user,
    loading,
    isAuthenticated: Boolean(user),
    login,
    register,
    logout,
  };

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);

  if (!context) {
    throw new Error('useAuth must be used inside an AuthProvider');
  }

  return context;
}
