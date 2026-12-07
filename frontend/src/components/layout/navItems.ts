import { Activity, BarChart3, CloudSun, History, Users } from 'lucide-react'
import type { LucideIcon } from 'lucide-react'

export interface NavItem {
  to: string
  label: string
  icon: LucideIcon
}

export const NAV_ITEMS: NavItem[] = [
  { to: '/', label: 'Dashboard', icon: CloudSun },
  { to: '/predictions', label: 'Predictions', icon: Activity },
  { to: '/model-performance', label: 'Model performance', icon: BarChart3 },
  { to: '/history', label: 'History', icon: History },
  { to: '/users', label: 'Users', icon: Users },
]
