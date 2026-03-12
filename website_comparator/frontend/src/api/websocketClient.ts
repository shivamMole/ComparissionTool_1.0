import type { ProgressEvent } from '../types/report'

export type ProgressHandler = (event: ProgressEvent) => void
export type DoneHandler = (event: ProgressEvent) => void
export type ErrorHandler = (err: Event) => void

export function connectJobWs(
  jobId: string,
  onProgress: ProgressHandler,
  onDone: DoneHandler,
  onError?: ErrorHandler
): WebSocket {
  const protocol = window.location.protocol === 'https:' ? 'wss' : 'ws'
  const ws = new WebSocket(`${protocol}://${window.location.host}/ws/jobs/${jobId}`)

  ws.onmessage = (msg) => {
    try {
      const event: ProgressEvent = JSON.parse(msg.data)
      if (event.message === 'Comparison complete' || event.message.startsWith('ERROR:')) {
        onDone(event)
      } else {
        onProgress(event)
      }
    } catch {
      // ignore malformed messages
    }
  }

  ws.onerror = (err) => {
    if (onError) onError(err)
  }

  return ws
}
