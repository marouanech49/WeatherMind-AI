import type { LucideIcon } from 'lucide-react'

interface PagePlaceholderProps {
  icon: LucideIcon
  title: string
  description: string
  phase: string
}

export default function PagePlaceholder({ icon: Icon, title, description, phase }: PagePlaceholderProps) {
  return (
    <section className="mx-auto mt-10 max-w-xl rounded-2xl border border-dashed border-line bg-white p-10 text-center shadow-sm">
      <span className="mx-auto grid h-12 w-12 place-items-center rounded-2xl bg-brand/10 text-brand">
        <Icon size={24} aria-hidden="true" />
      </span>
      <h2 className="mt-4 font-display text-xl font-semibold">{title}</h2>
      <p className="mt-2 text-sm leading-relaxed text-ink-soft">{description}</p>
      <p className="mt-4 text-xs font-semibold text-brand">Planned for {phase}</p>
    </section>
  )
}
