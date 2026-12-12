const API_BASE_URL = (import.meta.env.VITE_API_URL || (import.meta.env.DEV ? "http://localhost:8000" : "")).replace(/\/$/, "");

async function request(endpoint, { method = "GET", body, headers = {} } = {}, allowRefresh = true) {
  const token = typeof localStorage !== "undefined"
    ? localStorage.getItem("access_token")
    : null;
  const requestHeaders = { Accept: "application/json", ...headers };
  if (body !== undefined && !(body instanceof FormData)) {
    requestHeaders["Content-Type"] = "application/json";
  }
  if (token) requestHeaders.Authorization = `Bearer ${token}`;

  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    method,
    headers: requestHeaders,
    body: body === undefined
      ? undefined
      : body instanceof FormData ? body : JSON.stringify(body),
  });

  if (response.status === 204) return null;
  if (
    response.status === 401 && allowRefresh &&
    !["/api/auth/login/", "/api/auth/register/", "/api/auth/refresh/"].includes(endpoint)
  ) {
    const refresh = localStorage.getItem("refresh_token");
    if (refresh) {
      try {
        const refreshResponse = await fetch(`${API_BASE_URL}/api/auth/refresh/`, {
          method: "POST",
          headers: { "Content-Type": "application/json", Accept: "application/json" },
          body: JSON.stringify({ refresh }),
        });
        if (refreshResponse.ok) {
          const refreshed = await refreshResponse.json();
          localStorage.setItem("access_token", refreshed.access);
          return request(endpoint, { method, body, headers }, false);
        }
      } catch {
        // La session sera nettoyée ci-dessous.
      }
    }
    localStorage.removeItem("access_token");
    localStorage.removeItem("refresh_token");
  }

  const contentType = response.headers.get("content-type") || "";
  const payload = contentType.includes("application/json")
    ? await response.json()
    : await response.text();

  if (!response.ok) {
    const detail = payload?.detail
      || (payload && typeof payload === "object" ? JSON.stringify(payload) : payload)
      || `Erreur HTTP ${response.status}`;
    const error = new Error(detail);
    error.status = response.status;
    error.payload = payload;
    throw error;
  }
  return payload;
}

export const api = {
  baseUrl: API_BASE_URL,
  get: (endpoint, params = {}) => {
    const query = new URLSearchParams(
      Object.entries(params).filter(([, value]) => value !== undefined && value !== null)
    );
    return request(`${endpoint}${query.size ? `?${query}` : ""}`);
  },
  post: (endpoint, body) => request(endpoint, { method: "POST", body }),
  getServices: (params = {}) => api.get("/api/services/list/", params),
  getServiceBySlug: async (slug) => {
    const result = await api.get("/api/services/list/", { search: slug });
    const products = Array.isArray(result) ? result : result.results || [];
    return products.find((product) => product.slug === slug || product.name === slug) || null;
  },
  getCategories: () => api.get("/api/services/categories/"),
  getSlides: () => api.get("/api/content/slides/"),
  getArticles: () => api.get("/api/content/articles/"),
  getArticleBySlug: (slug) => api.get(`/api/content/articles/${encodeURIComponent(slug)}/`),
  createOrder: (items) => api.post("/api/orders/", { items }),
  sendContact: (data) => api.post("/api/contact/send/", data),
  search: (query) => api.get("/api/services/list/", { search: query }),
};

export const authApi = {
  async register(data) {
    const { username, email, password } = data;
    return request("/api/auth/register/", {
      method: "POST",
      body: { username, email, password },
    });
  },

  async login(username, password) {
    const data = await request("/api/auth/login/", {
      method: "POST",
      body: { username, password },
    });
    localStorage.setItem("access_token", data.access);
    localStorage.setItem("refresh_token", data.refresh);
    return data;
  },

  async getProfile() {
    const token = localStorage.getItem("access_token");
    if (!token) throw new Error("Session absente");
    return request("/api/auth/profile/", {
      headers: { Authorization: `Bearer ${token}` },
    });
  },

  logout() {
    localStorage.removeItem("access_token");
    localStorage.removeItem("refresh_token");
  },

  isLoggedIn() {
    return typeof localStorage !== "undefined" && !!localStorage.getItem("access_token");
  },
};
