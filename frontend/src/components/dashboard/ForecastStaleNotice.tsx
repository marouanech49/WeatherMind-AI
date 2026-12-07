import { AlertTriangle } from 'lucide-react'
import type { PredictionResponse } from '../../types/prediction'
import { forecastWindow } from '../../utils/forecast'
import { formatWallClock, toInstant } from '../../utils/format'

/** Warns when the whole forecast window is already in the past: ML forecasts are not live observations. */
export default function ForecastStaleNotice({ response }: { response: PredictionResponse }) {
  const window = forecastWindow(response)
  const end = window ? toInstant(window.end) : null
  if (!window || !end || end.getTime() >= Date.now()) return null

  return (
    <div role="status" className="flex items-start gap-3 rounded-2xl border border-amber-200 bg-amber-50 p-4 text-sm text-amber-900">
      <AlertTriangle size={18} className="mt-0.5 shrink-0" aria-hidden="true" />
      <p>
        These forecasts end on {formatWallClock(window.end)} UTC, which has already passed. The models read their latest
        stored observation ({formatWallClock(response.last_observation_time)} UTC), not live data, so they are not a
        forecast from now.
      </p>
    </div>
  )
}
