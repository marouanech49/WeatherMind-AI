import type { PredictionResponse } from '../types/prediction'
import type { VariableKey } from './variables'
import { VARIABLES } from './variables'
import { EXPECTED_MODELS } from './models'
import { toInstant } from './format'

export type ChartRow = Record<string, string | number | null>

export interface ChartData {
  rows: ChartRow[]
  models: string[]
}

export function buildChartData(response: PredictionResponse, variable: VariableKey): ChartData {
  const byTime = new Map<string, ChartRow>()
  const models: string[] = []

  for (const group of response.predictions) {
    const forecasts = group.forecasts.filter((forecast) => forecast.variable === variable)
    if (forecasts.length === 0) continue
    models.push(group.model)
    for (const forecast of forecasts) {
      const row = byTime.get(forecast.forecast_time) ?? { time: forecast.forecast_time }
      row[group.model] = forecast.predicted_value
      byTime.set(forecast.forecast_time, row)
    }
  }

  const rows = [...byTime.values()].sort(
    (a, b) => (toInstant(String(a.time))?.getTime() ?? 0) - (toInstant(String(b.time))?.getTime() ?? 0),
  )
  return { rows, models }
}

export interface Summary {
  min: number
  max: number
  mean: number
  count: number
}

export function summarize(response: PredictionResponse, model: string, variable: VariableKey): Summary | null {
  const group = response.predictions.find((item) => item.model === model)
  const values = group?.forecasts.filter((f) => f.variable === variable).map((f) => f.predicted_value) ?? []
  if (values.length === 0) return null
  const total = values.reduce((sum, value) => sum + value, 0)
  return { min: Math.min(...values), max: Math.max(...values), mean: total / values.length, count: values.length }
}

export interface ForecastWindow {
  start: string
  end: string
}

export function forecastWindow(response: PredictionResponse): ForecastWindow | null {
  const times = response.predictions
    .flatMap((group) => group.forecasts.map((forecast) => forecast.forecast_time))
    .map((iso) => ({ iso, time: toInstant(iso)?.getTime() }))
    .filter((item): item is { iso: string; time: number } => item.time !== undefined)
    .sort((a, b) => a.time - b.time)
  if (times.length === 0) return null
  return { start: times[0].iso, end: times[times.length - 1].iso }
}

export type Availability = 'available' | 'partial' | 'unavailable'

export interface ModelAvailability {
  model: string
  count: number
  expected: number
  status: Availability
}

export function modelAvailability(response: PredictionResponse): ModelAvailability[] {
  const expected = response.forecast_horizon * VARIABLES.length
  const names = [...EXPECTED_MODELS, ...response.predictions.map((g) => g.model).filter((m) => !EXPECTED_MODELS.some((e) => e === m))]
  return names.map((model) => {
    const count = response.predictions.find((group) => group.model === model)?.forecasts.length ?? 0
    const status: Availability = count === 0 ? 'unavailable' : count >= expected ? 'available' : 'partial'
    return { model, count, expected, status }
  })
}
