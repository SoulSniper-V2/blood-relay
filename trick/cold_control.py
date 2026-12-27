# true cold control: every edit rebuilt with an empty store AND an empty object cache
import json,subprocess,os,sys,shutil,time
H='/data/home'; W=H+'/ws'; os.environ['PATH']=H+'/.blood/bin:'+os.environ['PATH']; E=[json.loads(l) for l in open(H+'/edits.jsonl')]; out=open(H+'/cold.jsonl','w')
for d in E:
    p=f"{W}/{d['file']}"; src=open(p).read(); L=src.split('\n'); i=d['line']-1; assert L[i].strip()==d['old'],(d['file'],L[i]); L[i]=L[i].replace(d['old'],d['new']); open(p,'w').write('\n'.join(L))
    for x in ('cdb','cc','ch'): shutil.rmtree(f'{H}/{x}',ignore_errors=True)
    os.makedirs(H+'/ch/x'); s=time.time(); r=subprocess.run(f'BLOOD_NO_VERDICT_CACHE=1 BLOOD_CACHE_DIR={H}/cc HOME={H}/ch XDG_CACHE_HOME={H}/ch/x blood test --json --db {H}/cdb',shell=True,capture_output=True,text=True,cwd=W); t=time.time()-s; open(p,'w').write(src)
    ch=json.loads(r.stdout,strict=False)['choices']; f=sorted(c['name'] for c in ch if c.get('refusal') or (not c['cached'] and (c.get('observation') or {}).get('stop')!='Complete'))
    out.write(json.dumps(dict(file=d['file'],line=d['line'],cold_t=round(t,1),cold_ran=sum(not c['cached'] for c in ch),cold_fail=f,skip_fail=d['skip_fail'],same=f==d['skip_fail'],cache_used=os.path.isdir(H+'/cc')))+'\n'); out.flush()
out.write('{"end":1}\n'); out.close()
