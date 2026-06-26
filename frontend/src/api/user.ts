import client from './client';
import type { User, Question, Answer } from '@/types';

export interface UserListParams {
  page?: number;
  page_size?: number;
}

export interface UserPublicProfile extends User {
  question_count: number;
  answer_count: number;
}

export interface QuestionListResponse {
  data: Question[];
  pagination: {
    page: number;
    page_size: number;
    total: number;
  };
}

export interface AnswerListResponse {
  data: Answer[];
  total: number;
}

export const userApi = {
  getUser(id: string): Promise<UserPublicProfile> {
    return client.get(`/users/${id}`).then(res => res.data);
  },

  getUserQuestions(id: string, params?: UserListParams): Promise<QuestionListResponse> {
    return client.get(`/users/${id}/questions`, { params }).then(res => res.data);
  },

  getUserAnswers(id: string, params?: UserListParams): Promise<AnswerListResponse> {
    return client.get(`/users/${id}/answers`, { params }).then(res => res.data);
  },

  getCurrentUser(): Promise<User> {
    return client.get('/auth/me').then(res => res.data);
  },
};
