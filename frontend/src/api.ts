import { arrayBufferToBase64 } from './utils/binary'
import type {
  ExtractResponse,
  GenerateResponse,
  InspectReport,
  OutputFormat,
  PayloadAudit,
  PayloadMode,
  TemplateSpec,
  UploadedBundleFile,
} from './types'

async function parseJsonOrThrow<T>(response: Response, fallbackMessage: string): Promise<T> {
  if (!response.ok) {
    let detail = fallbackMessage
    try {
      const body = (await response.json()) as { detail?: string; error?: string }
      detail = body.detail || body.error || detail
    } catch {
      // ignore non-JSON errors
    }
    throw new Error(detail)
  }
  return (await response.json()) as T
}

export async function checkHealth(): Promise<{ ok: boolean; name?: string; version?: string }> {
  const response = await fetch('/api/health', { cache: 'no-store' })
  return parseJsonOrThrow(response, 'Service unavailable')
}

export async function fetchTemplates(): Promise<TemplateSpec[]> {
  const response = await fetch('/api/templates', { cache: 'no-store' })
  const data = await parseJsonOrThrow<{ templates: TemplateSpec[] }>(response, 'Could not load templates.')
  return data.templates
}

export async function previewTemplate(
  templateId: string,
  values: Record<string, string>
): Promise<{ template_id: string; html: string; audit: PayloadAudit }> {
  const response = await fetch('/api/templates/preview', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ template_id: templateId, values }),
  })
  return parseJsonOrThrow(response, 'Template preview failed.')
}

export async function fetchSampleCover(): Promise<File> {
  const response = await fetch('/assets/sample_cover.png', { cache: 'no-store' })
  if (!response.ok) {
    throw new Error('Could not load sample cover image.')
  }
  const blob = await response.blob()
  return new File([blob], 'sample-sunset.png', { type: 'image/png' })
}

export async function inspectPng(imageBase64: string): Promise<InspectReport> {
  const response = await fetch('/api/inspect', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ image_base64: imageBase64 }),
  })
  return parseJsonOrThrow(response, 'PNG inspection failed.')
}

export interface GenerateParams {
  imageBase64: string
  filename: string
  payloadMode: PayloadMode
  templateId: string
  templateValues: Record<string, string>
  htmlSource?: string
  bundleZipBase64?: string
  bundleFiles?: UploadedBundleFile[]
  entryPath?: string
  polyglot: boolean
  outputFormat: OutputFormat
}

export async function generatePolyglot(params: GenerateParams): Promise<GenerateResponse> {
  const response = await fetch('/api/generate', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      image_base64: params.imageBase64,
      filename: params.filename,
      payload_mode: params.payloadMode,
      template_id: params.templateId,
      template_values: params.templateValues,
      html_source: params.htmlSource,
      bundle_zip_base64: params.bundleZipBase64,
      bundle_files: params.bundleFiles?.map((f) => ({ path: f.path, content_base64: f.content_base64 })),
      entry_path: params.entryPath || undefined,
      polyglot: params.polyglot,
      output_format: params.outputFormat,
    }),
  })
  return parseJsonOrThrow(response, 'PixLocket build failed.')
}

export async function downloadBundleZip(pngBase64: string, filename: string, payloadMode: string): Promise<Blob> {
  const response = await fetch('/api/package-zip', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      png_base64: pngBase64,
      filename,
      payload_mode: payloadMode,
    }),
  })
  if (!response.ok) {
    let detail = 'Could not package ZIP bundle.'
    try {
      const body = (await response.json()) as { detail?: string }
      detail = body.detail || detail
    } catch {
      // ignore
    }
    throw new Error(detail)
  }
  return response.blob()
}

export async function extractPolyglot(imageBase64: string): Promise<ExtractResponse> {
  const response = await fetch('/api/extract', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ image_base64: imageBase64 }),
  })
  return parseJsonOrThrow(response, 'Extraction failed.')
}

export async function createSandboxUrl(payloadBase64: string): Promise<string> {
  const response = await fetch('/api/sandbox', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ payload_base64: payloadBase64 }),
  })
  const data = await parseJsonOrThrow<{ url: string }>(response, 'Could not start sandbox preview.')
  return data.url
}

export async function createSandboxUrlFromHtml(html: string): Promise<string> {
  const bytes = new TextEncoder().encode(html)
  return createSandboxUrl(arrayBufferToBase64(bytes.buffer))
}
