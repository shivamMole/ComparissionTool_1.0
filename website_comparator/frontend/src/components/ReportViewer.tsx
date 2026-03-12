import { useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { getReport, htmlReportUrl } from '../api/compareApi'
import type { StepResult } from '../types/report'
import SummaryDashboard from './SummaryDashboard'
import ScreenshotDiffPanel from './ScreenshotDiffPanel'
import ContentDiffTable from './ContentDiffTable'
import LayoutDiffTable from './LayoutDiffTable'
import StyleDiffTable from './StyleDiffTable'
import LinkDiffTable from './LinkDiffTable'
import MetaDiffTable from './MetaDiffTable'
import HeadingDiffTable from './HeadingDiffTable'
import ImageDiffTable from './ImageDiffTable'
import IconDiffTable from './IconDiffTable'
import TypographyDiffTable from './TypographyDiffTable'
import FormDiffTable from './FormDiffTable'
import AccessibilityDiffTable from './AccessibilityDiffTable'

type DiffTab = 'screenshots' | 'content' | 'meta' | 'headings' | 'images' | 'icons' |
               'typography' | 'layout' | 'styles' | 'links' | 'forms' | 'accessibility'

function DiffBadge({ count }: { count: number }) {
  if (count === 0) return <span className="ml-1 text-xs bg-green-100 text-green-700 rounded-full px-1.5 py-0.5">✓</span>
  return <span className="ml-1 text-xs bg-red-100 text-red-700 rounded-full px-1.5 py-0.5">{count}</span>
}

function StepPanel({ step }: { step: StepResult }) {
  const [tab, setTab] = useState<DiffTab>('screenshots')

  const tabs: { id: DiffTab; label: string; count: number }[] = [
    { id: 'screenshots', label: 'Visual', count: step.pixel_diff ? (step.pixel_diff.diff_percentage > 0 ? 1 : 0) : 0 },
    { id: 'content', label: 'Content', count: (step.text_diff?.added.length ?? 0) + (step.text_diff?.removed.length ?? 0) + (step.text_diff?.changed.length ?? 0) },
    { id: 'meta', label: 'Meta/SEO', count: (step.meta_diff?.diffs.length ?? 0) + (step.meta_diff?.source_title !== step.meta_diff?.target_title ? 1 : 0) },
    { id: 'headings', label: 'Headings', count: (step.heading_diff?.added.length ?? 0) + (step.heading_diff?.removed.length ?? 0) + (step.heading_diff?.changed.length ?? 0) },
    { id: 'images', label: 'Images', count: (step.image_diff?.missing_in_target.length ?? 0) + (step.image_diff?.extra_in_target.length ?? 0) + (step.image_diff?.alt_changed.length ?? 0) },
    { id: 'icons', label: 'Icons', count: (step.icon_diff?.missing_in_target.length ?? 0) + (step.icon_diff?.extra_in_target.length ?? 0) },
    { id: 'typography', label: 'Typography', count: step.typography_diff?.diffs.length ?? 0 },
    { id: 'styles', label: 'Styles', count: step.style_diff?.diffs.length ?? 0 },
    { id: 'layout', label: 'Layout', count: (step.layout_diff?.position_diffs.length ?? 0) + (step.layout_diff?.missing_in_target.length ?? 0) },
    { id: 'links', label: 'Links', count: (step.link_diff?.missing_in_target.length ?? 0) + (step.link_diff?.extra_in_target.length ?? 0) },
    { id: 'forms', label: 'Forms', count: step.form_diff?.diffs.length ?? 0 },
    { id: 'accessibility', label: 'A11y', count: step.accessibility_diff?.diffs.length ?? 0 },
  ]

  return (
    <div>
      <div className="flex gap-1 border-b border-gray-200 mb-4 flex-wrap">
        {tabs.map(t => (
          <button
            key={t.id}
            onClick={() => setTab(t.id)}
            className={`px-3 py-2 text-sm font-medium rounded-t-lg transition-colors ${
              tab === t.id
                ? 'bg-white border border-b-white border-gray-200 -mb-px text-blue-700'
                : 'text-gray-500 hover:text-gray-700'
            }`}
          >
            {t.label}
            <DiffBadge count={t.count} />
          </button>
        ))}
      </div>

      <div className="p-1">
        {tab === 'screenshots'   && <ScreenshotDiffPanel pixelDiff={step.pixel_diff} />}
        {tab === 'content'       && <ContentDiffTable textDiff={step.text_diff} />}
        {tab === 'meta'          && <MetaDiffTable metaDiff={step.meta_diff} />}
        {tab === 'headings'      && <HeadingDiffTable headingDiff={step.heading_diff} />}
        {tab === 'images'        && <ImageDiffTable imageDiff={step.image_diff} />}
        {tab === 'icons'         && <IconDiffTable iconDiff={step.icon_diff} />}
        {tab === 'typography'    && <TypographyDiffTable typographyDiff={step.typography_diff} />}
        {tab === 'styles'        && <StyleDiffTable styleDiff={step.style_diff} />}
        {tab === 'layout'        && <LayoutDiffTable layoutDiff={step.layout_diff} />}
        {tab === 'links'         && <LinkDiffTable linkDiff={step.link_diff} />}
        {tab === 'forms'         && <FormDiffTable formDiff={step.form_diff} />}
        {tab === 'accessibility' && <AccessibilityDiffTable accessibilityDiff={step.accessibility_diff} />}
      </div>
    </div>
  )
}

export default function ReportViewer() {
  const { jobId } = useParams<{ jobId: string }>()
  const navigate = useNavigate()
  const [activeStep, setActiveStep] = useState(0)

  const { data: result, isLoading, error } = useQuery({
    queryKey: ['report', jobId],
    queryFn: () => getReport(jobId!),
    enabled: !!jobId,
    staleTime: Infinity,
  })

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-gray-500 text-sm">Loading report...</div>
      </div>
    )
  }

  if (error || !result) {
    return (
      <div className="max-w-lg mx-auto bg-red-50 border border-red-200 rounded-xl p-6 text-red-700 text-sm">
        Failed to load report. <button onClick={() => navigate('/')} className="underline ml-1">Start a new comparison</button>
      </div>
    )
  }

  const currentStep = result.steps[activeStep]
  const pct = currentStep?.pixel_diff?.diff_percentage ?? 0
  const stepBadge = pct > 5 ? 'bg-red-100 text-red-700' : pct > 0 ? 'bg-yellow-100 text-yellow-700' : 'bg-green-100 text-green-700'

  return (
    <div>
      {/* Header actions */}
      <div className="flex items-center justify-between mb-5">
        <div>
          <h2 className="text-2xl font-bold text-gray-800">Comparison Report</h2>
          <p className="text-gray-400 text-xs mt-0.5">Job: {jobId} &nbsp;|&nbsp; Viewport: {result.viewport.width}×{result.viewport.height}</p>
        </div>
        <div className="flex gap-2">
          <a
            href={htmlReportUrl(jobId!)}
            target="_blank"
            rel="noopener noreferrer"
            className="px-4 py-2 bg-blue-700 hover:bg-blue-800 text-white text-sm font-medium rounded-lg"
          >
            Download HTML Report
          </a>
          <button
            onClick={() => navigate('/')}
            className="px-4 py-2 border border-gray-300 text-gray-600 text-sm font-medium rounded-lg hover:bg-gray-50"
          >
            New Comparison
          </button>
        </div>
      </div>

      {/* Summary cards */}
      <SummaryDashboard summary={result.summary} sourceUrl={result.source_url} targetUrl={result.target_url} />

      {/* Step selector */}
      <div className="bg-white rounded-xl border border-gray-100 shadow-sm">
        <div className="border-b border-gray-100 px-5 py-3">
          <h3 className="text-sm font-semibold text-gray-700">Pages / Screens</h3>
        </div>

        <div className="flex gap-2 flex-wrap px-5 py-3 border-b border-gray-100">
          {result.steps.map((step, i) => {
            const p = step.pixel_diff?.diff_percentage ?? 0
            const cls = p > 5 ? 'bg-red-100 text-red-700 border-red-200' : p > 0 ? 'bg-yellow-100 text-yellow-700 border-yellow-200' : 'bg-green-100 text-green-700 border-green-200'
            return (
              <button
                key={step.screenshot_name}
                onClick={() => setActiveStep(i)}
                className={`px-3 py-1.5 rounded-full text-xs font-medium border transition-all ${
                  activeStep === i ? `${cls} ring-2 ring-offset-1 ring-blue-400` : cls
                }`}
              >
                {step.screenshot_name}
                {p > 0 && <span className="ml-1 opacity-70">{p.toFixed(1)}%</span>}
              </button>
            )
          })}
        </div>

        <div className="p-5">
          {currentStep ? (
            <>
              <div className="flex items-center gap-2 mb-4">
                <h4 className="font-semibold text-gray-800">{currentStep.screenshot_name}</h4>
                <span className={`text-xs px-2 py-0.5 rounded-full font-medium ${stepBadge}`}>
                  {pct.toFixed(3)}% diff
                </span>
              </div>
              <StepPanel step={currentStep} />
            </>
          ) : (
            <p className="text-gray-400 italic text-sm">No steps available.</p>
          )}
        </div>
      </div>
    </div>
  )
}
