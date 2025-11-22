import { create } from 'zustand';
import { settlementAPI } from '../services/api';

const useSettlementStore = create((set, get) => ({
  // State
  settlements: [],
  pendingSettlements: [],
  completedSettlements: [],
  currentSettlement: null,
  comments: [],
  loading: false,
  error: null,
  
  // Pagination for history
  pagination: {
    page: 1,
    perPage: 20,
    total: 0,
    pages: 0,
    hasNext: false,
    hasPrev: false,
  },
  
  // Summary stats
  summary: {
    totalSettled: 0,
    pendingCount: 0,
    completedCount: 0,
  },

  // Actions

  /**
   * Fetch settlement history with optional filters
   */
  fetchHistory: async (householdId, filters = {}) => {
    set({ loading: true, error: null });
    try {
      const response = await settlementAPI.getHistory(householdId, filters);
      set({
        settlements: response.data.settlements,
        pagination: response.data.pagination,
        summary: response.data.summary,
        loading: false,
      });
    } catch (error) {
      set({ 
        error: error.response?.data?.error || 'Failed to fetch settlements',
        loading: false 
      });
    }
  },

  /**
   * Fetch pending settlements only
   */
  fetchPendingSettlements: async (householdId) => {
    set({ loading: true, error: null });
    try {
      const response = await settlementAPI.getHistory(householdId, { status: 'pending' });
      set({
        pendingSettlements: response.data.settlements,
        loading: false,
      });
    } catch (error) {
      set({ 
        error: error.response?.data?.error || 'Failed to fetch pending settlements',
        loading: false 
      });
    }
  },

  /**
   * Fetch completed settlements only
   */
  fetchCompletedSettlements: async (householdId) => {
    set({ loading: true, error: null });
    try {
      const response = await settlementAPI.getHistory(householdId, { status: 'completed' });
      set({
        completedSettlements: response.data.settlements,
        loading: false,
      });
    } catch (error) {
      set({ 
        error: error.response?.data?.error || 'Failed to fetch completed settlements',
        loading: false 
      });
    }
  },

  /**
   * Create a new settlement
   */
  createSettlement: async (settlementData) => {
    set({ loading: true, error: null });
    try {
      const response = await settlementAPI.create(settlementData);
      const newSettlement = response.data.settlement;
      
      set(state => ({
        settlements: [newSettlement, ...state.settlements],
        pendingSettlements: [newSettlement, ...state.pendingSettlements],
        loading: false,
      }));
      
      return newSettlement;
    } catch (error) {
      set({ 
        error: error.response?.data?.error || 'Failed to create settlement',
        loading: false 
      });
      throw error;
    }
  },

  /**
   * Mark settlement as paid (by payer)
   */
  markAsPaid: async (settlementId, paymentData) => {
    set({ loading: true, error: null });
    try {
      const response = await settlementAPI.markPaid(settlementId, paymentData);
      const updatedSettlement = response.data.settlement;
      
      set(state => ({
        settlements: state.settlements.map(s => 
          s.id === settlementId ? updatedSettlement : s
        ),
        pendingSettlements: state.pendingSettlements.map(s => 
          s.id === settlementId ? updatedSettlement : s
        ),
        currentSettlement: updatedSettlement,
        loading: false,
      }));
      
      return updatedSettlement;
    } catch (error) {
      set({ 
        error: error.response?.data?.error || 'Failed to mark as paid',
        loading: false 
      });
      throw error;
    }
  },

  /**
   * Confirm receipt of payment (by receiver)
   */
  confirmReceipt: async (settlementId, receiptData = {}) => {
    set({ loading: true, error: null });
    try {
      const response = await settlementAPI.confirmReceipt(settlementId, receiptData);
      const updatedSettlement = response.data.settlement;
      
      set(state => ({
        settlements: state.settlements.map(s => 
          s.id === settlementId ? updatedSettlement : s
        ),
        pendingSettlements: state.pendingSettlements.filter(s => s.id !== settlementId),
        completedSettlements: [updatedSettlement, ...state.completedSettlements],
        currentSettlement: updatedSettlement,
        loading: false,
      }));
      
      return updatedSettlement;
    } catch (error) {
      set({ 
        error: error.response?.data?.error || 'Failed to confirm receipt',
        loading: false 
      });
      throw error;
    }
  },

  /**
   * Cancel a settlement
   */
  cancelSettlement: async (settlementId, cancellationData) => {
    set({ loading: true, error: null });
    try {
      const response = await settlementAPI.cancel(settlementId, cancellationData);
      const updatedSettlement = response.data.settlement;
      
      set(state => ({
        settlements: state.settlements.map(s => 
          s.id === settlementId ? updatedSettlement : s
        ),
        pendingSettlements: state.pendingSettlements.filter(s => s.id !== settlementId),
        currentSettlement: updatedSettlement,
        loading: false,
      }));
      
      return updatedSettlement;
    } catch (error) {
      set({ 
        error: error.response?.data?.error || 'Failed to cancel settlement',
        loading: false 
      });
      throw error;
    }
  },

  /**
   * Fetch comments for a settlement
   */
  fetchComments: async (settlementId) => {
    set({ loading: true, error: null });
    try {
      const response = await settlementAPI.getComments(settlementId);
      set({
        comments: response.data.comments,
        loading: false,
      });
    } catch (error) {
      set({ 
        error: error.response?.data?.error || 'Failed to fetch comments',
        loading: false 
      });
    }
  },

  /**
   * Add a comment to a settlement
   */
  addComment: async (settlementId, commentData) => {
    set({ loading: true, error: null });
    try {
      const response = await settlementAPI.addComment(settlementId, commentData);
      const newComment = response.data.comment;
      
      set(state => ({
        comments: [...state.comments, newComment],
        loading: false,
      }));
      
      return newComment;
    } catch (error) {
      set({ 
        error: error.response?.data?.error || 'Failed to add comment',
        loading: false 
      });
      throw error;
    }
  },

  /**
   * Set current settlement for viewing details
   */
  setCurrentSettlement: (settlement) => {
    set({ currentSettlement: settlement });
  },

  /**
   * Clear current settlement
   */
  clearCurrentSettlement: () => {
    set({ currentSettlement: null, comments: [] });
  },

  /**
   * Clear error
   */
  clearError: () => {
    set({ error: null });
  },

  /**
   * Reset store
   */
  reset: () => {
    set({
      settlements: [],
      pendingSettlements: [],
      completedSettlements: [],
      currentSettlement: null,
      comments: [],
      loading: false,
      error: null,
      pagination: {
        page: 1,
        perPage: 20,
        total: 0,
        pages: 0,
        hasNext: false,
        hasPrev: false,
      },
      summary: {
        totalSettled: 0,
        pendingCount: 0,
        completedCount: 0,
      },
    });
  },
}));

export default useSettlementStore;
