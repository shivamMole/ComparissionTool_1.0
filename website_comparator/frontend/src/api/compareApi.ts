import axios from 'axios'
import type { ComparisonResult, Job } from '../types/report'

const api = axios.create({ baseURL: '/api' })

export interface UrlPair {
  label?: string | null
  source_url: string
  target_url: string
}

export interface StartComparePayload {
  sourceUrl: string
  targetUrl: string
  flowFile?: File | null
  viewport: 'desktop' | 'mobile'
  label?: string
  crossLanguage?: boolean
}

export interface StartCompareResponse {
  job_id: string
  status: string
  created_at: string
  ws_url: string
}

export async function startComparison(payload: StartComparePayload): Promise<StartCompareResponse> {
  const form = new FormData()
  form.append('source_url', payload.sourceUrl)
  form.append('target_url', payload.targetUrl)
  if (payload.flowFile) form.append('flow_file', payload.flowFile)
  form.append('viewport', payload.viewport)
  if (payload.label) form.append('label', payload.label)
  form.append('cross_language', String(payload.crossLanguage ?? false))
  const { data } = await api.post<StartCompareResponse>('/compare', form)
  return data
}

export async function getJob(jobId: string): Promise<Job> {
  const { data } = await api.get<Job>(`/jobs/${jobId}`)
  return data
}

export async function getReport(jobId: string): Promise<ComparisonResult> {
  const { data } = await api.get<ComparisonResult>(`/reports/${jobId}?format=json`)
  return data
}

export function htmlReportUrl(jobId: string): string {
  return `/api/reports/${jobId}?format=html`
}

export async function parseUrlPairsExcel(file: File): Promise<UrlPair[]> {
  const form = new FormData()
  form.append('file', file)
  const { data } = await api.post<{ pairs: UrlPair[]; count: number }>('/parse-url-pairs', form)
  return data.pairs
}
