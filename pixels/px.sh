cd /data/home/r; cp ../pix.mjs .; sudo pkill -9 -f "[c]hrome-headless|[b]lood-browser serve"; sudo rm -rf /tmp/many; sudo swapoff -a; sleep 1
sudo --preserve-env=HI,NOSHOT,EV,GC,FPS,SHOTS bash -c "ulimit -n 1000000; ulimit -u unlimited; choom -n -900 -- node pix.mjs $*"
