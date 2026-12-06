<p align="center">
  <img src="assets/pixlocket_og_banner.png" alt="PixLocket — One photo. A living app inside." width="100%" />
</p>

# PixLocket — Dual-Nature PNG Studio

> **Live Studio:** <https://pixlocket.vercel.app> · **GitHub:** <https://github.com/csharikrishna/pixlocket>  
> **Lock Path:** <https://pixlocket.vercel.app/lock> · **Unlock Path:** <https://pixlocket.vercel.app/unlock> · **Offline Viewer:** <https://pixlocket.vercel.app/api/offline-viewer>

A local-first studio built around **two clean paths** — **Locking** interactive HTML5 experiences or arbitrary `.zip` file vaults inside `.png`, `.jpg`, or `.webp` photographs, and **Unlocking** any PixLocket file effortlessly across desktop or mobile.

The output stays a valid, crisp photograph in every image gallery — and unfolds into a living interactive page or downloadable File Vault when unlocked.

---

## Two Core Paths

### Path 1 — Locking (`/` or `/lock`)
Turn any photo into a locked PixLocket artifact in three steps inside **Lock Studio**:
1. **Cover Image**: Drop any browser-supported image (`.png`, `.jpg`, `.webp`, `.gif`, `.avif`, capped at 24 MP / 16 MB).
2. **Hidden Payload**: Choose one of **10 zero-dependency animated customizable templates**, upload custom `.html`, or upload **any `.zip` archive or project folder** (websites with `index.html` bundle inline; arbitrary non-HTML `.zip` archives/files pack automatically into a self-contained **Archive Vault**).
3. **Output Format & Dual Inspection**: Choose **`PNG (.png)`** (true dual-nature polyglot renamable to `.html`), **`JPEG (.jpg)`** (`PLKTZ` `APP15` chunks), or **`WebP (.webp)`** (RIFF `PLKT` chunk). Preview visually, test the hidden payload live, inspect chunks, or export a `.zip` bundle (with `PixLocket_Viewer.html`).

### Path 2 — Unlocking (`/unlock` or `/extract`)
Zero-renaming multi-format unlocker for locked `.png`, `.html.png`, `.jpg`/`.jpeg`, `.webp`, `.gif`, `.zip` bundles, or `.html` files:
- **Web Unlocker (`/unlock`)**: Drag, browse, or paste (`Ctrl+V`) any PixLocket file onto `/unlock` to launch the optical darkroom scanner, verify chunks, turn the key dial, part the fluted shutters seamlessly, inspect binary chunks, save `.html` or hidden `.zip` vaults, or launch fullscreen. If messaging compression (like WhatsApp standard Photo mode) stripped metadata chunks, `/unlock` diagnoses why and shows exact Document-send recovery steps.
- **Standalone Offline Unlocker (`PixLocket_Viewer.html`)**: Included in every bundle ZIP or downloadable at `/api/offline-viewer`. Runs 100% offline in any browser across `.png`, `.html.png`, `.jpg` (`PLKTZ`), `.webp` (`PLKT`), and `.html` files with matching shutter choreography.
- **Terminal Rename (`ren` / `mv` — Reliable `.png` -> `.html`)**:
  File Explorer renaming often hides or re-appends `.png`. Instead, open a terminal inside the file's folder (on Windows, click the Explorer address bar `Alt+D`, type `cmd`, and press Enter) and run:
  - **Windows CMD / PowerShell**:
    ```bat
    ren filename.png filename.html
    ```
    *(If you already have a `.html.png` file, run `ren filename.html.png filename.html`.)*
  - **macOS / Linux**:
    ```bash
    mv filename.png filename.html
    ```
  Then double-click `filename.html` to launch the interactive page in any browser.

---

## Built-In Templates (`10` Free Offline-Ready Experiences)

- **Eternal Bloom** — Wax-sealed love letter + rose-petal Canvas + fireworks finale
- **Midnight Vinyl** — Spinning vinyl turntable + Web Audio synth + tracklist memories
- **Sky Lanterns** — Drifting glowing lanterns + tap-to-explode fireworks + milestone day counter
- **Polaroid Table** — Interactive 3D flip-over Polaroids with secret back notes
- **Heartlock Quiz** — 3-riddle lock with custom Q&A before the big reveal
- **Golden Confetti** — Physics confetti cannon + milestone card
- **Starfall Breakout** — Neon-glass Canvas Breakout arcade game
- **Cipher Vault** — Matrix glyph rain + scramble-decrypt dossier
- **Starlit Keepsake** — 3D-tilt memory deck over drifting starfield
- **Obsidian Card** — Pointer-reactive particle mesh bio card

---

## Stack & Security Highlights

- **Frontend**: React 19, TypeScript, Tailwind CSS v4, **OGL WebGL** fluted-glass optical hero with shader-immersed **Syne** display typography, **Instrument Sans**, **IBM Plex Mono**, and **GSAP ScrollTrigger** choreography.
- **Backend**: Python FastAPI (`app.py`, port `8765`), in-memory ZIP/folder bundler (`src/codebase_bundler.py`) with Zip-Slip & decompression-bomb limits, PNG `iTXt` framing & CRC32 validation (`src/png_bundle.py`).
- **Sandbox & Escaping**: All template fields use backend `html.escape` and script-safe JSON encoding; all user/template HTML previews execute inside `/sandbox/{token}` with `sandbox="allow-scripts allow-modals"` (opaque origin) and strict CSP on the host app.

---

## Run locally

```bash
pip install -r requirements.txt
python app.py
```

Open <http://127.0.0.1:8765> (`/` or `/lock` to lock photos, `/unlock` to unlock them).

To develop or rebuild the React + TypeScript + Vite frontend:

```bash
cd frontend
npm install
npm run build
```

## Run tests

```bash
python -m unittest discover -s tests -v
```

## Deploy to Vercel

PixLocket ships ready for Vercel via [`vercel.json`](vercel.json) and [`api/index.py`](api/index.py) (Vite static bundle + FastAPI Python serverless runtime):

```bash
vercel deploy --prod
```

## Further Documentation & AI Context

- [Architecture & Two-Path API](docs/ARCHITECTURE.md)
- [PNG `iTXt` Polyglot Binary Format](docs/FORMAT.md)
- [Security & Sandbox Isolation Model](docs/SECURITY.md)
- [AI Coding Agent Guide (`AGENTS.md`)](AGENTS.md)
- [Claude / Quick Handoff (`CLAUDE.md`)](CLAUDE.md)
- [LLMs Discovery Summary (`llms.txt`)](frontend/public/llms.txt)

## Experimental PDF expiry

Visit `/pdf-expiry` after rebuilding the frontend. Supports PDFs up to **10 MB** across two modes: **Browser Timed HTML (`.html`)** (built client-side for Chrome, Edge, Firefox, and Brave—renders until the UTC deadline with a live timer, then clears and shows an expired screen) and **Acrobat OCG (`.pdf`)** (up to 500 static pages with document-open JavaScript for Adobe Acrobat Reader desktop). This is **not DRM**: local clocks, DevTools/source inspection, layers, or extraction can bypass client-side expiry. See [PDF expiry lab](docs/PDF_EXPIRY.md) for details.

### Hosted first-open expiry (optional)

For Chrome/Edge, `/api/timed-reader` produces a PDF access ticket and browser link with a persistent server-controlled deadline. The direct reading link starts the timer automatically in a visible browser tab and the viewer blanks the document at expiry. Requires internet access, a persistent server and creator key; disabled on Vercel. See [setup and limitations](docs/HOSTED_TIMED_READER.md).
