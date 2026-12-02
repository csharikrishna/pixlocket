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

## Extraction & unlocking (`Path 2`)

PixLocket supports lossless unlocking regardless of filename extension quirks (such as Windows Explorer saving `photo.png` as `photo.html.png`):

1. **Web Unlocker (`/unlock`)** & **API (`POST /api/extract`)**: `extract_html_source()` validates the entire PNG signature and every chunk CRC32, locates the `iTXt` chunk (`PixLocket HTML` or legacy `PolyglotLab HTML`), decodes the Base64 payload (or falls back to raw UTF-8 metadata-only PNGs), and mounts the HTML inside an isolated `/sandbox/{token}` viewport behind a rotary-key fluted shutter reveal.
2. **Offline Viewer (`PixLocket_Viewer.html`)**: Parses the PNG chunks purely client-side via `DataView` / `TextDecoder` in JavaScript, animates the split photo shutter when the key is turned, and launches the extracted document cleanly via `document.open(); document.write(html); document.close();`.
3. **Direct Browser Polyglot**: When saved or accessed as `.html`, the browser executes the `iTXt` `<script id="pl-boot">` payload immediately on `DOMContentLoaded` while hiding earlier PNG bytes and locking trailing `IDAT` bytes inside `<div hidden><plaintext>`.
