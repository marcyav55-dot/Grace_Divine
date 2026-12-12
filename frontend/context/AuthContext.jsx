import { createContext, useContext, useEffect, useState } from "react";
import { authApi } from "../services/api";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;
    const loadUser = async () => {
      try {
        if (authApi.isLoggedIn()) {
          const profile = await authApi.getProfile();
          if (active) setUser(profile);
        }
      } catch {
        authApi.logout();
      } finally {
        if (active) setLoading(false);
      }
    };
    loadUser();
    return () => { active = false; };
  }, []);

  const login = async (username, password) => {
    await authApi.login(username, password);
    const profile = await authApi.getProfile();
    setUser(profile);
    return profile;
  };

  const register = async (data) => {
    await authApi.register(data);
    return login(data.username, data.password);
  };

  const logout = () => {
    authApi.logout();
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, loading, login, register, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) throw new Error("useAuth doit être utilisé dans AuthProvider.");
  return context;
}
