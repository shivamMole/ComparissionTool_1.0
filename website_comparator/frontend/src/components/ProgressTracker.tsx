import { useEffect, useState, useRef } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { getJob } from '../api/compareApi'
import { connectJobWs } from '../api/websocketClient'
import type { ProgressEvent, Job } from '../types/report'

export default function ProgressTracker() {
  const { jobId } = useParams<{ jobId: string }>()
  const navigate = useNavigate()
  const [events, setEvents] = useState<ProgressEvent[]>([])
  const [done, setDone] = useState(false)
  const [wsError, setWsError] = useState(false)
  const bottomRef = useRef<HTMLDivElement>(null)

  // Polling fallback (also used to detect completion)
  const { data: job } = useQuery<Job>({
    queryKey: ['job', jobId],
    queryFn: () => getJob(jobId!),
    refetchInterval: done ? false : 2000,
    enabled: !!jobId,
  })

  useEffect(() => {
    if (!jobId) return
    const ws = connectJobWs(
      jobId,
      (ev) => setEvents(prev => [...prev, ev]),
      (ev) => { setEvents(prev => [...prev, ev]); setDone(true) },
      () => setWsError(true)
    )
    return () => ws.close()
  }, [jobId])

  // Redirect when job completes (either via WS or polling)
  useEffect(() => {
    if (job?.status === 'complete') {
      const timer = setTimeout(() => navigate(`/reports/${jobId}`), 1200)
      return () => clearTimeout(timer)
    }
  }, [job?.status, jobId, navigate])

  // Auto-scroll to latest event
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [events])

  const total = job?.total_steps ?? 0
  const current = job?.current_step ?? 0
  const progress = total > 0 ? Math.round((current / total) * 100) : 0

  const statusColor = {
    pending: 'text-yellow-600',
    running: 'text-blue-600',
    complete: 'text-green-600',
    failed: 'text-red-600',
  }[job?.status ?? 'pending'] ?? 'text-gray-500'

  return (
    <div className="max-w-2xl mx-auto">
      <div className="bg-white rounded-2xl shadow-sm border border-gray-100 p-8">
        <h2 className="text-xl font-bold text-gray-800 mb-1">Running Comparison</h2>
        <p className="text-gray-500 text-sm mb-5">Job ID: <code className="bg-gray-100 px-1 rounded">{jobId}</code></p>

        {/* Progress bar */}
        <div className="mb-4">
          <div className="flex justify-between text-xs text-gray-500 mb-1">
            <span className={`font-semibold ${statusColor} capitalize`}>{job?.status ?? 'pending'}</span>
            <span>{current}/{total} steps ({progress}%)</span>
          </div>
          <div className="bg-gray-200 rounded-full h-3 overflow-hidden">
            <div
              className="h-3 rounded-full bg-blue-500 transition-all duration-500"
              style={{ width: `${progress}%` }}
            />
          </div>
        </div>

        {job?.current_message && (
          <p className="text-sm text-gray-600 italic mb-4 truncate">{job.current_message}</p>
        )}

        {wsError && (
          <div className="text-xs text-yellow-600 bg-yellow-50 border border-yellow-200 rounded px-3 py-2 mb-4">
            WebSocket unavailable — using polling fallback.
          </div>
        )}

        {/* Event log */}
        <div className="bg-gray-900 rounded-lg p-4 max-h-72 overflow-y-auto font-mono text-xs text-green-300 space-y-0.5">
          {events.length === 0 && (
            <p className="text-gray-500">Waiting for first event...</p>
          )}
          {events.map((ev, i) => (
            <div key={i} className={ev.message.startsWith('ERROR:') ? 'text-red-400' : ev.message === 'Comparison complete' ? 'text-green-400 font-bold' : ''}>
              [{ev.site}] {ev.message}
            </div>
          ))}
          <div ref={bottomRef} />
        </div>

        {job?.status === 'failed' && job.error && (
          <div className="mt-4 bg-red-50 border border-red-200 rounded-lg px-4 py-3 text-red-700 text-sm">
            <strong>Error:</strong> {job.error}
          </div>
        )}

        {job?.status === 'complete' && (
          <div className="mt-4 flex items-center gap-3">
            <div className="text-green-600 font-semibold text-sm">Comparison complete! Redirecting to report...</div>
          </div>
        )}
      </div>
    </div>
  )
}
