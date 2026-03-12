import type { TextDiffResult } from '../types/report'

interface Props { textDiff?: TextDiffResult }

export default function ContentDiffTable({ textDiff }: Props) {
  if (!textDiff)
    return (
      <p className="text-gray-400 dark:text-gray-500 italic text-sm">
        No content data.
      </p>
    )

  const hasDiffs =
    textDiff.added.length +
      textDiff.removed.length +
      textDiff.changed.length >
    0

  if (!hasDiffs)
    return (
      <p className="text-green-600 dark:text-green-400 text-sm">
        No text content differences detected.
      </p>
    )

  return (
    <div className="overflow-x-auto">
      <table className="w-full text-sm border-collapse">
        <thead>
          <tr className="bg-gray-50 dark:bg-gray-800">
            <th className="text-left px-3 py-2 font-semibold text-gray-600 dark:text-gray-300 w-24">
              Type
            </th>
            <th className="text-left px-3 py-2 font-semibold text-gray-600 dark:text-gray-300">
              Source Text
            </th>
            <th className="text-left px-3 py-2 font-semibold text-gray-600 dark:text-gray-300">
              Target Text
            </th>
          </tr>
        </thead>

        <tbody>
          {/* Removed */}
          {textDiff.removed.map((t, i) => (
            <tr
              key={`rem-${i}`}
              className="bg-red-50 dark:bg-red-900/20 border-b border-red-100 dark:border-red-800"
            >
              <td className="px-3 py-2">
                <span className="badge-pill bg-red-100 dark:bg-red-900/40 text-red-700 dark:text-red-300 text-xs px-2 py-0.5 rounded-full">
                  Removed
                </span>
              </td>
              <td className="px-3 py-2 text-gray-700 dark:text-gray-200">
                {t}
              </td>
              <td className="px-3 py-2 text-gray-300 dark:text-gray-600">
                —
              </td>
            </tr>
          ))}

          {/* Added */}
          {textDiff.added.map((t, i) => (
            <tr
              key={`add-${i}`}
              className="bg-green-50 dark:bg-green-900/20 border-b border-green-100 dark:border-green-800"
            >
              <td className="px-3 py-2">
                <span className="text-xs px-2 py-0.5 rounded-full bg-green-100 dark:bg-green-900/30 text-green-700 dark:text-green-300">
                  Added
                </span>
              </td>
              <td className="px-3 py-2 text-gray-300 dark:text-gray-600">
                —
              </td>
              <td className="px-3 py-2 text-gray-700 dark:text-gray-200">
                {t}
              </td>
            </tr>
          ))}

          {/* Changed */}
          {textDiff.changed.map((c, i) => (
            <tr
              key={`chg-${i}`}
              className="bg-yellow-50 dark:bg-yellow-900/20 border-b border-yellow-100 dark:border-yellow-800"
            >
              <td className="px-3 py-2">
                <span className="text-xs px-2 py-0.5 rounded-full bg-yellow-100 dark:bg-yellow-900/30 text-yellow-700 dark:text-yellow-300">
                  Changed
                </span>
              </td>
              <td className="px-3 py-2 text-gray-700 dark:text-gray-200">
                {c.source}
              </td>
              <td className="px-3 py-2 text-gray-700 dark:text-gray-200">
                {c.target}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}