import { useRef, useState } from 'react'
import { ArrowUpRight, Code2, Eye, FileCode2, FolderArchive, LayoutTemplate, Upload } from 'lucide-react'
import type { OutputFormat, PayloadMode, TemplateSpec, UploadedBundleFile } from '../types'
import { arrayBufferToBase64, prettyBytes } from '../utils/binary'

interface PayloadPanelProps {
  mode: PayloadMode
  onModeChange: (mode: PayloadMode) => void
  templates: TemplateSpec[]
  selectedTemplateId: string
  onSelectTemplate: (id: string) => void
  templateValues: Record<string, string>
  onTemplateValueChange: (key: string, value: string) => void
  onOpenTemplatesGallery: () => void
  onPreviewTemplateOnly: () => void
  htmlSource: string
  onHtmlSourceChange: (val: string) => void
  htmlFilename: string | null
  onHtmlFilenameChange: (name: string | null) => void
  bundleZipName: string | null
  bundleZipSize: number | null
  bundleFiles: UploadedBundleFile[]
  entryPath: string
  onEntryPathChange: (path: string) => void
  onUploadBundleZip: (name: string, size: number, base64: string) => void
  onUploadBundleFiles: (files: UploadedBundleFile[]) => void
  polyglot: boolean
  onPolyglotChange: (val: boolean) => void
  outputFormat: OutputFormat
  onOutputFormatChange: (fmt: OutputFormat) => void
  canBuild: boolean
  building: boolean
  onBuild: () => void
  statusText: string
  statusKind: 'neutral' | 'success' | 'error'
}

