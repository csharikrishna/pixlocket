"""PNG + HTML polyglot embedding, inspection, and extraction.

This module builds standards-compliant PNG files that carry an uncompressed
`iTXt` metadata chunk immediately after `IHDR`. When `polyglot=True` (the
default), the `iTXt` chunk wraps the UTF-8 HTML payload in a self-replacing
HTML bootstrapper followed by `<div hidden><plaintext>` so that:
  1. Image viewers and decoders render the untouched PNG pixel stream normally.
  2. Renaming the `.png` file to `.html` and opening it in a browser renders
     the embedded HTML/app cleanly without leaking trailing `IDAT` binary bytes.
"""

from __future__ import annotations

import base64
import binascii
from dataclasses import dataclass
import re
import struct
from typing import Iterator
import zlib

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
CHUNK_TYPE = b"iTXt"
KEYWORD = "PixLocket HTML"
KEYWORD_BYTES = KEYWORD.encode("latin-1")
ACCEPTED_KEYWORDS = {KEYWORD_BYTES, b"PolyglotLab HTML"}
MAX_CHUNK_LENGTH = 0x7FFFFFFF

POLYGLOT_MARKER_START = "<!--PL:HTML:B64-->"
POLYGLOT_MARKER_END = "<!--/PL:HTML:B64-->"
_B64_PATTERN = re.compile(
    re.escape(POLYGLOT_MARKER_START)
    + r'\*/.*?var b="([A-Za-z0-9+/=]+)";.*?/\*'
    + re.escape(POLYGLOT_MARKER_END),
    re.DOTALL,
)


class PNGError(ValueError):
    """Raised when a PNG is malformed or fails validation."""


@dataclass(frozen=True)
class PNGChunk:
    chunk_type: bytes
    data: bytes
    offset: int
    end_offset: int
    crc: int = 0
    crc_valid: bool = True


def _chunk_bytes(chunk_type: bytes, data: bytes) -> bytes:
    if len(chunk_type) != 4:
        raise PNGError("PNG chunk type must contain exactly four bytes.")
    if len(data) > MAX_CHUNK_LENGTH:
        raise PNGError("PNG chunk exceeds the format's maximum size.")
    crc = zlib.crc32(chunk_type + data) & 0xFFFFFFFF
    return struct.pack(">I", len(data)) + chunk_type + data + struct.pack(">I", crc)


def detect_non_png_format(data: bytes) -> str | None:
    """Identify common raster/document formats when PNG magic bytes are missing."""
    if data.startswith(b"\xff\xd8\xff"):
        return "JPEG"
    if len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "WebP"
    if data.startswith((b"GIF87a", b"GIF89a")):
        return "GIF"
    if len(data) >= 12 and data[4:8] == b"ftyp":
        brand = data[8:12]
        if brand in {b"heic", b"heix", b"hevc", b"hevx", b"mif1", b"msf1"}:
            return "HEIC"
        if brand in {b"avif", b"avis"}:
            return "AVIF"
        return "ISO-BMFF"
    return None


def iter_chunks(png: bytes, *, verify_crc: bool = True) -> Iterator[PNGChunk]:
    """Yield all chunks and reject truncation, invalid CRCs, or trailing bytes."""
    if not isinstance(png, (bytes, bytearray, memoryview)):
        raise TypeError("PNG data must be bytes-like.")
    data = bytes(png)
    if not data.startswith(PNG_SIGNATURE):
        fmt = detect_non_png_format(data)
        if fmt is not None:
            raise PNGError(
                f"This file is a {fmt} image, not an original PixLocket PNG. "
                f"Messaging apps (like WhatsApp or Instagram) convert PNGs sent as normal photos into {fmt} and strip hidden chunks. "
                "Ask the sender to send the .png as a Document / File or ZIP archive."
            )
        raise PNGError("Not a PNG file: signature is missing.")

    offset = len(PNG_SIGNATURE)
    saw_iend = False
    while offset < len(data):
        chunk_start = offset
        if len(data) - offset < 12:
            raise PNGError("Truncated PNG chunk header or CRC.")
        length = struct.unpack_from(">I", data, offset)[0]
        offset += 4
        if length > MAX_CHUNK_LENGTH:
            raise PNGError("PNG chunk length is outside the permitted range.")
        chunk_type = data[offset : offset + 4]
        offset += 4
        if len(chunk_type) != 4 or any(not (65 <= b <= 90 or 97 <= b <= 122) for b in chunk_type):
            raise PNGError("PNG chunk type contains invalid characters.")
        end_data = offset + length
        end_chunk = end_data + 4
        if end_chunk > len(data):
            raise PNGError("PNG chunk length extends beyond the file.")
        chunk_data = data[offset:end_data]
        stored_crc = struct.unpack_from(">I", data, end_data)[0]
        calculated_crc = zlib.crc32(chunk_type + chunk_data) & 0xFFFFFFFF
        crc_ok = stored_crc == calculated_crc
        if verify_crc and not crc_ok:
            raise PNGError(f"CRC mismatch in {chunk_type.decode('ascii')} chunk.")
        yield PNGChunk(chunk_type, chunk_data, chunk_start, end_chunk, stored_crc, crc_ok)
        offset = end_chunk
        if chunk_type == b"IEND":
            if length != 0:
                raise PNGError("IEND chunk must be empty.")
            if offset != len(data):
                raise PNGError("Unexpected trailing bytes after IEND.")
            saw_iend = True
            break

    if not saw_iend:
        raise PNGError("PNG is missing its IEND chunk.")


