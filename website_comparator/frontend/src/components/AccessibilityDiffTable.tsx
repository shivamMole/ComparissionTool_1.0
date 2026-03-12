import type { AccessibilityDiffResult } from '../types/report'

interface Props { accessibilityDiff?: AccessibilityDiffResult }

function issueBadge(issue: string) {
  const base =
    'text-xs rounded-full px-2 py-0.5 font-medium border'

  if (issue.includes('removed')) {
    return (
      <span
        className={`${base}
          bg-red-100 text-red-700 border-red-200
          dark:bg-red-900/40 dark:text-red-300 dark:border-red-800`}
      >
        {issue.replace(/_/g, ' ')}
      </span>
    )
  }

  if (issue.includes('added')) {
    return (
      <span
        className={`${base}
          bg-green-100 text-green-700 border-green-200
          dark:bg-green-900/30 dark:text-green-300 dark:border-green-800`}
      >
        {issue.replace(/_/g, ' ')}
      </span>
    )
  }

  return (
    <span
      className={`${base}
        bg-yellow-100 text-yellow-700 border-yellow-200
        dark:bg-yellow-900/20 dark:text-yellow-300 dark:border-yellow-800`}
    >
      {issue.replace(/_/g, ' ')}
    </span>
  )
}

function rowClass(issue: string) {
  const base = 'border-b border-gray-100 dark:border-gray-800'
  if (issue.includes('removed')) {
    return `${base} bg-red-50/50 hover:bg-red-50 dark:bg-red-900/20 hover:dark:bg-red-900/30`
  }
  if (issue.includes('added')) {
    return `${base} bg-green-50/50 hover:bg-green-50 dark:bg-green-900/20 hover:dark:bg-green-900/30`
  }
  return `${base} bg-yellow-50/50 hover:bg-yellow-50 dark:bg-yellow-900/10 hover:dark:bg-yellow-900/20`
}

export default function AccessibilityDiffTable({ accessibilityDiff }: Props) {
  if (!accessibilityDiff) {
    return <p className="text-gray-400 dark:text-gray-500 italic text-sm">No accessibility data.</p>
  }

  const altImproved =
    accessibilityDiff.target_missing_alts < accessibilityDiff.source_missing_alts
  const altRegression =
    accessibilityDiff.target_missing_alts > accessibilityDiff.source_missing_alts

  return (
    <div className="space-y-4">
      <div className="flex items-center gap-3 text-sm">
        <span className="text-gray-600 dark:text-gray-300">Images missing alt text:</span>
        <span className="font-semibold text-gray-900 dark:text-gray-100">
          Source: {accessibilityDiff.source_missing_alts}
        </span>
        <span className="text-gray-400 dark:text-gray-500">→</span>
        <span
          className={`font-semibold ${
            altImproved
              ? 'text-green-600 dark:text-green-400'
              : altRegression
              ? 'text-red-600 dark:text-red-400'
              : 'text-gray-700 dark:text-gray-200'
          }`}
        >
          Target: {accessibilityDiff.target_missing_alts}
        </span>
        {altImproved && (
          <span className="text-xs bg-green-100 text-green-700 rounded-full px-2 py-0.5 font-medium border border-green-200 dark:bg-green-900/30 dark:text-green-300 dark:border-green-800">
            Improved
          </span>
        )}
        {altRegression && (
          <span className="text-xs bg-red-100 text-red-700 rounded-full px-2 py-0.5 font-medium border border-red-200 dark:bg-red-900/40 dark:text-red-300 dark:border-red-800">
            Regression
          </span>
        )}
      </div>

      {accessibilityDiff.diffs.length === 0 ? (
        <p className="text-green-600 dark:text-green-400 text-sm">
          No accessibility attribute differences detected.
        </p>
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full text-sm border-collapse">
            <thead>
              <tr className="bg-gray-50 dark:bg-gray-800">
                <th className="text-left px-3 py-2 font-semibold text-gray-600 dark:text-gray-300">
                  Issue
                </th>
                <th className="text-left px-3 py-2 font-semibold text-gray-600 dark:text-gray-300">
                  Element
                </th>
                <th className="text-left px-3 py-2 font-semibold text-gray-600 dark:text-gray-300">
                  Source
                </th>
                <th className="text-left px-3 py-2 font-semibold text-gray-600 dark:text-gray-300">
                  Target
                </th>
              </tr>
            </thead>
            <tbody>
              {accessibilityDiff.diffs.map((d, i) => (
                <tr key={i} className={rowClass(d.issue)}>
                  <td className="px-3 py-2">{issueBadge(d.issue)}</td>
                  <td className="px-3 py-2 font-mono text-xs text-gray-700 dark:text-gray-200 max-w-xs truncate">
                    {d.element}
                  </td>
                  <td className="px-3 py-2 text-xs text-red-600 dark:text-red-400 italic">
                    {d.source_value}
                  </td>
                  <td className="px-3 py-2 text-xs text-green-700 dark:text-green-400 italic">
                    {d.target_value}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}