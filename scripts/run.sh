#!/usr/bin/env bash
set -euo pipefail
export PATH="$HOME/.blood/bin:$PATH"
cd "$HOME/browser"
label=${1:?run label}
[[ "$label" =~ ^[a-z0-9-]+$ ]]
log="$HOME/$label.log"
test ! -e "$log"
exec /usr/bin/time -v env BLOOD_TEST_COHORT=1 BLOOD_TEST_VM=1 BLOOD_TEST_PROFILE=1 blood test --all-reaching >"$log" 2>&1
