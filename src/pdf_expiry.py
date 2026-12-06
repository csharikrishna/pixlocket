"""Experimental, document-only expiry for static PDFs and browser timed wrappers (not DRM)."""
import base64
from datetime import datetime, timedelta, timezone
import html as html_lib
from io import BytesIO
import json

from pypdf import PdfReader, PdfWriter
from pypdf.actions import JavaScript
from pypdf.generic import (
    ArrayObject, DecodedStreamObject, DictionaryObject, NameObject, TextStringObject,
)

MAX_PDF_BYTES = 10 * 1024 * 1024
MAX_OUTPUT_BYTES = 14 * 1024 * 1024
MAX_PAGES = 500
MAX_MINUTES = 30 * 24 * 60
LAYER = "PixLocket time-limited pages"


class PdfExpiryError(ValueError):
    pass


def _dict(**items):
    return DictionaryObject({NameObject('/' + key): value for key, value in items.items()})


def _name(value):
    return NameObject('/' + value)


def _stream(writer, data):
    stream = DecodedStreamObject()
    stream.set_data(data)
    return writer._add_object(stream)


def _cover(writer, deadline):
    page = writer.add_blank_page(width=612, height=792)
    page[_name('Resources')] = _dict(Font=_dict(F1=_dict(
        Type=_name('Font'), Subtype=_name('Type1'), BaseFont=_name('Helvetica'))))
    lines = [
        (26, 'PixLocket | Time-limited PDF'),
        (15, 'Expires: ' + deadline.strftime('%Y-%m-%d %H:%M:%S UTC')),
        (12, 'Open in Adobe Acrobat Reader desktop with JavaScript enabled.'),
        (12, 'The original pages are intended to appear only before expiry.'),
        (12, 'After expiry, compatible viewers keep those pages hidden.'),
        (12, 'This is experimental: not encryption or reliable access control.'),
        (12, 'Other readers may ignore the expiry. Do not use for secrets.'),
        (12, 'No files are deleted. No network or background task is used.'),
    ]
    commands = ['0.97 0.94 0.90 rg 0 0 612 792 re f', '0.15 0.10 0.10 rg']
    for i, (size, line) in enumerate(lines):
        commands.append(f'BT /F1 {size} Tf 54 {685 - i * 39} Td ({line}) Tj ET')
    page[_name('Contents')] = _stream(writer, '\n'.join(commands).encode('ascii'))


