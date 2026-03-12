import type { LinkDiffResult } from '../types/report'

interface Props { linkDiff?: LinkDiffResult }

export default function LinkDiffTable({ linkDiff }: Props) {
  if (!linkDiff) return <p className="text-gray-400 italic text-sm">No link data.</p>

  const hasAny = linkDiff.missing_in_target.length + linkDiff.extra_in_target.length > 0
  if (!hasAny) return <p className="text-green-600 text-sm">No link differences detected.</p>

  return (
    <div className="overflow-x-auto">
      <table className="w-full text-sm border-collapse">
        <thead>
          <tr className="bg-gray-50">
            <th className="text-left px-3 py-2 font-semibold text-gray-600 w-28">Type</th>
            <th className="text-left px-3 py-2 font-semibold text-gray-600">URL</th>
          </tr>
        </thead>
        <tbody>
          {linkDiff.missing_in_target.map((url, i) => (
            <tr key={`m-${i}`} className="border-b border-gray-100 bg-red-50">
              <td className="px-3 py-2"><span className="text-xs px-2 py-0.5 rounded-full bg-red-100 text-red-700">Missing</span></td>
              <td className="px-3 py-2 font-mono text-xs text-gray-600 break-all">{url}</td>
            </tr>
          ))}
          {linkDiff.extra_in_target.map((url, i) => (
            <tr key={`e-${i}`} className="border-b border-gray-100 bg-green-50">
              <td className="px-3 py-2"><span className="text-xs px-2 py-0.5 rounded-full bg-green-100 text-green-700">New</span></td>
              <td className="px-3 py-2 font-mono text-xs text-gray-600 break-all">{url}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
