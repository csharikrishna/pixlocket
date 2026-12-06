"""Fixed same-origin viewer, no recipient-side PDF scripting."""
HTML = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>PixLocket | Hosted timed reader</title><meta name="referrer" content="no-referrer">
<style>
*{box-sizing:border-box}body{margin:0;background:#0d0a0c;color:#fff6ea;font:16px system-ui,sans-serif}
header{padding:16px 5%;border-bottom:1px solid #514039;color:#ffb24d;font-weight:700;display:flex;justify-content:space-between;gap:15px}
a{color:#ffb24d}main{max-width:900px;margin:35px auto;padding:0 20px}section{border:1px solid #514039;border-radius:16px;background:#161116;padding:24px;margin-bottom:18px}
h1{font-size:clamp(26px,5vw,44px);line-height:1.15;margin:0 0 16px}p{color:#d8c4b4;line-height:1.55}
label{display:block;margin-top:16px}input,button{font:inherit;border:1px solid #765840;border-radius:8px;padding:12px;background:#130f13;color:#fff6ea}
input{width:100%;margin-top:6px}button{cursor:pointer;background:#ffb24d;color:#171214;font-weight:650;margin:12px 4px 0 0}button:disabled{opacity:.4;cursor:default}
#pageImage{width:100%;height:auto;display:block;margin:16px auto;background:white}
#clock{font-variant-numeric:tabular-nums;color:#ffb24d}#message{min-height:24px;color:#ffb24d;overflow-wrap:anywhere}
#share{overflow-wrap:anywhere}[hidden]{display:none!important}nav{display:flex;align-items:center;justify-content:center;gap:12px;flex-wrap:wrap}
body.reader-mode{background:#525659}
body.reader-mode header{position:sticky;top:0;z-index:2;background:#323639;border:0;color:#f3f4f6;padding:10px 20px;font-size:14px;align-items:center}
body.reader-mode header a{color:#f3f4f6;text-decoration:none;pointer-events:auto}
body.reader-mode main{max-width:none;margin:0;padding:0}
body.reader-mode #viewer{background:transparent;border:0;border-radius:0;padding:0;margin:0}
body.reader-mode #heading{font-size:16px;margin:0;font-weight:600}
body.reader-mode #details{font-size:12px;margin:0;color:#d1d5db}
body.reader-mode .reader-notice{padding:8px 20px;background:#323639;color:#fff}
body.reader-mode nav{position:sticky;top:44px;z-index:1;background:#323639;padding:5px 12px;gap:12px}
body.reader-mode nav button{background:#44484c;color:white;border:1px solid #73777a;margin:0;padding:5px 12px;font-size:13px}
body.reader-mode #paper{width:min(94%,820px);aspect-ratio:var(--paper-ratio, 0.7727);margin:20px auto;background:white;box-shadow:0 2px 8px #2226;overflow:hidden}
body.reader-mode #pageImage{width:100%;height:auto;margin:0}
body.reader-mode #message{padding:0 20px;text-align:center;color:white;font-size:13px}
body.reader-mode #clock{color:#f3f4f6}
@media(max-width:500px){body.reader-mode header{padding:8px 12px}body.reader-mode nav{top:38px}}
</style><script defer src="/api/timed-reader/script.js"></script></head>
<body><header><a href="/pdf-expiry">pixlocket / Document lab</a><span id="clock"></span></header>
<main><section id="creator" hidden><h1>Hosted timed PDF</h1><p>Send a PDF access ticket or link. The timer begins automatically when the document link is opened in a visible browser tab. All copies share one deadline. The original PDF is never sent to the reader.</p>
<form id="form"><label>PDF (10 MB, 200 pages maximum)<input id="file" type="file" accept=".pdf,application/pdf" required></label>
<label>Minutes from first start (1–43200)<input id="minutes" type="number" min="1" max="43200" step="1" value="2" required></label>
<label>Server creator key<input id="key" type="password" minlength="32" autocomplete="off" required></label>
<p>Pages are rasterized on your configured server. Only upload documents you have permission to share. Screenshots and previously captured images cannot be revoked.</p>
<button id="createBtn" type="submit">Create access ticket</button></form>
<div id="share" hidden><p>Share the direct reading link for one-click access. Tell the recipient it is time-limited; opening the link starts the timer. The PDF ticket is optional.</p><a id="link" rel="noreferrer"></a><button id="copyLink" type="button">Copy reading link</button><p><a id="download" download="pixlocket-access.pdf">Download PDF ticket</a></p></div></section>
<section id="viewer" hidden><div class="reader-notice"><h1 id="heading">Time-limited document</h1><p id="details">Opening this reader starts the viewing window.</p></div>
<div id="pages"><nav><button id="prev" disabled aria-label="Previous page">Previous</button><span id="position">—</span><button id="next" disabled aria-label="Next page">Next</button></nav><div id="paper" aria-label="Document page"><img id="pageImage" alt="Document page" hidden></div></div></section>
<p id="message" role="status" aria-live="polite"></p></main></body></html>"""

JS = """'use strict';
const $ = id => document.getElementById(id);
const token = location.hash.slice(1), base = '/api/timed-reader';
let pageCount=0,index=0,deadline=null,anchor=0,mono=0,pageUrl=null,ticketUrl=null,generation=0,timer=null,polling=null,busy=false,stopped=false,refreshing=false;
function message(s){$('message').textContent=s;}
async function api(path,data){
 const r=await fetch(base+path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({token,...data}),cache:'no-store',signal:AbortSignal.timeout(7000)});
 if(!r.ok){const b=await r.json().catch(()=>({}));throw Object.assign(new Error(typeof b.detail==='string'?b.detail:'Request failed.'),{status:r.status});}return r;
}
function remaining(){return deadline===null?Infinity:deadline-anchor-(performance.now()-mono);}
function clearPage(){generation++;$('pageImage').hidden=true;$('pageImage').removeAttribute('src');if(pageUrl)URL.revokeObjectURL(pageUrl);pageUrl=null;}
function stop(text){stopped=true;clearPage();clearInterval(timer);clearInterval(polling);$('prev').disabled=$('next').disabled=true;$('clock').textContent='Expired';$('heading').textContent='Time-limited document';$('details').textContent=text+'. Contact the sender for renewed access.';message('');}
function error(e){if(e.status===410||e.status===404)stop('Document expired or unavailable');else{clearPage();message(e.message||'Connection lost. Try refreshing.');}}
function clock(){if(stopped)return;const ms=remaining();if(ms<=0){stop('Document expired');return;}if(deadline===null)return;const s=Math.ceil(ms/1000);$('clock').textContent=Math.floor(s/3600)+':'+String(Math.floor(s/60)%60).padStart(2,'0')+':'+String(s%60).padStart(2,'0');}
async function showPage(i){
 if(stopped||busy||deadline===null||document.hidden||!navigator.onLine||i<0||i>=pageCount||remaining()<=0)return;
 busy=true;clearPage();const seq=generation;$('prev').disabled=$('next').disabled=true;
 try{const r=await api('/page',{index:i}),blob=await r.blob();if(stopped||seq!==generation||remaining()<=0)return;pageUrl=URL.createObjectURL(blob);$('pageImage').src=pageUrl;$('pageImage').hidden=false;index=i;$('position').textContent='Page '+(i+1)+' / '+pageCount;message('');}
 catch(e){error(e);}finally{busy=false;$('prev').disabled=stopped||index<=0;$('next').disabled=stopped||index>=pageCount-1;}
}
async function refresh(){
 if(stopped||refreshing||document.hidden||document.prerendering||!navigator.onLine)return;
 refreshing=true;const sent=performance.now();
 try{
  // Start only in a visible reader. GETs, status checks and prerenders do not activate tickets.
  const s=await(await api(deadline===null?'/start':'/status',{})).json();if(stopped)return;
  deadline=s.expires_at;anchor=s.server_now+(performance.now()-sent);mono=performance.now();pageCount=s.pages;
  $('details').textContent='Time-limited access • closes automatically when the viewing window ends.';
  $('position').textContent='Page '+(index+1)+' / '+pageCount;clock();
  if(!stopped&&!document.hidden&&deadline!==null&&!$('pageImage').getAttribute('src'))await showPage(index);
 }catch(e){error(e);}finally{refreshing=false;}
}
if(token){
 document.body.classList.add('reader-mode');
 $('viewer').hidden=false;
 $('pageImage').addEventListener('load',()=>{const img=$('pageImage');if(!stopped&&img.naturalHeight) $('paper').style.setProperty('--paper-ratio',String(img.naturalWidth/img.naturalHeight));});
 $('prev').onclick=()=>showPage(index-1);$('next').onclick=()=>showPage(index+1);
 document.addEventListener('keydown',e=>{if(e.target.matches('button,input,a'))return;if(e.key==='ArrowRight')showPage(index+1);if(e.key==='ArrowLeft')showPage(index-1);});
 timer=setInterval(clock,150);polling=setInterval(refresh,3000);
 document.addEventListener('visibilitychange',()=>{clearPage();if(!document.hidden){clock();refresh();}});
 document.addEventListener('prerenderingchange',refresh);
 window.addEventListener('pagehide',clearPage);
 window.addEventListener('pageshow',()=>{clock();refresh();});
 window.addEventListener('offline',()=>{clearPage();message('Internet connection required.');});
 window.addEventListener('online',refresh);refresh();
}else{
 $('copyLink').onclick=async()=>{try{await navigator.clipboard.writeText($('link').href);message('Reading link copied.');}catch(e){message('Copy the displayed link manually.');}};
 $('creator').hidden=false;
 $('form').onsubmit=async e=>{
  e.preventDefault();$('createBtn').disabled=true;$('share').hidden=true;message('Rendering document…');
  try{const file=$('file').files[0];if(!file||file.size>10*1024*1024)throw new Error('Select a PDF of 10 MB or less.');
  const r=await fetch(base+'/create?minutes='+encodeURIComponent($('minutes').value),{method:'POST',headers:{'Content-Type':'application/pdf','Authorization':'Bearer '+$('key').value},body:file,cache:'no-store'});
  const data=await r.json();if(!r.ok)throw new Error(typeof data.detail==='string'?data.detail:'Creation failed.');
  if(ticketUrl)URL.revokeObjectURL(ticketUrl);const bytes=Uint8Array.from(atob(data.ticket_base64),c=>c.charCodeAt(0));ticketUrl=URL.createObjectURL(new Blob([bytes],{type:'application/pdf'}));
  $('link').href=data.url;$('link').textContent=data.url;$('download').href=ticketUrl;$('share').hidden=false;message('Access ticket created. Timer not started.');$('key').value='';
  }catch(e){message(e.message);}finally{$('createBtn').disabled=false;}
 };
}
"""
