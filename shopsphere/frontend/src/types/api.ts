// Every backend response follows this envelope — see app/utils/response.py
export interface ApiResponse<T> {
  success: boolean
  message: string
  data: T
  errors: Record<string, unknown> | null
}

export interface Pagination {
  page: number
  per_page: number
  total_items: number
  total_pages: number
  has_next: boolean
  has_prev: boolean
}

export interface PaginatedData<T> {
  items: T[]
  pagination: Pagination
}

export class ApiError extends Error {
  status: number
  errors: Record<string, unknown> | null

  constructor(message: string, status: number, errors: Record<string, unknown> | null = null) {
    super(message)
    this.status = status
    this.errors = errors
  }
}
