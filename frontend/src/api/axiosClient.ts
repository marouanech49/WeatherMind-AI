import axios, { isCancel } from 'axios'
import { API_BASE_URL } from '../utils/config'
import { toApiError } from './ApiError'

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 15_000,
  headers: { Accept: 'application/json' },
})

apiClient.interceptors.response.use(
  (response) => response,
  (error: unknown) => {
    // Cancelled requests are not failures: let callers ignore them.
    if (isCancel(error)) return Promise.reject(error)
    return Promise.reject(toApiError(error))
  },
)
