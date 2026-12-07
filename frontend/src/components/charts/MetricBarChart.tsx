import { Bar, BarChart, CartesianGrid, Cell, ReferenceLine, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { formatNumber } from '../../utils/format'
import { modelColor } from '../../utils/models'

export interface MetricDatum {
  model: string
  value: number
}

interface MetricBarChartProps {
  title: string
  metricLabel: string
  data: MetricDatum[]
  showZeroLine?: boolean
}

export default function MetricBarChart({ title, metricLabel, data, showZeroLine = false }: MetricBarChartProps) {
  return (
    <figure className="rounded-2xl border border-line bg-white p-5 shadow-sm">
      <figcaption className="text-sm font-semibold">{title}</figcaption>
      <p className="text-xs text-ink-soft">{metricLabel}</p>
      <div className="mt-3 h-52" role="img" aria-label={`${metricLabel} for ${title}: ${data.map((d) => `${d.model} ${formatNumber(d.value, 3)}`).join(', ')}`}>
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={data} margin={{ top: 4, right: 8, bottom: 0, left: -8 }}>
            <CartesianGrid stroke="#e2e9f3" strokeDasharray="3 3" vertical={false} />
            <XAxis dataKey="model" tick={{ fontSize: 11, fill: '#5b6b85' }} tickLine={false} axisLine={{ stroke: '#e2e9f3' }} />
            <YAxis tick={{ fontSize: 11, fill: '#5b6b85' }} tickLine={false} axisLine={false} tickFormatter={(v: number) => formatNumber(v, 2)} />
            <Tooltip
              cursor={{ fill: 'rgba(37,99,235,0.06)' }}
              formatter={(value) => [typeof value === 'number' ? formatNumber(value, 4) : '—', metricLabel]}
              contentStyle={{ borderRadius: 12, border: '1px solid #e2e9f3', fontSize: 12 }}
            />
            {showZeroLine && <ReferenceLine y={0} stroke="#94a3b8" />}
            <Bar dataKey="value" radius={[6, 6, 0, 0]} isAnimationActive={false} maxBarSize={56}>
              {data.map((datum) => (
                <Cell key={datum.model} fill={modelColor(datum.model)} />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>
    </figure>
  )
}
