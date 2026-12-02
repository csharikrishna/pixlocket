"""In-memory static HTML & multi-file web codebase bundler.

Turns a single HTML file, a ZIP archive, or a dictionary of relative project
files (HTML, CSS, JS, JSON, images, fonts, SVGs) into one self-contained HTML
document suitable for embedding inside a Polyglot Lab PNG.
"""

from __future__ import annotations

import base64
from dataclasses import dataclass
import io
import json
import mimetypes
import posixpath
import re
from urllib.parse import unquote, urlsplit
import zipfile

MAX_BUNDLE_FILES = 250
MAX_UNPACKED_BYTES = 12 * 1024 * 1024  # 12 MB
MAX_BUNDLED_HTML_BYTES = 8 * 1024 * 1024  # 8 MB

_IGNORED_NAMES = {".ds_store", "thumbs.db", "desktop.ini"}
_EXTRA_MIMES = {
    ".js": "text/javascript",
    ".mjs": "text/javascript",
    ".css": "text/css",
    ".html": "text/html",
    ".htm": "text/html",
    ".svg": "image/svg+xml",
    ".json": "application/json",
    ".woff": "font/woff",
    ".woff2": "font/woff2",
    ".ttf": "font/ttf",
    ".otf": "font/otf",
    ".webp": "image/webp",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".gif": "image/gif",
    ".ico": "image/x-icon",
    ".mp3": "audio/mpeg",
    ".wav": "audio/wav",
    ".ogg": "audio/ogg",
    ".mp4": "video/mp4",
    ".webm": "video/webm",
    ".wasm": "application/wasm",
    ".txt": "text/plain",
}


class BundlerError(ValueError):
    """Raised when an uploaded HTML file or codebase bundle cannot be packaged."""


@dataclass(frozen=True)
class BundleResult:
    html: str
    entry_path: str
    inlined_files: list[str]
    asset_count: int
    total_files: int
    warnings: list[str]


def _guess_mime(path: str) -> str:
    ext = posixpath.splitext(path.lower())[1]
    if ext in _EXTRA_MIMES:
        return _EXTRA_MIMES[ext]
    guessed, _ = mimetypes.guess_type(path)
    return guessed or "application/octet-stream"


def _to_data_uri(path: str, data: bytes) -> str:
    mime = _guess_mime(path)
    encoded = base64.b64encode(data).decode("ascii")
    return f"data:{mime};base64,{encoded}"


def _sanitize_rel_path(raw_path: str) -> str | None:
    cleaned = raw_path.replace("\\", "/").strip()
    if not cleaned or cleaned.endswith("/"):
        return None
    if cleaned.startswith("/") or re.match(r"^[A-Za-z]:", cleaned):
        raise BundlerError(f"Unsafe absolute path in codebase: {raw_path}")
    parts = [p for p in cleaned.split("/") if p not in ("", ".")]
    if not parts:
        return None
    if any(p == ".." for p in parts):
        raise BundlerError(f"Unsafe parent path traversal in codebase: {raw_path}")
    if parts[0] == "__MACOSX" or parts[-1].lower() in _IGNORED_NAMES:
        return None
    return "/".join(parts)


def _strip_common_root(files: dict[str, bytes]) -> dict[str, bytes]:
    if not files:
        return files
    top_dirs = {path.split("/", 1)[0] for path in files if "/" in path}
    has_root_files = any("/" not in path for path in files)
    if not has_root_files and len(top_dirs) == 1:
        prefix = next(iter(top_dirs)) + "/"
        return {path[len(prefix) :]: data for path, data in files.items()}
    return files


