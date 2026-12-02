
import axios from 'axios';

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:5000/api';

const TOKEN_KEY = 'saleslens_token';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 60000,
});

// Attach the JWT token to API requests when available.
apiClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem(TOKEN_KEY);

    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }

    return config;
  },
  (error) => Promise.reject(error)
);

// Unwrap the standard SalesLens response envelope.
apiClient.interceptors.response.use(
  (response) => response.data,
  (error) => {
    const errorMsg =
      error.response?.data?.error?.message ||
      error.message ||
      'Network communication error';

    return Promise.reject(new Error(errorMsg));
  }
);

export const api = {
  // Authentication
  login: (credentials) => apiClient.post('/auth/login', credentials),
  register: (userData) => apiClient.post('/auth/register', userData),
  getCurrentUser: () => apiClient.get('/auth/me'),

  // System Health
  getHealth: () => apiClient.get('/health'),

  // Analytics Engine Endpoints
  getAnalyticsSummary: () => apiClient.get('/analytics/summary'),
  getSalesTrends: (days = 90) =>
    apiClient.get(`/analytics/sales-trends?days=${days}`),
  getSalesByCity: () => apiClient.get('/analytics/sales-by-city'),
  getSalesByCategory: () => apiClient.get('/analytics/sales-by-category'),
  getRFMSegmentation: () => apiClient.get('/analytics/rfm'),
  getCustomerSummary: () => apiClient.get('/analytics/customer-summary'),
  getProductProfitability: () =>
    apiClient.get('/analytics/product-profitability'),
  getDiscountEffectiveness: () =>
    apiClient.get('/analytics/discount-effectiveness'),
  getBusinessInsights: () => apiClient.get('/analytics/business-insights'),

  // Products
  getProducts: (params = {}) => apiClient.get('/products', { params }),
  getProductById: (id) => apiClient.get(`/products/${id}`),
  createProduct: (productData) => apiClient.post('/products', productData),
  updateProduct: (id, productData) =>
    apiClient.put(`/products/${id}`, productData),
  getTopSellingProducts: (limit = 5) =>
    apiClient.get(`/products/top-selling?limit=${limit}`),
  getCategories: () => apiClient.get('/categories'),
  getCategoryById: (id) => apiClient.get(`/categories/${id}`),

  // Customers
  getCustomers: (params = {}) => apiClient.get('/customers', { params }),
  getCustomerById: (id) => apiClient.get(`/customers/${id}`),
  getTopCustomers: (limit = 5) => apiClient.get(`/customers/top?limit=${limit}`),

  // Orders
  getOrders: (params = {}) => apiClient.get('/orders', { params }),
  getOrderById: (id) => apiClient.get(`/orders/${id}`),

  // Inventory
  getInventory: (params = {}) => apiClient.get('/inventory', { params }),
  getLowStockItems: () => apiClient.get('/inventory/low-stock'),
  getInventorySummary: () => apiClient.get('/inventory/summary'),

  // Alerts
  getAlerts: (params = {}) => apiClient.get('/alerts', { params }),
  getAlertById: (id) => apiClient.get(`/alerts/${id}`),
  resolveAlert: (id) => apiClient.patch(`/alerts/${id}/resolve`),
};

export { TOKEN_KEY };
export default api;
