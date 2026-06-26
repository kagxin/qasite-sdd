import client from './client';
import type { Answer } from '@/types';

export interface AnswerCreateRequest {
  body: string;
}

export interface AnswerListResponse {
  data: Answer[];
  total: number;
}

export const answerApi = {
  getAnswers(questionId: string): Promise<AnswerListResponse> {
    return client.get(`/questions/${questionId}/answers`).then(res => res.data);
  },

  createAnswer(questionId: string, data: AnswerCreateRequest): Promise<Answer> {
    return client.post(`/questions/${questionId}/answers`, data).then(res => res.data);
  },
};
