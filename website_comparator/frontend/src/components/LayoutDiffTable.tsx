import type { LayoutDiffResult } from '../types/report'

interface Props { layoutDiff?: LayoutDiffResult }

export default function LayoutDiffTable({ layoutDiff }: Props) {
  if (!layoutDiff) return <p className="text-gray-400 italic text-sm">No layout data.</p>

  const hasAny = layoutDiff.position_diffs.length + layoutDiff.missing_in_target.length + layoutDiff.missing_in_source.length > 0
  if (!hasAny) return <p className="text-green-600 text-sm">No layout differences detected.</p>

  return (
    <div className="space-y-4">
      {layoutDiff.position_diffs.length > 0 && (
        <div className="overflow-x-auto">
          <table className="w-full text-sm border-collapse">
            <thead>
              <tr className="bg-gray-50">
                <th className="text-left px-3 py-2 font-semibold text-gray-600">Element</th>
                <th className="text-right px-3 py-2 font-semibold text-gray-600">ΔX</th>
                <th className="text-right px-3 py-2 font-semibold text-gray-600">ΔY</th>
                <th className="text-right px-3 py-2 font-semibold text-gray-600">ΔWidth</th>
                <th className="text-right px-3 py-2 font-semibold text-gray-600">ΔHeight</th>
              </tr>
            </thead>
            <tbody>
              {layoutDiff.position_diffs.map((d, i) => (
                <tr key={i} className="border-b border-gray-100 hover:bg-gray-50">
                  <td className="px-3 py-2 font-mono text-xs text-gray-600 max-w-xs truncate">{d.selector}</td>
                  <td className="px-3 py-2 text-right text-orange-600">{d.dx}px</td>
                  <td className="px-3 py-2 text-right text-orange-600">{d.dy}px</td>
                  <td className="px-3 py-2 text-right text-orange-600">{d.dw}px</td>
                  <td className="px-3 py-2 text-right text-orange-600">{d.dh}px</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {layoutDiff.missing_in_target.length > 0 && (
        <div className="bg-red-50 rounded-lg px-4 py-3">
          <p className="text-xs font-semibold text-red-700 mb-1">Missing in target ({layoutDiff.missing_in_target.length})</p>
          <div className="flex flex-wrap gap-1">
            {layoutDiff.missing_in_target.map((s, i) => (
              <code key={i} className="text-xs bg-red-100 text-red-700 px-1.5 py-0.5 rounded">{s}</code>
            ))}
          </div>
        </div>
      )}

      {layoutDiff.missing_in_source.length > 0 && (
        <div className="bg-green-50 rounded-lg px-4 py-3">
          <p className="text-xs font-semibold text-green-700 mb-1">New in target ({layoutDiff.missing_in_source.length})</p>
          <div className="flex flex-wrap gap-1">
            {layoutDiff.missing_in_source.map((s, i) => (
              <code key={i} className="text-xs bg-green-100 text-green-700 px-1.5 py-0.5 rounded">{s}</code>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
