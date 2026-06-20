import axios from 'axios';

const API_URL = process.env.EXPO_PUBLIC_BACKEND_URL || 'http://localhost:8001';

export const api = axios.create({
  baseURL: `${API_URL}/api`,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add auth token to requests
api.interceptors.request.use((config) => {
  const token = global.authToken;
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Auth API
export const authAPI = {
  register: (data: { email: string; password: string; username: string }) =>
    api.post('/auth/register', data),
  login: (data: { email: string; password: string }) =>
    api.post('/auth/login', data),
};

// Game API
export const gameAPI = {
  getState: () => api.get('/game/state'),
  plantHerb: (plot_id: number, herb_type: string) =>
    api.post('/garden/plant', { plot_id, herb_type }),
  harvestHerb: (plot_id: number) =>
    api.post('/garden/harvest', { plot_id }),
  brewPotion: (ingredients: string[]) =>
    api.post('/brew/potion', { ingredients }),
  fulfillRequest: (villager_id: string, potion_type: string) =>
    api.post('/villagers/fulfill', { villager_id, potion_type }),
  getHerbs: () => api.get('/herbs'),
  getRecipes: () => api.get('/recipes'),
  getBulkAssets: (asset_type: 'herb' | 'potion' | 'villager') =>
    api.get(`/assets/bulk/${asset_type}`),
};
