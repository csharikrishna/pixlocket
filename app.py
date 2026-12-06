#!/usr/bin/env python3
"""FastAPI backend and static frontend host for PixLocket."""

from __future__ import annotations

import argparse
import base64
import binascii
from collections import OrderedDict
from datetime import datetime, timezone
import io
import json
import os
from pathlib import Path
import re
import secrets
import time
from typing import Any, Literal
import zipfile
import zlib

from fastapi import FastAPI, HTTPException, Query, Request
from starlette.concurrency import run_in_threadpool
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
import uvicorn

from src.codebase_bundler import (
    BundlerError,
    bundle_codebase,
    read_zip_to_files,
    validate_single_html,
)
from src.png_bundle import (
    PNGError,
    detect_non_png_format,
    embed_html_into_jpeg,
    embed_html_into_webp,
    embed_html_source,
    extract_any_container,
    extract_html_source,
    inspect_png,
    validate_png,
)
from src.templates import list_templates, render_template
from src.viewer_template import generate_offline_viewer_html
from src.pdf_expiry import (
    MAX_MINUTES,
    MAX_PDF_BYTES,
    PdfExpiryError,
    build_browser_timed_pdf_html,
    build_expiring_pdf,
)

ROOT = Path(__file__).resolve().parent
ASSET_DIR = ROOT / "assets"
FRONTEND_DIST = ROOT / "frontend" / "dist"

MAX_IMAGE_BYTES = 16 * 1024 * 1024
MAX_PIXELS = 24_000_000
MAX_ZIP_UPLOAD_BYTES = 16 * 1024 * 1024
SANDBOX_MAX_ENTRIES = 40
SANDBOX_TTL_SECONDS = 600

# In-memory ephemeral store for isolated iframe previews: token -> (created_monotonic, bytes)
_SANDBOX_STORE: OrderedDict[str, tuple[float, bytes]] = OrderedDict()


def _safe_stem(value: object) -> str:
    text = Path(str(value or "pixlocket-keepsake")).name.strip()
    text = Path(text).stem
    text = re.sub(r"[^A-Za-z0-9._-]+", "_", text).strip("._-")
    return text[:64] or "pixlocket-keepsake"


