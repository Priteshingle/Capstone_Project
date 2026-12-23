import { createContext, useContext, useState } from "react";
import { authAPI } from "./api";

const AuthContext = createContext(null);

function decodeToken(token) {
  try {
    const payload = token.split(".")[1];
    const decoded = JSON.parse(
      decodeURIComponent(
        atob(payload.replace(/-/g, "+").replace(/_/g, "/"))
          .split("")
          .map((char) =>
            "%" + char.charCodeAt(0).toString(16).padStart(2, "0")
          )
          .join("")
      )
    );

    return decoded;
  } catch {
    return null;
  }
}

export function AuthProvider({ children }) {
  const [token, setToken] = useState(
    localStorage.getItem("access_token")
  );

  const [user, setUser] = useState(() => {
    const savedToken = localStorage.getItem("access_token");

    if (!savedToken) return null;

    const payload = decodeToken(savedToken);

    if (!payload || !payload.sub || !payload.role) return null;

    return {
      user_id: payload.sub,
      role: payload.role
    };
  });

  const login = async (email, password) => {
    const response = await authAPI.login({
      email,
      password
    });

    const accessToken = response.data.access_token;
    const payload = decodeToken(accessToken);

    if (!payload || !payload.sub || !payload.role) {
      throw new Error("Invalid authentication token");
    }

    localStorage.setItem("access_token", accessToken);

    setToken(accessToken);
    setUser({
      user_id: payload.sub,
      role: payload.role
    });

    return payload;
  };

  const register = async (email, password) => {
    return authAPI.register({
      email,
      password
    });
  };

  const logout = () => {
    localStorage.removeItem("access_token");
    setToken(null);
    setUser(null);
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        token,
        login,
        register,
        logout,
        isAuthenticated: Boolean(token && user),
        isAdmin: user?.role === "admin"
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}