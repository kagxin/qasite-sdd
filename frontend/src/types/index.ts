export interface User {
  id: string
  email: string
  username: string
  reputation: number
  created_at: string
}

export interface Question {
  id: string
  title: string
  body: string
  body_html: string
  tags: { id: string; name: string }[]
  vote_count: number
  answer_count: number
  accepted_answer_id: string | null
  author: {
    id: string
    username: string
    reputation: number
  }
  created_at: string
  updated_at: string
}

export interface Answer {
  id: string
  body: string
  body_html: string
  question_id: string
  vote_count: number
  is_accepted: boolean
  author: {
    id: string
    username: string
    reputation: number
  }
  created_at: string
  updated_at: string
}

export interface Tag {
  id: string
  name: string
  description: string | null
  question_count: number
}

export interface Pagination {
  page: number
  page_size: number
  total: number
}

export interface ApiResponse<T> {
  data: T
}

export interface ApiListResponse<T> {
  data: T[]
  pagination: Pagination
}
