"""Opt-in hosted timed viewer; original PDF bytes never reach recipients."""
from __future__ import annotations

import base64
from contextlib import closing
import hashlib
from io import BytesIO
import os
from pathlib import Path
import re
import secrets
import sqlite3
import threading
import time
from urllib.parse import urlsplit

from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.responses import HTMLResponse, Response
from pydantic import BaseModel, Field
from pypdf import PdfWriter
from pypdf.annotations import Link
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject
from starlette.concurrency import run_in_threadpool
from src.timed_reader_web import HTML, JS

router = APIRouter(prefix="/api/timed-reader")
MAX_INPUT = 10 * 1024 * 1024
MAX_PAGES = 200
MAX_RENDERED = 40 * 1024 * 1024
MAX_STORAGE = 150 * 1024 * 1024
UNOPENED_MS = 30 * 86400 * 1000
RENDER_LOCK = threading.Lock()
HEADERS = {"Cache-Control": "private, no-store, max-age=0", "Pragma": "no-cache",
           "X-Robots-Tag": "noindex, nofollow", "Referrer-Policy": "no-referrer"}


def now_ms():
    return int(time.time() * 1000)


def config():
    path = os.environ.get("PIXLOCKET_TIMED_DB", "")
    key = os.environ.get("PIXLOCKET_TIMED_ADMIN_KEY", "")
    origin = (os.environ.get("PIXLOCKET_PUBLIC_ORIGIN") or os.environ.get("RENDER_EXTERNAL_URL") or "").rstrip("/")
    u = urlsplit(origin)
    if (os.environ.get("VERCEL") or not path or not Path(path).is_absolute()
            or len(key) < 32 or not u.hostname or u.username or u.password
            or u.path or u.query or u.fragment or not (
                u.scheme == "https" or (u.scheme == "http" and u.hostname in
                                         ("localhost", "127.0.0.1", "::1")))):
        raise HTTPException(503, "Configure a persistent server, database path, creator key and public origin.")
    return path, key, origin


