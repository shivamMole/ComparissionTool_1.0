import type { HeadingDiffResult } from '../types/report'

interface Props { headingDiff?: HeadingDiffResult }

export default function HeadingDiffTable({ headingDiff }: Props) {
  if (!headingDiff) return <p className="text-gray-400 italic text-sm">No heading data.</p>
  const total = headingDiff.added.length + headingDiff.removed.length + headingDiff.changed.length
  if (total === 0) return <p className="text-green-600 text-sm">No heading differences detected.</p>

  return (
    <div className="overflow-x-auto">
      <table className="w-full text-sm border-collapse">
        <thead>
          <tr className="bg-gray-50">
            <th className="text-left px-3 py-2 font-semibold text-gray-600">Change</th>
            <th className="text-left px-3 py-2 font-semibold text-gray-600">Level</th>
            <th className="text-left px-3 py-2 font-semibold text-gray-600">Source Text</th>
            <th className="text-left px-3 py-2 font-semibold text-gray-600">Target Text</th>
          </tr>
        </thead>
        <tbody>
          {headingDiff.removed.map((h, i) => (
            <tr key={`rem-${i}`} className="border-b border-gray-100 bg-red-50/50 hover:bg-red-50">
              <td className="px-3 py-2"><span className="text-xs bg-red-100 text-red-700 rounded-full px-2 py-0.5 font-medium">Removed</span></td>
              <td className="px-3 py-2 font-mono text-xs text-gray-600">{h.level}</td>
              <td className="px-3 py-2 text-red-700">{h.text}</td>
              <td className="px-3 py-2 text-gray-300">—</td>
            </tr>
          ))}
          {headingDiff.added.map((h, i) => (
            <tr key={`add-${i}`} className="border-b border-gray-100 bg-green-50/50 hover:bg-green-50">
              <td className="px-3 py-2"><span className="text-xs bg-green-100 text-green-700 rounded-full px-2 py-0.5 font-medium">Added</span></td>
              <td className="px-3 py-2 font-mono text-xs text-gray-600">{h.level}</td>
              <td className="px-3 py-2 text-gray-300">—</td>
              <td className="px-3 py-2 text-green-700">{h.text}</td>
            </tr>
          ))}
          {headingDiff.changed.map((h, i) => (
            <tr key={`chg-${i}`} className="border-b border-gray-100 bg-yellow-50/50 hover:bg-yellow-50">
              <td className="px-3 py-2"><span className="text-xs bg-yellow-100 text-yellow-700 rounded-full px-2 py-0.5 font-medium">Changed</span></td>
              <td className="px-3 py-2 font-mono text-xs text-gray-600">{h.level}</td>
              <td className="px-3 py-2 text-red-600 line-through text-xs">{h.source_text}</td>
              <td className="px-3 py-2 text-green-700 text-xs">{h.target_text}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
