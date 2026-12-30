"""Turns a terminal recording into pictures: 104x28, secrets replaced by dots of the same length."""
import json,re,sys,pyte
from PIL import Image,ImageDraw,ImageFont
C,R=104,28; CW,CH,PX,PY=18,38,44,86; W,H=C*CW+2*PX,R*CH+PY+40
F=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",30); B=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",30); T=ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Medium.otf",26)
PAL=dict(default="#dbe4f0",black="#64748b",red="#f87171",green="#4ade80",brown="#fbbf24",blue="#60a5fa",magenta="#c084fc",cyan="#22d3ee",white="#f1f5f9",brightblack="#94a3b8",brightred="#fca5a5",brightgreen="#86efac",brightbrown="#fde68a",brightyellow="#fde68a",brightblue="#93c5fd",brightmagenta="#d8b4fe",brightcyan="#67e8f9",brightwhite="#ffffff")
# keys, long hex numbers, 12-digit account numbers, web tokens, IP addresses. Extend it for your product.
MASK=re.compile(r"\b(?:sk|pk|ghp|xox[abp])[-_][\w-]{8,}|\beyJ[\w-]+\.[\w-]+\.[\w-]+|\b\d{12}\b|\b[0-9a-f]{24,}\b|sha256:[0-9a-f]+|\b\d{1,3}(?:\.\d{1,3}){3}\b")
def col(c,d): return PAL.get(c) or ("#"+c if re.fullmatch("[0-9a-f]{6}",c or "") else PAL[d])
def draw(scr,title):
    im=Image.new("RGB",(W,H),"#0b1220"); d=ImageDraw.Draw(im); d.rectangle((0,0,W,58),fill="#1a2438")
    for i,c in enumerate(("#ff5f57","#febc2e","#28c840")): d.ellipse((28+i*36,19,48+i*36,39),fill=c)
    d.text((W/2,29),title,font=T,fill="#a9b6c9",anchor="mm")
    txt="".join(scr.buffer[y][x].data or " " for y in range(R) for x in range(C)); txt=txt if len(txt)==R*C else txt.ljust(R*C)[:R*C]
    hid=set()
    for m in MASK.finditer(txt): hid.update(range(*m.span()))
    for y in range(R):
        for x in range(C):
            ch=scr.buffer[y][x]; s="•" if y*C+x in hid else ch.data
            X,Y=PX+x*CW,PY+y*CH
            if ch.bg!="default": d.rectangle((X,Y,X+CW,Y+CH),fill=col(ch.bg,"black"))
            if s.strip(): d.text((X,Y),s,font=B if ch.bold else F,fill=col(ch.fg,"default"))
    if not scr.cursor.hidden: X,Y=PX+min(scr.cursor.x,C-1)*CW,PY+scr.cursor.y*CH; d.rectangle((X,Y+2,X+CW-3,Y+CH-4),fill="#dbe4f0")
    return im
def frames(ev,times,title):
    """One picture per asked time, redrawn only when the screen changed."""
    scr=pyte.Screen(C,R); st=pyte.Stream(scr); i=0; im=None
    for t in times:
        ch=im is None
        while i<len(ev) and ev[i][0]<=t: st.feed(ev[i][1]); i+=1; ch=True
        if ch: im=draw(scr,title)
        yield im
