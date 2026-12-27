"""Build the wall from the browsers' own screenshots. python3 wall.py SHOTS COLSxROWS OUT start_f end_f first_idx [zoom]"""
import sys,struct,io,os
from PIL import Image
from concurrent.futures import ProcessPoolExecutor as P
SH,dim,OUT,a,b,k0=sys.argv[1:7]; C,R=map(int,dim.split('x')); a,b,k0=int(a),int(b),int(k0); zoom=len(sys.argv)>7; W,H=1440,900; INK=(16,12,12); base=W/C; os.makedirs(OUT,exist_ok=True)
def tiles(k):
    d=open(f'{SH}/{k:04d}.bin','rb').read(); o=0; T={}
    while o<len(d): i,n=struct.unpack('<II',d[o:o+8]); T[i]=d[o+8:o+8+n]; o+=8+n
    return T
ez=lambda t:0 if t<=0 else 1 if t>=1 else (4*t**3 if t<.5 else 1-(-2*t+2)**3/2)
def draw(f):
    k=k0+(f-a)//2; T=tiles(k); p=ez((f-26)/92) if zoom else 1; s=base*(1040/base)**(1-p); q=(s-base)/(1040-base) if zoom else 0
    cx,cy=20.5*q+(C/2)*(1-q),12.5*q+(R/2)*(1-q); im=Image.new('RGB',(W,H),INK); g=max(1,s*.045)
    for i,png in T.items():
        x=(i%C-cx)*s+W/2; y=(i//C-cy)*s+H/2
        if x>=W or y>=H or x+s<=0 or y+s<=0: continue
        hp=f'{SH}/hi/{k}_{i}.png'; t=Image.open(hp if zoom and s>60 and os.path.exists(hp) else io.BytesIO(png)).convert('RGB')
        x0,y0,x1,y1=round(x+g/2),round(y+g/2),round(x+s-g/2),round(y+s-g/2); im.paste(t.resize((max(1,x1-x0),max(1,y1-y0)),Image.LANCZOS if s<700 else Image.BICUBIC),(x0,y0))
    im.save(f'{OUT}/{f:04d}.jpg',quality=95,subsampling=0); return f
with P(8) as x: list(x.map(draw,range(a,b),chunksize=4))
print(len(os.listdir(OUT)))
