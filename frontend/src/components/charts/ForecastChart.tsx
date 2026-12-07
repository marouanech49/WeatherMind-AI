import { CartesianGrid, Legend, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import type { ChartRow } from '../../utils/forecast'
import type { VariableMeta } from '../../utils/variables'
import { formatNumber, formatWallClock } from '../../utils/format'
import { modelColor } from '../../utils/models'
import EmptyState from '../common/EmptyState'

interface ForecastChartProps {
  variable: VariableMeta
  rows: ChartRow[]
  models: string[]
}

export default function ForecastChart({ variable, rows, models }: ForecastChartProps) {
  const title = `${variable.label} (${variable.unit})`

  return (
    <figure className="rounded-2xl border border-line bg-white p-5 shadow-sm">
      <figcaption className="text-sm font-semibold">{title}</figcaption>
      <p className="text-xs text-ink-soft">Hourly forecast, times in UTC</p>
      {rows.length === 0 ? (
        <div className="mt-4">
          <EmptyState title="No forecast for this variable" description="The API returned no values for it." />
        </div>
      ) : (
        <div className="mt-4 h-64" role="img" aria-label={`Line chart of the ${variable.label.toLowerCase()} forecast for ${models.join(', ')}`}>
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={rows} margin={{ top: 4, right: 8, bottom: 0, left: -12 }}>
              <CartesianGrid stroke="#e2e9f3" strokeDasharray="3 3" vertical={false} />
              <XAxis
                dataKey="time"
                tickFormatter={(value: string) => formatWallClock(value, 'HH:mm')}
                tick={{ fontSize: 11, fill: '#5b6b85' }}
                tickLine={false}
                axisLine={{ stroke: '#e2e9f3' }}
                minTickGap={24}
              />
              <YAxis
                tick={{ fontSize: 11, fill: '#5b6b85' }}
                tickLine={false}
                axisLine={false}
                tickFormatter={(value: number) => formatNumber(value, variable.decimals)}
                domain={variable.key === 'precipitation' ? [0, 'auto'] : ['auto', 'auto']}
              />
              <Tooltip
                labelFormatter={(label) => `${formatWallClock(String(label), 'EEE d MMM, HH:mm')} UTC`}
                formatter={(value, name) => [
                  typeof value === 'number' ? `${formatNumber(value, variable.decimals)} ${variable.unit}` : '—',
                  String(name),
                ]}
                contentStyle={{ borderRadius: 12, border: '1px solid #e2e9f3', fontSize: 12 }}
              />
              <Legend iconType="plainline" wrapperStyle={{ fontSize: 12 }} />
              {models.map((model) => (
                <Line
                  key={model}
                  type="monotone"
                  dataKey={model}
                  stroke={modelColor(model)}
                  strokeWidth={2}
                  dot={false}
                  activeDot={{ r: 4 }}
                  connectNulls={false}
                  isAnimationActive={false}
                />
              ))}
            </LineChart>
          </ResponsiveContainer>
        </div>
      )}
    </figure>
  )
}
