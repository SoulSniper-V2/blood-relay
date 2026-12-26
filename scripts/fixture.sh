#!/usr/bin/env bash
set -euo pipefail
export PATH="$HOME/.blood/bin:$PATH" BLOOD_TEST_VM=1 BLOOD_TEST_COHORT=1
scripts=$(cd "$(dirname "$0")" && pwd)
work=${1:?provide a fresh output directory}
bin=${2:?absolute path to relay}
mode=${3:-base}
mkdir "$work"
cd "$work"
python3 "$scripts/fixture.py" palette "$mode"
if [[ $# -gt 3 ]]; then
    # Compare against the digest received independently from a trusted producer.
    echo "${5:?expected SHA256}  $4" | sha256sum -c -
    mkdir -p palette/.blood
    "$bin" unpack "$4" palette/.blood/store-main
fi
cd palette
blood test --all-reaching > ../receipt.txt 2>&1 || { cat ../receipt.txt; exit 1; }
cat ../receipt.txt
if [[ $# -eq 3 && "$mode" = base ]]; then
    "$bin" pack .blood/store-main ../palette.br
    sha256sum ../palette.br
fi
