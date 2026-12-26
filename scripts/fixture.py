"""Small deterministic repro. Each helper renders one cell of a 16 by 16 palette."""
import sys
from pathlib import Path

root = Path(sys.argv[1])
mode = sys.argv[2]
pixel = int(sys.argv[3]) if len(sys.argv) > 3 else 112
assert 0 <= pixel < 256
if mode not in ('base', 'edit', 'fault', 'shared'):
    raise ValueError(mode)
root.mkdir()
(root / 'package.blood').write_text('Package { name: "palette", src: "." }\n')
lines = ['namespace palette', '']
for i in range(256):
    r, g, b = 17*(i % 16), 17*(i // 16), 255-17*(i % 16)
    if mode == "shared" and i < 16:
        r += 1
    # Keep the same expression for every unaffected helper.
    original = (17*(i % 16) << 16) + (g << 8) + b
    value = (r << 16) + (g << 8) + b
    if mode == "fault" and i == pixel:
        value = (b << 16) + (g << 8) + r
    expr = f"{value-1}u64 + 1u64" if mode == "edit" and i == pixel else f"{value}u64"
    lines.append(f'fn pixel{i}() -> u64 {{ {expr} }}')
    lines.append(f'test "swatch {i}" {{ assert pixel{i}() == {original}u64 }}')
(root / 'palette.blood').write_text('\n'.join(lines) + '\n')
