import subprocess,re,os,random,json,time,shutil,sys
shard=int(sys.argv[1]); N=5; H='/data/home'; W=H+'/ws'; os.environ['PATH']=H+'/.blood/bin:'+os.environ['PATH']
def sh(c,**k): return subprocess.run(c,shell=True,capture_output=True,text=True,cwd=W,**k)
def run(db,env=''):
    s=time.time(); r=sh(f'{env} blood test --json --db {db}'); t=time.time()-s
    try: d=json.loads(r.stdout,strict=False)
    except Exception: return dict(err=(r.stdout+r.stderr)[-300:],t=t)
    ch=d['choices']; bad=lambda c:(c.get('refusal') or (not c['cached'] and (c.get('observation') or {}).get('stop')!='Complete'))
    return dict(t=round(t,2),n=len(ch),ran=sum(not c['cached'] for c in ch),cached=sum(c['cached'] for c in ch),fail=sorted(c['name'] for c in ch if bad(c)),refused=sum(bool(c.get('refusal')) for c in ch),names=[c['name'] for c in ch if not c['cached']],tiers={c['name']:c['tier'] for c in ch})
base=H+'/db0'; b=run(base); w=run(base); always=set(w['names'])
out=open(H+'/mut.jsonl','w'); emit=lambda o:(out.write(json.dumps(o)+'\n'),out.flush())
json.dump(dict(names=sorted(b['tiers']),tiers=b['tiers'],always=sorted(always)),open(H+'/base.json','w'))
emit(dict(kind='base',shard=shard,cold=b['t'],n=b['n'],fail=b['fail'],warm=w['t'],warm_ran=w['ran']))
files=sorted(l for l in sh("find pkg -name '*.blood'").stdout.split() if not re.search(r'tests?\.blood$|_spec|package\.blood',l))
sites=[]
for f in files:
    for i,l in enumerate(open(f'{W}/{f}')):
        if re.match(r'\s*(//|@|test|use|namespace)',l): continue
        for m in re.finditer(r'(?<![\w.])(\d+)(?=u8|u16|u32|u64|i32|i64|usize)| (<=|>=|==|\+|-) ',l):
            sites.append((f,i,m.start(),m.end(),m[0]))
random.Random(2026).shuffle(sites); pool=sites[shard::8]; done=0; tried=0
sw={' <= ':' < ',' >= ':' > ',' == ':' != ',' + ':' - ',' - ':' + '}
for f,i,a,z,tok in pool:
    if done>=N or tried>=N*4: break
    tried+=1; p=f'{W}/{f}'; src=open(p).read(); L=src.split('\n'); new=sw.get(tok) or str(int(tok)+1); old=L[i]; L[i]=old[:a]+new+old[z:]
    open(p,'w').write('\n'.join(L))
    for d in 'ab': shutil.rmtree(f'{H}/db{d}',ignore_errors=True); shutil.copytree(base,f'{H}/db{d}')
    r=run(H+'/dba'); 
    if r.get('err') or r['refused'] or r['n']!=b['n']: emit(dict(kind='nocompile',file=f,line=i+1)); open(p,'w').write(src); continue
    c=run(H+'/dbb','BLOOD_NO_VERDICT_CACHE=1'); open(p,'w').write(src); done+=1
    emit(dict(kind='edit',shard=shard,file=f,line=i+1,old=old.strip(),new=L[i].strip(),skip_t=r['t'],skip_ran=r['ran'],affected=len(set(r['names'])-always),skipped=r['cached'],skip_fail=r['fail'],all_t=c['t'],all_ran=c.get('ran'),all_fail=c.get('fail'),same=r['fail']==c.get('fail'),err=c.get('err')))
emit(dict(kind='end',tried=tried,sites=len(sites)))
