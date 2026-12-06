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
</style><script defer src="/api/timed-reader/script.js"></script></head>
<body><header><a href="/pdf-expiry">pixlocket / Document lab</a><span id="clock"></span></header>
<main><section id="creator" hidden><h1>Hosted timed PDF</h1><p>Send a PDF access ticket or link. The timer begins when someone explicitly starts reading. All copies share one deadline. The original PDF is never sent to the reader.</p>
<form id="form"><label>PDF (5 MB, 50 pages maximum)<input id="file" type="file" accept=".pdf,application/pdf" required></label>
<label>Minutes from first start (1–43200)<input id="minutes" type="number" min="1" max="43200" step="1" value="2" required></label>
<label>Server creator key<input id="key" type="password" minlength="32" autocomplete="off" required></label>
<p>Pages are rasterized on your configured server. Only upload documents you have permission to share. Screenshots and previously captured images cannot be revoked.</p>
<button id="createBtn" type="submit">Create access ticket</button></form>
<div id="share" hidden><p>Share this link or download a normal PDF ticket:</p><a id="link" rel="noreferrer"></a><p><a id="download" download="pixlocket-access.pdf">Download PDF ticket</a></p></div></section>
<section id="viewer" hidden><h1 id="heading">Time-limited document</h1><p id="details"></p><button id="start" hidden>Start reading</button>
<div id="pages" hidden><nav><button id="prev">Previous</button><span id="position"></span><button id="next">Next</button></nav><img id="pageImage" alt="Document page" hidden></div></section>
<p id="message" role="status" aria-live="polite"></p></main></body></html>"""

JS = """'use strict';
const $ = id => document.getElementById(id);
const token = location.hash.slice(1), base = '/api/timed-reader';
let pageCount=0,index=0,deadline=null,anchor=0,mono=0,pageUrl=null,ticketUrl=null,generation=0,timer=null,polling=null,busy=false,stopped=false,refreshing=false;
function message(s){$('message').textContent=s;}
async function api(path,data){
 const r=await fetch(base+path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({token,...data}),cache:'no-store'});
 if(!r.ok){const b=await r.json().catch(()=>({}));throw Object.assign(new Error(typeof b.detail==='string'?b.detail:'Request failed.'),{status:r.status});}return r;
}
function remaining(){return deadline===null?Infinity:deadline-anchor-(performance.now()-mono);}
function clearPage(){generation++;$('pageImage').hidden=true;$('pageImage').removeAttribute('src');if(pageUrl)URL.revokeObjectURL(pageUrl);pageUrl=null;}
function stop(text){stopped=true;clearPage();clearInterval(timer);clearInterval(polling);$('pages').hidden=true;$('start').hidden=true;$('clock').textContent='LOCKED';$('heading').textContent=text;$('details').textContent='Contact the sender if you need access.';message('');}
function error(e){if(e.status===410||e.status===404)stop('Document expired or unavailable');else{clearPage();message(e.message||'Connection lost. Try refreshing.');}}
function clock(){if(stopped)return;const ms=remaining();if(ms<=0){stop('Document expired');return;}if(deadline===null)return;const s=Math.ceil(ms/1000);$('clock').textContent=Math.floor(s/3600)+':'+String(Math.floor(s/60)%60).padStart(2,'0')+':'+String(s%60).padStart(2,'0');}
async function showPage(i){
 if(stopped||busy||deadline===null||i<0||i>=pageCount||remaining()<=0)return;
 busy=true;clearPage();const seq=generation;$('prev').disabled=$('next').disabled=true;
 try{const r=await api('/page',{index:i}),blob=await r.blob();if(stopped||seq!==generation||remaining()<=0)return;pageUrl=URL.createObjectURL(blob);$('pageImage').src=pageUrl;$('pageImage').hidden=false;index=i;$('position').textContent='Page '+(i+1)+' / '+pageCount;message('');}
 catch(e){error(e);}finally{busy=false;$('prev').disabled=index<=0;$('next').disabled=index>=pageCount-1;}
}
async function refresh(start=false){
 if(stopped||refreshing)return;refreshing=true;const sent=performance.now();
 try{const s=await(await api(start?'/start':'/status',{})).json();if(stopped)return;
 deadline=s.expires_at;anchor=s.server_now+(performance.now()-sent);mono=performance.now();pageCount=s.pages;
 $('details').textContent=deadline===null?'Starting begins your '+(s.duration_ms/60000)+' minute viewing window. Closing the browser does not pause it.':'Access ends at the server-controlled deadline.';
 $('start').hidden=deadline!==null;$('pages').hidden=deadline===null;clock();
 if(!stopped&&deadline!==null&&!$('pageImage').getAttribute('src'))await showPage(index);
 }catch(e){error(e);}finally{refreshing=false;}
}
if(token){
 $('viewer').hidden=false;
 $('start').onclick=async()=>{$('start').disabled=true;await refresh(true);$('start').disabled=false;};
 $('prev').onclick=()=>showPage(index-1);$('next').onclick=()=>showPage(index+1);
 timer=setInterval(clock,250);polling=setInterval(()=>refresh(),5000);
 document.addEventListener('visibilitychange',()=>{if(!document.hidden){clearPage();clock();refresh();}});
 window.addEventListener('pageshow',()=>refresh());window.addEventListener('offline',()=>{clearPage();message('Internet connection required.');});refresh();
}else{
 $('creator').hidden=false;
 $('form').onsubmit=async e=>{
  e.preventDefault();$('createBtn').disabled=true;$('share').hidden=true;message('Rendering document…');
  try{const file=$('file').files[0];if(!file||file.size>5*1024*1024)throw new Error('Select a PDF of 5 MB or less.');
  const r=await fetch(base+'/create?minutes='+encodeURIComponent($('minutes').value),{method:'POST',headers:{'Content-Type':'application/pdf','Authorization':'Bearer '+$('key').value},body:file,cache:'no-store'});
  const data=await r.json();if(!r.ok)throw new Error(typeof data.detail==='string'?data.detail:'Creation failed.');
  if(ticketUrl)URL.revokeObjectURL(ticketUrl);const bytes=Uint8Array.from(atob(data.ticket_base64),c=>c.charCodeAt(0));ticketUrl=URL.createObjectURL(new Blob([bytes],{type:'application/pdf'}));
  $('link').href=data.url;$('link').textContent=data.url;$('download').href=ticketUrl;$('share').hidden=false;message('Access ticket created. Timer not started.');$('key').value='';
  }catch(e){message(e.message);}finally{$('createBtn').disabled=false;}
 };
}
"""
