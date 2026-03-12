import type { MetaDiffResult } from '../types/report'

interface Props { metaDiff?: MetaDiffResult }

export default function MetaDiffTable({ metaDiff }: Props) {
  if (!metaDiff) return <p className="text-gray-400 italic text-sm">No meta/SEO data.</p>

  const titleChanged = metaDiff.source_title !== metaDiff.target_title
  const hasDiffs = titleChanged || metaDiff.diffs.length > 0

  if (!hasDiffs) return <p className="text-green-600 text-sm">No meta/SEO differences detected.</p>

  return (
    <div className="space-y-4">
      {titleChanged && (
        <div>
          <h4 className="text-sm font-semibold text-gray-700 mb-2">Page Title</h4>
          <div className="overflow-x-auto">
            <table className="w-full text-sm border-collapse">
              <thead>
                <tr className="bg-gray-50">
                  <th className="text-left px-3 py-2 font-semibold text-gray-600">Source Title</th>
                  <th className="text-left px-3 py-2 font-semibold text-gray-600">Target Title</th>
                </tr>
              </thead>
              <tbody>
                <tr className="border-b border-gray-100 bg-yellow-50/50">
                  <td className="px-3 py-2 text-red-600">{metaDiff.source_title || <em className="text-gray-400">(empty)</em>}</td>
                  <td className="px-3 py-2 text-green-700">{metaDiff.target_title || <em className="text-gray-400">(empty)</em>}</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      )}

      {metaDiff.diffs.length > 0 && (
        <div>
          <h4 className="text-sm font-semibold text-gray-700 mb-2">Meta Tag Changes</h4>
          <div className="overflow-x-auto">
            <table className="w-full text-sm border-collapse">
              <thead>
                <tr className="bg-gray-50">
                  <th className="text-left px-3 py-2 font-semibold text-gray-600">Field</th>
                  <th className="text-left px-3 py-2 font-semibold text-gray-600">Source Value</th>
                  <th className="text-left px-3 py-2 font-semibold text-gray-600">Target Value</th>
                </tr>
              </thead>
              <tbody>
                {metaDiff.diffs.map((d, i) => (
                  <tr key={i} className="border-b border-gray-100 bg-yellow-50/50 hover:bg-yellow-50">
                    <td className="px-3 py-2 font-mono text-xs text-blue-700">{d.field}</td>
                    <td className="px-3 py-2 text-red-600 text-xs italic">{d.source_value || <em className="text-gray-300">(missing)</em>}</td>
                    <td className="px-3 py-2 text-green-700 text-xs italic">{d.target_value || <em className="text-gray-300">(missing)</em>}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  )
}
