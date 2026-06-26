import { defineStore } from 'pinia';
import { questionApi, type QuestionListParams } from '@/api/question';
import type { Question, Pagination } from '@/types';

export interface QuestionState {
  questions: Question[];
  currentQuestion: Question | null;
  loading: boolean;
  pagination: Pagination;
}

export const useQuestionStore = defineStore('question', {
  state: (): QuestionState => ({
    questions: [],
    currentQuestion: null,
    loading: false,
    pagination: {
      page: 1,
      page_size: 20,
      total: 0,
    },
  }),

  actions: {
    async fetchQuestions(params?: QuestionListParams) {
      this.loading = true;
      try {
        const response = await questionApi.getQuestions({
          page: this.pagination.page,
          page_size: this.pagination.page_size,
          ...params,
        });
        this.questions = response.data;
        this.pagination = response.pagination;
      } finally {
        this.loading = false;
      }
    },

    async fetchQuestion(id: string) {
      this.loading = true;
      try {
        const question = await questionApi.getQuestion(id);
        this.currentQuestion = question;
      } finally {
        this.loading = false;
      }
    },

    async createQuestion(data: { title: string; body: string; tags: string[] }) {
      this.loading = true;
      try {
        const question = await questionApi.createQuestion(data);
        this.questions.unshift(question);
        return question;
      } finally {
        this.loading = false;
      }
    },
  },
});
