import type { TypographyDiffResult } from '../types/report'

interface Props { typographyDiff?: TypographyDiffResult }

export default function TypographyDiffTable({ typographyDiff }: Props) {
  if (!typographyDiff) return <p className="text-gray-400 italic text-sm">No typography data.</p>
  if (typographyDiff.diffs.length === 0) return <p className="text-green-600 text-sm">No typography differences detected.</p>

  return (
    <div className="overflow-x-auto">
      <table className="w-full text-sm border-collapse">
        <thead>
          <tr className="bg-gray-50">
            <th className="text-left px-3 py-2 font-semibold text-gray-600">Element</th>
            <th className="text-left px-3 py-2 font-semibold text-gray-600">Property</th>
            <th className="text-left px-3 py-2 font-semibold text-gray-600">Source Value</th>
            <th className="text-left px-3 py-2 font-semibold text-gray-600">Target Value</th>
          </tr>
        </thead>
        <tbody>
          {typographyDiff.diffs.map((d, i) => (
            <tr key={i} className="border-b border-gray-100 bg-yellow-50/50 hover:bg-yellow-50">
              <td className="px-3 py-2 font-mono text-xs text-gray-700">{d.element}</td>
              <td className="px-3 py-2 font-mono text-xs text-blue-700">{d.property}</td>
              <td className="px-3 py-2 text-red-600 font-mono text-xs">{d.source_value || <em className="text-gray-300">empty</em>}</td>
              <td className="px-3 py-2 text-green-700 font-mono text-xs">{d.target_value || <em className="text-gray-300">empty</em>}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
