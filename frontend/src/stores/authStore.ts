import { create } from 'zustand';
import { authAPI } from '../api/client';
import AsyncStorage from '@react-native-async-storage/async-storage';

interface AuthState {
  token: string | null;
  userId: string | null;
  username: string | null;
  isLoading: boolean;
  error: string | null;
  login: (email: string, password: string) => Promise<void>;
  register: (email: string, password: string, username: string) => Promise<void>;
  logout: () => Promise<void>;
  loadToken: () => Promise<void>;
}

export const useAuthStore = create<AuthState>((set) => ({
  token: null,
  userId: null,
  username: null,
  isLoading: false,
  error: null,

  login: async (email, password) => {
    set({ isLoading: true, error: null });
    try {
      const response = await authAPI.login({ email, password });
      const { access_token, user_id, username } = response.data;
      
      await AsyncStorage.setItem('auth_token', access_token);
      await AsyncStorage.setItem('user_id', user_id);
      await AsyncStorage.setItem('username', username);
      
      global.authToken = access_token;
      
      set({
        token: access_token,
        userId: user_id,
        username: username,
        isLoading: false,
      });
    } catch (error: any) {
      set({
        error: error.response?.data?.detail || 'Login failed',
        isLoading: false,
      });
      throw error;
    }
  },

  register: async (email, password, username) => {
    set({ isLoading: true, error: null });
    try {
      const response = await authAPI.register({ email, password, username });
      const { access_token, user_id } = response.data;
      
      await AsyncStorage.setItem('auth_token', access_token);
      await AsyncStorage.setItem('user_id', user_id);
      await AsyncStorage.setItem('username', username);
      
      global.authToken = access_token;
      
      set({
        token: access_token,
        userId: user_id,
        username: username,
        isLoading: false,
      });
    } catch (error: any) {
      set({
        error: error.response?.data?.detail || 'Registration failed',
        isLoading: false,
      });
      throw error;
    }
  },

  logout: async () => {
    await AsyncStorage.removeItem('auth_token');
    await AsyncStorage.removeItem('user_id');
    await AsyncStorage.removeItem('username');
    global.authToken = null;
    set({ token: null, userId: null, username: null });
  },

  loadToken: async () => {
    const token = await AsyncStorage.getItem('auth_token');
    const userId = await AsyncStorage.getItem('user_id');
    const username = await AsyncStorage.getItem('username');
    
    if (token && userId && username) {
      global.authToken = token;
      set({ token, userId, username });
    }
  },
}));
