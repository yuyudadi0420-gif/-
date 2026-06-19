import axios from 'axios'

const api = axios.create({ baseURL: '/api' })

export function setAuthToken(token) {
  if (token) {
    api.defaults.headers.common['Authorization'] = `Bearer ${token}`
  } else {
    delete api.defaults.headers.common['Authorization']
  }
}

let onUnauthorized = null
export function setUnauthorizedHandler(handler) {
  onUnauthorized = handler
}

api.interceptors.response.use(
  (res) => res,
  (err) => {
    if (err.response?.status === 401 && onUnauthorized) {
      onUnauthorized()
    }
    return Promise.reject(err)
  }
)

export const authAPI = {
  login: (username, password) => api.post('/auth/login', { username, password }),
  me: () => api.get('/auth/me'),
  listUsers: () => api.get('/auth/users'),
  createUser: (data) => api.post('/auth/users', data),
}

export const categoriesAPI = {
  list: () => api.get('/categories'),
  create: (data) => api.post('/categories', data),
  update: (id, data) => api.put(`/categories/${id}`, data),
  delete: (id) => api.delete(`/categories/${id}`),
}

export const storesAPI = {
  list: () => api.get('/stores'),
  get: (id) => api.get(`/stores/${id}`),
  create: (data) => api.post('/stores', data),
}

export const productsAPI = {
  list: (params) => api.get('/products', { params }),
  get: (id) => api.get(`/products/${id}`),
  create: (data) => api.post('/products', data),
  update: (id, data) => api.put(`/products/${id}`, data),
  delete: (id) => api.delete(`/products/${id}`),
}

export const inventoryAPI = {
  list: (params) => api.get('/inventory', { params }),
  alerts: (params) => api.get('/inventory/alerts', { params }),
  adjust: (data) => api.post('/inventory/adjust', data),
  movements: (params) => api.get('/inventory/movements', { params }),
  expiring: (params) => api.get('/inventory/expiring', { params }),
}

export const transactionsAPI = {
  list: (params) => api.get('/transactions', { params }),
  get: (id) => api.get(`/transactions/${id}`),
  create: (data) => api.post('/transactions', data),
  todaySummary: (params) => api.get('/transactions/today-summary', { params }),
}

export const reportsAPI = {
  dashboard: (params) => api.get('/reports/dashboard', { params }),
  salesTrend: (days, params) => api.get('/reports/sales-trend', { params: { days, ...params } }),
  topProducts: (params) => api.get('/reports/top-products', { params }),
  categoryBreakdown: (days, params) => api.get('/reports/category-breakdown', { params: { days, ...params } }),
  profit: (days, params) => api.get('/reports/profit', { params: { days, ...params } }),
}

export const forecastAPI = {
  get: (params) => api.get('/forecast', { params }),
}

export const notificationsAPI = {
  list: () => api.get('/notifications'),
}

export const auditAPI = {
  list: (params) => api.get('/audit-logs', { params }),
}

export const diagnosisAPI = {
  get: (params) => api.get('/diagnosis', { params }),
}

export const pricingAPI = {
  suggestions: (params) => api.get('/pricing/suggestions', { params }),
}

export const membersAPI = {
  list: (params) => api.get('/members', { params }),
  create: (data) => api.post('/members', data),
}

export const procurementAPI = {
  suppliers: () => api.get('/suppliers'),
  createSupplier: (data) => api.post('/suppliers', data),
  list: (params) => api.get('/purchase-orders', { params }),
  create: (data) => api.post('/purchase-orders', data),
  updateStatus: (id, status) => api.put(`/purchase-orders/${id}/status`, { status }),
}

export const transfersAPI = {
  recommendations: () => api.get('/transfers/recommendations'),
  list: (params) => api.get('/transfers', { params }),
  create: (data) => api.post('/transfers', data),
  updateStatus: (id, status) => api.put(`/transfers/${id}/status`, { status }),
}

export default api
