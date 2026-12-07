import { MapPin, Menu } from 'lucide-react'
import { CITY_LABEL } from '../../utils/config'

interface HeaderProps {
  title: string
  onOpenSidebar: () => void
}

export default function Header({ title, onOpenSidebar }: HeaderProps) {
  return (
    <header className="sticky top-0 z-20 flex h-16 items-center justify-between border-b border-line bg-white/85 px-4 backdrop-blur sm:px-6">
      <div className="flex items-center gap-3">
        <button
          type="button"
          onClick={onOpenSidebar}
          className="rounded-lg p-2 text-ink hover:bg-sky-wash lg:hidden"
          aria-label="Open navigation"
          aria-controls="app-sidebar"
        >
          <Menu size={20} />
        </button>
        <h1 className="font-display text-lg font-semibold tracking-tight text-ink">{title}</h1>
      </div>
      <div className="flex items-center gap-2 rounded-full border border-line bg-sky-wash px-3 py-1.5 text-sm font-medium text-ink-soft">
        <MapPin size={15} className="text-brand" aria-hidden="true" />
        {CITY_LABEL}
      </div>
    </header>
  )
}
