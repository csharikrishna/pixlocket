export const MAX_IMAGE_BYTES = 16 * 1024 * 1024
export const MAX_PIXELS = 24_000_000

export function prettyBytes(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`
}

export function fileStem(name: string): string {
  return (
    (name || 'polyglot-artifact')
      .replace(/\.[^.]+$/, '')
      .replace(/[^A-Za-z0-9._-]+/g, '_')
      .replace(/^[_\-.]+|[_\-.]+$/g, '')
      .slice(0, 64) || 'polyglot-artifact'
  )
}

export function arrayBufferToBase64(buffer: ArrayBuffer): string {
  const bytes = new Uint8Array(buffer)
  const pieces: string[] = []
  const step = 0x8000
  for (let i = 0; i < bytes.length; i += step) {
    pieces.push(String.fromCharCode(...bytes.subarray(i, i + step)))
  }
  return btoa(pieces.join(''))
}

export function base64ToUint8Array(b64: string): Uint8Array<ArrayBuffer> {
  const binary = atob(b64)
  const buffer = new ArrayBuffer(binary.length)
  const bytes = new Uint8Array(buffer)
  for (let i = 0; i < binary.length; i += 1) {
    bytes[i] = binary.charCodeAt(i)
  }
  return bytes
}

export function downloadBlob(blob: Blob, filename: string): void {
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = filename
  document.body.appendChild(link)
  link.click()
  link.remove()
  setTimeout(() => URL.revokeObjectURL(url), 1500)
}

export async function fileToFormatBlob(
  file: File,
  format: 'png' | 'jpeg' | 'webp' = 'png'
): Promise<{ blob: Blob; width: number; height: number }> {
  const bitmap = await createImageBitmap(file)
  let width = bitmap.width
  let height = bitmap.height
  if (width * height > MAX_PIXELS) {
    bitmap.close()
    throw new Error('This image exceeds the 24-megapixel limit.')
  }

  const mime = format === 'jpeg' ? 'image/jpeg' : format === 'webp' ? 'image/webp' : 'image/png'
  const encodeCanvas = async (w: number, h: number): Promise<Blob> => {
    const canvas = document.createElement('canvas')
    canvas.width = w
    canvas.height = h
    const context = canvas.getContext('2d', { alpha: format !== 'jpeg' })
    if (!context) throw new Error('Could not initialize 2D canvas context.')
    if (format === 'jpeg') {
      context.fillStyle = '#0d0a0c'
      context.fillRect(0, 0, w, h)
    }
    context.drawImage(bitmap, 0, 0, w, h)
    return new Promise<Blob>((resolve, reject) => {
      canvas.toBlob(
        (result) =>
          result ? resolve(result) : reject(new Error(`Could not convert this image to ${format.toUpperCase()}.`)),
        mime,
        format === 'png' ? undefined : 0.92
      )
    })
  }

  let blob = await encodeCanvas(width, height)
  const isLocal = window.location.hostname === '127.0.0.1' || window.location.hostname === 'localhost'
  const safeMaxBytes = isLocal ? MAX_IMAGE_BYTES : 2_900_000

  // Smoothly downscale oversized high-res images when running behind hosted serverless 4.5 MB body caps
  let attempt = 0
  while (blob.size > safeMaxBytes && attempt < 3 && width > 480 && height > 480) {
    const ratio = Math.sqrt((safeMaxBytes * 0.82) / blob.size)
    width = Math.max(480, Math.round(width * Math.min(0.85, ratio)))
    height = Math.max(480, Math.round(height * Math.min(0.85, ratio)))
    blob = await encodeCanvas(width, height)
    attempt += 1
  }
  bitmap.close()

  if (blob.size > MAX_IMAGE_BYTES) {
    throw new Error(`Converted ${format.toUpperCase()} exceeds the 16 MB limit.`)
  }
  return { blob, width, height }
}

export async function fileToPngBlob(file: File): Promise<{ blob: Blob; width: number; height: number }> {
  return fileToFormatBlob(file, 'png')
}
