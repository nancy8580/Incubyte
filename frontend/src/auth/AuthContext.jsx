import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";

import {
  TOKEN_STORAGE_KEY,
  getCurrentUser,
  loginAccount,
  registerAccount,
} from "../api/client.js";

const AuthContext = createContext(null);

function readSavedToken() {
  return sessionStorage.getItem(TOKEN_STORAGE_KEY);
}

export function AuthProvider({ children }) {
  const [token, setToken] = useState(readSavedToken);
  const [user, setUser] = useState(null);
  const [isLoading, setIsLoading] = useState(Boolean(readSavedToken()));

  const logout = useCallback(() => {
    sessionStorage.removeItem(TOKEN_STORAGE_KEY);
    setToken(null);
    setUser(null);
    setIsLoading(false);
  }, []);

  useEffect(() => {
    window.addEventListener("auth:logout", logout);
    return () => window.removeEventListener("auth:logout", logout);
  }, [logout]);

  useEffect(() => {
    if (!token) return undefined;
    let active = true;
    getCurrentUser()
      .then((currentUser) => {
        if (active) setUser(currentUser);
      })
      .catch(() => {
        if (active) setUser(null);
      })
      .finally(() => {
        if (active) setIsLoading(false);
      });
    return () => {
      active = false;
    };
  }, []);

  const login = useCallback(async (credentials) => {
    setIsLoading(true);
    try {
      const result = await loginAccount(credentials);
      sessionStorage.setItem(TOKEN_STORAGE_KEY, result.access_token);
      setToken(result.access_token);
      const currentUser = await getCurrentUser();
      setUser(currentUser);
    } catch (error) {
      sessionStorage.removeItem(TOKEN_STORAGE_KEY);
      setToken(null);
      setUser(null);
      throw error;
    } finally {
      setIsLoading(false);
    }
  }, []);

  const register = useCallback((credentials) => registerAccount(credentials), []);

  const value = useMemo(
    () => ({
      token,
      user,
      isAdmin: user?.role === "admin",
      isAuthenticated: Boolean(token),
      isLoading,
      login,
      logout,
      register,
    }),
    [token, user, isLoading, login, logout, register],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) throw new Error("useAuth must be used inside AuthProvider");
  return context;
}
