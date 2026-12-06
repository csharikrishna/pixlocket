import { useState } from 'react'
import { Clock3, Download, FileText, ShieldAlert } from 'lucide-react'

const MAX_BYTES = 3 * 1024 * 1024
const DURATIONS = [
  { value: 1, label: '1 minute (test)' },
  { value: 60, label: '1 hour' },
  { value: 1440, label: '1 day' },
  { value: 4320, label: '3 days' },
  { value: 10080, label: '7 days' },
  { value: 43200, label: '30 days' },
]

export function PdfExpiryPage() {
  const [file, setFile] = useState<File | null>(null)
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
    <section className="dusk-dark-stage min-h-[75vh] px-5 py-12 text-[#fff6ea] sm:px-8 sm:py-20">
      <div className="mx-auto max-w-[1080px]">
        <div className="mb-10 max-w-2xl">
          <p className="mb-3 font-mono text-xs uppercase tracking-widest text-[#ffb24d]">PixLocket / Document lab</p>
          <h1 className="font-display text-4xl font-bold tracking-tight sm:text-6xl">Time-limited PDFs.</h1>
          <p className="mt-4 text-[#d8c4b4]">Create a downloadable PDF that checks its expiry when opened in a compatible desktop reader. No installation on the recipient’s system beyond the reader.</p>
        </div>
        <div className="grid gap-6 lg:grid-cols-[1.2fr_1fr]">
          <div className="rounded-2xl border border-white/15 bg-white/[0.04] p-6">
            <h2 className="flex items-center gap-2 text-xl font-semibold"><FileText className="h-5 w-5 text-[#ffb24d]" /> Configure PDF</h2>
            <label className="mt-6 block text-sm font-medium" htmlFor="pdf-source">Source PDF (3 MB max, static documents only)</label>
            <input id="pdf-source" className="mt-2 block w-full rounded-lg border border-dashed border-white/25 p-4 text-sm" type="file" accept=".pdf,application/pdf" disabled={busy} onChange={e => selectFile(e.target.files?.[0] ?? null)} />
            {file && <p className="mt-2 break-all text-sm text-[#d8c4b4]">{file.name} · {(file.size / 1024).toFixed(1)} KB</p>}
            <label htmlFor="pdf-duration" className="mt-6 block text-sm font-medium">Lifespan from generation (UTC)</label>
            <select id="pdf-duration" disabled={busy} value={minutes} onChange={e => { setMinutes(Number(e.target.value)); resetResult() }} className="mt-2 w-full rounded-lg border border-white/20 bg-[#130f13] p-3">
              {DURATIONS.map(d => <option key={d.value} value={d.value}>{d.label}</option>)}
            </select>
            <label className="mt-6 flex items-start gap-3 text-sm text-[#d8c4b4]">
              <input type="checkbox" className="mt-1 accent-[#ffb24d]" checked={accepted} disabled={busy} onChange={e => setAccepted(e.target.checked)} />
              <span>I understand this is an experimental visibility control, not encryption. The output has a notice page; links and document navigation metadata are not retained.</span>
            </label>
            <button type="button" disabled={!file || !accepted || busy} onClick={generate} className="mt-6 w-full rounded-lg bg-[#ffb24d] px-4 py-3 font-semibold text-[#171214] disabled:opacity-40">{busy ? 'Generating…' : 'Generate time-limited PDF'}</button>
            {error && <p role="alert" className="mt-4 break-words text-sm text-red-300">{error}</p>}
            {result && <div role="status" className="mt-5 rounded-lg border border-[#ffb24d]/40 p-4">
              <p className="font-semibold">Your PDF is ready.</p>
              {expires && <p className="mt-1 text-sm text-[#d8c4b4]">Expires {new Date(expires).toLocaleString()} (your local time)</p>}
              <button type="button" onClick={download} className="mt-4 flex w-full items-center justify-center gap-2 rounded-lg border border-[#ffb24d] p-3 text-[#ffb24d]"><Download className="h-4 w-4" /> Download PDF</button>
            </div>}
          </div>
          <div className="space-y-6">
            <div className="rounded-2xl border border-white/15 bg-white/[0.04] p-6">
              <h2 className="flex items-center gap-2 text-xl font-semibold"><Clock3 className="h-5 w-5 text-[#ffb24d]" /> How it works</h2>
              <p className="mt-4 text-sm leading-relaxed text-[#d8c4b4]">The generated PDF includes a visible expiry notice and an optional-content layer containing the original pages. A fixed document-open script attempts to reveal those pages before expiry; after expiry it keeps them hidden and shows an alert.</p>
              <p className="mt-3 text-sm leading-relaxed text-[#d8c4b4]">Target reader: Adobe Acrobat Reader desktop with JavaScript enabled. Try the one-minute preset and reopen the downloaded file after expiry.</p>
            </div>
            <div className="rounded-2xl border border-[#ffb24d]/30 bg-[#ffb24d]/5 p-6">
              <h2 className="flex items-center gap-2 font-semibold text-[#ffb24d]"><ShieldAlert className="h-5 w-5" /> Important limitations</h2>
              <p className="mt-3 text-sm leading-relaxed text-[#d8c4b4]">Other viewers may show blank or readable pages regardless of the deadline. Local clock changes, layer controls, extraction and saved copies can defeat the expiry. Do not share confidential data this way. No file is deleted, and no background process or tracking is installed.</p>
              <p className="mt-3 text-sm leading-relaxed text-[#d8c4b4]">Uploads are sent to the configured PixLocket backend for in-memory conversion; do not upload sensitive documents. Forms, signatures, attachments and interactive PDFs are not supported.</p>
            </div>
          </div>
        </div>
      </div>
    </section>
  )
}
