import { useRef, useState } from 'react'
import { Image as ImageIcon, Loader2, Upload } from 'lucide-react'
import { MAX_IMAGE_BYTES, MAX_PIXELS, prettyBytes } from '../utils/binary'

interface ImageDropPanelProps {
  selectedFile: File | null
  dimensions: { width: number; height: number } | null
  outputStem: string
  outputExtension?: string
  onOutputStemChange: (stem: string) => void
  onSelectFile: (file: File) => void
  onUseSample: () => Promise<void>
  sampleLoading: boolean
  error: string | null
  onError: (msg: string | null) => void
}

export function ImageDropPanel({
  selectedFile,
  dimensions,
  outputStem,
  outputExtension = 'png',
  onOutputStemChange,
  onSelectFile,
  onUseSample,
  sampleLoading,
  error,
  onError,
}: ImageDropPanelProps) {
  const inputRef = useRef<HTMLInputElement>(null)
  const [dragging, setDragging] = useState(false)
  const [decoding, setDecoding] = useState(false)

  const handleFile = async (file: File | undefined | null) => {
    if (!file || decoding) return
    onError(null)
    if (!file.type.startsWith('image/')) {
      onError('Choose a PNG, JPG, or WebP image.')
      return
    }
    if (file.size > MAX_IMAGE_BYTES) {
      onError('Image exceeds the 16 MB limit.')
      return
    }
    setDecoding(true)
    try {
      await new Promise((r) => window.requestAnimationFrame(() => r(undefined)))
      const bitmap = await createImageBitmap(file)
      const pixels = bitmap.width * bitmap.height
      bitmap.close()
      if (pixels > MAX_PIXELS) {
        onError('Image exceeds the 24-megapixel limit.')
        return
      }
      onSelectFile(file)
    } catch {
      onError('The browser could not decode this image.')
    } finally {
      setDecoding(false)
    }
  }

  return (
    <section className="glass-light-card rounded-2xl p-5 transition duration-300 hover:border-[#ea580c]/35 sm:p-6">
      <div className="flex items-center justify-between border-b border-[#e8ddd0] pb-3">
        <div className="flex items-center gap-2.5">
          <span className="rounded-md bg-[#ea580c]/12 px-2 py-0.5 font-mono text-xs font-semibold text-[#ea580c]">
            01
          </span>
          <h3 className="text-sm font-semibold text-[#171214]">Cover image</h3>
        </div>
        <span className="font-mono text-[11px] text-[#6c5d58]">PNG · JPG · WebP · GIF · AVIF</span>
      </div>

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
          void handleFile(e.dataTransfer.files?.[0])
        }}
        className={`group mt-4 flex h-36 cursor-pointer flex-col items-center justify-center rounded-xl border border-dashed transition duration-300 ${
          dragging
            ? 'border-[#ea580c] bg-[#fff1e6] shadow-inner'
            : 'border-[#d8c8b6] bg-[#faf4eb]/80 hover:border-[#ea580c] hover:bg-[#fff7ee]'
        }`}
      >
        <input
          ref={inputRef}
          type="file"
          accept="image/*"
          className="hidden"
          onChange={(e) => {
            const f = e.target.files?.[0]
            e.currentTarget.value = ''
            void handleFile(f)
          }}
        />
        <div className="mb-2 flex h-9 w-9 items-center justify-center rounded-full bg-[#171214]/5 text-[#171214] transition group-hover:bg-[#ea580c]/15 group-hover:text-[#ea580c]">
          {decoding ? (
            <Loader2 className="h-4 w-4 animate-spin text-[#ea580c]" />
          ) : selectedFile ? (
            <ImageIcon className="h-4 w-4 text-[#ea580c]" />
          ) : (
            <Upload className="h-4 w-4" />
          )}
        </div>
        <p className="text-sm font-semibold text-[#171214]">
          {decoding ? 'Decoding image frames…' : selectedFile ? selectedFile.name : 'Drop a cover image or click to browse'}
        </p>
        <p className="mt-1 font-mono text-[11px] text-[#6c5d58]">
          {selectedFile
            ? `${prettyBytes(selectedFile.size)}${dimensions ? ` · ${dimensions.width}×${dimensions.height}` : ''}`
            : 'Up to 16 MB · converted locally in browser'}
        </p>
      </div>

      <div className="mt-4 flex flex-wrap items-center justify-between gap-3">
        <button
          type="button"
          onClick={() => void onUseSample()}
          disabled={sampleLoading}
          className="nav-link text-xs font-semibold text-[#ea580c] transition hover:text-[#c2410c] disabled:opacity-50"
        >
          {sampleLoading ? 'Loading sample…' : 'Use sample sunset image ↗'}
        </button>

        <div className="flex items-center gap-2">
          <label htmlFor="outputStem" className="font-mono text-[11px] text-[#6c5d58]">
            Filename
          </label>
          <div className="flex items-center rounded-lg border border-[#e4d8ca] bg-[#faf4eb] px-2.5 py-1 focus-within:border-[#ea580c]">
            <input
              id="outputStem"
              type="text"
              maxLength={64}
              value={outputStem}
              onChange={(e) => onOutputStemChange(e.target.value)}
              placeholder="keepsake"
              className="w-28 bg-transparent font-mono text-xs text-[#171214] outline-none"
            />
            <span className="font-mono text-xs text-[#6c5d58]">.{outputExtension}</span>
          </div>
        </div>
      </div>

      {error && <p className="mt-2.5 font-mono text-xs text-[#dc2626]">{error}</p>}
    </section>
  )
}