def validate_png(png: bytes) -> dict[str, int | str]:
    """Perform structural and CRC validation without decompressing pixel data."""
    chunks = list(iter_chunks(png, verify_crc=True))
    if not chunks or chunks[0].chunk_type != b"IHDR":
        raise PNGError("IHDR must be the first PNG chunk.")
    if len(chunks[0].data) != 13:
        raise PNGError("IHDR must contain exactly 13 bytes.")
    if sum(c.chunk_type == b"IHDR" for c in chunks) != 1:
        raise PNGError("PNG must contain exactly one IHDR chunk.")
    if chunks[-1].chunk_type != b"IEND":
        raise PNGError("IEND must be the final PNG chunk.")
    if not any(c.chunk_type == b"IDAT" for c in chunks):
        raise PNGError("PNG must contain at least one IDAT chunk.")

    width, height, bit_depth, color_type, compression, filtering, interlace = struct.unpack(
        ">IIBBBBB", chunks[0].data
    )
    if width == 0 or height == 0:
        raise PNGError("PNG dimensions must be greater than zero.")
    if compression != 0 or filtering != 0 or interlace not in (0, 1):
        raise PNGError("PNG uses unsupported IHDR method values.")
    valid_depths = {
        0: {1, 2, 4, 8, 16},
        2: {8, 16},
        3: {1, 2, 4, 8},
        4: {8, 16},
        6: {8, 16},
    }
    if color_type not in valid_depths or bit_depth not in valid_depths[color_type]:
        raise PNGError("PNG bit depth and color type combination is invalid.")

    # IDAT chunks must be consecutive in a PNG datastream.
    idat_positions = [i for i, c in enumerate(chunks) if c.chunk_type == b"IDAT"]
    if idat_positions != list(range(idat_positions[0], idat_positions[-1] + 1)):
        raise PNGError("IDAT chunks must be consecutive.")

    return {
        "width": width,
        "height": height,
        "bit_depth": bit_depth,
        "color_type": color_type,
        "chunk_count": len(chunks),
        "file_bytes": len(png),
    }


def _wrap_polyglot_html(html_source: str) -> str:
    """Wrap HTML in a post-parse document-replacing bootstrapper + plaintext guard.

    Starting with `>` closes any accidental `<` token that could occur in the
    ~25 binary bytes of IHDR/iTXt header before this payload. Waiting until
    DOMContentLoaded (when the outer parser has exited) guarantees `document.open()`
    completely wipes the PNG preamble and `<div hidden><plaintext>` tail.
    """
    b64 = base64.b64encode(html_source.encode("utf-8")).decode("ascii")
    return (
        '><style id="pl-hide">html,body{margin:0;padding:0;background:#090b10;'
        "color:transparent!important;font-size:0!important;line-height:0!important;"
        "overflow:hidden!important}</style>"
        '<script id="pl-boot">'
        f"/*{POLYGLOT_MARKER_START}*/"
        "(function(){"
        f'var b="{b64}";'
        "function boot(){try{"
        "var r=atob(b),u=new Uint8Array(r.length);"
        "for(var i=0;i<r.length;i++)u[i]=r.charCodeAt(i);"
        'var h=new TextDecoder("utf-8").decode(u);'
        "document.open();document.write(h);document.close();"
        "}catch(e){console.error(e);}}"
        'if(document.readyState==="loading"){'
        'document.addEventListener("DOMContentLoaded",boot,{once:true});'
        "}else{setTimeout(boot,0);}"
        "})();"
        f"/*{POLYGLOT_MARKER_END}*/"
        '</script><div hidden style="display:none"><plaintext>'
    )


