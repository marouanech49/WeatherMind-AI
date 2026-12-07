import { Clock } from 'lucide-react'
import type { CurrentWeather } from '../../types/weather'
import { formatNumber, formatWallClock } from '../../utils/format'

export default function WeatherCard({ weather }: { weather: CurrentWeather }) {
  return (
    <section aria-labelledby="current-weather-title" className="rounded-2xl bg-navy-900 p-6 text-white shadow-sm sm:p-8">
      <h2 id="current-weather-title" className="text-sm font-medium text-slate-300">
        Current weather in {weather.city}, {weather.country}
      </h2>
      <p className="mt-5 font-display text-7xl font-semibold leading-none tracking-tight">
        {formatNumber(weather.temperature, 1)}
        <span className="ml-1 text-3xl font-medium text-cyan-glow">°C</span>
      </p>
      <p className="mt-6 flex items-center gap-2 text-sm text-slate-300">
        <Clock size={15} aria-hidden="true" />
        Observed {formatWallClock(weather.observationTime)}
      </p>
      <p className="mt-1 text-xs text-slate-400">Time shown as reported by the API, which gives no time zone.</p>
    </section>
  )
}
