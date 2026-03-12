import type { FormDiffResult } from '../types/report'

interface Props { formDiff?: FormDiffResult }

function changeBadge(change: string) {
  if (change === 'removed') {
    return (
      <span className="text-xs rounded-full px-2 py-0.5 font-medium
                       bg-red-100 text-red-700
                       dark:bg-red-900/40 dark:text-red-300 dark:border dark:border-red-800">
        Removed
      </span>
    )
  }
  if (change === 'added') {
    return (
      <span className="text-xs rounded-full px-2 py-0.5 font-medium
                       bg-green-100 text-green-700
                       dark:bg-green-900/30 dark:text-green-300 dark:border dark:border-green-800">
        Added
      </span>
    )
  }
  return (
    <span className="text-xs rounded-full px-2 py-0.5 font-medium
                     bg-yellow-100 text-yellow-700
                     dark:bg-yellow-900/20 dark:text-yellow-300 dark:border dark:border-yellow-800">
      {change.replace('_', ' ')}
    </span>
  )
}

function rowClass(change: string) {
  const base = 'border-b border-gray-100 dark:border-gray-800'
  if (change === 'removed') {
    return `${base} bg-red-50/50 hover:bg-red-50 dark:bg-red-900/20 hover:dark:bg-red-900/30`
  }
  if (change === 'added') {
    return `${base} bg-green-50/50 hover:bg-green-50 dark:bg-green-900/20 hover:dark:bg-green-900/30`
  }
  return `${base} bg-yellow-50/50 hover:bg-yellow-50 dark:bg-yellow-900/10 hover:dark:bg-yellow-900/20`
}

export default function FormDiffTable({ formDiff }: Props) {
  if (!formDiff) {
    return <p className="text-gray-400 dark:text-gray-500 italic text-sm">No form data.</p>
  }

  if (formDiff.diffs.length === 0) {
    return (
      <p className="text-green-600 dark:text-green-400 text-sm">
        No form differences detected. (Source: {formDiff.source_field_count} fields, Target: {formDiff.target_field_count} fields)
      </p>
    )
  }

  return (
    <div className="space-y-3">
      <p className="text-xs text-gray-500 dark:text-gray-400">
        Source: <strong className="text-gray-700 dark:text-gray-200">{formDiff.source_field_count}</strong> fields &nbsp;|&nbsp;
        Target: <strong className="text-gray-700 dark:text-gray-200">{formDiff.target_field_count}</strong> fields
      </p>

      <div className="overflow-x-auto">
        <table className="w-full text-sm border-collapse">
          <thead>
            <tr className="bg-gray-50 dark:bg-gray-800">
              <th className="text-left px-3 py-2 font-semibold text-gray-600 dark:text-gray-300">Change</th>
              <th className="text-left px-3 py-2 font-semibold text-gray-600 dark:text-gray-300">Type</th>
              <th className="text-left px-3 py-2 font-semibold text-gray-600 dark:text-gray-300">Field Name</th>
              <th className="text-left px-3 py-2 font-semibold text-gray-600 dark:text-gray-300">Source Value</th>
              <th className="text-left px-3 py-2 font-semibold text-gray-600 dark:text-gray-300">Target Value</th>
            </tr>
          </thead>
          <tbody>
            {formDiff.diffs.map((d, i) => (
              <tr key={i} className={rowClass(d.change)}>
                <td className="px-3 py-2">{changeBadge(d.change)}</td>

                <td className="px-3 py-2 font-mono text-xs text-blue-700 dark:text-blue-300">
                  {d.field_type}
                </td>

                <td className="px-3 py-2 text-xs text-gray-700 dark:text-gray-200">
                  {d.name}
                </td>

                <td className="px-3 py-2 text-xs text-red-600 dark:text-red-400">
                  {d.source_value || <em className="text-gray-300 dark:text-gray-600">—</em>}
                </td>

                <td className="px-3 py-2 text-xs text-green-700 dark:text-green-400">
                  {d.target_value || <em className="text-gray-300 dark:text-gray-600">—</em>}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}