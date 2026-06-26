import client from './client';
import type { Question } from '@/types';

export interface QuestionCreateRequest {
  title: string;
  body: string;
  tags: string[];
}

export interface QuestionListParams {
  page?: number;
  page_size?: number;
  sort?: 'newest' | 'votes' | 'unanswered';
  tag?: string;
  search?: string;
}

export interface QuestionListResponse {
  data: Question[];
  pagination: {
    page: number;
    page_size: number;
    total: number;
  };
}

export const questionApi = {
  getQuestions(params?: QuestionListParams): Promise<QuestionListResponse> {
    return client.get('/questions', { params }).then(res => res.data);
  },

  getQuestion(id: string): Promise<Question> {
    return client.get(`/questions/${id}`).then(res => res.data);
  },

  createQuestion(data: QuestionCreateRequest): Promise<Question> {
    return client.post('/questions', data).then(res => res.data);
  },

  updateAcceptedAnswer(questionId: string, answerId: string): Promise<Question> {
    return client.put(`/questions/${questionId}/accepted-answer`, { answer_id: answerId }).then(res => res.data);
  },
};