export function PayloadPanel({
  mode,
  onModeChange,
  templates,
  selectedTemplateId,
  onSelectTemplate,
  templateValues,
  onTemplateValueChange,
  onOpenTemplatesGallery,
  onPreviewTemplateOnly,
  htmlSource,
  onHtmlSourceChange,
  htmlFilename,
  onHtmlFilenameChange,
  bundleZipName,
  bundleZipSize,
  bundleFiles,
  entryPath,
  onEntryPathChange,
  onUploadBundleZip,
  onUploadBundleFiles,
  polyglot,
  onPolyglotChange,
  outputFormat,
  onOutputFormatChange,
  canBuild,
  building,
  onBuild,
  statusText,
  statusKind,
}: PayloadPanelProps) {
  const htmlFileRef = useRef<HTMLInputElement>(null)
  const zipFileRef = useRef<HTMLInputElement>(null)
  const folderInputRef = useRef<HTMLInputElement>(null)
  const [bundleError, setBundleError] = useState<string | null>(null)

  const activeTemplate = templates.find((t) => t.id === selectedTemplateId) ?? templates[0]

  const handleSingleHtmlUpload = async (file: File | undefined | null) => {
    if (!file) return
    setBundleError(null)
    if (file.size > 8 * 1024 * 1024) {
      setBundleError('HTML file exceeds the 8 MB limit.')
      return
    }
    const text = await file.text()
    onHtmlFilenameChange(file.name)
    onHtmlSourceChange(text)
  }

  const handleZipUpload = async (file: File | undefined | null) => {
    if (!file) return
    setBundleError(null)
    if (!file.name.toLowerCase().endsWith('.zip')) {
      setBundleError('Choose a .zip codebase archive or use Select Folder.')
      return
    }
    if (file.size > 16 * 1024 * 1024) {
      setBundleError('ZIP archive exceeds the 16 MB limit.')
      return
    }
    const b64 = arrayBufferToBase64(await file.arrayBuffer())
    onUploadBundleZip(file.name, file.size, b64)
  }

  const handleMultiFileUpload = async (fileList: FileList | null) => {
    if (!fileList || fileList.length === 0) return
    setBundleError(null)
    const items: UploadedBundleFile[] = []
    let total = 0
    for (const file of Array.from(fileList)) {
      const rel = (file as File & { webkitRelativePath?: string }).webkitRelativePath || file.name
      if (rel.includes('/.git/') || rel.includes('/node_modules/')) continue
      total += file.size
      if (total > 12 * 1024 * 1024) {
        setBundleError('Selected codebase exceeds the 12 MB total limit.')
        return
      }
      if (items.length >= 250) {
        setBundleError('Selected codebase exceeds the 250-file limit.')
        return
      }
      const b64 = arrayBufferToBase64(await file.arrayBuffer())
      items.push({ path: rel, size: file.size, content_base64: b64 })
    }
    if (items.length === 0) {
      setBundleError('No usable files were found in the selection.')
      return
    }
    onUploadBundleFiles(items)
  }

  const htmlChoices = bundleFiles
    .map((f) => f.path)
    .filter((p) => p.toLowerCase().endsWith('.html') || p.toLowerCase().endsWith('.htm'))

  return (
    <section className="glass-light-card rounded-2xl p-5 transition duration-300 hover:border-[#ea580c]/35 sm:p-6">
      <div className="flex items-center justify-between border-b border-[#e8ddd0] pb-3">
        <div className="flex items-center gap-2.5">
          <span className="rounded-md bg-[#ea580c]/12 px-2 py-0.5 font-mono text-xs font-semibold text-[#ea580c]">
            02
          </span>
          <h3 className="text-sm font-semibold text-[#171214]">Hidden payload</h3>
        </div>
        <span className="font-mono text-[11px] text-[#6c5d58]">Templates · HTML · Codebase</span>
      </div>

      {/* Mode Switcher */}
      <div className="mt-4 grid grid-cols-3 rounded-xl border border-[#e4d8ca] bg-[#faf4eb]/90 p-1">
        <button
          type="button"
          onClick={() => onModeChange('template')}
          className={`flex items-center justify-center gap-1.5 rounded-lg py-2 text-xs font-semibold transition ${
            mode === 'template'
              ? 'bg-[#0d0a0c] text-[#fff6ea] shadow-sm'
              : 'text-[#6c5d58] hover:text-[#171214]'
          }`}
        >
          <LayoutTemplate className="h-3.5 w-3.5" />
          <span>Templates</span>
        </button>
        <button
          type="button"
          onClick={() => onModeChange('html')}
          className={`flex items-center justify-center gap-1.5 rounded-lg py-2 text-xs font-semibold transition ${
            mode === 'html'
              ? 'bg-[#0d0a0c] text-[#fff6ea] shadow-sm'
              : 'text-[#6c5d58] hover:text-[#171214]'
          }`}
        >
          <FileCode2 className="h-3.5 w-3.5" />
          <span>Custom HTML</span>
        </button>
        <button
          type="button"
          onClick={() => onModeChange('bundle')}
          className={`flex items-center justify-center gap-1.5 rounded-lg py-2 text-xs font-semibold transition ${
            mode === 'bundle'
              ? 'bg-[#0d0a0c] text-[#fff6ea] shadow-sm'
              : 'text-[#6c5d58] hover:text-[#171214]'
          }`}
        >
          <FolderArchive className="h-3.5 w-3.5" />
          <span>.ZIP / Files</span>
        </button>
      </div>

      {/* Mode 1: Templates */}
      {mode === 'template' && activeTemplate && (
        <div className="mt-4 space-y-3.5">
          <div className="flex items-center justify-between gap-2">
            <span className="font-mono text-[11px] text-[#6c5d58]">{templates.length} built-in templates</span>
            <div className="flex items-center gap-4">
              <button
                type="button"
                onClick={onPreviewTemplateOnly}
                className="inline-flex items-center gap-1 text-xs font-semibold text-[#ea580c] hover:underline"
              >
                <Eye className="h-3.5 w-3.5" />
                Live preview
              </button>
              <button
                type="button"
                onClick={onOpenTemplatesGallery}
                className="text-xs font-medium text-[#171214] hover:text-[#ea580c] hover:underline"
              >
                Inspect all ↗
              </button>
            </div>
          </div>

          <div className="grid grid-cols-2 gap-2 sm:grid-cols-3">
            {templates.map((tpl) => {
              const active = tpl.id === activeTemplate.id
              return (
                <button
                  key={tpl.id}
                  type="button"
                  onClick={() => onSelectTemplate(tpl.id)}
                  className={`rounded-xl border p-2.5 text-left transition duration-200 ${
                    active
                      ? 'border-[#f59e0b]/70 bg-[#0d0a0c] text-[#fff6ea] shadow-md shadow-[#ea580c]/15'
                      : 'border-[#e4d8ca] bg-[#faf4eb]/80 text-[#171214] hover:-translate-y-0.5 hover:border-[#ea580c]/60'
                  }`}
                >
                  <div className="truncate text-xs font-semibold">{tpl.name}</div>
                  <div className={`mt-0.5 truncate font-mono text-[10px] ${active ? 'text-[#ffb24d]' : 'text-[#6c5d58]'}`}>
                    {tpl.category}
                  </div>
                </button>
              )
            })}
          </div>

          <p className="rounded-r-xl border-l-2 border-[#ea580c] bg-[#faf4eb] px-3 py-2 text-xs leading-relaxed text-[#3a2e2b]">
            {activeTemplate.description}
          </p>

          <div className="space-y-3">
            {activeTemplate.fields.map((field) => {
              const val = templateValues[field.key] ?? field.default
              return (
                <div key={field.key}>
                  <label htmlFor={`tpl-${field.key}`} className="block text-xs font-medium text-[#3a2e2b]">
                    {field.label}
                  </label>
                  {field.kind === 'textarea' ? (
                    <textarea
                      id={`tpl-${field.key}`}
                      rows={3}
                      maxLength={field.max_length}
                      value={val}
                      onChange={(e) => onTemplateValueChange(field.key, e.target.value)}
                      placeholder={field.placeholder}
                      className="mt-1 w-full rounded-xl border border-[#e4d8ca] bg-[#faf4eb]/85 px-3 py-2 text-xs leading-relaxed text-[#171214] outline-none transition focus:border-[#ea580c] focus:bg-white"
                    />
                  ) : field.kind === 'select' ? (
                    <select
                      id={`tpl-${field.key}`}
                      value={val}
                      onChange={(e) => onTemplateValueChange(field.key, e.target.value)}
                      className="mt-1 h-9 w-full rounded-xl border border-[#e4d8ca] bg-[#faf4eb]/85 px-3 text-xs text-[#171214] outline-none transition focus:border-[#ea580c] focus:bg-white"
                    >
                      {field.options.map((opt) => (
                        <option key={opt} value={opt}>
                          {opt}
                        </option>
                      ))}
                    </select>
                  ) : (
                    <input
                      id={`tpl-${field.key}`}
                      type="text"
                      maxLength={field.max_length}
                      value={val}
                      onChange={(e) => onTemplateValueChange(field.key, e.target.value)}
                      placeholder={field.placeholder}
                      className="mt-1 h-9 w-full rounded-xl border border-[#e4d8ca] bg-[#faf4eb]/85 px-3 text-xs text-[#171214] outline-none transition focus:border-[#ea580c] focus:bg-white"
                    />
                  )}
                </div>
              )
            })}
          </div>
        </div>
      )}

      {/* Mode 2: Custom HTML */}
      {mode === 'html' && (
        <div className="mt-4 space-y-2.5">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <button
              type="button"
              onClick={() => htmlFileRef.current?.click()}
              className="inline-flex items-center gap-1.5 rounded-full border border-[#171214] bg-white/80 px-3.5 py-1.5 text-xs font-semibold text-[#171214] transition hover:bg-[#0d0a0c] hover:text-[#fff6ea]"
            >
              <Upload className="h-3.5 w-3.5" />
              Upload .html file
            </button>
            <input
              ref={htmlFileRef}
              type="file"
              accept=".html,.htm,text/html"
              className="hidden"
              onChange={(e) => void handleSingleHtmlUpload(e.target.files?.[0])}
            />
            <span className="font-mono text-[11px] text-[#6c5d58]">
              {htmlFilename ? `${htmlFilename} · ` : ''}
              {prettyBytes(new Blob([htmlSource]).size)}
            </span>
          </div>

          <textarea
            value={htmlSource}
            onChange={(e) => onHtmlSourceChange(e.target.value)}
            placeholder="Paste or upload any self-contained HTML document..."
            rows={7}
            spellCheck={false}
            className="w-full rounded-xl border border-white/15 bg-[#0d0a0c] p-3 font-mono text-xs leading-relaxed text-[#ecd8c6] outline-none focus:border-[#f59e0b]"
          />
          <p className="text-xs text-[#6c5d58]">
            Previews render in an isolated opaque-origin sandbox (<code>allow-scripts</code> only).
          </p>
        </div>
      )}

      {/* Mode 3: Multi-file Codebase */}
      {mode === 'bundle' && (
        <div className="mt-4 space-y-3">
          <div className="grid grid-cols-1 gap-2 sm:grid-cols-2">
            <button
              type="button"
              onClick={() => zipFileRef.current?.click()}
              className="flex items-center justify-center gap-2 rounded-xl border border-dashed border-[#d8c8b6] bg-[#faf4eb]/80 px-3 py-3 text-xs font-semibold text-[#171214] transition hover:border-[#ea580c]"
            >
              <FolderArchive className="h-4 w-4 text-[#ea580c]" />
              <span>Upload any .zip archive</span>
            </button>
            <input
              ref={zipFileRef}
              type="file"
              accept=".zip,application/zip"
              className="hidden"
              onChange={(e) => void handleZipUpload(e.target.files?.[0])}
            />

            <button
              type="button"
              onClick={() => folderInputRef.current?.click()}
              className="flex items-center justify-center gap-2 rounded-xl border border-dashed border-[#d8c8b6] bg-[#faf4eb]/80 px-3 py-3 text-xs font-semibold text-[#171214] transition hover:border-[#ea580c]"
            >
              <Code2 className="h-4 w-4 text-[#ea580c]" />
              <span>Select any folder</span>
            </button>
            <input
              ref={folderInputRef}
              type="file"
              multiple
              webkitdirectory=""
              className="hidden"
              onChange={(e) => void handleMultiFileUpload(e.target.files)}
            />
          </div>

          {(bundleZipName || bundleFiles.length > 0) && (
            <div className="rounded-xl border border-[#e4d8ca] bg-[#faf4eb] p-3 text-xs">
              {bundleZipName ? (
                <div className="flex items-center justify-between">
                  <span className="font-semibold text-[#171214]">{bundleZipName}</span>
                  <span className="font-mono text-[11px] text-[#6c5d58]">
                    {bundleZipSize ? prettyBytes(bundleZipSize) : ''} · ZIP
                  </span>
                </div>
              ) : (
                <div>
                  <div className="flex items-center justify-between">
                    <span className="font-semibold text-[#171214]">{bundleFiles.length} project files loaded</span>
                    <span className="font-mono text-[11px] text-[#6c5d58]">
                      {prettyBytes(bundleFiles.reduce((acc, f) => acc + f.size, 0))}
                    </span>
                  </div>
                  <div className="mt-2 max-h-24 space-y-1 overflow-y-auto font-mono text-[11px] text-[#6c5d58]">
                    {bundleFiles.slice(0, 10).map((f) => (
                      <div key={f.path} className="flex justify-between gap-2 truncate">
                        <span className="truncate">{f.path}</span>
                        <span>{prettyBytes(f.size)}</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {htmlChoices.length > 1 && (
                <div className="mt-2.5 flex items-center gap-2 border-t border-[#e4d8ca] pt-2">
                  <label htmlFor="entrySelect" className="font-mono text-[11px] text-[#6c5d58]">
                    Entry HTML
                  </label>
                  <select
                    id="entrySelect"
                    value={entryPath}
                    onChange={(e) => onEntryPathChange(e.target.value)}
                    className="flex-1 rounded-lg border border-[#e4d8ca] bg-white px-2 py-1 font-mono text-xs text-[#171214]"
                  >
                    <option value="">Auto-detect (index.html)</option>
                    {htmlChoices.map((p) => (
                      <option key={p} value={p}>
                        {p}
                      </option>
                    ))}
                  </select>
                </div>
              )}
            </div>
          )}

          <p className="text-xs text-[#6c5d58]">
            Websites (<code>index.html</code>) bundle live; any non-HTML ZIP or files pack into a downloadable Archive Vault inside the image.
          </p>
        </div>
      )}

      {bundleError && <p className="mt-2 font-mono text-xs text-[#dc2626]">{bundleError}</p>}

      {/* Output Image Format Selector */}
      <div className="mt-4 rounded-xl border border-[#e4d8ca] bg-[#faf4eb]/80 px-3.5 py-2.5">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <span className="text-xs font-semibold text-[#171214]">Output image format</span>
          <div className="inline-flex rounded-lg border border-[#e4d8ca] bg-white p-0.5 font-mono text-[11px]">
            {(
              [
                { id: 'png', label: 'PNG (.png)' },
                { id: 'jpeg', label: 'JPEG (.jpg)' },
                { id: 'webp', label: 'WebP (.webp)' },
              ] as const
            ).map((opt) => (
              <button
                key={opt.id}
                type="button"
                onClick={() => onOutputFormatChange(opt.id)}
                className={`rounded-md px-2.5 py-1 font-semibold transition ${
                  outputFormat === opt.id
                    ? 'bg-[#0d0a0c] text-[#fff6ea]'
                    : 'text-[#6c5d58] hover:text-[#171214]'
                }`}
              >
                {opt.label}
              </button>
            ))}
          </div>
        </div>
        <p className="mt-1 text-[11px] text-[#6c5d58]">
          {outputFormat === 'png'
            ? 'True dual-nature PNG (renamable to .html and unlockable via /unlock).'
            : `Converts cover to ${outputFormat.toUpperCase()} and hides the compressed payload inside container metadata.`}
        </p>
      </div>

      {/* Polyglot toggle (PNG only) */}
      {outputFormat === 'png' && (
        <label className="mt-3 flex cursor-pointer items-start gap-3 rounded-xl border border-[#e4d8ca] bg-[#faf4eb]/80 px-3.5 py-2.5 transition hover:border-[#ea580c]/50">
          <input
            type="checkbox"
            checked={polyglot}
            onChange={(e) => onPolyglotChange(e.target.checked)}
            className="mt-0.5 h-4 w-4 accent-[#ea580c]"
          />
          <div className="text-xs">
            <div className="font-semibold text-[#171214]">Dual-nature polyglot mode (PNG ↔ HTML)</div>
            <p className="mt-0.5 text-[11px] leading-relaxed text-[#6c5d58]">
              Stays a valid image everywhere and launches your page when unlocked or renamed to <code>.html</code>.
            </p>
          </div>
        </label>
      )}

      <button
        type="button"
        disabled={!canBuild || building}
        onClick={onBuild}
        className="btn-slide mt-4 flex h-12 w-full items-center justify-between rounded-full bg-gradient-to-r from-[#ea580c] to-[#f59e0b] px-6 text-sm font-semibold text-white shadow-lg shadow-[#ea580c]/25 transition hover:brightness-110 disabled:cursor-not-allowed disabled:opacity-40 disabled:shadow-none"
      >
        <span className="btn-label">
          {building
            ? `Building PixLocket ${outputFormat.toUpperCase()}…`
            : `Build PixLocket ${outputFormat.toUpperCase()}`}
        </span>
        <ArrowUpRight className="btn-arrow h-4 w-4" />
      </button>

      <p
        className={`mt-2.5 font-mono text-[11px] ${
          statusKind === 'error'
            ? 'text-[#dc2626]'
            : statusKind === 'success'
              ? 'text-[#15803d]'
              : 'text-[#6c5d58]'
        }`}
      >
        {statusText}
      </p>
    </section>
  )
}
