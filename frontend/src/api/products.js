import { api } from './client.js';

export const productsApi = {
  list(params = {}) {
    const qs = new URLSearchParams(params).toString();
    return api.get(`/products/${qs ? '?' + qs : ''}`);
  },

  featured() {
    return api.get('/products/?featured=true&limit=8');
  },

  detail(slug) {
    return api.get(`/products/${slug}/`);
  },

  search(query) {
    return api.get(`/products/?search=${encodeURIComponent(query)}`);
  },
};
