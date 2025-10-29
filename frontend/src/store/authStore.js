import { create } from 'zustand';
import { authAPI } from '../services/api';

const useAuthStore = create((set) => ({
  user: null,
  isAuthenticated: false,
  isLoading: true,

  login: async (email, password) => {
    const response = await authAPI.login({ email, password });
    const { access_token, refresh_token, user } = response.data;
    
    localStorage.setItem('access_token', access_token);
    localStorage.setItem('refresh_token', refresh_token);
    
    set({ user, isAuthenticated: true });
    return response.data;
  },

  register: async (name, email, password) => {
    const response = await authAPI.register({ name, email, password });
    const { access_token, refresh_token, user } = response.data;
    
    localStorage.setItem('access_token', access_token);
    localStorage.setItem('refresh_token', refresh_token);
    
    set({ user, isAuthenticated: true });
    return response.data;
  },

  logout: () => {
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
    set({ user: null, isAuthenticated: false });
  },

  checkAuth: async () => {
    const token = localStorage.getItem('access_token');
    
    if (!token) {
      set({ isLoading: false, isAuthenticated: false });
      return;
    }

    try {
      const response = await authAPI.getCurrentUser();
      set({ user: response.data.user, isAuthenticated: true, isLoading: false });
    } catch (error) {
      localStorage.removeItem('access_token');
      localStorage.removeItem('refresh_token');
      set({ user: null, isAuthenticated: false, isLoading: false });
    }
  },

  // Profile Management
  updateProfile: async (data) => {
    const response = await authAPI.updateProfile(data);
    set({ user: response.data.user });
    return response.data;
  },

  // Password Management
  changePassword: async (data) => {
    const response = await authAPI.changePassword(data);
    return response.data;
  },

  forgotPassword: async (email) => {
    const response = await authAPI.forgotPassword(email);
    return response.data;
  },

  resetPassword: async (data) => {
    const response = await authAPI.resetPassword(data);
    return response.data;
  },

  // Notification Preferences
  updateNotificationPreferences: async (data) => {
    const response = await authAPI.updateNotificationPreferences(data);
    // Update user in store with new preferences
    set((state) => ({
      user: {
        ...state.user,
        notification_preferences: response.data.notification_preferences,
      },
    }));
    return response.data;
  },

  // Email Verification
  resendVerification: async () => {
    const response = await authAPI.resendVerification();
    return response.data;
  },

  verifyEmail: async (token) => {
    const response = await authAPI.verifyEmail(token);
    // Update email_verified status
    set((state) => ({
      user: {
        ...state.user,
        email_verified: true,
      },
    }));
    return response.data;
  },
}));

export { useAuthStore };
export default useAuthStore;
