import { useEffect, useState } from 'react'
import { useSearchParams, Link } from 'react-router-dom'
import { getJob, htmlReportUrl } from '../api/compareApi'
import type { Job } from '../types/report'

interface JobRow {
  jobId: string
  index: number
  job: Job | null
  error: string | null
}

const STATUS_STYLE: Record<string, string> = {
  pending:
    'bg-yellow-100 text-yellow-700 dark:bg-yellow-900/30 dark:text-yellow-300 dark:border dark:border-yellow-800',
  running:
    'bg-blue-100 text-blue-700 dark:bg-blue-900/30 dark:text-blue-300 dark:border dark:border-blue-800',
  complete:
    'bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-300 dark:border dark:border-green-800',
  failed:
    'bg-red-100 text-red-700 dark:bg-red-900/40 dark:text-red-300 dark:border dark:border-red-800',
}

const STATUS_DOT: Record<string, string> = {
  pending:  'bg-yellow-400 dark:bg-yellow-300',
  running:  'bg-blue-500 dark:bg-blue-400 animate-pulse',
  complete: 'bg-green-500 dark:bg-green-400',
  failed:   'bg-red-500 dark:bg-red-400',
}

export default function BatchDashboard() {
  const [searchParams] = useSearchParams()
  const jobIds = (searchParams.get('jobs') ?? '').split(',').filter(Boolean)

  const [rows, setRows] = useState<JobRow[]>(
    jobIds.map((id, i) => ({ jobId: id, index: i + 1, job: null, error: null }))
  )

  // Poll all non-terminal jobs every 2 seconds
  useEffect(() => {
    if (jobIds.length === 0) return

    const poll = async () => {
      const updated = await Promise.all(
        rows.map(async (row) => {
          if (row.job?.status === 'complete' || row.job?.status === 'failed') return row
          try {
            const job = await getJob(row.jobId)
            return { ...row, job, error: null }
          } catch {
            return { ...row, error: 'Failed to fetch job status' }
          }
        })
      )
      setRows(updated)
    }

    poll()
    const interval = setInterval(() => {
      setRows(prev => {
        const allDone = prev.every(r => r.job?.status === 'complete' || r.job?.status === 'failed')
        if (allDone) clearInterval(interval)
        return prev
      })
      poll()
    }, 2000)

    return () => clearInterval(interval)
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [jobIds.join(',')])

  if (jobIds.length === 0) {
    return (
      <div className="max-w-3xl mx-auto text-center py-20 text-gray-400 dark:text-gray-500">
        No jobs found. <Link to="/" className="text-blue-600 hover:underline dark:text-blue-400">Start a new comparison</Link>.
      </div>
    )
  }

  const done = rows.filter(r => r.job?.status === 'complete' || r.job?.status === 'failed').length
  const total = rows.length
  const allDone = done === total
  const progress = total > 0 ? Math.round((done / total) * 100) : 0

  return (
    <div className="max-w-5xl mx-auto space-y-6">

      {/* ── Header ── */}
      <div className="bg-white dark:bg-gray-900 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-800 p-8">
        <div className="flex items-start justify-between">
          <div>
            <h2 className="text-2xl font-bold text-gray-800 dark:text-gray-100 mb-1">Batch Comparisons</h2>
            <p className="text-gray-500 dark:text-gray-400 text-sm">
              {done} of {total} completed
              {allDone ? ' — all done!' : ''}
            </p>
          </div>
          <Link
            to="/"
            className="text-sm text-blue-600 hover:underline font-medium mt-1 dark:text-blue-400"
          >
            ← New comparison
          </Link>
        </div>

        {/* Overall progress bar */}
        <div className="mt-5">
          <div className="flex justify-between text-xs text-gray-500 dark:text-gray-400 mb-1">
            <span className={allDone ? 'text-green-600 dark:text-green-400 font-semibold' : 'text-blue-600 dark:text-blue-400 font-semibold'}>
              {allDone ? 'Complete' : 'Running…'}
            </span>
            <span>{progress}%</span>
          </div>
          <div className="bg-gray-200 dark:bg-gray-800 rounded-full h-2.5 overflow-hidden">
            <div
              className={`h-2.5 rounded-full transition-all duration-500 ${allDone ? 'bg-green-500 dark:bg-green-400' : 'bg-blue-500 dark:bg-blue-400'}`}
              style={{ width: `${progress}%` }}
            />
          </div>
        </div>
      </div>

      {/* ── Jobs table ── */}
      <div className="bg-white dark:bg-gray-900 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-800 overflow-hidden">
        <table className="w-full text-sm">
          <thead>
            <tr className="bg-gray-50 dark:bg-gray-800 border-b border-gray-100 dark:border-gray-800 text-xs font-semibold text-gray-500 dark:text-gray-300 uppercase tracking-wide">
              <th className="text-left px-4 py-3 w-8">#</th>
              <th className="text-left px-4 py-3">Label</th>
              <th className="text-left px-4 py-3">Source</th>
              <th className="text-left px-4 py-3">Target</th>
              <th className="text-left px-4 py-3 w-28">Status</th>
              <th className="text-right px-4 py-3 w-24">Score</th>
              <th className="text-right px-4 py-3 w-36">Report</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-50 dark:divide-gray-800">
            {rows.map((row) => {
              const status = row.job?.status ?? 'pending'
              const score = (row.job as any)?.summary?.overall_score
              return (
                <tr key={row.jobId} className="hover:bg-gray-50/50 hover:dark:bg-gray-800/50">
                  {/* # */}
                  <td className="px-4 py-3 text-gray-400 dark:text-gray-500 font-mono text-xs">{row.index}</td>

                  {/* Label */}
                  <td className="px-4 py-3 font-medium text-gray-700 dark:text-gray-200 max-w-[10rem] truncate">
                    {row.job?.label || (
                      <span className="text-gray-400 dark:text-gray-500 italic text-xs">—</span>
                    )}
                  </td>

                  {/* Source */}
                  <td className="px-4 py-3 text-xs text-gray-500 dark:text-gray-300 max-w-[12rem] truncate">
                    <a
                      href={row.job?.source_url ?? '#'}
                      target="_blank"
                      rel="noreferrer"
                      className="hover:text-blue-600 dark:hover:text-blue-400 hover:underline"
                    >
                      {row.job?.source_url ?? '…'}
                    </a>
                  </td>

                  {/* Target */}
                  <td className="px-4 py-3 text-xs text-gray-500 dark:text-gray-300 max-w-[12rem] truncate">
                    <a
                      href={row.job?.target_url ?? '#'}
                      target="_blank"
                      rel="noreferrer"
                      className="hover:text-blue-600 dark:hover:text-blue-400 hover:underline"
                    >
                      {row.job?.target_url ?? '…'}
                    </a>
                  </td>

                  {/* Status badge */}
                  <td className="px-4 py-3">
                    <span className={`inline-flex items-center gap-1.5 px-2 py-0.5 rounded-full text-xs font-medium ${STATUS_STYLE[status]}`}>
                      <span className={`w-1.5 h-1.5 rounded-full ${STATUS_DOT[status]}`} />
                      {status}
                    </span>
                  </td>

                  {/* Score */}
                  <td className="px-4 py-3 text-right">
                    {status === 'complete' && score != null ? (
                      <span
                        className={`font-bold tabular-nums ${
                          score >= 80
                            ? 'text-green-600 dark:text-green-400'
                            : score >= 50
                            ? 'text-yellow-600 dark:text-yellow-300'
                            : 'text-red-600 dark:text-red-400'
                        }`}
                      >
                        {score}
                      </span>
                    ) : status === 'failed' ? (
                      <span className="text-red-400 dark:text-red-300 text-xs">error</span>
                    ) : (
                      <span className="text-gray-300 dark:text-gray-600 text-xs">—</span>
                    )}
                  </td>

                  {/* Report links */}
                  <td className="px-4 py-3 text-right">
                    {status === 'complete' ? (
                      <div className="flex items-center justify-end gap-2">
                        <Link
                          to={`/reports/${row.jobId}`}
                          className="text-xs text-blue-600 hover:underline font-medium dark:text-blue-400"
                        >
                          View
                        </Link>
                        <a
                          href={htmlReportUrl(row.jobId)}
                          target="_blank"
                          rel="noreferrer"
                          className="text-xs text-gray-500 dark:text-gray-300 hover:text-gray-700 dark:hover:text-gray-200 hover:underline"
                        >
                          HTML
                        </a>
                      </div>
                    ) : status === 'running' ? (
                      <Link to={`/jobs/${row.jobId}`} className="text-xs text-blue-500 dark:text-blue-400 hover:underline">
                        Live →
                      </Link>
                    ) : status === 'failed' ? (
                      <span className="text-xs text-red-400 dark:text-red-300" title={row.job?.error ?? ''}>
                        Failed
                      </span>
                    ) : (
                      <span className="text-xs text-gray-300 dark:text-gray-600">—</span>
                    )}
                  </td>
                </tr>
              )
            })}
          </tbody>
        </table>
      </div>

      {/* Error details for failed jobs */}
      {rows.some(r => r.job?.status === 'failed') && (
        <div className="space-y-2">
          {rows.filter(r => r.job?.status === 'failed').map(r => (
            <div
              key={r.jobId}
              className="bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg px-4 py-3 text-sm text-red-700 dark:text-red-300"
            >
              <strong>Row {r.index} failed:</strong> {r.job?.error ?? 'Unknown error'}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}