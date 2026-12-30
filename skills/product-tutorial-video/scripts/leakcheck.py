"""python leakcheck.py TAKE FROM TO X0 Y0 X1 Y1 [MAX]  ->  leak-TAKE.png
Every distinct picture of one area of a take, so that a secret shown for a single frame is seen."""
import json,sys; from PIL import Image,ImageChops,ImageDraw
t=sys.argv[1]; lo,hi=map(float,sys.argv[2:4]); b=tuple(map(int,sys.argv[4:8])); mx=int(sys.argv[8]) if len(sys.argv)>8 else 24
T=json.load(open(f"takes/{t}/times.json"))["t"]; z=min(json.load(open(f"takes/{t}-marks.json")).values()); out=[]; p=None
for k,x in enumerate(T):
    if lo<=x-z<=hi:
        c=Image.open(f"takes/{t}/{k:05d}.jpg").convert("L").crop(b)
        if p is None or ImageChops.difference(c,p).point(lambda v:255 if v>24 else 0).getbbox(): out.append((round(x-z,2),c)); p=c
print(t,"distinct pictures",len(out),[o[0] for o in out][:60]); 
if len(out)>mx: print("ONLY",mx,"SHOWN: narrow the time range and run again")
W=460; L=out[:mx]; H=int((b[3]-b[1])*W/(b[2]-b[0])); s=Image.new("L",(W*4+15,(H+5)*((len(L)+3)//4)),128)
for i,(q,c) in enumerate(L): c=c.resize((W,H)); ImageDraw.Draw(c).text((3,2),str(q),fill=0); s.paste(c,(i%4*(W+5),i//4*(H+5)))
s.save(f"leak-{t}.png")
