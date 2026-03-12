import { useState } from 'react'
import type { StyleDiffResult, StylePropertyDiff } from '../types/report'

interface Props { styleDiff?: StyleDiffResult }

function DiffRows({ rows }: { rows: StylePropertyDiff[] }) {
  if (rows.length === 0) return <p className="text-green-600 text-sm py-2">None detected.</p>
  return (
    <div className="overflow-x-auto">
      <table className="w-full text-sm border-collapse">
        <thead>
          <tr className="bg-gray-50">
            <th className="text-left px-3 py-2 font-semibold text-gray-600">Selector</th>
            <th className="text-left px-3 py-2 font-semibold text-gray-600">Property</th>
            <th className="text-left px-3 py-2 font-semibold text-gray-600">Source Value</th>
            <th className="text-left px-3 py-2 font-semibold text-gray-600">Target Value</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((d, i) => (
            <tr key={i} className="border-b border-gray-100 bg-yellow-50/50 hover:bg-yellow-50">
              <td className="px-3 py-2 font-mono text-xs text-gray-600 max-w-xs truncate">{d.selector}</td>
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

type StyleGroup = 'all' | 'color' | 'typography' | 'spacing' | 'border' | 'layout' | 'effect'

const GROUPS: { id: StyleGroup; label: string }[] = [
  { id: 'all', label: 'All' },
  { id: 'color', label: 'Colors' },
  { id: 'typography', label: 'Typography' },
  { id: 'spacing', label: 'Spacing' },
  { id: 'border', label: 'Borders' },
  { id: 'layout', label: 'Layout' },
  { id: 'effect', label: 'Effects' },
]

export default function StyleDiffTable({ styleDiff }: Props) {
  const [group, setGroup] = useState<StyleGroup>('all')

  if (!styleDiff) return <p className="text-gray-400 italic text-sm">No style data.</p>
  if (styleDiff.diffs.length === 0) return <p className="text-green-600 text-sm">No CSS style differences detected.</p>

  function getRows(g: StyleGroup): StylePropertyDiff[] {
    if (!styleDiff) return []
    switch (g) {
      case 'color': return styleDiff.color_diffs ?? []
      case 'typography': return styleDiff.typography_diffs ?? []
      case 'spacing': return styleDiff.spacing_diffs ?? []
      case 'border': return styleDiff.border_diffs ?? []
      case 'layout': return styleDiff.layout_diffs ?? []
      case 'effect': return styleDiff.effect_diffs ?? []
      default: return styleDiff.diffs
    }
  }

  return (
    <div>
      <div className="flex gap-1 flex-wrap mb-3">
        {GROUPS.map(g => {
          const cnt = getRows(g.id).length
          const active = group === g.id
          return (
            <button
              key={g.id}
              onClick={() => setGroup(g.id)}
              className={`px-3 py-1 text-xs font-medium rounded-full transition-colors border ${
                active
                  ? 'bg-blue-600 text-white border-blue-600'
                  : 'bg-white text-gray-600 border-gray-200 hover:border-blue-300'
              }`}
            >
              {g.label}
              {g.id !== 'all' && (
                <span className={`ml-1 ${active ? 'opacity-80' : cnt > 0 ? 'text-yellow-600' : 'text-gray-400'}`}>
                  ({cnt})
                </span>
              )}
            </button>
          )
        })}
      </div>
      <DiffRows rows={getRows(group)} />
    </div>
  )
}