def read_zip_to_files(zip_bytes: bytes) -> dict[str, bytes]:
    """Safely read a ZIP archive completely in memory without writing to disk."""
    if not zip_bytes:
        raise BundlerError("The uploaded ZIP archive is empty.")
    try:
        archive = zipfile.ZipFile(io.BytesIO(zip_bytes), "r")
    except zipfile.BadZipFile as exc:
        raise BundlerError("The uploaded file is not a valid ZIP archive.") from exc

    files: dict[str, bytes] = {}
    total_size = 0
    with archive:
        for info in archive.infolist():
            if info.is_dir():
                continue
            # Reject Unix symlinks (external_attr high nibble 0xA).
            if (info.external_attr >> 16) & 0o170000 == 0o120000:
                raise BundlerError(f"Symlinks are not permitted in uploaded codebases: {info.filename}")
            rel = _sanitize_rel_path(info.filename)
            if rel is None:
                continue
            if len(files) >= MAX_BUNDLE_FILES:
                raise BundlerError(f"Codebase exceeds the {MAX_BUNDLE_FILES}-file limit.")
            if info.file_size > MAX_UNPACKED_BYTES:
                raise BundlerError(f"File '{rel}' exceeds the 12 MB unpacked limit.")
            with archive.open(info, "r") as member:
                data = member.read(MAX_UNPACKED_BYTES + 1)
            if len(data) > MAX_UNPACKED_BYTES:
                raise BundlerError(f"File '{rel}' exceeds the 12 MB unpacked limit.")
            total_size += len(data)
            if total_size > MAX_UNPACKED_BYTES:
                raise BundlerError("Unpacked codebase exceeds the 12 MB total limit.")
            files[rel] = data

    files = _strip_common_root(files)
    if not files:
        raise BundlerError("No usable files were found inside the ZIP archive.")
    return files


def normalize_uploaded_files(raw_files: dict[str, bytes]) -> dict[str, bytes]:
    """Validate and normalize a map of relative path -> bytes."""
    files: dict[str, bytes] = {}
    total_size = 0
    for raw_path, data in raw_files.items():
        rel = _sanitize_rel_path(raw_path)
        if rel is None:
            continue
        if len(files) >= MAX_BUNDLE_FILES:
            raise BundlerError(f"Codebase exceeds the {MAX_BUNDLE_FILES}-file limit.")
        total_size += len(data)
        if total_size > MAX_UNPACKED_BYTES:
            raise BundlerError("Uploaded codebase exceeds the 12 MB total limit.")
        files[rel] = data
    files = _strip_common_root(files)
    if not files:
        raise BundlerError("No usable files were provided.")
    return files


def find_entry_html(files: dict[str, bytes], preferred: str | None = None) -> str:
    """Pick the entry HTML file from a codebase file map."""
    if preferred:
        norm = _sanitize_rel_path(preferred)
        if norm and norm in files:
            return norm
        raise BundlerError(f"Requested entry file '{preferred}' was not found in the codebase.")

    lower_map = {path.lower(): path for path in files}
    for candidate in ("index.html", "index.htm"):
        if candidate in lower_map:
            return lower_map[candidate]

    html_files = sorted(
        (path for path in files if path.lower().endswith((".html", ".htm"))),
        key=lambda p: (p.count("/"), len(p), p.lower()),
    )
    if not html_files:
        raise BundlerError("Codebase must include an HTML entry file (e.g. index.html).")
    return html_files[0]


def _resolve_asset(files: dict[str, bytes], base_dir: str, ref: str) -> str | None:
    raw = ref.strip()
    if not raw or raw.startswith(("#", "data:", "blob:", "mailto:", "tel:", "javascript:")):
        return None
    parsed = urlsplit(raw)
    if parsed.scheme or parsed.netloc:
        return None
    clean_path = unquote(parsed.path).lstrip("/")
    if not clean_path:
        return None
    # Try relative to base_dir first, then root-relative.
    candidates = []
    if not raw.startswith("/") and base_dir:
        candidates.append(posixpath.normpath(posixpath.join(base_dir, clean_path)))
    candidates.append(posixpath.normpath(clean_path))
    for cand in candidates:
        if cand in files:
            return cand
    return None


def _inline_css_urls(css_text: str, css_dir: str, files: dict[str, bytes], inlined: set[str]) -> str:
    url_re = re.compile(r"url\(\s*(['\"]?)([^)'\"\s]+)\1\s*\)", re.IGNORECASE)

    def _replace(match: re.Match[str]) -> str:
        ref = match.group(2)
        resolved = _resolve_asset(files, css_dir, ref)
        if not resolved:
            return match.group(0)
        inlined.add(resolved)
        return f'url("{_to_data_uri(resolved, files[resolved])}")'

    return url_re.sub(_replace, css_text)