def _decode_b64(value: str, *, max_bytes: int, label: str) -> bytes:
    if not value:
        raise HTTPException(status_code=400, detail=f"{label} is required.")
    if len(value) > ((max_bytes + 2) // 3) * 4 + 32:
        raise HTTPException(status_code=400, detail=f"{label} exceeds the size limit.")
    try:
        raw = base64.b64decode(value, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise HTTPException(status_code=400, detail=f"{label} is not valid base64.") from exc
    if len(raw) > max_bytes:
        raise HTTPException(
            status_code=400,
            detail=f"{label} exceeds the {max_bytes // (1024 * 1024)} MB limit.",
        )
    return raw


def _decode_png(image_base64: str) -> bytes:
    raw = _decode_b64(image_base64, max_bytes=MAX_IMAGE_BYTES, label="PNG image")
    try:
        info = validate_png(raw)
    except PNGError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    if int(info["width"]) * int(info["height"]) > MAX_PIXELS:
        raise HTTPException(status_code=400, detail="Image dimensions exceed the 24-megapixel limit.")
    return raw


def _audit_payload(html_source: str) -> dict[str, object]:
    """Return informational metrics about the embedded HTML payload."""
    external_urls = len(re.findall(r"""https?://[^\s"'<>]+""", html_source, re.IGNORECASE))
    script_tags = len(re.findall(r"<script\b", html_source, re.IGNORECASE))
    return {
        "bytes": len(html_source.encode("utf-8")),
        "script_tags": script_tags,
        "external_urls": external_urls,
        "offline_ready": external_urls == 0,
    }


class BundleFileItem(BaseModel):
    path: str = Field(..., min_length=1, max_length=512)
    content_base64: str = Field(..., min_length=1)


class InspectRequest(BaseModel):
    image_base64: str = Field(..., min_length=1)


class TemplatePreviewRequest(BaseModel):
    template_id: str = Field(..., min_length=1, max_length=64)
    values: dict[str, Any] = Field(default_factory=dict)


class GenerateRequest(BaseModel):
    image_base64: str = Field(..., min_length=1)
    filename: str = "keepsake"
    payload_mode: Literal["template", "breakout", "html", "bundle"] = "template"
    template_id: str = "love-letter"
    template_values: dict[str, Any] = Field(default_factory=dict)
    title: str = "Starfall Breakout"
    html_source: str | None = None
    bundle_zip_base64: str | None = None
    bundle_files: list[BundleFileItem] | None = None
    entry_path: str | None = None
    polyglot: bool = True
    output_format: Literal["png", "jpeg", "webp"] = "png"


class ExtractRequest(BaseModel):
    image_base64: str = Field(..., min_length=1)


class PackageZipRequest(BaseModel):
    png_base64: str = Field(..., min_length=1)
    filename: str = "keepsake"
    payload_mode: str = "custom"


class SandboxPreviewRequest(BaseModel):
    payload_base64: str = Field(..., min_length=1)


app = FastAPI(title="PixLocket", version="2.1.0", docs_url=None, redoc_url=None)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5173", "http://localhost:5173"],
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


@app.middleware("http")
async def security_headers_middleware(request: Request, call_next) -> Response:
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"

    if request.url.path.startswith("/sandbox/"):
        response.headers["X-Frame-Options"] = "SAMEORIGIN"
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Robots-Tag"] = "noindex, nofollow"
        response.headers["Content-Security-Policy"] = (
            "sandbox allow-scripts allow-modals; "
            "default-src 'none'; "
            "script-src 'unsafe-inline' 'unsafe-eval' data: blob:; "
            "style-src 'unsafe-inline' data: blob:; "
            "img-src data: blob:; "
            "media-src data: blob:; "
            "font-src data:; "
            "connect-src data: blob:; "
            "form-action 'none'; "
            "frame-ancestors 'self'"
        )
    else:
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; "
            "script-src 'self'; "
            "style-src 'self' 'unsafe-inline'; "
            "img-src 'self' blob: data:; "
            "font-src 'self' data:; "
            "connect-src 'self'; "
            "frame-src 'self'; "
            "object-src 'none'; "
            "base-uri 'none'; "
            "frame-ancestors 'none'"
        )
        if request.url.path.startswith("/api/"):
            response.headers["Cache-Control"] = "no-store"
            response.headers["X-Robots-Tag"] = "noindex, nofollow"
    return response


@app.post("/api/pdf-expiry")
async def api_pdf_expiry(
    request: Request,
    minutes: int = Query(4320, ge=1, le=MAX_MINUTES),
    output_format: Literal["pdf", "html"] = Query("pdf"),
) -> Response:
    if request.headers.get("content-type", "").split(";")[0].strip().lower() != "application/pdf":
        raise HTTPException(status_code=415, detail="Send an application/pdf body.")
    data = bytearray()
    async for chunk in request.stream():
        if len(data) + len(chunk) > MAX_PDF_BYTES:
            raise HTTPException(status_code=413, detail="PDF exceeds the 10 MB limit.")
        data.extend(chunk)
    if output_format == "html":
        try:
            html_out, deadline = await run_in_threadpool(build_browser_timed_pdf_html, bytes(data), minutes)
        except PdfExpiryError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
        return Response(html_out, media_type="text/html; charset=utf-8", headers={
            "Content-Disposition": 'attachment; filename="pixlocket-timed.html"',
            "X-PixLocket-Expires-At": deadline.isoformat(),
            "Cache-Control": "no-store",
        })
    try:
        result, deadline = await run_in_threadpool(build_expiring_pdf, bytes(data), minutes)
    except PdfExpiryError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return Response(result, media_type="application/pdf", headers={
        "Content-Disposition": 'attachment; filename="pixlocket-expiring.pdf"',
        "X-PixLocket-Expires-At": deadline.isoformat(),
        "Cache-Control": "no-store",
    })


from src.timed_reader import router as timed_reader_router

app.include_router(timed_reader_router)


@app.get("/api/health")
def health() -> dict[str, object]:
    return {"ok": True, "name": "PixLocket", "version": "2.1.0", "mode": "local-only"}


@app.get("/api/templates")
def get_templates() -> dict[str, object]:
    return {"templates": list_templates()}


@app.post("/api/templates/preview")
def preview_template(req: TemplatePreviewRequest) -> dict[str, object]:
    try:
        html_source = render_template(req.template_id, req.values)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {
        "template_id": req.template_id,
        "html": html_source,
        "audit": _audit_payload(html_source),
    }


@app.get("/assets/sample_cover.png")
def sample_cover() -> Response:
    sample_path = ASSET_DIR / "sample_cover.png"
    if not sample_path.is_file():
        raise HTTPException(status_code=404, detail="Sample cover image not found.")
    return FileResponse(sample_path, media_type="image/png")


@app.post("/api/inspect")
def api_inspect(req: InspectRequest) -> dict[str, object]:
    png = _decode_png(req.image_base64)
    try:
        return inspect_png(png)
    except PNGError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.post("/api/generate")
def api_generate(req: GenerateRequest) -> dict[str, object]:
    if req.output_format == "png":
        cover_bytes = _decode_png(req.image_base64)
    else:
        cover_bytes = _decode_b64(req.image_base64, max_bytes=MAX_IMAGE_BYTES, label="Cover image")
    stem = _safe_stem(req.filename)

    bundle_summary: dict[str, object]
    try:
        if req.payload_mode == "breakout":
            html_source = render_template("breakout", {"title": req.title})
            bundle_summary = {
                "entry_path": "breakout.html",
                "total_files": 1,
                "inlined_files": ["breakout.html"],
                "asset_count": 0,
                "warnings": [],
            }
        elif req.payload_mode == "template":
            html_source = render_template(req.template_id, req.template_values)
            bundle_summary = {
                "entry_path": f"{req.template_id}.html",
                "total_files": 1,
                "inlined_files": [f"{req.template_id}.html"],
                "asset_count": 0,
                "warnings": [],
            }
        elif req.payload_mode == "html":
            if req.html_source is None:
                raise HTTPException(status_code=400, detail="HTML source is required for custom HTML mode.")
            html_source = validate_single_html(req.html_source.encode("utf-8"))
            bundle_summary = {
                "entry_path": "custom.html",
                "total_files": 1,
                "inlined_files": ["custom.html"],
                "asset_count": 0,
                "warnings": [],
            }
        else:
            if req.bundle_zip_base64:
                zip_bytes = _decode_b64(req.bundle_zip_base64, max_bytes=MAX_ZIP_UPLOAD_BYTES, label="Codebase ZIP")
                files = read_zip_to_files(zip_bytes)
            elif req.bundle_files:
                raw_files: dict[str, bytes] = {}
                for item in req.bundle_files:
                    raw_files[item.path] = _decode_b64(
                        item.content_base64,
                        max_bytes=MAX_ZIP_UPLOAD_BYTES,
                        label=f"File {item.path}",
                    )
                files = raw_files
            else:
                raise HTTPException(
                    status_code=400,
                    detail="Upload a codebase ZIP archive or select a project folder.",
                )
            bundled = bundle_codebase(files, entry_path=req.entry_path)
            html_source = bundled.html
            bundle_summary = {
                "entry_path": bundled.entry_path,
                "total_files": bundled.total_files,
                "inlined_files": bundled.inlined_files,
                "asset_count": bundled.asset_count,
                "warnings": bundled.warnings,
            }

        if req.output_format == "jpeg":
            bundled_bytes = embed_html_into_jpeg(cover_bytes, html_source)
            _, info = extract_any_container(bundled_bytes)
            out_ext = "jpg"
        elif req.output_format == "webp":
            bundled_bytes = embed_html_into_webp(cover_bytes, html_source)
            _, info = extract_any_container(bundled_bytes)
            out_ext = "webp"
        else:
            bundled_bytes = embed_html_source(cover_bytes, html_source, polyglot=req.polyglot)
            info = inspect_png(bundled_bytes)
            out_ext = "png"
    except ValueError as exc:
        if isinstance(exc, (BundlerError, PNGError)):
            raise HTTPException(status_code=422, detail=str(exc)) from exc
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return {
        "stem": stem,
        "output_format": req.output_format,
        "png_filename": f"{stem}.{out_ext}",
        "html_filename": f"{stem}.html",
        "png_base64": base64.b64encode(bundled_bytes).decode("ascii"),
        "html": html_source,
        "html_bytes": len(html_source.encode("utf-8")),
        "polyglot": req.polyglot if req.output_format == "png" else False,
        "inspect": info,
        "bundle": bundle_summary,
        "audit": _audit_payload(html_source),
    }


@app.post("/api/package-zip")
def api_package_zip(req: PackageZipRequest) -> Response:
    media_bytes = _decode_b64(req.png_base64, max_bytes=MAX_IMAGE_BYTES, label="Image bundle")
    stem = _safe_stem(req.filename)
    try:
        html_source, info = extract_any_container(media_bytes)
    except PNGError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    fmt = detect_non_png_format(media_bytes)
    img_ext = "jpg" if fmt == "JPEG" else "webp" if fmt == "WebP" else "png"
    img_name = f"{stem}.{img_ext}"

    created = datetime.now(timezone.utc).isoformat(timespec="seconds")
    manifest = {
        "project": "PixLocket",
        "version": "2.1.0",
        "format": "PNG with dual-nature iTXt HTML polyglot chunk",
        "created_utc": created,
        "polyglot_png": f"{stem}.png",
        "standalone_html": f"{stem}_standalone.html",
        "payload_mode": req.payload_mode,
        "image_width": info["width"],
        "image_height": info["height"],
        "html_bytes": len(html_source.encode("utf-8")),
        "is_polyglot_executable": info["is_polyglot_executable"],
    }
    readme = (
        "PIXLOCKET — DUAL-NATURE PNG + HTML BUNDLE\n\n"
        "Files included:\n"
        f"- {stem}.png: Valid PNG image that ALSO launches your interactive page when renamed to {stem}.html.\n"
        f"- {stem}_standalone.html: Direct standalone HTML copy (open directly, no renaming needed).\n"
        "- PixLocket_Viewer.html: Offline drag-and-drop unlocker (drop the .png onto it without renaming).\n"
        "- manifest.json: Bundle metadata.\n\n"
        "OPTION A — ZERO-RENAME UNLOCK:\n"
        f"Double-click PixLocket_Viewer.html and drop '{stem}.png' (works even if saved as '{stem}.html.png').\n\n"
        "OPTION B — TERMINAL RENAME (MOST RELIABLE FOR .PNG -> .HTML):\n"
        "GUI renaming in Windows File Explorer often fails or keeps '.png' at the end.\n"
        "Instead, open the folder in Explorer, click the address bar (Alt+D), type 'cmd', press Enter, and run:\n"
        f"- Windows CMD / PowerShell:   ren {stem}.png {stem}.html\n"
        f"- Fix accidental .html.png:   ren {stem}.html.png {stem}.html\n"
        f"- macOS / Linux Terminal:     mv {stem}.png {stem}.html\n"
        f"Then double-click '{stem}.html' to open it directly in your browser.\n\n"
        "SENDING TO SOMEONE SPECIAL:\n"
        "Always send the .png as a File / Document (Google Drive, Email, AirDrop, Discord/Telegram File).\n"
        "Standard photo-compression modes on WhatsApp or Instagram strip PNG metadata chunks.\n"
    )
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=8) as archive:
        archive.writestr(img_name, media_bytes)
        archive.writestr(f"{stem}_standalone.html", html_source.encode("utf-8"))
        archive.writestr("PixLocket_Viewer.html", generate_offline_viewer_html().encode("utf-8"))
        archive.writestr("manifest.json", json.dumps(manifest, indent=2))
        archive.writestr("README.txt", readme)

    return Response(
        content=output.getvalue(),
        media_type="application/zip",
        headers={
            "Content-Disposition": f'attachment; filename="{stem}_pixlocket_bundle.zip"',
            "Cache-Control": "no-store",
        },
    )


