"""Builds the video from script.py, takes/ and voice/.
python edit.py scene ID [ID...]   one file per scene, several processes can run at once
python edit.py join               voice, captions, chapters, final mp4
python edit.py sheet OUT.png [ID...]   three pictures per scene, to look at before joining
A scene lasts as long as its voice. Longer footage is sped up, shorter footage is held on its last picture."""
import json,os,sys,bisect,subprocess,wave,re
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from script import SAY,TITLE,CAPTIONS,BLUR,HOST
FPS=30; OW,OH=1920,1080; LEAD,TAIL=.35,.6; L={s[0]:s for s in SAY}; IDS=[s[0] for s in SAY]
I=lambda n,s: ImageFont.truetype(f"/usr/share/fonts/opentype/inter/{n}.otf",s)
FT,FC,FS=I("Inter-SemiBold",34),I("InterDisplay-Bold",92),I("Inter-Regular",40)
def dur(i): w=wave.open(f"voice/{i}.wav"); return w.getnframes()/w.getframerate()
def length(i): return round((dur(i)+LEAD+TAIL)*FPS)/FPS
BG=Image.new("RGB",(OW,OH)); _d=ImageDraw.Draw(BG)
for y in range(OH): u=y/OH; _d.line((0,y,OW,y),fill=(int(9+4*u),int(20+38*u),int(42+78*u)))
LOGO=Image.open("logo.png").convert("RGBA") if os.path.exists("logo.png") else None
def logo(im,h,x,y,right=False):
    if LOGO: l=LOGO.resize((int(LOGO.width*h/LOGO.height),h),Image.LANCZOS); im.paste(l,(x-l.width if right else x,y),l)
class Take:
    """A browser take: takes/<name>/00000.jpg..., times.json, takes/<name>-marks.json"""
    def __init__(s,n):
        s.n=n; m=json.load(open(f"takes/{n}-marks.json")); b=min(m.values()); s.t=[x-b for x in json.load(open(f"takes/{n}/times.json"))["t"]]; s.k=None
    def at(s,t):
        k=max(0,bisect.bisect_right(s.t,t)-1); z=tuple(b for n,a,e,b in BLUR if n==s.n and a<=t<=e)
        if (k,z)!=s.k:
            s.k=(k,z); s.im=Image.open(f"takes/{s.n}/{k:05d}.jpg").convert("RGB")
            for b in z: s.im.paste(s.im.crop(b).filter(ImageFilter.GaussianBlur(14)),b[:2])
        return s.im
class Still:
    def __init__(s,f): s.im=Image.open(f).convert("RGB")
    def at(s,t): return s.im
class Term:
    """A terminal recording takes/<name>.json = [[seconds,text],...], drawn again with secrets as dots."""
    def __init__(s,n): import termframes as tf; s.tf=tf; s.n=n; s.ev=json.load(open(f"takes/{n}.json")); s.zero()
    def zero(s): s.i=0; s.last=-1; s.scr=s.tf.pyte.Screen(s.tf.C,s.tf.R); s.st=s.tf.pyte.Stream(s.scr); s.im=None
    def at(s,t):
        if t<s.last: s.zero()
        s.last=t; ch=s.im is None
        while s.i<len(s.ev) and s.ev[s.i][0]<=t: s.st.feed(s.ev[s.i][1]); s.i+=1; ch=True
        if ch: s.im=s.tf.draw(s.scr,HOST)
        return s.im
