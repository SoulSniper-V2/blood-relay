#!/usr/bin/env bash
# Run on Linux x86-64, with Python 3 and Blood 0.0.21 on PATH.
set -euo pipefail
cd "$(dirname "$0")/.."
root=$PWD
temp=$(mktemp -d)
trap 'rm -rf -- "$temp"' EXIT
blood --version | grep -F 'blood 0.0.21 '
(cd relay && blood test && blood build relay.main -o "$temp/relay")
cd "$temp"
fixture() {
    bash "$root/scripts/fixture.sh" "$1" "$temp/relay" "$@"
}
fixture base
seed=$PWD/base/palette.br
digest=$(sha256sum "$seed" | cut -d' ' -f1)
python3 "$root/scripts/check.py" "$temp/relay" "$seed" "$PWD/base/palette/.blood/store-main"
fixture edit "$seed" "$digest"
grep -q 'picked=256 executed=1 passed=256 failed=0 skipped=0 refused=0 cached=255' edit/receipt.txt
if fixture fault "$seed" "$digest"; then
    echo 'ERROR: wrong color passed' >&2
    exit 1
fi
grep -q '^palette.swatch 112 ' fault/receipt.txt
grep -q 'picked=256 executed=1 passed=255 failed=1 skipped=0 refused=0 cached=255' fault/receipt.txt
echo 'Verified: Blood reused 255 passes and caught the changed swatch.'
