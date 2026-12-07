import type { ReactNode } from 'react'
import type { ApiError } from '../../api/ApiError'
import ErrorMessage from './ErrorMessage'
import LoadingSpinner from './LoadingSpinner'

interface AsyncBoundaryProps<T> {
  data: T | null
  error: ApiError | null
  onRetry: () => void
  loadingLabel: string
  errorTitle?: string
  children: (data: T) => ReactNode
}

/** Renders the error, the data, or a loading state; a failed reload always shows the error. */
export default function AsyncBoundary<T>({ data, error, onRetry, loadingLabel, errorTitle, children }: AsyncBoundaryProps<T>) {
  if (error) return <ErrorMessage error={error} title={errorTitle} onRetry={onRetry} />
  if (data !== null) return <>{children(data)}</>
  return <LoadingSpinner label={loadingLabel} />
}
