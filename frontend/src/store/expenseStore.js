import { create } from 'zustand';
import { expenseAPI } from '../services/api';

const useExpenseStore = create((set, get) => ({
  expenses: [],
  lineItems: [],
  isLoading: false,
  
  // Feature 2: Enhanced Discovery state
  recentExpenses: [],
  categories: [],
  payers: [],
  stats: null,
  searchQuery: '',
  sortBy: 'date',
  sortOrder: 'desc',
  filters: {
    household: 'all',
    status: 'all',
    categories: [],
    payers: [],
    dateFrom: null,
    dateTo: null,
    minAmount: null,
    maxAmount: null,
  },
  pagination: {
    page: 1,
    perPage: 20,
    total: 0,
    pages: 0,
    hasNext: false,
    hasPrev: false,
  },

  // Feature 2: Search & Filter actions
  setSearchQuery: (query) => set({ searchQuery: query }),
  
  setSortBy: (field) => set({ sortBy: field }),
  
  setSortOrder: (order) => set({ sortOrder: order }),
  
  setFilter: (filterKey, value) => set((state) => ({
    filters: { ...state.filters, [filterKey]: value }
  })),
  
  clearFilters: () => set({
    filters: {
      household: 'all',
      status: 'all',
      categories: [],
      payers: [],
      dateFrom: null,
      dateTo: null,
      minAmount: null,
      maxAmount: null,
    },
    searchQuery: '',
    pagination: { ...get().pagination, page: 1 },
  }),
  
  setPage: (page) => set((state) => ({
    pagination: { ...state.pagination, page }
  })),
  
  setPerPage: (perPage) => set((state) => ({
    pagination: { ...state.pagination, perPage, page: 1 }
  })),

  // Feature 2: Enhanced fetch with search, filter, sort, pagination
  fetchExpenses: async (householdId) => {
    set({ isLoading: true });
    try {
      const state = get();
      const params = {
        search: state.searchQuery || undefined,
        sort_by: state.sortBy,
        sort_order: state.sortOrder,
        page: state.pagination.page,
        per_page: state.pagination.perPage,
      };

      // Add active filters
      if (state.filters.status !== 'all') {
        params.status = state.filters.status;
      }
      if (state.filters.categories.length > 0) {
        params.category = state.filters.categories.join(',');
      }
      if (state.filters.payers.length > 0) {
        params.payer_id = state.filters.payers.join(',');
      }
      if (state.filters.dateFrom) {
        params.date_from = state.filters.dateFrom;
      }
      if (state.filters.dateTo) {
        params.date_to = state.filters.dateTo;
      }
      if (state.filters.minAmount) {
        params.min_amount = state.filters.minAmount;
      }
      if (state.filters.maxAmount) {
        params.max_amount = state.filters.maxAmount;
      }

      const response = await expenseAPI.getAll(householdId, params);
      set({ 
        expenses: response.data.expenses,
        pagination: {
          page: response.data.page,
          perPage: response.data.per_page,
          total: response.data.total,
          pages: response.data.pages,
          hasNext: response.data.has_next,
          hasPrev: response.data.has_prev,
        },
        isLoading: false 
      });
      
      return response.data.expenses;
    } catch (error) {
      console.error('Error fetching expenses:', error);
      set({ isLoading: false });
      return [];
    }
  },

  // Feature 2: Dashboard recent expenses
  fetchRecentExpenses: async () => {
    try {
      const response = await expenseAPI.getDashboardRecent();
      set({ recentExpenses: response.data.expenses });
    } catch (error) {
      console.error('Error fetching recent expenses:', error);
    }
  },

  // Feature 2: Get available categories
  fetchCategories: async (householdId) => {
    try {
      const response = await expenseAPI.getCategories(householdId);
      set({ categories: response.data.categories });
    } catch (error) {
      console.error('Error fetching categories:', error);
    }
  },

  // Feature 2: Get available payers
  fetchPayers: async (householdId) => {
    try {
      const response = await expenseAPI.getPayers(householdId);
      set({ payers: response.data.payers });
    } catch (error) {
      console.error('Error fetching payers:', error);
    }
  },

  // Feature 2: Get expense stats
  fetchStats: async (householdId) => {
    try {
      const response = await expenseAPI.getStats(householdId);
      set({ stats: response.data });
    } catch (error) {
      console.error('Error fetching stats:', error);
    }
  },

  createExpense: async (expenseData) => {
    const response = await expenseAPI.create(expenseData);
    set((state) => ({
      expenses: [response.data.expense, ...state.expenses],
    }));
    return response.data.expense;
  },

  updateExpense: async (expenseId, expenseData) => {
    const response = await expenseAPI.update(expenseId, expenseData);
    set((state) => ({
      expenses: state.expenses.map((expense) =>
        expense.id === expenseId ? response.data.expense : expense
      ),
    }));
    return response.data.expense;
  },

  deleteExpense: async (expenseId, deletionReason) => {
    await expenseAPI.delete(expenseId, deletionReason);
    set((state) => ({
      expenses: state.expenses.map((expense) =>
        expense.id === expenseId
          ? { ...expense, status: 'pending_deletion' }
          : expense
      ),
    }));
  },

  approveDeletion: async (expenseId, status = 'approved') => {
    const response = await expenseAPI.approveDeletion(expenseId, status);
    
    if (response.data.deleted) {
      // Expense was fully deleted
      set((state) => ({
        expenses: state.expenses.filter((expense) => expense.id !== expenseId),
      }));
    } else {
      // Deletion was approved/rejected but not yet complete
      set((state) => ({
        expenses: state.expenses.map((expense) =>
          expense.id === expenseId ? response.data.expense : expense
        ),
      }));
    }
  },

  cancelDeletion: async (expenseId) => {
    const response = await expenseAPI.cancelDeletion(expenseId);
    set((state) => ({
      expenses: state.expenses.map((expense) =>
        expense.id === expenseId ? response.data.expense : expense
      ),
    }));
  },

  approveExpense: async (expenseId, status = 'approved', reason = null) => {
    await expenseAPI.approve(expenseId, status, reason);
    
    // Refresh expenses to get updated status
    set((state) => ({
      expenses: state.expenses.map((expense) =>
        expense.id === expenseId
          ? { ...expense, status: status === 'approved' ? 'approved' : 'disputed' }
          : expense
      ),
    }));
  },

  fetchLineItems: async (householdId) => {
    try {
      const response = await expenseAPI.getLineItems(householdId);
      set({ lineItems: response.data.line_items });
    } catch (error) {
      console.error('Error fetching line items:', error);
    }
  },
}));

export { useExpenseStore };
export default useExpenseStore;
