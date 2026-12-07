import { format } from 'date-fns'
import type { CurrentWeather } from '../../types/weather'
import type { PredictionResponse } from '../../types/prediction'
import { forecastWindow } from '../../utils/forecast'
import { formatWallClock } from '../../utils/format'

interface DataFreshnessProps {
  weather: CurrentWeather | null
  predictions: PredictionResponse | null
  refreshedAt: Date | null
}

function Row({ label, value }: { label: string; value: string }) {
  return (
    <div className="flex flex-col gap-0.5 py-2.5 sm:flex-row sm:justify-between sm:gap-4">
      <dt className="text-sm text-ink-soft">{label}</dt>
      <dd className="text-sm font-medium sm:text-right">{value}</dd>
    </div>
  )
}

export default function DataFreshness({ weather, predictions, refreshedAt }: DataFreshnessProps) {
  const window = predictions ? forecastWindow(predictions) : null
  return (
    <section aria-labelledby="freshness-title" className="rounded-2xl border border-line bg-white p-5 shadow-sm">
      <h2 id="freshness-title" className="text-sm font-semibold">Data timestamps</h2>
      <dl className="mt-2 divide-y divide-line">
        <Row label="Current observation" value={weather ? formatWallClock(weather.observationTime) : '—'} />
        <Row label="Last observation used by the models (UTC)" value={predictions ? formatWallClock(predictions.last_observation_time) : '—'} />
        <Row label="Forecasts generated (UTC)" value={predictions ? formatWallClock(predictions.generated_at) : '—'} />
        <Row
          label="Forecast window (UTC)"
          value={window ? `${formatWallClock(window.start)} to ${formatWallClock(window.end, 'HH:mm')}` : '—'}
        />
        <Row label="Dashboard refreshed (your time)" value={refreshedAt ? format(refreshedAt, 'd MMM yyyy, HH:mm:ss') : '—'} />
      </dl>
    </section>
  )
}