def _unwrap_polyglot_html(raw_text: str) -> tuple[str, bool]:
    """Return (decoded_html, is_polyglot_wrapped)."""
    match = _B64_PATTERN.search(raw_text)
    if not match:
        return raw_text, False
    try:
        decoded = base64.b64decode(match.group(1), validate=True).decode("utf-8")
        return decoded, True
    except (binascii.Error, UnicodeDecodeError) as exc:
        raise PNGError("Embedded polyglot payload is corrupted.") from exc


def _make_itxt_payload(html_source: str, *, polyglot: bool = True) -> bytes:
    if not isinstance(html_source, str):
        raise TypeError("HTML source must be a string.")
    payload_text = _wrap_polyglot_html(html_source) if polyglot else html_source
    text = payload_text.encode("utf-8")
    # iTXt: keyword NUL, compression flag, compression method,
    # language tag NUL, translated keyword NUL, UTF-8 text.
    return KEYWORD_BYTES + b"\x00\x00\x00\x00\x00" + text


def _parse_itxt_payload(payload: bytes) -> tuple[str, bool] | None:
    first_nul = payload.find(b"\x00")
    if first_nul < 1:
        raise PNGError("Malformed iTXt keyword.")
    keyword = payload[:first_nul]
    if keyword not in ACCEPTED_KEYWORDS:
        return None
    cursor = first_nul + 1
    if len(payload) < cursor + 2:
        raise PNGError("Malformed iTXt control fields.")
    compression_flag = payload[cursor]
    compression_method = payload[cursor + 1]
    cursor += 2
    if compression_flag != 0 or compression_method != 0:
        raise PNGError("The embedded source must use uncompressed iTXt metadata.")

    lang_end = payload.find(b"\x00", cursor)
    if lang_end < 0:
        raise PNGError("Malformed iTXt language tag.")
    translated_start = lang_end + 1
    translated_end = payload.find(b"\x00", translated_start)
    if translated_end < 0:
        raise PNGError("Malformed iTXt translated keyword.")
    text_start = translated_end + 1
    try:
        raw_text = payload[text_start:].decode("utf-8")
    except UnicodeDecodeError as exc:
        raise PNGError("Embedded HTML is not valid UTF-8.") from exc
    return _unwrap_polyglot_html(raw_text)


def embed_html_source(png: bytes, html_source: str, *, polyglot: bool = True) -> bytes:
    """Return a valid PNG with HTML source stored in an ancillary iTXt chunk.

    A previous Polyglot Lab source chunk is replaced. Other PNG chunks are
    preserved byte-for-byte. The new iTXt chunk is placed immediately after
    IHDR so browsers parsing a renamed `.html` file execute the payload before
    reaching `IDAT` image bytes.
    """
    validate_png(png)
    metadata_chunk = _chunk_bytes(CHUNK_TYPE, _make_itxt_payload(html_source, polyglot=polyglot))
    chunks = list(iter_chunks(png))
    output = bytearray(PNG_SIGNATURE)
    inserted = False
    for chunk in chunks:
        if chunk.chunk_type == CHUNK_TYPE:
            try:
                existing = _parse_itxt_payload(chunk.data)
            except PNGError:
                existing = None
            if existing is not None:
                continue
        output.extend(png[chunk.offset : chunk.end_offset])
        if chunk.chunk_type == b"IHDR" and not inserted:
            output.extend(metadata_chunk)
            inserted = True
    if not inserted:
        raise PNGError("Cannot embed source: IHDR chunk was not found.")
    result = bytes(output)
    validate_png(result)
    return result


def extract_html_source(png: bytes) -> str:
    """Extract the Polyglot Lab HTML source payload from a PNG."""
    validate_png(png)
    found: list[str] = []
    for chunk in iter_chunks(png):
        if chunk.chunk_type == CHUNK_TYPE:
            parsed = _parse_itxt_payload(chunk.data)
            if parsed is not None:
                found.append(parsed[0])
    if not found:
        raise PNGError(
            "No PixLocket HTML payload was found in this PNG. "
            "If it was shared as a photo or re-saved on a phone, metadata chunks were stripped—resend the original .png as a Document / File or ZIP."
        )
    if len(found) > 1:
        raise PNGError("PNG contains multiple Polyglot Lab source payloads.")
    return found[0]


