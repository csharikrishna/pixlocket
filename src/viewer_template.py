"""Standalone offline HTML viewer that unlocks any PixLocket PNG without renaming."""

from __future__ import annotations

_VIEWER_HTML = r"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>PixLocket Offline Photo Unlocker</title>
  <style>
    * { box-sizing: border-box; }
    body {
      margin: 0; min-height: 100vh; display: grid; place-items: center; padding: 20px;
      background-color: #0d0a0c;
      background-image:
        radial-gradient(52rem 28rem at 82% 16%, rgba(234, 88, 12, 0.20), transparent 62%),
        radial-gradient(42rem 24rem at 14% 88%, rgba(245, 158, 11, 0.14), transparent 64%);
      color: #fff6ea;
      font-family: ui-sans-serif, system-ui, -apple-system, "Segoe UI", sans-serif;
    }
    .card {
      width: min(100%, 580px);
      background: linear-gradient(155deg, rgba(28, 21, 26, 0.94), rgba(16, 12, 15, 0.92));
      border: 1px solid rgba(255, 240, 220, 0.14);
      border-radius: 24px; padding: 30px; text-align: center;
      box-shadow: inset 0 1px 0 rgba(255, 246, 234, 0.08), 0 28px 64px rgba(0, 0, 0, 0.65);
    }
    .badge {
      display: inline-flex; align-items: center; gap: 8px;
      padding: 5px 13px; border-radius: 999px;
      background: rgba(234, 88, 12, 0.14); border: 1px solid rgba(245, 158, 11, 0.35);
      color: #ffb24d; font: 700 11px ui-monospace, monospace;
      letter-spacing: .08em; text-transform: uppercase;
    }
    h1 { margin: 14px 0 8px; font-size: 28px; letter-spacing: -0.03em; color: #fff6ea; }
    p { margin: 0 0 22px; color: #ecd8c6; font-size: 14px; line-height: 1.6; }
    .drop {
      display: grid; place-items: center; min-height: 190px; padding: 24px;
      border: 1.5px dashed rgba(255, 246, 234, 0.22); border-radius: 18px;
      background: rgba(13, 10, 12, 0.72);
      cursor: pointer; transition: .22s ease;
    }
    .drop:hover, .drop.over {
      border-color: #f59e0b; background: rgba(234, 88, 12, 0.12);
      box-shadow: 0 0 40px rgba(234, 88, 12, 0.18);
    }
    .drop strong { display: block; font-size: 16px; margin-bottom: 6px; color: #fff6ea; }
    .drop span { font-size: 12px; color: #cbb6a6; }
    .pill {
      display: inline-block; margin-top: 14px; padding: 10px 22px; border-radius: 999px;
      background: linear-gradient(90deg, #ea580c, #f59e0b); color: #fff;
      font-size: 12px; font-weight: 700;
    }
    .err { margin-top: 14px; font: 12px ui-monospace, monospace; color: #fca5a5; min-height: 18px; }
    .shutter-wrap { display: none; }
    .shutter-wrap.ready { display: block; }
    .shutter-stage {
      position: relative; height: 320px; border-radius: 18px; overflow: hidden;
      border: 1px solid rgba(255, 246, 234, 0.16); background: #0d0a0c;
    }
    .door {
      position: absolute; top: 0; bottom: 0; width: 50%; overflow: hidden;
      background: #0d0a0c; transition: transform .65s cubic-bezier(0.76, 0, 0.24, 1);
    }
    .door.left { left: 0; border-right: 1px solid rgba(245, 158, 11, 0.35); }
    .door.right { right: 0; border-left: 1px solid rgba(245, 158, 11, 0.35); }
    .door img { width: 200%; max-width: none; height: 100%; object-fit: cover; opacity: .7; }
    .door.right img { transform: translateX(-50%); }
    .shutter-stage.open .door.left { transform: translateX(-104%); }
    .shutter-stage.open .door.right { transform: translateX(104%); }
    .dial-overlay {
      position: absolute; inset: 0; display: grid; place-items: center;
      background: rgba(13, 10, 12, 0.42); backdrop-filter: blur(3px);
      transition: opacity .28s ease;
    }
    .shutter-stage.open .dial-overlay { opacity: 0; pointer-events: none; }
    .unlock-btn {
      display: inline-flex; align-items: center; gap: 10px;
      border: 1px solid rgba(255, 178, 77, 0.65); border-radius: 999px;
      background: linear-gradient(135deg, #ea580c, #f59e0b); color: #fff;
      padding: 14px 28px; font-size: 14px; font-weight: 700; cursor: pointer;
      box-shadow: 0 0 36px rgba(234, 88, 12, 0.5); transition: transform .25s ease;
    }
    .unlock-btn:hover { transform: scale(1.04); }
    .unlock-btn svg { transition: transform .35s cubic-bezier(0.34, 1.56, 0.64, 1); }
    .shutter-stage.turning .unlock-btn svg { transform: rotate(90deg) scale(1.15); }
    .skip-link {
      margin-top: 12px; background: none; border: 0; color: #cbb6a6;
      font: 12px ui-monospace, monospace; cursor: pointer; text-decoration: underline;
    }
  </style>
</head>
<body>
  <main class="card">
    <span class="badge">PixLocket Offline Unlocker</span>
    <h1 id="heading">Drop the photo to unlock</h1>
    <p id="subtext">No renaming needed. Drop any PixLocket <strong>.png</strong>, <strong>.html.png</strong>, <strong>.jpg</strong>, or <strong>.webp</strong> file here to reveal the interactive page inside — 100% offline.</p>
    <label class="drop" id="drop">
      <input id="fileInput" type="file" hidden />
      <div>
        <strong>Choose or drop a PixLocket photo</strong>
        <span>Accepts .png, .html.png, .jpg, .webp, or .html PixLocket files</span>
        <div><span class="pill">Browse Photo File</span></div>
      </div>
    </label>
    <div class="shutter-wrap" id="shutterWrap">
      <div class="shutter-stage" id="shutterStage">
        <div class="door left"><img id="imgLeft" alt="" /></div>
        <div class="door right"><img id="imgRight" alt="" /></div>
        <div class="dial-overlay">
          <button type="button" class="unlock-btn" id="unlockBtn">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="m15.5 7.5 2.3 2.3a1 1 0 0 0 1.4 0l2.1-2.1a1 1 0 0 0 0-1.4L19 4"/><path d="m21 2-9.6 9.6"/><circle cx="7.5" cy="15.5" r="5.5"/></svg>
            <span>Turn Key &amp; Unlock Photo</span>
          </button>
        </div>
      </div>
      <button type="button" class="skip-link" id="resetBtn">Choose a different photo</button>
    </div>
    <div class="err" id="err"></div>
  </main>
<script>
(() => {
  const drop = document.getElementById('drop');
  const input = document.getElementById('fileInput');
  const errEl = document.getElementById('err');
  const shutterWrap = document.getElementById('shutterWrap');
  const shutterStage = document.getElementById('shutterStage');
  const unlockBtn = document.getElementById('unlockBtn');
  const resetBtn = document.getElementById('resetBtn');
  const imgLeft = document.getElementById('imgLeft');
  const imgRight = document.getElementById('imgRight');
  const heading = document.getElementById('heading');
  let pendingHtml = null;

  const dec = new TextDecoder('utf-8');

  function detectNonPngFormat(bytes) {
    if (bytes.length >= 3 && bytes[0] === 0xFF && bytes[1] === 0xD8 && bytes[2] === 0xFF) return 'JPEG';
    if (bytes.length >= 12 && bytes[0] === 0x52 && bytes[1] === 0x49 && bytes[2] === 0x46 && bytes[3] === 0x46 && bytes[8] === 0x57 && bytes[9] === 0x45 && bytes[10] === 0x42 && bytes[11] === 0x50) return 'WebP';
    if (bytes.length >= 12 && bytes[4] === 0x66 && bytes[5] === 0x74 && bytes[6] === 0x79 && bytes[7] === 0x70) return 'HEIC/AVIF';
    if (bytes.length >= 4 && bytes[0] === 0x47 && bytes[1] === 0x49 && bytes[2] === 0x46 && bytes[3] === 0x38) return 'GIF';
    return null;
  }

  function decodeMarkerText(text) {
    const m = text.match(/<!--PL:HTML:B64-->\*\/.*?var b="([A-Za-z0-9+/=]+)";.*?\/\*<!--\/PL:HTML:B64-->/s);
    if (m) {
      const bin = atob(m[1]);
      const u = new Uint8Array(bin.length);
      for (let i = 0; i < bin.length; i++) u[i] = bin.charCodeAt(i);
      return dec.decode(u);
    }
    for (const prefix of ['PixLocket HTML:', 'PolyglotLab HTML:']) {
      const idx = text.indexOf(prefix);
      if (idx >= 0) {
        const candidate = text.slice(idx + prefix.length).trim();
        if (candidate) return candidate;
      }
    }
    return null;
  }

  async function inflateZlibBytes(compressed) {
    if (typeof DecompressionStream !== 'function') {
      throw new Error('This browser lacks DecompressionStream support for compressed containers. Use /unlock instead.');
    }
    const ds = new DecompressionStream('deflate');
    const writer = ds.writable.getWriter();
    writer.write(compressed);
    writer.close();
    const out = await new Response(ds.readable).arrayBuffer();
    return dec.decode(new Uint8Array(out));
  }

  async function extractFromJpegBytes(bytes) {
    const view = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength);
    let pos = 2;
    const plktzParts = new Map();
    let plktzTotal = 0;
    const candidates = [];

    while (pos + 2 <= bytes.length) {
      if (bytes[pos] !== 0xFF) break;
      while (pos < bytes.length && bytes[pos] === 0xFF) pos++;
      if (pos >= bytes.length) break;
      const marker = bytes[pos++];
      if (marker === 0xD9) {
        if (pos < bytes.length) candidates.push(bytes.subarray(pos));
        break;
      }
      if (marker === 0x00 || (marker >= 0xD0 && marker <= 0xD7)) continue;
      if (pos + 2 > bytes.length) break;
      const segLen = view.getUint16(pos, false);
      if (segLen < 2 || pos + segLen > bytes.length) break;
      const segData = bytes.subarray(pos + 2, pos + segLen);
      if (
        marker === 0xEF &&
        segData.length >= 9 &&
        segData[0] === 0x50 && segData[1] === 0x4C && segData[2] === 0x4B && segData[3] === 0x54 && segData[4] === 0x5A
      ) {
        const segView = new DataView(segData.buffer, segData.byteOffset, segData.byteLength);
        const idx = segView.getUint16(5, false);
        const total = segView.getUint16(7, false);
        plktzParts.set(idx, segData.subarray(9));
        plktzTotal = Math.max(plktzTotal, total);
      } else if (marker === 0xFE || (marker >= 0xE0 && marker <= 0xEF)) {
        candidates.push(segData);
      }
      if (marker === 0xDA) {
        for (let k = pos + segLen; k + 1 < bytes.length; k++) {
          if (bytes[k] === 0xFF && bytes[k + 1] === 0xD9) {
            if (k + 2 < bytes.length) candidates.push(bytes.subarray(k + 2));
            break;
          }
        }
        break;
      }
      pos += segLen;
    }

    if (plktzTotal > 0 && plktzParts.size === plktzTotal) {
      let totalLen = 0;
      for (let i = 0; i < plktzTotal; i++) totalLen += plktzParts.get(i).length;
      const combined = new Uint8Array(totalLen);
      let cursor = 0;
      for (let i = 0; i < plktzTotal; i++) {
        const chunk = plktzParts.get(i);
        combined.set(chunk, cursor);
        cursor += chunk.length;
      }
      return await inflateZlibBytes(combined);
    }

    for (const blob of candidates) {
      const hit = decodeMarkerText(dec.decode(blob));
      if (hit) return hit;
    }
    throw new Error(
      'This file is a JPEG image with no hidden PixLocket payload inside. ' +
      'Messaging apps like WhatsApp convert normal Photo uploads to JPEG and erase the hidden app. ' +
      'Ask the sender to attach the .png or .zip as a Document / File (not Gallery/Photo).'
    );
  }

  async function extractFromWebpBytes(bytes) {
    const view = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength);
    let pos = 12;
    while (pos + 8 <= bytes.length) {
      const fourcc = String.fromCharCode(bytes[pos], bytes[pos+1], bytes[pos+2], bytes[pos+3]);
      const chunkLen = view.getUint32(pos + 4, true);
      const dataStart = pos + 8;
      const dataEnd = Math.min(bytes.length, dataStart + chunkLen);
      const payload = bytes.subarray(dataStart, dataEnd);
      if (
        fourcc === 'PLKT' &&
        payload.length >= 5 &&
        payload[0] === 0x50 && payload[1] === 0x4C && payload[2] === 0x4B && payload[3] === 0x54 && payload[4] === 0x5A
      ) {
        return await inflateZlibBytes(payload.subarray(5));
      }
      if (fourcc !== 'VP8 ' && fourcc !== 'VP8L' && fourcc !== 'VP8X') {
        const hit = decodeMarkerText(dec.decode(payload));
        if (hit) return hit;
      }
      pos = dataStart + chunkLen + (chunkLen & 1);
    }
    throw new Error(
      'This WebP image contains no PixLocket payload. ' +
      'Ask the sender to share the original .png, .webp, or .zip as a Document / File.'
    );
  }

  async function extractFromAnyBytes(buffer) {
    const bytes = new Uint8Array(buffer);
    const sig = [0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A];
    let isPng = bytes.length >= 8;
    for (let i = 0; i < 8 && isPng; i++) {
      if (bytes[i] !== sig[i]) isPng = false;
    }
    if (!isPng) {
      const fmt = detectNonPngFormat(bytes);
      if (fmt === 'JPEG') return await extractFromJpegBytes(bytes);
      if (fmt === 'WebP') return await extractFromWebpBytes(bytes);
      if (fmt) {
        throw new Error(
          'This file is a ' + fmt + ' image with no PixLocket payload inside. ' +
          'Ask the sender to attach the original .png or .zip as a Document / File.'
        );
      }
      const head = dec.decode(bytes.subarray(0, 4096)).trimStart().toLowerCase();
      if (head.startsWith('<!doctype html') || head.startsWith('<html') || head.includes('<!--pl:html:b64-->')) {
        const full = dec.decode(bytes);
        return decodeMarkerText(full) || full;
      }
      throw new Error('Not a valid PixLocket PNG, JPEG, WebP, or HTML file.');
    }

    const view = new DataView(buffer);
    let offset = 8;
    while (offset + 12 <= bytes.length) {
      const len = view.getUint32(offset, false);
      const type = String.fromCharCode(bytes[offset+4], bytes[offset+5], bytes[offset+6], bytes[offset+7]);
      const dataStart = offset + 8;
      const dataEnd = dataStart + len;
      if (dataEnd + 4 > bytes.length) throw new Error('Corrupted or truncated PNG chunk.');
      if (type === 'iTXt') {
        const chunk = bytes.subarray(dataStart, dataEnd);
        const nul1 = chunk.indexOf(0);
        if (nul1 > 0) {
          const kw = String.fromCharCode(...chunk.subarray(0, nul1));
          if (kw === 'PixLocket HTML' || kw === 'PolyglotLab HTML') {
            let p = nul1 + 3;
            const nul2 = chunk.indexOf(0, p);
            if (nul2 < 0) throw new Error('Malformed iTXt header.');
            p = nul2 + 1;
            const nul3 = chunk.indexOf(0, p);
            if (nul3 < 0) throw new Error('Malformed iTXt header.');
            const rawText = dec.decode(chunk.subarray(nul3 + 1));
            return decodeMarkerText(rawText) || rawText;
          }
        }
      }
      offset = dataEnd + 4;
      if (type === 'IEND') break;
    }
    throw new Error(
      'No PixLocket hidden page found in this PNG. If shared via messaging compression or re-saved, metadata chunks were stripped—ask the sender to send as a Document / File or .zip.'
    );
  }

  async function openFile(file) {
    if (!file) return;
    errEl.textContent = '';
    try {
      pendingHtml = await extractFromAnyBytes(await file.arrayBuffer());
      const url = URL.createObjectURL(file);
      imgLeft.src = url;
      imgRight.src = url;
      drop.style.display = 'none';
      shutterWrap.classList.add('ready');
      heading.textContent = 'Locket Verified: ' + file.name;
    } catch (e) {
      errEl.textContent = e && e.message ? e.message : 'Could not unlock this file.';
    }
  }

  unlockBtn.addEventListener('click', () => {
    if (!pendingHtml) return;
    shutterStage.classList.add('turning');
    setTimeout(() => shutterStage.classList.add('open'), 240);
    setTimeout(() => {
      document.open();
      document.write(pendingHtml);
      document.close();
    }, 820);
  });

  resetBtn.addEventListener('click', () => {
    pendingHtml = null;
    shutterStage.classList.remove('turning', 'open');
    shutterWrap.classList.remove('ready');
    drop.style.display = 'grid';
    heading.textContent = 'Drop the photo to unlock';
    errEl.textContent = '';
  });

  input.addEventListener('change', e => openFile(e.target.files && e.target.files[0]));
  ['dragenter', 'dragover'].forEach(ev => drop.addEventListener(ev, e => { e.preventDefault(); drop.classList.add('over'); }));
  ['dragleave', 'drop'].forEach(ev => drop.addEventListener(ev, e => { e.preventDefault(); drop.classList.remove('over'); }));
  drop.addEventListener('drop', e => openFile(e.dataTransfer && e.dataTransfer.files && e.dataTransfer.files[0]));
})();
</script>
</body>
</html>
"""


def generate_offline_viewer_html() -> str:
    """Return the self-contained offline PNG-to-HTML unlocker page."""
    return _VIEWER_HTML
