import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || "http://localhost:8000",
  headers: {
    "Content-Type": "application/json"
  }
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem("access_token");

  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }

  return config;
});

export const authAPI = {
  register: (data) =>
    api.post("/api/v1/auth/register", data),

  login: (data) =>
    api.post("/api/v1/auth/login", data),

  changePassword: (data) =>
    api.patch("/api/v1/auth/change-password", data)
};

export const ragAPI = {
  ask: (question) =>
    api.post("/api/v1/ask", { question })
};

export const documentAPI = {
  getAll: () =>
    api.get("/api/v1/documents/"),

  upload: (file) => {
    const formData = new FormData();
    formData.append("file", file);

    return api.post("/api/v1/documents/", formData, {
      headers: {
        "Content-Type": "multipart/form-data"
      }
    });
  },

  delete: (documentId) =>
    api.delete(`/api/v1/documents/${documentId}`)
};

export default api;