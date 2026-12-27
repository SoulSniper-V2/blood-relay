"""Type + sound over the rendered frames. python3 comp.py <frames dir> <out.mp4> [still f f f]"""
import sys,os,subprocess,json,math,functools,wave
import numpy as np
from PIL import Image,ImageDraw,ImageFont
HERE=os.path.dirname(os.path.abspath(__file__)); D,OUT=sys.argv[1:3]; W,H,N,LAST=1440,1080,570,495
INK=(22,17,15); RED=(176,14,28); GREY=(122,114,106); PAPER=(246,244,238); T=json.load(open(HERE+'/timeline.json'))
@functools.lru_cache(None)
def F(s,k='b'): return ImageFont.truetype('/System/Library/Fonts/HelveticaNeue.ttc',s,index={'b':1,'m':10,'r':0}[k]) if k!='c' else ImageFont.truetype('/System/Library/Fonts/Menlo.ttc',s,index=1)
out=lambda t:0 if t<=0 else 1 if t>=1 else 1-(1-t)**4
def line(L,x,y,s,sz,f,a,b,col=INK,k='b'):
    """each line rises 22px in 9 frames and leaves in 5"""
    p=out((f-a)/9)*(1-out((f-b)/5) if f>b else 1)
    if p<=0: return
    ImageDraw.Draw(L).text((x,y+22*(1-out((f-a)/9))),s,font=F(sz,k),fill=(*col,int(255*p)),anchor='ls')
def card(L,f,a,b,x,y):
    """the diff, printed like one of the vial labels"""
    p=out((f-a)/9)*(1-out((f-b)/5) if f>b else 1)
    if p<=0: return
    y+=int(26*(1-out((f-a)/9))); A=int(255*p); d=ImageDraw.Draw(L); w,h=800,112
    d.rectangle((x,y,x+w,y+h),fill=(*PAPER,A)); d.rectangle((x,y,x+w,y+9),fill=(*RED,A))
    pre,post='let x = 0.3127 + (xy.0 ',' REF_X)'; fs=F(40,'c'); yy=y+74; ch=fs.getlength('x'); x0=x+34; d.text((x0,yy),pre,font=fs,fill=(*INK,A),anchor='ls'); xo=x0+ch*len(pre)
    flip=a+26; hot=f>=flip
    if hot: d.rectangle((xo-7,yy-40,xo+ch+7,yy+13),fill=(*RED,A))
    d.text((xo,yy),'+' if hot else '-',font=fs,fill=(*(PAPER if hot else INK),A),anchor='ls'); d.text((xo+ch,yy),post,font=fs,fill=(*INK,A),anchor='ls')
R0,R1=T['runs']; POS=[]
for r,n in enumerate((13,12,12)): POS+=[c-(n-1)/2 for c in range(n)]
starts=sorted(R0['f']+R0['stagger']*(p+6.5) for p in POS); s2=[R1['f']+R1['stagger']*n for n in range(2)]; X=78
def frame(f):
    im=Image.open(f'{D}/{min(f,LAST):04d}.jpg').convert('RGB');
    if f>LAST: z=1+(f-LAST)*.00012; w,h=W/z,H/z; im=im.resize((W,H),Image.BICUBIC,box=((W-w)/2,(H-h)/2,(W+w)/2,(H+h)/2))
    L=Image.new('RGBA',(W,H),(0,0,0,0))
    line(L,X,128,'your agent changes',86,f,-20,88); line(L,X,220,'one character',86,f,-20,88); card(L,f,-12,88,X,250) if f<100 else None
    n=sum(f>=s for s in starts); line(L,X,150,'the usual way',86,f,102,212); line(L,X,244,'rerun everything',86,f,108,212,GREY)
    if n: line(L,W-X-F(150).getlength('37/37'),238,f'{n}/37',150,f,112,212)
    line(L,X,150,'with Blood',86,f,232,292); line(L,X,244,'only what that edit can reach',86,f,238,292,GREY)
    line(L,X,196,'2/37',190,f,304,398); line(L,X+6,266,'tests ran',54,f,309,398,GREY)
    line(L,X+6,344,'both caught',54,f,342,398,RED); line(L,X+6,404,'the bug',54,f,342,398,RED)
    line(L,X,136,'then one sneaky bug, 100 times',86,f,412,999)
    line(L,X,232,'Dec 24 build caught',62,f,440,999,GREY); line(L,W-X-F(92).getlength('0'),238,'0',92,f,446,999,GREY)
    line(L,X,322,'Dec 26 build caught',62,f,484,999); line(L,W-X-F(92).getlength('100'),328,'100',92,f,490,999,RED)
    im.paste(L,(0,0),L); return im
