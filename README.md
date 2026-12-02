<p align="center">
  <img src="assets/pixlocket_og_banner.png" alt="PixLocket — One photo. A living app inside." width="100%" />
</p>

# PixLocket — Dual-Nature PNG Studio

> **Live Studio:** <https://pixlocket.vercel.app>  
> **Lock Path:** <https://pixlocket.vercel.app/lock> · **Unlock Path:** <https://pixlocket.vercel.app/unlock> · **Offline Viewer:** <https://pixlocket.vercel.app/api/offline-viewer>

A local-first studio built around **two clean paths** — **Locking** interactive HTML5 web experiences inside ordinary `.png` photographs, and **Unlocking** any PixLocket photo effortlessly across desktop or mobile.

The output stays a valid, crisp PNG image in every photo gallery — and unfolds into a living interactive page when unlocked.

---

## Two Core Paths

### Path 1 — Locking (`/` or `/lock`)
Turn any photo into a dual-nature PNG polyglot in three steps inside **Lock Studio**:
1. **Cover Image**: Drop a `.png`, `.jpg`, or `.webp` photo (normalized locally via Canvas, capped at 24 MP / 16 MB).
2. **Hidden Payload**: Choose one of **10 zero-dependency animated customizable templates**, upload custom `.html`, or bundle an entire multi-file codebase (`.zip` or project folder — CSS, JS, ES modules, images, fonts, and JSON inlined in memory).
3. **Dual-Nature Pack & Inspection**: Inspect `As .PNG`, simulate `As .HTML`, audit binary chunks (`IHDR`, `iTXt`, `IDAT`, `IEND`), and download the `.png`, `.html`, or full `.zip` bundle (including `PixLocket_Viewer.html`).

### Path 2 — Unlocking (`/unlock` or `/extract`)
Zero-renaming and polyglot ways to open any locked PixLocket image (even if Windows renamed `photo.png` to `photo.html.png`):
- **Web Unlocker (`/unlock`)**: Drag, browse, or paste (`Ctrl+V`) any PixLocket photo onto `/unlock` to verify CRC32 checksums, turn the optical key dial, part the fluted photo shutters seamlessly without flicker, inspect PNG chunks, export clean `.html`, or launch fullscreen.
- **Standalone Offline Unlocker (`PixLocket_Viewer.html`)**: Included in every bundle ZIP or downloadable at `/api/offline-viewer`. Runs 100% offline in any browser with the matching split-shutter key animation and zero renaming required.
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
