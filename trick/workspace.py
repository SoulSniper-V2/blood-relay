import subprocess,re,os
R='/data/home/src'; W='/data/home/ws'
seed='color regex semver toml diff md html csv math mermaid grammar svg syntax cbor msgpack snappy lz4 merkle trie fuzzy decimal rational lua shader jsonrpc mcp cache bitmap sketch graph'.split()
os.system(f'rm -rf {W}; mkdir -p {W}/pkg; cd {R}; git checkout -q v0.0.24')
allp=set(os.listdir(R+'/pkg')); todo=[p for p in seed if p in allp]; got=[]
while todo:
    p=todo.pop()
    if p in got: continue
    got.append(p); t=open(f'{R}/pkg/{p}/package.blood').read()
    m=re.search(r'(deps|dependencies)[^\[\{]*[\[\{](.*?)[\]\}]',t,re.S)
    if m: todo+= [d for d in re.findall(r'"?([a-z0-9_]+)"?',m[2]) if d in allp]
    os.system(f'cd {R}; git archive v0.0.24 pkg/{p} | tar x -C {W}')
open(W+'/workspace.blood','w').write('Workspace {\n    members: ['+', '.join(f'"pkg/{p}"' for p in sorted(got))+'],\n}\n')
print(len(got),sorted(got))
