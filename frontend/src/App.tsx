import { Suspense, lazy, useEffect, useRef, useState } from 'react'
import gsap from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'
import { Menu, X } from 'lucide-react'

gsap.registerPlugin(ScrollTrigger)
import {
  checkHealth,
  fetchSampleCover,
  fetchTemplates,
  generatePolyglot,
  inspectPng,
  previewTemplate,
} from './api'
import { BinaryDissectionBand } from './components/BinaryDissectionBand'
import { DualPreviewLab } from './components/DualPreviewLab'
import { ImageDropPanel } from './components/ImageDropPanel'
import { PayloadPanel } from './components/PayloadPanel'
import { WebGLDarkroomHero } from './components/WebGLDarkroomHero'

const PdfExpiryPage = lazy(() => import('./components/PdfExpiryPage').then((m) => ({ default: m.PdfExpiryPage })))
const LearnPage = lazy(() => import('./components/LearnPage').then((m) => ({ default: m.LearnPage })))
const TemplateGallery = lazy(() =>
  import('./components/TemplateGallery').then((m) => ({ default: m.TemplateGallery }))
)
const UnlockPage = lazy(() => import('./components/UnlockPage').then((m) => ({ default: m.UnlockPage })))
import type {
  GenerateResponse,
  InspectReport,
  NavPage,
  OutputFormat,
  PayloadMode,
  PreviewTab,
  TemplateSpec,
  UploadedBundleFile,
} from './types'
import { arrayBufferToBase64, fileStem, fileToFormatBlob } from './utils/binary'

const ROUTE_META: Record<NavPage, { title: string; description: string; path: string }> = {
  studio: {
    title: 'PixLocket — Lock Interactive Web Apps Inside Valid PNG Photos',
    description:
      'Lock 10 animated HTML5 templates, custom HTML, or multi-file web codebases inside valid PNG metadata chunks. Renders cleanly as a photo everywhere.',
    path: '/',
  },
  templates: {
    title: 'Free Animated HTML5 Templates — PixLocket Studio',
    description:
      'Customize and preview 10 zero-dependency animated HTML5 templates for letters, vinyl mixtapes, Polaroids, arcade games, and cards inside PixLocket.',
    path: '/templates',
  },
  learn: {
    title: 'How PNG + HTML5 Polyglots Work — PixLocket Architecture',
    description:
      'Step through PNG IHDR, iTXt, and IDAT chunks interactively and learn how to lock and unlock dual-nature PNGs safely.',
    path: '/learn',
  },
  'pdf-expiry': {
    title: 'Experimental PDF Expiry — PixLocket',
    description: 'Create a time-limited PDF for compatible desktop viewers. Experimental, not DRM.',
    path: '/pdf-expiry',
  },
  extract: {
    title: 'Unlock Any PixLocket PNG Photo — Instant Sandbox Revealer',
    description:
      'Drop any PixLocket .png or .html.png image to verify CRC32 chunks and reveal the hidden interactive web page inside without renaming.',
    path: '/unlock',
  },
}

function pageFromLocation(): NavPage {
  const path = window.location.pathname.replace(/\/+$/, '') || '/'
  if (path === '/pdf-expiry') return 'pdf-expiry'
  if (path === '/templates') return 'templates'
  if (path === '/learn') return 'learn'
  if (path === '/extract' || path === '/unlock') return 'extract'
  if (path === '/lock' || path === '/studio') return 'studio'
  return 'studio'
}

