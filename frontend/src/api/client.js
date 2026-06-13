const BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';

class ApiError extends Error {
  constructor(status, message, data) {
    super(message);
    this.status = status;
    this.data   = data;
    this.name   = 'ApiError';
  }
}

async function request(endpoint, options = {}) {
  const token = localStorage.getItem('gisoo_token');

  const config = {
    headers: {
      'Content-Type': 'application/json',
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...options.headers,
    },
    ...options,
  };

  const res = await fetch(`${BASE_URL}${endpoint}`, config);

  if (!res.ok) {
    let errData;
    try { errData = await res.json(); } catch { errData = null; }
    throw new ApiError(res.status, `HTTP ${res.status}`, errData);
  }

  // 204 No Content
  if (res.status === 204) return null;
  return res.json();
}

export const api = {
  get:    (url, opts)        => request(url, { method: 'GET',    ...opts }),
  post:   (url, body, opts)  => request(url, { method: 'POST',   body: JSON.stringify(body), ...opts }),
  put:    (url, body, opts)  => request(url, { method: 'PUT',    body: JSON.stringify(body), ...opts }),
  patch:  (url, body, opts)  => request(url, { method: 'PATCH',  body: JSON.stringify(body), ...opts }),
  delete: (url, opts)        => request(url, { method: 'DELETE', ...opts }),
};
