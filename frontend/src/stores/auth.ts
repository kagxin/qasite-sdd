import { defineStore } from 'pinia';
import { authApi } from '@/api/auth';
import type { User } from '@/types';

export interface AuthState {
  user: User | null;
  isAuthenticated: boolean;
}

export const useAuthStore = defineStore('auth', {
  state: (): AuthState => ({
    user: null,
    isAuthenticated: false,
  }),

  actions: {
    async login(email: string, password: string) {
      const user = await authApi.login({ email, password });
      this.user = user;
      this.isAuthenticated = true;
    },

    async register(email: string, username: string, password: string) {
      const user = await authApi.register({ email, username, password });
      this.user = user;
      this.isAuthenticated = true;
    },

    async logout() {
      await authApi.logout();
      this.user = null;
      this.isAuthenticated = false;
    },

    async fetchUser() {
      try {
        const user = await authApi.fetchCurrentUser();
        this.user = user;
        this.isAuthenticated = true;
      } catch {
        this.user = null;
        this.isAuthenticated = false;
      }
    },

    async refreshToken() {
      // Token refresh is handled by httpOnly cookies on the backend
      // Just verify the current session is still valid
      await this.fetchUser();
    },
  },
});
