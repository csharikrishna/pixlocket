# PixLocket Architecture

## Two-Path Runtime Topology

PixLocket pairs a React 19 + TypeScript + Tailwind CSS v4 + OGL WebGL + GSAP frontend (`frontend/`) with a Python FastAPI backend (`app.py`) organized around **Locking** and **Unlocking** flows:

```text
Browser UI (frontend/dist/)
  ├── Path 1 · Locking (/ or /lock)
  │     ├── WebGL Sunset Fluted-Glass Hero (shader-immersed Syne typography + pointer lens)
  │     ├── Binary Dissection Band (interactive IHDR / iTXt / IDAT inspector)
  │     └── Lock Studio Workbench (Canvas -> PNG normalize, 10 Templates / HTML / Codebase bundler, Dual Preview)
  ├── Templates Gallery (/templates) — Live customizable preview + source inspection
  ├── Learn Hub (/learn) — Step-by-step hex & dual-parser walkthrough + SVG architecture
  └── Path 2 · Unlocking (/unlock or /extract)
        └── Zero-blink persistent iframe theater + rotary key dial & fluted shutter reveal + chunk inspector
        │
        ▼  JSON over localhost HTTP
FastAPI Backend (app.py)
  ├── Security Middleware (CSP, X-Frame-Options, nosniff, Referrer-Policy)
  ├── Ephemeral Sandbox Store (/api/sandbox -> /sandbox/{token}, sandbox allow-scripts allow-modals)
  ├── src/templates.py        (10 zero-dependency escaped HTML5 templates)
  ├── src/codebase_bundler.py (In-memory ZIP/folder bundler + Zip-Slip guard)
  ├── src/png_bundle.py       (PNG validation, iTXt polyglot packing, CRC32)
  ├── src/viewer_template.py  (Standalone offline PixLocket_Viewer.html with split-shutter reveal)
  └── ZIP Packager            (name.png + standalone.html + PixLocket_Viewer.html + manifest + README)
```

## API Endpoints

- `GET /api/health` — Backend liveness and version (`2.1.0`).
- `GET /api/templates` — Lists the 10 built-in templates and customizable field schemas.
- `POST /api/templates/preview` — Renders a template on the backend for live preview or source inspection.
- `POST /api/inspect` — Validates PNG structure/CRCs and returns chunk offsets, sizes, and metadata flags.
- `POST /api/generate` — Validates the input PNG, compiles the payload (`template`, `html`, or `bundle`), embeds the `iTXt` chunk, and returns the dual-nature PNG + inspection report.
- `POST /api/package-zip` — Packages `<stem>.png`, `<stem>_standalone.html`, `PixLocket_Viewer.html`, `manifest.json`, and `README.txt` into a downloadable ZIP.
- `GET /api/offline-viewer` — Downloads the standalone `PixLocket_Viewer.html` offline unlocker.
- `POST /api/extract` — Validates a PNG and extracts the clean HTML payload.
- `POST /api/sandbox` & `GET /sandbox/{token}` — Stores and serves temporary (`no-store`) isolated HTML previews for `<iframe sandbox="allow-scripts allow-modals">`.
