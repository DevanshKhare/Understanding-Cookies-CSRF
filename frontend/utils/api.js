// utils/api.js
import axios from "axios";
import Cookies from "js-cookie";

const api = axios.create({
  baseURL: "http://localhost:8000",
  withCredentials: true, // important to send/receive cookies
});

// Automatically attach CSRF token for unsafe methods
api.interceptors.request.use((config) => {
  const method = (config.method || "GET").toUpperCase();
  if (["POST", "PUT", "PATCH", "DELETE"].includes(method)) {
    const csrf = Cookies.get("csrf_token"); // read csrf_token cookie (non-HttpOnly)
    if (csrf) {
      config.headers["X-CSRF-Token"] = csrf;
    }
  }
  return config;
});

export default api;
