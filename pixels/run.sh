cd /data/home/r; cp ../many.mjs .; sudo pkill -9 -f "[c]hrome-headless|[b]lood-browser serve"; rm -rf /tmp/many; sleep 1; sudo swapoff -a
sudo bash -c "ulimit -n 1000000; ulimit -u unlimited; export ROOT=$ROOT READY=\"$READY\"; choom -n -900 -- node many.mjs $*"
