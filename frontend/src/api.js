import axios from 'axios';

const api = axios.create({
  baseURL: '/api',
  headers: { 'Content-Type': 'application/json' },
});

export const getCafeBySlug = (slug) => api.get(`/cafe/${slug}/`);

export const getCafeCategories = (slug) => api.get(`/cafe/${slug}/categories/`);

export const getTableInfo = (slug, tableNumber) =>
  api.get(`/cafe/${slug}/table/${tableNumber}/`);

export const createOrder = (slug, data) =>
  api.post(`/cafe/${slug}/order/`, data);

export default api;
