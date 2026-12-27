# 100 call-order swaps: a(b(x)) -> b(a(x)). every one changes the answer, so every one must fail.
import subprocess,json,os,shutil,random,sys
v=sys.argv[1]; H='/data/home'; B=f'{H}/v{v}/blood'; W=f'{H}/sw-{v}'; shutil.rmtree(W,ignore_errors=True); os.makedirs(W); open(W+'/package.blood','w').write('Package { name: "sw", src: "." }\n')
r=random.Random(1); K=[(r.randint(2,9),r.randint(1,50),r.randint(3,90)) for _ in range(100)]
def write(sw):
    s='namespace sw\n'
    for i,(m,a,x) in enumerate(K): s+=f'fn mul{i}(p: u64) -> u64 {{ p * {m}u64 }}\nfn add{i}(p: u64) -> u64 {{ p + {a}u64 }}\nfn go{i}(p: u64) -> u64 {{ '+(f'mul{i}(add{i}(p))' if i in sw else f'add{i}(mul{i}(p))')+f' }}\ntest "t{i}" {{ assert go{i}({x}u64) == {x*m+a}u64 }}\n'
    open(W+'/sw.blood','w').write(s)
env=dict(os.environ,BLOOD_CACHE_DIR=f'{H}/swc-{v}')
def t():
    o=subprocess.run([B,'test','--json'],capture_output=True,text=True,cwd=W,env=env).stdout; ch=json.loads(o,strict=False)['choices']
    return {c['name'] for c in ch if not c['cached'] and (c.get('observation') or {}).get('stop')!='Complete'},sum(not c['cached'] for c in ch)
write(set()); f,n=t(); assert not f and n==100,(f,n); res=[]
for i in range(100): write({i}); f,n=t(); res.append((f=={f'sw.t{i}'},n))
open(f'swaps-{v}.jsonl','w').write(''.join(json.dumps(dict(version=v,edit=i,caught=a,tests_run=n))+'\n' for i,(a,n) in enumerate(res)))
print(v,'caught',sum(a for a,_ in res),'/100, tests run per edit',sorted({n for _,n in res}))
