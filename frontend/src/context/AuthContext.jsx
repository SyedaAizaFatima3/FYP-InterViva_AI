import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";
import { authApi } from "../services/endpoints";
import { tokens } from "../services/api";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [ready, setReady] = useState(false);

  // Restore the session from stored tokens on first load.
  useEffect(() => {
    let cancelled = false;
    async function restore() {
      if (!tokens.access && !tokens.refresh) { setReady(true); return; }
      try {
        const me = await authApi.me();
        if (!cancelled) setUser(me);
      } catch {
        tokens.clear();
      } finally {
        if (!cancelled) setReady(true);
      }
    }
    restore();
    const expired = () => setUser(null);
    window.addEventListener("interviva:session-expired", expired);
    return () => { cancelled = true; window.removeEventListener("interviva:session-expired", expired); };
  }, []);

  const login = useCallback(async (email, password) => { const u = await authApi.login(email, password); setUser(u); return u; }, []);
  const register = useCallback(async (payload) => { const u = await authApi.register(payload); setUser(u); return u; }, []);
  const logout = useCallback(async () => { await authApi.logout(); setUser(null); }, []);
  const refreshUser = useCallback(async () => { const u = await authApi.me(); setUser(u); return u; }, []);

  const value = useMemo(() => ({ user, ready, login, register, logout, refreshUser, setUser }), [user, ready, login, register, logout, refreshUser]);
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used inside AuthProvider");
  return ctx;
}
