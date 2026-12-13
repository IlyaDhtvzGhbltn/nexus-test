import { createContext, useContext, useEffect, useState, ReactNode } from 'react';
import { api, TOKEN_KEY } from './api';
import type { User } from './types';

interface AuthState {
  user: User | null;
  loading: boolean;
  login: (login: string, password: string, code?: string) => Promise<'ok' | 'code_required'>;
  logout: () => void;
}

const AuthContext = createContext<AuthState>(null!);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!localStorage.getItem(TOKEN_KEY)) {
      setLoading(false);
      return;
    }
    api
      .get<User>('/api/auth/me')
      .then((res) => setUser(res.data))
      .catch(() => localStorage.removeItem(TOKEN_KEY))
      .finally(() => setLoading(false));
  }, []);

  const login = async (loginName: string, password: string, code?: string) => {
    const form = new URLSearchParams({ username: loginName, password });
    if (code) form.set('code', code);
    const { data } = await api.post('/api/auth/login', form);
    if (data.two_factor_required) return 'code_required' as const;
    localStorage.setItem(TOKEN_KEY, data.access_token);
    const me = await api.get<User>('/api/auth/me');
    setUser(me.data);
    return 'ok' as const;
  };

  const logout = () => {
    localStorage.removeItem(TOKEN_KEY);
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, loading, login, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export const useAuth = () => useContext(AuthContext);
