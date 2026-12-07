import { Link } from 'react-router-dom'
import { SearchX } from 'lucide-react'

export default function NotFound() {
  return (
    <section className="mx-auto mt-10 max-w-md rounded-2xl border border-line bg-white p-10 text-center shadow-sm">
      <span className="mx-auto grid h-12 w-12 place-items-center rounded-2xl bg-slate-100 text-ink-soft">
        <SearchX size={24} aria-hidden="true" />
      </span>
      <h2 className="mt-4 font-display text-xl font-semibold">Page not found</h2>
      <p className="mt-2 text-sm text-ink-soft">This address does not match any page in WeatherMind AI.</p>
      <Link
        to="/"
        className="mt-5 inline-block rounded-xl bg-brand px-4 py-2 text-sm font-semibold text-white hover:bg-blue-700"
      >
        Back to dashboard
      </Link>
    </section>
  )
}
