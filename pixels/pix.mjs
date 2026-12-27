// A screen made of browsers. One OS-level browser per pixel, each with its own page.
// node pix.mjs blood|chrome COLSxROWS frames.json OUTDIR [live]
import {spawn,execSync} from 'node:child_process'; import http from 'node:http'; import fs from 'node:fs'; import WebSocket,{WebSocketServer} from 'ws'
const [,,eng,dim,ff,OUT]=process.argv,[CO,RO]=dim.split('x').map(Number),N=CO*RO,R='/data/home/r/',sleep=ms=>new Promise(r=>setTimeout(r,ms)); fs.mkdirSync(OUT,{recursive:true})
const F=JSON.parse(fs.readFileSync(ff)), html=fs.readFileSync('/data/home/pixel.html')
const web=http.createServer((q,r)=>{r.writeHead(200,{'content-type':'text/html'});r.end(html)}).listen(8098,'127.0.0.1',4096)
const S=[],ack=[],rgb=Array.from({length:17},(_,i)=>{const m=(a,c)=>Math.round(a+(c-a)*i/16);return `rgb(${m(150,246)}, ${m(8,244)}, ${m(20,238)})`})
new WebSocketServer({server:web,perMessageDeflate:false,backlog:4096}).on('connection',w=>{let i=-1;w.on('message',m=>{m=m.toString();if(m.startsWith('hi')){i=+m.slice(2)-1;S[i]=w}else{const f=ack[i];ack[i]=null;f&&f(m)}});w.on('close',()=>{S[i]=null;deaths++});w.on('error',()=>{})})
// send browser i its shade; resolves when the page answers with the colour it now shows
const paint=(i,v)=>new Promise((a,b)=>{if(!S[i])return b(Error('gone'));const g=Math.round(v/255*16);ack[i]=c=>c==rgb[g]?a(v):b(Error('wrong colour '+c));S[i].send(Buffer.from([g]))})
const mem=()=>parseInt(fs.readFileSync('/proc/meminfo','utf8').match(/MemAvailable:\s+(\d+)/)[1])/1024|0
let deaths=0; const log=o=>{const s=JSON.stringify(o);console.log(s);fs.appendFileSync(OUT+'/log.jsonl',s+'\n')}
async function launch(i){ const p=20000+i,d='/tmp/many/'+p; fs.mkdirSync(d,{recursive:true})
 const a=eng=='blood'?[R+'blood-browser','serve','--cdp','--port',p]:[R+'chrome-headless-shell-linux64/chrome-headless-shell','--no-sandbox','--disable-gpu','--disable-dev-shm-usage','--no-first-run','--disable-extensions','--user-data-dir='+d,'--remote-debugging-port='+p]
 const k=spawn('choom',['-n','500','--',...a.map(String)],{stdio:'ignore',detached:true}); k.on('exit',()=>deaths++)
 let ws; for(let t=0;;t++){ try{ const j=await (await fetch(`http://127.0.0.1:${p}/json/version`)).json(); ws=new WebSocket(j.webSocketDebuggerUrl.replace('localhost','127.0.0.1'),{perMessageDeflate:false}); await new Promise((a,b)=>{ws.on('open',a);ws.on('error',b)}); break}catch(e){ if(t>400)throw Error('launch '+i); await sleep(30)} }
 const w=new Map(); let n=0; ws.on('message',m=>{m=JSON.parse(m);const f=w.get(m.id);if(f){w.delete(m.id);m.error?f[1](Error(m.error.message)):f[0](m.result)}}); ws.on('error',()=>{})
 const send=(method,params={},sessionId)=>new Promise((a,b)=>{const id=++n;w.set(id,[a,b]);ws.send(JSON.stringify({id,method,params,sessionId}))})
 const {targetId}=await send('Target.createTarget',{url:'about:blank'}); const {sessionId:s}=await send('Target.attachToTarget',{targetId,flatten:true})
 await send('Emulation.setDeviceMetricsOverride',{width:96,height:96,deviceScaleFactor:1,mobile:false},s); await send('Page.navigate',{url:`http://127.0.0.1:8098/?${i+1}`},s)
 const ev=async x=>{const r=await send('Runtime.evaluate',{expression:x,returnByValue:true},s); if(r.exceptionDetails)throw Error(r.exceptionDetails.text); return r.result.value}
 for(let t=0;t<400;t++){ if(S[i])break; if(t==399)throw Error('page '+i+' never connected'); await sleep(25)}
 return {ev,gc:()=>send('HeapProfiler.collectGarbage',{},s),hi:()=>send('Emulation.setDeviceMetricsOverride',{width:96,height:96,deviceScaleFactor:8,mobile:false},s),shot:()=>send('Page.captureScreenshot',{format:'png'},s),pid:k.pid} }
