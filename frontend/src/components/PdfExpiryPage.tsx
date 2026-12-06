import { useRef, useState } from 'react'
import { Check, Clock3, Download, FileText, Globe, ShieldAlert, UploadCloud, X } from 'lucide-react'

const MAX_BYTES = 10 * 1024 * 1024
const DURATIONS = [
  { value: 1, label: '1 minute (quick test)' },
  { value: 60, label: '1 hour' },
  { value: 1440, label: '1 day' },
  { value: 4320, label: '3 days' },
  { value: 10080, label: '7 days' },
  { value: 43200, label: '30 days' },
]

type ExpiryTarget = 'browser' | 'acrobat'

function escapeHtml(text: string): string {
  return text
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;')
}

function safeJsonForScript(value: unknown): string {
  return JSON.stringify(value)
    .replace(/</g, '\\u003c')
    .replace(/>/g, '\\u003e')
    .replace(/&/g, '\\u0026')
    .replace(/\u2028/g, '\\u2028')
    .replace(/\u2029/g, '\\u2029')
}

async function fileToBase64(file: File): Promise<string> {
  const bytes = new Uint8Array(await file.arrayBuffer())
  if (bytes.length < 5 || String.fromCharCode(...bytes.slice(0, 5)) !== '%PDF-') {
    throw new Error('Selected file is not a valid PDF document.')
  }
  const chunks: string[] = []
  const step = 0x8000
  for (let i = 0; i < bytes.length; i += step) {
    chunks.push(String.fromCharCode(...bytes.subarray(i, i + step)))
  }
  return btoa(chunks.join(''))
}

function buildBrowserTimedHtmlClient(b64: string, filename: string, minutes: number): { html: string; expiresIso: string } {
  const deadlineMs = Math.floor(Date.now() / 1000) * 1000 + minutes * 60 * 1000
  const expiresIso = new Date(deadlineMs).toISOString()
  const safeTitle = escapeHtml(filename || 'document.pdf')
  const metaJson = safeJsonForScript({
    filename: filename || 'document.pdf',
    expiresAtMs: deadlineMs,
    expiresIso,
  })
  const html = `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>${safeTitle} — PixLocket Timed PDF</title>
<style>
  * { box-sizing: border-box; }
  html, body { margin: 0; height: 100%; background: #0d0a0c; color: #fff6ea; font-family: system-ui, -apple-system, sans-serif; }
  .bar { height: 50px; padding: 0 18px; display: flex; align-items: center; justify-content: space-between; gap: 12px; background: #161116; border-bottom: 1px solid rgba(255, 178, 77, 0.25); }
  .brand { font-size: 13px; font-weight: 700; letter-spacing: 0.04em; color: #ffb24d; white-space: nowrap; }
  .meta { font-size: 13px; color: #d8c4b4; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .timer { font-family: ui-monospace, monospace; font-size: 13px; font-weight: 600; padding: 5px 10px; border: 1px solid rgba(255, 178, 77, 0.4); background: rgba(234, 88, 12, 0.14); color: #ffb24d; white-space: nowrap; }
  #stage { height: calc(100vh - 50px); width: 100%; display: flex; align-items: center; justify-content: center; }
  iframe { width: 100%; height: 100%; border: 0; background: #1d1a1d; }
  .expired-card { max-width: 480px; margin: 24px; padding: 28px; border-radius: 16px; border: 1px solid rgba(234, 88, 12, 0.45); background: #161116; text-align: center; }
  .expired-card h1 { margin: 0 0 10px; font-size: 24px; color: #ffb24d; }
  .expired-card p { margin: 8px 0; font-size: 14px; line-height: 1.55; color: #d8c4b4; }
</style>
</head>
<body>
<header class="bar">
  <span class="brand">PIXLOCKET · TIMED READER</span>
  <span id="doc-name" class="meta"></span>
  <span id="countdown" class="timer">Checking deadline…</span>
</header>
<main id="stage"></main>
<script id="pdf-meta" type="application/json">${metaJson}</script>
<script id="pdf-payload" type="text/plain">${b64}</script>
<script>
(function () {
  var meta = JSON.parse(document.getElementById('pdf-meta').textContent);
  var payloadEl = document.getElementById('pdf-payload');
  var stage = document.getElementById('stage');
  var timerEl = document.getElementById('countdown');
  document.getElementById('doc-name').textContent = meta.filename;
  var blobUrl = null;
  var tickId = null;

  function showExpired() {
    if (tickId !== null) {
      clearInterval(tickId);
      tickId = null;
    }
    if (blobUrl) {
      try { URL.revokeObjectURL(blobUrl); } catch (e) {}
      blobUrl = null;
    }
    if (payloadEl) payloadEl.textContent = '';
    timerEl.textContent = 'EXPIRED';
    stage.innerHTML = '';
    var card = document.createElement('div');
    card.className = 'expired-card';
    var h = document.createElement('h1');
    h.textContent = 'Document expired';
    var p1 = document.createElement('p');
    p1.textContent = 'The viewing window ended on ' + new Date(meta.expiresAtMs).toLocaleString() + '.';
    var p2 = document.createElement('p');
    p2.textContent = 'Contact the sender for a fresh copy. (Experimental browser visibility lock; not DRM.)';
    card.appendChild(h);
    card.appendChild(p1);
    card.appendChild(p2);
    stage.appendChild(card);
  }

  function fmtLeft(ms) {
    var s = Math.max(0, Math.ceil(ms / 1000));
    var h = Math.floor(s / 3600);
    var m = Math.floor((s % 3600) / 60);
    var sec = s % 60;
    return (h > 0 ? String(h).padStart(2, '0') + ':' : '') + String(m).padStart(2, '0') + ':' + String(sec).padStart(2, '0');
  }

  if (Date.now() >= meta.expiresAtMs) {
    showExpired();
    return;
  }

  var bin = atob(payloadEl.textContent.trim());
  var bytes = new Uint8Array(bin.length);
  for (var i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
  blobUrl = URL.createObjectURL(new Blob([bytes], { type: 'application/pdf' }));
  var frame = document.createElement('iframe');
  frame.title = meta.filename;
  frame.src = blobUrl;
  stage.appendChild(frame);

  function updateClock() {
    var rem = meta.expiresAtMs - Date.now();
    if (rem <= 0) {
      showExpired();
      return;
    }
    timerEl.textContent = 'EXPIRES IN ' + fmtLeft(rem);
  }
  updateClock();
  tickId = setInterval(updateClock, 500);
})();
</script>
</body>
</html>`
  return { html, expiresIso }
}