def _escape_script_close(js_text: str) -> str:
    return re.sub(r"</(script)", r"<\/\1", js_text, flags=re.IGNORECASE)


def _escape_style_close(css_text: str) -> str:
    return re.sub(r"</(style)", r"<\/\1", css_text, flags=re.IGNORECASE)


def _extract_attr(attrs: str, attr_name: str) -> str | None:
    pattern = re.compile(
        rf"""\b{attr_name}\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+))""",
        re.IGNORECASE,
    )
    match = pattern.search(attrs)
    if not match:
        return None
    return next(group for group in match.groups() if group is not None)


def _replace_attr(attrs: str, attr_name: str, new_value: str) -> str:
    pattern = re.compile(
        rf"""(\b{attr_name}\s*=\s*)(?:"[^"]*"|'[^']*'|[^\s>]+)""",
        re.IGNORECASE,
    )
    return pattern.sub(rf'\1"{new_value}"', attrs, count=1)


def _build_import_map(files: dict[str, bytes]) -> str | None:
    imports: dict[str, str] = {}
    for path, data in sorted(files.items()):
        if path.lower().endswith((".js", ".mjs")):
            uri = _to_data_uri(path, data)
            imports[f"./{path}"] = uri
            imports[f"/{path}"] = uri
            if "/" not in path:
                imports[path] = uri
    if not imports:
        return None
    payload = json.dumps({"imports": imports}, separators=(",", ":"))
    return f'<script type="importmap">{_escape_script_close(payload)}</script>'


def _build_virtual_fetch_shim(files: dict[str, bytes], entry_path: str) -> str | None:
    """Provide an offline fetch() + asset lookup shim for relative bundled files."""
    asset_map: dict[str, str] = {}
    for path, data in sorted(files.items()):
        if path == entry_path:
            continue
        uri = _to_data_uri(path, data)
        asset_map[path] = uri
        asset_map[f"./{path}"] = uri
        asset_map[f"/{path}"] = uri
    if not asset_map:
        return None
    serialized = _escape_script_close(json.dumps(asset_map, separators=(",", ":")))
    return (
        "<script>(function(){"
        f"var A={serialized};"
        "window.__POLYGLOT_ASSETS__=A;"
        "var orig=window.fetch;"
        "if(typeof orig==='function'){"
        "window.fetch=function(input,init){"
        "var u=typeof input==='string'?input:(input&&input.url)||'';"
        "var k=u.replace(/^\\.\\//,'').split('?')[0].split('#')[0];"
        "if(Object.prototype.hasOwnProperty.call(A,u))return orig.call(this,A[u],init);"
        "if(Object.prototype.hasOwnProperty.call(A,k))return orig.call(this,A[k],init);"
        "return orig.call(this,input,init);"
        "};}"
        "})();</script>"
    )


