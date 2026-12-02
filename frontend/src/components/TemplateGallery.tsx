import { useEffect, useRef, useState } from 'react'
import gsap from 'gsap'
import { ArrowUpRight, Check, Code2, Copy, Download, Eye, SlidersHorizontal } from 'lucide-react'
import { createSandboxUrlFromHtml, previewTemplate } from '../api'
import type { PayloadAudit, TemplateSpec } from '../types'
import { downloadBlob, prettyBytes } from '../utils/binary'

interface TemplateGalleryProps {
  templates: TemplateSpec[]
  onUseTemplate: (templateId: string, customValues: Record<string, string>) => void
}

export function TemplateGallery({ templates, onUseTemplate }: TemplateGalleryProps) {
  const [selectedId, setSelectedId] = useState<string>(templates[0]?.id ?? 'love-letter')
  const [categoryFilter, setCategoryFilter] = useState<string>('All')
  const [viewMode, setViewMode] = useState<'preview' | 'customize' | 'source'>('preview')
  const [customByTemplate, setCustomByTemplate] = useState<Record<string, Record<string, string>>>({})
  const [html, setHtml] = useState<string>('')
  const [previewUrl, setPreviewUrl] = useState<string | null>(null)
  const [audit, setAudit] = useState<PayloadAudit | null>(null)
  const [loading, setLoading] = useState(false)
  const [copied, setCopied] = useState(false)
  const stageRef = useRef<HTMLDivElement>(null)

  const categories = ['All', ...Array.from(new Set(templates.map((t) => t.category)))]
  const visibleTemplates =
    categoryFilter === 'All' ? templates : templates.filter((t) => t.category === categoryFilter)

  const active = templates.find((t) => t.id === selectedId) ?? templates[0]

  const getActiveValues = (spec: TemplateSpec): Record<string, string> => {
    const defaults: Record<string, string> = {}
    for (const f of spec.fields) defaults[f.key] = f.default
    return { ...defaults, ...(customByTemplate[spec.id] ?? {}) }
  }

  useEffect(() => {
    if (!active) return
    let cancelled = false
    const timer = setTimeout(() => {
      setLoading(true)
      const vals = getActiveValues(active)
      previewTemplate(active.id, vals)
        .then(async (res) => {
          if (cancelled) return
          setHtml(res.html)
          setAudit(res.audit)
          const url = await createSandboxUrlFromHtml(res.html)
          if (!cancelled) setPreviewUrl(url)
        })
        .finally(() => {
          if (!cancelled) setLoading(false)
        })
    }, 140)
    return () => {
      cancelled = true
      clearTimeout(timer)
    }
  }, [active, customByTemplate])

  useEffect(() => {
    const el = stageRef.current
    if (!el || viewMode === 'customize') return
    const reduced = window.matchMedia?.('(prefers-reduced-motion: reduce)').matches ?? false
    if (reduced) return
    gsap.fromTo(
      el,
      { clipPath: 'inset(0% 0% 100% 0%)', opacity: 0.7 },
      { clipPath: 'inset(0% 0% 0% 0%)', opacity: 1, duration: 0.55, ease: 'power3.out' }
    )
  }, [active?.id, viewMode])

  const handleCopy = () => {
    if (!html) return
    navigator.clipboard?.writeText(html).then(() => {
      setCopied(true)
      setTimeout(() => setCopied(false), 1800)
    })
  }

  const activeValues = active ? getActiveValues(active) : {}

  return (
    <>
      {/* Full-Bleed Darkroom Header Band */}
      <section className="dusk-dark-stage w-full border-b border-white/10 text-[#fff6ea]">
        <div className="mx-auto max-w-[1280px] px-5 py-12 sm:px-10">
          <p className="font-mono text-xs text-[#cbb6a6]">02 — Free template index ({templates.length})</p>
          <h1 className="font-display mt-3 text-[clamp(2.4rem,4.8vw,3.8rem)] font-extrabold leading-[0.96] tracking-[-0.03em]">
            Preview, customize, and inspect every template.
          </h1>
          <p className="mt-3 max-w-2xl text-sm leading-relaxed text-[#ecd8c6]">
            All {templates.length} templates are zero-dependency, offline-ready HTML5 experiences. Customize names,
            tracks, questions, or dates right here, inspect the rendered HTML, and send straight to Studio.
          </p>

          <div className="mt-7 flex flex-wrap gap-2">
            {categories.map((cat) => (
              <button
                key={cat}
                type="button"
                onClick={() => setCategoryFilter(cat)}
                className={`rounded-full border px-4 py-1.5 text-xs font-medium transition ${
                  categoryFilter === cat
                    ? 'border-transparent bg-gradient-to-r from-[#ea580c] to-[#f59e0b] text-white shadow-md shadow-[#ea580c]/25'
                    : 'border-white/15 bg-white/5 text-[#ecd8c6] hover:border-[#f59e0b]/60 hover:text-white'
                }`}
              >
                {cat}
              </button>
            ))}
          </div>
        </div>
      </section>

      {/* Index + Live Specimen Frame */}
      <section className="mx-auto max-w-[1280px] px-5 py-12 sm:px-10">
        <div className="grid grid-cols-1 gap-8 lg:grid-cols-12">
          {/* Index Rows */}
          <div className="lg:col-span-4">
            <div className="glass-light-card max-h-[680px] overflow-y-auto rounded-2xl">
              {visibleTemplates.map((tpl, idx) => {
                const isSelected = tpl.id === active?.id
                return (
                  <button
                    key={tpl.id}
                    type="button"
                    onClick={() => setSelectedId(tpl.id)}
                    className={`group flex w-full items-start justify-between gap-3 border-b border-[#e8ddd0] px-4 py-4 text-left transition last:border-b-0 ${
                      isSelected ? 'bg-[#0d0a0c] text-[#fff6ea]' : 'hover:bg-[#fff7ee]'
                    }`}
                  >
                    <div className="min-w-0">
                      <div className="flex items-center gap-2.5">
                        <span
                          className={`font-mono text-[11px] ${
                            isSelected ? 'text-[#ffb24d]' : 'text-[#ea580c]'
                          }`}
                        >
                          {String(idx + 1).padStart(2, '0')}
                        </span>
                        <span className="truncate text-sm font-bold">{tpl.name}</span>
                      </div>
                      <p
                        className={`mt-1 line-clamp-2 text-xs leading-relaxed ${
                          isSelected ? 'text-[#cbb6a6]' : 'text-[#6c5d58]'
                        }`}
                      >
                        {tpl.tagline}
                      </p>
                    </div>
                    <span
                      className={`mt-0.5 shrink-0 font-mono text-[10px] ${
                        isSelected ? 'text-[#fff6ea]' : 'text-[#6c5d58]'
                      }`}
                    >
                      {tpl.category.split(' ')[0]}
                    </span>
                  </button>
                )
              })}
            </div>
          </div>

          {/* Right Specimen Frame */}
          {active && (
            <div className="glass-light-card rounded-2xl p-5 sm:p-6 lg:col-span-8">
              <div className="flex flex-wrap items-start justify-between gap-4 border-b border-[#e8ddd0] pb-4">
                <div>
                  <span className="font-mono text-[11px] font-semibold text-[#ea580c]">{active.category}</span>
                  <h2 className="font-display mt-1 text-2xl font-bold text-[#171214]">{active.name}</h2>
                  <p className="mt-1 max-w-xl text-xs leading-relaxed text-[#6c5d58]">{active.description}</p>
                </div>

                <button
                  type="button"
                  onClick={() => onUseTemplate(active.id, activeValues)}
                  className="btn-slide inline-flex h-11 items-center gap-2 rounded-full bg-gradient-to-r from-[#ea580c] to-[#f59e0b] px-5 text-xs font-semibold text-white shadow-md shadow-[#ea580c]/25 transition hover:brightness-110"
                >
                  <span className="btn-label">Embed with Photo in Studio</span>
                  <ArrowUpRight className="btn-arrow h-4 w-4" />
                </button>
              </div>

              <div className="mt-4 flex flex-wrap items-center justify-between gap-3">
                <div className="inline-flex rounded-xl border border-[#e4d8ca] bg-[#faf4eb]/90 p-1">
                  <button
                    type="button"
                    onClick={() => setViewMode('preview')}
                    className={`inline-flex items-center gap-1.5 rounded-lg px-3.5 py-1.5 text-xs font-semibold transition ${
                      viewMode === 'preview' ? 'bg-[#0d0a0c] text-[#fff6ea]' : 'text-[#6c5d58] hover:text-[#171214]'
                    }`}
                  >
                    <Eye className="h-3.5 w-3.5" />
                    Live preview
                  </button>
                  <button
                    type="button"
                    onClick={() => setViewMode('customize')}
                    className={`inline-flex items-center gap-1.5 rounded-lg px-3.5 py-1.5 text-xs font-semibold transition ${
                      viewMode === 'customize'
                        ? 'bg-gradient-to-r from-[#ea580c] to-[#f59e0b] text-white'
                        : 'text-[#6c5d58] hover:text-[#171214]'
                    }`}
                  >
                    <SlidersHorizontal className="h-3.5 w-3.5" />
                    Customize ({active.fields.length})
                  </button>
                  <button
                    type="button"
                    onClick={() => setViewMode('source')}
                    className={`inline-flex items-center gap-1.5 rounded-lg px-3.5 py-1.5 text-xs font-semibold transition ${
                      viewMode === 'source' ? 'bg-[#0d0a0c] text-[#fff6ea]' : 'text-[#6c5d58] hover:text-[#171214]'
                    }`}
                  >
                    <Code2 className="h-3.5 w-3.5" />
                    Source HTML
                  </button>
                </div>

                <div className="flex items-center gap-2 font-mono text-[11px] text-[#6c5d58]">
                  {audit && (
                    <span>
                      {prettyBytes(audit.bytes)} · {audit.offline_ready ? 'Offline-ready' : 'External URLs'}
                    </span>
                  )}
                  <button
                    type="button"
                    onClick={handleCopy}
                    className="inline-flex items-center gap-1 rounded-full border border-[#e4d8ca] bg-[#faf4eb] px-3 py-1.5 text-xs font-medium text-[#171214] hover:border-[#ea580c]"
                  >
                    {copied ? <Check className="h-3.5 w-3.5 text-[#15803d]" /> : <Copy className="h-3.5 w-3.5" />}
                    {copied ? 'Copied' : 'Copy'}
                  </button>
                  <button
                    type="button"
                    onClick={() =>
                      html && downloadBlob(new Blob([html], { type: 'text/html;charset=utf-8' }), `${active.id}.html`)
                    }
                    className="inline-flex items-center gap-1 rounded-full border border-[#e4d8ca] bg-[#faf4eb] px-3 py-1.5 text-xs font-medium text-[#171214] hover:border-[#ea580c]"
                  >
                    <Download className="h-3.5 w-3.5" />
                    .html
                  </button>
                </div>
              </div>

              {viewMode === 'customize' ? (
                <div className="mt-4 space-y-3 rounded-xl border border-[#e4d8ca] bg-[#faf4eb]/90 p-5">
                  <div className="flex items-center justify-between border-b border-[#e4d8ca] pb-2.5">
                    <span className="text-xs font-semibold text-[#171214]">
                      Customize fields — updates live preview &amp; source immediately
                    </span>
                    <button
                      type="button"
                      onClick={() => setViewMode('preview')}
                      className="text-xs font-semibold text-[#ea580c] hover:underline"
                    >
                      View updated preview →
                    </button>
                  </div>
                  {active.fields.map((field) => {
                    const val = activeValues[field.key] ?? field.default
                    return (
                      <div key={field.key}>
                        <label htmlFor={`gal-${field.key}`} className="block text-xs font-medium text-[#3a2e2b]">
                          {field.label}
                        </label>
                        {field.kind === 'textarea' ? (
                          <textarea
                            id={`gal-${field.key}`}
                            rows={3}
                            maxLength={field.max_length}
                            value={val}
                            onChange={(e) =>
                              setCustomByTemplate((prev) => ({
                                ...prev,
                                [active.id]: { ...(prev[active.id] ?? {}), [field.key]: e.target.value },
                              }))
                            }
                            className="mt-1 w-full rounded-xl border border-[#e4d8ca] bg-white px-3 py-2 text-xs text-[#171214] outline-none focus:border-[#ea580c]"
                          />
                        ) : field.kind === 'select' ? (
                          <select
                            id={`gal-${field.key}`}
                            value={val}
                            onChange={(e) =>
                              setCustomByTemplate((prev) => ({
                                ...prev,
                                [active.id]: { ...(prev[active.id] ?? {}), [field.key]: e.target.value },
                              }))
                            }
                            className="mt-1 h-9 w-full rounded-xl border border-[#e4d8ca] bg-white px-3 text-xs text-[#171214] outline-none focus:border-[#ea580c]"
                          >
                            {field.options.map((opt) => (
                              <option key={opt} value={opt}>
                                {opt}
                              </option>
                            ))}
                          </select>
                        ) : (
                          <input
                            id={`gal-${field.key}`}
                            type="text"
                            maxLength={field.max_length}
                            value={val}
                            onChange={(e) =>
                              setCustomByTemplate((prev) => ({
                                ...prev,
                                [active.id]: { ...(prev[active.id] ?? {}), [field.key]: e.target.value },
                              }))
                            }
                            className="mt-1 h-9 w-full rounded-xl border border-[#e4d8ca] bg-white px-3 text-xs text-[#171214] outline-none focus:border-[#ea580c]"
                          />
                        )}
                      </div>
                    )
                  })}
                </div>
              ) : (
                <div ref={stageRef} className="mt-4 h-[490px] overflow-hidden rounded-xl border border-white/15 bg-[#0d0a0c]">
                  {loading ? (
                    <div className="grid h-full place-items-center font-mono text-xs text-[#cbb6a6]">
                      Rendering template…
                    </div>
                  ) : viewMode === 'preview' && previewUrl ? (
                    <iframe
                      title={`${active.name} live preview`}
                      src={previewUrl}
                      sandbox="allow-scripts allow-modals"
                      className="h-full w-full border-0"
                    />
                  ) : (
                    <pre className="h-full overflow-auto p-4 font-mono text-[11px] leading-relaxed text-[#e6e8ee]">
                      {html}
                    </pre>
                  )}
                </div>
              )}
            </div>
          )}
        </div>
      </section>
    </>
  )
}
