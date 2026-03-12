import type { IconDiffResult } from '../types/report'

interface Props { iconDiff?: IconDiffResult }

export default function IconDiffTable({ iconDiff }: Props) {
  if (!iconDiff) return <p className="text-gray-400 italic text-sm">No icon data.</p>
  const hasDiffs = iconDiff.missing_in_target.length + iconDiff.extra_in_target.length > 0
  if (!hasDiffs) return (
    <p className="text-green-600 text-sm">
      No icon differences detected. ({iconDiff.source_count} icons on both sides)
    </p>
  )

  return (
    <div className="space-y-3">
      <p className="text-xs text-gray-500">
        Source: <strong>{iconDiff.source_count}</strong> icons &nbsp;|&nbsp; Target: <strong>{iconDiff.target_count}</strong> icons
      </p>
      <div className="overflow-x-auto">
        <table className="w-full text-sm border-collapse">
          <thead>
            <tr className="bg-gray-50">
              <th className="text-left px-3 py-2 font-semibold text-gray-600">Change</th>
              <th className="text-left px-3 py-2 font-semibold text-gray-600">Icon Type</th>
              <th className="text-left px-3 py-2 font-semibold text-gray-600">Identifier</th>
              <th className="text-left px-3 py-2 font-semibold text-gray-600">ARIA Label</th>
            </tr>
          </thead>
          <tbody>
            {iconDiff.missing_in_target.map((icon, i) => (
              <tr key={`miss-${i}`} className="border-b border-gray-100 bg-red-50/50 hover:bg-red-50">
                <td className="px-3 py-2"><span className="text-xs bg-red-100 text-red-700 rounded-full px-2 py-0.5 font-medium">Missing</span></td>
                <td className="px-3 py-2 text-xs text-gray-600">{icon.type}</td>
                <td className="px-3 py-2 font-mono text-xs text-blue-700 max-w-xs truncate">{icon.identifier || '—'}</td>
                <td className="px-3 py-2 text-xs text-gray-600">{icon.aria_label || <em className="text-gray-300">none</em>}</td>
              </tr>
            ))}
            {iconDiff.extra_in_target.map((icon, i) => (
              <tr key={`extra-${i}`} className="border-b border-gray-100 bg-green-50/50 hover:bg-green-50">
                <td className="px-3 py-2"><span className="text-xs bg-green-100 text-green-700 rounded-full px-2 py-0.5 font-medium">New</span></td>
                <td className="px-3 py-2 text-xs text-gray-600">{icon.type}</td>
                <td className="px-3 py-2 font-mono text-xs text-blue-700 max-w-xs truncate">{icon.identifier || '—'}</td>
                <td className="px-3 py-2 text-xs text-gray-600">{icon.aria_label || <em className="text-gray-300">none</em>}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