def _build_file_vault_html(files: dict[str, bytes]) -> BundleResult:
    """Wrap an arbitrary archive or set of non-HTML files into an offline interactive Vault."""
    vault_zip_buf = io.BytesIO()
    with zipfile.ZipFile(vault_zip_buf, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for path, data in sorted(files.items()):
            zf.writestr(path, data)
    vault_zip_b64 = base64.b64encode(vault_zip_buf.getvalue()).decode("ascii")

    entries = []
    for path, data in sorted(files.items()):
        mime = _guess_mime(path)
        entries.append(
            {
                "path": path,
                "size": len(data),
                "mime": mime,
                "b64": base64.b64encode(data).decode("ascii"),
            }
        )

    payload_obj = {
        "total_files": len(entries),
        "total_bytes": sum(len(d) for d in files.values()),
        "zip_b64": vault_zip_b64,
        "files": entries,
    }
    safe_json = json.dumps(payload_obj, separators=(",", ":")).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    if len(safe_json.encode("utf-8")) > MAX_BUNDLED_HTML_BYTES - 8192:
        raise BundlerError("Archive exceeds the 8 MB embedded vault limit.")

    html_doc = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width,initial-scale=1" />
  <title>PixLocket Archive Vault ({len(entries)} files)</title>
  <style>
    *{{box-sizing:border-box}}
    body{{margin:0;min-height:100vh;background:radial-gradient(circle at 20% 10%,#2e160d,#0d0a0c 60%);color:#f6efe6;font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;padding:24px 16px}}
    .wrap{{max-width:860px;margin:0 auto;background:rgba(20,14,17,.88);border:1px solid rgba(255,178,77,.25);border-radius:18px;padding:24px;box-shadow:0 24px 64px rgba(0,0,0,.6)}}
    .top{{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:14px;border-bottom:1px solid rgba(255,255,255,.1);padding-bottom:16px}}
    .kicker{{font:600 11px ui-monospace,monospace;letter-spacing:.14em;color:#ffb24d;text-transform:uppercase}}
    h1{{margin:6px 0 4px;font-size:clamp(22px,4vw,30px);letter-spacing:-.02em}}
    .meta{{color:#cbb6a6;font-size:13px}}
    .btn{{border:0;border-radius:999px;background:linear-gradient(135deg,#ea580c,#f59e0b);color:#fff;padding:10px 18px;font:600 13px system-ui,sans-serif;cursor:pointer;box-shadow:0 8px 24px rgba(234,88,12,.35)}}
    .btn:hover{{filter:brightness(1.08)}}
    .list{{margin-top:18px;display:grid;gap:10px}}
    .row{{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:12px;background:rgba(255,255,255,.03);border:1px solid rgba(255,255,255,.09);border-radius:12px;padding:12px 14px}}
    .fname{{font:600 13px ui-monospace,monospace;color:#fff6ea;word-break:break-all}}
    .fsub{{font:11px ui-monospace,monospace;color:#b8a596;margin-top:3px}}
    .actions{{display:flex;gap:8px}}
    .ghost{{border:1px solid rgba(255,178,77,.35);background:rgba(255,255,255,.04);color:#ffd79a;border-radius:999px;padding:7px 14px;font:600 12px system-ui,sans-serif;cursor:pointer}}
    .ghost:hover{{border-color:#ffb24d;color:#fff}}
    .preview{{margin-top:18px;background:#090708;border:1px solid rgba(255,255,255,.12);border-radius:12px;padding:14px;display:none}}
    .preview img,.preview video,.preview audio{{max-width:100%;max-height:380px;border-radius:8px;display:block}}
    .preview pre{{margin:0;max-height:320px;overflow:auto;font:12px/1.5 ui-monospace,monospace;color:#f6efe6;white-space:pre-wrap;word-break:break-word}}
  </style>
</head>
<body>
  <main class="wrap">
    <div class="top">
      <div>
        <div class="kicker">PixLocket Encrypted Media Vault</div>
        <h1>Hidden Archive Unlocked</h1>
        <div class="meta" id="summary"></div>
      </div>
      <button type="button" class="btn" id="dlAllBtn">Download Full Archive (.zip)</button>
    </div>
    <div class="preview" id="previewBox"></div>
    <div class="list" id="fileList"></div>
  </main>
  <script id="vault-data" type="application/json">{safe_json}</script>
  <script>
  (function(){{
    var data = JSON.parse(document.getElementById('vault-data').textContent);
    function b64ToBlob(b64, mime){{
      var bin = atob(b64), arr = new Uint8Array(bin.length);
      for (var i = 0; i < bin.length; i++) arr[i] = bin.charCodeAt(i);
      return new Blob([arr], {{type: mime || 'application/octet-stream'}});
    }}
    function fmtBytes(n){{
      if (n < 1024) return n + ' B';
      if (n < 1048576) return (n / 1024).toFixed(1) + ' KB';
      return (n / 1048576).toFixed(2) + ' MB';
    }}
    function saveBlob(blob, filename){{
      var url = URL.createObjectURL(blob);
      var a = document.createElement('a');
      a.href = url; a.download = filename.split('/').pop() || 'file';
      document.body.appendChild(a); a.click(); a.remove();
      setTimeout(function(){{ URL.revokeObjectURL(url); }}, 1500);
    }}
    document.getElementById('summary').textContent = data.total_files + ' file(s) · ' + fmtBytes(data.total_bytes) + ' unpacked';
    document.getElementById('dlAllBtn').onclick = function(){{
      saveBlob(b64ToBlob(data.zip_b64, 'application/zip'), 'pixlocket_hidden_vault.zip');
    }};
    var list = document.getElementById('fileList');
    var pbox = document.getElementById('previewBox');
    data.files.forEach(function(item){{
      var row = document.createElement('div');
      row.className = 'row';
      var left = document.createElement('div');
      var nm = document.createElement('div'); nm.className = 'fname'; nm.textContent = item.path;
      var sb = document.createElement('div'); sb.className = 'fsub'; sb.textContent = item.mime + ' · ' + fmtBytes(item.size);
      left.appendChild(nm); left.appendChild(sb);
      var acts = document.createElement('div'); acts.className = 'actions';
      if (item.mime.indexOf('image/') === 0 || item.mime.indexOf('text/') === 0 || item.mime.indexOf('audio/') === 0 || item.mime.indexOf('video/') === 0 || item.mime === 'application/json') {{
        var pbtn = document.createElement('button');
        pbtn.type = 'button'; pbtn.className = 'ghost'; pbtn.textContent = 'Preview';
        pbtn.onclick = function(){{
          pbox.innerHTML = ''; pbox.style.display = 'block';
          var blob = b64ToBlob(item.b64, item.mime);
          if (item.mime.indexOf('image/') === 0) {{
            var img = document.createElement('img'); img.src = URL.createObjectURL(blob); pbox.appendChild(img);
          }} else if (item.mime.indexOf('audio/') === 0) {{
            var au = document.createElement('audio'); au.controls = true; au.src = URL.createObjectURL(blob); pbox.appendChild(au);
          }} else if (item.mime.indexOf('video/') === 0) {{
            var vd = document.createElement('video'); vd.controls = true; vd.src = URL.createObjectURL(blob); pbox.appendChild(vd);
          }} else {{
            var pre = document.createElement('pre');
            blob.text().then(function(txt){{ pre.textContent = txt.slice(0, 120000); }});
            pbox.appendChild(pre);
          }}
        }};
        acts.appendChild(pbtn);
      }}
      var dbtn = document.createElement('button');
      dbtn.type = 'button'; dbtn.className = 'ghost'; dbtn.textContent = 'Download';
      dbtn.onclick = function(){{ saveBlob(b64ToBlob(item.b64, item.mime), item.path); }};
      acts.appendChild(dbtn);
      row.appendChild(left); row.appendChild(acts);
      list.appendChild(row);
    }});
  }})();
  </script>
</body>
</html>"""

    return BundleResult(
        html=html_doc,
        entry_path="__pixlocket_vault.html",
        inlined_files=sorted(files.keys()),
        asset_count=len(files),
        total_files=len(files),
        warnings=[],
    )


def bundle_codebase(files: dict[str, bytes], *, entry_path: str | None = None) -> BundleResult:
    """Bundle an HTML codebase—or any arbitrary ZIP/file set into an interactive File Vault."""
    norm_files = normalize_uploaded_files(files)
    if not entry_path and not any(p.lower().endswith((".html", ".htm")) for p in norm_files):
        return _build_file_vault_html(norm_files)
    entry = find_entry_html(norm_files, preferred=entry_path)
    entry_dir = posixpath.dirname(entry)
    try:
        html = norm_files[entry].decode("utf-8")
    except UnicodeDecodeError as exc:
        raise BundlerError(f"Entry file '{entry}' must be valid UTF-8 HTML.") from exc

    inlined: set[str] = {entry}
    warnings: list[str] = []

    # 1. Inline <link rel="stylesheet" href="..."> and <link rel="icon" href="...">
    link_re = re.compile(r"<link\b([^>]*)>", re.IGNORECASE)

    def _replace_link(match: re.Match[str]) -> str:
        attrs = match.group(1)
        rel = (_extract_attr(attrs, "rel") or "").lower()
        href = _extract_attr(attrs, "href")
        if not href:
            return match.group(0)
        resolved = _resolve_asset(norm_files, entry_dir, href)
        if not resolved:
            return match.group(0)
        if "stylesheet" in rel.split():
            try:
                css_raw = norm_files[resolved].decode("utf-8")
            except UnicodeDecodeError:
                warnings.append(f"Skipped non-UTF8 stylesheet: {resolved}")
                return match.group(0)
            inlined.add(resolved)
            css_bundled = _inline_css_urls(css_raw, posixpath.dirname(resolved), norm_files, inlined)
            return f'<style data-bundled-src="{resolved}">\n{_escape_style_close(css_bundled)}\n</style>'
        inlined.add(resolved)
        return f"<link{_replace_attr(attrs, 'href', _to_data_uri(resolved, norm_files[resolved]))}>"

    html = link_re.sub(_replace_link, html)

    # 2. Inline <script ... src="..."></script>
    script_re = re.compile(r"<script\b([^>]*?)\s*>\s*</script>", re.IGNORECASE | re.DOTALL)

    def _replace_script(match: re.Match[str]) -> str:
        attrs = match.group(1)
        src = _extract_attr(attrs, "src")
        if not src:
            return match.group(0)
        resolved = _resolve_asset(norm_files, entry_dir, src)
        if not resolved:
            return match.group(0)
        try:
            js_raw = norm_files[resolved].decode("utf-8")
        except UnicodeDecodeError:
            warnings.append(f"Skipped non-UTF8 script: {resolved}")
            return match.group(0)
        inlined.add(resolved)
        clean_attrs = re.sub(
            r"""\s*\bsrc\s*=\s*(?:"[^"]*"|'[^']*'|[^\s>]+)""",
            "",
            attrs,
            flags=re.IGNORECASE,
        )
        return f'<script{clean_attrs} data-bundled-src="{resolved}">\n{_escape_script_close(js_raw)}\n</script>'

    html = script_re.sub(_replace_script, html)

    # 3. Inline relative src="..." on media/images/iframes & poster="..."
    tag_src_re = re.compile(
        r"<(img|source|audio|video|track|embed|iframe)\b([^>]*)>",
        re.IGNORECASE,
    )

    def _replace_media_src(match: re.Match[str]) -> str:
        tag = match.group(1)
        attrs = match.group(2)
        for attr in ("src", "poster"):
            val = _extract_attr(attrs, attr)
            if val:
                resolved = _resolve_asset(norm_files, entry_dir, val)
                if resolved:
                    inlined.add(resolved)
                    attrs = _replace_attr(attrs, attr, _to_data_uri(resolved, norm_files[resolved]))
        return f"<{tag}{attrs}>"

    html = tag_src_re.sub(_replace_media_src, html)

    # 4. Inline relative url(...) inside existing inline <style> tags
    inline_style_re = re.compile(r"(<style\b[^>]*>)(.*?)(</style>)", re.IGNORECASE | re.DOTALL)
    html = inline_style_re.sub(
        lambda m: m.group(1) + _inline_css_urls(m.group(2), entry_dir, norm_files, inlined) + m.group(3),
        html,
    )

    # 5. Inject importmap + fetch shim into <head> (or top of document) when multi-file assets exist
    inject_parts: list[str] = []
    if len(norm_files) > 1:
        import_map = _build_import_map(norm_files)
        if import_map:
            inject_parts.append(import_map)
        fetch_shim = _build_virtual_fetch_shim(norm_files, entry)
        if fetch_shim:
            inject_parts.append(fetch_shim)

    if inject_parts:
        injected = "\n".join(inject_parts) + "\n"
        head_match = re.search(r"<head\b[^>]*>", html, re.IGNORECASE)
        if head_match:
            pos = head_match.end()
            html = html[:pos] + "\n" + injected + html[pos:]
        else:
            html = injected + html

    if len(html.encode("utf-8")) > MAX_BUNDLED_HTML_BYTES:
        raise BundlerError("Bundled HTML exceeds the 8 MB limit.")

    return BundleResult(
        html=html,
        entry_path=entry,
        inlined_files=sorted(inlined),
        asset_count=max(0, len(norm_files) - 1),
        total_files=len(norm_files),
        warnings=warnings,
    )


def validate_single_html(html_bytes: bytes) -> str:
    """Validate an uploaded single HTML document."""
    if not html_bytes or not html_bytes.strip():
        raise BundlerError("The uploaded HTML file is empty.")
    if len(html_bytes) > MAX_BUNDLED_HTML_BYTES:
        raise BundlerError("The HTML file exceeds the 8 MB limit.")
    try:
        return html_bytes.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise BundlerError("The HTML file must be UTF-8 encoded.") from exc
