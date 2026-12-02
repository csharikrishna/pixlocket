import { useState } from 'react'

interface WalkthroughStep {
  id: string
  num: string
  title: string
  chunk: string
  hex: string
  photoView: string
  browserView: string
  note: string
}

const WALKTHROUGH: WalkthroughStep[] = [
  {
    id: 'sig',
    num: '01',
    title: 'PNG Magic Signature',
    chunk: 'Signature (8 B)',
    hex: '89 50 4E 47 0D 0A 1A 0A',
    photoView: 'Confirms this file is a valid PNG datastream and starts chunk parsing.',
    browserView: 'Sees 8 stray non-tag bytes before any < tag and buffers them as harmless text.',
    note: 'Every PNG on earth starts with these exact 8 bytes.',
  },
  {
    id: 'ihdr',
    num: '02',
    title: 'Image Header (IHDR)',
    chunk: 'IHDR (13 B + CRC32)',
    hex: '00 00 00 0D 49 48 44 52 00 00 03 E8 00 00 02 6C 08 02 00 00 00',
    photoView: 'Allocates a 1000×620 RGB pixel canvas from IHDR dimensions.',
    browserView: 'Payload starts with `>` to cleanly close any accidental `<` byte in IHDR.',
    note: 'Must always be the first chunk after the signature.',
  },
  {
    id: 'itxt',
    num: '03',
    title: 'Injected PixLocket Layer (iTXt)',
    chunk: 'iTXt (PixLocket HTML)',
    hex: '69 54 58 74 50 69 78 4C 6F 63 6B 65 74 20 48 54 4D 4C 00 00 00 00 00 3E 3C 73 74 79 6C 65 ...',
    photoView: 'Lowercase "i" marks an ancillary chunk — image decoders skip it completely.',
    browserView: 'Runs <style id="pl-hide"> to mask header bytes, then <script id="pl-boot"> decodes your Base64 app on DOMContentLoaded.',
    note: 'Placed immediately after IHDR so the browser runs it before reaching compressed pixels.',
  },
  {
    id: 'trap',
    num: '04',
    title: 'The <plaintext> Pixel Trap',
    chunk: 'IDAT (Compressed Pixels)',
    hex: '3C 64 69 76 20 68 69 64 64 65 6E 3E 3C 70 6C 61 69 6E 74 65 78 74 3E 78 9C EC DD ...',
    photoView: 'Decompresses every IDAT block into crisp, untouched RGB/RGBA pixels.',
    browserView: '<div hidden><plaintext> locks the HTML5 tokenizer until EOF — zero binary IDAT garbage can ever leak onto screen.',
    note: 'Unlike <!-- comments -->, nothing inside IDAT can ever accidentally close <plaintext>.',
  },
  {
    id: 'iend',
    num: '05',
    title: 'Document Takeover & IEND',
    chunk: 'IEND (0 B)',
    hex: '00 00 00 00 49 45 4E 44 AE 42 60 82',
    photoView: 'Closes the image file cleanly with valid CRC32 (AE 42 60 82).',
    browserView: 'document.open(); document.write(decodedHTML); document.close() wipes the preamble and launches your interactive app!',
    note: 'One file, zero pixel degradation, valid CRC32 on every single chunk.',
  },
]

