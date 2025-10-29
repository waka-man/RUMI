import { create } from 'zustand';
import { householdAPI } from '../services/api';

const useHouseholdStore = create((set, get) => ({
  households: [],
  currentHousehold: null,
  members: [],
  isLoading: false,

  fetchHouseholds: async () => {
    set({ isLoading: true });
    try {
      const response = await householdAPI.getAll();
      set({ households: response.data.households, isLoading: false });
      
      // Set first household as current if none selected
      if (!get().currentHousehold && response.data.households.length > 0) {
        set({ currentHousehold: response.data.households[0] });
      }
      
      return response.data.households;
    } catch (error) {
      console.error('Error fetching households:', error);
      set({ isLoading: false });
      return [];
    }
  },

  createHousehold: async (name) => {
    const response = await householdAPI.create({ name });
    const newHousehold = response.data.household;
    
    set((state) => ({
      households: [...state.households, newHousehold],
      currentHousehold: newHousehold,
    }));
    
    return newHousehold;
  },

  joinHousehold: async (inviteCode) => {
    const response = await householdAPI.join(inviteCode);
    const household = response.data.household;
    
    set((state) => ({
      households: [...state.households, household],
      currentHousehold: household,
    }));
    
    return household;
  },

  setCurrentHousehold: (household) => {
    set({ currentHousehold: household });
  },

  fetchMembers: async (householdId) => {
    try {
      const response = await householdAPI.getMembers(householdId);
      set({ members: response.data.members });
      return response.data.members;
    } catch (error) {
      console.error('Error fetching members:', error);
      return [];
    }
  },

  leaveHousehold: async (householdId) => {
    await householdAPI.leave(householdId);
    set((state) => ({
      households: state.households.filter((h) => h.id !== householdId),
      currentHousehold: null,
    }));
  },
}));

export { useHouseholdStore };
export default useHouseholdStore;