const B=[]; const m0=mem(),t0=Date.now(); let next=0,stop='';
await Promise.all(Array.from({length:8},async()=>{while(next<N&&!stop){ if(mem()<512){stop='under 512 MB free';break} const i=next++; try{B[i]=await launch(i)}catch(e){stop=e.message} if(i%100==0)console.log(i,mem()) }}))
const up=B.filter(Boolean).length; log({eng,dim,up,of:N,stop,mem_start:m0,mem:mem(),launch_s:(Date.now()-t0)/1000,deaths})
const cap=(p,ms=10000)=>Promise.race([p,sleep(ms).then(()=>{throw Error('no answer in 10 s')})]); let lost=0
log({top_level_processes:+execSync(eng=='blood'?'pgrep -fc "[b]lood-browser serve --cdp" || true':'pgrep -fc "[r]emote-debugging-port=2.*" || true').toString()})
const all=(f)=>Promise.all(B.map((b,i)=>b&&f(b,i))), tm=async f=>{const s=performance.now();await f();return performance.now()-s}
// live: FPS frames a second for the whole of frames.json. A frame counts as late when any browser answers after the next one is due.
if(process.env.FPS){ const dt=1000/process.env.FPS,T=[]; let late=0,bad=0; const z=performance.now(); for(let k=0;k<F.length;k++){ const due=z+k*dt,w=due-performance.now(); if(w>0)await sleep(w); const s=performance.now(); await all((b,i)=>cap(paint(i,F[k][i])).catch(()=>bad++)); T.push(performance.now()-s); if(performance.now()>due+dt)late++; if(k%400==0)console.log('live',k,T.at(-1)|0,mem()) }
 T.sort((a,b)=>a-b); log({live_fps:+process.env.FPS,frames:F.length,repaints:F.length*up,seconds:+((performance.now()-z)/1000).toFixed(1),late,bad,ms_p50:T[T.length>>1]|0,ms_p99:T[T.length*.99|0]|0,mem:mem(),deaths}) }
const KS=(process.env.SHOTS||'').split(';').filter(Boolean).flatMap(r=>{const [a,b]=r.split(',').map(Number);return Array.from({length:b-a},(_,i)=>a+i)}),st=[]; for(const k of KS){ st.push(await tm(async()=>{ const fd=fs.openSync(`${OUT}/${String(k).padStart(4,'0')}.bin`,'w'); await all(async(b,i)=>{ try{ const v=await cap(paint(i,F[k][i])); if(process.env.NOSHOT)return; const {data}=await cap(b.shot()); const buf=Buffer.from(data,'base64'),h=Buffer.alloc(8); h.writeUInt32LE(i,0);h.writeUInt32LE(buf.length,4); fs.writeSync(fd,Buffer.concat([h,buf])) }catch(e){ B[i]=null; lost++; log({lost_pixel:i,frame:k,why:e.message}) } }); fs.closeSync(fd) })); if(process.env.GC&&k%+process.env.GC==+process.env.GC-1)await all(b=>cap(b.gc()).catch(e=>log({gc_fail:e.message}))); if(k%20==0)console.log('frame',k,st.at(-1)|0,mem()) }
st.sort((a,b)=>a-b); log({shot_frames:KS.length,shots:KS.length*up,update_and_shot_ms_p50:st[st.length>>1]|0,mem_end:mem(),lost,deaths,total_s:(Date.now()-t0)/1000})
if(process.env.HI){ const [a,z]=process.env.HI.split(',').map(Number), cx=CO>>1, cy=RO>>1; fs.mkdirSync(OUT+'/hi',{recursive:true}); const ids=[]; for(let y=cy-3;y<=cy+3;y++)for(let x=cx-4;x<=cx+4;x++)ids.push(y*CO+x)
 for(const i of ids)await B[i].hi(); for(let k=a;k<z;k++)await Promise.all(ids.map(async i=>{await paint(i,F[k][i]); fs.writeFileSync(`${OUT}/hi/${k}_${i}.png`,Buffer.from((await B[i].shot()).data,'base64'))})); log({hi:ids.length*(z-a)}) }
try{execSync('pkill -9 -f "[c]hrome-headless|[b]lood-browser serve"')}catch{} process.exit(0)
