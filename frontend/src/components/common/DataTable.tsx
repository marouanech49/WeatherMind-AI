import { useMemo, useState } from 'react'
import type { ReactNode } from 'react'
import { ArrowDown, ArrowUp, ChevronLeft, ChevronRight, ChevronsLeft, ChevronsRight, ChevronsUpDown } from 'lucide-react'
import EmptyState from './EmptyState'

export interface Column<T> {
  key: string
  header: string
  render: (row: T) => ReactNode
  /** When provided, the column header becomes a sort button. */
  sortValue?: (row: T) => string | number
  align?: 'left' | 'right'
}

type SortDirection = 'asc' | 'desc'

interface DataTableProps<T> {
  caption: string
  columns: readonly Column<T>[]
  rows: readonly T[]
  getRowKey: (row: T) => string | number
  pageSize?: number
  initialSort?: { key: string; direction: SortDirection }
  /** Changing this value sends the table back to its first page (e.g. when filters change). */
  resetKey?: string
  emptyTitle?: string
  emptyDescription?: string
}

function compare(a: string | number, b: string | number): number {
  if (typeof a === 'number' && typeof b === 'number') return a - b
  return String(a).localeCompare(String(b), undefined, { numeric: true })
}

export default function DataTable<T>({
  caption,
  columns,
  rows,
  getRowKey,
  pageSize = 10,
  initialSort,
  resetKey = '',
  emptyTitle = 'Nothing to display',
  emptyDescription,
}: DataTableProps<T>) {
  const [sort, setSort] = useState(initialSort ?? null)
  const [pageState, setPageState] = useState({ page: 0, key: resetKey })

  const sortedRows = useMemo(() => {
    const column = columns.find((item) => item.key === sort?.key)
    if (!sort || !column?.sortValue) return rows
    const getValue = column.sortValue
    const factor = sort.direction === 'asc' ? 1 : -1
    return [...rows].sort((a, b) => factor * compare(getValue(a), getValue(b)))
  }, [rows, columns, sort])

  const pageCount = Math.max(1, Math.ceil(sortedRows.length / pageSize))
  const requestedPage = pageState.key === resetKey ? pageState.page : 0
  const page = Math.min(requestedPage, pageCount - 1)
  const start = page * pageSize
  const visibleRows = sortedRows.slice(start, start + pageSize)

  const goTo = (target: number) => setPageState({ page: Math.min(Math.max(target, 0), pageCount - 1), key: resetKey })

  const toggleSort = (key: string) => {
    setSort((current) =>
      current?.key === key ? { key, direction: current.direction === 'asc' ? 'desc' : 'asc' } : { key, direction: 'asc' },
    )
    goTo(0)
  }

  if (rows.length === 0) return <EmptyState title={emptyTitle} description={emptyDescription} />

  const pagerButton =
    'rounded-lg border border-line bg-white p-1.5 text-ink hover:bg-sky-wash disabled:cursor-not-allowed disabled:opacity-40'

  return (
    <div className="rounded-2xl border border-line bg-white shadow-sm">
      <div className="overflow-x-auto">
        <table className="w-full min-w-[40rem] text-left text-sm">
          <caption className="sr-only">{caption}</caption>
          <thead>
            <tr className="border-b border-line text-xs text-ink-soft">
              {columns.map((column) => {
                const active = sort?.key === column.key
                const ariaSort = active ? (sort.direction === 'asc' ? 'ascending' : 'descending') : undefined
                const SortIcon = !active ? ChevronsUpDown : sort.direction === 'asc' ? ArrowUp : ArrowDown
                return (
                  <th key={column.key} scope="col" aria-sort={ariaSort} className={`px-4 py-3 font-medium ${column.align === 'right' ? 'text-right' : ''}`}>
                    {column.sortValue ? (
                      <button
                        type="button"
                        onClick={() => toggleSort(column.key)}
                        className={`inline-flex items-center gap-1 rounded font-medium hover:text-ink ${active ? 'text-ink' : ''}`}
                      >
                        {column.header}
                        <SortIcon size={13} aria-hidden="true" />
                      </button>
                    ) : (
                      column.header
                    )}
                  </th>
                )
              })}
            </tr>
          </thead>
          <tbody>
            {visibleRows.map((row) => (
              <tr key={getRowKey(row)} className="border-b border-line last:border-0 hover:bg-sky-wash/60">
                {columns.map((column) => (
                  <td key={column.key} className={`px-4 py-2.5 ${column.align === 'right' ? 'text-right tabular-nums' : ''}`}>
                    {column.render(row)}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {pageCount > 1 && (
        <div className="flex flex-wrap items-center justify-between gap-3 border-t border-line px-4 py-3 text-xs text-ink-soft">
          <p>
            Rows {start + 1} to {Math.min(start + pageSize, sortedRows.length)} of {sortedRows.length}
          </p>
          <div className="flex items-center gap-1.5">
            <button type="button" className={pagerButton} onClick={() => goTo(0)} disabled={page === 0} aria-label="First page">
              <ChevronsLeft size={15} />
            </button>
            <button type="button" className={pagerButton} onClick={() => goTo(page - 1)} disabled={page === 0} aria-label="Previous page">
              <ChevronLeft size={15} />
            </button>
            <span className="px-2">Page {page + 1} of {pageCount}</span>
            <button type="button" className={pagerButton} onClick={() => goTo(page + 1)} disabled={page >= pageCount - 1} aria-label="Next page">
              <ChevronRight size={15} />
            </button>
            <button type="button" className={pagerButton} onClick={() => goTo(pageCount - 1)} disabled={page >= pageCount - 1} aria-label="Last page">
              <ChevronsRight size={15} />
            </button>
          </div>
        </div>
      )}
    </div>
  )
}
