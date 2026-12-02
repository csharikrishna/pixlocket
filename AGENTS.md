# AGENTS.md — AI Coding Agent & Repository Guide for PixLocket

Welcome, autonomous agent. This file gives you everything needed to understand, modify, build, test, and verify **PixLocket** safely without breaking security invariants or UI craftsmanship.

## 1. Project Identity & Two Core Paths

**PixLocket** is a local-first dual-nature PNG + HTML5 studio organized around two clean paths:

1. **Path 1 — Locking (`/` or `/lock`)**: Normalizes a cover photo (`.png`, `.jpg`, `.webp`, capped at 24 MP / 16 MB) and embeds a self-contained HTML5 payload (1 of 10 escaped templates, custom HTML, or an in-memory bundled multi-file codebase) inside an uncompressed PNG `iTXt` chunk (`PixLocket HTML`) right after `IHDR`.
2. **Path 2 — Unlocking (`/unlock` or `/extract`)**: Extracts and verifies CRC32 checksums of any locked PixLocket PNG (even if Windows Explorer created a `.html.png` double extension), mounts the hidden HTML inside an isolated `/sandbox/{token}` viewport behind a rotary-key fluted shutter reveal, or unlocks 100% offline via `PixLocket_Viewer.html` (`GET /api/offline-viewer`) or terminal rename (`ren photo.png photo.html` / `mv photo.png photo.html`).

---

## 2. Repository Map

```text
Polyglot_Lab_Generator/
├── app.py                              # FastAPI API, security headers, ephemeral /sandbox/{token}, SPA static host (:8765)
├── src/
│   ├── png_bundle.py                   # PNG signature/chunk parser, CRC32 verification, iTXt polyglot embed/extract
│   ├── templates.py                    # 10 zero-dependency HTML5 customizable animated templates (strictly escaped)
│   ├── codebase_bundler.py             # In-memory ZIP & folder bundler (Zip-Slip, symlink, 250 files, 12 MB guards)
│   ├── viewer_template.py              # Standalone offline PixLocket_Viewer.html generator
│   ├── game_template.py                # Backward-compatible breakout wrapper -> templates.py
│   └── cli.py                          # CLI utility (`python -m src.cli`)
├── frontend/
│   ├── index.html                      # Canonical meta, OpenGraph/Twitter tags, Schema.org JSON-LD (SoftwareApplication, FAQPage, HowTo)
│   ├── public/                         # Copied verbatim into dist/: pixlocket-logo.png, og-banner.png, robots.txt, sitemap.xml, llms.txt
│   └── src/
│       ├── App.tsx                     # SPA router (/lock, /templates, /learn, /unlock), dynamic route SEO metadata, shell
│       ├── index.css                   # Theme tokens, glassmorphic utilities, tactical locket/shutter pill CSS
│       └── components/
│           ├── WebGLDarkroomHero.tsx   # OGL WebGL fluted-glass sunset shader + shader-immersed Syne typography
│           ├── BinaryDissectionBand.tsx# Interactive IHDR / iTXt / IDAT byte explainer with GSAP ScrollTrigger
│           ├── ImageDropPanel.tsx      # Cover image dropzone & client-side Canvas-to-PNG conversion
│           ├── PayloadPanel.tsx        # 10 templates / custom HTML / multi-file ZIP & folder bundler UI
│           ├── DualPreviewLab.tsx      # As .PNG / As .HTML / Chunks inspector + ZIP export + terminal rename guide
│           ├── TemplateGallery.tsx     # Full template gallery with live customization & sandbox preview
│           ├── LearnPage.tsx           # Interactive 5-step binary walkthrough, SVG pipeline diagram, 4-way CLI/unlock guide
│           └── UnlockPage.tsx          # Zero-blink persistent iframe theater + rotary key & fluted shutter choreography
├── docs/                               # ARCHITECTURE.md, FORMAT.md, SECURITY.md
└── tests/test_png_bundle.py            # Unittest suite covering PNG format, bundler security, templates, API, and SEO endpoints
```

---

## 3. Build, Run & Test Commands

> On Windows PowerShell, chain commands with `;` instead of `&&`.

```powershell
# Rebuild React + TypeScript + Vite bundle (required after editing frontend/src/ or frontend/public/)
cd frontend; npm run build; cd ..

# Run backend, security, polyglot, and SEO/AEO endpoint test suite
python -m unittest discover -s tests -v

# Start local production studio server at http://127.0.0.1:8765
python app.py
```

---

## 4. Non-Negotiable Architecture & Security Rules

1. **Sandbox Isolation (`/api/sandbox` → `/sandbox/{token}`)**: Never render untrusted or template HTML using `blob:` URLs, `data:` URLs, or `srcdoc`—Chromium inherits parent CSP (`script-src 'self'`) and blocks inline `<script>` inside `blob:`/`srcdoc`. Always use `/api/sandbox` + `<iframe sandbox="allow-scripts allow-modals">` without `allow-same-origin`.
2. **Template XSS Defense**: All user inputs interpolated into HTML text nodes in `src/templates.py` MUST go through `html.escape(..., quote=True)`. Any JSON embedded inside `<script>` tags MUST use `_safe_json_for_script()` to escape `<`, `>`, `&`, `\u2028`, and `\u2029`.
3. **Zero Disk Extraction for Untrusted ZIPs**: `src/codebase_bundler.py` reads archives strictly in `io.BytesIO`, enforces Zip-Slip path checks, rejects symlinks, and caps uploads at 250 files / 12 MB unpacked.
4. **No `F2` Windows Explorer Advice**: Do not tell end users to press `F2` in Windows File Explorer to change `.png` to `.html`; hidden extensions create `.html.png`. Always recommend zero-rename `/unlock` / `PixLocket_Viewer.html` or terminal `ren` / `mv`.
5. **Visual System Discipline**: Maintain the **Obsidian Dusk (`#0d0a0c`) + Warm Parchment (`#f6efe6`) + Sunset Orange/Amber (`#ea580c` → `#f59e0b` → `#ffb24d`)** aesthetic paired with `@fontsource/syne`, `@fontsource/instrument-sans`, and `@fontsource/ibm-plex-mono`. Avoid heavy stacked `backdrop-filter` blurs on scrollable cards (`WebGLDarkroomHero` uses an `IntersectionObserver` to pause WebGL offscreen).
6. **Always Sync Frontend Build Before Testing Server**: `app.py` serves `frontend/dist/`. After any frontend edit, run `cd frontend; npm run build; cd ..`.
