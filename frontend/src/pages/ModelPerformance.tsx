import { useState } from 'react'
import SegmentedControl from '../components/common/SegmentedControl'
import MetricBarChart from '../components/charts/MetricBarChart'
import { BEST_MODELS, MODEL_REPORT, REPORT_SOURCES } from '../data/modelReports'
import type { ReportDataset, ReportRow } from '../data/modelReports'
import { formatNumber } from '../utils/format'
import { EXPECTED_MODELS, modelColor } from '../utils/models'
import { VARIABLES } from '../utils/variables'

type MetricKey = 'mae' | 'rmse' | 'r2'

const METRICS: { key: MetricKey; label: string; higherIsBetter: boolean }[] = [
  { key: 'mae', label: 'MAE', higherIsBetter: false },
  { key: 'rmse', label: 'RMSE', higherIsBetter: false },
  { key: 'r2', label: 'R²', higherIsBetter: true },
]

const DATASET_NOTES: Record<ReportDataset, string> = {
  Test: 'Test metrics were computed on the held-out test split.',
  Validation: 'Validation metrics were computed on the validation split.',
}

function bestModelFor(rows: ReportRow[], metric: MetricKey, higherIsBetter: boolean): string | undefined {
  if (rows.length === 0) return undefined
  const isBetter = (candidate: number, current: number) => (higherIsBetter ? candidate > current : candidate < current)
  return rows.reduce((best, row) => (isBetter(row[metric], best[metric]) ? row : best)).model
}

export default function ModelPerformance() {
  const [dataset, setDataset] = useState<ReportDataset>('Test')
  const [metricKey, setMetricKey] = useState<MetricKey>('mae')
  const metric = METRICS.find((item) => item.key === metricKey) ?? METRICS[0]
  const rows = MODEL_REPORT.filter((row) => row.dataset === dataset)

  return (
    <div className="mx-auto max-w-7xl space-y-6">
      <div className="rounded-2xl border border-line bg-white p-5 text-sm text-ink-soft shadow-sm">
        <p>
          Static evaluation reports read from <code className="rounded bg-sky-wash px-1.5 py-0.5 text-xs text-ink">{REPORT_SOURCES.comparison}</code> on{' '}
          {REPORT_SOURCES.readOn}. The backend has no metrics endpoint, so these values do not update by themselves.
        </p>
        <p className="mt-2">Lower is better for MAE and RMSE; higher is better for R². Units differ between variables, so each variable has its own chart.</p>
      </div>

      <div className="flex flex-wrap items-center gap-x-6 gap-y-3">
        <SegmentedControl
          label="Evaluation set"
          value={dataset}
          onChange={setDataset}
          options={[
            { value: 'Test', label: 'Test' },
            { value: 'Validation', label: 'Validation' },
          ]}
        />
        <SegmentedControl
          label="Metric shown in charts"
          value={metricKey}
          onChange={setMetricKey}
          options={METRICS.map((item) => ({ value: item.key, label: item.label }))}
        />
        <p className="text-sm text-ink-soft">{DATASET_NOTES[dataset]}</p>
      </div>

      <div className="grid gap-4 xl:grid-cols-2">
        {VARIABLES.map((variable) => {
          const variableRows = rows.filter((row) => row.variable === variable.key)
          const data = EXPECTED_MODELS.flatMap((model) => {
            const row = variableRows.find((item) => item.model === model)
            return row ? [{ model, value: row[metric.key] }] : []
          })
          return (
            <MetricBarChart
              key={variable.key}
              title={`${variable.label} (${variable.unit})`}
              metricLabel={`${metric.label}, ${dataset.toLowerCase()} set`}
              data={data}
              showZeroLine={metric.key === 'r2'}
            />
          )
        })}
      </div>
      {metric.key === 'r2' && (
        <p className="text-sm text-ink-soft">An R² near 0 or below means the model explains little more than the average value of the variable.</p>
      )}

      <section aria-labelledby="metrics-table-title" className="rounded-2xl border border-line bg-white p-5 shadow-sm">
        <h2 id="metrics-table-title" className="text-sm font-semibold">All metrics, {dataset.toLowerCase()} set</h2>
        <p className="text-xs text-ink-soft">The best value for each variable and metric is highlighted.</p>
        <div className="mt-4 overflow-x-auto">
          <table className="w-full min-w-[36rem] text-left text-sm">
            <thead>
              <tr className="border-b border-line text-xs text-ink-soft">
                <th scope="col" className="py-2 pr-4 font-medium">Variable</th>
                <th scope="col" className="py-2 pr-4 font-medium">Model</th>
                {METRICS.map((item) => (
                  <th key={item.key} scope="col" className="py-2 pr-4 text-right font-medium">{item.label}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {VARIABLES.flatMap((variable) => {
                const variableRows = rows.filter((row) => row.variable === variable.key)
                const bests = Object.fromEntries(METRICS.map((item) => [item.key, bestModelFor(variableRows, item.key, item.higherIsBetter)]))
                return EXPECTED_MODELS.flatMap((model, index) => {
                  const row = variableRows.find((item) => item.model === model)
                  if (!row) return []
                  return [
                    <tr key={`${variable.key}-${model}`} className={`border-b border-line last:border-0 ${index === 0 ? 'border-t border-t-line' : ''}`}>
                      <th scope="row" className="py-2.5 pr-4 font-medium">{index === 0 ? variable.label : ''}</th>
                      <td className="py-2.5 pr-4">
                        <span className="inline-flex items-center gap-2">
                          <span className="h-2 w-2 rounded-full" style={{ backgroundColor: modelColor(model) }} aria-hidden="true" />
                          {model}
                        </span>
                      </td>
                      {METRICS.map((item) => (
                        <td key={item.key} className="py-2.5 pr-4 text-right tabular-nums">
                          <span className={bests[item.key] === model ? 'rounded bg-brand/10 px-1.5 py-0.5 font-semibold text-brand' : ''}>
                            {formatNumber(row[item.key], 4)}
                          </span>
                        </td>
                      ))}
                    </tr>,
                  ]
                })
              })}
            </tbody>
          </table>
        </div>
      </section>

      <section aria-labelledby="best-models-title" className="rounded-2xl border border-line bg-white p-5 shadow-sm">
        <h2 id="best-models-title" className="text-sm font-semibold">Best model per variable</h2>
        <p className="text-xs text-ink-soft">From <code>{REPORT_SOURCES.best}</code>; the values match the Test rows of the comparison report.</p>
        <ul className="mt-4 grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
          {BEST_MODELS.map((best) => {
            const variable = VARIABLES.find((item) => item.key === best.variable)
            return (
              <li key={best.variable} className="rounded-xl border border-line bg-sky-wash p-4">
                <p className="text-xs text-ink-soft">{variable?.label ?? best.variable}</p>
                <p className="mt-1 flex items-center gap-2 text-sm font-semibold">
                  <span className="h-2 w-2 rounded-full" style={{ backgroundColor: modelColor(best.model) }} aria-hidden="true" />
                  {best.model}
                </p>
                <p className="mt-2 text-xs text-ink-soft">
                  MAE {formatNumber(best.mae, 3)}, RMSE {formatNumber(best.rmse, 3)}, R² {formatNumber(best.r2, 3)}
                </p>
              </li>
            )
          })}
        </ul>
      </section>
    </div>
  )
}