export default function App() {
  const [page, setPage] = useState<NavPage>(() => pageFromLocation())
  const [mobileNavOpen, setMobileNavOpen] = useState(false)
  const [backendOk, setBackendOk] = useState<boolean | null>(null)
  const [templates, setTemplates] = useState<TemplateSpec[]>([])

  const [selectedFile, setSelectedFile] = useState<File | null>(null)
  const [previewUrl, setPreviewUrl] = useState<string | null>(null)
  const [dimensions, setDimensions] = useState<{ width: number; height: number } | null>(null)
  const [sourceInspect, setSourceInspect] = useState<InspectReport | null>(null)
  const [outputStem, setOutputStem] = useState('keepsake')
  const [imageError, setImageError] = useState<string | null>(null)
  const [sampleLoading, setSampleLoading] = useState(false)

  const [mode, setMode] = useState<PayloadMode>('template')
  const [selectedTemplateId, setSelectedTemplateId] = useState('love-letter')
  const [templateValuesById, setTemplateValuesById] = useState<Record<string, Record<string, string>>>({})
  const [templatePreviewHtml, setTemplatePreviewHtml] = useState<string | null>(null)

  const [htmlSource, setHtmlSource] = useState('')
  const [htmlFilename, setHtmlFilename] = useState<string | null>(null)
  const [bundleZipName, setBundleZipName] = useState<string | null>(null)
  const [bundleZipSize, setBundleZipSize] = useState<number | null>(null)
  const [bundleZipBase64, setBundleZipBase64] = useState<string | null>(null)
  const [bundleFiles, setBundleFiles] = useState<UploadedBundleFile[]>([])
  const [entryPath, setEntryPath] = useState('')
  const [polyglot, setPolyglot] = useState(true)
  const [outputFormat, setOutputFormat] = useState<OutputFormat>('png')

  const [previewTab, setPreviewTab] = useState<PreviewTab>('image')
  const [building, setBuilding] = useState(false)
  const [generated, setGenerated] = useState<GenerateResponse | null>(null)
  const [statusText, setStatusText] = useState('Choose a photo and payload to build your PixLocket PNG.')
  const [statusKind, setStatusKind] = useState<'neutral' | 'success' | 'error'>('neutral')

  const navigate = (next: NavPage) => {
    setPage(next)
    setMobileNavOpen(false)
    const targetPath = next === 'studio' ? '/' : next === 'extract' ? '/unlock' : `/${next}`
    if (window.location.pathname !== targetPath) {
      window.history.pushState({}, '', targetPath)
    }
    window.scrollTo({ top: 0, behavior: 'auto' })
  }

  const studioSectionRef = useRef<HTMLElement>(null)

  useEffect(() => {
    const onPop = () => setPage(pageFromLocation())
    window.addEventListener('popstate', onPop)
    return () => window.removeEventListener('popstate', onPop)
  }, [])

  useEffect(() => {
    const meta = ROUTE_META[page]
    document.title = meta.title
    const descEl = document.querySelector('meta[name="description"]')
    if (descEl) descEl.setAttribute('content', meta.description)
    const ogTitle = document.querySelector('meta[property="og:title"]')
    if (ogTitle) ogTitle.setAttribute('content', meta.title)
    const ogDesc = document.querySelector('meta[property="og:description"]')
    if (ogDesc) ogDesc.setAttribute('content', meta.description)
    const canonEl = document.querySelector('link[rel="canonical"]')
    if (canonEl) canonEl.setAttribute('href', meta.path)
  }, [page])

  useEffect(() => {
    if (page !== 'studio' || !studioSectionRef.current) return
    const reduced = window.matchMedia?.('(prefers-reduced-motion: reduce)').matches ?? false
    if (reduced) return
    const el = studioSectionRef.current
    const ctx = gsap.context(() => {
      gsap.from('.workbench-reveal', {
        y: 24,
        opacity: 0,
        duration: 0.55,
        stagger: 0.09,
        clearProps: 'transform,opacity',
        ease: 'power3.out',
        scrollTrigger: {
          trigger: el,
          start: 'top 82%',
          once: true,
        },
      })
    }, el)
    return () => ctx.revert()
  }, [page])

  useEffect(() => {
    checkHealth()
      .then((res) => setBackendOk(Boolean(res.ok)))
      .catch(() => {
        setBackendOk(false)
        setStatusText('Start the Python FastAPI server (python app.py) to enable generation.')
        setStatusKind('error')
      })

    fetchTemplates()
      .then((list) => {
        setTemplates(list)
        const initial: Record<string, Record<string, string>> = {}
        for (const tpl of list) {
          const vals: Record<string, string> = {}
          for (const field of tpl.fields) vals[field.key] = field.default
          initial[tpl.id] = vals
        }
        setTemplateValuesById(initial)
      })
      .catch(() => {
        // handled by backendOk state
      })
  }, [])

  useEffect(() => {
    return () => {
      if (previewUrl) URL.revokeObjectURL(previewUrl)
    }
  }, [previewUrl])

  const handleSelectImage = async (file: File) => {
    setSelectedFile(file)
    setGenerated(null)
    setSourceInspect(null)
    setOutputStem(fileStem(file.name))
    setPreviewTab('image')
    const url = URL.createObjectURL(file)
    setPreviewUrl((prev) => {
      if (prev) URL.revokeObjectURL(prev)
      return url
    })

    try {
      const bitmap = await createImageBitmap(file)
      setDimensions({ width: bitmap.width, height: bitmap.height })
      bitmap.close()
    } catch {
      setDimensions(null)
    }

    if (file.type === 'image/png') {
      try {
        const b64 = arrayBufferToBase64(await file.arrayBuffer())
        const report = await inspectPng(b64)
        setSourceInspect(report)
      } catch {
        // ignore pre-conversion inspection issues
      }
    }

    setStatusText('Ready to build. Customize your payload and click Build PixLocket PNG.')
    setStatusKind('neutral')
  }

  const handleUseSample = async () => {
    setSampleLoading(true)
    setImageError(null)
    try {
      const file = await fetchSampleCover()
      await handleSelectImage(file)
      setOutputStem('keepsake')
    } catch (err) {
      setImageError(err instanceof Error ? err.message : 'Could not load sample image.')
    } finally {
      setSampleLoading(false)
    }
  }

  const activeTemplateValues = templateValuesById[selectedTemplateId] ?? {}

  const handlePreviewTemplateOnly = async () => {
    try {
      const res = await previewTemplate(selectedTemplateId, activeTemplateValues)
      setGenerated(null)
      setTemplatePreviewHtml(res.html)
      setPreviewTab('simulate')
    } catch (err) {
      setStatusText(err instanceof Error ? err.message : 'Preview failed.')
      setStatusKind('error')
    }
  }

  const canBuild = Boolean(
    selectedFile &&
      (mode === 'template' ||
        (mode === 'html' && htmlSource.trim().length > 0) ||
        (mode === 'bundle' && (bundleZipBase64 || bundleFiles.length > 0)))
  )

  const handleBuild = async () => {
    if (!selectedFile) return
    setBuilding(true)
    const fmtLabel = outputFormat === 'jpeg' ? 'JPEG' : outputFormat === 'webp' ? 'WebP' : 'PNG'
    setStatusText(`Converting image to ${fmtLabel}, bundling payload, and writing chunks…`)
    setStatusKind('neutral')
    try {
      const { blob } = await fileToFormatBlob(selectedFile, outputFormat)
      const imageBase64 = arrayBufferToBase64(await blob.arrayBuffer())
      const result = await generatePolyglot({
        imageBase64,
        filename: outputStem || fileStem(selectedFile.name),
        payloadMode: mode,
        templateId: selectedTemplateId,
        templateValues: activeTemplateValues,
        htmlSource: mode === 'html' ? htmlSource : undefined,
        bundleZipBase64: mode === 'bundle' && bundleZipBase64 ? bundleZipBase64 : undefined,
        bundleFiles: mode === 'bundle' && !bundleZipBase64 ? bundleFiles : undefined,
        entryPath: mode === 'bundle' ? entryPath : undefined,
        polyglot,
        outputFormat,
      })
      setGenerated(result)
      setTemplatePreviewHtml(result.html)
      setStatusText(
        `Built ${result.png_filename} (${result.inspect.chunk_count} chunks). Click "As HTML" / "As .HTML" to test the hidden payload.`
      )
      setStatusKind('success')
    } catch (err) {
      setStatusText(err instanceof Error ? err.message : 'PixLocket build failed.')
      setStatusKind('error')
    } finally {
      setBuilding(false)
    }
  }

  const navItems: { id: NavPage; label: string }[] = [
    { id: 'studio', label: 'Lock Studio' },
    { id: 'templates', label: 'Templates' },
    { id: 'learn', label: 'Learn' },
    { id: 'extract', label: 'Unlock' },
    { id: 'pdf-expiry', label: 'PDF Expiry' },
  ]

  return (
    <div className="dusk-light-stage min-h-screen text-[#171214]">
      {/* Architectural Optical Darkroom Rail */}
      <header className="optical-header sticky top-0 z-30 text-[#fff6ea] backdrop-blur-md">
        <div className="mx-auto flex h-14 max-w-[1280px] items-stretch justify-between px-4 sm:px-8">
          <button
            type="button"
            onClick={() => navigate('studio')}
            className="font-display group inline-flex items-center gap-3 pr-4 text-lg font-extrabold tracking-tight text-[#fff6ea]"
          >
            <span className="chamfer-sm inline-flex h-8 w-8 items-center justify-center bg-gradient-to-br from-[#ffb24d]/50 to-[#ea580c]/30 p-[1px] transition-transform duration-300 group-hover:scale-105">
              <img
                src="/pixlocket-logo.png"
                alt="PixLocket logo"
                width={30}
                height={30}
                className="chamfer-sm h-full w-full object-cover"
              />
            </span>
            <span className="tracking-[-0.02em]">pixlocket</span>
          </button>

          {/* Desktop Machined Channel Strip */}
          <nav className="hidden items-stretch divide-x divide-white/10 border-x border-white/10 lg:flex" aria-label="Main navigation">
            {navItems.map((item) => {
              const active = page === item.id
              return (
                <button
                  key={item.id}
                  type="button"
                  aria-current={active ? 'page' : undefined}
                  onClick={() => navigate(item.id)}
                  className={`optical-channel inline-flex items-center px-6 text-[14px] font-medium ${
                    active ? 'text-[#ffb24d]' : 'text-[#d8c4b4] hover:bg-white/[0.03] hover:text-[#fff6ea]'
                  }`}
                >
                  <span>{item.label}</span>
                </button>
              )
            })}
          </nav>

          <div className="flex items-center gap-4 pl-4">
            <span className="hidden items-center gap-2 font-mono text-[11px] text-[#cbb6a6] sm:inline-flex">
              <span className={`h-2 w-2 rounded-full ${backendOk === false ? 'bg-[#ef4444]' : 'bg-[#f59e0b] animate-beacon'}`} />
              {backendOk === false ? 'Offline' : 'Local Studio'}
            </span>

            <button
              type="button"
              onClick={() => navigate('extract')}
              className="chamfer-sm group hidden bg-gradient-to-r from-[#ffb24d] to-[#ea580c] p-[1px] transition-transform duration-200 hover:-translate-y-0.5 sm:inline-flex"
            >
              <span className="chamfer-sm inline-flex items-center bg-[#140d10] px-4 py-1.5 text-xs font-semibold text-[#fff6ea] transition-colors group-hover:bg-[#ea580c] group-hover:text-white">
                Open Photo
              </span>
            </button>

            <button
              type="button"
              aria-label="Toggle navigation menu"
              onClick={() => setMobileNavOpen((v) => !v)}
              className="chamfer-sm inline-flex h-9 w-9 items-center justify-center border border-white/15 bg-white/5 text-[#fff6ea] lg:hidden"
            >
              {mobileNavOpen ? <X className="h-4 w-4" /> : <Menu className="h-4 w-4" />}
            </button>
          </div>
        </div>

        {/* Mobile Sheet */}
        {mobileNavOpen && (
          <nav className="border-t border-white/10 bg-[#130f13]/95 px-5 py-4 backdrop-blur-xl lg:hidden">
            <div className="flex flex-col divide-y divide-white/10">
              {navItems.map((item) => (
                <button
                  key={item.id}
                  type="button"
                  onClick={() => navigate(item.id)}
                  className={`flex items-center justify-between py-3.5 text-left text-base font-semibold ${
                    page === item.id ? 'text-[#ffb24d]' : 'text-[#fff6ea]'
                  }`}
                >
                  <span>{item.label}</span>
                  <span className="font-mono text-xs text-[#cbb6a6]">→</span>
                </button>
              ))}
            </div>
          </nav>
        )}
      </header>

      {/* Main Content */}
      <main>
        {page === 'studio' && (
          <>
            <WebGLDarkroomHero
              onStartStudio={() => {
                document.getElementById('studio-workbench')?.scrollIntoView({ behavior: 'smooth' })
              }}
              onOpenUnlock={() => navigate('extract')}
              onOpenTemplates={() => navigate('templates')}
            />

            <BinaryDissectionBand />

            <section ref={studioSectionRef} id="studio-workbench" className="relative mx-auto max-w-[1280px] px-5 py-16 sm:px-10">
              <div className="workbench-reveal mb-8 flex flex-wrap items-end justify-between gap-4 border-b border-[#e4d8ca] pb-5">
                <div>
                  <span className="font-mono text-xs font-semibold text-[#ea580c]">02 — Studio Workbench</span>
                  <h2 className="font-display mt-1 text-3xl font-bold tracking-tight text-[#171214] sm:text-4xl">
                    Build your PixLocket
                  </h2>
                </div>
                <span className="inline-flex items-center gap-2 rounded-full border border-[#e4d8ca] bg-white/70 px-3.5 py-1 font-mono text-xs text-[#6c5d58] backdrop-blur">
                  <span className="h-1.5 w-1.5 rounded-full bg-[#f59e0b]" />
                  Local processing · PNG + iTXt
                </span>
              </div>

              <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
                <div className="workbench-reveal space-y-6 lg:col-span-6">
                  <ImageDropPanel
                    selectedFile={selectedFile}
                    dimensions={dimensions}
                    outputStem={outputStem}
                    outputExtension={outputFormat === 'jpeg' ? 'jpg' : outputFormat}
                    onOutputStemChange={setOutputStem}
                    onSelectFile={(file) => void handleSelectImage(file)}
                    onUseSample={handleUseSample}
                    sampleLoading={sampleLoading}
                    error={imageError}
                    onError={setImageError}
                  />

                  <PayloadPanel
                    mode={mode}
                    onModeChange={setMode}
                    templates={templates}
                    selectedTemplateId={selectedTemplateId}
                    onSelectTemplate={(id) => {
                      setSelectedTemplateId(id)
                      setGenerated(null)
                    }}
                    templateValues={activeTemplateValues}
                    onTemplateValueChange={(key, value) =>
                      setTemplateValuesById((prev) => ({
                        ...prev,
                        [selectedTemplateId]: { ...(prev[selectedTemplateId] ?? {}), [key]: value },
                      }))
                    }
                    onOpenTemplatesGallery={() => navigate('templates')}
                    onPreviewTemplateOnly={() => void handlePreviewTemplateOnly()}
                    htmlSource={htmlSource}
                    onHtmlSourceChange={setHtmlSource}
                    htmlFilename={htmlFilename}
                    onHtmlFilenameChange={setHtmlFilename}
                    bundleZipName={bundleZipName}
                    bundleZipSize={bundleZipSize}
                    bundleFiles={bundleFiles}
                    entryPath={entryPath}
                    onEntryPathChange={setEntryPath}
                    onUploadBundleZip={(name, size, b64) => {
                      setBundleZipName(name)
                      setBundleZipSize(size)
                      setBundleZipBase64(b64)
                      setBundleFiles([])
                    }}
                    onUploadBundleFiles={(files) => {
                      setBundleFiles(files)
                      setBundleZipName(null)
                      setBundleZipSize(null)
                      setBundleZipBase64(null)
                    }}
                    polyglot={polyglot}
                    onPolyglotChange={setPolyglot}
                    outputFormat={outputFormat}
                    onOutputFormatChange={setOutputFormat}
                    canBuild={canBuild}
                    building={building}
                    onBuild={() => void handleBuild()}
                    statusText={statusText}
                    statusKind={statusKind}
                  />
                </div>

                <div className="workbench-reveal lg:col-span-6">
                  <DualPreviewLab
                    previewImageUrl={previewUrl}
                    dimensions={dimensions}
                    sourceInspect={sourceInspect}
                    generated={generated}
                    templatePreviewHtml={templatePreviewHtml}
                    activeTab={previewTab}
                    onTabChange={setPreviewTab}
                  />
                </div>
              </div>
            </section>
          </>
        )}

        <Suspense
          fallback={
            <div className="dusk-dark-stage flex min-h-[60vh] items-center justify-center px-5 font-mono text-xs text-[#cbb6a6]">
              Loading PixLocket view…
            </div>
          }
        >
          {page === 'templates' && (
            <TemplateGallery
              templates={templates}
              onUseTemplate={(tplId, customValues) => {
                setSelectedTemplateId(tplId)
                setTemplateValuesById((prev) => ({
                  ...prev,
                  [tplId]: { ...(prev[tplId] ?? {}), ...customValues },
                }))
                setMode('template')
                navigate('studio')
              }}
            />
          )}

          {page === 'learn' && <LearnPage />}

          {page === 'extract' && <UnlockPage />}
          {page === 'pdf-expiry' && <PdfExpiryPage />}
        </Suspense>
      </main>

      {/* Warm Dusk Glass Editorial Footer */}
      <footer className="border-t border-white/10 bg-[#0d0a0c] text-[#fff6ea]">
        <div className="mx-auto flex max-w-[1280px] flex-wrap items-center justify-between gap-4 px-5 py-9 sm:px-10">
          <div className="font-display inline-flex items-center gap-2.5 text-sm font-bold text-[#fff6ea]">
            <img
              src="/pixlocket-logo.png"
              alt="PixLocket logo"
              width={24}
              height={24}
              className="h-6 w-6 rounded-md object-cover ring-1 ring-white/15"
            />
            <span>pixlocket</span>
          </div>
          <div className="flex flex-wrap gap-6 text-xs font-medium text-[#cbb6a6]">
            {navItems.map((item) => (
              <button
                key={item.id}
                type="button"
                onClick={() => navigate(item.id)}
                className="transition hover:text-[#ffb24d]"
              >
                {item.label}
              </button>
            ))}
          </div>
          <div className="font-mono text-[11px] text-[#cbb6a6]/80">PNG · iTXt · HTML5 · CRC32</div>
        </div>
      </footer>
    </div>
  )
}
