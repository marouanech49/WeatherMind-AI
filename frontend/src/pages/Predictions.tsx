import { useState } from 'react'
import AsyncBoundary from '../components/common/AsyncBoundary'
import DataTable from '../components/common/DataTable'
import type { Column } from '../components/common/DataTable'
import EmptyState from '../components/common/EmptyState'
import SegmentedControl from '../components/common/SegmentedControl'
import ForecastChart from '../components/charts/ForecastChart'
import ForecastStaleNotice from '../components/dashboard/ForecastStaleNotice'
import { getPythonPredictions } from '../api/predictionApi'
import { useApiResource } from '../hooks/useApiResource'
import type { Forecast, PredictionResponse } from '../types/prediction'
import { buildChartData } from '../utils/forecast'
import { formatNumber, formatWallClock } from '../utils/format'
import { modelColor } from '../utils/models'
import { VARIABLES } from '../utils/variables'
import type { VariableKey, VariableMeta } from '../utils/variables'

function Stat({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-2xl border border-line bg-white p-4 shadow-sm">
      <dt className="text-xs text-ink-soft">{label}</dt>
      <dd className="mt-1 text-sm font-semibold">{value}</dd>
    </div>
  )
}

function buildColumns(variable: VariableMeta): Column<Forecast>[] {
  return [
    {
      key: 'time',
      header: 'Forecast time (UTC)',
      render: (row) => formatWallClock(row.forecast_time),
      sortValue: (row) => row.forecast_time,
    },
    { key: 'horizon', header: 'Horizon', render: (row) => `+${row.horizon} h`, sortValue: (row) => row.horizon },
    {
      key: 'model',
      header: 'Model',
      render: (row) => (
        <span className="inline-flex items-center gap-2">
          <span className="h-2 w-2 rounded-full" style={{ backgroundColor: modelColor(row.model) }} aria-hidden="true" />
          {row.model}
        </span>
      ),
      sortValue: (row) => row.model,
    },
    {
      key: 'value',
      header: `Predicted ${variable.label.toLowerCase()}`,
      align: 'right',
      render: (row) => `${formatNumber(row.predicted_value, variable.decimals + 1)} ${variable.unit}`,
      sortValue: (row) => row.predicted_value,
    },
  ]
}

function PredictionsContent({ data }: { data: PredictionResponse }) {
  const [model, setModel] = useState('all')
  const [variableKey, setVariableKey] = useState<VariableKey>('temperature_2m')

  const modelNames = data.predictions.map((group) => group.model)
  const activeModel = modelNames.includes(model) ? model : 'all'
  const variable = VARIABLES.find((item) => item.key === variableKey) ?? VARIABLES[0]
  const chart = buildChartData(data, variable.key)
  const chartModels = activeModel === 'all' ? chart.models : chart.models.filter((name) => name === activeModel)

  const rows = data.predictions
    .filter((group) => activeModel === 'all' || group.model === activeModel)
    .flatMap((group) => group.forecasts)
    .filter((forecast) => forecast.variable === variable.key)

  return (
    <div className="mx-auto max-w-7xl space-y-6">
      <ForecastStaleNotice response={data} />

      <dl className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
        <Stat label="Forecast horizon" value={`${data.forecast_horizon} hours`} />
        <Stat label="Last observation used by the models (UTC)" value={formatWallClock(data.last_observation_time)} />
        <Stat label="Forecasts generated (UTC)" value={formatWallClock(data.generated_at, 'd MMM yyyy, HH:mm:ss')} />
        <Stat label="Location" value={`${data.city}, ${data.country}`} />
      </dl>

      <div className="flex flex-wrap items-center gap-x-6 gap-y-3">
        <SegmentedControl
          label="Filter by model"
          value={activeModel}
          onChange={setModel}
          options={[{ value: 'all', label: 'All models' }, ...modelNames.map((name) => ({ value: name, label: name }))]}
        />
        <SegmentedControl
          label="Filter by weather variable"
          value={variableKey}
          onChange={setVariableKey}
          options={VARIABLES.map((item) => ({ value: item.key, label: item.label }))}
        />
      </div>

      <ForecastChart variable={variable} rows={chart.rows} models={chartModels} />

      <DataTable
        caption={`${variable.label} forecasts`}
        columns={buildColumns(variable)}
        rows={rows}
        getRowKey={(row) => `${row.model}-${row.variable}-${row.horizon}`}
        pageSize={12}
        initialSort={{ key: 'time', direction: 'asc' }}
        resetKey={`${activeModel}|${variable.key}`}
        emptyTitle="No forecasts for this selection"
        emptyDescription="Try another model or variable."
      />
    </div>
  )
}

export default function Predictions() {
  const resource = useApiResource(getPythonPredictions)

  return (
    <AsyncBoundary data={resource.data} error={resource.error} onRetry={resource.reload} loadingLabel="Loading model forecasts…" errorTitle="Forecasts unavailable">
      {(data) =>
        data.predictions.some((group) => group.forecasts.length > 0) ? (
          <PredictionsContent data={data} />
        ) : (
          <EmptyState title="No forecasts returned" description="The prediction API answered, but its list of forecasts is empty." />
        )
      }
    </AsyncBoundary>
  )
}
