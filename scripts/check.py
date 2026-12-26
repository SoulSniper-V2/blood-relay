"""Integration checks with a real, trusted seed. No writes outside the temporary directory."""
import subprocess
import sys
import tempfile
from pathlib import Path

binary, seed, source = (Path(arg).resolve() for arg in sys.argv[1:])
data = seed.read_bytes()
assert len(data) >= 121 and data[:8] == b'BR021v1\n'
with tempfile.TemporaryDirectory() as d:
    root = Path(d)
    def invoke(*args, expect):
        result = subprocess.run([binary, *args], cwd=root, capture_output=True)
        assert result.returncode == expect, (args, result)
    invoke("unpack", seed, "out", expect=0)
    invoke("pack", "out", "repacked", expect=0)
    assert (root/"repacked").read_bytes() == data
    invoke("pack", "out", "repacked", expect=2)
    invoke("unpack", seed, "out", expect=2)
    for path in (root/"out/k2-verdicts").glob("*/*"):
        ref = source/"k2-verdicts"/path.parent.name/path.name
        assert ref.read_bytes() == path.read_bytes()
    print("round trip and overwrite refusal passed")
    for bad in (b'', data[1:], data[:-1], data+b'!', data[:16]+b'../'+data[19:],
                data[:80]+b'\xff'*8+data[88:], data[:8]+b'\xff'*8+data[16:]):
        (root/'corrupt').write_bytes(bad)
        invoke("unpack", "corrupt", "bad", expect=2)
        assert not (root/'bad').exists() and not (root/'bad.relay-tmp').exists()
    print("7 malformed bundles refused")
