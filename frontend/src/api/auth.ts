import client from './client';
import type { User } from '@/types';

export interface LoginRequest {
  email: string;
  password: string;
}

export interface RegisterRequest {
  email: string;
  username: string;
  password: string;
}

export const authApi = {
  login(data: LoginRequest): Promise<User> {
    return client.post('/auth/login', data).then(res => res.data);
  },

  register(data: RegisterRequest): Promise<User> {
    return client.post('/auth/register', data).then(res => res.data);
  },

  logout(): Promise<void> {
    return client.post('/auth/logout').then(res => res.data);
  },

  fetchCurrentUser(): Promise<User> {
    return client.get('/auth/me').then(res => res.data);
  },
};