export function LearnPage() {
  const [stepIdx, setStepIdx] = useState(2) // Start highlighted on the magic iTXt step
  const activeStep = WALKTHROUGH[stepIdx]

  return (
    <>
      {/* Full-Bleed Darkroom Monograph Opener */}
      <section className="dusk-dark-stage w-full border-b border-white/10 text-[#fff6ea]">
        <div className="mx-auto max-w-[1280px] px-5 py-12 sm:px-10">
          <p className="font-mono text-xs text-[#cbb6a6]">03 — Technical architecture</p>
          <h1 className="font-display mt-3 max-w-3xl text-[clamp(2.4rem,4.8vw,3.9rem)] font-extrabold leading-[0.95] tracking-[-0.03em]">
            How one PNG file speaks two formats.
          </h1>
          <p className="mt-4 max-w-2xl text-sm leading-relaxed text-[#ecd8c6] sm:text-base">
            Step through the live binary anatomy below to see how an image decoder and a web browser read the exact same
            bytes in completely different ways.
          </p>
        </div>
      </section>

      <div className="mx-auto max-w-[1280px] space-y-12 px-5 py-12 sm:px-10">
        {/* Interactive Step-by-Step Binary Simulator */}
        <section className="glass-light-card rounded-2xl p-5 sm:p-8">
          <div className="flex flex-wrap items-center justify-between gap-4 border-b border-[#e4d8ca] pb-4">
            <div>
              <span className="font-mono text-xs font-semibold text-[#ea580c]">Interactive Walkthrough</span>
              <h2 className="font-display mt-1 text-2xl font-bold text-[#171214]">
                Step through a live PixLocket PNG
              </h2>
            </div>
            <div className="flex items-center gap-2">
              <button
                type="button"
                disabled={stepIdx === 0}
                onClick={() => setStepIdx((i) => Math.max(0, i - 1))}
                className="rounded-full border border-[#e4d8ca] bg-[#faf4eb] px-4 py-1.5 text-xs font-semibold text-[#171214] hover:border-[#ea580c] disabled:opacity-35"
              >
                ← Prev
              </button>
              <button
                type="button"
                disabled={stepIdx === WALKTHROUGH.length - 1}
                onClick={() => setStepIdx((i) => Math.min(WALKTHROUGH.length - 1, i + 1))}
                className="rounded-full bg-gradient-to-r from-[#ea580c] to-[#f59e0b] px-4 py-1.5 text-xs font-semibold text-white shadow-sm shadow-[#ea580c]/20 hover:brightness-110 disabled:opacity-35"
              >
                Next step →
              </button>
            </div>
          </div>

          {/* Step Selector Strip */}
          <div className="mt-5 grid grid-cols-2 gap-2 sm:grid-cols-5">
            {WALKTHROUGH.map((step, i) => (
              <button
                key={step.id}
                type="button"
                onClick={() => setStepIdx(i)}
                className={`rounded-xl border p-3 text-left transition duration-200 ${
                  i === stepIdx
                    ? 'border-[#f59e0b]/70 bg-[#0d0a0c] text-[#fff6ea] shadow-md shadow-[#ea580c]/15'
                    : 'border-[#e4d8ca] bg-[#faf4eb]/85 text-[#171214] hover:-translate-y-0.5 hover:border-[#ea580c]/60'
                }`}
              >
                <div className={`font-mono text-[11px] ${i === stepIdx ? 'text-[#ffb24d]' : 'text-[#ea580c]'}`}>
                  Step {step.num}
                </div>
                <div className="mt-0.5 truncate text-xs font-bold">{step.chunk.split(' ')[0]}</div>
              </button>
            ))}
          </div>

          {/* Active Byte & Dual-Parser Comparison */}
          <div className="mt-5 grid grid-cols-1 gap-5 lg:grid-cols-12">
            <div className="glass-dark-card rounded-xl p-5 text-[#fff6ea] lg:col-span-5">
              <div className="flex items-center justify-between font-mono text-xs text-[#cbb6a6]">
                <span>{activeStep.chunk}</span>
                <span className="text-[#ffb24d]">Step {activeStep.num} / 05</span>
              </div>
              <h3 className="font-display mt-2 text-xl font-bold text-white">{activeStep.title}</h3>
              <div className="mt-4 rounded-lg border border-white/10 bg-[#0d0a0c] p-3 font-mono text-xs leading-relaxed text-[#ffb24d] break-all">
                {activeStep.hex}
              </div>
              <p className="mt-3 text-xs leading-relaxed text-[#ecd8c6]">{activeStep.note}</p>
            </div>

            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:col-span-7">
              <div className="rounded-xl border border-[#e4d8ca] bg-[#faf4eb]/90 p-5">
                <span className="font-mono text-[11px] font-semibold text-[#6c5d58]">PATH A · OPENED AS .PNG</span>
                <h4 className="font-display mt-2 text-lg font-bold text-[#171214]">Photo Viewer Parser</h4>
                <p className="mt-2 text-sm leading-relaxed text-[#3a2e2b]">{activeStep.photoView}</p>
              </div>
              <div className="rounded-xl border-2 border-[#ea580c] bg-[#fff4e6] p-5 shadow-md shadow-[#ea580c]/10">
                <span className="font-mono text-[11px] font-semibold text-[#ea580c]">PATH B · OPENED AS .HTML</span>
                <h4 className="font-display mt-2 text-lg font-bold text-[#171214]">Browser HTML5 Parser</h4>
                <p className="mt-2 text-sm leading-relaxed text-[#171214]">{activeStep.browserView}</p>
              </div>
            </div>
          </div>
        </section>

        {/* Diagram 01: Pipeline */}
        <section className="glass-light-card rounded-2xl p-5 sm:p-8">
          <div className="mb-6 flex flex-wrap items-center justify-between gap-2 border-b border-[#e8ddd0] pb-4">
            <div>
              <span className="font-mono text-xs font-semibold text-[#ea580c]">Architecture</span>
              <h2 className="font-display mt-1 text-2xl font-bold text-[#171214]">End-to-end build pipeline</h2>
            </div>
            <span className="font-mono text-xs text-[#6c5d58]">Client Canvas → FastAPI → iTXt Packer</span>
          </div>

          <div className="overflow-x-auto pb-2">
            <svg
              viewBox="0 0 980 210"
              className="min-w-[740px] w-full h-auto"
              role="img"
              aria-label="PixLocket System Architecture Flowchart"
            >
              <defs>
                <marker id="arrDark" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto">
                  <path d="M 0 1 L 10 5 L 0 9 z" fill="#171214" />
                </marker>
                <marker id="arrAmber" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto">
                  <path d="M 0 1 L 10 5 L 0 9 z" fill="#ea580c" />
                </marker>
              </defs>

              <rect x="10" y="36" width="170" height="132" rx="12" fill="#faf4eb" stroke="#171214" strokeWidth="1.5" />
              <text x="26" y="64" fontSize="11" fontFamily="monospace" fill="#ea580c" fontWeight="600">01 · Browser</text>
              <text x="26" y="88" fontSize="14" fontWeight="700" fill="#171214">Canvas PNG</text>
              <text x="26" y="108" fontSize="11" fill="#6c5d58">Decode JPG/WebP/PNG</text>
              <text x="26" y="126" fontSize="11" fill="#6c5d58">Enforce 24 MP / 16 MB</text>
              <text x="26" y="144" fontSize="11" fill="#6c5d58">Normalize pixels</text>

              <line x1="180" y1="102" x2="215" y2="102" stroke="#171214" strokeWidth="1.8" className="animate-flow-line" markerEnd="url(#arrDark)" />

              <rect x="219" y="36" width="175" height="132" rx="12" fill="#faf4eb" stroke="#171214" strokeWidth="1.5" />
              <text x="235" y="64" fontSize="11" fontFamily="monospace" fill="#ea580c" fontWeight="600">02 · FastAPI</text>
              <text x="235" y="88" fontSize="14" fontWeight="700" fill="#171214">Strict Validator</text>
              <text x="235" y="108" fontSize="11" fill="#6c5d58">Check PNG signature</text>
              <text x="235" y="126" fontSize="11" fill="#6c5d58">Verify IHDR &amp; CRC32</text>
              <text x="235" y="144" fontSize="11" fill="#6c5d58">Reject Zip Slip / bombs</text>

              <line x1="394" y1="102" x2="429" y2="102" stroke="#ea580c" strokeWidth="1.8" className="animate-flow-line" markerEnd="url(#arrAmber)" />

              <rect x="433" y="36" width="175" height="132" rx="12" fill="#fff4e6" stroke="#ea580c" strokeWidth="1.5" />
              <text x="449" y="64" fontSize="11" fontFamily="monospace" fill="#ea580c" fontWeight="600">03 · Bundler</text>
              <text x="449" y="88" fontSize="14" fontWeight="700" fill="#171214">Payload Engine</text>
              <text x="449" y="108" fontSize="11" fill="#171214">10 Escaped templates</text>
              <text x="449" y="126" fontSize="11" fill="#171214">or Custom HTML</text>
              <text x="449" y="144" fontSize="11" fill="#171214">or Inlined codebase</text>

              <line x1="608" y1="102" x2="643" y2="102" stroke="#ea580c" strokeWidth="1.8" className="animate-flow-line" markerEnd="url(#arrAmber)" />

              <rect x="647" y="36" width="175" height="132" rx="12" fill="#0d0a0c" stroke="#f59e0b" strokeWidth="1.2" />
              <text x="663" y="64" fontSize="11" fontFamily="monospace" fill="#ffb24d" fontWeight="600">04 · iTXt Packer</text>
              <text x="663" y="88" fontSize="14" fontWeight="700" fill="#fff6ea">Polyglot Writer</text>
              <text x="663" y="108" fontSize="11" fill="#ecd8c6">Base64 + boot script</text>
              <text x="663" y="126" fontSize="11" fill="#ecd8c6">&lt;plaintext&gt; IDAT trap</text>
              <text x="663" y="144" fontSize="11" fill="#ecd8c6">Insert right after IHDR</text>

              <line x1="822" y1="102" x2="857" y2="102" stroke="#171214" strokeWidth="1.8" className="animate-flow-line" markerEnd="url(#arrDark)" />

              <rect x="861" y="36" width="110" height="132" rx="12" fill="#ea580c" />
              <text x="875" y="64" fontSize="11" fontFamily="monospace" fill="#ffedd5" fontWeight="600">05 · Output</text>
              <text x="875" y="88" fontSize="14" fontWeight="700" fill="#ffffff">Dual File</text>
              <text x="875" y="112" fontSize="11" fill="#ffffff">photo.png</text>
              <text x="875" y="130" fontSize="11" fill="#ffedd5">↕ unlock</text>
              <text x="875" y="148" fontSize="11" fill="#ffffff" fontWeight="700">photo.html</text>
            </svg>
          </div>
        </section>

        {/* Practical Unlocking & Rename Guide */}
        <section className="grid grid-cols-1 gap-6 border-t border-[#e4d8ca] pt-8 md:grid-cols-2 lg:grid-cols-4">
          <div className="glass-light-card rounded-2xl p-5">
            <span className="font-mono text-xs font-semibold text-[#ea580c]">Way 01 · Windows Terminal</span>
            <h3 className="mt-2 text-base font-bold text-[#171214]">Rename via CMD / PowerShell</h3>
            <p className="mt-1.5 text-xs leading-relaxed text-[#6c5d58]">
              In the folder address bar type <code>cmd</code> and hit Enter, then run{' '}
              <code className="rounded bg-white px-1 py-0.5 text-[#171214]">ren photo.png photo.html</code> (GUI rename often fails or adds <code>.png</code> back).
            </p>
          </div>
          <div className="glass-light-card rounded-2xl p-5">
            <span className="font-mono text-xs font-semibold text-[#ea580c]">Way 02 · macOS &amp; Linux</span>
            <h3 className="mt-2 text-base font-bold text-[#171214]">Rename via Terminal mv</h3>
            <p className="mt-1.5 text-xs leading-relaxed text-[#6c5d58]">
              Open Terminal in the folder and run{' '}
              <code className="rounded bg-white px-1 py-0.5 text-[#171214]">mv photo.png photo.html</code>, or fix{' '}
              <code className="rounded bg-white px-1 py-0.5 text-[#171214]">ren photo.html.png photo.html</code> on Windows.
            </p>
          </div>
          <div className="glass-light-card rounded-2xl p-5">
            <span className="font-mono text-xs font-semibold text-[#ea580c]">Way 03 · Zero-Rename</span>
            <h3 className="mt-2 text-base font-bold text-[#171214]">Unlock tab or Offline Viewer</h3>
            <p className="mt-1.5 text-xs leading-relaxed text-[#6c5d58]">
              Drop any PixLocket image (even <code>photo.html.png</code>) onto <strong>/unlock</strong> or{' '}
              <code>PixLocket_Viewer.html</code> — turn the key dial to reveal with zero renaming.
            </p>
          </div>
          <div className="glass-light-card rounded-2xl p-5">
            <span className="font-mono text-xs font-semibold text-[#ea580c]">Way 04 · Sharing</span>
            <h3 className="mt-2 text-base font-bold text-[#171214]">Send as Document / File</h3>
            <p className="mt-1.5 text-xs leading-relaxed text-[#6c5d58]">
              Send via Drive, Email, AirDrop, or WhatsApp/Telegram <em>Document</em> mode. Compressed photo modes strip
              PNG metadata chunks.
            </p>
          </div>
        </section>
      </div>
    </>
  )
}