def inspect_png(png: bytes) -> dict[str, object]:
    """Validate a PNG and return chunk-by-chunk structural metadata."""
    info = validate_png(png)
    color_names = {
        0: "Grayscale",
        2: "RGB",
        3: "Indexed-color",
        4: "Grayscale + Alpha",
        6: "RGBA",
    }
    chunk_rows: list[dict[str, object]] = []
    has_polyglot_payload = False
    is_polyglot_executable = False
    embedded_html_bytes = 0

    for idx, chunk in enumerate(iter_chunks(png, verify_crc=True)):
        ctype = chunk.chunk_type.decode("ascii")
        summary = ""
        if ctype == "IHDR":
            summary = f"{info['width']}×{info['height']} · {info['bit_depth']}-bit {color_names.get(int(info['color_type']), 'Unknown')}"
        elif ctype == "iTXt":
            try:
                parsed = _parse_itxt_payload(chunk.data)
            except PNGError:
                parsed = None
            if parsed is not None:
                html_text, polyglot_wrapped = parsed
                has_polyglot_payload = True
                is_polyglot_executable = polyglot_wrapped
                embedded_html_bytes = len(html_text.encode("utf-8"))
                mode_label = "dual-nature polyglot" if polyglot_wrapped else "metadata-only"
                chunk_kw = chunk.data.split(b"\x00", 1)[0].decode("latin-1", errors="replace")
                summary = f"{chunk_kw} · {embedded_html_bytes:,} B HTML ({mode_label})"
            else:
                kw = chunk.data.split(b"\x00", 1)[0].decode("latin-1", errors="replace")
                summary = f"iTXt keyword: {kw}"
        elif ctype == "IDAT":
            summary = "Compressed pixel datastream"
        elif ctype == "IEND":
            summary = "End of PNG datastream"
        else:
            summary = f"{ctype} chunk"

        chunk_rows.append(
            {
                "index": idx,
                "type": ctype,
                "critical": ctype[0].isupper(),
                "offset": chunk.offset,
                "length": len(chunk.data),
                "total_bytes": chunk.end_offset - chunk.offset,
                "crc": f"0x{chunk.crc:08X}",
                "crc_valid": chunk.crc_valid,
                "summary": summary,
            }
        )

    return {
        **info,
        "color_label": color_names.get(int(info["color_type"]), "Unknown"),
        "has_polyglot_payload": has_polyglot_payload,
        "is_polyglot_executable": is_polyglot_executable,
        "embedded_html_bytes": embedded_html_bytes,
        "chunks": chunk_rows,
    }


def _decode_embedded_marker_bytes(blob: bytes) -> str | None:
    """Extract UTF-8 HTML from an embedded PixLocket marker or raw HTML segment."""
    text = blob.decode("utf-8", errors="ignore")
    match = _B64_PATTERN.search(text)
    if match:
        try:
            decoded = base64.b64decode(match.group(1), validate=True)
            return decoded.decode("utf-8")
        except (binascii.Error, ValueError, UnicodeDecodeError):
            pass
    for prefix in ("PixLocket HTML:", "PolyglotLab HTML:"):
        idx = text.find(prefix)
        if idx >= 0:
            candidate = text[idx + len(prefix) :].strip()
            if candidate:
                return candidate
    return None


def _jpeg_dimensions(data: bytes) -> tuple[int, int]:
    """Read pixel dimensions from JPEG SOF markers when available."""
    pos = 2
    n = len(data)
    while pos + 4 <= n:
        if data[pos] != 0xFF:
            pos += 1
            continue
        while pos < n and data[pos] == 0xFF:
            pos += 1
        if pos >= n:
            break
        marker = data[pos]
        pos += 1
        if marker in (0xD8, 0xD9, 0x00) or (0xD0 <= marker <= 0xD7):
            continue
        if pos + 2 > n:
            break
        seg_len = struct.unpack_from(">H", data, pos)[0]
        if seg_len < 2 or pos + seg_len > n:
            break
        if marker in (0xC0, 0xC1, 0xC2, 0xC3) and pos + 7 <= n:
            height, width = struct.unpack_from(">HH", data, pos + 3)
            return int(width), int(height)
        if marker == 0xDA:  # Start of Scan
            break
        pos += seg_len
    return 0, 0