@app.get("/api/offline-viewer")
def download_offline_viewer() -> Response:
    html = generate_offline_viewer_html().encode("utf-8")
    return Response(
        content=html,
        media_type="text/html; charset=utf-8",
        headers={
            "Content-Disposition": 'attachment; filename="PixLocket_Viewer.html"',
            "Cache-Control": "no-store",
        },
    )


@app.post("/api/extract")
def api_extract(req: ExtractRequest) -> dict[str, object]:
    raw = _decode_b64(req.image_base64, max_bytes=MAX_IMAGE_BYTES, label="Uploaded file")
    try:
        source, info = extract_any_container(raw)
    except PNGError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {
        "html": source,
        "bytes": len(source.encode("utf-8")),
        "inspect": info,
        "audit": _audit_payload(source),
    }


@app.post("/api/sandbox")
def create_sandbox_preview(req: SandboxPreviewRequest) -> dict[str, str]:
    raw = _decode_b64(req.payload_base64, max_bytes=MAX_IMAGE_BYTES, label="Sandbox payload")
    # Prefer stateless zlib-compressed URL path when compact so Vercel serverless workers stay 100% consistent
    compressed = zlib.compress(raw, level=9)
    z_token = base64.urlsafe_b64encode(compressed).decode("ascii").rstrip("=")
    if len(z_token) <= 10_000 and (os.environ.get("VERCEL") or len(raw) <= 64 * 1024):
        return {"url": f"/sandbox/z/{z_token}"}

    now = time.monotonic()
    expired = [k for k, (ts, _) in _SANDBOX_STORE.items() if now - ts > SANDBOX_TTL_SECONDS]
    for k in expired:
        _SANDBOX_STORE.pop(k, None)
    while len(_SANDBOX_STORE) >= SANDBOX_MAX_ENTRIES:
        _SANDBOX_STORE.popitem(last=False)
    token = secrets.token_urlsafe(24)
    _SANDBOX_STORE[token] = (now, raw)
    return {"url": f"/sandbox/{token}"}


