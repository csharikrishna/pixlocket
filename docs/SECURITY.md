# Security & Isolation Model

PixLocket is designed so user inputs and uploaded codebases cannot inject scripts into the PixLocket web application or write arbitrary files to the host.

## 1. Built-in Template Escaping (Backend)

All template rendering runs on the Python backend in `src/templates.py`:
- HTML elements receive values escaped with `html.escape(..., quote=True)`.
- Values embedded inside `<script>` JSON payloads use `_safe_json_for_script()`, escaping `<`, `>`, `&`, `\u2028`, and `\u2029` to prevent `</script>` breakout.

## 2. Ephemeral Opaque Sandbox & Strict CSP

- PixLocket sets a strict `Content-Security-Policy` on the main app:
  `default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' blob: data:; font-src 'self' data:; connect-src 'self'; frame-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'`
- Live template previews, `.html` simulations, and unlocked reveals are posted to `/api/sandbox` and loaded via `/sandbox/{token}` inside `<iframe sandbox="allow-scripts allow-modals">` **without** `allow-same-origin`. `/sandbox/{token}` responses enforce `sandbox allow-scripts allow-modals`, `Cache-Control: no-store`, and `frame-ancestors 'self'`, isolating user HTML/JS in a null opaque origin with no access to PixLocket's DOM or API.
- The React frontend never renders user HTML via `dangerouslySetInnerHTML`.

## 3. In-Memory Upload & ZIP Guardrails

- Uploaded images are decoded client-side and capped at **16 MB** and **24 megapixels**.
- Uploaded ZIP codebases are read strictly in memory (`io.BytesIO`), never extracted to disk:
  - Rejects `..` path traversal, leading `/`, Windows drive prefixes, and Unix symlinks.
  - Enforces a **250-file** limit, **12 MB** streamed unpacked size cap (protecting against decompression bombs), and **8 MB** bundled HTML cap.
