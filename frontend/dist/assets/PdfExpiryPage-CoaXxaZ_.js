import{c as x,r as i,j as e,X as P,C as B,D as L}from"./index-TiP4PK60.js";/**
 * @license lucide-react v0.511.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const A=[["circle",{cx:"12",cy:"12",r:"10",key:"1mglay"}],["polyline",{points:"12 6 12 12 16.5 12",key:"1aq6pp"}]],D=x("clock-3",A);/**
 * @license lucide-react v0.511.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const R=[["path",{d:"M12 13v8",key:"1l5pq0"}],["path",{d:"M4 14.899A7 7 0 1 1 15.71 8h1.79a4.5 4.5 0 0 1 2.5 8.242",key:"1pljnt"}],["path",{d:"m8 17 4-4 4 4",key:"1quai1"}]],I=x("cloud-upload",R);/**
 * @license lucide-react v0.511.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const U=[["path",{d:"M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z",key:"1rqfz7"}],["path",{d:"M14 2v4a2 2 0 0 0 2 2h4",key:"tnqrlb"}],["path",{d:"M10 9H8",key:"b1mrlr"}],["path",{d:"M16 13H8",key:"t4e002"}],["path",{d:"M16 17H8",key:"z1uh3a"}]],E=x("file-text",U);/**
 * @license lucide-react v0.511.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const O=[["circle",{cx:"12",cy:"12",r:"10",key:"1mglay"}],["path",{d:"M12 2a14.5 14.5 0 0 0 0 20 14.5 14.5 0 0 0 0-20",key:"13o1zl"}],["path",{d:"M2 12h20",key:"9i4pu4"}]],z=x("globe",O);/**
 * @license lucide-react v0.511.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const H=[["path",{d:"M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z",key:"oel41y"}],["path",{d:"M12 8v4",key:"1got3b"}],["path",{d:"M12 16h.01",key:"1drbdi"}]],$=x("shield-alert",H),_=10*1024*1024,G=[{value:1,label:"1 minute (quick test)"},{value:60,label:"1 hour"},{value:1440,label:"1 day"},{value:4320,label:"3 days"},{value:10080,label:"7 days"},{value:43200,label:"30 days"}];function q(n){return n.replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;").replace(/'/g,"&#39;")}function J(n){return JSON.stringify(n).replace(/</g,"\\u003c").replace(/>/g,"\\u003e").replace(/&/g,"\\u0026").replace(/\u2028/g,"\\u2028").replace(/\u2029/g,"\\u2029")}async function X(n){const a=new Uint8Array(await n.arrayBuffer());if(a.length<5||String.fromCharCode(...a.slice(0,5))!=="%PDF-")throw new Error("Selected file is not a valid PDF document.");const d=[],c=32768;for(let o=0;o<a.length;o+=c)d.push(String.fromCharCode(...a.subarray(o,o+c)));return btoa(d.join(""))}function V(n,a,d){const c=Math.floor(Date.now()/1e3)*1e3+d*60*1e3,o=new Date(c).toISOString(),l=q(a||"document.pdf"),b=J({filename:a||"document.pdf",expiresAtMs:c,expiresIso:o});return{html:`<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>${l} — PixLocket Timed PDF</title>
<style>
  * { box-sizing: border-box; }
  html, body { margin: 0; height: 100%; background: #0d0a0c; color: #fff6ea; font-family: system-ui, -apple-system, sans-serif; }
  .bar { height: 50px; padding: 0 18px; display: flex; align-items: center; justify-content: space-between; gap: 12px; background: #161116; border-bottom: 1px solid rgba(255, 178, 77, 0.25); }
  .brand { font-size: 13px; font-weight: 700; letter-spacing: 0.04em; color: #ffb24d; white-space: nowrap; }
  .meta { font-size: 13px; color: #d8c4b4; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .timer { font-family: ui-monospace, monospace; font-size: 13px; font-weight: 600; padding: 5px 10px; border: 1px solid rgba(255, 178, 77, 0.4); background: rgba(234, 88, 12, 0.14); color: #ffb24d; white-space: nowrap; }
  #stage { height: calc(100vh - 50px); width: 100%; display: flex; align-items: center; justify-content: center; }
  iframe { width: 100%; height: 100%; border: 0; background: #1d1a1d; }
  .expired-card { max-width: 480px; margin: 24px; padding: 28px; border-radius: 16px; border: 1px solid rgba(234, 88, 12, 0.45); background: #161116; text-align: center; }
  .expired-card h1 { margin: 0 0 10px; font-size: 24px; color: #ffb24d; }
  .expired-card p { margin: 8px 0; font-size: 14px; line-height: 1.55; color: #d8c4b4; }
</style>
</head>
<body>
<header class="bar">
  <span class="brand">PIXLOCKET · TIMED READER</span>
  <span id="doc-name" class="meta"></span>
  <span id="countdown" class="timer">Checking deadline…</span>
</header>
<main id="stage"></main>
<script id="pdf-meta" type="application/json">${b}<\/script>
<script id="pdf-payload" type="text/plain">${n}<\/script>
<script>
(function () {
  var meta = JSON.parse(document.getElementById('pdf-meta').textContent);
  var payloadEl = document.getElementById('pdf-payload');
  var stage = document.getElementById('stage');
  var timerEl = document.getElementById('countdown');
  document.getElementById('doc-name').textContent = meta.filename;
  var blobUrl = null;
  var tickId = null;

  function showExpired() {
    if (tickId !== null) {
      clearInterval(tickId);
      tickId = null;
    }
    if (blobUrl) {
      try { URL.revokeObjectURL(blobUrl); } catch (e) {}
      blobUrl = null;
    }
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
  }

  function fmtLeft(ms) {
    var s = Math.max(0, Math.ceil(ms / 1000));
    var h = Math.floor(s / 3600);
    var m = Math.floor((s % 3600) / 60);
    var sec = s % 60;
    return (h > 0 ? String(h).padStart(2, '0') + ':' : '') + String(m).padStart(2, '0') + ':' + String(sec).padStart(2, '0');
  }

  if (Date.now() >= meta.expiresAtMs) {
    showExpired();
    return;
  }

  var bin = atob(payloadEl.textContent.trim());
  var bytes = new Uint8Array(bin.length);
  for (var i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
  blobUrl = URL.createObjectURL(new Blob([bytes], { type: 'application/pdf' }));
  var frame = document.createElement('iframe');
  frame.title = meta.filename;
  frame.src = blobUrl;
  stage.appendChild(frame);

  function updateClock() {
    var rem = meta.expiresAtMs - Date.now();
    if (rem <= 0) {
      showExpired();
      return;
    }
    timerEl.textContent = 'EXPIRES IN ' + fmtLeft(rem);
  }
  updateClock();
  tickId = setInterval(updateClock, 500);
})();
<\/script>
</body>
</html>`,expiresIso:o}}function Y(){const n=i.useRef(null),[a,d]=i.useState(null),[c,o]=i.useState(!1),[l,b]=i.useState("browser"),[h,M]=i.useState(4320),[u,j]=i.useState(!1),[s,N]=i.useState(!1),[k,g]=i.useState(""),[C,y]=i.useState(""),[p,w]=i.useState(null);function f(){w(null),y(""),g("")}function v(t){if(f(),j(!1),d(null),!!t){if(!t.name.toLowerCase().endsWith(".pdf")||t.size>_||!t.size){g("Choose a non-empty PDF file no larger than 10 MB.");return}d(t)}}async function S(){var t;if(!(!a||!u||s)){f(),N(!0);try{if(l==="browser"){const r=await X(a),{html:m,expiresIso:F}=V(r,a.name,h);y(F),w({blob:new Blob([m],{type:"text/html;charset=utf-8"}),ext:"html"})}else{const r=await fetch("/api/pdf-expiry?minutes="+h,{method:"POST",headers:{"Content-Type":"application/pdf"},body:a,cache:"no-store"});if(!r.ok){const m=await r.json().catch(()=>null);throw new Error(typeof(m==null?void 0:m.detail)=="string"?m.detail:"PDF generation failed.")}if(!((t=r.headers.get("content-type"))!=null&&t.startsWith("application/pdf")))throw new Error("The server did not return a PDF.");y(r.headers.get("X-PixLocket-Expires-At")||""),w({blob:await r.blob(),ext:"pdf"})}}catch(r){g(r instanceof Error?r.message:"Generation failed.")}finally{N(!1)}}}function T(){if(!p||!a)return;const t=URL.createObjectURL(p.blob),r=document.createElement("a");r.href=t,r.download=a.name.replace(/\.pdf$/i,"")+(p.ext==="html"?"-timed.html":"-expiring.pdf"),document.body.appendChild(r),r.click(),r.remove(),window.setTimeout(()=>URL.revokeObjectURL(t),1e3)}return e.jsx("section",{className:"dusk-dark-stage min-h-[78vh] px-5 py-12 text-[#fff6ea] sm:px-8 sm:py-20",children:e.jsxs("div",{className:"mx-auto max-w-[1120px]",children:[e.jsxs("div",{className:"mb-10 max-w-2xl",children:[e.jsxs("div",{className:"inline-flex items-center gap-2 border border-[#ffb24d]/25 bg-[#ffb24d]/10 px-3 py-1 font-mono text-[11px] uppercase tracking-[0.2em] text-[#ffb24d]",children:[e.jsx(D,{className:"h-3.5 w-3.5"}),e.jsx("span",{children:"PixLocket · Experimental Document Lab"})]}),e.jsx("h1",{className:"font-display mt-5 text-4xl font-bold tracking-tight text-[#fff8ee] sm:text-6xl",children:"Time-limited PDFs."}),e.jsx("p",{className:"mt-4 text-base leading-relaxed text-[#d8c4b4]",children:"Set an expiry timer on PDFs up to 10 MB. Choose the Browser Timed HTML edition for Chrome, Edge, Firefox, or Brave, or export an OCG-layered PDF for Adobe Acrobat Reader desktop."})]}),e.jsxs("div",{className:"mb-6 rounded-2xl border border-[#ffb24d]/40 bg-[#ffb24d]/[0.07] p-5",children:[e.jsx("h2",{className:"font-display text-xl font-bold text-[#fff8ee]",children:"Hosted first-open expiry"}),e.jsx("p",{className:"mt-2 text-sm text-[#d8c4b4]",children:"Share a normal PDF access ticket or link. The server starts the countdown automatically when the recipient opens the reading link, preserves it across reopening and denies new pages after expiry. Internet and a configured persistent server required."}),e.jsx("a",{href:"/api/timed-reader",className:"mt-4 inline-flex rounded-lg border border-[#ffb24d] px-4 py-2 text-sm font-semibold text-[#ffb24d]",children:"Open hosted timed reader →"})]}),e.jsxs("div",{className:"grid gap-6 lg:grid-cols-[1.2fr_1fr]",children:[e.jsxs("div",{className:"glass-dark-card rounded-2xl p-6 sm:p-7",children:[e.jsxs("div",{className:"flex flex-wrap items-center justify-between gap-2 border-b border-white/10 pb-4",children:[e.jsxs("h2",{className:"font-display flex items-center gap-2.5 text-xl font-bold text-[#fff8ee]",children:[e.jsx(E,{className:"h-5 w-5 shrink-0 text-[#ffb24d]"})," Configure Expiring PDF"]}),e.jsxs("span",{className:"shrink-0 font-mono text-[11px] uppercase tracking-[0.16em] text-[#a79586]",children:["Max 10 MB · ",l==="browser"?"Any pages":"500 pp max"]})]}),e.jsx("label",{className:"mt-6 block text-xs font-semibold uppercase tracking-[0.16em] text-[#d8c4b4]",htmlFor:"pdf-source",children:"1. Source PDF (up to 10 MB)"}),e.jsxs("div",{onDragOver:t=>{t.preventDefault(),s||o(!0)},onDragLeave:()=>o(!1),onDrop:t=>{var r;t.preventDefault(),o(!1),s||v(((r=t.dataTransfer.files)==null?void 0:r[0])??null)},className:`relative mt-2.5 rounded-xl border border-dashed p-5 transition-colors ${c?"border-[#ffb24d] bg-[#ffb24d]/10":"border-white/20 bg-[#130f13]/70 hover:border-[#ffb24d]/45"}`,children:[e.jsx("input",{ref:n,id:"pdf-source",className:"sr-only",type:"file",accept:".pdf,application/pdf",disabled:s,onChange:t=>{var r;return v(((r=t.target.files)==null?void 0:r[0])??null)}}),a?e.jsxs("div",{className:"flex items-center justify-between gap-3",children:[e.jsxs("div",{className:"min-w-0",children:[e.jsx("p",{className:"truncate text-sm font-semibold text-[#fff8ee]",children:a.name}),e.jsxs("p",{className:"font-mono mt-0.5 text-xs text-[#ffb24d]",children:[a.size/1024/1024>=1?`${(a.size/1024/1024).toFixed(2)} MB`:`${(a.size/1024).toFixed(1)} KB`," · Ready"]})]}),e.jsxs("div",{className:"flex shrink-0 items-center gap-2",children:[e.jsx("button",{type:"button",disabled:s,onClick:()=>{var t;return(t=n.current)==null?void 0:t.click()},className:"rounded-lg border border-white/15 bg-white/5 px-3 py-1.5 text-xs font-medium text-[#d8c4b4] hover:border-white/30 hover:text-white",children:"Replace"}),e.jsx("button",{type:"button",disabled:s,"aria-label":"Clear selected PDF",onClick:()=>v(null),className:"inline-flex h-8 w-8 items-center justify-center rounded-lg border border-white/15 bg-white/5 text-[#d8c4b4] hover:border-white/30 hover:text-white",children:e.jsx(P,{className:"h-4 w-4"})})]})]}):e.jsxs("button",{type:"button",disabled:s,onClick:()=>{var t;return(t=n.current)==null?void 0:t.click()},className:"flex w-full cursor-pointer flex-col items-center justify-center gap-2 py-3 text-center",children:[e.jsx("div",{className:"flex h-11 w-11 items-center justify-center rounded-xl border border-[#ffb24d]/30 bg-[#ea580c]/15 text-[#ffb24d]",children:e.jsx(I,{className:"h-5 w-5"})}),e.jsxs("p",{className:"text-sm font-medium text-[#fff6ea]",children:["Drop a PDF here or ",e.jsx("span",{className:"text-[#ffb24d] underline decoration-[#ffb24d]/50 underline-offset-4",children:"browse files"})]}),e.jsx("p",{className:"font-mono text-[11px] text-[#9b897b]",children:"Up to 10 MB · Browser HTML runs offline client-side"})]})]}),e.jsx("span",{className:"mt-6 block text-xs font-semibold uppercase tracking-[0.16em] text-[#d8c4b4]",children:"2. Target Viewer Mode"}),e.jsxs("div",{className:"mt-2.5 grid gap-2.5 sm:grid-cols-2",children:[e.jsxs("button",{type:"button",disabled:s,onClick:()=>{b("browser"),f()},className:`rounded-xl border p-3.5 text-left transition ${l==="browser"?"border-[#ffb24d] bg-[#ffb24d]/12 text-[#fff8ee]":"border-white/15 bg-[#130f13]/70 text-[#d8c4b4] hover:border-white/30"}`,children:[e.jsxs("div",{className:"flex items-center gap-2 text-sm font-semibold",children:[e.jsx(z,{className:"h-4 w-4 text-[#ffb24d]"}),e.jsx("span",{children:"Browser Timed (.html)"})]}),e.jsx("p",{className:"mt-1 text-xs text-[#b5a395]",children:"Works in Chrome, Edge, Firefox, Brave. Live countdown + auto-lock on reopen."})]}),e.jsxs("button",{type:"button",disabled:s,onClick:()=>{b("acrobat"),f()},className:`rounded-xl border p-3.5 text-left transition ${l==="acrobat"?"border-[#ffb24d] bg-[#ffb24d]/12 text-[#fff8ee]":"border-white/15 bg-[#130f13]/70 text-[#d8c4b4] hover:border-white/30"}`,children:[e.jsxs("div",{className:"flex items-center gap-2 text-sm font-semibold",children:[e.jsx(E,{className:"h-4 w-4 text-[#ffb24d]"}),e.jsx("span",{children:"Acrobat OCG (.pdf)"})]}),e.jsx("p",{className:"mt-1 text-xs text-[#b5a395]",children:"PDF-native layer + JS. Requires Adobe Acrobat Reader desktop."})]})]}),e.jsx("label",{htmlFor:"pdf-duration",className:"mt-6 block text-xs font-semibold uppercase tracking-[0.16em] text-[#d8c4b4]",children:"3. Document Lifespan (UTC)"}),e.jsx("select",{id:"pdf-duration",disabled:s,value:h,onChange:t=>{M(Number(t.target.value)),f()},className:"mt-2.5 w-full rounded-xl border border-white/15 bg-[#130f13] px-3.5 py-3 text-sm text-[#fff6ea] focus:border-[#ffb24d] focus:outline-none",children:G.map(t=>e.jsx("option",{value:t.value,children:t.label},t.value))}),e.jsxs("label",{className:"mt-6 flex cursor-pointer items-start gap-3 rounded-xl border border-white/10 bg-white/[0.02] p-3.5 text-xs leading-relaxed text-[#d8c4b4]",children:[e.jsx("input",{type:"checkbox",className:"mt-0.5 h-4 w-4 shrink-0 accent-[#ea580c]",checked:u,disabled:s,onChange:t=>j(t.target.checked)}),e.jsxs("span",{children:["I understand this is an experimental visibility control, not encryption or DRM.",l==="acrobat"?" A notice cover page is prepended, and links or navigation metadata are omitted.":" Inspecting the HTML source or altering the system clock can reveal the embedded PDF."]})]}),e.jsx("button",{type:"button",disabled:!a||!u||s,onClick:S,className:"chamfer-a mt-6 flex w-full cursor-pointer items-center justify-center gap-2 bg-gradient-to-r from-[#ea580c] via-[#f59e0b] to-[#ffb24d] px-5 py-3.5 text-sm font-bold text-[#140d0a] shadow-lg transition hover:brightness-105 disabled:cursor-not-allowed disabled:opacity-40",children:s?"Preparing time-limited output…":l==="browser"?"Generate browser timed HTML":"Generate time-limited PDF"}),k&&e.jsx("p",{role:"alert",className:"mt-4 rounded-xl border border-red-400/30 bg-red-950/35 px-4 py-3 text-sm text-red-200",children:k}),p&&e.jsxs("div",{role:"status",className:"mt-5 rounded-xl border border-[#ffb24d]/40 bg-[#ffb24d]/[0.07] p-4",children:[e.jsx("div",{className:"flex items-start justify-between gap-3",children:e.jsxs("div",{children:[e.jsxs("p",{className:"flex items-center gap-1.5 text-sm font-semibold text-[#fff8ee]",children:[e.jsx(B,{className:"h-4 w-4 text-[#ffb24d]"}),p.ext==="html"?"Your browser timed file is ready":"Your time-limited PDF is ready"]}),C&&e.jsxs("p",{className:"font-mono mt-1 text-xs text-[#d8c4b4]",children:["Expires ",new Date(C).toLocaleString()," (local time)"]})]})}),e.jsxs("button",{type:"button",onClick:T,className:"chamfer-sm mt-4 flex w-full cursor-pointer items-center justify-center gap-2 border border-[#ffb24d]/60 bg-[#171214] px-4 py-2.5 text-sm font-semibold text-[#ffb24d] hover:bg-[#ffb24d]/10",children:[e.jsx(L,{className:"h-4 w-4"}),p.ext==="html"?"Download timed HTML (open in any browser)":"Download expiring PDF"]})]})]}),e.jsxs("div",{className:"space-y-6",children:[e.jsxs("div",{className:"glass-dark-card rounded-2xl p-6",children:[e.jsxs("h2",{className:"font-display flex items-center gap-2 text-lg font-bold text-[#fff8ee]",children:[e.jsx(D,{className:"h-5 w-5 text-[#ffb24d]"})," How both modes work"]}),e.jsxs("p",{className:"mt-3 text-sm leading-relaxed text-[#d8c4b4]",children:[e.jsx("strong",{className:"text-[#fff8ee]",children:"Browser Timed (.html):"})," Built 100% locally in your browser up to 10 MB. Displays the PDF natively with a live countdown banner until the UTC deadline, then destroys the blob view and shows a locked notice immediately on reopen."]}),e.jsxs("p",{className:"mt-3 text-sm leading-relaxed text-[#d8c4b4]",children:[e.jsx("strong",{className:"text-[#fff8ee]",children:"Acrobat OCG (.pdf):"})," Prepends a cover notice and puts static pages inside an Optional Content Group (",e.jsx("code",{className:"text-[#ffb24d]",children:"/BaseState /OFF"}),") toggled at open time by Adobe Acrobat JavaScript."]}),e.jsx("p",{className:"font-mono mt-4 rounded-lg border border-white/10 bg-[#130f13] px-3 py-2 text-xs text-[#d8c4b4]",children:"No Adobe Acrobat? Use Browser Timed (.html) for Chrome, Edge, Firefox, or Brave."})]}),e.jsxs("div",{className:"rounded-2xl border border-[#ea580c]/35 bg-[#ea580c]/[0.07] p-6",children:[e.jsxs("h2",{className:"font-display flex items-center gap-2 text-lg font-bold text-[#ffb24d]",children:[e.jsx($,{className:"h-5 w-5"})," Important limitations"]}),e.jsxs("p",{className:"mt-3 text-sm leading-relaxed text-[#d8c4b4]",children:["Raw ",e.jsx("code",{className:"text-[#ffb24d]",children:".pdf"})," files opened directly in browser PDF viewers do not run Acrobat ",e.jsx("code",{className:"text-[#ffb24d]",children:"doc.getOCGs()"})," scripts. Neither mode is cryptographic DRM: system clock edits, DevTools/source inspection, layer panels, or raw byte extraction can defeat offline expiry."]}),e.jsx("p",{className:"mt-3 text-sm leading-relaxed text-[#d8c4b4]",children:"Browser Timed (.html) stays 100% client-side; Acrobat OCG (.pdf) uploads to the PixLocket server (local server allows 10 MB; hosted Vercel serverless caps HTTP payloads around 4.5 MB). Do not use either mode for secrets."})]})]})]})]})})}export{Y as PdfExpiryPage};
