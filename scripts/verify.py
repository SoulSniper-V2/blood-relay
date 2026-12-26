"""Recompute every paired result and descriptive timing without external packages."""
import csv
import json
import math
import re
import statistics
import sys
from pathlib import Path

root = Path(__file__).resolve().parent.parent/'results'
def stats(label, values):
    p95=sorted(values)[math.ceil(len(values)*.95)-1]
    print(f'{label:28} n={len(values):3}  median {statistics.median(values):9.3f} ms   p95 {p95:9.3f} ms')

def pairs(label, files, control):
    runs = {}
    for path in files:
        for line in (root/path).read_text().splitlines():
            row = json.loads(line)
            n,arm = row['patch'],row['arm']
            assert 0<=n<100 and (n,arm) not in runs
            pixel = (112 + n*73)%256
            assert row['pixel']==pixel
            error = int(n%2==0)
            assert row['mode']==('fault' if error else 'edit')
            assert row['failures']==([str(pixel)] if error else [])
            counts = {k:int(v) for k,v in re.findall(r'(\w+)=(\d+)',row['receipt'])}
            assert counts['failed']==row['exit']==error
            assert counts['picked']==256 and counts['passed']==256-error
            assert counts['skipped']==counts['refused']==0
            assert counts['executed']==(256 if arm=='cold' else 1)
            assert counts.get('cached',0)==256-counts['executed']
            runs[n,arm]=row['ms']
    assert len(runs)==200
    for arm in [control,'relay']:
        stats(label+' '+arm, [runs[n,arm] for n in range(100)])
    wins=sum(runs[n,'relay']<runs[n,control] for n in range(100))
    print(f'100 matched pairs, including 50 exact failure identities. Relay faster in {wins}.')

if __name__=='__main__':
    if '--controls-only' not in sys.argv:
        pairs('original', ['sweep-1.jsonl','sweep-2.jsonl'], 'cold')
    pairs('original vs tar', ['versus.jsonl'], 'tar')
    pairs('revised vs tar', ['fast.jsonl'], 'tar')
    with (root/'restore.csv').open() as file:
        data=list(csv.DictReader(file))
    for name in ['relay-bin','optimized','fast','palette.tgz']:
        times=[float(r['ms']) for r in data if r['impl']==name]
        assert len(times)==30
        stats('restore '+name,times)