export function PdfExpiryPage() {
  const inputRef = useRef<HTMLInputElement | null>(null)
  const [file, setFile] = useState<File | null>(null)
  const [dragging, setDragging] = useState(false)
  const [target, setTarget] = useState<ExpiryTarget>('browser')
  const [minutes, setMinutes] = useState(4320)
  const [accepted, setAccepted] = useState(false)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [expires, setExpires] = useState('')
  const [result, setResult] = useState<{ blob: Blob; ext: 'html' | 'pdf' } | null>(null)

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
      setError('Choose a non-empty PDF file no larger than 10 MB.')
      return
    }
    setFile(next)
  }

  async function generate() {
    if (!file || !accepted || busy) return
    resetResult()
    setBusy(true)
    try {
      if (target === 'browser') {
        const b64 = await fileToBase64(file)
        const { html, expiresIso } = buildBrowserTimedHtmlClient(b64, file.name, minutes)
        setExpires(expiresIso)
        setResult({ blob: new Blob([html], { type: 'text/html;charset=utf-8' }), ext: 'html' })
      } else {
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
        setResult({ blob: await response.blob(), ext: 'pdf' })
      }
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Generation failed.')
    } finally {
      setBusy(false)
    }
  }

  function download() {
    if (!result || !file) return
    const url = URL.createObjectURL(result.blob)
    const anchor = document.createElement('a')
    anchor.href = url
    anchor.download =
      file.name.replace(/\.pdf$/i, '') + (result.ext === 'html' ? '-timed.html' : '-expiring.pdf')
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
            Set an expiry timer on PDFs up to 10 MB. Choose the Browser Timed HTML edition for Chrome, Edge, Firefox, or Brave, or export an OCG-layered PDF for Adobe Acrobat Reader desktop.
          </p>
        </div>

        <div className="mb-6 rounded-2xl border border-[#ffb24d]/40 bg-[#ffb24d]/[0.07] p-5">
          <h2 className="font-display text-xl font-bold text-[#fff8ee]">Hosted first-open expiry</h2>
          <p className="mt-2 text-sm text-[#d8c4b4]">Share a normal PDF access ticket or link. The server starts the countdown automatically when the recipient opens the reading link, preserves it across reopening and denies new pages after expiry. Internet and a configured persistent server required.</p>
          <a href="/api/timed-reader" className="mt-4 inline-flex rounded-lg border border-[#ffb24d] px-4 py-2 text-sm font-semibold text-[#ffb24d]">Open hosted timed reader →</a>
        </div>
        <div className="grid gap-6 lg:grid-cols-[1.2fr_1fr]">
          <div className="glass-dark-card rounded-2xl p-6 sm:p-7">
            <div className="flex flex-wrap items-center justify-between gap-2 border-b border-white/10 pb-4">
              <h2 className="font-display flex items-center gap-2.5 text-xl font-bold text-[#fff8ee]">
                <FileText className="h-5 w-5 shrink-0 text-[#ffb24d]" /> Configure Expiring PDF
              </h2>
              <span className="shrink-0 font-mono text-[11px] uppercase tracking-[0.16em] text-[#a79586]">
                Max 10 MB · {target === 'browser' ? 'Any pages' : '500 pp max'}
              </span>
            </div>

            <label className="mt-6 block text-xs font-semibold uppercase tracking-[0.16em] text-[#d8c4b4]" htmlFor="pdf-source">
              1. Source PDF (up to 10 MB)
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
                    Up to 10 MB · Browser HTML runs offline client-side
                  </p>
                </button>
              ) : (
                <div className="flex items-center justify-between gap-3">
                  <div className="min-w-0">
                    <p className="truncate text-sm font-semibold text-[#fff8ee]">{file.name}</p>
                    <p className="font-mono mt-0.5 text-xs text-[#ffb24d]">
                      {(file.size / 1024 / 1024 >= 1 ? `${(file.size / 1024 / 1024).toFixed(2)} MB` : `${(file.size / 1024).toFixed(1)} KB`)} · Ready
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

            <span className="mt-6 block text-xs font-semibold uppercase tracking-[0.16em] text-[#d8c4b4]">
              2. Target Viewer Mode
            </span>
            <div className="mt-2.5 grid gap-2.5 sm:grid-cols-2">
              <button
                type="button"
                disabled={busy}
                onClick={() => {
                  setTarget('browser')
                  resetResult()
                }}
                className={`rounded-xl border p-3.5 text-left transition ${
                  target === 'browser'
                    ? 'border-[#ffb24d] bg-[#ffb24d]/12 text-[#fff8ee]'
                    : 'border-white/15 bg-[#130f13]/70 text-[#d8c4b4] hover:border-white/30'
                }`}
              >
                <div className="flex items-center gap-2 text-sm font-semibold">
                  <Globe className="h-4 w-4 text-[#ffb24d]" />
                  <span>Browser Timed (.html)</span>
                </div>
                <p className="mt-1 text-xs text-[#b5a395]">
                  Works in Chrome, Edge, Firefox, Brave. Live countdown + auto-lock on reopen.
                </p>
              </button>
              <button
                type="button"
                disabled={busy}
                onClick={() => {
                  setTarget('acrobat')
                  resetResult()
                }}
                className={`rounded-xl border p-3.5 text-left transition ${
                  target === 'acrobat'
                    ? 'border-[#ffb24d] bg-[#ffb24d]/12 text-[#fff8ee]'
                    : 'border-white/15 bg-[#130f13]/70 text-[#d8c4b4] hover:border-white/30'
                }`}
              >
                <div className="flex items-center gap-2 text-sm font-semibold">
                  <FileText className="h-4 w-4 text-[#ffb24d]" />
                  <span>Acrobat OCG (.pdf)</span>
                </div>
                <p className="mt-1 text-xs text-[#b5a395]">
                  PDF-native layer + JS. Requires Adobe Acrobat Reader desktop.
                </p>
              </button>
            </div>

            <label htmlFor="pdf-duration" className="mt-6 block text-xs font-semibold uppercase tracking-[0.16em] text-[#d8c4b4]">
              3. Document Lifespan (UTC)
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
                I understand this is an experimental visibility control, not encryption or DRM.
                {target === 'acrobat'
                  ? ' A notice cover page is prepended, and links or navigation metadata are omitted.'
                  : ' Inspecting the HTML source or altering the system clock can reveal the embedded PDF.'}
              </span>
            </label>

            <button
              type="button"
              disabled={!file || !accepted || busy}
              onClick={generate}
              className="chamfer-a mt-6 flex w-full cursor-pointer items-center justify-center gap-2 bg-gradient-to-r from-[#ea580c] via-[#f59e0b] to-[#ffb24d] px-5 py-3.5 text-sm font-bold text-[#140d0a] shadow-lg transition hover:brightness-105 disabled:cursor-not-allowed disabled:opacity-40"
            >
              {busy
                ? 'Preparing time-limited output…'
                : target === 'browser'
                  ? 'Generate browser timed HTML'
                  : 'Generate time-limited PDF'}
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
                      <Check className="h-4 w-4 text-[#ffb24d]" />
                      {result.ext === 'html' ? 'Your browser timed file is ready' : 'Your time-limited PDF is ready'}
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
                  <Download className="h-4 w-4" />
                  {result.ext === 'html' ? 'Download timed HTML (open in any browser)' : 'Download expiring PDF'}
                </button>
              </div>
            )}
          </div>

          <div className="space-y-6">
            <div className="glass-dark-card rounded-2xl p-6">
              <h2 className="font-display flex items-center gap-2 text-lg font-bold text-[#fff8ee]">
                <Clock3 className="h-5 w-5 text-[#ffb24d]" /> How both modes work
              </h2>
              <p className="mt-3 text-sm leading-relaxed text-[#d8c4b4]">
                <strong className="text-[#fff8ee]">Browser Timed (.html):</strong> Built 100% locally in your browser up to 10 MB. Displays the PDF natively with a live countdown banner until the UTC deadline, then destroys the blob view and shows a locked notice immediately on reopen.
              </p>
              <p className="mt-3 text-sm leading-relaxed text-[#d8c4b4]">
                <strong className="text-[#fff8ee]">Acrobat OCG (.pdf):</strong> Prepends a cover notice and puts static pages inside an Optional Content Group (<code className="text-[#ffb24d]">/BaseState /OFF</code>) toggled at open time by Adobe Acrobat JavaScript.
              </p>
              <p className="font-mono mt-4 rounded-lg border border-white/10 bg-[#130f13] px-3 py-2 text-xs text-[#d8c4b4]">
                No Adobe Acrobat? Use Browser Timed (.html) for Chrome, Edge, Firefox, or Brave.
              </p>
            </div>

            <div className="rounded-2xl border border-[#ea580c]/35 bg-[#ea580c]/[0.07] p-6">
              <h2 className="font-display flex items-center gap-2 text-lg font-bold text-[#ffb24d]">
                <ShieldAlert className="h-5 w-5" /> Important limitations
              </h2>
              <p className="mt-3 text-sm leading-relaxed text-[#d8c4b4]">
                Raw <code className="text-[#ffb24d]">.pdf</code> files opened directly in browser PDF viewers do not run Acrobat <code className="text-[#ffb24d]">doc.getOCGs()</code> scripts. Neither mode is cryptographic DRM: system clock edits, DevTools/source inspection, layer panels, or raw byte extraction can defeat offline expiry.
              </p>
              <p className="mt-3 text-sm leading-relaxed text-[#d8c4b4]">
                Browser Timed (.html) stays 100% client-side; Acrobat OCG (.pdf) uploads to the PixLocket server (local server allows 10 MB; hosted Vercel serverless caps HTTP payloads around 4.5 MB). Do not use either mode for secrets.
              </p>
            </div>
          </div>
        </div>
      </div>
    </section>
  )
}
