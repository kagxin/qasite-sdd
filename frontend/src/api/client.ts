import axios from 'axios';
import router from '@/router';

const client = axios.create({
  baseURL: '/api/v1',
  withCredentials: true,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor - none needed as cookies are auto-sent
client.interceptors.request.use(
  (config) => config,
  (error) => Promise.reject(error)
);

// Response interceptor - handle 401 unauthorized
client.interceptors.response.use(
  (response) => response,
  (error) => {
    // Don't redirect for auth/me endpoint (expected 401 when not logged in)
    if (error.response?.status === 401 && !error.config?.url?.includes('/auth/me')) {
      // Redirect to login page on unauthorized
      router.push('/login');
    }
    return Promise.reject(error);
  }
);

export default client;
