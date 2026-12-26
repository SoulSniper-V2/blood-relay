"""Compare only local restore work. Inputs must come from the same trusted job."""
from pathlib import Path
import csv,sys,tempfile,subprocess,time
seed, tar, *bins = [Path(arg).resolve() for arg in sys.argv[1:]]
writer=csv.writer(sys.stdout,lineterminator='\n')
writer.writerow(('trial','impl','ms'))
for trial in range(30):
    order = [tar]+bins
    cut=trial%len(order)
    expected=None
    for impl in order[cut:]+order[:cut]:
        with tempfile.TemporaryDirectory(dir=Path.cwd()) as tmp:
            root=Path(tmp)/'db'
            t=time.monotonic()
            if impl==tar:
                root.mkdir()
                subprocess.run(['tar','xzf',tar,'-C',root],check=True)
            else:
                subprocess.run([impl,'unpack',seed,root],capture_output=True,check=True)
            ms=(time.monotonic()-t)*1000
            rows={str(p.relative_to(root)):p.read_bytes() for p in (root/'k2-verdicts').glob('*/*') if p.is_file()}
            if expected is None: expected=rows
            assert rows and rows==expected
            writer.writerow((trial,impl.name,round(ms,3)))
