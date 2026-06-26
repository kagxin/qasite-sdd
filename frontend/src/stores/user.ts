import { defineStore } from 'pinia';
import { userApi, type UserPublicProfile } from '@/api/user';
import type { Question, Answer, Pagination } from '@/types';

export interface UserState {
  currentUser: UserPublicProfile | null;
  loading: boolean;
  questions: Question[];
  answers: Answer[];
  pagination: Pagination;
}

export const useUserStore = defineStore('user', {
  state: (): UserState => ({
    currentUser: null,
    loading: false,
    questions: [],
    answers: [],
    pagination: {
      page: 1,
      page_size: 20,
      total: 0,
    },
  }),

  actions: {
    async fetchUser(id: string) {
      this.loading = true;
      try {
        const user = await userApi.getUser(id);
        this.currentUser = user;
      } finally {
        this.loading = false;
      }
    },

    async fetchUserQuestions(id: string) {
      this.loading = true;
      try {
        const response = await userApi.getUserQuestions(id, {
          page: this.pagination.page,
          page_size: this.pagination.page_size,
        });
        this.questions = response.data;
        this.pagination = response.pagination;
      } finally {
        this.loading = false;
      }
    },

    async fetchUserAnswers(id: string) {
      this.loading = true;
      try {
        const response = await userApi.getUserAnswers(id, {
          page: this.pagination.page,
          page_size: this.pagination.page_size,
        });
        this.answers = response.data;
      } finally {
        this.loading = false;
      }
    },
  },
});
