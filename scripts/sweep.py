"""Pair fresh stores with and without a trusted seed, alternating order."""
from pathlib import Path
import json, os, re, subprocess, sys, tempfile, time, hashlib

seed, digest, relay, first, stop = sys.argv[1:]
seed, relay = Path(seed).resolve(), Path(relay).resolve()
assert hashlib.sha256(seed.read_bytes()).hexdigest() == digest
os.environ.update(BLOOD_TEST_VM='1', BLOOD_TEST_COHORT='1')
script = Path(__file__).resolve().with_name('fixture.py')
arms = ('cold','relay')
if os.getenv("COMPARE_TAR"):
    archive = Path(os.environ["COMPARE_TAR"]).resolve()
    assert hashlib.sha256(archive.read_bytes()).hexdigest() == os.environ["TAR_SHA256"]
    arms = ('tar','relay')
for n in range(int(first), int(stop)):
    # 73 is coprime to 256. Each patch targets a different helper.
    pixel = (112 + n*73) % 256
    mode = 'fault' if n%2 == 0 else 'edit'
    for arm in (arms if n%4 < 2 else arms[::-1]):
        with tempfile.TemporaryDirectory(dir=Path.cwd()) as tmp:
            root = Path(tmp)/'palette'
            subprocess.run([sys.executable,script,root,mode,str(pixel)],check=True)
            start = time.monotonic()
            if arm == 'relay':
                (root/'.blood').mkdir()
                subprocess.run([relay,'unpack',seed,root/'.blood/store-main'],check=True, capture_output=True)
            elif arm == 'tar':
                store = root/'.blood/store-main'
                store.mkdir(parents=True)
                subprocess.run(['tar','xzf',archive,'-C',store],check=True)
            run = subprocess.run(['blood','test','--all-reaching'],cwd=root,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
            elapsed = time.monotonic()-start
            summary, = re.findall(r'^(?:ok )?listed=.*$',run.stdout,re.M)
            stats = {k:int(v) for k,v in re.findall(r'(\w+)=(\d+)',summary)}
            failures = re.findall(r'^palette.swatch (\d+) \(depth',run.stdout,re.M)
            print(json.dumps(dict(patch=n,pixel=pixel,mode=mode,arm=arm,ms=round(elapsed*1000,2),
                                  exit=run.returncode,failures=failures,receipt=summary)),flush=True)
            assert stats['picked']==256 and stats['failed']==run.returncode==int(mode=='fault')
            assert stats['passed']==256-stats['failed']
            assert failures == ([str(pixel)] if mode=='fault' else [])
            assert stats['executed']==(256 if arm=='cold' else 1)
