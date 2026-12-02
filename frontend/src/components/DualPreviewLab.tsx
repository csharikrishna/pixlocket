import { useEffect, useMemo, useState } from 'react'
import { Archive, Binary, Check, Copy, Download, Eye, FileCode2, Info, Play } from 'lucide-react'
import { createSandboxUrl, createSandboxUrlFromHtml, downloadBundleZip } from '../api'
import type { GenerateResponse, InspectReport, PreviewTab } from '../types'
import { base64ToUint8Array, downloadBlob, prettyBytes } from '../utils/binary'

interface DualPreviewLabProps {
  previewImageUrl: string | null
  dimensions: { width: number; height: number } | null
  sourceInspect: InspectReport | null
  generated: GenerateResponse | null
  templatePreviewHtml: string | null
  activeTab: PreviewTab
  onTabChange: (tab: PreviewTab) => void
}

export function DualPreviewLab({
  previewImageUrl,
  dimensions,
  sourceInspect,
  generated,
  templatePreviewHtml,
  activeTab,
  onTabChange,
}: DualPreviewLabProps) {
  const [zipLoading, setZipLoading] = useState(false)
  const [zipError, setZipError] = useState<string | null>(null)
  const [showRenameHelp, setShowRenameHelp] = useState(false)
  const [copiedCmd, setCopiedCmd] = useState(false)
  const [simulatedHtmlUrl, setSimulatedHtmlUrl] = useState<string | null>(null)

  useEffect(() => {
    let cancelled = false
    if (generated) {
      const promise =
        generated.output_format === 'jpeg' || generated.output_format === 'webp' || !generated.polyglot
          ? createSandboxUrlFromHtml(generated.html)
          : createSandboxUrl(generated.png_base64)
      promise
        .then((url) => {
          if (!cancelled) setSimulatedHtmlUrl(url)
        })
        .catch(() => {
          if (!cancelled) setSimulatedHtmlUrl(null)
        })
    } else if (templatePreviewHtml) {
      createSandboxUrlFromHtml(templatePreviewHtml)
        .then((url) => {
          if (!cancelled) setSimulatedHtmlUrl(url)
        })
        .catch(() => {
          if (!cancelled) setSimulatedHtmlUrl(null)
        })
    } else {
      setSimulatedHtmlUrl(null)
    }
    return () => {
      cancelled = true
    }
  }, [generated, templatePreviewHtml])

  const outputMime =
    generated?.output_format === 'jpeg'
      ? 'image/jpeg'
      : generated?.output_format === 'webp'
        ? 'image/webp'
        : 'image/png'

  const generatedImageUrl = useMemo(() => {
    if (!generated) return null
    const bytes = base64ToUint8Array(generated.png_base64)
    return URL.createObjectURL(new Blob([bytes], { type: outputMime }))
  }, [generated, outputMime])

  useEffect(() => {
    return () => {
      if (generatedImageUrl) URL.revokeObjectURL(generatedImageUrl)
    }
  }, [generatedImageUrl])

  const activeInspect = generated?.inspect ?? sourceInspect
  const activeImgSrc = generatedImageUrl ?? previewImageUrl
  const canSimulate = Boolean(generated || templatePreviewHtml)

  const handleDownloadPng = () => {
    if (!generated) return
    const bytes = base64ToUint8Array(generated.png_base64)
    downloadBlob(new Blob([bytes], { type: outputMime }), generated.png_filename)
  }

  const handleDownloadHtml = () => {
    if (!generated) return
    downloadBlob(new Blob([generated.html], { type: 'text/html;charset=utf-8' }), generated.html_filename)
  }

  const handleDownloadZip = async () => {
    if (!generated) return
    setZipLoading(true)
    setZipError(null)
    try {
      const zipBlob = await downloadBundleZip(generated.png_base64, generated.stem, generated.bundle.entry_path)
      downloadBlob(zipBlob, `${generated.stem}_pixlocket_bundle.zip`)
    } catch (err) {
      setZipError(err instanceof Error ? err.message : 'ZIP download failed.')
    } finally {
      setZipLoading(false)
    }
  }

  return (
    <section className="glass-light-card flex flex-col rounded-2xl p-5 transition duration-300 hover:border-[#ea580c]/35 sm:p-6">
      <div className="flex items-center justify-between border-b border-[#e8ddd0] pb-3">
        <div className="flex items-center gap-2.5">
          <span className="rounded-md bg-[#ea580c]/12 px-2 py-0.5 font-mono text-xs font-semibold text-[#ea580c]">
            03
          </span>
          <h3 className="text-sm font-semibold text-[#171214]">Dual-nature inspection</h3>
        </div>
        <span className="font-mono text-[11px] text-[#6c5d58]">
          {activeInspect
            ? `${activeInspect.width}×${activeInspect.height} · ${prettyBytes(activeInspect.file_bytes)}`
            : dimensions
              ? `${dimensions.width}×${dimensions.height}`
              : 'Waiting for image'}
        </span>
      </div>

      {/* View Switcher */}
      <div className="mt-4 grid grid-cols-3 rounded-xl border border-[#e4d8ca] bg-[#faf4eb]/90 p-1">
        <button
          type="button"
          onClick={() => onTabChange('image')}
          className={`flex items-center justify-center gap-1.5 rounded-lg py-2 text-xs font-semibold transition ${
            activeTab === 'image' ? 'bg-[#0d0a0c] text-[#fff6ea] shadow-sm' : 'text-[#6c5d58] hover:text-[#171214]'
          }`}
        >
          <Eye className="h-3.5 w-3.5" />
          <span>{generated?.output_format ? `As .${generated.output_format === 'jpeg' ? 'JPG' : generated.output_format.toUpperCase()}` : 'As Photo'}</span>
        </button>
        <button
          type="button"
          disabled={!canSimulate}
          onClick={() => onTabChange('simulate')}
          className={`flex items-center justify-center gap-1.5 rounded-lg py-2 text-xs font-semibold transition disabled:opacity-35 ${
            activeTab === 'simulate'
              ? 'bg-gradient-to-r from-[#ea580c] to-[#f59e0b] text-white shadow-sm'
              : 'text-[#6c5d58] hover:text-[#171214]'
          }`}
        >
          <Play className="h-3.5 w-3.5" />
          <span>As .HTML</span>
        </button>
        <button
          type="button"
          disabled={!activeInspect}
          onClick={() => onTabChange('chunks')}
          className={`flex items-center justify-center gap-1.5 rounded-lg py-2 text-xs font-semibold transition disabled:opacity-35 ${
            activeTab === 'chunks' ? 'bg-[#0d0a0c] text-[#fff6ea] shadow-sm' : 'text-[#6c5d58] hover:text-[#171214]'
          }`}
        >
          <Binary className="h-3.5 w-3.5" />
          <span>Chunks</span>
        </button>
      </div>

      {/* Stage */}
      <div className="dusk-dark-stage relative mt-4 flex h-[380px] items-center justify-center overflow-hidden rounded-xl border border-white/10">
        {activeTab === 'image' && (
          <>
            {activeImgSrc ? (
              <>
                <img src={activeImgSrc} alt="Cover preview" className="h-full w-full object-contain" />
                <div className="absolute left-3 top-3 rounded-lg border border-white/15 bg-[#0d0a0c]/85 px-2.5 py-1 font-mono text-[11px] text-[#fff6ea] backdrop-blur-md">
                  {generated ? generated.png_filename : 'Source image'}
                </div>
              </>
            ) : (
              <div className="px-6 text-center">
                <div className="relative mx-auto mb-4 flex h-24 w-24 items-center justify-center">
                  <span className="animate-orbit-slow absolute inset-0 rounded-full border border-dashed border-[#f59e0b]/45" />
                  <span className="animate-beacon absolute inset-2.5 rounded-full border border-[#ea580c]/35 bg-[#ea580c]/10" />
                  <span className="font-mono text-[10px] tracking-wider text-[#ffb24d]">LENS</span>
                </div>
                <p className="text-xs font-medium text-[#ecd8c6]">Contact aperture ready</p>
                <p className="mt-1 text-xs text-[#cbb6a6]/75">
                  Select a cover image or click Live preview on any template.
                </p>
              </div>
            )}
          </>
        )}

        {activeTab === 'simulate' && (
          <>
            {simulatedHtmlUrl ? (
              <div className="relative h-full w-full bg-[#0d0a0c]">
                <iframe
                  title="Simulated rename to .html"
                  src={simulatedHtmlUrl}
                  sandbox="allow-scripts allow-modals"
                  className="h-full w-full border-0"
                />
                <div className="pointer-events-none absolute right-3 top-3 rounded-lg border border-[#f59e0b]/35 bg-[#0d0a0c]/85 px-2.5 py-1 font-mono text-[10px] text-[#ffb24d] backdrop-blur-md">
                  {generated ? `Simulated ${generated.html_filename}` : 'Template Preview'}
                </div>
              </div>
            ) : (
              <p className="text-xs text-[#cbb6a6]">Build a PixLocket PNG to simulate renaming it to .html.</p>
            )}
          </>
        )}

        {activeTab === 'chunks' && activeInspect && (
          <div className="h-full w-full overflow-y-auto bg-[#0d0a0c] p-3 font-mono text-[11px] text-[#ecd8c6]">
            <div className="mb-2 flex flex-wrap items-center justify-between gap-2 border-b border-white/10 pb-2 text-[10px] text-[#cbb6a6]">
              <span>
                89 50 4E 47 · {activeInspect.chunk_count} chunks · {activeInspect.color_label}
              </span>
              <span className={activeInspect.is_polyglot_executable ? 'text-[#ffb24d]' : 'text-[#fff6ea]'}>
                {activeInspect.is_polyglot_executable ? 'Dual-nature polyglot' : 'Standard PNG'}
              </span>
            </div>
            <div className="space-y-1.5">
              {activeInspect.chunks.map((chunk) => (
                <div
                  key={`${chunk.index}-${chunk.offset}`}
                  className="flex flex-wrap items-center justify-between gap-2 rounded-lg border border-white/10 bg-[#161116]/90 px-2.5 py-2"
                >
                  <div className="flex items-center gap-2">
                    <span
                      className={`rounded px-1.5 py-0.5 text-[10px] font-semibold ${
                        chunk.type === 'iTXt'
                          ? 'bg-gradient-to-r from-[#ea580c] to-[#f59e0b] text-white'
                          : chunk.critical
                            ? 'bg-white/15 text-white'
                            : 'bg-white/5 text-[#cbb6a6]'
                      }`}
                    >
                      {chunk.type}
                    </span>
                    <span className="text-[#fff6ea]">{chunk.summary}</span>
                  </div>
                  <div className="flex items-center gap-3 text-[10px] text-[#cbb6a6]">
                    <span>@{chunk.offset}</span>
                    <span>{prettyBytes(chunk.length)}</span>
                    <span className={chunk.crc_valid ? 'text-[#4ade80]' : 'text-[#f87171]'}>{chunk.crc}</span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>

      {/* Downloads & Bundle Summary */}
      {generated ? (
        <div className="mt-4 space-y-3">
          <div className="grid grid-cols-1 gap-2 sm:grid-cols-3">
            <button
              type="button"
              onClick={handleDownloadPng}
              className="flex h-11 items-center justify-center gap-2 rounded-full bg-gradient-to-r from-[#ea580c] to-[#f59e0b] px-3 text-xs font-semibold text-white shadow-md shadow-[#ea580c]/25 transition hover:brightness-110"
            >
              <Download className="h-3.5 w-3.5 shrink-0" />
              <span className="truncate">{generated.png_filename}</span>
            </button>
            <button
              type="button"
              onClick={handleDownloadHtml}
              className="flex h-11 items-center justify-center gap-2 rounded-full border border-[#171214] bg-white/85 px-3 text-xs font-semibold text-[#171214] transition hover:bg-[#faf4eb]"
            >
              <FileCode2 className="h-3.5 w-3.5 shrink-0" />
              <span className="truncate">{generated.html_filename}</span>
            </button>
            <button
              type="button"
              disabled={zipLoading}
              onClick={() => void handleDownloadZip()}
              className="flex h-11 items-center justify-center gap-2 rounded-full border border-[#e4d8ca] bg-white/85 px-3 text-xs font-semibold text-[#171214] transition hover:border-[#ea580c] disabled:opacity-50"
            >
              <Archive className="h-3.5 w-3.5 shrink-0" />
              <span>{zipLoading ? 'Packaging…' : 'Bundle (.zip)'}</span>
            </button>
          </div>

          {zipError && <p className="font-mono text-xs text-[#dc2626]">{zipError}</p>}

          <div className="rounded-xl border border-[#ea580c]/30 bg-[#ea580c]/10 px-3.5 py-2 text-[11px] leading-relaxed text-[#5e290c]">
            <strong className="font-semibold text-[#9a3412]">Sharing on WhatsApp or Telegram?</strong> Always attach{' '}
            <code className="rounded bg-white/80 px-1 font-mono text-[10px]">{generated.png_filename}</code> as a{' '}
            <strong>Document / File</strong> (or send <strong>Bundle (.zip)</strong>). Sending as a regular Photo converts PNG → JPEG and erases the hidden app.
          </div>

          <div className="rounded-xl border border-[#e4d8ca] bg-[#faf4eb]/90 px-3.5 py-2.5 text-xs text-[#6c5d58]">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <span className="font-mono text-[11px]">
                {generated.bundle.entry_path} · {prettyBytes(generated.html_bytes)} ·{' '}
                {generated.audit.offline_ready ? 'Offline-ready' : `${generated.audit.external_urls} external URL(s)`}
              </span>
              <button
                type="button"
                onClick={() => setShowRenameHelp((v) => !v)}
                className="inline-flex items-center gap-1 font-semibold text-[#ea580c] hover:underline"
              >
                <Info className="h-3.5 w-3.5" />
                {showRenameHelp ? 'Hide rename & unlock guide' : 'How to rename (ren) or unlock'}
              </button>
            </div>

            {showRenameHelp && (
              <div className="mt-2.5 space-y-2.5 border-t border-[#e4d8ca] pt-3 text-xs leading-relaxed text-[#3a2e2b]">
                <div>
                  <div className="font-semibold text-[#171214]">
                    1. Terminal rename (reliable on Windows, macOS &amp; Linux):
                  </div>
                  <p className="mt-1 text-[11px] text-[#6c5d58]">
                    Open the file’s folder in Explorer, click the address bar (<code>Alt+D</code>), type{' '}
                    <code className="rounded bg-white px-1">cmd</code> and press Enter, then run:
                  </p>
                  <div className="mt-1.5 flex items-center justify-between gap-2 rounded-lg border border-white/10 bg-[#0d0a0c] px-3 py-2 font-mono text-[11px] text-[#ffb24d]">
                    <span className="truncate">
                      ren {generated.png_filename} {generated.html_filename}
                    </span>
                    <button
                      type="button"
                      onClick={() => {
                        void navigator.clipboard.writeText(`ren ${generated.png_filename} ${generated.html_filename}`)
                        setCopiedCmd(true)
                        setTimeout(() => setCopiedCmd(false), 1800)
                      }}
                      className="inline-flex shrink-0 items-center gap-1 rounded border border-white/15 bg-white/5 px-2 py-0.5 text-[10px] text-[#fff6ea] hover:border-[#f59e0b]"
                    >
                      {copiedCmd ? <Check className="h-3 w-3 text-[#4ade80]" /> : <Copy className="h-3 w-3" />}
                      {copiedCmd ? 'Copied' : 'Copy'}
                    </button>
                  </div>
                  <p className="mt-1 text-[11px] text-[#6c5d58]">
                    Double-click <code>{generated.html_filename}</code> in your browser afterward. On macOS/Linux use{' '}
                    <code className="rounded bg-white px-1">mv {generated.png_filename} {generated.html_filename}</code>. To batch-fix{' '}
                    <code>.html.png</code> files run <code className="rounded bg-white px-1">ren *.html.png *.html</code>.
                  </p>
                </div>

                <p>
                  <strong>2. Zero-terminal alternative:</strong> Send{' '}
                  <code className="rounded bg-white px-1 py-0.5">{generated.png_filename}</code> +{' '}
                  <a href="/api/offline-viewer" download="PixLocket_Viewer.html" className="font-semibold text-[#ea580c] underline">
                    PixLocket_Viewer.html
                  </a>{' '}
                  (included in the ZIP), or drop any <code>.png</code> / <code>.html.png</code> directly onto our{' '}
                  <strong>Unlock</strong> page.
                </p>
              </div>
            )}
          </div>
        </div>
      ) : (
        <div className="mt-4 flex items-center justify-between border-t border-[#e8ddd0] pt-3 font-mono text-[11px] text-[#6c5d58]">
          <span>Opaque iframe sandbox</span>
          <span>PNG · iTXt · HTML5</span>
        </div>
      )}
    </section>
  )
}
