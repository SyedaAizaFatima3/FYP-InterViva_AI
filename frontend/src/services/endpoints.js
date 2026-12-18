import api, { tokens } from "./api";

const data = (promise) => promise.then((r) => r.data);

export const authApi = {
  async register(payload) {
    const res = await data(api.post("/auth/register/", payload));
    tokens.set(res);
    return res.user;
  },
  async login(email, password) {
    const res = await data(api.post("/auth/login/", { email, password }));
    tokens.set(res);
    return res.user;
  },
  async logout() {
    const refresh = tokens.refresh;
    tokens.clear();
    if (refresh) { try { await api.post("/auth/logout/", { refresh }); } catch { /* token already invalid */ } }
  },
  me: () => data(api.get("/auth/me/")),
  updateMe: (payload) => data(api.patch("/auth/me/", payload)),
  updateMeForm: (formData) => data(api.patch("/auth/me/", formData, { headers: { "Content-Type": "multipart/form-data" } })),
  deleteAccount: (password) => api.delete("/auth/me/", { data: { password } }),
  async changePassword(payload) {
    const res = await data(api.post("/auth/change-password/", payload));
    tokens.set(res);
    return res;
  },
  requestReset: (email) => data(api.post("/auth/password-reset/", { email })),
  confirmReset: (payload) => data(api.post("/auth/password-reset/confirm/", payload)),
  notifications: () => data(api.get("/auth/notifications/")),
  readAllNotifications: () => data(api.post("/auth/notifications/read-all/")),
  readNotification: (id) => api.post(`/auth/notifications/${id}/read/`),
};

export const interviewApi = {
  create: (payload) => data(api.post("/interviews/", payload)),
  list: (params) => data(api.get("/interviews/", { params })),
  get: (id) => data(api.get(`/interviews/${id}/`)),
  saveAnswer: (id, payload) => data(api.post(`/interviews/${id}/answers/`, payload)),
  complete: (id, payload) => data(api.post(`/interviews/${id}/complete/`, payload)),
  report: (id) => data(api.get(`/interviews/${id}/report/`)),
  remove: (id) => api.delete(`/interviews/${id}/`),
};

export const analyticsApi = {
  dashboard: () => data(api.get("/analytics/dashboard/")),
  progress: () => data(api.get("/analytics/progress/")),
  search: (q) => data(api.get("/analytics/search/", { params: { q } })),
};

export const questionApi = {
  list: (params) => data(api.get("/questions/", { params })),
  filters: () => data(api.get("/questions/filters/")),
};
