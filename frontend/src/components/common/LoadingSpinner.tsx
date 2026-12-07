import { Loader2 } from 'lucide-react'

interface LoadingSpinnerProps {
  label?: string
  className?: string
}

export default function LoadingSpinner({ label = 'Loading…', className = '' }: LoadingSpinnerProps) {
  return (
    <div
      role="status"
      aria-live="polite"
      className={`flex items-center justify-center gap-3 rounded-2xl border border-line bg-white p-10 text-sm text-ink-soft shadow-sm ${className}`}
    >
      <Loader2 size={20} className="animate-spin text-brand" aria-hidden="true" />
      {label}
    </div>
  )
}
