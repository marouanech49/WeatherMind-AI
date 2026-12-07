import { useMemo, useState } from 'react'
import { CheckCircle2, RefreshCw, Search } from 'lucide-react'
import AsyncBoundary from '../components/common/AsyncBoundary'
import DataTable from '../components/common/DataTable'
import type { Column } from '../components/common/DataTable'
import ErrorMessage from '../components/common/ErrorMessage'
import { toApiError } from '../api/ApiError'
import type { ApiError } from '../api/ApiError'
import { getStoredPredictions, syncPredictions } from '../api/predictionApi'
import { useApiResource } from '../hooks/useApiResource'
import type { StoredPrediction } from '../types/history'
import { formatNumber, formatWallClock } from '../utils/format'
import { EXPECTED_MODELS } from '../utils/models'
import { VARIABLES } from '../utils/variables'

const variableMeta = (key: string) => VARIABLES.find((item) => item.key === key)

const COLUMNS: Column<StoredPrediction>[] = [
  { key: 'forecastTime', header: 'Forecast date', render: (r) => formatWallClock(r.forecastTime), sortValue: (r) => r.forecastTime },
  { key: 'generatedAt', header: 'Generated at', render: (r) => formatWallClock(r.generatedAt, 'd MMM yyyy, HH:mm:ss'), sortValue: (r) => r.generatedAt },
  { key: 'city', header: 'City', render: (r) => r.city, sortValue: (r) => r.city },
  { key: 'model', header: 'Model', render: (r) => r.model, sortValue: (r) => r.model },
  { key: 'variable', header: 'Variable', render: (r) => variableMeta(r.variable)?.label ?? r.variable, sortValue: (r) => variableMeta(r.variable)?.label ?? r.variable },
  {
    key: 'value',
    header: 'Predicted value',
    align: 'right',
    render: (r) => {
      const meta = variableMeta(r.variable)
      return `${formatNumber(r.predictedValue, (meta?.decimals ?? 1) + 1)} ${meta?.unit ?? ''}`.trim()
    },
    sortValue: (r) => r.predictedValue,
  },
  { key: 'horizon', header: 'Horizon', align: 'right', render: (r) => `+${r.horizon} h`, sortValue: (r) => r.horizon },
]

const selectClass = 'rounded-xl border border-line bg-white px-3 py-2 text-sm shadow-sm'

