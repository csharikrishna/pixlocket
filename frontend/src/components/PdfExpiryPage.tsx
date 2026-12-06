import { useRef, useState } from 'react'
import { Check, Clock3, Download, FileText, ShieldAlert, UploadCloud, X } from 'lucide-react'

const MAX_BYTES = 3 * 1024 * 1024
const DURATIONS = [
  { value: 1, label: '1 minute (quick test)' },
  { value: 60, label: '1 hour' },
  { value: 1440, label: '1 day' },
  { value: 4320, label: '3 days' },
  { value: 10080, label: '7 days' },
  { value: 43200, label: '30 days' },
]

export function PdfExpiryPage() {
  const inputRef = useRef<HTMLInputElement | null>(null)
  const [file, setFile] = useState<File | null>(null)
  const [dragging, setDragging] = useState(false)
  const [minutes, setMinutes] = useState(4320)
  const [accepted, setAccepted] = useState(false)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [expires, setExpires] = useState('')
  const [result, setResult] = useState<Blob | null>(null)

  function resetResult() {
    setResult(null)
    setExpires('')
    setError('')
  }

  function selectFile(next: File | null) {
    resetResult()
    setAccepted(false)
    setFile(null)
    if (!next) return
    if (!next.name.toLowerCase().endsWith('.pdf') || next.size > MAX_BYTES || !next.size) {
      setError('Choose a non-empty PDF file no larger than 3 MB.')
      return
    }
    setFile(next)
  }

  async function generate() {
    if (!file || !accepted || busy) return
    resetResult()
    setBusy(true)
    try {
      const response = await fetch('/api/pdf-expiry?minutes=' + minutes, {
        method: 'POST',
        headers: { 'Content-Type': 'application/pdf' },
        body: file,
        cache: 'no-store',
      })
      if (!response.ok) {
        const body = await response.json().catch(() => null)
        throw new Error(typeof body?.detail === 'string' ? body.detail : 'PDF generation failed.')
      }
      if (!response.headers.get('content-type')?.startsWith('application/pdf')) {
        throw new Error('The server did not return a PDF.')
      }
      setExpires(response.headers.get('X-PixLocket-Expires-At') || '')
      setResult(await response.blob())
    } catch (e) {
      setError(e instanceof Error ? e.message : 'PDF generation failed.')
    } finally {
      setBusy(false)
    }
  }

  function download() {
    if (!result || !file) return
    const url = URL.createObjectURL(result)
    const anchor = document.createElement('a')
    anchor.href = url
    anchor.download = file.name.replace(/\.pdf$/i, '') + '-expiring.pdf'
    document.body.appendChild(anchor)
    anchor.click()
    anchor.remove()
    window.setTimeout(() => URL.revokeObjectURL(url), 1000)
  }

  return (
    <section className="dusk-dark-stage min-h-[78vh] px-5 py-12 text-[#fff6ea] sm:px-8 sm:py-20">
      <div className="mx-auto max-w-[1120px]">
        <div className="mb-10 max-w-2xl">
          <div className="inline-flex items-center gap-2 border border-[#ffb24d]/25 bg-[#ffb24d]/10 px-3 py-1 font-mono text-[11px] uppercase tracking-[0.2em] text-[#ffb24d]">
            <Clock3 className="h-3.5 w-3.5" />
            <span>PixLocket · Experimental Document Lab</span>
          </div>
          <h1 className="font-display mt-5 text-4xl font-bold tracking-tight text-[#fff8ee] sm:text-6xl">
            Time-limited PDFs.
          </h1>
          <p className="mt-4 text-base leading-relaxed text-[#d8c4b4]">
            Wrap static PDF pages inside a default-hidden optional-content layer with a fixed document-open expiry check. Designed for Adobe Acrobat Reader desktop with zero recipient software installation.
          </p>
        </div>

        <div className="grid gap-6 lg:grid-cols-[1.2fr_1fr]">
          <div className="glass-dark-card rounded-2xl p-6 sm:p-7">
            <div className="flex flex-wrap items-center justify-between gap-2 border-b border-white/10 pb-4">
              <h2 className="font-display flex items-center gap-2.5 text-xl font-bold text-[#fff8ee]">
                <FileText className="h-5 w-5 shrink-0 text-[#ffb24d]" /> Configure Expiring PDF
              </h2>
              <span className="shrink-0 font-mono text-[11px] uppercase tracking-[0.16em] text-[#a79586]">
                Max 3 MB · 100 pp
              </span>
            </div>

            <label className="mt-6 block text-xs font-semibold uppercase tracking-[0.16em] text-[#d8c4b4]" htmlFor="pdf-source">
              1. Source Static PDF
            </label>
            <div
              onDragOver={(e) => {
                e.preventDefault()
                if (!busy) setDragging(true)
              }}
              onDragLeave={() => setDragging(false)}
              onDrop={(e) => {
                e.preventDefault()
                setDragging(false)
                if (!busy) selectFile(e.dataTransfer.files?.[0] ?? null)
              }}
              className={`relative mt-2.5 rounded-xl border border-dashed p-5 transition-colors ${
                dragging
                  ? 'border-[#ffb24d] bg-[#ffb24d]/10'
                  : 'border-white/20 bg-[#130f13]/70 hover:border-[#ffb24d]/45'
              }`}
            >
              <input
                ref={inputRef}
                id="pdf-source"
                className="sr-only"
                type="file"
                accept=".pdf,application/pdf"
                disabled={busy}
                onChange={(e) => selectFile(e.target.files?.[0] ?? null)}
              />
              {!file ? (
                <button
                  type="button"
                  disabled={busy}
                  onClick={() => inputRef.current?.click()}
                  className="flex w-full cursor-pointer flex-col items-center justify-center gap-2 py-3 text-center"
                >
                  <div className="flex h-11 w-11 items-center justify-center rounded-xl border border-[#ffb24d]/30 bg-[#ea580c]/15 text-[#ffb24d]">
                    <UploadCloud className="h-5 w-5" />
                  </div>
                  <p className="text-sm font-medium text-[#fff6ea]">
                    Drop a PDF here or <span className="text-[#ffb24d] underline decoration-[#ffb24d]/50 underline-offset-4">browse files</span>
                  </p>
                  <p className="font-mono text-[11px] text-[#9b897b]">
                    Static documents only · No forms, encryption, or embedded scripts
                  </p>
                </button>
              ) : (
                <div className="flex items-center justify-between gap-3">
                  <div className="min-w-0">
                    <p className="truncate text-sm font-semibold text-[#fff8ee]">{file.name}</p>
                    <p className="font-mono mt-0.5 text-xs text-[#ffb24d]">
                      {(file.size / 1024).toFixed(1)} KB · Ready to wrap
                    </p>
                  </div>
                  <div className="flex shrink-0 items-center gap-2">
                    <button
                      type="button"
                      disabled={busy}
                      onClick={() => inputRef.current?.click()}
                      className="rounded-lg border border-white/15 bg-white/5 px-3 py-1.5 text-xs font-medium text-[#d8c4b4] hover:border-white/30 hover:text-white"
                    >
                      Replace
                    </button>
                    <button
                      type="button"
                      disabled={busy}
                      aria-label="Clear selected PDF"
                      onClick={() => selectFile(null)}
                      className="inline-flex h-8 w-8 items-center justify-center rounded-lg border border-white/15 bg-white/5 text-[#d8c4b4] hover:border-white/30 hover:text-white"
                    >
                      <X className="h-4 w-4" />
                    </button>
                  </div>
                </div>
              )}
            </div>

            <label htmlFor="pdf-duration" className="mt-6 block text-xs font-semibold uppercase tracking-[0.16em] text-[#d8c4b4]">
              2. Document Lifespan (UTC)
            </label>
            <select
              id="pdf-duration"
              disabled={busy}
              value={minutes}
              onChange={(e) => {
                setMinutes(Number(e.target.value))
                resetResult()
              }}
              className="mt-2.5 w-full rounded-xl border border-white/15 bg-[#130f13] px-3.5 py-3 text-sm text-[#fff6ea] focus:border-[#ffb24d] focus:outline-none"
            >
              {DURATIONS.map((d) => (
                <option key={d.value} value={d.value}>
                  {d.label}
                </option>
              ))}
            </select>

            <label className="mt-6 flex cursor-pointer items-start gap-3 rounded-xl border border-white/10 bg-white/[0.02] p-3.5 text-xs leading-relaxed text-[#d8c4b4]">
              <input
                type="checkbox"
                className="mt-0.5 h-4 w-4 shrink-0 accent-[#ea580c]"
                checked={accepted}
                disabled={busy}
                onChange={(e) => setAccepted(e.target.checked)}
              />
              <span>
                I understand this is an experimental visibility control, not encryption or DRM. A notice cover page is prepended, and links or navigation metadata are omitted.
              </span>
            </label>

            <button
              type="button"
              disabled={!file || !accepted || busy}
              onClick={generate}
              className="chamfer-a mt-6 flex w-full cursor-pointer items-center justify-center gap-2 bg-gradient-to-r from-[#ea580c] via-[#f59e0b] to-[#ffb24d] px-5 py-3.5 text-sm font-bold text-[#140d0a] shadow-lg transition hover:brightness-105 disabled:cursor-not-allowed disabled:opacity-40"
            >
              {busy ? 'Generating time-limited PDF…' : 'Generate time-limited PDF'}
            </button>

            {error && (
              <p role="alert" className="mt-4 rounded-xl border border-red-400/30 bg-red-950/35 px-4 py-3 text-sm text-red-200">
                {error}
              </p>
            )}

            {result && (
              <div role="status" className="mt-5 rounded-xl border border-[#ffb24d]/40 bg-[#ffb24d]/[0.07] p-4">
                <div className="flex items-start justify-between gap-3">
                  <div>
                    <p className="flex items-center gap-1.5 text-sm font-semibold text-[#fff8ee]">
                      <Check className="h-4 w-4 text-[#ffb24d]" /> Your time-limited PDF is ready
                    </p>
                    {expires && (
                      <p className="font-mono mt-1 text-xs text-[#d8c4b4]">
                        Expires {new Date(expires).toLocaleString()} (local time)
                      </p>
                    )}
                  </div>
                </div>
                <button
                  type="button"
                  onClick={download}
                  className="chamfer-sm mt-4 flex w-full cursor-pointer items-center justify-center gap-2 border border-[#ffb24d]/60 bg-[#171214] px-4 py-2.5 text-sm font-semibold text-[#ffb24d] hover:bg-[#ffb24d]/10"
                >
                  <Download className="h-4 w-4" /> Download expiring PDF
                </button>
              </div>
            )}
          </div>

          <div className="space-y-6">
            <div className="glass-dark-card rounded-2xl p-6">
              <h2 className="font-display flex items-center gap-2 text-lg font-bold text-[#fff8ee]">
                <Clock3 className="h-5 w-5 text-[#ffb24d]" /> How it works
              </h2>
              <p className="mt-3 text-sm leading-relaxed text-[#d8c4b4]">
                PixLocket prepends a visible expiry cover page and wraps all original pages inside an Optional Content Group (<code className="text-[#ffb24d]">/OCProperties</code>) whose default state is <code className="text-[#ffb24d]">OFF</code>.
              </p>
              <p className="mt-3 text-sm leading-relaxed text-[#d8c4b4]">
                A document-open JavaScript check compares the reader’s local clock against the embedded UTC deadline: before expiry it reveals the layer cleanly; after expiry it leaves original pages hidden and raises an alert.
              </p>
              <p className="font-mono mt-4 rounded-lg border border-white/10 bg-[#130f13] px-3 py-2 text-xs text-[#d8c4b4]">
                Target reader: Adobe Acrobat Reader desktop (JavaScript enabled).
              </p>
            </div>

            <div className="rounded-2xl border border-[#ea580c]/35 bg-[#ea580c]/[0.07] p-6">
              <h2 className="font-display flex items-center gap-2 text-lg font-bold text-[#ffb24d]">
                <ShieldAlert className="h-5 w-5" /> Important limitations
              </h2>
              <p className="mt-3 text-sm leading-relaxed text-[#d8c4b4]">
                This mechanism is experimental visibility control—not cryptographic DRM. Browser PDF viewers and JS-disabled readers may ignore the script and render blank or readable pages regardless of deadline.
              </p>
              <p className="mt-3 text-sm leading-relaxed text-[#d8c4b4]">
                Local clock edits, layer panels, raw extraction, or saving unlocked copies can defeat expiry. Uploads are converted in memory on the PixLocket server; do not upload confidential files, interactive forms, signatures, or attachments.
              </p>
            </div>
          </div>
        </div>
      </div>
    </section>
  )
}
