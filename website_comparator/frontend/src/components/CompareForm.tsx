import { useState, useRef, useCallback } from 'react'
import { useNavigate } from 'react-router-dom'
import { startComparison, parseUrlPairsExcel } from '../api/compareApi'
import type { UrlPair } from '../api/compareApi'

interface Row extends UrlPair {
  id: number
}

let _nextId = 1
const makeRow = (pair?: Partial<UrlPair>): Row => ({
  id: _nextId++,
  label: pair?.label ?? '',
  source_url: pair?.source_url ?? '',
  target_url: pair?.target_url ?? '',
})

export default function CompareForm() {
  const navigate = useNavigate()

  // URL pair rows
  const [rows, setRows] = useState<Row[]>([makeRow()])

  // Global settings
  const [viewport, setViewport] = useState<'desktop' | 'mobile'>('desktop')
  const [crossLanguage, setCrossLanguage] = useState(false)
  const [flowFile, setFlowFile] = useState<File | null>(null)

  // State
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [pairsLoading, setPairsLoading] = useState(false)

  const flowRef = useRef<HTMLInputElement>(null)
  const pairsRef = useRef<HTMLInputElement>(null)

  // ── Row manipulation ──────────────────────────────────────────────────
  const addRow = () => setRows(r => [...r, makeRow()])

  const removeRow = (id: number) =>
    setRows(r => r.length > 1 ? r.filter(x => x.id !== id) : r)

  const updateRow = (id: number, field: keyof UrlPair, value: string) =>
    setRows(r => r.map(x => x.id === id ? { ...x, [field]: value } : x))

  // ── Excel URL-pairs upload ────────────────────────────────────────────
  const handlePairsExcel = useCallback(async (file: File) => {
    setPairsLoading(true)
    setError('')
    try {
      const pairs = await parseUrlPairsExcel(file)
      if (pairs.length === 0) {
        setError('No valid URL pairs found in the Excel file.')
        return
      }
      setRows(pairs.map(p => makeRow(p)))
    } catch (err: any) {
      setError(err?.response?.data?.detail || 'Failed to parse URL pairs Excel.')
    } finally {
      setPairsLoading(false)
    }
  }, [])

  // ── Submit all rows ───────────────────────────────────────────────────
  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    setError('')

    const validRows = rows.filter(r => r.source_url.trim() && r.target_url.trim())
    if (validRows.length === 0) {
      setError('Add at least one row with both Source URL and Target URL filled in.')
      return
    }

    setLoading(true)
    try {
      const jobIds: string[] = []
      for (const row of validRows) {
        const res = await startComparison({
          sourceUrl: row.source_url.trim(),
          targetUrl: row.target_url.trim(),
          flowFile,
          viewport,
          label: row.label?.trim() || undefined,
          crossLanguage,
        })
        jobIds.push(res.job_id)
      }

      if (jobIds.length === 1) {
        navigate(`/jobs/${jobIds[0]}`)
      } else {
        navigate(`/batch?jobs=${jobIds.join(',')}`)
      }
    } catch (err: any) {
      setError(err?.response?.data?.detail || 'Failed to start comparison. Is the backend running?')
      setLoading(false)
    }
  }

  const validCount = rows.filter(r => r.source_url.trim() && r.target_url.trim()).length

  return (
    <div className="max-w-5xl mx-auto space-y-6">

      {/* ── Header card ── */}
      <div className="bg-white dark:bg-gray-900 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-800 p-8">
        <h2 className="text-2xl font-bold text-gray-800 dark:text-gray-100 mb-1">New Comparison</h2>
        <p className="text-gray-500 dark:text-gray-400 text-sm">
          Add one or more source/target URL pairs, then run all comparisons at once.
          Each pair produces a separate report.
        </p>
      </div>

      <form onSubmit={handleSubmit} className="space-y-6">

        {/* ── URL pairs table ── */}
        <div className="bg-white dark:bg-gray-900 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-800 overflow-hidden">
          <div className="flex items-center justify-between px-6 py-4 border-b border-gray-100 dark:border-gray-800">
            <h3 className="font-semibold text-gray-700 dark:text-gray-200">URL Pairs</h3>
            <div className="flex items-center gap-3">
              {/* Excel upload for URL pairs */}
              <button
                type="button"
                disabled={pairsLoading}
                onClick={() => pairsRef.current?.click()}
                className="flex items-center gap-1.5 text-xs font-medium
                           text-green-700 bg-green-50 hover:bg-green-100 border border-green-200
                           dark:text-green-300 dark:bg-green-900/20 hover:dark:bg-green-900/30 dark:border-green-800
                           px-3 py-1.5 rounded-lg transition-colors disabled:opacity-50"
              >
                <svg className="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
                        d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-8l-4-4m0 0L8 8m4-4v12" />
                </svg>
                {pairsLoading ? 'Parsing…' : 'Upload URL Pairs Excel'}
              </button>
              <input
                ref={pairsRef}
                type="file"
                accept=".xlsx,.xlsm"
                className="hidden"
                onChange={e => {
                  const f = e.target.files?.[0]
                  if (f) handlePairsExcel(f)
                  e.target.value = ''
                }}
              />

              <button
                type="button"
                onClick={addRow}
                className="flex items-center gap-1.5 text-xs font-medium
                           text-blue-700 bg-blue-50 hover:bg-blue-100 border border-blue-200
                           dark:text-blue-300 dark:bg-blue-900/20 hover:dark:bg-blue-900/30 dark:border-blue-800
                           px-3 py-1.5 rounded-lg transition-colors"
              >
                <svg className="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
                </svg>
                Add Row
              </button>
            </div>
          </div>

          {/* Table header */}
          <div className="grid grid-cols-[2rem_1fr_2fr_2fr_2rem] gap-2 px-4 py-2
                          bg-gray-50 dark:bg-gray-800
                          border-b border-gray-100 dark:border-gray-800
                          text-xs font-semibold text-gray-500 dark:text-gray-300 uppercase tracking-wide">
            <span className="text-center">#</span>
            <span>Label</span>
            <span>Source URL</span>
            <span>Target URL</span>
            <span />
          </div>

          {/* Rows */}
          <div className="divide-y divide-gray-50 dark:divide-gray-800">
            {rows.map((row, idx) => (
              <div key={row.id}
                   className="grid grid-cols-[2rem_1fr_2fr_2fr_2rem] gap-2 px-4 py-2.5 items-center
                              hover:bg-gray-50/50 hover:dark:bg-gray-800/50">
                <span className="text-center text-xs text-gray-400 dark:text-gray-500 font-mono">{idx + 1}</span>

                <input
                  type="text"
                  placeholder="e.g. Homepage"
                  value={row.label ?? ''}
                  onChange={e => updateRow(row.id, 'label', e.target.value)}
                  className="border border-gray-200 dark:border-gray-700
                             bg-white dark:bg-gray-900
                             text-gray-900 dark:text-gray-100
                             rounded-md px-2.5 py-1.5 text-sm
                             focus:outline-none focus:ring-2 focus:ring-blue-400 focus:dark:ring-blue-500 w-full"
                />

                <input
                  type="url"
                  placeholder="https://source.example.com"
                  value={row.source_url}
                  onChange={e => updateRow(row.id, 'source_url', e.target.value)}
                  className="border border-gray-200 dark:border-gray-700
                             bg-white dark:bg-gray-900
                             text-gray-900 dark:text-gray-100
                             rounded-md px-2.5 py-1.5 text-sm
                             focus:outline-none focus:ring-2 focus:ring-blue-400 focus:dark:ring-blue-500 w-full"
                />

                <input
                  type="url"
                  placeholder="https://target.example.com"
                  value={row.target_url}
                  onChange={e => updateRow(row.id, 'target_url', e.target.value)}
                  className="border border-gray-200 dark:border-gray-700
                             bg-white dark:bg-gray-900
                             text-gray-900 dark:text-gray-100
                             rounded-md px-2.5 py-1.5 text-sm
                             focus:outline-none focus:ring-2 focus:ring-blue-400 focus:dark:ring-blue-500 w-full"
                />

                <button
                  type="button"
                  onClick={() => removeRow(row.id)}
                  disabled={rows.length === 1}
                  className="flex items-center justify-center w-6 h-6 rounded
                             text-gray-300 hover:text-red-500 hover:bg-red-50
                             dark:text-gray-600 hover:dark:text-red-400 hover:dark:bg-red-900/20
                             disabled:opacity-20 transition-colors"
                  title="Remove row"
                >
                  <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                  </svg>
                </button>
              </div>
            ))}
          </div>

          {/* URL pairs Excel hint */}
          <div className="px-4 py-3 bg-gray-50 dark:bg-gray-800 border-t border-gray-100 dark:border-gray-800 text-xs text-gray-400 dark:text-gray-500">
            Excel format for bulk import:&nbsp;
            <code className="bg-gray-100 dark:bg-gray-800 dark:text-gray-200 px-1 rounded">
              label | source_url | target_url
            </code>
            &nbsp;— one row per comparison
          </div>
        </div>

        {/* ── Global Settings ── */}
        <div className="bg-white dark:bg-gray-900 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-800 p-6 space-y-5">
          <h3 className="font-semibold text-gray-700 dark:text-gray-200">Settings</h3>

          {/* Viewport */}
          <div>
            <label className="block text-sm font-semibold text-gray-700 dark:text-gray-200 mb-1">Viewport</label>
            <div className="flex gap-4">
              {(['desktop', 'mobile'] as const).map(v => (
                <label key={v} className="flex items-center gap-2 text-sm cursor-pointer text-gray-800 dark:text-gray-200">
                  <input
                    type="radio"
                    name="viewport"
                    value={v}
                    checked={viewport === v}
                    onChange={() => setViewport(v)}
                    className="accent-blue-600"
                  />
                  <span className="capitalize">{v}</span>
                  <span className="text-gray-400 dark:text-gray-500 text-xs">
                    {v === 'desktop' ? '(1920×1080)' : '(375×812)'}
                  </span>
                </label>
              ))}
            </div>
          </div>

          {/* Cross-language toggle */}
          <div>
            <label className="flex items-start gap-3 cursor-pointer select-none">
              <div className="relative mt-0.5 flex-shrink-0">
                <input
                  type="checkbox"
                  className="sr-only peer"
                  checked={crossLanguage}
                  onChange={e => setCrossLanguage(e.target.checked)}
                />
                <div className="w-10 h-5 bg-gray-200 dark:bg-gray-700 peer-checked:bg-blue-600 rounded-full transition-colors" />
                <div className="absolute top-0.5 left-0.5 w-4 h-4 bg-white rounded-full shadow transition-transform peer-checked:translate-x-5" />
              </div>
              <div>
                <div className="text-sm font-semibold text-gray-700 dark:text-gray-200">Cross-language comparison</div>
                <div className="text-xs text-gray-500 dark:text-gray-400 mt-0.5 leading-relaxed">
                  Enable when source and target are in different languages (e.g. English → Spanish, Chinese, etc.).
                  Content will be auto-translated before comparison so missing or changed sections surface correctly.
                </div>
              </div>
            </label>
          </div>

          {/* Navigation flow Excel */}
          <div>
            <label className="block text-sm font-semibold text-gray-700 dark:text-gray-200 mb-1">
              Navigation Flow
              <span className="ml-2 text-xs font-normal text-gray-400 dark:text-gray-500 bg-gray-100 dark:bg-gray-800 px-1.5 py-0.5 rounded">
                Optional · shared across all rows
              </span>
            </label>

            {!flowFile && (
              <div className="bg-blue-50 border border-blue-200 dark:bg-blue-900/20 dark:border-blue-800 rounded-lg px-4 py-3 text-xs text-blue-700 dark:text-blue-300 mb-2 leading-relaxed">
                <strong>Auto-crawl mode:</strong> Without a flow file the tool crawls every page of each source site
                (up to 30 pages) and compares each one against the target. Upload a flow only for authenticated
                or custom multi-step navigation.
              </div>
            )}

            <div
              className="border-2 border-dashed border-gray-300 dark:border-gray-700 rounded-lg p-5 text-center cursor-pointer
                         hover:border-blue-400 hover:dark:border-blue-500 transition-colors"
              onClick={() => flowRef.current?.click()}
            >
              {flowFile ? (
                <div>
                  <p className="text-green-600 dark:text-green-400 font-medium text-sm">{flowFile.name}</p>
                  <p className="text-gray-400 dark:text-gray-500 text-xs mt-1">
                    {(flowFile.size / 1024).toFixed(1)} KB &nbsp;·&nbsp;
                    <button
                      type="button"
                      className="text-red-400 hover:text-red-600 dark:text-red-400 hover:dark:text-red-300"
                      onClick={e => { e.stopPropagation(); setFlowFile(null) }}
                    >
                      Remove
                    </button>
                  </p>
                </div>
              ) : (
                <div>
                  <p className="text-gray-500 dark:text-gray-300 text-sm">Click to upload or drag &amp; drop</p>
                  <p className="text-gray-400 dark:text-gray-500 text-xs mt-1">.xlsx — multi-step navigation flow</p>
                </div>
              )}
            </div>
            <input
              ref={flowRef}
              type="file"
              accept=".xlsx,.xlsm"
              className="hidden"
              onChange={e => setFlowFile(e.target.files?.[0] ?? null)}
            />
            <p className="text-xs text-gray-400 dark:text-gray-500 mt-1">
              Need a template?{' '}
              <a
                href="/excel_templates/navigation_flow_template.xlsx"
                className="text-blue-500 dark:text-blue-400 hover:underline"
                download
              >
                Download example
              </a>
            </p>
          </div>
        </div>

        {/* ── Error ── */}
        {error && (
          <div className="bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg px-4 py-3 text-red-700 dark:text-red-300 text-sm">
            {error}
          </div>
        )}

        {/* ── Submit ── */}
        <button
          type="submit"
          disabled={loading || pairsLoading}
          className="w-full bg-blue-700 hover:bg-blue-800 disabled:opacity-50 text-white font-semibold py-3 rounded-xl transition-colors text-sm shadow-sm
                     dark:bg-blue-600 hover:dark:bg-blue-500"
        >
          {loading
            ? 'Starting comparisons…'
            : `Run ${validCount > 0 ? validCount : ''} Comparison${validCount === 1 ? '' : 's'}`}
        </button>
      </form>
    </div>
  )
}
