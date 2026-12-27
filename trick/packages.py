import subprocess,re,os,random,json,time,shutil,sys
from concurrent.futures import ThreadPoolExecutor
H='/data/home'; os.environ['PATH']=H+'/.blood/bin:'+os.environ['PATH']; N=14
sw={' <= ':' < ',' >= ':' > ',' == ':' != ',' + ':' - ',' - ':' + '}
def one(p):
    W=f'{H}/small/{p}'; shutil.rmtree(W,ignore_errors=True); os.makedirs(H+'/small',exist_ok=True); shutil.copytree(f'{H}/iso/{p}',W); shutil.rmtree(W+'/.blood',ignore_errors=True)
    def run(db,env=''):
        s=time.time(); r=subprocess.run(f'{env} blood test --json --db {db}',shell=True,capture_output=True,text=True,cwd=W); t=time.time()-s
        try: ch=json.loads(r.stdout,strict=False)['choices']
        except Exception: return None
        if any(c.get('refusal') for c in ch) or not ch: return None
        return dict(t=round(t,3),n=len(ch),ran=[c['name'] for c in ch if not c['cached']],fail=sorted(c['name'] for c in ch if not c['cached'] and (c.get('observation') or {}).get('stop')!='Complete'))
    base=f'{H}/sdb/{p}'; shutil.rmtree(base,ignore_errors=True); b=run(base); w=run(base); res=[dict(pkg=p,kind='base',n=b['n'],cold=b['t'],warm=w['t'],warm_ran=len(w['ran']))]
    sites=[]
    for root,_,fs in os.walk(W):
        for f in fs:
            if not f.endswith('.blood') or re.search(r'tests?\.blood$|package',f) or '/.' in root: continue
            fp=os.path.join(root,f)
            for i,l in enumerate(open(fp)):
                if re.match(r'\s*(//|@|test|use|namespace)',l): continue
                for m in re.finditer(r'(?<![\w.])(\d+)(?=u8|u16|u32|u64|i32|i64|usize)| (<=|>=|==|\+|-) ',l): sites.append((fp,i,m.start(),m.end(),m[0]))
    random.Random(7).shuffle(sites); k=0
    for fp,i,a,z,tok in sites[:60]:
        if k>=N: break
        src=open(fp).read(); L=src.split('\n'); old=L[i]; L[i]=old[:a]+(sw.get(tok) or str(int(tok)+1))+old[z:]; open(fp,'w').write('\n'.join(L))
        for d in 'ab': shutil.rmtree(base+d,ignore_errors=True); shutil.copytree(base,base+d)
        r=run(base+'a'); c=run(base+'b','BLOOD_NO_VERDICT_CACHE=1') if r else None; open(fp,'w').write(src)
        if not c or r['n']!=b['n']: continue
        k+=1; res.append(dict(pkg=p,kind='edit',file=fp[len(W)+1:],line=i+1,old=old.strip(),new=L[i].strip(),ran=len(r['ran']),n=r['n'],t=r['t'],all_t=c['t'],all_ran=len(c['ran']),fail=r['fail'],same=r['fail']==c['fail'],names=r['ran']))
    open(f'{H}/small-{p}.jsonl','w').write('\n'.join(map(json.dumps,res)))
with ThreadPoolExecutor(3) as x: list(x.map(one,['toml','csv','color']))
print('done')
