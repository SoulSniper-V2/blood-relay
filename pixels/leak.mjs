import {spawn,execSync} from 'node:child_process'; import WebSocket from 'ws'; import http from 'node:http'; import fs from 'node:fs'
const sleep=ms=>new Promise(r=>setTimeout(r,ms)), html=fs.readFileSync('/data/home/pixel.html'); http.createServer((q,r)=>{r.setHeader('content-type','text/html');r.end(html)}).listen(8097)
const rss=pid=>{const kids=execSync(`ps -eo pid,ppid,rss --no-headers`).toString().trim().split('\n').map(l=>l.trim().split(/\s+/).map(Number)); let S=new Set([pid]),go=1; while(go){go=0;for(const [p,q] of kids)if(S.has(q)&&!S.has(p)){S.add(p);go=1}} return kids.filter(k=>S.has(k[0])).map(k=>k[2])}
async function one(name,f,port){ const k=spawn('/data/home/r/blood-browser',['serve','--cdp','--port',port],{stdio:'ignore'}); await sleep(400); const j=await (await fetch(`http://127.0.0.1:${port}/json/version`)).json(); const ws=new WebSocket(j.webSocketDebuggerUrl,{perMessageDeflate:false}); await new Promise(r=>ws.on('open',r)); const w=new Map(); let n=0; ws.on('message',m=>{m=JSON.parse(m); const g=w.get(m.id); if(g){w.delete(m.id);g(m.result||m.error)}}); const send=(method,params={},sessionId)=>new Promise(a=>{const id=++n;w.set(id,a);ws.send(JSON.stringify({id,method,params,sessionId}))})
 const {targetId}=await send('Target.createTarget',{url:'http://127.0.0.1:8097/?1'}); const {sessionId:s}=await send('Target.attachToTarget',{targetId,flatten:true}); await sleep(500); const ev=(x,p={})=>send('Runtime.evaluate',{expression:x,returnByValue:true,...p},s); await ev('px(1)'); await sleep(11000); const a=rss(k.pid); await f(ev,s,send); await send('HeapProfiler.collectGarbage',{},s); await sleep(300); const b=rss(k.pid); console.log(name,'KB before',a.join('+'),'after',b.join('+'),'per step',((b.reduce((x,y)=>x+y)-a.reduce((x,y)=>x+y))/5000).toFixed(2)); k.kill('SIGKILL') }
const L=n=>async g=>{for(let i=0;i<5000;i++)await g(i)}
await Promise.all([
 one('eval 1',async ev=>{for(let i=0;i<5000;i++)await ev('1')},9301),
 one('eval px same text',async ev=>{for(let i=0;i<5000;i++)await ev('px(9)')},9302),
 one('eval px varying',async ev=>{for(let i=0;i<5000;i++)await ev(`px(${i%256})`)},9303),
 one('page timer px varying',async ev=>ev('new Promise(r=>{let i=0;const t=()=>{px(i%256);++i<5000?setTimeout(t,0):r(1)};t()})',{awaitPromise:true}),9304),
 one('page loop, class only',async ev=>{await ev(`document.head.insertAdjacentHTML('beforeend','<style>'+Array.from({length:17},(_,i)=>'.g'+i+'{background:rgb('+i*15+',0,0)}').join('')+'</style>');1`); await ev('new Promise(r=>{let i=0;const t=()=>{document.body.className="g"+i%17;++i<5000?setTimeout(t,0):r(1)};t()})',{awaitPromise:true})},9305),
 one('screenshot only',async(ev,s,send)=>{for(let i=0;i<5000;i++)await send('Page.captureScreenshot',{format:'png'},s)},9306)])
process.exit(0)