def sound():
    sr=48000; a=np.zeros(int(N/30*sr)+sr); rng=np.random.default_rng(3)
    def put(t,s,g): i=int(t*sr); a[i:i+len(s)]+=s[:len(a)-i]*g
    def glass(f0,d=.42): # a tube touching the rack: inharmonic partials, fast decay, tiny contact noise
        t=np.arange(int(d*sr))/sr; s=sum(np.sin(2*math.pi*f0*k*t)*np.exp(-t*(9+6*j))*g for j,(k,g) in enumerate(((1,1),(2.71,.5),(5.2,.22),(8.1,.1)))); c=rng.normal(size=len(t))*np.exp(-t*420)*.5; return s*.5+c
    def pour(d): t=np.arange(int(d*sr))/sr; n=np.convolve(rng.normal(size=len(t)),np.ones(24)/24,'same'); return n*np.sin(math.pi*t/d)**2*(1+.4*np.sin(2*math.pi*(5+9*t)*t))
    def thud(f0,d=.5): t=np.arange(int(d*sr))/sr; return np.sin(2*math.pi*(f0*t+14*(1-np.exp(-t*18))/18))*np.exp(-t*9)
    put(14/30,rng.normal(size=1400)*np.exp(-np.arange(1400)/160),.10); put(14/30,thud(150,.12),.18)
    for i,s in enumerate(starts): put(s/30,glass(1500+45*(i%13)+rng.uniform(-25,25)),.075)
    for i,p in enumerate(POS): put((R0['f']+R0['stagger']*(p+6.5)+R0['down']+9)/30,glass(980+30*(i%9),.3),.05)
    put(118/30,pour(3.0),.35)
    for i,s in enumerate(s2): put(s/30,glass(1320+260*i,.8),.24); put((s+6)/30,pour(1.0),.45); put((s+22)/30,thud(74-9*i,.7),.62)
    put(446/30,thud(90,.4),.35); put(490/30,glass(1320,1.2),.22); put(490/30,thud(62,.9),.6)
    a=a[:int(N/30*sr)]; k=np.zeros(9000); k[0]=1; k[1900]=.16; k[3700]=.11; k[7100]=.06; a=np.convolve(a,k)[:len(a)]; a[-9600:]*=np.linspace(1,0,9600); a=np.tanh(a*1.5)*.7
    w=wave.open('/tmp/bl/a.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((a*32767).astype('<i2').tobytes()); w.close()
if len(sys.argv)>3:
    for f in sys.argv[4:]: frame(int(f)).save(f'{OUT}/{int(f):04d}.jpg',quality=92)
else:
    from concurrent.futures import ThreadPoolExecutor
    sound(); p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-i','/tmp/bl/a.wav','-c:v','libx264','-preset','slow','-crf','17','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ac','2','-af','loudnorm=I=-16:TP=-1.5','-ar','48000','-movflags','+faststart','-shortest',OUT],stdin=subprocess.PIPE)
    with ThreadPoolExecutor(6) as x:
        for b in x.map(lambda f:frame(f).tobytes(),range(N)): p.stdin.write(b)
    p.stdin.close(); p.wait()
