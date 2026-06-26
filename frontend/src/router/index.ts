import { createRouter, createWebHistory, type RouteRecordRaw } from 'vue-router';
import { useAuthStore } from '@/stores/auth';

const routes: RouteRecordRaw[] = [
  {
    path: '/',
    name: 'Home',
    component: () => import('@/pages/Home.vue'),
  },
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/pages/Login.vue'),
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('@/pages/Register.vue'),
  },
  {
    path: '/ask',
    name: 'AskQuestion',
    component: () => import('@/pages/AskQuestion.vue'),
    meta: { requiresAuth: true },
  },
  {
    path: '/questions/:id',
    name: 'QuestionDetail',
    component: () => import('@/pages/QuestionDetail.vue'),
    props: true,
  },
  {
    path: '/tags',
    name: 'TagList',
    component: () => import('@/pages/TagList.vue'),
  },
  {
    path: '/users/:id',
    name: 'UserProfile',
    component: () => import('@/pages/UserProfile.vue'),
    props: true,
  },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

// Navigation guard for authenticated routes
let hasCheckedAuth = false;

router.beforeEach(async (to, from, next) => {
  const authStore = useAuthStore();

  // Only check auth once per session, or if we have a user (to refresh)
  if (!hasCheckedAuth && !authStore.isAuthenticated) {
    hasCheckedAuth = true;
    try {
      await authStore.fetchUser();
    } catch {
      // User is not logged in, that's fine
    }
  }

  // Redirect to login if route requires auth and user is not authenticated
  if (to.meta.requiresAuth && !authStore.isAuthenticated) {
    next('/login');
  } else {
    next();
  }
});

export default router;