def _synthetic_inspect(label: str, raw_len: int, html: str, width: int = 0, height: int = 0) -> dict[str, object]:
    html_bytes = len(html.encode("utf-8"))
    return {
        "width": width,
        "height": height,
        "bit_depth": 8,
        "color_type": 6,
        "color_label": label,
        "chunk_count": 1,
        "file_bytes": raw_len,
        "has_polyglot_payload": True,
        "is_polyglot_executable": True,
        "embedded_html_bytes": html_bytes,
        "chunks": [],
    }


def _safe_zlib_decompress(compressed: bytes, max_out: int = 12 * 1024 * 1024) -> bytes:
    """Decompress zlib data with a strict memory cap to prevent bombs."""
    decomp = zlib.decompressobj()
    out = decomp.decompress(compressed, max_out + 1)
    if len(out) > max_out or decomp.unconsumed_tail:
        raise PNGError("Embedded payload exceeds the 12 MB decompressed limit.")
    return out


def embed_html_into_jpeg(jpeg_bytes: bytes, html_source: str) -> bytes:
    """Embed zlib-compressed UTF-8 HTML into standard JPEG APP15 (PLKTZ) segments cleanly."""
    if not jpeg_bytes.startswith(b"\xff\xd8\xff"):
        raise PNGError("Invalid JPEG cover image header.")
    compressed = zlib.compress(html_source.encode("utf-8"), level=9)
    max_chunk = 58_000
    parts = [compressed[i : i + max_chunk] for i in range(0, len(compressed), max_chunk)] or [b""]
    total = len(parts)
    if total > 250:
        raise PNGError("Payload is too large to fit inside JPEG APP15 segments.")

    injected = bytearray()
    for idx, part in enumerate(parts):
        seg_body = b"PLKTZ" + struct.pack(">HH", idx, total) + part
        injected.extend(b"\xff\xef" + struct.pack(">H", len(seg_body) + 2) + seg_body)

    # Strip any older PLKTZ APP15 segments and insert right after SOI (FF D8)
    out = bytearray(b"\xff\xd8")
    out.extend(injected)
    pos = 2
    n = len(jpeg_bytes)
    while pos < n:
        if jpeg_bytes[pos] != 0xFF or pos + 1 >= n:
            out.extend(jpeg_bytes[pos:])
            break
        marker_pos = pos
        p = pos + 1
        while p < n and jpeg_bytes[p] == 0xFF:
            p += 1
        if p >= n:
            out.extend(jpeg_bytes[marker_pos:])
            break
        marker = jpeg_bytes[p]
        if marker == 0xD9:
            out.extend(jpeg_bytes[marker_pos:])
            break
        if marker in (0xD8, 0x00) or (0xD0 <= marker <= 0xD7):
            out.extend(jpeg_bytes[marker_pos : p + 1])
            pos = p + 1
            continue
        if marker == 0xDA:  # Start of Scan — copy remainder verbatim
            out.extend(jpeg_bytes[marker_pos:])
            break
        if p + 3 > n:
            out.extend(jpeg_bytes[marker_pos:])
            break
        seg_len = struct.unpack_from(">H", jpeg_bytes, p + 1)[0]
        seg_end = p + 1 + seg_len
        if seg_len < 2 or seg_end > n:
            out.extend(jpeg_bytes[marker_pos:])
            break
        seg_body = jpeg_bytes[p + 3 : seg_end]
        if marker == 0xEF and seg_body.startswith(b"PLKTZ"):
            pos = seg_end
            continue
        out.extend(jpeg_bytes[marker_pos:seg_end])
        pos = seg_end
    return bytes(out)


