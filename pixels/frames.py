import sys,json
from PIL import Image
c,r=map(int,sys.argv[1].split('x')); step=int(sys.argv[3]); O=[]
for k in range(1,6573,step):
    im=Image.open(f'/data/home/ba/frames/{k:03d}.jpg').convert('L'); h=480*r*(12 if len(sys.argv)<5 else 1)//c//(12 if len(sys.argv)<5 else 1); h=min(360,h); y=(360-h)//2; im=im.crop((0,y,480,y+h)).resize((c,r),Image.BOX); O.append([0 if v<10 else 255 if v>245 else v for v in im.tobytes()])
json.dump(O,open(sys.argv[2],'w')); print(len(O),len(O[0]),h)
