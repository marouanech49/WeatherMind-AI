import type { LucideIcon } from 'lucide-react'

interface MetricCardProps {
  label: string
  value: string
  unit?: string
  icon: LucideIcon
  hint?: string
}

export default function MetricCard({ label, value, unit, icon: Icon, hint }: MetricCardProps) {
  const unavailable = value === '—'
  return (
    <div className="rounded-2xl border border-line bg-white p-5 shadow-sm">
      <div className="flex items-center gap-3">
        <span className="grid h-9 w-9 place-items-center rounded-xl bg-brand/10 text-brand">
          <Icon size={18} aria-hidden="true" />
        </span>
        <p className="text-sm font-medium text-ink-soft">{label}</p>
      </div>
      <p className="mt-4 font-display text-3xl font-semibold tracking-tight">
        {value}
        {unit && !unavailable && <span className="ml-1 text-base font-medium text-ink-soft">{unit}</span>}
      </p>
      {(hint || unavailable) && (
        <p className="mt-1 text-xs text-ink-soft">{unavailable ? 'Not reported by the API' : hint}</p>
      )}
    </div>
  )
}