def source(n): return Still(n) if n.endswith((".png",".jpg")) else Take(n) if os.path.isdir(f"takes/{n}") else Term(n)
def frame(src,label,badge=""):
    im=BG.copy(); k=min(1760/src.width,940/src.height); w,h=int(src.width*k),int(src.height*k); s=src.resize((w,h),Image.LANCZOS)
    m=Image.new("L",(w*2,h*2),0); ImageDraw.Draw(m).rounded_rectangle((0,0,w*2-1,h*2-1),36,fill=255); m=m.resize((w,h),Image.LANCZOS)
    im.paste(s,((OW-w)//2,98+(940-h)//2),m); d=ImageDraw.Draw(im); d.text((80,56),label,font=FT,fill="white",anchor="lm"); logo(im,44,OW-80,34,True)
    if badge: tw=d.textlength(badge,font=FT); d.rounded_rectangle((OW/2-tw/2-26,30,OW/2+tw/2+26,82),26,fill="#f59e0b"); d.text((OW/2,56),badge,font=FT,fill="#1c1303",anchor="mm")
    return im
def card(a,b):
    im=BG.copy(); d=ImageDraw.Draw(im)
    if LOGO: logo(im,120,(OW-int(LOGO.width*120/LOGO.height))//2,300)
    d.text((OW/2,560),a,font=FC,fill="white",anchor="mm"); d.text((OW/2,670),b,font=FS,fill="#b9cbe6",anchor="mm"); return im
def scene(i):
    _,label,_,cl=L[i]; D=length(i); N=round(D*FPS)
    if isinstance(cl,tuple): im=card(*cl); yield from (im for _ in range(N)); return
    total=sum(c[2]-c[1] for c in cl); sp=max(1,total/max(.1,D-.5)); plan=[]; t=0
    for c in cl: o=(c[2]-c[1])/sp; plan.append((t,t+o,c)); t+=o
    S={}; key=None; badge="Sped up" if sp>5 else ""
    for n in range(N):
        t=n/FPS; p=next((p for p in plan if t<p[1]),plan[-1]); c=p[2]; u=min(c[2],c[1]+(t-p[0])*sp); s=S.get(c[0]) or S.setdefault(c[0],source(c[0])); im=s.at(u); b=badge if t<plan[-1][1] else ""
        if (id(im),b,n==0)!=key: key=(id(im),b,n==0); out=frame(im,label,b)
        yield out
def last(i):
    for im in scene(i): pass
    return im
os.makedirs("out",exist_ok=True); mode=sys.argv[1] if len(sys.argv)>1 else ""
if mode=="scene":
    for i in sys.argv[2:]:
        k=IDS.index(i); prev=last(IDS[k-1]) if k else Image.new("RGB",(OW,OH))
        ff=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{OW}x{OH}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","17","-pix_fmt","yuv420p","-threads","2",f"out/{k:02d}-{i}.mp4"],stdin=subprocess.PIPE)
        for n,im in enumerate(scene(i)): ff.stdin.write((Image.blend(prev,im,(n+1)/11) if n<10 else im).tobytes())
        ff.stdin.close(); assert ff.wait()==0; print("scene",i,round(length(i),1))
if mode=="sheet":
    ids=sys.argv[3:] or IDS; s=Image.new("RGB",(1920,360*len(ids)))
    for r,i in enumerate(ids):
        want=[int(length(i)*FPS*q) for q in(.12,.5,.97)]
        for n,f in enumerate(scene(i)):
            if n in want: s.paste(f.resize((640,360)),(want.index(n)*640,r*360))
    s.save(sys.argv[2])
if mode=="join":
    tm=lambda s:f"{int(s//3600):02d}:{int(s//60%60):02d}:{int(s%60):02d},{int(s*1000%1000):03d}"; t=0; srt=[]; lst=[]; inp=[]; fl=[]; ch=[]
    for k,(i,lab,txt,_) in enumerate(SAY):
        lst.append(f"file '{k:02d}-{i}.mp4'"); inp+=["-i",f"voice/{i}.wav"]; fl.append(f"[{k}]aresample=48000,adelay={int(LEAD*1000)},apad,atrim=0:{length(i):.5f}[a{k}]")
        if lab and (not ch or ch[-1][1]!=lab): ch.append((t,lab))
        S=re.split(r"(?<=[.])\s+(?=[A-Z])",txt); u=t+LEAD
        for x in S:
            e=u+dur(i)*len(x)/sum(map(len,S)); y=x
            for a,b in CAPTIONS.items(): y=y.replace(a,b)
            srt.append((u,e,y)); u=e
        t+=length(i)
    open("out/list.txt","w").write("\n".join(lst)); open(f"out/{TITLE}.captions.srt","w").write("\n".join(f"{n+1}\n{tm(a)} --> {tm(b)}\n{x}\n" for n,(a,b,x) in enumerate(srt)))
    open(f"out/{TITLE}.chapters.txt","w").write("0:00 Introduction\n"+"\n".join(f"{int(a//60)}:{int(a%60):02d} {l.split('. ',1)[-1]}" for a,l in ch)+"\n")
    subprocess.run(["ffmpeg","-y","-v","error",*inp,"-filter_complex",";".join(fl)+";"+"".join(f"[a{k}]" for k in range(len(SAY)))+f"concat=n={len(SAY)}:v=0:a=1,loudnorm=I=-16:TP=-1.5:LRA=11[o]","-map","[o]","-ar","48000","out/voice.wav"],check=True)
    subprocess.run(["ffmpeg","-y","-v","error","-f","concat","-safe","0","-i","out/list.txt","-i","out/voice.wav","-c:v","copy","-c:a","aac","-b:a","192k","-movflags","+faststart",f"out/{TITLE}.mp4"],check=True); print("total",round(t,1))
