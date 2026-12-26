"""Convert the compact output of GNU time + Blood into a checked comparison."""
import csv
from pathlib import Path
import re
import sys

def parse(file):
    text = file.read_text()
    receipt, = re.findall(r'^(?:ok )?listed=.*$', text, re.M)
    counts = {k:int(v) for k,v in re.findall(r'(\w+)=(\d+)',receipt)}
    counts.setdefault('cached',0)
    elapsed, = re.findall(r'Elapsed .*?: ([\d:.]+)$',text,re.M)
    seconds = 0
    for part in elapsed.split(':'):
        seconds = 60*seconds + float(part)
    status = int(re.search(r'Exit status: (\d+)',text)[1])
    assert counts['picked']==counts['passed']+counts['failed']+counts['refused']
    assert counts['picked']==counts['executed']+counts['cached']+counts['refused']
    assert counts['skipped']==0
    assert status == (2 if counts['refused'] else int(bool(counts['failed'])))
    return dict(seconds=round(seconds,2),**counts,exit=status)

if __name__=='__main__':
    target=Path(sys.argv[1])
    rows=[]
    for variant in ['base','rgb','broken','invalid','extra']:
        for arm in (['cold','relay','warm','no-verdict'] if variant=='base' else ['cold','relay']):
            row=parse(target/f'{variant}-{arm}.log')
            assert (row['failed']>0) == (variant=='broken')
            assert row['refused']==int(variant=='invalid')
            findings=re.findall(r'^(?:  fail cases=.*|refused .*)$',(target/f'{variant}-{arm}.log').read_text(),re.M)
            assert len(findings)==row['failed']+row['refused']
            if arm=='cold':
                control=sorted(findings)
                baseline=row
                assert row['cached']==0
            assert sorted(findings)==control, (variant,arm)
            for key in ('picked','failed','passed','exit'):
                assert row[key]==baseline[key],(variant,arm,key)
            rows.append(dict(variant=variant,arm=arm,**row))
    writer=csv.DictWriter(sys.stdout,fieldnames=list(rows[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
