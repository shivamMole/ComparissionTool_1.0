import { useState } from 'react'
import type { PixelDiffResult } from '../types/report'

interface Props { pixelDiff?: PixelDiffResult }

type View = 'split' | 'source' | 'target' | 'diff'

export default function ScreenshotDiffPanel({ pixelDiff }: Props) {
  const [view, setView] = useState<View>('split')

  if (!pixelDiff) {
    return <p className="text-gray-400 italic text-sm py-4">No screenshots captured for this step.</p>
  }

  const pct = pixelDiff.diff_percentage
  const badgeClass = pct < 1 ? 'bg-green-100 text-green-800' : pct < 5 ? 'bg-yellow-100 text-yellow-800' : 'bg-red-100 text-red-800'

  return (
    <div>
      <div className="flex items-center gap-3 mb-3 flex-wrap">
        <span className={`inline-block px-2.5 py-0.5 rounded-full text-xs font-semibold ${badgeClass}`}>
          {pct.toFixed(3)}% pixel difference
        </span>
        <span className="text-xs text-gray-400">
          {pixelDiff.diff_pixels.toLocaleString()} / {pixelDiff.total_pixels.toLocaleString()} px
          &nbsp;·&nbsp; {pixelDiff.diff_regions.length} diff region(s)
        </span>

        <div className="ml-auto flex rounded-lg border border-gray-200 overflow-hidden text-xs">
          {(['split', 'source', 'diff', 'target'] as View[]).map(v => (
            <button
              key={v}
              onClick={() => setView(v)}
              className={`px-3 py-1.5 capitalize ${view === v ? 'bg-blue-600 text-white' : 'text-gray-600 hover:bg-gray-50'}`}
            >
              {v}
            </button>
          ))}
        </div>
      </div>

      {/* Progress bar */}
      <div className="bg-gray-200 rounded-full h-2 mb-4 overflow-hidden">
        <div
          className={`h-2 rounded-full ${pct < 1 ? 'bg-green-500' : pct < 5 ? 'bg-yellow-400' : 'bg-red-500'}`}
          style={{ width: `${Math.min(pct * 10, 100)}%` }}
        />
      </div>

      {view === 'split' && (
        <div className="grid grid-cols-3 gap-3">
          <ScreenBox label="Source" src={`/api/screenshots?path=${encodeURIComponent(pixelDiff.source_path)}`} />
          <ScreenBox label="Diff Overlay" src={`/api/screenshots?path=${encodeURIComponent(pixelDiff.diff_path)}`} />
          <ScreenBox label="Target" src={`/api/screenshots?path=${encodeURIComponent(pixelDiff.target_path)}`} />
        </div>
      )}
      {view === 'source' && <ScreenBox label="Source" src={`/api/screenshots?path=${encodeURIComponent(pixelDiff.source_path)}`} full />}
      {view === 'target' && <ScreenBox label="Target" src={`/api/screenshots?path=${encodeURIComponent(pixelDiff.target_path)}`} full />}
      {view === 'diff'   && <ScreenBox label="Diff Overlay" src={`/api/screenshots?path=${encodeURIComponent(pixelDiff.diff_path)}`} full />}
    </div>
  )
}

function ScreenBox({ label, src, full }: { label: string; src: string; full?: boolean }) {
  return (
    <div className={full ? 'max-w-4xl mx-auto' : ''}>
      <p className="text-xs font-semibold uppercase tracking-wide text-gray-400 mb-1">{label}</p>
      <img src={src} alt={label} className="w-full rounded border border-gray-200" />
    </div>
  )
}
