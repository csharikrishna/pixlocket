export type NavPage = 'studio' | 'templates' | 'learn' | 'extract' | 'pdf-expiry'

export type PayloadMode = 'template' | 'html' | 'bundle'

export type OutputFormat = 'png' | 'jpeg' | 'webp'

export type PreviewTab = 'image' | 'simulate' | 'chunks'

export interface TemplateField {
  key: string
  label: string
  kind: 'text' | 'textarea' | 'select'
  default: string
  max_length: number
  placeholder: string
  options: string[]
}

export interface TemplateSpec {
  id: string
  name: string
  category: string
  tagline: string
  description: string
  accent_color: string
  fields: TemplateField[]
}

export interface ChunkRow {
  index: number
  type: string
  critical: boolean
  offset: number
  length: number
  total_bytes: number
  crc: string
  crc_valid: boolean
  summary: string
}

export interface InspectReport {
  width: number
  height: number
  bit_depth: number
  color_type: number
  color_label: string
  chunk_count: number
  file_bytes: number
  has_polyglot_payload: boolean
  is_polyglot_executable: boolean
  embedded_html_bytes: number
  chunks: ChunkRow[]
}

export interface BundleSummary {
  entry_path: string
  total_files: number
  inlined_files: string[]
  asset_count: number
  warnings: string[]
}

export interface PayloadAudit {
  bytes: number
  script_tags: number
  external_urls: number
  offline_ready: boolean
}

export interface GenerateResponse {
  stem: string
  output_format?: OutputFormat
  png_filename: string
  html_filename: string
  png_base64: string
  html: string
  html_bytes: number
  polyglot: boolean
  inspect: InspectReport
  bundle: BundleSummary
  audit: PayloadAudit
}

export interface ExtractResponse {
  html: string
  bytes: number
  inspect: InspectReport
  audit: PayloadAudit
}

export interface UploadedBundleFile {
  path: string
  size: number
  content_base64: string
}
