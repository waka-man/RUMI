import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:5000/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Response interceptor to handle token refresh
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;

    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;

      try {
        const refreshToken = localStorage.getItem('refresh_token');
        const response = await axios.post(`${API_BASE_URL}/auth/refresh`, null, {
          headers: {
            Authorization: `Bearer ${refreshToken}`,
          },
        });

        const { access_token } = response.data;
        localStorage.setItem('access_token', access_token);

        originalRequest.headers.Authorization = `Bearer ${access_token}`;
        return api(originalRequest);
      } catch (refreshError) {
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
        window.location.href = '/login';
        return Promise.reject(refreshError);
      }
    }

    return Promise.reject(error);
  }
);

// Auth API
export const authAPI = {
  register: (data) => api.post('/auth/register', data),
  login: (data) => api.post('/auth/login', data),
  getCurrentUser: () => api.get('/auth/me'),
  refresh: () => api.post('/auth/refresh'),
  
  // Profile Management
  getProfile: () => api.get('/auth/profile'),
  updateProfile: (data) => api.put('/auth/profile', data),
  
  // Password Management
  changePassword: (data) => api.put('/auth/change-password', data),
  forgotPassword: (email) => api.post('/auth/forgot-password', { email }),
  resetPassword: (data) => api.post('/auth/reset-password', data),
  
  // Notification Preferences
  updateNotificationPreferences: (data) => api.put('/auth/notification-preferences', data),
  
  // Email Verification
  resendVerification: () => api.post('/auth/resend-verification'),
  verifyEmail: (token) => api.get(`/auth/verify-email/${token}`),
};

// Household API
export const householdAPI = {
  getAll: () => api.get('/households/'),
  create: (data) => api.post('/households/', data),
  get: (id) => api.get(`/households/${id}`),
  join: (inviteCode) => api.post('/households/join', { invite_code: inviteCode }),
  getMembers: (id) => api.get(`/households/${id}/members`),
  leave: (id) => api.post(`/households/${id}/leave`),
};

// Expense API
export const expenseAPI = {
  getAll: (householdId = null, params = {}) => {
    const queryParams = householdId ? { household_id: householdId, ...params } : params;
    return api.get('/expenses/', { params: queryParams });
  },
  create: (data) => api.post('/expenses/', data),
  get: (id) => api.get(`/expenses/${id}`),
  update: (id, data) => api.put(`/expenses/${id}`, data),
  delete: (id, deletion_reason) => api.delete(`/expenses/${id}`, { data: { deletion_reason } }),
  approve: (id, status, reason) => api.post(`/expenses/${id}/approve`, { status, reason }),
  approveDeletion: (id, status) => api.post(`/expenses/${id}/approve-deletion`, { status }),
  cancelDeletion: (id) => api.post(`/expenses/${id}/cancel-deletion`),
  getLineItems: (householdId) => api.get(`/expenses/line-items/${householdId}`),
  
  // Feature 2: Enhanced Discovery endpoints
  getDashboardRecent: () => api.get('/expenses/dashboard-recent'),
  getCategories: (householdId) => api.get('/expenses/categories', { params: { household_id: householdId } }),
  getPayers: (householdId) => api.get('/expenses/payers', { params: { household_id: householdId } }),
  getStats: (householdId) => api.get('/expenses/stats', { params: { household_id: householdId } }),
};

// Settlement API
export const settlementAPI = {
  // Calculate balances with optional period filtering
  calculateBalances: (householdId, params = {}) => 
    api.get('/settlements/balances', { 
      params: { household_id: householdId, ...params } 
    }),
  
  // Create new settlement
  create: (data) => api.post('/settlements/', data),
  
  // Mark settlement as paid (by payer)
  markPaid: (settlementId, data) => 
    api.put(`/settlements/${settlementId}/mark-paid`, data),
  
  // Confirm receipt (by receiver)
  confirmReceipt: (settlementId, data) => 
    api.put(`/settlements/${settlementId}/confirm`, data),
  
  // Cancel settlement
  cancel: (settlementId, data) => 
    api.put(`/settlements/${settlementId}/cancel`, data),
  
  // Get settlement history with filters
  getHistory: (householdId, params = {}) => 
    api.get('/settlements/history', { 
      params: { household_id: householdId, ...params } 
    }),
  
  // Get comments for a settlement
  getComments: (settlementId) => 
    api.get(`/settlements/${settlementId}/comments`),
  
  // Add comment to settlement
  addComment: (settlementId, data) => 
    api.post(`/settlements/${settlementId}/comments`, data),
};

export default api;
