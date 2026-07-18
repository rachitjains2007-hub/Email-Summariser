const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

function getToken() {
  if (typeof window === "undefined") return null;
  return window.localStorage.getItem("access_token");
}

async function request(path, options = {}) {
  const token = getToken();
  const headers = {
    "Content-Type": "application/json",
    ...(options.headers || {}),
  };
  if (token) {
    headers["Authorization"] = `Bearer ${token}`;
  }

  const response = await fetch(`${API_URL}${path}`, {
    ...options,
    headers,
  });

  if (!response.ok) {
    const errorBody = await response.json().catch(() => ({}));
    throw new Error(errorBody.detail || `Request failed: ${response.status}`);
  }

  if (response.status === 204) return null;
  return response.json();
}

export const api = {
  getLoginUrl: () => request("/auth/login"),
  getMe: () => request("/auth/me"),

  syncEmails: (maxResults = 50) =>
    request("/emails/sync", { method: "POST", body: JSON.stringify({ max_results: maxResults }) }),

  listEmails: (params = {}) => {
    const query = new URLSearchParams(params).toString();
    return request(`/emails${query ? `?${query}` : ""}`);
  },

  archiveEmail: (emailId) => request(`/emails/${emailId}/archive`, { method: "POST" }),
  archiveAllSpam: () => request("/emails/spam/archive-all", { method: "POST" }),

  summarizeEmail: (emailId, retrievalMethod) =>
    request("/summary/email", {
      method: "POST",
      body: JSON.stringify({ email_id: emailId, retrieval_method: retrievalMethod }),
    }),

  createDigest: (retrievalMethod, maxEmails = 30) =>
    request("/summary/digest", {
      method: "POST",
      body: JSON.stringify({ retrieval_method: retrievalMethod, max_emails: maxEmails }),
    }),

  getLatestDigest: () => request("/summary/digest/latest"),

  compareRag: (query, topK = 5) =>
    request("/rag/compare", { method: "POST", body: JSON.stringify({ query, top_k: topK }) }),

  queryRag: (query, method, topK = 5) =>
    request(`/rag/query?method=${method}`, { method: "POST", body: JSON.stringify({ query, top_k: topK }) }),

  generateReplies: (emailId, tone, retrievalMethod) =>
    request("/replies/generate", {
      method: "POST",
      body: JSON.stringify({ email_id: emailId, tone, retrieval_method: retrievalMethod }),
    }),

  createReminder: (emailId, remindAt, note) =>
    request("/reminders", {
      method: "POST",
      body: JSON.stringify({ email_id: emailId, remind_at: remindAt, note }),
    }),

  listReminders: () => request("/reminders"),

  getPreferences: () => request("/preferences"),
  updatePreferences: (payload) =>
    request("/preferences", { method: "PUT", body: JSON.stringify(payload) }),
};

export function setToken(token) {
  if (typeof window !== "undefined") {
    window.localStorage.setItem("access_token", token);
  }
}

export function clearToken() {
  if (typeof window !== "undefined") {
    window.localStorage.removeItem("access_token");
  }
}

export function hasToken() {
  return Boolean(getToken());
}
