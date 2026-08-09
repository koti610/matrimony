import axios from "axios";

const api = axios.create({ baseURL: "/api" });

// FastAPI/Pydantic returns `detail` as a plain string for hand-raised
// HTTPExceptions, but as a LIST of {type, loc, msg, ...} objects for
// request-validation (422) errors. React can't render an object as a
// child, so every call site must funnel error responses through this
// instead of reading err.response.data.detail directly - otherwise a
// validation error crashes the whole page instead of showing a message.
export function errorMessage(err, fallback = "Something went wrong.") {
  const detail = err?.response?.data?.detail;
  if (typeof detail === "string") return detail;
  if (Array.isArray(detail)) return detail.map((d) => d.msg || JSON.stringify(d)).join(" · ");
  // No JSON `detail` at all - e.g. a proxy-level rejection (413 from nginx's
  // upload size limit) or a network failure never reaches the FastAPI error
  // handler, so there's no `detail` to read. Surface the status/network
  // error instead of a fully generic message, so this is diagnosable
  // without opening devtools.
  const status = err?.response?.status;
  if (status === 413) return "That file is too large.";
  if (status) return `${fallback} (server returned ${status})`;
  if (err?.message) return `${fallback} (${err.message})`;
  return fallback;
}

api.interceptors.request.use((config) => {
  const token = localStorage.getItem("matrimony_token");
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

export const AuthAPI = {
  register: (payload) => api.post("/auth/register", payload).then((r) => r.data),
  login: (payload) => api.post("/auth/login", payload).then((r) => r.data),
  me: () => api.get("/auth/me").then((r) => r.data),
  requestOtp: () => api.post("/auth/otp/request"),
  verifyOtp: (code) => api.post("/auth/otp/verify", { code }).then((r) => r.data),
  forgotPassword: (email) => api.post("/auth/password/forgot", { email }),
  getCaptcha: () => api.get("/auth/captcha").then((r) => r.data),
  resetPassword: (payload) => api.post("/auth/password/reset", payload).then((r) => r.data),
  updatePhone: (phone) => api.put("/auth/phone", { phone }).then((r) => r.data),
  requestPhoneOtp: () => api.post("/auth/otp/phone/request"),
  verifyPhoneOtp: (code) => api.post("/auth/otp/phone/verify", { code }).then((r) => r.data),
  deleteAccount: (password) => api.delete("/auth/me", { data: { password } }),
};

export const ProfileAPI = {
  getMine: () => api.get("/profiles/me").then((r) => r.data),
  save: (payload) => api.put("/profiles/me", payload).then((r) => r.data),
  get: (id) => api.get(`/profiles/${id}`).then((r) => r.data),
  uploadPhoto: (file, isPrimary) => {
    const form = new FormData();
    form.append("file", file);
    return api.post("/profiles/me/photos", form, {
      params: { is_primary: isPrimary || false },
      headers: { "Content-Type": "multipart/form-data" },
    }).then((r) => r.data);
  },
  removePhoto: (url) => api.delete("/profiles/me/photos", { params: { url } }).then((r) => r.data),
  requestVerification: (file) => {
    const form = new FormData();
    form.append("document", file);
    return api.post("/profiles/me/verification/request", form, { headers: { "Content-Type": "multipart/form-data" } }).then((r) => r.data);
  },
  getViewers: () => api.get("/profiles/me/viewers").then((r) => r.data),
  getBlocked: () => api.get("/profiles/me/blocked").then((r) => r.data),
  block: (profileId) => api.post(`/profiles/${profileId}/block`).then((r) => r.data),
  unblock: (profileId) => api.delete(`/profiles/${profileId}/block`),
  report: (profileId, reason, details) => api.post(`/profiles/${profileId}/report`, { reason, details }).then((r) => r.data),
  getCompatibility: (profileId) => api.get(`/profiles/${profileId}/compatibility`).then((r) => r.data),
  boost: () => api.post("/profiles/me/boost").then((r) => r.data),
};

export const SearchAPI = {
  search: (filters) => api.post("/search/profiles", filters).then((r) => r.data),
  recommendations: (limit = 10) => api.get("/search/recommendations", { params: { limit } }).then((r) => r.data),
};

export const PaymentAPI = {
  plans: () => api.get("/payments/plans").then((r) => r.data),
  checkout: (planTier) => api.post("/payments/checkout", { plan_tier: planTier }).then((r) => r.data),
  verify: (payload) => api.post("/payments/verify", payload).then((r) => r.data),
  orders: () => api.get("/payments/orders").then((r) => r.data),
};

export const CallAPI = {
  history: () => api.get("/calls/history").then((r) => r.data),
};

export const SuccessStoryAPI = {
  list: () => api.get("/success-stories").then((r) => r.data),
};

export const ContactAPI = {
  submit: (payload) => api.post("/contact", payload).then((r) => r.data),
};

export const PushAPI = {
  getVapidKey: () => api.get("/push/vapid-public-key").then((r) => r.data),
  subscribe: (sub) => api.post("/push/subscribe", sub),
  unsubscribe: (endpoint) => api.delete("/push/subscribe", { params: { endpoint } }),
};

export const InterestAPI = {
  send: (toProfileId) => api.post("/interests", { to_profile_id: toProfileId }).then((r) => r.data),
  accept: (id) => api.post(`/interests/${id}/accept`).then((r) => r.data),
  decline: (id) => api.post(`/interests/${id}/decline`).then((r) => r.data),
  withdraw: (id) => api.post(`/interests/${id}/withdraw`).then((r) => r.data),
  received: (status, page = 1, pageSize = 20) =>
    api.get("/interests/received", { params: { status: status || undefined, page, page_size: pageSize } }).then((r) => r.data),
  sent: (status, page = 1, pageSize = 20) =>
    api.get("/interests/sent", { params: { status: status || undefined, page, page_size: pageSize } }).then((r) => r.data),
};

export const ShortlistAPI = {
  add: (targetProfileId) => api.post("/shortlist", { target_profile_id: targetProfileId }).then((r) => r.data),
  remove: (targetProfileId) => api.delete(`/shortlist/${targetProfileId}`),
  list: (page = 1, pageSize = 20) => api.get("/shortlist", { params: { page, page_size: pageSize } }).then((r) => r.data),
};

export const MessageAPI = {
  send: (toProfileId, body) => api.post("/messages", { to_profile_id: toProfileId, body }).then((r) => r.data),
  threads: (page = 1, pageSize = 20) => api.get("/messages/threads", { params: { page, page_size: pageSize } }).then((r) => r.data),
  thread: (otherProfileId, before) => api.get(`/messages/thread/${otherProfileId}`, { params: { before: before || undefined } }).then((r) => r.data),
};

export const AdminAPI = {
  listProfiles: (status) => api.get("/admin/profiles", { params: { status: status || undefined } }).then((r) => r.data),
  moderate: (profileId, status, rejectionReason) =>
    api.post(`/admin/profiles/${profileId}/moderate`, { status, rejection_reason: rejectionReason || null }).then((r) => r.data),
  listVerifications: () => api.get("/admin/verifications").then((r) => r.data),
  setVerification: (profileId, approve) => api.post(`/admin/profiles/${profileId}/verify`, null, { params: { approve } }).then((r) => r.data),
  setPremium: (profileId, isPremium) => api.post(`/admin/profiles/${profileId}/premium`, null, { params: { is_premium: isPremium } }).then((r) => r.data),
  listReports: (status) => api.get("/admin/reports", { params: { status: status || undefined } }).then((r) => r.data),
  resolveReport: (reportId, status) => api.post(`/admin/reports/${reportId}/resolve`, { status }).then((r) => r.data),
  getAnalytics: () => api.get("/admin/analytics").then((r) => r.data),
  listSuccessStories: () => api.get("/admin/success-stories").then((r) => r.data),
  createSuccessStory: (payload) => api.post("/admin/success-stories", payload).then((r) => r.data),
  deleteSuccessStory: (id) => api.delete(`/admin/success-stories/${id}`),
  listContactMessages: () => api.get("/admin/contact-messages").then((r) => r.data),
  resolveContactMessage: (id) => api.post(`/admin/contact-messages/${id}/resolve`).then((r) => r.data),
  listUsers: (q, page = 1, pageSize = 50) => api.get("/admin/users", { params: { q: q || undefined, page, page_size: pageSize } }).then((r) => r.data),
  suspendUser: (userId, isActive) => api.post(`/admin/users/${userId}/suspend`, null, { params: { is_active: isActive } }).then((r) => r.data),
  listUserOrders: (userId) => api.get(`/admin/users/${userId}/orders`).then((r) => r.data),
  getPaymentsSummary: () => api.get("/admin/payments/summary").then((r) => r.data),
  listPayments: (params) => api.get("/admin/payments", { params }).then((r) => r.data),
};

export default api;