def embed_html_into_webp(webp_bytes: bytes, html_source: str) -> bytes:
    """Embed zlib-compressed UTF-8 HTML inside a WebP RIFF PLKT chunk."""
    if len(webp_bytes) < 12 or webp_bytes[:4] != b"RIFF" or webp_bytes[8:12] != b"WEBP":
        raise PNGError("Invalid WebP cover image header.")
    payload = b"PLKTZ" + zlib.compress(html_source.encode("utf-8"), level=9)
    # Strip any existing PLKT chunk while walking existing RIFF subchunks
    body = bytearray(b"WEBP")
    pos = 12
    n = len(webp_bytes)
    while pos + 8 <= n:
        fourcc = webp_bytes[pos : pos + 4]
        clen = struct.unpack_from("<I", webp_bytes, pos + 4)[0]
        cend = pos + 8 + clen + (clen & 1)
        if cend > n:
            body.extend(webp_bytes[pos:])
            break
        if fourcc != b"PLKT":
            body.extend(webp_bytes[pos:cend])
        pos = cend
    body.extend(b"PLKT")
    body.extend(struct.pack("<I", len(payload)))
    body.extend(payload)
    if len(payload) & 1:
        body.append(0)
    return b"RIFF" + struct.pack("<I", len(body)) + bytes(body)


def _extract_from_jpeg(data: bytes) -> tuple[str, dict[str, object]] | None:
    """Scan JPEG COM / APPn / PLKTZ segments and trailing bytes for preserved PixLocket payloads."""
    pos = 2
    n = len(data)
    candidates: list[bytes] = []
    plktz_parts: dict[int, bytes] = {}
    plktz_total = 0

    while pos + 2 <= n:
        if data[pos] != 0xFF:
            break
        while pos < n and data[pos] == 0xFF:
            pos += 1
        if pos >= n:
            break
        marker = data[pos]
        pos += 1
        if marker == 0xD9:  # EOI
            if pos < n:
                candidates.append(data[pos:])
            break
        if marker == 0x00 or (0xD0 <= marker <= 0xD7):
            continue
        if pos + 2 > n:
            break
        seg_len = struct.unpack_from(">H", data, pos)[0]
        if seg_len < 2 or pos + seg_len > n:
            break
        seg_data = data[pos + 2 : pos + seg_len]
        if marker == 0xEF and seg_data.startswith(b"PLKTZ") and len(seg_data) >= 9:
            idx, total = struct.unpack_from(">HH", seg_data, 5)
            plktz_parts[idx] = seg_data[9:]
            plktz_total = max(plktz_total, total)
        elif marker == 0xFE or (0xE0 <= marker <= 0xEF):
            candidates.append(seg_data)
        if marker == 0xDA:
            eoi = data.find(b"\xff\xd9", pos + seg_len)
            if eoi >= 0 and eoi + 2 < n:
                candidates.append(data[eoi + 2 :])
            break
        pos += seg_len

    if plktz_parts and plktz_total > 0 and len(plktz_parts) == plktz_total:
        try:
            compressed = b"".join(plktz_parts[i] for i in range(plktz_total))
            html = _safe_zlib_decompress(compressed).decode("utf-8")
            w, h = _jpeg_dimensions(data)
            return html, _synthetic_inspect("JPEG Container", len(data), html, w, h)
        except (KeyError, zlib.error, UnicodeDecodeError, PNGError):
            pass

    for blob in candidates:
        png_idx = blob.find(PNG_SIGNATURE)
        if png_idx >= 0:
            try:
                sub_png = blob[png_idx:]
                return extract_html_source(sub_png), inspect_png(sub_png)
            except PNGError:
                pass
        decoded = _decode_embedded_marker_bytes(blob)
        if decoded is not None:
            w, h = _jpeg_dimensions(data)
            return decoded, _synthetic_inspect("JPEG Container", len(data), decoded, w, h)
    return None


def _extract_from_webp(data: bytes) -> tuple[str, dict[str, object]] | None:
    """Scan WebP RIFF chunks (e.g. PLKT, XMP , EXIF) for preserved PixLocket payloads."""
    pos = 12
    n = len(data)
    while pos + 8 <= n:
        fourcc = data[pos : pos + 4]
        chunk_len = struct.unpack_from("<I", data, pos + 4)[0]
        data_start = pos + 8
        data_end = min(n, data_start + chunk_len)
        payload = data[data_start:data_end]
        if fourcc == b"PLKT" and payload.startswith(b"PLKTZ"):
            try:
                html = _safe_zlib_decompress(payload[5:]).decode("utf-8")
                return html, _synthetic_inspect("WebP Container", n, html)
            except (zlib.error, UnicodeDecodeError, PNGError):
                pass
        if fourcc not in (b"VP8 ", b"VP8L", b"VP8X"):
            decoded = _decode_embedded_marker_bytes(payload)
            if decoded is not None:
                return decoded, _synthetic_inspect("WebP Container", n, decoded)
            png_idx = payload.find(PNG_SIGNATURE)
            if png_idx >= 0:
                try:
                    return extract_html_source(payload[png_idx:]), inspect_png(payload[png_idx:])
                except PNGError:
                    pass
        pos = data_start + chunk_len + (chunk_len & 1)
    return None


