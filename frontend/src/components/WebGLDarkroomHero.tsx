import { useEffect, useRef, useState } from 'react'
import { ArrowDownRight, ArrowUpRight, KeyRound, Lock } from 'lucide-react'
import { Mesh, Program, Renderer, Texture, Triangle, Vec2 } from 'ogl'

interface WebGLDarkroomHeroProps {
  onStartStudio: () => void
  onOpenUnlock: () => void
  onOpenTemplates: () => void
}

const VERTEX_SHADER = /* glsl */ `
attribute vec2 uv;
attribute vec2 position;
varying vec2 vUv;
void main() {
  vUv = uv;
  gl_Position = vec4(position, 0.0, 1.0);
}
`

const FRAGMENT_SHADER = /* glsl */ `
precision highp float;

varying vec2 vUv;
uniform sampler2D tMap;
uniform sampler2D tText;
uniform float uTime;
uniform float uHasTex;
uniform float uHasText;
uniform float uReveal;
uniform vec2 uResolution;
uniform vec2 uImageRes;
uniform vec2 uMouse;
uniform float uHover;

float hash(vec2 p) {
  return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453123);
}

vec2 coverUv(vec2 uv, vec2 res, vec2 imgRes) {
  vec2 s = res;
  vec2 i = max(imgRes, vec2(1.0));
  float rs = s.x / max(s.y, 1.0);
  float ri = i.x / max(i.y, 1.0);
  vec2 newUv = uv;
  if (rs > ri) {
    float scale = rs / ri;
    newUv.y = (uv.y - 0.5) / scale + 0.5;
  } else {
    float scale = ri / rs;
    newUv.x = (uv.x - 0.5) / scale + 0.5;
  }
  return newUv;
}

void main() {
  vec2 res = max(uResolution, vec2(1.0));
  vec2 aspect = vec2(res.x / res.y, 1.0);
  float dist = distance(vUv * aspect, uMouse * aspect);

  // Smooth circular optical focus loupe controlled by pointer
  float lensRadius = mix(0.18, 0.30, uHover);
  float lens = 1.0 - smoothstep(lensRadius * 0.42, lensRadius, dist);
  float rim = smoothstep(lensRadius, lensRadius * 0.94, dist) * smoothstep(lensRadius * 0.85, lensRadius * 0.96, dist);

  // Vertical reeded fluted-glass cylinders
  float ribCount = max(22.0, res.x / 30.0);
  float ribPhase = fract(vUv.x * ribCount + sin(uTime * 0.18) * 0.08) - 0.5;
  float ribBend = ribPhase * 0.017 * (1.0 - lens * 0.96);
  float ribSpec = exp(-pow((ribPhase - 0.22) / 0.075, 2.0)) * 0.12 * (1.0 - lens);
  float ribEdgeShadow = smoothstep(0.32, 0.5, abs(ribPhase)) * (1.0 - lens);

  // Sample warm evening sunset photo through fluted glass + lens magnification
  vec2 uv = coverUv(vUv, res, uImageRes);
  vec2 lensPull = (vUv - uMouse) * (-0.048 * lens);
  vec2 photoUv = clamp(uv + vec2(ribBend, sin(vUv.x * 5.0 + uTime * 0.28) * 0.003 * (1.0 - lens)) + lensPull, 0.002, 0.998);

  vec3 bgCol;
  if (uHasTex > 0.5) {
    float split = 0.0042 * (1.0 - lens * 0.45) + 0.006 * rim;
    float r = texture2D(tMap, clamp(photoUv + vec2(split, 0.0), 0.002, 0.998)).r;
    float g = texture2D(tMap, photoUv).g;
    float b = texture2D(tMap, clamp(photoUv - vec2(split, 0.0), 0.002, 0.998)).b;
    bgCol = vec3(r, g, b);
  } else {
    bgCol = mix(vec3(0.08, 0.05, 0.07), vec3(0.45, 0.22, 0.12), vUv.y);
  }

  // Warm orange-amber evening grading outside lens; lush true sunset inside lens
  float lum = dot(bgCol, vec3(0.299, 0.587, 0.114));
  vec3 warmDusk = mix(vec3(0.055, 0.042, 0.065), vec3(0.95, 0.44, 0.16), pow(lum, 0.95) * 0.92);
  warmDusk += vec3(0.98, 0.68, 0.28) * smoothstep(0.55, 0.98, lum) * 0.22;
  vec3 focusedSunset = bgCol * vec3(1.16, 1.07, 0.96);
  bgCol = mix(mix(bgCol * 0.78, warmDusk, 0.42), focusedSunset, lens);

  // Soft warm dusk reading vignette at bottom-left so text always reads comfortably
  float vignette = smoothstep(0.76, 0.04, vUv.x) * smoothstep(0.92, 0.08, vUv.y);
  bgCol = mix(bgCol, bgCol * 0.48 + vec3(0.045, 0.030, 0.042), vignette * 0.58 * (1.0 - lens * 0.42));

  // Glass rib catchlight + seam depth + golden lens rim
  bgCol += vec3(1.0, 0.72, 0.42) * ribSpec * 0.75;
  bgCol *= 1.0 - ribEdgeShadow * 0.16;
  bgCol += vec3(1.0, 0.66, 0.24) * rim * 0.34;

  vec3 col = bgCol;

  // Immersed fluted-glass striped typography directly inside the WebGL shader
  if (uHasText > 0.5) {
    // Refined cylindrical flute refraction across vertical glass ribs; flattens cleanly inside lens
    float ribWarp = (ribPhase * 0.0052 + sin(ribPhase * 6.28318) * 0.0014) * (1.0 - lens * 0.97);
    vec2 txtUv = clamp(vUv + vec2(ribWarp, -ribPhase * 0.0012 * (1.0 - lens)) + lensPull * 0.14, 0.001, 0.999);
    float chromaOffset = (0.0012 + 0.0018 * abs(ribPhase)) * (1.0 - lens * 0.88) + 0.0022 * rim;

    vec2 cMain = texture2D(tText, txtUv).rg;
    vec2 cPlus = texture2D(tText, clamp(txtUv + vec2(chromaOffset, 0.0), 0.001, 0.999)).rg;
    vec2 cMinus = texture2D(tText, clamp(txtUv - vec2(chromaOffset, 0.0), 0.001, 0.999)).rg;

    float maskBase = cMain.r * uReveal;
    float maskAccent = cMain.g * uReveal;
    float maskTotal = clamp(maskBase + maskAccent, 0.0, 1.0);

    // Crisp vertical fluted-glass light modulation synced to the glass ribs
    float stripeMask = smoothstep(-0.46, -0.06, ribPhase) * (1.0 - smoothstep(0.16, 0.48, ribPhase));
    float glassVisibility = mix(mix(0.42, 1.0, stripeMask), 1.0, lens);

    // Delicate optical edge dispersion along glass flutes
    float edgeDeltaR = max(0.0, (cPlus.r + cPlus.g) - (cMain.r + cMain.g));
    float edgeDeltaB = max(0.0, (cMinus.r + cMinus.g) - (cMain.r + cMain.g));

    // Blend ink gently with sunset atmosphere so typography lives inside the glass pane
    vec3 creamInk = mix(vec3(0.99, 0.96, 0.91), bgCol * 1.32 + vec3(0.42, 0.30, 0.22), (1.0 - lens) * 0.18);
    vec3 amberInk = mix(vec3(1.0, 0.67, 0.25), vec3(1.0, 0.80, 0.36), lens);
    vec3 glyphColor = maskBase > maskAccent ? creamInk : amberInk;

    // Subtle glass specular over glyphs
    glyphColor += vec3(1.0, 0.78, 0.50) * ribSpec * 0.85;

    float alpha = clamp(maskTotal * glassVisibility, 0.0, 1.0);
    col = mix(col, glyphColor, alpha);

    // Optical warm orange/cobalt dispersion along refracted flute boundaries
    col += vec3(1.0, 0.52, 0.20) * edgeDeltaR * 0.42 * (1.0 - lens * 0.75) * uReveal;
    col += vec3(0.42, 0.65, 1.0) * edgeDeltaB * 0.30 * (1.0 - lens * 0.75) * uReveal;
  }

  // Subtle spatial micro-dither across sunset and immersed type (static so resting frames stay clean)
  float grain = (hash(vUv * res) - 0.5) * 0.022;
  col += grain;

  gl_FragColor = vec4(clamp(col, 0.0, 1.0), 1.0);
}
`

