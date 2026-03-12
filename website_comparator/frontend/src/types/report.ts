export interface DiffRegion { x: number; y: number; w: number; h: number }

export interface PixelDiffResult {
  screenshot_name: string
  source_path: string
  target_path: string
  diff_path: string
  total_pixels: number
  diff_pixels: number
  diff_percentage: number
  diff_regions: DiffRegion[]
}

export interface TextChange { source: string; target: string }

export interface TextDiffResult {
  screenshot_name: string
  source_text_blocks: string[]
  target_text_blocks: string[]
  added: string[]
  removed: string[]
  changed: TextChange[]
}

export interface LayoutPositionDiff {
  selector: string
  dx: number; dy: number; dw: number; dh: number
}

export interface LayoutDiffResult {
  screenshot_name: string
  position_diffs: LayoutPositionDiff[]
  missing_in_target: string[]
  missing_in_source: string[]
}

export interface StylePropertyDiff {
  selector: string
  property: string
  source_value: string
  target_value: string
}

export interface StyleDiffResult {
  screenshot_name: string
  diffs: StylePropertyDiff[]
  color_diffs: StylePropertyDiff[]
  typography_diffs: StylePropertyDiff[]
  spacing_diffs: StylePropertyDiff[]
  border_diffs: StylePropertyDiff[]
  layout_diffs: StylePropertyDiff[]
  effect_diffs: StylePropertyDiff[]
}

export interface LinkDiffResult {
  screenshot_name: string
  source_links: string[]
  target_links: string[]
  missing_in_target: string[]
  extra_in_target: string[]
}

// --- New diff types ---

export interface MetaFieldDiff {
  field: string
  source_value: string
  target_value: string
}

export interface MetaDiffResult {
  screenshot_name: string
  source_title: string
  target_title: string
  diffs: MetaFieldDiff[]
}

export interface HeadingItem {
  level: string
  text: string
}

export interface HeadingChange {
  level: string
  source_text: string
  target_text: string
}

export interface HeadingDiffResult {
  screenshot_name: string
  added: HeadingItem[]
  removed: HeadingItem[]
  changed: HeadingChange[]
}

export interface ImageItem {
  src: string
  alt: string
}

export interface ImageAltChange {
  src: string
  source_alt: string
  target_alt: string
}

export interface ImageDiffResult {
  screenshot_name: string
  source_count: number
  target_count: number
  missing_in_target: ImageItem[]
  extra_in_target: ImageItem[]
  alt_changed: ImageAltChange[]
}

export interface IconItem {
  type: string
  identifier: string
  aria_label: string
}

export interface IconDiffResult {
  screenshot_name: string
  source_count: number
  target_count: number
  missing_in_target: IconItem[]
  extra_in_target: IconItem[]
}

export interface TypographyElementDiff {
  element: string
  property: string
  source_value: string
  target_value: string
}

export interface TypographyDiffResult {
  screenshot_name: string
  diffs: TypographyElementDiff[]
}

export interface FormFieldDiff {
  field_type: string
  name: string
  change: string
  source_value?: string
  target_value?: string
}

export interface FormDiffResult {
  screenshot_name: string
  source_field_count: number
  target_field_count: number
  diffs: FormFieldDiff[]
}

export interface AccessibilityIssueDiff {
  element: string
  issue: string
  source_value: string
  target_value: string
}

export interface AccessibilityDiffResult {
  screenshot_name: string
  source_missing_alts: number
  target_missing_alts: number
  diffs: AccessibilityIssueDiff[]
}

export interface StepResult {
  step: number
  screenshot_name: string
  pixel_diff?: PixelDiffResult
  text_diff?: TextDiffResult
  layout_diff?: LayoutDiffResult
  style_diff?: StyleDiffResult
  link_diff?: LinkDiffResult
  meta_diff?: MetaDiffResult
  heading_diff?: HeadingDiffResult
  image_diff?: ImageDiffResult
  icon_diff?: IconDiffResult
  typography_diff?: TypographyDiffResult
  form_diff?: FormDiffResult
  accessibility_diff?: AccessibilityDiffResult
}

export interface ComparisonSummary {
  total_screenshots: number
  screenshots_with_pixel_diff: number
  max_pixel_diff_pct: number
  avg_pixel_diff_pct: number
  total_text_blocks_added: number
  total_text_blocks_removed: number
  total_layout_diffs: number
  total_style_diffs: number
  total_link_diffs: number
  total_meta_diffs: number
  total_heading_diffs: number
  total_image_diffs: number
  total_icon_diffs: number
  total_typography_diffs: number
  total_form_diffs: number
  total_accessibility_diffs: number
  overall_score: number
}

export interface ComparisonResult {
  job_id: string
  source_url: string
  target_url: string
  viewport: { width: number; height: number }
  steps: StepResult[]
  summary: ComparisonSummary
}

export interface Job {
  job_id: string
  source_url: string
  target_url: string
  viewport: string
  label?: string | null
  cross_language?: boolean
  status: 'pending' | 'running' | 'complete' | 'failed'
  created_at: string
  started_at?: string
  completed_at?: string
  total_steps: number
  current_step: number
  current_message: string
  error?: string
}

export interface ProgressEvent {
  job_id: string
  step: number
  total_steps: number
  message: string
  site: string
  timestamp: string
}
