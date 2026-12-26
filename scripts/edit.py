"""Apply one reviewed change to a fresh copy of the pinned browser."""
from pathlib import Path
import sys

root, variant = Path(sys.argv[1]), sys.argv[2]
assert variant in ('base', 'rgb', 'broken', 'extra')
if variant in ('rgb', 'broken'):
    for rel in ['pkg/css/block.blood','pkg/css/cssom.blood','pkg/engine/web/css_tests.blood']:
        (root/rel).write_bytes((Path.home()/'rgb'/rel).read_bytes())
if variant == 'broken':
    path = root/'pkg/css/block.blood'
    text = path.read_text()
    before = 'base.Color { r,g,b,a:255 }'
    assert text.count(before) == 1
    path.write_text(text.replace(before, 'base.Color { r:b,g,b:r,a:255 }'))
if variant == 'extra':
    with (root/'pkg/engine/web/css_tests.blood').open('a') as f:
        f.write('\ntest "relay checks an independent patch" { assert 7u64 * 6u64 == 42u64 }\n')
