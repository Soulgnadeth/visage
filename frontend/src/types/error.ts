export interface ErrorBody {
  error?: {
    code?: string
    message?: string
    details?: unknown
  }
}
