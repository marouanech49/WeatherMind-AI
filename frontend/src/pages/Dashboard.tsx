import { CloudRain, Droplets, Gauge, RefreshCw, Wind } from 'lucide-react'
import AsyncBoundary from '../components/common/AsyncBoundary'
import EmptyState from '../components/common/EmptyState'
import ForecastChart from '../components/charts/ForecastChart'
import DataFreshness from '../components/dashboard/DataFreshness'
import ForecastStaleNotice from '../components/dashboard/ForecastStaleNotice'
import MetricCard from '../components/dashboard/MetricCard'
import ModelComparisonCard from '../components/dashboard/ModelComparisonCard'
import ModelStatusPanel from '../components/dashboard/ModelStatusPanel'
import WeatherCard from '../components/dashboard/WeatherCard'
import { checkPythonHealth, getPythonPredictions } from '../api/predictionApi'
import { getCurrentWeather } from '../api/weatherApi'
import { useApiResource } from '../hooks/useApiResource'
import { buildChartData } from '../utils/forecast'
import { formatNumber } from '../utils/format'
import { PRESSURE_UNIT, VARIABLES } from '../utils/variables'

export default function Dashboard() {
  const weather = useApiResource(getCurrentWeather)
  const predictions = useApiResource(getPythonPredictions)
  const health = useApiResource(checkPythonHealth)

  const refreshAll = () => {
    weather.reload()
    predictions.reload()
    health.reload()
  }
  const busy = weather.loading || predictions.loading
  const updatedAt = [weather.updatedAt, predictions.updatedAt]
    .filter((date): date is Date => date !== null)
    .sort((a, b) => b.getTime() - a.getTime())[0] ?? null

  return (
    <div className="mx-auto max-w-7xl space-y-6">
      <div className="flex items-center justify-between gap-3">
        <p className="text-sm text-ink-soft">Observed conditions and 24-hour machine learning forecasts for Fes.</p>
        <button
          type="button"
          onClick={refreshAll}
          disabled={busy}
          className="inline-flex shrink-0 items-center gap-2 rounded-xl border border-line bg-white px-3 py-2 text-sm font-semibold text-ink shadow-sm hover:bg-sky-wash disabled:opacity-60"
        >
          <RefreshCw size={15} className={busy ? 'animate-spin' : ''} aria-hidden="true" />
          Refresh
        </button>
      </div>

      <AsyncBoundary data={weather.data} error={weather.error} onRetry={weather.reload} loadingLabel="Loading current weather…" errorTitle="Current weather unavailable">
        {(data) => (
          <div className="grid gap-4 lg:grid-cols-3 xl:grid-cols-5">
            <div className="lg:col-span-3 xl:col-span-2">
              <WeatherCard weather={data} />
            </div>
            <div className="grid gap-4 sm:grid-cols-2 lg:col-span-3 xl:col-span-3">
              <MetricCard label="Humidity" value={formatNumber(data.humidity, 0)} unit="%" icon={Droplets} />
              <MetricCard label="Precipitation" value={formatNumber(data.precipitation, 2)} unit="mm" icon={CloudRain} />
              <MetricCard label="Wind speed" value={formatNumber(data.windSpeed, 1)} unit="km/h" icon={Wind} />
              <MetricCard label="Surface pressure" value={formatNumber(data.surfacePressure, 1)} unit={PRESSURE_UNIT} icon={Gauge} />
            </div>
          </div>
        )}
      </AsyncBoundary>

      <AsyncBoundary data={predictions.data} error={predictions.error} onRetry={predictions.reload} loadingLabel="Loading model forecasts…" errorTitle="Forecasts unavailable">
        {(data) => {
          const hasForecasts = data.predictions.some((group) => group.forecasts.length > 0)
          const models = data.predictions.map((group) => group.model)
          return (
            <>
              <ForecastStaleNotice response={data} />
              {hasForecasts ? (
                <>
                  <ModelComparisonCard response={data} models={models} />
                  <div className="grid gap-4 xl:grid-cols-2">
                    {VARIABLES.map((variable) => {
                      const chart = buildChartData(data, variable.key)
                      return <ForecastChart key={variable.key} variable={variable} rows={chart.rows} models={chart.models} />
                    })}
                  </div>
                </>
              ) : (
                <EmptyState title="No forecasts returned" description="The prediction API answered, but its list of forecasts is empty." />
              )}
            </>
          )
        }}
      </AsyncBoundary>

      <div className="grid gap-4 lg:grid-cols-2">
        <ModelStatusPanel
          response={predictions.data}
          health={{ ok: health.data === true, loading: health.loading, error: health.error }}
        />
        <DataFreshness weather={weather.data} predictions={predictions.data} refreshedAt={updatedAt} />
      </div>
    </div>
  )
}
