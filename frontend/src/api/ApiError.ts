import { isAxiosError } from 'axios'
import { API_BASE_URL } from '../utils/config'

export type ApiErrorKind = 'network' | 'timeout' | 'http' | 'invalid-response' | 'unknown'

export class ApiError extends Error {
  readonly kind: ApiErrorKind
  readonly status?: number
  readonly details?: string

  constructor(kind: ApiErrorKind, message: string, options: { status?: number; details?: string } = {}) {
    super(message)
    this.name = 'ApiError'
    this.kind = kind
    this.status = options.status
    this.details = options.details
  }
}

const NETWORK_MESSAGE = API_BASE_URL
  ? `Cannot reach the backend at ${API_BASE_URL}. Check that Spring Boot is running and that CORS allows this page's origin.`
  : 'Cannot reach the backend. Check that the Spring Boot API is running on http://localhost:8080 (the dev server proxies /api to it).'

function serverMessage(data: unknown): string | undefined {
  if (typeof data === 'object' && data !== null) {
    const record = data as Record<string, unknown>
    for (const key of ['message', 'error', 'detail']) {
      const value = record[key]
      if (typeof value === 'string' && value.length > 0) return value
    }
  }
  return undefined
}

/** Converts any thrown value into an ApiError with a user-friendly message. */
export function toApiError(error: unknown): ApiError {
  if (error instanceof ApiError) return error

  if (isAxiosError(error)) {
    if (error.code === 'ECONNABORTED' || error.code === 'ETIMEDOUT') {
      return new ApiError('timeout', 'The server took too long to answer.', { details: error.message })
    }
    if (error.response) {
      const { status, data } = error.response
      const reason = serverMessage(data)
      // Through the dev proxy, a backend that is down shows up as a bodiless 5xx from the proxy itself.
      if (!API_BASE_URL && !reason && [500, 502, 503, 504].includes(status)) {
        return new ApiError('network', NETWORK_MESSAGE, { details: `HTTP ${status} from the dev proxy` })
      }
      return new ApiError(
        'http',
        `The server answered with HTTP ${status}${reason ? `: ${reason}` : '.'}`,
        { status, details: error.message },
      )
    }
    return new ApiError('network', NETWORK_MESSAGE, { details: error.message })
  }

  const message = error instanceof Error ? error.message : 'Unexpected error.'
  return new ApiError('unknown', message)
}
