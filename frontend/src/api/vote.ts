import client from './client';

export interface VoteRequest {
  target_type: 'question' | 'answer';
  target_id: string;
  direction: 1 | -1;
}

export interface VoteResponse {
  message: string;
  vote_count: number;
}

export const voteApi = {
  vote(targetType: 'question' | 'answer', targetId: string, direction: 1 | -1): Promise<VoteResponse> {
    return client.post('/votes', {
      target_type: targetType,
      target_id: targetId,
      direction,
    }).then(res => res.data);
  },

  unvote(targetType: 'question' | 'answer', targetId: string): Promise<void> {
    return client.delete(`/votes/${targetType}/${targetId}`).then(res => res.data);
  },
};
