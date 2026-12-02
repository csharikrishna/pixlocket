import { useEffect, useRef, useState } from 'react'
import gsap from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'

gsap.registerPlugin(ScrollTrigger)

const CHUNK_LAYERS = [
  {
    tag: 'IHDR',
    title: 'Image header & dimensions',
    meta: 'Offset 0x08 · 13 bytes · CRC32 OK',
    hex: '00 00 00 0D 49 48 44 52 · Width × Height · RGBA8',
    detail: 'Every viewer reads PNG signature 89 50 4E 47 and image dimensions first, locking pixel layout safely.',
  },
  {
    tag: 'iTXt',
    title: 'PixLocket HTML Payload',
    meta: 'Offset 0x21 · Ancillary · Polyglot Key',
    hex: '><style id="pl-hide">...</style><script id="pl-boot">document.write(html)</script><div hidden><plaintext>',
    detail: 'Photo viewers skip ancillary text metadata silently. Browsers execute the embedded bootloader and wipe the image bytes.',
    featured: true,
  },
  {
    tag: 'IDAT',
    title: 'Untouched compressed image pixels',
    meta: 'Swallowed by <plaintext> in HTML mode',
    hex: '78 9C EC DD 07 78 ... zlib DEFLATE streams · CRC32 OK',
    detail: '100% lossless pixel payload renders the original image everywhere—from messaging apps to desktop galleries.',
  },
]

export function BinaryDissectionBand() {
  const sectionRef = useRef<HTMLElement>(null)
  const [activeTag, setActiveTag] = useState<string>('iTXt')

  useEffect(() => {
    const el = sectionRef.current
    if (!el) return
    const reduced = window.matchMedia?.('(prefers-reduced-motion: reduce)').matches ?? false
    if (reduced) return

    const ctx = gsap.context(() => {
      gsap.from('.dissect-intro', {
        y: 22,
        opacity: 0,
        duration: 0.55,
        clearProps: 'transform,opacity',
        ease: 'power3.out',
        scrollTrigger: {
          trigger: el,
          start: 'top 82%',
          once: true,
        },
      })

      gsap.from('.dissect-layer', {
        y: 26,
        opacity: 0,
        duration: 0.55,
        stagger: 0.09,
        clearProps: 'transform,opacity',
        ease: 'power3.out',
        scrollTrigger: {
          trigger: el,
          start: 'top 78%',
          once: true,
        },
      })
    }, el)

    return () => ctx.revert()
  }, [])

  const activeLayer = CHUNK_LAYERS.find((l) => l.tag === activeTag) ?? CHUNK_LAYERS[1]

  return (
    <section
      ref={sectionRef}
      className="relative w-full overflow-hidden border-b border-[#e4d8ca] bg-[#faf4ec]"
      style={{
        backgroundImage: 'radial-gradient(38rem 24rem at 92% 45%, rgba(245, 158, 11, 0.13), transparent 70%)',
      }}
    >
      <div className="relative mx-auto max-w-[1280px] px-5 py-16 sm:px-10 lg:py-24">
        <div className="grid grid-cols-1 items-center gap-12 lg:grid-cols-12">
          <div className="dissect-intro lg:col-span-5">
            <span className="inline-flex items-center gap-2 rounded-full border border-[#ea580c]/25 bg-[#ea580c]/10 px-3 py-1 font-mono text-[11px] font-semibold text-[#c2410c]">
              <span className="h-1.5 w-1.5 rounded-full bg-[#ea580c] animate-beacon" />
              01 — Inside the binary
            </span>
            <h2 className="font-display mt-4 text-[clamp(2rem,4vw,3.05rem)] font-extrabold leading-[0.98] tracking-[-0.03em] text-[#171214]">
              Why one file acts as both photo and web app.
            </h2>
            <p className="mt-4 text-sm leading-relaxed text-[#6c5d58] sm:text-base">
              We insert an uncompressed <code className="rounded bg-white/80 px-1.5 py-0.5 text-[#171214] ring-1 ring-[#e4d8ca]">iTXt</code> chunk
              immediately after <code className="rounded bg-white/80 px-1.5 py-0.5 text-[#171214] ring-1 ring-[#e4d8ca]">IHDR</code>. Photo apps
              skip it and decode pixels; browsers execute it and lock the pixels inside{' '}
              <code className="rounded bg-white/80 px-1.5 py-0.5 text-[#171214] ring-1 ring-[#e4d8ca]">&lt;plaintext&gt;</code>.
            </p>

            <div className="glass-light-card mt-6 rounded-xl p-4 transition-all duration-300">
              <div className="flex items-center justify-between font-mono text-[11px]">
                <span className="font-semibold text-[#ea580c]">INSPECTING {activeLayer.tag}</span>
                <span className="text-[#6c5d58]">{activeLayer.meta}</span>
              </div>
              <p className="mt-2 text-xs leading-relaxed text-[#3a2e2b]">{activeLayer.detail}</p>
            </div>
          </div>

          <div className="space-y-3.5 lg:col-span-7">
            {CHUNK_LAYERS.map((layer) => {
              const isSelected = layer.tag === activeTag
              if (layer.featured) {
                return (
                  <button
                    key={layer.tag}
                    type="button"
                    onClick={() => setActiveTag(layer.tag)}
                    onMouseEnter={() => setActiveTag(layer.tag)}
                    className={`dissect-layer dissect-itxt glass-dark-card w-full rounded-2xl border px-5 py-5 text-left text-[#fff6ea] transition duration-300 ${
                      isSelected
                        ? 'border-[#f59e0b]/70 shadow-[0_22px_50px_-14px_rgba(234,88,12,0.42)]'
                        : 'border-white/15 opacity-95 hover:border-[#f59e0b]/45'
                    }`}
                  >
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <div className="flex items-center gap-3">
                        <span className="rounded-lg bg-gradient-to-r from-[#ea580c] to-[#f59e0b] px-2.5 py-1 font-mono text-xs font-bold text-white shadow-sm shadow-[#ea580c]/40">
                          {layer.tag}
                        </span>
                        <span className="text-sm font-bold text-[#fff6ea]">{layer.title}</span>
                      </div>
                      <span className="font-mono text-xs text-[#ffb24d]">{layer.meta}</span>
                    </div>
                    <p className="mt-2.5 font-mono text-xs leading-relaxed text-[#ecd8c6]/90 break-all">
                      {layer.hex}
                    </p>
                  </button>
                )
              }

              return (
                <button
                  key={layer.tag}
                  type="button"
                  onClick={() => setActiveTag(layer.tag)}
                  onMouseEnter={() => setActiveTag(layer.tag)}
                  className={`dissect-layer glass-light-card w-full rounded-2xl px-5 py-4 text-left transition duration-300 ${
                    isSelected
                      ? 'border-[#ea580c] shadow-[0_14px_34px_-16px_rgba(234,88,12,0.32)] -translate-y-0.5'
                      : 'hover:-translate-y-0.5 hover:border-[#ea580c]/50'
                  }`}
                >
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div className="flex items-center gap-3">
                      <span className="rounded-lg bg-[#171214] px-2.5 py-1 font-mono text-xs font-semibold text-[#fff6ea]">
                        {layer.tag}
                      </span>
                      <span className="text-sm font-semibold text-[#171214]">{layer.title}</span>
                    </div>
                    <span className="font-mono text-xs text-[#6c5d58]">{layer.meta}</span>
                  </div>
                </button>
              )
            })}
          </div>
        </div>
      </div>
    </section>
  )
}