const HERO_LINES: { words: string[]; accent?: boolean }[] = [
  { words: ['One', 'photo.'] },
  { words: ['Two', 'completely'] },
  { words: ['different', 'files.'], accent: true },
]

export function WebGLDarkroomHero({ onStartStudio, onOpenUnlock, onOpenTemplates }: WebGLDarkroomHeroProps) {
  const heroRef = useRef<HTMLElement>(null)
  const canvasRef = useRef<HTMLCanvasElement>(null)
  const headlineRef = useRef<HTMLHeadingElement>(null)
  const [textImmersed, setTextImmersed] = useState(false)
  const [webglReady, setWebglReady] = useState(false)

  useEffect(() => {
    const hero = heroRef.current
    const canvas = canvasRef.current
    const headline = headlineRef.current
    if (!hero || !canvas || !headline) return

    const reduced = window.matchMedia?.('(prefers-reduced-motion: reduce)').matches ?? false
    let renderer: Renderer | null = null
    let rafId = 0

    try {
      renderer = new Renderer({
        canvas,
        dpr: Math.min(window.devicePixelRatio || 1, 1.5),
        alpha: false,
        antialias: false,
      })
      setWebglReady(true)
    } catch {
      return
    }

    const gl = renderer.gl
    const photoTexture = new Texture(gl, { generateMipmaps: false })
    const textCanvas = document.createElement('canvas')
    const textCtx = textCanvas.getContext('2d')
    const textTexture = new Texture(gl, { generateMipmaps: false, flipY: true })

    const mouseTarget = new Vec2(0.73, 0.48)
    const mouseCurrent = new Vec2(0.73, 0.48)
    let hoverTarget = 0.42
    let hoverCurrent = 0.42
    let revealValue = reduced ? 1 : 0

    const program = new Program(gl, {
      vertex: VERTEX_SHADER,
      fragment: FRAGMENT_SHADER,
      uniforms: {
        tMap: { value: photoTexture },
        tText: { value: textTexture },
        uTime: { value: 0 },
        uHasTex: { value: 0 },
        uHasText: { value: 0 },
        uReveal: { value: revealValue },
        uResolution: { value: new Vec2(hero.clientWidth, hero.clientHeight) },
        uImageRes: { value: new Vec2(1000, 620) },
        uMouse: { value: mouseCurrent },
        uHover: { value: hoverCurrent },
      },
    })

    const mesh = new Mesh(gl, { geometry: new Triangle(gl), program })

    const paintTextMask = () => {
      if (!textCtx || !hero || !headline) return
      const dpr = Math.min(window.devicePixelRatio || 1, 1.5)
      const heroRect = hero.getBoundingClientRect()
      const w = Math.max(300, Math.round(heroRect.width))
      const h = Math.max(420, Math.round(heroRect.height))

      textCanvas.width = Math.round(w * dpr)
      textCanvas.height = Math.round(h * dpr)

      textCtx.save()
      textCtx.setTransform(dpr, 0, 0, dpr, 0, 0)
      textCtx.fillStyle = '#000000'
      textCtx.fillRect(0, 0, w, h)
      textCtx.textBaseline = 'alphabetic'

      const wordEls = headline.querySelectorAll<HTMLElement>('[data-hero-word]')
      for (const el of wordEls) {
        const rect = el.getBoundingClientRect()
        const cs = window.getComputedStyle(el)
        const fontSize = parseFloat(cs.fontSize) || 64
        const fontWeight = cs.fontWeight || '800'
        const fontFamily = cs.fontFamily || 'Syne, sans-serif'
        const text = el.textContent || ''
        const isAccent = el.dataset.accent === 'true'

        textCtx.font = `${fontWeight} ${fontSize}px ${fontFamily}`
        if ('letterSpacing' in textCtx && cs.letterSpacing && cs.letterSpacing !== 'normal') {
          ;(textCtx as CanvasRenderingContext2D & { letterSpacing: string }).letterSpacing = cs.letterSpacing
        }
        textCtx.fillStyle = isAccent ? '#00ff00' : '#ff0000'

        // Use uniform reference font metrics so words with/without descenders share the exact same baseline
        const refMetrics = textCtx.measureText('Hpxy')
        const ascent = refMetrics.fontBoundingBoxAscent || refMetrics.actualBoundingBoxAscent || fontSize * 0.74
        const descent = refMetrics.fontBoundingBoxDescent || refMetrics.actualBoundingBoxDescent || fontSize * 0.2
        const glyphBoxHeight = ascent + descent
        const baselineY = rect.top - heroRect.top + (rect.height - glyphBoxHeight) * 0.5 + ascent
        const x = rect.left - heroRect.left

        textCtx.fillText(text, x, baselineY)
      }
      textCtx.restore()

      textTexture.image = textCanvas
      textTexture.needsUpdate = true
      program.uniforms.uHasText.value = 1
      setTextImmersed(true)
    }

    const img = new Image()
    img.src = '/assets/sample_cover.png'
    img.onload = () => {
      photoTexture.image = img
      program.uniforms.uHasTex.value = 1
      program.uniforms.uImageRes.value.set(img.naturalWidth || 1000, img.naturalHeight || 620)
    }

    let lastW = 0
    let lastH = 0
    const resize = (forcePaint = false) => {
      if (!renderer || !hero) return
      const w = Math.max(300, hero.clientWidth)
      const h = Math.max(420, hero.clientHeight)
      if (!forcePaint && w === lastW && h === lastH) return
      lastW = w
      lastH = h
      renderer.setSize(w, h)
      program.uniforms.uResolution.value.set(w, h)
      paintTextMask()
    }

    resize(true)
    let cancelled = false
    if (document.fonts?.ready) {
      void document.fonts.ready.then(() => {
        if (!cancelled) paintTextMask()
      })
    }

    const resizeObserver = typeof ResizeObserver !== 'undefined' ? new ResizeObserver(() => resize(false)) : null
    resizeObserver?.observe(hero)

    const onMove = (e: PointerEvent) => {
      const rect = hero.getBoundingClientRect()
      mouseTarget.set(
        (e.clientX - rect.left) / Math.max(1, rect.width),
        1 - (e.clientY - rect.top) / Math.max(1, rect.height)
      )
      hoverTarget = 1
    }
    const onLeave = () => {
      hoverTarget = 0.42
    }

    hero.addEventListener('pointermove', onMove)
    hero.addEventListener('pointerleave', onLeave)
    const onWinResize = () => resize(false)
    window.addEventListener('resize', onWinResize)

    let heroVisible = true
    let t = 0
    let last = performance.now()
    const renderFrame = (now: number) => {
      if (cancelled || !heroVisible) {
        rafId = 0
        return
      }
      const dt = Math.min((now - last) / 1000, 0.05)
      last = now
      if (!reduced) {
        t += dt
        if (revealValue < 1) {
          revealValue = Math.min(1, revealValue + dt * 1.45)
        }
      }
      mouseCurrent.x += (mouseTarget.x - mouseCurrent.x) * 0.1
      mouseCurrent.y += (mouseTarget.y - mouseCurrent.y) * 0.1
      hoverCurrent += (hoverTarget - hoverCurrent) * 0.09
      program.uniforms.uTime.value = t
      program.uniforms.uHover.value = hoverCurrent
      program.uniforms.uReveal.value = revealValue

      if (renderer && !document.hidden) {
        renderer.render({ scene: mesh })
      }
      rafId = requestAnimationFrame(renderFrame)
    }

    const visibilityObserver =
      typeof IntersectionObserver !== 'undefined'
        ? new IntersectionObserver(
            (entries) => {
              const entry = entries[0]
              heroVisible = Boolean(entry?.isIntersecting)
              if (heroVisible && !rafId && !cancelled) {
                last = performance.now()
                rafId = requestAnimationFrame(renderFrame)
              }
            },
            { threshold: 0.02 }
          )
        : null
    visibilityObserver?.observe(hero)

    rafId = requestAnimationFrame(renderFrame)

    return () => {
      cancelled = true
      if (rafId) cancelAnimationFrame(rafId)
      resizeObserver?.disconnect()
      visibilityObserver?.disconnect()
      hero.removeEventListener('pointermove', onMove)
      hero.removeEventListener('pointerleave', onLeave)
      window.removeEventListener('resize', onWinResize)
      gl.getExtension('WEBGL_lose_context')?.loseContext()
    }
  }, [])

  return (
    <section
      ref={heroRef}
      className="relative flex min-h-[calc(100svh-64px)] w-full flex-col justify-between overflow-hidden border-b border-[#241b1c] bg-[#0d0a0c] text-[#fff6ea]"
    >
      {!webglReady && (
        <img
          src="/assets/sample_cover.png"
          alt=""
          aria-hidden="true"
          className="pointer-events-none absolute inset-0 h-full w-full object-cover opacity-40"
        />
      )}

      <canvas ref={canvasRef} aria-hidden="true" className="pointer-events-none absolute inset-0 h-full w-full" />

      {/* Top Metadata Strip (clean, no pause/play button clutter) */}
      <div className="relative z-10 mx-auto flex w-full max-w-[1280px] items-center justify-between px-5 pt-7 sm:px-10">
        <span className="font-mono text-xs text-[#e2c2a8]">
          Sweep pointer across glass ribs to resolve the evening photo
        </span>
        <span className="hidden font-mono text-[11px] text-[#e2c2a8]/75 sm:inline">
          POLYGLOT PNG · iTXt METADATA
        </span>
      </div>

      {/* Main Content */}
      <div className="relative z-10 mx-auto w-full max-w-[1280px] px-5 pb-12 pt-14 sm:px-10 sm:pb-16">
        <div className="max-w-5xl">
          {/* Accessible DOM headline measured word-by-word & drawn straight inside the WebGL fluted-glass shader */}
          <h1
            ref={headlineRef}
            className={`font-display text-[clamp(2.25rem,5.2vw,4.5rem)] font-extrabold leading-[0.95] tracking-[-0.03em] transition-opacity duration-200 ${
              textImmersed ? 'opacity-0 selection:bg-[#ea580c]/30' : 'opacity-100'
            }`}
          >
            {HERO_LINES.map((line, li) => (
              <span key={li} className="block sm:whitespace-nowrap">
                {line.words.map((word, wi) => (
                  <span key={wi}>
                    <span
                      data-hero-word="true"
                      data-accent={line.accent ? 'true' : 'false'}
                      className={line.accent ? 'text-[#ffb24d]' : 'text-[#fff6ea]'}
                    >
                      {word}
                    </span>
                    {wi < line.words.length - 1 ? ' ' : ''}
                  </span>
                ))}
              </span>
            ))}
          </h1>

          <p className="mt-6 max-w-xl text-base leading-relaxed text-[#ecd8c6] sm:text-lg">
            Hide an animated love letter, vinyl mixtape, playable arcade game, or full web codebase inside a valid PNG
            photo. A warm picture on the surface—a living web page underneath.
          </p>

          <div className="mt-9 flex flex-wrap items-center gap-4">
            {/* Action 01: Chamfered Optical Lock Blade (Top-Left + Bottom-Right 13px bevel cut) */}
            <button
              type="button"
              onClick={onStartStudio}
              onPointerMove={(e) => {
                const r = e.currentTarget.getBoundingClientRect()
                e.currentTarget.style.setProperty('--mx', `${(e.clientX - r.left).toFixed(1)}px`)
                e.currentTarget.style.setProperty('--my', `${(e.clientY - r.top).toFixed(1)}px`)
              }}
              className="blade-shell blade-shell-lock chamfer-a group"
            >
              <span className="blade-face-lock chamfer-a h-[52px] gap-3.5 pl-3 pr-5 text-white">
                <span className="blade-reticle chamfer-sm relative z-10 inline-flex h-8 w-8 items-center justify-center border border-[#ffb24d]/45 bg-[#0d0a0c]/85 text-[#ffb24d]">
                  <Lock className="h-3.5 w-3.5" />
                </span>
                <span className="relative z-10 flex flex-col items-start text-left leading-none">
                  <span className="font-mono text-[9px] tracking-[0.18em] text-[#ffd79a]/90">01 // SEAL .PNG</span>
                  <span className="mt-1 text-sm font-bold tracking-[-0.01em] text-white">Create a PixLocket</span>
                </span>
                <ArrowDownRight className="relative z-10 ml-1 h-4 w-4 text-[#ffe7c2] transition-transform duration-300 group-hover:translate-x-0.5 group-hover:translate-y-0.5" />
              </span>
            </button>

            {/* Action 02: Opposing Chamfer Split-Shutter Blade (Bottom-Left + Top-Right 13px bevel cut) */}
            <button
              type="button"
              onClick={onOpenUnlock}
              onPointerMove={(e) => {
                const r = e.currentTarget.getBoundingClientRect()
                e.currentTarget.style.setProperty('--mx', `${(e.clientX - r.left).toFixed(1)}px`)
                e.currentTarget.style.setProperty('--my', `${(e.clientY - r.top).toFixed(1)}px`)
              }}
              className="blade-shell blade-shell-unlock chamfer-b group"
            >
              <span className="blade-face-unlock chamfer-b h-[52px] gap-3.5 pl-3 pr-5 text-[#fff6ea]">
                <span aria-hidden="true" className="blade-shutter-l" />
                <span aria-hidden="true" className="blade-shutter-r" />
                <span className="chamfer-sm relative z-10 inline-flex h-8 w-8 items-center justify-center border border-[#ffb24d]/45 bg-[#0d0a0c]/90 text-[#ffb24d]">
                  <KeyRound className="blade-key-dial h-3.5 w-3.5" />
                </span>
                <span className="relative z-10 flex flex-col items-start text-left leading-none">
                  <span className="font-mono text-[9px] tracking-[0.18em] text-[#ffb24d]/85 transition-colors group-hover:text-white/90">
                    02 // SPLIT .HTML
                  </span>
                  <span className="mt-1 text-sm font-bold tracking-[-0.01em] text-[#fff6ea] transition-colors group-hover:text-white">
                    Unlock a Photo
                  </span>
                </span>
              </span>
            </button>

            {/* Action 03: Unboxed Architectural Coordinate Index (Zero generic pill outline) */}
            <button
              type="button"
              onClick={onOpenTemplates}
              className="group inline-flex items-center gap-2.5 border-b border-dashed border-[#ffb24d]/35 px-2 py-2.5 font-mono text-xs font-medium tracking-[0.12em] text-[#e7cfba] transition hover:border-[#ffb24d] hover:text-[#fff6ea]"
            >
              <span className="text-[#ffb24d]">[</span>
              <span className="h-1.5 w-1.5 bg-[#f59e0b] animate-beacon" />
              <span>10 TEMPLATES</span>
              <ArrowUpRight className="h-3.5 w-3.5 text-[#ffb24d] transition-transform duration-200 group-hover:translate-x-0.5 group-hover:-translate-y-0.5" />
              <span className="text-[#ffb24d]">]</span>
            </button>
          </div>
        </div>

        {/* Bottom Byte Rail */}
        <div className="mt-12 flex flex-wrap items-center justify-between gap-4 border-t border-white/15 pt-5 font-mono text-xs text-[#e2c2a8]/85">
          <span>89 50 4E 47 → IHDR → iTXt → IDAT → IEND</span>
          <span>Scroll to dissect the binary layers ↓</span>
        </div>
      </div>
    </section>
  )
}
