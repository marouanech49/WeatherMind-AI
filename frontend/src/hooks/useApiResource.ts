import { useCallback, useEffect, useState } from 'react'
import { isCancel } from 'axios'
import { toApiError } from '../api/ApiError'
import type { ApiError } from '../api/ApiError'

interface ResourceState<T> {
  data: T | null
  error: ApiError | null
  loading: boolean
  updatedAt: Date | null
}

/**
 * Loads a resource on mount and exposes reload().
 * `fetcher` must be a stable reference (module-level function or useCallback).
 */
export function useApiResource<T>(fetcher: (signal: AbortSignal) => Promise<T>) {
  const [state, setState] = useState<ResourceState<T>>({
    data: null,
    error: null,
    loading: true,
    updatedAt: null,
  })
  const [reloadToken, setReloadToken] = useState(0)

  useEffect(() => {
    const controller = new AbortController()
    setState((previous) => ({ ...previous, error: null, loading: true }))

    fetcher(controller.signal)
      .then((data) => {
        setState({ data, error: null, loading: false, updatedAt: new Date() })
      })
      .catch((error: unknown) => {
        if (controller.signal.aborted || isCancel(error)) return
        setState((previous) => ({ ...previous, loading: false, error: toApiError(error) }))
      })

    return () => controller.abort()
  }, [fetcher, reloadToken])

  const reload = useCallback(() => setReloadToken((token) => token + 1), [])

  return { ...state, reload }
}