@app.get("/sandbox/z/{z_token}")
def serve_stateless_sandbox_preview(z_token: str) -> Response:
    if not z_token or len(z_token) > 12_000 or not re.fullmatch(r"[A-Za-z0-9_-]+", z_token):
        raise HTTPException(status_code=404, detail="Sandbox preview not found.")
    padded = z_token + ("=" * ((-len(z_token)) % 4))
    try:
        compressed = base64.urlsafe_b64decode(padded)
        decompressor = zlib.decompressobj()
        raw = decompressor.decompress(compressed, MAX_IMAGE_BYTES + 1)
        if decompressor.unconsumed_tail or len(raw) > MAX_IMAGE_BYTES:
            raise HTTPException(status_code=413, detail="Sandbox payload exceeds limit.")
    except (binascii.Error, zlib.error) as exc:
        raise HTTPException(status_code=400, detail="Malformed sandbox payload.") from exc
    return Response(content=raw, media_type="text/html; charset=utf-8")


@app.get("/sandbox/{token}")
def serve_sandbox_preview(token: str) -> Response:
    if not re.fullmatch(r"[A-Za-z0-9_-]{16,64}", token):
        raise HTTPException(status_code=404, detail="Sandbox preview not found.")
    entry = _SANDBOX_STORE.get(token)
    if not entry:
        raise HTTPException(status_code=404, detail="Sandbox preview expired.")
    ts, raw = entry
    if time.monotonic() - ts > SANDBOX_TTL_SECONDS:
        _SANDBOX_STORE.pop(token, None)
        raise HTTPException(status_code=404, detail="Sandbox preview expired.")
    return Response(content=raw, media_type="text/html; charset=utf-8")


