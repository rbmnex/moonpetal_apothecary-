import { create } from 'zustand';
import { gameAPI } from '../api/client';

interface User {
  user_id: string;
  username: string;
  coins: number;
  reputation: number;
  current_weather: string;
  current_moon: string;
  time_of_day: string;
}

interface GardenPlot {
  plot_id: number;
  herb_type: string | null;
  planted_at: string | null;
  ready_at: string | null;
  is_ready: boolean;
}

interface Garden {
  user_id: string;
  plots: GardenPlot[];
  max_plots: number;
}

interface InventoryItem {
  herb_type: string;
  quantity: number;
}

interface Potion {
  potion_type: string;
  name: string;
  quantity: number;
}

interface Recipe {
  potion_type: string;
  name: string;
  ingredients: string[];
  description: string;
  discovered: boolean;
}

interface VillagerRequest {
  villager_id: string;
  villager_name: string;
  ailment: string;
  requested_potion: string;
  reward_coins: number;
  reward_reputation: number;
  dialogue: string;
  completed: boolean;
}

interface HerbInfo {
  id: string;
  name: string;
  type: string;
  traits: string[];
  growth_time_minutes: number;
  prefers_weather: string | null;
  prefers_moon: string | null;
  description: string;
  rarity: string;
  image_base64: string | null;
}

interface GameState {
  user: User | null;
  garden: Garden | null;
  inventory: InventoryItem[];
  potions: Potion[];
  discoveredRecipes: Recipe[];
  activeRequests: VillagerRequest[];
  allHerbs: HerbInfo[];
  herbImages: Record<string, string>;
  potionImages: Record<string, string>;
  villagerImages: Record<string, string>;
  isLoading: boolean;
  error: string | null;
  
  fetchGameState: () => Promise<void>;
  fetchAllAssets: () => Promise<void>;
  plantHerb: (plotId: number, herbType: string) => Promise<void>;
  harvestHerb: (plotId: number) => Promise<void>;
  brewPotion: (ingredients: string[]) => Promise<any>;
  fulfillRequest: (villagerId: string, potionType: string) => Promise<any>;
}

export const useGameStore = create<GameState>((set, get) => ({
  user: null,
  garden: null,
  inventory: [],
  potions: [],
  discoveredRecipes: [],
  activeRequests: [],
  allHerbs: [],
  herbImages: {},
  potionImages: {},
  villagerImages: {},
  isLoading: false,
  error: null,

  fetchGameState: async () => {
    set({ isLoading: true, error: null });
    try {
      const response = await gameAPI.getState();
      const data = response.data;
      
      set({
        user: data.user,
        garden: data.garden,
        inventory: data.inventory,
        potions: data.potions,
        discoveredRecipes: data.discovered_recipes,
        activeRequests: data.active_requests,
        allHerbs: data.all_herbs,
        isLoading: false,
      });
    } catch (error: any) {
      set({
        error: error.response?.data?.detail || 'Failed to fetch game state',
        isLoading: false,
      });
    }
  },

  fetchAllAssets: async () => {
    try {
      const [herbsRes, potionsRes, villagersRes] = await Promise.all([
        gameAPI.getBulkAssets('herb'),
        gameAPI.getBulkAssets('potion'),
        gameAPI.getBulkAssets('villager'),
      ]);
      set({
        herbImages: herbsRes.data.images || {},
        potionImages: potionsRes.data.images || {},
        villagerImages: villagersRes.data.images || {},
      });
    } catch (error: any) {
      console.log('Failed to fetch assets:', error.message);
    }
  },

  plantHerb: async (plotId, herbType) => {
    try {
      await gameAPI.plantHerb(plotId, herbType);
      await get().fetchGameState();
    } catch (error: any) {
      throw new Error(error.response?.data?.detail || 'Failed to plant herb');
    }
  },

  harvestHerb: async (plotId) => {
    try {
      await gameAPI.harvestHerb(plotId);
      await get().fetchGameState();
    } catch (error: any) {
      throw new Error(error.response?.data?.detail || 'Failed to harvest herb');
    }
  },

  brewPotion: async (ingredients) => {
    try {
      const response = await gameAPI.brewPotion(ingredients);
      await get().fetchGameState();
      return response.data;
    } catch (error: any) {
      throw new Error(error.response?.data?.detail || 'Failed to brew potion');
    }
  },

  fulfillRequest: async (villagerId, potionType) => {
    try {
      const response = await gameAPI.fulfillRequest(villagerId, potionType);
      await get().fetchGameState();
      return response.data;
    } catch (error: any) {
      throw new Error(error.response?.data?.detail || 'Failed to fulfill request');
    }
  },
}));
