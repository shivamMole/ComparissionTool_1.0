import type { ImageDiffResult } from '../types/report'

interface Props { imageDiff?: ImageDiffResult }

export default function ImageDiffTable({ imageDiff }: Props) {
  if (!imageDiff) return <p className="text-gray-400 italic text-sm">No image data.</p>
  const hasDiffs = imageDiff.missing_in_target.length + imageDiff.extra_in_target.length + imageDiff.alt_changed.length > 0
  if (!hasDiffs) return (
    <p className="text-green-600 text-sm">
      No image differences detected. ({imageDiff.source_count} images on both sides)
    </p>
  )

  return (
    <div className="space-y-3">
      <p className="text-xs text-gray-500">
        Source: <strong>{imageDiff.source_count}</strong> images &nbsp;|&nbsp; Target: <strong>{imageDiff.target_count}</strong> images
      </p>
      <div className="overflow-x-auto">
        <table className="w-full text-sm border-collapse">
          <thead>
            <tr className="bg-gray-50">
              <th className="text-left px-3 py-2 font-semibold text-gray-600">Change</th>
              <th className="text-left px-3 py-2 font-semibold text-gray-600">Image (src)</th>
              <th className="text-left px-3 py-2 font-semibold text-gray-600">Source Alt</th>
              <th className="text-left px-3 py-2 font-semibold text-gray-600">Target Alt</th>
            </tr>
          </thead>
          <tbody>
            {imageDiff.missing_in_target.map((img, i) => (
              <tr key={`miss-${i}`} className="border-b border-gray-100 bg-red-50/50 hover:bg-red-50">
                <td className="px-3 py-2"><span className="text-xs bg-red-100 text-red-700 rounded-full px-2 py-0.5 font-medium">Missing</span></td>
                <td className="px-3 py-2 font-mono text-xs text-gray-600 max-w-xs truncate">{img.src}</td>
                <td className="px-3 py-2 text-xs text-gray-600">{img.alt || <em className="text-gray-300">(none)</em>}</td>
                <td className="px-3 py-2 text-gray-300">—</td>
              </tr>
            ))}
            {imageDiff.extra_in_target.map((img, i) => (
              <tr key={`extra-${i}`} className="border-b border-gray-100 bg-green-50/50 hover:bg-green-50">
                <td className="px-3 py-2"><span className="text-xs bg-green-100 text-green-700 rounded-full px-2 py-0.5 font-medium">New</span></td>
                <td className="px-3 py-2 font-mono text-xs text-gray-600 max-w-xs truncate">{img.src}</td>
                <td className="px-3 py-2 text-gray-300">—</td>
                <td className="px-3 py-2 text-xs text-gray-600">{img.alt || <em className="text-gray-300">(none)</em>}</td>
              </tr>
            ))}
            {imageDiff.alt_changed.map((d, i) => (
              <tr key={`alt-${i}`} className="border-b border-gray-100 bg-yellow-50/50 hover:bg-yellow-50">
                <td className="px-3 py-2"><span className="text-xs bg-yellow-100 text-yellow-700 rounded-full px-2 py-0.5 font-medium">Alt Changed</span></td>
                <td className="px-3 py-2 font-mono text-xs text-gray-600 max-w-xs truncate">{d.src}</td>
                <td className="px-3 py-2 text-xs text-red-600">{d.source_alt}</td>
                <td className="px-3 py-2 text-xs text-green-700">{d.target_alt}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
