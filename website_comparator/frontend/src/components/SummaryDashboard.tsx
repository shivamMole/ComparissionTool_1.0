import type { ComparisonSummary } from '../types/report'

interface Props { summary: ComparisonSummary; sourceUrl: string; targetUrl: string }

function scoreColor(score: number) {
  if (score >= 90) return 'text-green-600'
  if (score >= 70) return 'text-yellow-600'
  return 'text-red-600'
}

function pctColor(pct: number) {
  if (pct < 1) return 'text-green-600'
  if (pct < 5) return 'text-yellow-600'
  return 'text-red-600'
}

function zeroGreen(n: number) { return n === 0 ? 'text-green-600' : 'text-red-600' }
function zeroGreenWarn(n: number, warnThreshold = 10) {
  if (n === 0) return 'text-green-600'
  if (n < warnThreshold) return 'text-yellow-600'
  return 'text-red-600'
}

function Card({ value, label, valueClass }: { value: string | number; label: string; valueClass?: string }) {
  return (
    <div className="bg-white rounded-xl border border-gray-100 shadow-sm p-4 text-center">
      <div className={`text-2xl font-bold ${valueClass ?? 'text-gray-800'}`}>{value}</div>
      <div className="text-xs text-gray-500 mt-1 leading-tight">{label}</div>
    </div>
  )
}

export default function SummaryDashboard({ summary: s, sourceUrl, targetUrl }: Props) {
  return (
    <div className="mb-6">
      <div className="bg-white rounded-xl border border-gray-100 shadow-sm p-5 mb-4">
        <p className="text-sm text-gray-600">
          <span className="font-semibold text-gray-800">Source:</span> {sourceUrl}
          <span className="mx-3 text-gray-300">→</span>
          <span className="font-semibold text-gray-800">Target:</span> {targetUrl}
        </p>
      </div>

      <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 xl:grid-cols-7 gap-3">
        <Card value={s.overall_score.toFixed(1)} label="Overall Score / 100" valueClass={scoreColor(s.overall_score)} />
        <Card value={`${s.avg_pixel_diff_pct.toFixed(2)}%`} label="Avg Pixel Diff" valueClass={pctColor(s.avg_pixel_diff_pct)} />
        <Card
          value={`${s.screenshots_with_pixel_diff}/${s.total_screenshots}`}
          label="Pages With Diff"
          valueClass={s.screenshots_with_pixel_diff === 0 ? 'text-green-600' : 'text-yellow-600'}
        />
        <Card
          value={s.total_text_blocks_added + s.total_text_blocks_removed}
          label="Text Diffs"
          valueClass={s.total_text_blocks_added + s.total_text_blocks_removed === 0 ? 'text-green-600' : 'text-yellow-600'}
        />
        <Card value={s.total_layout_diffs} label="Layout Diffs" valueClass={zeroGreenWarn(s.total_layout_diffs)} />
        <Card value={s.total_style_diffs} label="Style Diffs" valueClass={zeroGreenWarn(s.total_style_diffs, 20)} />
        <Card value={s.total_link_diffs} label="Link Diffs" valueClass={zeroGreen(s.total_link_diffs)} />
        <Card value={s.total_meta_diffs} label="Meta / SEO Diffs" valueClass={zeroGreenWarn(s.total_meta_diffs, 5)} />
        <Card value={s.total_heading_diffs} label="Heading Diffs" valueClass={zeroGreenWarn(s.total_heading_diffs, 5)} />
        <Card value={s.total_image_diffs} label="Image Diffs" valueClass={zeroGreenWarn(s.total_image_diffs, 5)} />
        <Card value={s.total_icon_diffs} label="Icon Diffs" valueClass={zeroGreenWarn(s.total_icon_diffs, 3)} />
        <Card value={s.total_typography_diffs} label="Typography Diffs" valueClass={zeroGreenWarn(s.total_typography_diffs)} />
        <Card value={s.total_form_diffs} label="Form Diffs" valueClass={zeroGreen(s.total_form_diffs)} />
        <Card value={s.total_accessibility_diffs} label="Accessibility Diffs" valueClass={zeroGreen(s.total_accessibility_diffs)} />
      </div>
    </div>
  )
}
