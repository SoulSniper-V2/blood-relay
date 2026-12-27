// How many live browsers fit on one machine? node many.mjs blood|chrome procs|tabs PAGE STEP MAX
// Rule, fixed before the first run: every STEP browsers, all of them must run a script that changes their page and
// answer within 5 s. Less than 512 MB of free memory also ends it, because past that the whole machine freezes. The first dead browser, failed launch or late answer ends the run; the score is the last full pass.
import {spawn,execSync} from 'node:child_process'; import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import WebSocket from 'ws'
const [,,eng,mode,page,STEP,MAX]=process.argv, root=process.env.ROOT, R='/data/home/r/', kids=[]; let dead=null, port=20000
const srv=http.createServer((q,r)=>{let p=path.join(root,decodeURIComponent(q.url.split('?')[0])); if(p.endsWith('/'))p+='index.html'; fs.readFile(p,(e,b)=>{r.writeHead(e?404:200,{'content-type':({'.html':'text/html','.js':'text/javascript','.css':'text/css','.json':'application/json','.svg':'image/svg+xml','.jpg':'image/jpeg','.png':'image/png','.webp':'image/webp'})[path.extname(p)]||'application/octet-stream'});r.end(b||'')})}).listen(8099)
const url='http://127.0.0.1:8099/'+page, sleep=ms=>new Promise(r=>setTimeout(r,ms))
const lim=(p,ms,w)=>Promise.race([p,sleep(ms).then(()=>{throw Error(w+' over '+ms+' ms')})])
class C{ constructor(ws){this.ws=ws;this.n=0;this.w=new Map();ws.on('message',m=>{m=JSON.parse(m);const f=this.w.get(m.id);if(f){this.w.delete(m.id);m.error?f[1](Error(m.error.message)):f[0](m.result)}});ws.on('close',()=>{dead??='connection closed'});ws.on('error',()=>{})}
 send(method,params={},sessionId){return new Promise((a,b)=>{const id=++this.n;this.w.set(id,[a,b]);this.ws.send(JSON.stringify({id,method,params,sessionId}))})} }
async function launch(){ const p=port++, d='/tmp/many/'+p; fs.mkdirSync(d,{recursive:true})
 const a=eng=='blood'?[R+'blood-browser','serve','--cdp','--port',p]:[R+'chrome-headless-shell-linux64/chrome-headless-shell','--no-sandbox','--disable-gpu','--disable-dev-shm-usage','--no-first-run','--disable-extensions','--user-data-dir='+d,'--remote-debugging-port='+p]
 const k=spawn('choom',['-n','500','--',...a.map(String)],{stdio:'ignore',detached:true}); kids.push(k); k.on('exit',c=>{dead??='browser process exited '+c})
 for(let i=0;i<600;i++){ try{ const j=await (await fetch(`http://127.0.0.1:${p}/json/version`)).json(); const ws=new WebSocket(j.webSocketDebuggerUrl.replace('localhost','127.0.0.1'),{perMessageDeflate:false}); await new Promise((a,b)=>{ws.on('open',a);ws.on('error',b)}); return new C(ws)}catch(e){ if(dead)throw Error(dead); await sleep(25)} } throw Error('launch over 15 s') }
async function open(c){ const {browserContextId}=await c.send('Target.createBrowserContext'); const {targetId}=await c.send('Target.createTarget',{url,browserContextId}); const {sessionId}=await c.send('Target.attachToTarget',{targetId,flatten:true}); const t={c,s:sessionId}
 const ev=async(x)=>{const r=await c.send('Runtime.evaluate',{expression:x,returnByValue:true},sessionId); if(r.exceptionDetails)throw Error(r.exceptionDetails.exception?.description||r.exceptionDetails.text); return r.result.value}; t.ev=ev
 for(let i=0;i<400;i++){ if(await ev(READY))break; if(i==399)throw Error('page not ready'); await sleep(25)}
 await ev(`window.__n=0;window.__t=0;setInterval(()=>window.__t++,1000);document.body.insertAdjacentHTML('beforeend','<p id=zz>0</p>');1`); return t }
const READY=process.env.READY||`document.readyState=='complete'&&document.body.innerText.length>50`
const mem=()=>{const m=Object.fromEntries(fs.readFileSync('/proc/meminfo','utf8').split('\n').filter(Boolean).map(l=>[l.split(':')[0],parseInt(l.split(':')[1])]));return Math.round(m.MemAvailable/1024)}
const T=[]; let ok=0,why='reached max',rows=[],m0=mem(),t0=Date.now(),k=0
async function check(){ k++; const lat=[]; let i=0; const go=async()=>{while(i<T.length){const t=T[i++],s=performance.now(); const v=await lim(t.ev(`(()=>{const e=document.getElementById('zz');e.textContent=++window.__n;return +e.textContent})()`),5000,'answer'); if(v!=k-t.k0)throw Error('wrong answer '+v); lat.push(performance.now()-s)}}
 await Promise.all(Array.from({length:32},go)); lat.sort((a,b)=>a-b); return lat }
try{ let one=mode=='tabs'?await lim(launch(),15000,'launch'):null
 for(let n=1;n<=+MAX;n++){ const c=one||await lim(launch(),15000,'launch'); const t=await lim(open(c),20000,'open'); t.k0=k; T.push(t); if(dead)throw Error(dead)
  if(n%5==0&&mem()<512)throw Error('under 512 MB free')
  if(n%+STEP==0){ const l=await check(); if(dead)throw Error(dead); ok=n; const r={n,avail:mem(),p50:+l[l.length>>1].toFixed(1),max:+l.at(-1).toFixed(1),s:+((Date.now()-t0)/1000).toFixed(1)}; rows.push(r); fs.appendFileSync('/data/home/live.log',JSON.stringify(r)+'\n'); if(rows.length%5==0||n==+STEP)console.error(JSON.stringify(r)) } }
}catch(e){why=e.message}
const out={eng,mode,page,ok,failed_at:T.length+1,why,mem_start:m0,mem_last:rows.at(-1)?.avail,mib_each:ok?+((m0-rows.at(-1).avail)/ok).toFixed(1):null,secs:+((Date.now()-t0)/1000).toFixed(1),host:execSync('hostname').toString().trim(),rows}
fs.appendFileSync('/data/home/many.jsonl',JSON.stringify(out)+'\n'); delete out.rows; console.log(JSON.stringify(out)); execSync('pkill -9 -f "[c]hrome-headless|[b]lood-browser serve" || true'); process.exit(0)
