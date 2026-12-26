#!/usr/bin/env bash
# Fresh Debian 13 x86_64 test machine. Run as an ordinary user with sudo.
set -euo pipefail
cd "$HOME"
export DEBIAN_FRONTEND=noninteractive
sudo apt-get update -qq
sudo apt-get install -y -qq clang lld fonts-liberation time curl git python3 >/dev/null
curl -fLsS --retry 3 https://github.com/anomalyco/blood/releases/download/v0.0.21/blood-0.0.21-linux-x86_64.tar.gz -o blood.tgz
echo 'd04da5052614a835d88a8b8f8e6a49d1a0351bdb8d20b0428f71d397247ab53c  blood.tgz' | sha256sum -c -
mkdir -p .blood/bin
tar xzf blood.tgz -C .blood/bin
export PATH="$HOME/.blood/bin:$PATH"
blood --version
checkout() {
    mkdir "$1"
    curl -fsSL --retry 3 "https://codeload.github.com/context-dot-dev/blood-browser/tar.gz/$2" | tar xz --strip-components=1 -C "$1"
}
checkout browser c924362044dcb359e5f019eed9d89eaba9034325
checkout rgb b7ad4d92f334c493ccadc6805254489ceaa4466c
cd browser
blood pkg fetch
