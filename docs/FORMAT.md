# PixLocket PNG + HTML Polyglot Format

## PNG chunk framing

Every PNG begins with the 8-byte signature `89 50 4E 47 0D 0A 1A 0A`, followed by chunks:

```text
+----------------------+----------------------+----------------------+----------------------+
| Length (4 bytes BE)  | Type (4 bytes)       | Data (Length bytes)  | CRC32 (4 bytes)      |
+----------------------+----------------------+----------------------+----------------------+
```

PixLocket inserts one uncompressed `iTXt` chunk immediately after `IHDR`, before `IDAT`.

## Dual-nature `iTXt` payload

- **Keyword**: `PixLocket HTML` (also accepts legacy `PolyglotLab HTML` on extraction)
- **Compression flag / method**: `0` / `0` (uncompressed UTF-8)
- **Text payload** (when Dual-Nature Polyglot Mode is enabled):
  1. Begins with `>` to terminate any accidental `<` byte sequence in the preceding `IHDR` header.
  2. Hides initial binary header bytes with `<style id="pl-hide">...</style>`.
  3. Executes `<script id="pl-boot">` containing the UTF-8 HTML encoded as Base64 inside markers `<!--PL:HTML:B64-->` ... `<!--/PL:HTML:B64-->`, then calls `document.open(); document.write(html); document.close();`.
  4. Immediately enters `<div hidden style="display:none"><plaintext>` so trailing `IDAT` binary pixel bytes are locked into HTML5 PLAINTEXT state and never leak onto the rendered page.

## Multi-Format Containers (`JPEG`, `WebP`, `ZIP`, & Archive Vaults)

In addition to dual-nature PNG polyglots, PixLocket supports packing and extracting across multiple formats cleanly:

- **JPEG (`PLKTZ` `APP15` segments)**: `embed_html_into_jpeg()` zlib-compresses the UTF-8 payload and splits it into up to `58,000`-byte sequential `APP15` (`0xFF 0xEF`) segments prefixed with `b"PLKTZ" + uint16(index) + uint16(total)` inserted right after `SOI` (`FF D8`). Extraction (`_extract_from_jpeg` & `PixLocket_Viewer.html`) reassembles `PLKTZ` segments cleanly via bounded decompression (12 MB max) and also falls back to legacy `COM` (`FF FE`), `APPn`/XMP markers, or trailing PNG streams.
- **WebP (`PLKT` RIFF chunk)**: `embed_html_into_webp()` appends a `PLKT` chunk carrying `b"PLKTZ" + zlib(html)` and updates the RIFF size header cleanly.
- **ZIP Archives & Non-HTML File Vaults**: Any uploaded `.zip` or multi-file folder containing non-HTML files (e.g., images, PDFs, audio, code, text without `index.html`) packs automatically into an interactive self-contained HTML5 **Archive Vault** (`__pixlocket_vault.html`) with inline previews and individual/archive downloads. Passing any PixLocket `.zip` directly to `/api/extract` or `/unlock` unpacks contained `.png`/`.jpg`/`.webp`/`.html` or non-HTML vaults in memory.

## Extraction & unlocking (`Path 2`)

PixLocket supports lossless unlocking across `.png`, `.html.png`, `.jpg`/`.jpeg`, `.webp`, `.gif`, `.zip`, and `.html` files:

1. **Web Unlocker (`/unlock`)** & **API (`POST /api/extract`)**: `extract_any_container()` verifies PNG CRCs or decodes JPEG `PLKTZ`/WebP `PLKT`/ZIP/HTML payloads in memory, mounts HTML safely inside `/sandbox/{token}` behind an optical darkroom scanner & shutter reveal, and diagnoses messaging-compressed JPEGs/stripped PNGs with clear Document-send steps.
2. **Offline Viewer (`PixLocket_Viewer.html`)**: Parses PNG `iTXt` chunks, JPEG `PLKTZ`/`COM`/`APPn` segments, and WebP `PLKT` chunks client-side (`DataView` + `DecompressionStream('deflate')`) completely offline.
3. **Direct Browser Polyglot**: When saved or accessed as `.html`, a dual-nature PNG executes `<script id="pl-boot">` immediately on load while locking trailing `IDAT` bytes inside `<div hidden><plaintext>`.