def build_expiring_pdf(raw: bytes, minutes: int, *, now: datetime | None = None):
    """Return (PDF bytes, UTC deadline); original content is still extractable."""
    if not isinstance(minutes, int) or isinstance(minutes, bool) or not 1 <= minutes <= MAX_MINUTES:
        raise PdfExpiryError('Choose a duration between 1 minute and 30 days.')
    if not raw.startswith(b'%PDF-') or len(raw) > MAX_PDF_BYTES:
        raise PdfExpiryError('Upload a PDF no larger than 10 MB.')
    now = now or datetime.now(timezone.utc)
    if now.tzinfo is None:
        raise PdfExpiryError('Creation time must include a timezone.')
    deadline = (now.astimezone(timezone.utc) + timedelta(minutes=minutes)).replace(microsecond=0)
    try:
        reader = PdfReader(BytesIO(raw), strict=False)
        if reader.is_encrypted:
            raise PdfExpiryError('Password-protected PDFs are not supported.')
        root = reader.root_object
        if any(key in root for key in ('/AcroForm', '/OCProperties', '/Perms', '/Collection', '/AA')):
            raise PdfExpiryError('Forms, signatures, portfolios and existing layers are not supported.')
        names = root.get('/Names')
        names_obj = names.get_object() if names is not None else None
        if isinstance(names_obj, DictionaryObject) and any(key in names_obj for key in ('/JavaScript', '/EmbeddedFiles')):
            raise PdfExpiryError('PDFs containing embedded scripts or attachments are not supported.')
        if not 1 <= len(reader.pages) <= MAX_PAGES:
            raise PdfExpiryError(f'Use a PDF with 1–{MAX_PAGES} pages.')
        writer = PdfWriter()
        writer.pdf_header = '%PDF-1.7'
        _cover(writer, deadline)
        layer = writer._add_object(_dict(Type=_name('OCG'), Name=TextStringObject(LAYER)))
        writer.root_object[_name('OCProperties')] = _dict(
            OCGs=ArrayObject([layer]), D=_dict(BaseState=_name('OFF'),
            OFF=ArrayObject([layer]), Order=ArrayObject([layer])))
        for original in reader.pages:
            raw_annots = original.get('/Annots')
            annots = raw_annots.get_object() if raw_annots is not None else []
            if isinstance(annots, (ArrayObject, list, tuple)) and any(
                a is not None and a.get_object().get('/Subtype') != '/Link' for a in annots
            ):
                raise PdfExpiryError('PDFs with comments, widgets or other annotations are not supported.')
            page = writer.add_page(original, excluded_keys=('/Annots', '/AA', '/B', '/Metadata', '/PieceInfo'))
            resources = DictionaryObject(page['/Resources']) if '/Resources' in page else DictionaryObject()
            properties = DictionaryObject(resources['/Properties']) if '/Properties' in resources else DictionaryObject()
            if '/PixLocketExpiry' in properties:
                raise PdfExpiryError('The PDF already uses a reserved layer name.')
            properties[_name('PixLocketExpiry')] = layer
            resources[_name('Properties')] = properties
            page[_name('Resources')] = resources
            # Keep the existing streams compressed; wrap the page in marked content.
            contents = page.get('/Contents')
            parts = [] if contents is None else (list(contents.get_object()) if isinstance(contents.get_object(), ArrayObject) else [contents])
            page[_name('Contents')] = ArrayObject([
                _stream(writer, b'/OC /PixLocketExpiry BDC\n'), *parts,
                _stream(writer, b'\nEMC\n')])
        stamp = int(deadline.timestamp() * 1000)
        writer.add_open_action(
            JavaScript(
                '(function(doc){\n'
                f'  var valid = new Date().getTime() < {stamp};\n'
                '  try {\n'
                '    var layers = doc.getOCGs() || [];\n'
                f'    for (var i=0; i<layers.length; i++) if (layers[i].name === "{LAYER}") layers[i].state = valid;\n'
                '    if (typeof doc.dirty === "boolean") doc.dirty = false;\n'
                '  } catch (e) {}\n'
                '  if (!valid) app.alert("Document expired. Contact the sender for a new copy.");\n'
                '})(this);'
            )
        )
        writer.add_metadata({'/Title': 'PixLocket time-limited PDF', '/Subject': 'Experimental expiry; not DRM',
                             '/PixLocketExpiryUTC': deadline.isoformat()})
        out = BytesIO()
        writer.write(out)
        if out.tell() > MAX_OUTPUT_BYTES:
            raise PdfExpiryError('The resulting PDF exceeds 14 MB. Use a smaller source.')
        return out.getvalue(), deadline
    except PdfExpiryError:
        raise
    except Exception as exc:
        raise PdfExpiryError('The PDF could not be processed. Use a valid, static PDF.') from exc


def _safe_json_for_script(value: object) -> str:
    return (
        json.dumps(value)
        .replace('<', '\\u003c')
        .replace('>', '\\u003e')
        .replace('&', '\\u0026')
        .replace('\u2028', '\\u2028')
        .replace('\u2029', '\\u2029')
    )


def build_browser_timed_pdf_html(
    raw: bytes,
    minutes: int,
    *,
    filename: str = 'document.pdf',
    now: datetime | None = None,
) -> tuple[str, datetime]:
    """Wrap any PDF up to 10 MB inside a self-contained browser timed HTML reader."""
    if not isinstance(minutes, int) or isinstance(minutes, bool) or not 1 <= minutes <= MAX_MINUTES:
        raise PdfExpiryError('Choose a duration between 1 minute and 30 days.')
    if not raw.startswith(b'%PDF-') or len(raw) > MAX_PDF_BYTES:
        raise PdfExpiryError('Upload a PDF no larger than 10 MB.')
    now = now or datetime.now(timezone.utc)
    if now.tzinfo is None:
        raise PdfExpiryError('Creation time must include a timezone.')
    deadline = (now.astimezone(timezone.utc) + timedelta(minutes=minutes)).replace(microsecond=0)
    safe_title = html_lib.escape(filename or 'document.pdf', quote=True)
    meta_json = _safe_json_for_script({
        'filename': filename or 'document.pdf',
        'expiresAtMs': int(deadline.timestamp() * 1000),
        'expiresIso': deadline.isoformat(),
    })
    b64 = base64.b64encode(raw).decode('ascii')
    doc = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>{safe_title} — PixLocket Timed PDF</title>
