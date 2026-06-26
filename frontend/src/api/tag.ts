import client from './client';
import type { Tag } from '@/types';

export interface TagListParams {
  page?: number;
  page_size?: number;
  search?: string;
}

export interface TagListResponse {
  data: Tag[];
  total: number;
}

export const tagApi = {
  getTags(params?: TagListParams): Promise<TagListResponse> {
    return client.get('/tags', { params }).then(res => res.data);
  },
};