@app.get("/docs/{filename}")
def serve_public_doc(filename: str) -> Response:
    allowed_docs = {"ARCHITECTURE.md", "FORMAT.md", "SECURITY.md"}
    if filename not in allowed_docs:
        raise HTTPException(status_code=404, detail="Document not found.")
    doc_path = ROOT / "docs" / filename
    if not doc_path.is_file():
        raise HTTPException(status_code=404, detail="Document not found.")
    return Response(content=doc_path.read_text(encoding="utf-8"), media_type="text/markdown; charset=utf-8")


if FRONTEND_DIST.is_dir():
    assets_dir = FRONTEND_DIST / "assets"
    if assets_dir.is_dir():
        app.mount("/assets", StaticFiles(directory=assets_dir), name="frontend-assets")

    @app.get("/{full_path:path}")
    def serve_spa(full_path: str) -> Response:
        if full_path.startswith(("api/", "sandbox/")):
            return JSONResponse({"detail": "Not found"}, status_code=404)
        candidate = (FRONTEND_DIST / full_path).resolve()
        if full_path and candidate.is_file() and FRONTEND_DIST.resolve() in candidate.parents:
            return FileResponse(candidate)
        index_file = FRONTEND_DIST / "index.html"
        if index_file.is_file():
            return FileResponse(index_file)
        return JSONResponse({"detail": "Frontend build not found."}, status_code=404)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the PixLocket local studio server.")
    parser.add_argument("--host", default="127.0.0.1", help="Bind address (default: 127.0.0.1).")
    parser.add_argument("--port", type=int, default=8765, help="Port (default: 8765).")
    args = parser.parse_args()
    print(f"PixLocket is running at http://{args.host}:{args.port}")
    print("Local-only by default. Press Ctrl+C to stop.")
    uvicorn.run(app, host=args.host, port=args.port, log_level="info")


if __name__ == "__main__":
    main()
