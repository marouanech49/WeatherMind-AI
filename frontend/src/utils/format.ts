import { format, isValid, parseISO } from 'date-fns'

const numberFormatters = new Map<number, Intl.NumberFormat>()

export function formatNumber(value: number | null | undefined, decimals = 1): string {
  if (value === null || value === undefined || Number.isNaN(value)) return '—'
  let formatter = numberFormatters.get(decimals)
  if (!formatter) {
    formatter = new Intl.NumberFormat('en-US', { minimumFractionDigits: decimals, maximumFractionDigits: decimals })
    numberFormatters.set(decimals, formatter)
  }
  return formatter.format(value)
}

/**
 * Parses an ISO string keeping its wall-clock time: any trailing "Z" or offset is dropped,
 * so a "...Z" timestamp prints as its UTC time and a timestamp without zone prints as received.
 */
export function wallClock(iso: string): Date | null {
  const match = iso.match(/^(.*T[\d:.,]+)(Z|[+-]\d{2}:?\d{2})?$/)
  const date = parseISO(match ? match[1] : iso)
  return isValid(date) ? date : null
}

export function formatWallClock(iso: string, pattern = 'd MMM yyyy, HH:mm'): string {
  const date = wallClock(iso)
  return date ? format(date, pattern) : iso
}

/** Real instant of an ISO timestamp that carries a zone ("Z"); null when it cannot be parsed. */
export function toInstant(iso: string): Date | null {
  const date = new Date(iso)
  return Number.isNaN(date.getTime()) ? null : date
}