function HistoryContent({ rows, onSynced }: { rows: StoredPrediction[]; onSynced: () => void }) {
  const [search, setSearch] = useState('')
  const [model, setModel] = useState('all')
  const [variable, setVariable] = useState('all')

  const [confirming, setConfirming] = useState(false)
  const [syncing, setSyncing] = useState(false)
  const [syncError, setSyncError] = useState<ApiError | null>(null)
  const [synced, setSynced] = useState(false)

  const modelOptions = useMemo(
    () => [...new Set([...EXPECTED_MODELS, ...rows.map((row) => row.model)])],
    [rows],
  )

  const filtered = useMemo(() => {
    const needle = search.trim().toLowerCase()
    return rows.filter((row) => {
      if (model !== 'all' && row.model !== model) return false
      if (variable !== 'all' && row.variable !== variable) return false
      if (!needle) return true
      const haystack = [
        row.id,
        row.city,
        row.model,
        row.variable,
        variableMeta(row.variable)?.label ?? '',
        row.forecastTime,
        formatWallClock(row.forecastTime),
      ]
        .join(' ')
        .toLowerCase()
      return haystack.includes(needle)
    })
  }, [rows, search, model, variable])

  const runSync = async () => {
    setSyncing(true)
    setSyncError(null)
    setSynced(false)
    try {
      await syncPredictions()
      setSynced(true)
      setConfirming(false)
      onSynced()
    } catch (error: unknown) {
      setSyncError(toApiError(error))
    } finally {
      setSyncing(false)
    }
  }

  return (
    <div className="mx-auto max-w-7xl space-y-5">
      <div className="flex flex-wrap items-end gap-3">
        <div className="min-w-[14rem] flex-1">
          <label htmlFor="history-search" className="mb-1 block text-xs font-medium text-ink-soft">Search</label>
          <div className="relative">
            <Search size={16} className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-ink-soft" aria-hidden="true" />
            <input
              id="history-search"
              type="search"
              value={search}
              onChange={(event) => setSearch(event.target.value)}
              placeholder="Model, variable, city, date or ID"
              className="w-full rounded-xl border border-line bg-white py-2 pl-9 pr-3 text-sm shadow-sm"
            />
          </div>
        </div>
        <div>
          <label htmlFor="history-model" className="mb-1 block text-xs font-medium text-ink-soft">Model</label>
          <select id="history-model" value={model} onChange={(event) => setModel(event.target.value)} className={selectClass}>
            <option value="all">All models</option>
            {modelOptions.map((name) => (
              <option key={name} value={name}>{name}</option>
            ))}
          </select>
        </div>
        <div>
          <label htmlFor="history-variable" className="mb-1 block text-xs font-medium text-ink-soft">Variable</label>
          <select id="history-variable" value={variable} onChange={(event) => setVariable(event.target.value)} className={selectClass}>
            <option value="all">All variables</option>
            {VARIABLES.map((item) => (
              <option key={item.key} value={item.key}>{item.label}</option>
            ))}
          </select>
        </div>
        <button
          type="button"
          onClick={() => setConfirming(true)}
          disabled={syncing || confirming}
          className="inline-flex items-center gap-2 rounded-xl border border-line bg-white px-3 py-2 text-sm font-semibold shadow-sm hover:bg-sky-wash disabled:opacity-60"
        >
          <RefreshCw size={15} aria-hidden="true" />
          Sync predictions
        </button>
      </div>

      {confirming && (
        <div role="alertdialog" aria-labelledby="sync-title" className="rounded-2xl border border-amber-200 bg-amber-50 p-4 text-sm text-amber-900">
          <p id="sync-title" className="font-semibold">Store the current predictions in MySQL?</p>
          <p className="mt-1">This calls the backend synchronisation endpoint. The backend decides what is saved, and the list below is reloaded afterwards.</p>
          <div className="mt-3 flex gap-2">
            <button type="button" onClick={runSync} disabled={syncing} className="rounded-lg bg-brand px-3 py-1.5 font-semibold text-white hover:bg-blue-700 disabled:opacity-60">
              {syncing ? 'Syncing…' : 'Confirm sync'}
            </button>
            <button type="button" onClick={() => setConfirming(false)} disabled={syncing} className="rounded-lg border border-amber-300 bg-white px-3 py-1.5 font-semibold hover:bg-amber-100 disabled:opacity-60">
              Cancel
            </button>
          </div>
        </div>
      )}
      {syncError && <ErrorMessage title="Synchronisation failed" error={syncError} onRetry={runSync} />}
      {synced && (
        <p role="status" className="flex items-center gap-2 text-sm text-emerald-800">
          <CheckCircle2 size={16} aria-hidden="true" />
          Synchronisation requested. The history has been reloaded.
        </p>
      )}

      <p className="text-sm text-ink-soft" aria-live="polite">
        Showing {formatNumber(filtered.length, 0)} of {formatNumber(rows.length, 0)} stored forecasts.
      </p>

      <DataTable
        caption="Stored predictions"
        columns={COLUMNS}
        rows={filtered}
        getRowKey={(row) => row.id}
        pageSize={20}
        initialSort={{ key: 'generatedAt', direction: 'desc' }}
        resetKey={`${search}|${model}|${variable}`}
        emptyTitle="No stored forecast matches"
        emptyDescription={rows.length === 0 ? 'The database has no stored predictions yet.' : 'Change the search or the filters.'}
      />
    </div>
  )
}

export default function History() {
  const resource = useApiResource(getStoredPredictions)

  return (
    <AsyncBoundary data={resource.data} error={resource.error} onRetry={resource.reload} loadingLabel="Loading stored predictions…" errorTitle="History unavailable">
      {(rows) => <HistoryContent rows={rows} onSynced={resource.reload} />}
    </AsyncBoundary>
  )
}
