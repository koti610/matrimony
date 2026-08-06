import React, { createContext, useContext, useEffect, useState } from "react";
import { AuthAPI } from "../api/client.js";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const token = localStorage.getItem("matrimony_token");
    if (!token) { setLoading(false); return; }
    AuthAPI.me().then(setUser).catch(() => localStorage.removeItem("matrimony_token")).finally(() => setLoading(false));
  }, []);

  async function login(email, password) {
    const data = await AuthAPI.login({ email, password });
    localStorage.setItem("matrimony_token", data.access_token);
    setUser(data.user);
    return data.user;
  }

  async function register(email, password, phone) {
    const data = await AuthAPI.register({ email, password, phone: phone || undefined });
    localStorage.setItem("matrimony_token", data.access_token);
    setUser(data.user);
    return data.user;
  }

  function logout() {
    localStorage.removeItem("matrimony_token");
    setUser(null);
  }

  function refreshUser() {
    return AuthAPI.me().then(setUser);
  }

  return (
    <AuthContext.Provider value={{ user, loading, login, register, logout, refreshUser }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}
