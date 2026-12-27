import json,os,textwrap
from PIL import Image,ImageDraw,ImageFont
H=os.path.dirname(os.path.abspath(__file__)); n=json.load(open(H+'/tests.json'))
F=['color.color: neutral, warm, cool and tint camera balance are independent and bounded','color.color: per-pixel helpers allocate no heap memory']
if F[0]!=n[5]:
    for s,f in zip((5,7),F): i=n.index(f); n[i],n[s]=n[s],n[i]
json.dump(n,open(H+'/tests.json','w'),indent=0); os.makedirs(H+'/labels',exist_ok=True)
f=lambda s,i=1:ImageFont.truetype('/System/Library/Fonts/HelveticaNeue.ttc',s,index=i)
for i,t in enumerate(n):
    im=Image.new('RGB',(560,960),'#f3f1ea'); d=ImageDraw.Draw(im); t=t.replace('color.color: ','').replace('color.','')
    d.rectangle((0,0,560,26),fill='#b3101f'); d.text((44,64),f'{i+1:02d}',font=f(150),fill='#17120f'); d.text((44,232),'pkg/color',font=f(44,0),fill='#8c847a')
    y=316
    for l in textwrap.wrap(t,19)[:8]: d.text((44,y),l,font=f(56,10 if 0 else 0),fill='#17120f'); y+=68
    x=44; import random; r=random.Random(i)
    while x<510: w=r.choice((4,4,8,12)); d.rectangle((x,884,x+w,934),fill='#17120f'); x+=w+r.choice((5,8,11))
    im.save(f'{H}/labels/{i:02d}.png')
json.dump(dict(res=[1440,1080],pct=100,samples=64,
 cam=[dict(f=0,loc=[-3.3,-7.6,3.3],at=[-.9,.4,1.9],lens=50,fs=2.8),dict(f=66,loc=[-2.9,-8.0,3.5],at=[-.8,.4,1.95],lens=50,fs=2.8),
      dict(f=108,loc=[0,-14.2,6.6],at=[0,.9,2.35],lens=42,fs=5.6),dict(f=216,loc=[0,-13.8,6.4],at=[0,.9,2.35],lens=42,fs=5.6),
      dict(f=270,loc=[.5,-13.2,6.0],at=[0,.9,2.5],lens=42,fs=5.6),dict(f=318,loc=[1.0,-7.4,3.6],at=[.02,.1,2.75],lens=50,fs=2.8),dict(f=400,loc=[.7,-7.1,3.45],at=[.0,.1,2.75],lens=50,fs=2.8),
      dict(f=440,loc=[0,-14.2,6.6],at=[0,.9,2.35],lens=42,fs=5.6),dict(f=480,loc=[0,-14.4,6.7],at=[0,.9,2.35],lens=42,fs=5.6)],
 runs=[dict(ids='all',f=112,stagger=3.4,lift=.85,down=40,drain=14,fill=16),
       dict(ids=[5,7],f=262,stagger=9,lift=1.35,down=999,drain=16,fill=18,fail=[5,7],keep=True)]),open(H+'/timeline.json','w'),indent=1)
