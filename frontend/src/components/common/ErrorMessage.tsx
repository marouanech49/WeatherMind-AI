import { AlertTriangle, RefreshCw } from 'lucide-react'
import type { ApiError } from '../../api/ApiError'

interface ErrorMessageProps {
  title?: string
  error: ApiError
  onRetry?: () => void
  className?: string
}

const TITLES: Record<ApiError['kind'], string> = {
  network: 'Backend unreachable',
  timeout: 'Request timed out',
  http: 'The server returned an error',
  'invalid-response': 'Unexpected response format',
  unknown: 'Something went wrong',
}

export default function ErrorMessage({ title, error, onRetry, className = '' }: ErrorMessageProps) {
  return (
    <div role="alert" className={`rounded-2xl border border-red-200 bg-red-50 p-6 shadow-sm ${className}`}>
      <div className="flex items-start gap-3">
        <AlertTriangle size={20} className="mt-0.5 shrink-0 text-red-600" aria-hidden="true" />
        <div className="min-w-0 flex-1">
          <h3 className="text-sm font-semibold text-red-900">{title ?? TITLES[error.kind]}</h3>
          <p className="mt-1 text-sm text-red-800">{error.message}</p>
          {error.details && <p className="mt-2 break-words text-xs text-red-700/80">{error.details}</p>}
          {onRetry && (
            <button
              type="button"
              onClick={onRetry}
              className="mt-4 inline-flex items-center gap-2 rounded-lg bg-red-600 px-3 py-1.5 text-sm font-semibold text-white hover:bg-red-700"
            >
              <RefreshCw size={14} aria-hidden="true" />
              Retry
            </button>
          )}
        </div>
      </div>
    </div>
  )
}
