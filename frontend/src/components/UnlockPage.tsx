import { useEffect, useRef, useState } from 'react'
import gsap from 'gsap'
import {
  Binary,
  CheckCircle2,
  Download,
  FileDown,
  KeyRound,
  Maximize2,
  Minimize2,
  RotateCcw,
  Upload,
} from 'lucide-react'
import { createSandboxUrlFromHtml, extractPolyglot } from '../api'
import type { ExtractResponse } from '../types'
import { arrayBufferToBase64, downloadBlob, fileStem, MAX_IMAGE_BYTES, prettyBytes } from '../utils/binary'

export function UnlockPage() {
  const inputRef = useRef<HTMLInputElement>(null)
  const [selectedFile, setSelectedFile] = useState<File | null>(null)
  const [photoPreviewUrl, setPhotoPreviewUrl] = useState<string | null>(null)
  const [loading, setLoading] = useState(false)
  const [dragging, setDragging] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [result, setResult] = useState<ExtractResponse | null>(null)
  const [sandboxUrl, setSandboxUrl] = useState<string | null>(null)
  const [unlockState, setUnlockState] = useState<'locked' | 'unlocking' | 'unlocked'>('locked')
  const [fullscreen, setFullscreen] = useState(false)
  const [showChunks, setShowChunks] = useState(false)

  const shutterRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    return () => {
      if (photoPreviewUrl) URL.revokeObjectURL(photoPreviewUrl)
    }
  }, [photoPreviewUrl])

  useEffect(() => {
    const onPaste = (e: ClipboardEvent) => {
      const file = e.clipboardData?.files?.[0]
      if (file) {
        void unlockFile(file)
      }
    }
    window.addEventListener('paste', onPaste)
    return () => window.removeEventListener('paste', onPaste)
  }, [])

  const unlockFile = async (file: File | undefined | null) => {
    if (!file) return
    setSelectedFile(file)
    setResult(null)
    setSandboxUrl(null)
    setError(null)
    setShowChunks(false)
    setUnlockState('locked')

    const nextPhotoUrl = URL.createObjectURL(file)
    setPhotoPreviewUrl((prev) => {
      if (prev) URL.revokeObjectURL(prev)
      return nextPhotoUrl
    })

    if (file.size > MAX_IMAGE_BYTES) {
      setError('File exceeds the 16 MB limit.')
      return
    }

    setLoading(true)
    try {
      const b64 = arrayBufferToBase64(await file.arrayBuffer())
      const extracted = await extractPolyglot(b64)
      const url = await createSandboxUrlFromHtml(extracted.html)
      setResult(extracted)
      setSandboxUrl(url)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'No hidden PixLocket page found in this file.')
    } finally {
      setLoading(false)
    }
  }

  const handleOpenLocket = () => {
    if (!result || !sandboxUrl || unlockState !== 'locked') return
    const reduced = window.matchMedia?.('(prefers-reduced-motion: reduce)').matches ?? false
    if (reduced || !shutterRef.current) {
      setUnlockState('unlocked')
      return
    }

    setUnlockState('unlocking')
    const root = shutterRef.current
    const tl = gsap.timeline({
      onComplete: () => {
        setUnlockState('unlocked')
      },
    })

    tl.to(root.querySelector('.locket-key-icon'), {
      rotation: 90,
      scale: 1.18,
      duration: 0.3,
      ease: 'back.out(2.2)',
    })
      .to(
        root.querySelector('.locket-dial-ring'),
        { rotation: 140, scale: 1.05, duration: 0.38, ease: 'power3.out' },
        '<'
      )
      .to(
        root.querySelector('.locket-inner-ring'),
        { rotation: -90, duration: 0.38, ease: 'power3.out' },
        '<'
      )
      .to(
        root.querySelector('.locket-scanline'),
        { scaleY: 1, opacity: 1, duration: 0.24, ease: 'power2.out' },
        '<0.12'
      )
      .to(
        root.querySelector('.locket-flash'),
        { opacity: 0.8, scaleX: 1.35, duration: 0.2, ease: 'power2.out' },
        '<0.06'
      )
      .to(
        root.querySelector('.locket-overlay-ui'),
        { opacity: 0, scale: 0.92, duration: 0.24, ease: 'power2.inOut' },
        '>-0.04'
      )
      .to(
        root.querySelector('.locket-left-door'),
        { xPercent: -103, duration: 0.62, ease: 'power4.inOut' },
        '<0.04'
      )
      .to(
        root.querySelector('.locket-right-door'),
        { xPercent: 103, duration: 0.62, ease: 'power4.inOut' },
        '<'
      )
      .to(
        root.querySelector('.locket-scanline'),
        { opacity: 0, duration: 0.22, ease: 'power2.out' },
        '<0.16'
      )
      .to(
        root.querySelector('.locket-flash'),
        { opacity: 0, duration: 0.26, ease: 'power2.out' },
        '<'
      )
      .to(
        root.querySelector('.locket-underlay'),
        { scale: 1, opacity: 1, duration: 0.52, ease: 'power3.out' },
        '<'
      )
  }

  const handleReset = () => {
    setSelectedFile(null)
    setResult(null)
    setSandboxUrl(null)
    setError(null)
    setShowChunks(false)
    setFullscreen(false)
    setUnlockState('locked')
    setPhotoPreviewUrl((prev) => {
      if (prev) URL.revokeObjectURL(prev)
      return null
    })
  }

  const handleDownloadHtml = () => {
    if (!result || !selectedFile) return
    const blob = new Blob([result.html], { type: 'text/html;charset=utf-8' })
    downloadBlob(blob, `${fileStem(selectedFile.name)}_unlocked.html`)
  }

  return (
    <>
      {/* Full-Bleed Warm Dusk Unlocker Band */}
      <section className="dusk-dark-stage w-full border-b border-white/10 text-[#fff6ea]">
        <div className="mx-auto max-w-[1280px] px-5 py-12 sm:px-10">
          <div className="flex flex-col justify-between gap-6 border-b border-white/10 pb-8 sm:flex-row sm:items-end">
            <div>
              <p className="font-mono text-xs text-[#cbb6a6]">04 — Instant photo unlocker</p>
              <h1 className="font-display mt-3 text-[clamp(2.4rem,4.8vw,4rem)] font-extrabold leading-[0.95] tracking-[-0.03em]">
                Turn the key on any photo.
              </h1>
              <p className="mt-3 max-w-2xl text-sm leading-relaxed text-[#ecd8c6]">
                Drop any PixLocket image—even if Windows saved it as{' '}
                <code className="rounded bg-white/10 px-1.5 py-0.5 text-[#ffb24d]">.html.png</code>. Unlock the fluted
                locket shutter to reveal the hidden layer inside.
              </p>
            </div>

            <a
              href="/api/offline-viewer"
              download="PixLocket_Viewer.html"
              className="btn-slide inline-flex h-11 shrink-0 items-center gap-2 rounded-full border border-[#fbbf24]/35 bg-white/5 px-5 text-xs font-semibold text-[#fff6ea] backdrop-blur-md transition hover:border-[#fbbf24] hover:bg-white/10"
            >
              <Download className="h-3.5 w-3.5 text-[#ffb24d]" />
              <span className="btn-label">Download Offline Unlocker (.html)</span>
            </a>
          </div>

          {/* Stage 1: Glassmorphic Dropzone */}
          {!result && (
            <div className="mt-8">
              <div
                role="button"
                tabIndex={0}
                onClick={() => inputRef.current?.click()}
                onKeyDown={(e) => {
                  if (e.key === 'Enter' || e.key === ' ') {
                    e.preventDefault()
                    inputRef.current?.click()
                  }
                }}
                onDragEnter={(e) => {
                  e.preventDefault()
                  setDragging(true)
                }}
                onDragOver={(e) => {
                  e.preventDefault()
                  setDragging(true)
                }}
                onDragLeave={(e) => {
                  e.preventDefault()
                  setDragging(false)
                }}
                onDrop={(e) => {
                  e.preventDefault()
                  setDragging(false)
                  void unlockFile(e.dataTransfer.files?.[0])
                }}
                className={`glass-dark-card group flex min-h-[290px] cursor-pointer flex-col items-center justify-center rounded-2xl border border-dashed px-6 py-12 text-center transition duration-300 ${
                  dragging
                    ? 'border-[#f59e0b] bg-[#ea580c]/15 shadow-[0_0_50px_rgba(234,88,12,0.25)]'
                    : 'border-white/20 hover:border-[#f59e0b]/70'
                }`}
              >
                <input
                  ref={inputRef}
                  type="file"
                  className="hidden"
                  onChange={(e) => void unlockFile(e.target.files?.[0])}
                />
                <div className="mb-4 flex h-14 w-14 items-center justify-center rounded-full border border-[#f59e0b]/35 bg-[#ea580c]/15 text-[#ffb24d] transition group-hover:scale-105 group-hover:bg-[#ea580c]/25">
                  <Upload className="h-6 w-6" />
                </div>
                <h2 className="font-display text-2xl font-bold tracking-tight text-white">
                  {loading
                    ? 'Reading PNG chunks…'
                    : selectedFile
                      ? `Loading ${selectedFile.name}…`
                      : 'Drop your photo here to unlock'}
                </h2>
                <p className="mt-2 max-w-md text-xs leading-relaxed text-[#cbb6a6]">
                  Accepts any <code>.png</code>, <code>.html.png</code>, or renamed PixLocket file.
                </p>
                <span className="mt-5 inline-flex items-center rounded-full bg-gradient-to-r from-[#ea580c] to-[#f59e0b] px-6 py-2.5 text-xs font-semibold text-white shadow-lg shadow-[#ea580c]/30">
                  Choose Photo File
                </span>
              </div>

              {error && (
                <div className="mt-4 rounded-xl border border-[#ef4444]/40 bg-[#2a1215]/80 px-4 py-3 font-mono text-xs text-[#fca5a5] backdrop-blur">
                  {error}
                </div>
              )}
            </div>
          )}

          {/* Stage 2 + 3 Unified Zero-Blink Theater */}
          {result && (
            <div ref={shutterRef} className="mt-8 space-y-4">
              {/* Persistent Toolbar Bar */}
              <div className="glass-dark-card flex flex-wrap items-center justify-between gap-4 rounded-2xl p-4">
                <div className="flex items-center gap-3.5">
                  {photoPreviewUrl && (
                    <img
                      src={photoPreviewUrl}
                      alt={selectedFile?.name || 'PixLocket cover'}
                      className="h-12 w-12 rounded-xl border border-white/15 object-cover"
                    />
                  )}
                  <div>
                    <div className="flex flex-wrap items-center gap-2">
                      <span
                        className={`inline-flex items-center gap-1 rounded-full px-2.5 py-0.5 font-mono text-[10px] font-semibold ${
                          unlockState === 'unlocked'
                            ? 'bg-[#22c55e]/15 text-[#4ade80] ring-1 ring-[#4ade80]/30'
                            : 'bg-[#f59e0b]/20 text-[#ffb24d] ring-1 ring-[#f59e0b]/35'
                        }`}
                      >
                        {unlockState === 'unlocked' && <CheckCircle2 className="h-3 w-3" />}
                        {unlockState === 'unlocked' ? 'UNLOCKED' : 'LOCKET VERIFIED'}
                      </span>
                      <span className="text-sm font-bold text-white">{selectedFile?.name}</span>
                    </div>
                    <div className="mt-1 font-mono text-[11px] text-[#cbb6a6]">
                      {result.inspect.width}×{result.inspect.height} · {result.inspect.chunk_count} chunks ·{' '}
                      {prettyBytes(result.bytes)} hidden HTML
                    </div>
                  </div>
                </div>

                {unlockState === 'unlocked' ? (
                  <div className="flex flex-wrap items-center gap-2">
                    <button
                      type="button"
                      onClick={() => setShowChunks((v) => !v)}
                      className="inline-flex h-9 items-center gap-1.5 rounded-full border border-white/15 bg-white/5 px-3.5 text-xs font-medium text-[#fff6ea] hover:border-[#f59e0b]"
                    >
                      <Binary className="h-3.5 w-3.5" />
                      <span>{showChunks ? 'Hide Chunks' : 'Chunks'}</span>
                    </button>
                    <button
                      type="button"
                      onClick={handleDownloadHtml}
                      className="inline-flex h-9 items-center gap-1.5 rounded-full border border-white/15 bg-white/5 px-3.5 text-xs font-medium text-[#fff6ea] hover:border-[#f59e0b]"
                    >
                      <FileDown className="h-3.5 w-3.5" />
                      <span>Save .html</span>
                    </button>
                    <button
                      type="button"
                      onClick={() => setFullscreen(true)}
                      className="inline-flex h-9 items-center gap-1.5 rounded-full bg-gradient-to-r from-[#ea580c] to-[#f59e0b] px-4 text-xs font-semibold text-white shadow-md shadow-[#ea580c]/25 hover:brightness-110"
                    >
                      <Maximize2 className="h-3.5 w-3.5" />
                      <span>Full-screen</span>
                    </button>
                    <button
                      type="button"
                      onClick={handleReset}
                      className="inline-flex h-9 items-center gap-1.5 rounded-full border border-white/15 px-3.5 text-xs font-medium text-[#cbb6a6] hover:text-white"
                    >
                      <RotateCcw className="h-3.5 w-3.5" />
                      <span>Reset</span>
                    </button>
                  </div>
                ) : (
                  <div className="flex items-center gap-3">
                    <button
                      type="button"
                      onClick={() => setUnlockState('unlocked')}
                      className="font-mono text-xs text-[#ffb24d] hover:underline"
                    >
                      Open instantly
                    </button>
                    <button
                      type="button"
                      onClick={handleReset}
                      className="inline-flex h-9 items-center gap-1.5 rounded-full border border-white/15 px-3.5 text-xs font-medium text-[#cbb6a6] hover:text-white"
                    >
                      Choose another
                    </button>
                  </div>
                )}
              </div>

              {unlockState === 'unlocked' && showChunks && (
                <div className="glass-dark-card max-h-60 overflow-y-auto rounded-2xl p-4 font-mono text-[11px] text-[#ecd8c6]">
                  <div className="space-y-1.5">
                    {result.inspect.chunks.map((chunk) => (
                      <div
                        key={`${chunk.index}-${chunk.offset}`}
                        className="flex flex-wrap items-center justify-between gap-2 rounded-lg border border-white/10 bg-[#0d0a0c]/90 px-2.5 py-1.5"
                      >
                        <div className="flex items-center gap-2">
                          <span className="rounded bg-gradient-to-r from-[#ea580c] to-[#f59e0b] px-1.5 py-0.5 text-[10px] font-semibold text-white">
                            {chunk.type}
                          </span>
                          <span>{chunk.summary}</span>
                        </div>
                        <span className="text-[10px] text-[#ffb24d]">
                          @{chunk.offset} · {prettyBytes(chunk.length)} · {chunk.crc}
                        </span>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Persistent Viewport: Never unmounts iframe when shutter opens */}
              <div
                className={
                  fullscreen
                    ? 'fixed inset-0 z-50 flex flex-col bg-[#0d0a0c]'
                    : 'relative h-[520px] sm:h-[580px] overflow-hidden rounded-2xl border border-white/15 bg-[#0d0a0c] shadow-2xl'
                }
              >
                {fullscreen && (
                  <div className="flex items-center justify-between border-b border-white/10 bg-[#161116] px-4 py-2.5 text-xs text-white">
                    <span className="font-mono text-[11px] text-[#cbb6a6]">{selectedFile?.name}</span>
                    <button
                      type="button"
                      onClick={() => setFullscreen(false)}
                      className="inline-flex items-center gap-1.5 rounded-full border border-white/15 px-3 py-1 text-xs font-semibold hover:border-[#f59e0b]"
                    >
                      <Minimize2 className="h-3.5 w-3.5" />
                      Exit full-screen
                    </button>
                  </div>
                )}

                {sandboxUrl && (
                  <div
                    className={fullscreen ? 'locket-underlay flex-1 w-full' : 'locket-underlay h-full w-full'}
                    style={
                      unlockState === 'unlocked'
                        ? { transform: 'scale(1)', opacity: 1 }
                        : { transform: 'scale(0.96)', opacity: 0.72, transformOrigin: '50% 50%' }
                    }
                  >
                    <iframe
                      title="Unlocked PixLocket interactive reveal"
                      src={sandboxUrl}
                      sandbox="allow-scripts allow-modals"
                      className="h-full w-full border-0"
                    />
                  </div>
                )}

                {/* Fluted Photo Shutter Doors Overlay (unmounts cleanly only after animation ends) */}
                {unlockState !== 'unlocked' && (
                  <>
                    <div className="locket-left-door absolute inset-y-0 left-0 w-1/2 overflow-hidden border-r border-[#f59e0b]/35 bg-[#0d0a0c]">
                      {photoPreviewUrl && (
                        <img
                          src={photoPreviewUrl}
                          alt=""
                          aria-hidden="true"
                          className="h-full w-[200%] max-w-none object-cover opacity-70"
                        />
                      )}
                      <div
                        aria-hidden="true"
                        className="pointer-events-none absolute inset-0"
                        style={{
                          backgroundImage:
                            'repeating-linear-gradient(90deg, rgba(13,10,12,0.35) 0px, rgba(13,10,12,0.35) 2px, transparent 2px, transparent 18px), linear-gradient(90deg, rgba(13,10,12,0.45), rgba(234,88,12,0.12))',
                        }}
                      />
                    </div>

                    <div className="locket-right-door absolute inset-y-0 right-0 w-1/2 overflow-hidden border-l border-[#f59e0b]/35 bg-[#0d0a0c]">
                      {photoPreviewUrl && (
                        <img
                          src={photoPreviewUrl}
                          alt=""
                          aria-hidden="true"
                          className="h-full w-[200%] max-w-none -translate-x-1/2 object-cover opacity-70"
                        />
                      )}
                      <div
                        aria-hidden="true"
                        className="pointer-events-none absolute inset-0"
                        style={{
                          backgroundImage:
                            'repeating-linear-gradient(90deg, rgba(13,10,12,0.35) 0px, rgba(13,10,12,0.35) 2px, transparent 2px, transparent 18px), linear-gradient(270deg, rgba(13,10,12,0.45), rgba(245,158,11,0.12))',
                        }}
                      />
                    </div>

                    <div
                      className="locket-flash pointer-events-none absolute inset-y-0 left-1/2 w-24 -translate-x-1/2 bg-gradient-to-r from-transparent via-[#f59e0b]/35 to-transparent opacity-0 blur-md"
                      style={{ transformOrigin: '50% 50%' }}
                    />
                    <div
                      className="locket-scanline pointer-events-none absolute inset-y-0 left-1/2 w-[3px] -translate-x-1/2 bg-gradient-to-b from-transparent via-[#ffb24d] to-transparent opacity-0 shadow-[0_0_24px_rgba(245,158,11,0.9)]"
                      style={{ transformOrigin: '50% 50%', transform: 'scaleY(0)' }}
                    />

                    {/* Center Mechanical Optical Dial & Key Action */}
                    <div className="locket-overlay-ui absolute inset-0 z-10 flex flex-col items-center justify-center bg-[#0d0a0c]/35 px-6 text-center backdrop-blur-[2px]">
                      <div className="relative flex flex-col items-center">
                        <div className="relative flex h-44 w-44 items-center justify-center">
                          <svg
                            viewBox="0 0 180 180"
                            className="locket-dial-ring pointer-events-none absolute inset-0 h-full w-full transition-transform duration-500"
                            aria-hidden="true"
                          >
                            <circle
                              cx="90"
                              cy="90"
                              r="82"
                              fill="none"
                              stroke="rgba(255, 246, 234, 0.22)"
                              strokeWidth="1.2"
                              strokeDasharray="3 6"
                            />
                            <circle
                              cx="90"
                              cy="90"
                              r="74"
                              fill="none"
                              stroke="rgba(245, 158, 11, 0.6)"
                              strokeWidth="2.2"
                              strokeDasharray="40 20"
                            />
                          </svg>

                          <div className="locket-inner-ring pointer-events-none absolute inset-5 rounded-full border border-dashed border-[#ffb24d]/45" />

                          <button
                            type="button"
                            disabled={unlockState === 'unlocking' || !sandboxUrl}
                            onClick={handleOpenLocket}
                            aria-label="Turn key and unlock hidden photo layer"
                            className="group relative flex h-24 w-24 items-center justify-center rounded-full border border-[#ffb24d]/70 bg-gradient-to-br from-[#ea580c] to-[#f59e0b] text-white shadow-[0_0_40px_rgba(234,88,12,0.55)] transition duration-300 hover:scale-105 hover:shadow-[0_0_55px_rgba(245,158,11,0.8)] disabled:opacity-60"
                          >
                            <KeyRound className="locket-key-icon h-9 w-9 text-[#fff6ea] drop-shadow" />
                          </button>
                        </div>

                        <button
                          type="button"
                          disabled={unlockState === 'unlocking' || !sandboxUrl}
                          onClick={handleOpenLocket}
                          className="mt-4 inline-flex items-center gap-2 rounded-full border border-white/15 bg-[#0d0a0c]/88 px-6 py-2.5 text-sm font-semibold text-[#fff6ea] backdrop-blur-md transition hover:border-[#ffb24d] hover:text-[#ffb24d] disabled:opacity-60"
                        >
                          {unlockState === 'unlocking' ? 'Unlocking photo locket…' : 'Turn Key & Unlock Photo'}
                        </button>
                        <p className="mt-2 font-mono text-[11px] text-[#ecd8c6]/85">
                          Click the key dial to unseal and open the hidden page
                        </p>
                      </div>
                    </div>
                  </>
                )}
              </div>
            </div>
          )}
        </div>
      </section>

      {/* Light Warm Dusk How-It-Works Strip */}
      <section className="mx-auto max-w-[1280px] px-5 py-12 sm:px-10">
        <div className="grid grid-cols-1 gap-6 md:grid-cols-3">
          <div className="glass-light-card rounded-2xl p-6">
            <span className="font-mono text-xs font-semibold text-[#ea580c]">01 · Zero-Rename</span>
            <h3 className="mt-2 text-base font-bold text-[#171214]">Ignores extension quirks</h3>
            <p className="mt-1.5 text-sm leading-relaxed text-[#6c5d58]">
              Even if Windows saved it as <code>photo.html.png</code>, PixLocket reads the internal PNG bytes directly —
              or rename via <code>ren photo.png photo.html</code>.
            </p>
          </div>
          <div className="glass-light-card rounded-2xl p-6">
            <span className="font-mono text-xs font-semibold text-[#ea580c]">02 · Terminal Rename</span>
            <h3 className="mt-2 text-base font-bold text-[#171214]">Use ren instead of Explorer GUI</h3>
            <p className="mt-1.5 text-sm leading-relaxed text-[#6c5d58]">
              Open <code>cmd</code> in the folder and run <code>ren photo.png photo.html</code> (or{' '}
              <code>ren *.html.png *.html</code>) — far more reliable than Windows Explorer file renaming.
            </p>
          </div>
          <div className="glass-light-card rounded-2xl p-6">
            <span className="font-mono text-xs font-semibold text-[#ea580c]">03 · Verified Sandbox</span>
            <h3 className="mt-2 text-base font-bold text-[#171214]">CRC32 checked &amp; isolated</h3>
            <p className="mt-1.5 text-sm leading-relaxed text-[#6c5d58]">
              Every PNG chunk checksum is verified before mounting inside an opaque-origin sandbox with strict CSP.
            </p>
          </div>
        </div>
      </section>
    </>
  )
}