<style>
  * {{ box-sizing: border-box; }}
  html, body {{ margin: 0; height: 100%; background: #0d0a0c; color: #fff6ea; font-family: system-ui, -apple-system, sans-serif; }}
  .bar {{ height: 50px; padding: 0 18px; display: flex; align-items: center; justify-content: space-between; gap: 12px; background: #161116; border-bottom: 1px solid rgba(255, 178, 77, 0.25); }}
  .brand {{ font-size: 13px; font-weight: 700; letter-spacing: 0.04em; color: #ffb24d; white-space: nowrap; }}
  .meta {{ font-size: 13px; color: #d8c4b4; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }}
  .timer {{ font-family: ui-monospace, monospace; font-size: 13px; font-weight: 600; padding: 5px 10px; border: 1px solid rgba(255, 178, 77, 0.4); background: rgba(234, 88, 12, 0.14); color: #ffb24d; white-space: nowrap; }}
  #stage {{ height: calc(100vh - 50px); width: 100%; display: flex; align-items: center; justify-content: center; }}
  iframe {{ width: 100%; height: 100%; border: 0; background: #1d1a1d; }}
  .expired-card {{ max-width: 480px; margin: 24px; padding: 28px; border-radius: 16px; border: 1px solid rgba(234, 88, 12, 0.45); background: #161116; text-align: center; }}
  .expired-card h1 {{ margin: 0 0 10px; font-size: 24px; color: #ffb24d; }}
  .expired-card p {{ margin: 8px 0; font-size: 14px; line-height: 1.55; color: #d8c4b4; }}
</style>
</head>
<body>
<header class="bar">
  <span class="brand">PIXLOCKET · TIMED READER</span>
  <span id="doc-name" class="meta"></span>
  <span id="countdown" class="timer">Checking deadline…</span>
</header>
<main id="stage"></main>
<script id="pdf-meta" type="application/json">{meta_json}</script>
<script id="pdf-payload" type="text/plain">{b64}</script>
<script>
(function () {{
  var meta = JSON.parse(document.getElementById('pdf-meta').textContent);
  var payloadEl = document.getElementById('pdf-payload');
  var stage = document.getElementById('stage');
  var timerEl = document.getElementById('countdown');
  document.getElementById('doc-name').textContent = meta.filename;
  var blobUrl = null;
  var tickId = null;

  function showExpired() {{
    if (tickId !== null) {{
      clearInterval(tickId);
      tickId = null;
    }}
    if (blobUrl) {{
      try {{ URL.revokeObjectURL(blobUrl); }} catch (e) {{}}
      blobUrl = null;
    }}
    if (payloadEl) payloadEl.textContent = '';
    timerEl.textContent = 'EXPIRED';
    stage.innerHTML = '';
    var card = document.createElement('div');
    card.className = 'expired-card';
    var h = document.createElement('h1');
    h.textContent = 'Document expired';
    var p1 = document.createElement('p');
    p1.textContent = 'The viewing window ended on ' + new Date(meta.expiresAtMs).toLocaleString() + '.';
    var p2 = document.createElement('p');
    p2.textContent = 'Contact the sender for a fresh copy. (Experimental browser visibility lock; not DRM.)';
    card.appendChild(h);
    card.appendChild(p1);
    card.appendChild(p2);
    stage.appendChild(card);
  }}

  function fmtLeft(ms) {{
    var s = Math.max(0, Math.ceil(ms / 1000));
    var h = Math.floor(s / 3600);
    var m = Math.floor((s % 3600) / 60);
    var sec = s % 60;
    return (h > 0 ? String(h).padStart(2, '0') + ':' : '') + String(m).padStart(2, '0') + ':' + String(sec).padStart(2, '0');
  }}

  if (Date.now() >= meta.expiresAtMs) {{
    showExpired();
    return;
  }}

  var bin = atob(payloadEl.textContent.trim());
  var bytes = new Uint8Array(bin.length);
  for (var i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
  blobUrl = URL.createObjectURL(new Blob([bytes], {{ type: 'application/pdf' }}));
  var frame = document.createElement('iframe');
  frame.title = meta.filename;
  frame.src = blobUrl;
  stage.appendChild(frame);

  function updateClock() {{
    var rem = meta.expiresAtMs - Date.now();
    if (rem <= 0) {{
      showExpired();
      return;
    }}
    timerEl.textContent = 'EXPIRES IN ' + fmtLeft(rem);
  }}
  updateClock();
  tickId = setInterval(updateClock, 500);
}})();
</script>
</body>
</html>"""
    return doc, deadline
