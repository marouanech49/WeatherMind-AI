import type { ApiError } from '../../api/ApiError'
import type { PredictionResponse } from '../../types/prediction'
import { modelAvailability } from '../../utils/forecast'
import type { Availability } from '../../utils/forecast'
import StatusBadge from '../common/StatusBadge'
import type { StatusTone } from '../common/StatusBadge'

const TONE: Record<Availability, StatusTone> = { available: 'success', partial: 'warning', unavailable: 'danger' }
const LABEL: Record<Availability, string> = { available: 'Available', partial: 'Incomplete', unavailable: 'Unavailable' }

interface ModelStatusPanelProps {
  response: PredictionResponse | null
  health: { ok: boolean; loading: boolean; error: ApiError | null }
}

export default function ModelStatusPanel({ response, health }: ModelStatusPanelProps) {
  const serviceTone: StatusTone = health.loading ? 'neutral' : health.ok ? 'success' : 'danger'
  const serviceLabel = health.loading ? 'Checking…' : health.ok ? 'Reachable' : 'Unreachable'

  return (
    <section aria-labelledby="model-status-title" className="rounded-2xl border border-line bg-white p-5 shadow-sm">
      <h2 id="model-status-title" className="text-sm font-semibold">Model availability</h2>
      <ul className="mt-4 space-y-3">
        <li className="flex items-center justify-between gap-3 text-sm">
          <span>Prediction service</span>
          <StatusBadge tone={serviceTone} label={serviceLabel} />
        </li>
        {response ? (
          modelAvailability(response).map((item) => (
            <li key={item.model} className="flex items-center justify-between gap-3 text-sm">
              <span>
                {item.model}
                <span className="ml-2 text-xs text-ink-soft">{item.count} of {item.expected} forecasts</span>
              </span>
              <StatusBadge tone={TONE[item.status]} label={LABEL[item.status]} />
            </li>
          ))
        ) : (
          <li className="text-xs text-ink-soft">Model status appears once predictions have loaded.</li>
        )}
      </ul>
    </section>
  )
}
