"""On a trusted, disposable fixture, check Blood's handling of damaged local state."""
from pathlib import Path
import tempfile, os, subprocess, sys, re

seed, binary = [Path(s).resolve() for s in sys.argv[1:]]
os.environ.update(BLOOD_TEST_VM='1', BLOOD_TEST_COHORT='1')
for mode in ('corrupt', 'evict', 'disabled'):
    with tempfile.TemporaryDirectory(dir=Path.cwd()) as tmp:
        root = Path(tmp)/'palette'
        subprocess.run([sys.executable,Path(__file__).with_name('fixture.py'),root,'base'], check=True)
        target = root/'.blood/store-main'
        target.parent.mkdir()
        subprocess.run([binary,'unpack',seed,target],check=True)
        record = sorted((target/'k2-verdicts').glob('*/*'))[0]
        if mode == 'corrupt':
            data = bytearray(record.read_bytes())
            data[-1] ^= 1
            record.write_bytes(data)
        if mode == 'evict':
            record.unlink()
        env = os.environ.copy()
        if mode == 'disabled':
            env['BLOOD_NO_VERDICT_CACHE']='1'
        result=subprocess.run(['blood','test','--all-reaching'],env=env,cwd=root,
                              capture_output=True,text=True,check=True)
        receipt, = re.findall(r'^ok listed=.*$',result.stdout,re.M)
        print(mode,receipt,flush=True)
        assert 'passed=256 failed=0 skipped=0 refused=0' in receipt
        assert ('executed=256 ' if mode=='disabled' else 'executed=1 ') in receipt
