"""Caption strip and beat under the wall. python3 comp.py wall.mp4 out.mp4"""
import sys,subprocess,wave,math,numpy as np
from PIL import Image,ImageDraw,ImageFont
IN,OUT=sys.argv[1:3]; W,H,VH,N=1440,1080,900,660; INK=(16,12,12); BONE=(246,244,238); RED=(214,40,54); DIM=(150,140,132)
F=lambda s,i=1:ImageFont.truetype('/System/Library/Fonts/HelveticaNeue.ttc',s,index=i)
out=lambda t:0 if t<=0 else 1 if t>=1 else 1-(1-t)**4
# from, to, left, right, colour of right
C=[(-20,56,'this is one web browser','',DIM),(80,300,'1,000 browsers','one 16 GB machine',DIM),(300,400,'Chrome','full at 258',DIM),(400,500,'Blood Browser','1,000',RED),(500,999,'every pixel is a browser','1,000',RED)]
def band(f):
    L=Image.new('RGB',(W,H-VH),INK)
    for a,b,l,r,c in C:
        if not a<=f<b: continue
        p=out((f-a)/7)*(1-out((f-b+5)/5)); y=122+round(20*(1-out((f-a)/7))); M=Image.new('RGBA',L.size,(0,0,0,0)); d=ImageDraw.Draw(M); d.text((40,y),l,font=F(88),fill=(*BONE,int(255*p)),anchor='ls'); rf=F(88) if r[:1].isdigit() and len(r)<7 else F(56); d.text((W-40,y),r,font=rf,fill=(*c,int(255*p)),anchor='rs'); L.paste(M,(0,0),M)
    return L.tobytes()
sr=48000; n=int(N/30*sr); A=np.zeros(n+sr); rng=np.random.default_rng(1); beat=60/138
def put(t,s,g): i=int(t*sr); s=s[:max(0,len(A)-i)]; A[i:i+len(s)]+=s*g
def kick(): t=np.arange(int(.22*sr))/sr; return np.sin(2*math.pi*(48*t+95*(1-np.exp(-t*34))/34))*np.exp(-t*13)
def hat(): t=np.arange(int(.05*sr))/sr; return np.diff(rng.normal(size=len(t)+1))*np.exp(-t*90)
def bass(f,d): t=np.arange(int(d*sr))/sr; s=sum(np.sin(2*math.pi*f*k*t)/k for k in range(1,7)); return s*np.minimum(1,t*200)*np.exp(-t*7)
put(0,np.sin(2*math.pi*55*np.arange(int(3.4*sr))/sr)*np.linspace(0,1,int(3.4*sr))**2,.22)  # the pull back
R=[41.2,41.2,49,41.2,55,49,36.7,41.2]
for i in range(int(N/30/beat*2)):
    t=3.43+i*beat/2; f=t*30
    if f>=N-6: break
    ch=300<=f<400
    if i%2==0: put(t,kick(),.8 if not ch else .35)
    elif not ch: put(t,hat(),.10)
    if not ch or i%4==0: put(t,bass(R[(i//2)%8]*(2 if i%4==3 else 1)*(.75 if ch else 1),beat/2*1.6),.26)
A=np.tanh(A[:n]*1.2)*.75; A[-14400:]*=np.linspace(1,0,14400)
w=wave.open('/tmp/bl/px.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((A*32767).astype('<i2').tobytes()); w.close()
r=subprocess.Popen(['ffmpeg','-v','error','-i',IN,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-i','/tmp/bl/px.wav','-c:v','libx264','-preset','medium','-crf','17','-vf','scale=out_color_matrix=bt709:out_range=tv','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-b:a','192k','-ac','2','-af','loudnorm=I=-16:TP=-1.5','-ar','48000','-movflags','+faststart','-shortest',OUT],stdin=subprocess.PIPE)
for f in range(N): p.stdin.write(r.stdout.read(W*VH*3)+band(f))
p.stdin.close(); p.wait()