def connect(path):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS timed_docs (
      id TEXT PRIMARY KEY, created INTEGER NOT NULL, duration INTEGER NOT NULL,
      started INTEGER, page_count INTEGER NOT NULL, total_bytes INTEGER NOT NULL
    );
    CREATE TABLE IF NOT EXISTS timed_pages (
      id TEXT NOT NULL REFERENCES timed_docs(id) ON DELETE CASCADE,
      idx INTEGER NOT NULL, jpeg BLOB NOT NULL, PRIMARY KEY(id, idx)
    );
    """)
    return conn


def digest(token):
    if not re.fullmatch(r"[A-Za-z0-9_-]{43}", token):
        raise HTTPException(404, "Invalid access ticket.")
    return hashlib.sha256(token.encode("ascii")).hexdigest()


def render(raw):
    if not raw.startswith(b"%PDF-"):
        raise HTTPException(422, "Choose a valid PDF.")
    try:
        import pypdfium2 as pdfium
        import PIL
    except ImportError as exc:
        raise HTTPException(503, "Install requirements-timed-reader.txt.") from exc
    result, total = [], 0
    with RENDER_LOCK:
        try:
            with closing(pdfium.PdfDocument(raw)) as pdf:
                page_total = len(pdf)
                if not 1 <= page_total <= MAX_PAGES:
                    raise HTTPException(422, f"Use 1–{MAX_PAGES} pages.")
                max_dim = 1400 if page_total > 60 else 1800
                max_scale = 2.0 if page_total > 60 else 2.5
                jpeg_quality = 80 if page_total > 60 else 88
                for i in range(page_total):
                    with closing(pdf[i]) as page:
                        w, h = page.get_size()
                        if not (1 <= w <= 20000 and 1 <= h <= 20000):
                            raise HTTPException(422, "Unsupported page dimensions.")
                        scale = min(max_scale, max_dim / max(w, h))
                        with closing(page.render(scale=scale)) as bitmap:
                            with bitmap.to_pil().convert("RGB") as img:
                                out = BytesIO()
                                img.save(out, format="JPEG", quality=jpeg_quality)
                                data = out.getvalue()
                        total += len(data)
                        if total > MAX_RENDERED:
                            raise HTTPException(422, "Rendered pages exceed 40 MB.")
                        result.append(data)
        except HTTPException:
            raise
        except Exception as exc:
            raise HTTPException(422, "Invalid, encrypted or unsupported PDF.") from exc
    return result


def ticket(url, minutes):
    writer = PdfWriter()
    page = writer.add_blank_page(612, 792)
    N = NameObject

    def d(**items):
        return DictionaryObject({N("/" + k): v for k, v in items.items()})

    page[N("/Resources")] = d(Font=d(F1=d(Type=N("/Font"), Subtype=N("/Type1"), BaseFont=N("/Helvetica"))))
    content = DecodedStreamObject()
    content.set_data((
        "0.97 0.94 0.90 rg 0 0 612 792 re f\n"
        "0.12 0.09 0.08 rg BT /F1 28 Tf 48 690 Td (PixLocket) Tj ET\n"
        "BT /F1 17 Tf 48 650 Td (Time-limited document access) Tj ET\n"
        f"BT /F1 12 Tf 48 610 Td (Viewing window: {minutes} minutes from first reading.) Tj ET\n"
        "BT /F1 12 Tf 48 585 Td (Opening the link starts the timer. No Acrobat needed.) Tj ET\n"
        "0.72 0.28 0.05 rg 48 480 290 60 re f\n"
        "1 1 1 rg BT /F1 17 Tf 70 504 Td (OPEN DOCUMENT ONLINE) Tj ET\n"
        "0.12 0.09 0.08 rg BT /F1 11 Tf 48 445 Td (This ticket contains a link, not the original PDF.) Tj ET\n"
        "BT /F1 11 Tf 48 426 Td (Anyone with this ticket shares the same timer.) Tj ET\n"
        "BT /F1 11 Tf 48 407 Td (Internet required. Do not forward unless authorized.) Tj ET\n"
    ).encode("ascii"))
    page[N("/Contents")] = writer._add_object(content)
    writer.add_annotation(page_number=0, annotation=Link(rect=(48, 480, 338, 540), url=url))
    out = BytesIO()
    writer.write(out)
    return out.getvalue()


class Access(BaseModel):
    token: str = Field(min_length=43, max_length=43)


class PageAccess(Access):
    index: int = Field(ge=0, le=MAX_PAGES - 1)


def store(path, pages, minutes, origin):
    token = secrets.token_urlsafe(32)
    doc_id = digest(token)
    url = origin + "/api/timed-reader#" + token
    pdf_ticket = ticket(url, minutes)
    total = sum(map(len, pages))
    with closing(connect(path)) as conn, conn:
        conn.execute("BEGIN IMMEDIATE")
        now = now_ms()
        conn.execute("""DELETE FROM timed_docs WHERE
            (started IS NULL AND created + ? <= ?) OR
            (started IS NOT NULL AND started + duration <= ?)""", (UNOPENED_MS, now, now))
        count, used = conn.execute("SELECT COUNT(*), COALESCE(SUM(total_bytes),0) FROM timed_docs").fetchone()
        if count >= 25 or used + total > MAX_STORAGE:
            raise HTTPException(507, "Timed reader storage is full.")
        conn.execute("INSERT INTO timed_docs VALUES (?,?,?,NULL,?,?)",
                     (doc_id, now, minutes * 60000, len(pages), total))
        conn.executemany("INSERT INTO timed_pages VALUES (?,?,?)",
                         [(doc_id, i, page) for i, page in enumerate(pages)])
    return {"url": url, "ticket_base64": base64.b64encode(pdf_ticket).decode("ascii"), "pages": len(pages)}


def access(path, token, *, start=False, index=None):
    doc_id = digest(token)
    unavailable, result = False, None
    with closing(connect(path)) as conn, conn:
        conn.execute("BEGIN IMMEDIATE")
        now = now_ms()
        row = conn.execute("SELECT * FROM timed_docs WHERE id=?", (doc_id,)).fetchone()
        if row is None:
            unavailable = True
        elif ((row["started"] is None and row["created"] + UNOPENED_MS <= now)
              or (row["started"] is not None and row["started"] + row["duration"] <= now)):
            conn.execute("DELETE FROM timed_docs WHERE id=?", (doc_id,))
            unavailable = True
        elif index is not None:
            if row["started"] is None:
                raise HTTPException(409, "Start the viewing window first.")
            page = conn.execute("SELECT jpeg FROM timed_pages WHERE id=? AND idx=?", (doc_id, index)).fetchone()
            if page is None:
                raise HTTPException(404, "Page not found.")
            result = page["jpeg"]
        else:
            started = row["started"]
            if start and started is None:
                started = now
                conn.execute("UPDATE timed_docs SET started=? WHERE id=?", (started, doc_id))
            result = {"started": started, "expires_at": None if started is None else started + row["duration"],
                      "server_now": now, "duration_ms": row["duration"], "pages": row["page_count"]}
    if unavailable:
        raise HTTPException(410, "Document expired or unavailable.")
    return result


@router.get("", response_class=HTMLResponse)
def reader():
    return HTMLResponse(HTML, headers=HEADERS)


@router.get("/script.js")
def script():
    return Response(JS, media_type="text/javascript", headers=HEADERS)


@router.post("/create")
async def create(request: Request, minutes: int = Query(2, ge=1, le=43200)):
    path, key, origin = config()
    if not secrets.compare_digest(request.headers.get("authorization", "").encode(), ("Bearer " + key).encode()):
        raise HTTPException(401, "Invalid creator key.")
    if request.headers.get("content-type", "").split(";")[0].strip().lower() != "application/pdf":
        raise HTTPException(415, "Send application/pdf.")
    raw = bytearray()
    async for chunk in request.stream():
        if len(raw) + len(chunk) > MAX_INPUT:
            raise HTTPException(413, "PDF exceeds 10 MB.")
        raw.extend(chunk)
    pages = await run_in_threadpool(render, bytes(raw))
    return await run_in_threadpool(store, path, pages, minutes, origin)


@router.post("/status")
def status(req: Access):
    path, _, _ = config()
    return access(path, req.token)


@router.post("/start")
def start(req: Access):
    path, _, _ = config()
    return access(path, req.token, start=True)


@router.post("/page")
def get_page(req: PageAccess):
    path, _, _ = config()
    return Response(access(path, req.token, index=req.index), media_type="image/jpeg", headers=HEADERS)
