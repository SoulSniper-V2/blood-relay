cd /data/home; mkdir -p r; cd r
curl -fsSL https://github.com/context-dot-dev/blood-browser/releases/download/v0.1.3/blood-browser-linux-x64.gz | gunzip > blood-browser; chmod +x blood-browser; ./blood-browser --version
curl -fsSL https://storage.googleapis.com/chrome-for-testing-public/151.0.7922.108/linux64/chrome-headless-shell-linux64.zip -o c.zip && unzip -q -o c.zip
sudo apt-get update -qq >/dev/null 2>&1; sudo apt-get install -y -qq libnss3 libatk1.0-0t64 libatk-bridge2.0-0t64 libcups2t64 libxkbcommon0 libxcomposite1 libxdamage1 libxfixes3 libxrandr2 libgbm1 libasound2t64 libpango-1.0-0 libcairo2 >/dev/null 2>&1
chrome-headless-shell-linux64/chrome-headless-shell --version; npm init -y >/dev/null; npm i puppeteer-core ws 2>&1 | tail -1
nproc; free -m | head -3; uname -r; node -v; ulimit -n; cat /proc/sys/kernel/pid_max /proc/sys/vm/overcommit_memory; lscpu | grep Model