def extract_any_container(raw: bytes) -> tuple[str, dict[str, object]]:
    """Extract embedded PixLocket HTML from PNG, ZIP bundle, HTML, JPEG, WebP, or GIF."""
    if raw.startswith(PNG_SIGNATURE):
        try:
            return extract_html_source(raw), inspect_png(raw)
        except PNGError as exc:
            # Fallback: scan auxiliary PNG text chunks if a converter moved the marker into XMP/tEXt/zTXt
            try:
                for chunk in iter_chunks(raw, verify_crc=True):
                    if chunk.chunk_type in (b"iTXt", b"tEXt", b"zTXt"):
                        blob = chunk.data
                        if chunk.chunk_type == b"zTXt" and b"\x00" in blob:
                            _, comp = blob.split(b"\x00", 1)
                            if len(comp) > 1 and comp[0] == 0:
                                try:
                                    blob = zlib.decompress(comp[1:])
                                except zlib.error:
                                    pass
                        decoded = _decode_embedded_marker_bytes(blob)
                        if decoded is not None:
                            return decoded, inspect_png(raw)
            except PNGError:
                pass
            raise exc

    if raw.startswith(b"PK\x03\x04"):
        from src.codebase_bundler import BundlerError, bundle_codebase, read_zip_to_files

        try:
            files = read_zip_to_files(raw)
        except BundlerError as exc:
            raise PNGError(str(exc)) from exc

        for name, content in files.items():
            if name.lower().endswith((".png", ".jpg", ".jpeg", ".webp", ".gif")):
                try:
                    return extract_any_container(content)
                except PNGError:
                    continue
        for name, content in files.items():
            if name.lower().endswith(("_standalone.html", ".html", ".htm")):
                text = content.decode("utf-8", errors="replace")
                decoded = _decode_embedded_marker_bytes(content) or text
                return decoded, _synthetic_inspect("ZIP Bundle", len(raw), decoded)
        try:
            bundled = bundle_codebase(files)
            return bundled.html, _synthetic_inspect("ZIP Vault", len(raw), bundled.html)
        except BundlerError as exc:
            raise PNGError(str(exc)) from exc

    fmt = detect_non_png_format(raw)
    if fmt == "JPEG":
        extracted = _extract_from_jpeg(raw)
        if extracted is not None:
            return extracted
        raise PNGError(
            "This file is a JPEG image with no hidden payload inside. "
            "Messaging apps (like WhatsApp or Instagram) convert PNGs sent as normal photos into JPEG and strip hidden chunks. "
            "Ask the sender to send the original .png or .zip as a Document / File."
        )
    if fmt == "WebP":
        extracted = _extract_from_webp(raw)
        if extracted is not None:
            return extracted
        raise PNGError(
            "This file is a WebP image with no hidden payload inside. "
            "Messaging or gallery conversion stripped hidden metadata chunks. Send the original .png or .zip as a Document / File."
        )
    if fmt == "GIF":
        decoded = _decode_embedded_marker_bytes(raw)
        if decoded is not None:
            return decoded, _synthetic_inspect("GIF Container", len(raw), decoded)
        raise PNGError("This GIF image contains no PixLocket payload.")
    if fmt in {"HEIC", "AVIF", "ISO-BMFF"}:
        decoded = _decode_embedded_marker_bytes(raw)
        if decoded is not None:
            return decoded, _synthetic_inspect(f"{fmt} Container", len(raw), decoded)
        raise PNGError(
            f"This file is a {fmt} phone photo with no hidden payload inside. "
            "Ask the sender to send the original .png or .zip as a Document / File."
        )

    head = raw[:4096].decode("utf-8", errors="ignore").lstrip().lower()
    if head.startswith(("<!doctype html", "<html")) or POLYGLOT_MARKER_START.lower() in head:
        decoded = _decode_embedded_marker_bytes(raw) or raw.decode("utf-8", errors="replace")
        return decoded, _synthetic_inspect("HTML File", len(raw), decoded)

    raise PNGError("Not a recognized PixLocket PNG, ZIP bundle, HTML, or metadata-bearing image file.")
