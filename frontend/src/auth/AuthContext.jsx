import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";

import {
  TOKEN_STORAGE_KEY,
  loginAccount,
  registerAccount,
} from "../api/client.js";

const AuthContext = createContext(null);

function readSavedToken() {
  return sessionStorage.getItem(TOKEN_STORAGE_KEY);
}

export function AuthProvider({ children }) {
  const [token, setToken] = useState(readSavedToken);

  const logout = useCallback(() => {
    sessionStorage.removeItem(TOKEN_STORAGE_KEY);
    setToken(null);
  }, []);

  useEffect(() => {
    window.addEventListener("auth:logout", logout);
    return () => window.removeEventListener("auth:logout", logout);
  }, [logout]);

  const login = useCallback(async (credentials) => {
    const result = await loginAccount(credentials);
    sessionStorage.setItem(TOKEN_STORAGE_KEY, result.access_token);
    setToken(result.access_token);
  }, []);

  const register = useCallback((credentials) => registerAccount(credentials), []);

  const value = useMemo(
    () => ({ token, isAuthenticated: Boolean(token), login, logout, register }),
    [token, login, logout, register],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) throw new Error("useAuth must be used inside AuthProvider");
  return context;
}
