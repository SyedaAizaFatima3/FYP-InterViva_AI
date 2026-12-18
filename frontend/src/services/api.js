import axios from "axios";

export const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000/api";
const ACCESS = "interviva.access";
const REFRESH = "interviva.refresh";

export const tokens = {
  get access() { return localStorage.getItem(ACCESS); },
  get refresh() { return localStorage.getItem(REFRESH); },
  set({ access, refresh }) {
    if (access) localStorage.setItem(ACCESS, access);
    if (refresh) localStorage.setItem(REFRESH, refresh);
  },
  clear() { localStorage.removeItem(ACCESS); localStorage.removeItem(REFRESH); },
};

const api = axios.create({ baseURL: API_BASE_URL, timeout: 60000 });

api.interceptors.request.use((config) => {
  const token = tokens.access;
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

// One refresh request at a time; every 401 waits for the same promise.
let refreshing = null;
async function refreshAccessToken() {
  if (!tokens.refresh) throw new Error("No refresh token");
  if (!refreshing) {
    refreshing = axios
      .post(`${API_BASE_URL}/auth/token/refresh/`, { refresh: tokens.refresh })
      .then(({ data }) => { tokens.set(data); return data.access; })
      .finally(() => { refreshing = null; });
  }
  return refreshing;
}

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const original = error.config;
    const isAuthCall = original?.url?.includes("/auth/login") || original?.url?.includes("/auth/register") || original?.url?.includes("/auth/token/refresh");
    if (error.response?.status === 401 && original && !original._retried && !isAuthCall && tokens.refresh) {
      original._retried = true;
      try {
        const access = await refreshAccessToken();
        original.headers.Authorization = `Bearer ${access}`;
        return api(original);
      } catch {
        tokens.clear();
        window.dispatchEvent(new Event("interviva:session-expired"));
      }
    }
    return Promise.reject(error);
  }
);

/** Turn any axios/network error into a short human readable message. */
export function errorMessage(error, fallback = "Something went wrong. Please try again.") {
  if (!error) return fallback;
  if (error.code === "ERR_NETWORK" || error.message === "Network Error") {
    return "Cannot reach the InterViva server. Check that the backend is running on " + API_BASE_URL.replace(/\/api$/, "") + ".";
  }
  if (error.code === "ECONNABORTED") return "The server took too long to respond. Please try again.";
  const data = error.response?.data;
  if (data?.detail) return String(data.detail);
  if (data && typeof data === "object") {
    const first = Object.values(data)[0];
    if (Array.isArray(first) && first[0]) return String(first[0]);
    if (typeof first === "string") return first;
  }
  return error.response?.status >= 500 ? "The server hit an error. Please try again in a moment." : fallback;
}

/** Field level errors from DRF: { field: "message" } */
export function fieldErrors(error) {
  const errors = error.response?.data?.errors || {};
  const out = {};
  const walk = (obj, prefix = "") => {
    Object.entries(obj).forEach(([key, value]) => {
      if (Array.isArray(value) && typeof value[0] === "string") out[prefix + key] = value[0];
      else if (value && typeof value === "object" && !Array.isArray(value)) walk(value, `${prefix}${key}.`);
    });
  };
  walk(errors);
  return out;
}

export default api;
